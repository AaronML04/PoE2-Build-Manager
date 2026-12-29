"""Filesystem layer for PoE II Build Manager."""
from pathlib import Path
import hashlib, json, os, re, shutil, tempfile, time, zipfile, unicodedata
from datetime import datetime
from urllib.parse import urlsplit

CLASSES = ["Mercenario", "Hechicera", "Guerrero", "Exploradora", "Monje", "Bruja", "Druida", "Cazadora", "Otros"]
MAX_FILE = 25 * 1024 * 1024
MAX_TOTAL = 150 * 1024 * 1024

PROGRESS_STAGES = ("act1", "act2", "act3", "act4", "pre_endgame", "endgame")
PROFILE_ICONS = ("auto", "crossbow", "staff", "axe", "bow", "fist", "skull", "leaf", "daggers", "rune")

def safe_guide_url(value):
    """Only explicit web links; never interpret file contents as commands."""
    if not isinstance(value, str): return ""
    value=value.strip()
    if not value or len(value)>4096 or any(c.isspace() or ord(c)<32 or c in '\\<>"' for c in value): return ""
    try:
        url=urlsplit(value)
        if url.scheme.lower() not in ("https","http") or not url.hostname or url.username or url.password: return ""
        if url.netloc.endswith(":"): return ""
        _=url.port
        return value
    except ValueError:
        return ""

def read_build(path):
    """Read the experimental V1 JSON format without changing the source."""
    with Path(path).open("rb") as f:
        raw=f.read(MAX_FILE+1)
    if len(raw)>MAX_FILE: raise ValueError("Archivo demasiado grande / File too large.")
    try:
        data=json.loads(raw.decode("utf-8-sig"))
    except (ValueError, RecursionError) as exc:
        raise ValueError("Formato .build no reconocido / Unrecognized .build format.") from exc
    if not isinstance(data,dict) or not isinstance(data.get("name"),str):
        raise ValueError("Falta el nombre de la build / Missing build name.")
    return data

def build_guide(data):
    for key in ("link","url","guide_url","source_url"):
        url=safe_guide_url(data.get(key))
        if url:return url
    return ""

def build_entries(data,key):
    value=data.get(key)
    return value if isinstance(value,list) else []

def build_levels(data):
    """Explicit level markers only: no inferred act or level recommendations."""
    points=set()
    def collect(entries):
        for entry in entries:
            if not isinstance(entry,dict):continue
            val=entry.get("level_interval")
            values=val if isinstance(val,list) else [val]
            points.update(v for v in values if type(v) is int and 0<=v<=100)
    for key in ("skills","passives","inventory_slots"):
        entries=build_entries(data,key)
        collect(entries)
        if key=="skills":
            for entry in entries:
                if isinstance(entry,dict):collect(build_entries(entry,"support_skills"))
    return sorted(points)

def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def linked(p):
    return p.is_symlink() or getattr(p, "is_junction", lambda: False)()


def search_key(text):
    return "".join(c for c in unicodedata.normalize("NFKD",text.casefold()) if not unicodedata.combining(c))

def filter_files(names,statuses,query="",status="all"):
    if status not in {"all","activa","externa","inactive"}:raise ValueError("Invalid status")
    needle=search_key(query.strip())
    return [name for name in names if needle in search_key(name) and
            (status=="all" or (status=="inactive" and not statuses.get(name)) or status==statuses.get(name))]

def clean_name(name):
    name = name.strip()
    if not name or name in (".", "..") or re.search(r'[<>:"/\\|?*\x00-\x1f]', name) or name.endswith((".", " ")):
        raise ValueError("Nombre no válido.")
    if name.split(".")[0].upper() in {"CON","PRN","AUX","NUL", *["COM"+str(i) for i in range(1,10)], *["LPT"+str(i) for i in range(1,10)]}:
        raise ValueError("Nombre reservado por Windows.")
    return name

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".poemanager-")
    try:
        with os.fdopen(fd,"wb") as file:
            file.write(data)
        os.replace(temp,path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)

def default_game():
    home = Path.home()
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders") as key:
                docs = Path(os.path.expandvars(winreg.QueryValueEx(key,"Personal")[0]))
                candidate = docs / "My Games" / "Path of Exile 2" / "BuildPlanner"
                return candidate
        except OSError:
            pass
    return home / "Documents" / "My Games" / "Path of Exile 2" / "BuildPlanner"

class Manager:
    def __init__(self, base=None):
        self.base = Path(base or Path(os.environ.get("LOCALAPPDATA",Path.home())) / "PoE2BuildManager")
        self.base.mkdir(parents=True, exist_ok=True)
        self.library = self.base / "Biblioteca"
        self.library.mkdir(exist_ok=True)
        self.config = self.base / "config.json"
        self.state = json.loads(self.config.read_text("utf-8")) if self.config.exists() else {"game":str(default_game()),"managed":{}}
        # Do not seed any categories. One-time migration removes only empty,
        # standard groups created by older releases; custom or populated groups
        # stay exactly where they are, including every .build and subfolder.
        if self.state.get("schema",0)<3:
            for name in CLASSES:
                old=self.library/name
                if old.is_dir() and not linked(old) and not any(old.iterdir()):
                    old.rmdir()
        self.state["schema"] = 4
        self.last_duplicates = []
        self.last_activation_skipped = []
        self.save()
    def save(self):
        atomic_write(self.config, json.dumps(self.state,ensure_ascii=False,indent=2).encode())
    @property
    def game(self):
        return Path(self.state["game"])
    def set_game(self, path):
        path = Path(path).resolve()
        if path.name.lower() != "buildplanner":
            raise ValueError("Selecciona la carpeta BuildPlanner, no la carpeta principal del juego.")
        if path == self.library.resolve() or self.library.resolve() in path.parents or path in self.library.resolve().parents:
            raise ValueError("La carpeta del juego y la biblioteca deben ser independientes.")
        self.state["game"] = str(path)
        self.save()
    def groups(self):
        def walk(folder, prefix=""):
            result=[]
            for p in sorted(folder.iterdir(),key=lambda p:p.name.casefold()):
                if p.is_dir() and not linked(p):
                    key=f"{prefix}/{p.name}" if prefix else p.name
                    result.append(key)
                    result.extend(walk(p,key))
            return result
        return walk(self.library)
    def favorites(self):
        return set(self.state.get("favorites",[])) & set(self.groups())
    def toggle_favorite(self,group):
        self.group_path(group)
        favorites=self.favorites()
        if group in favorites:favorites.remove(group)
        else:favorites.add(group)
        self.state["favorites"]=sorted(favorites,key=str.casefold)
        self.save()
        return group in favorites
    def preference(self,key,default):
        return self.state.get("preferences",{}).get(key,default)
    def set_preference(self,key,value):
        self.state.setdefault("preferences",{})[key]=value
        self.save()
    def profile(self,group):
        self.group_path(group)
        raw=self.state.get("build_metadata",{}).get(group,{})
        return {"notes":raw.get("notes",""),"guide":raw.get("guide",""),
                "tags":list(raw.get("tags",[])), "icon":raw.get("icon","auto"),
                "progress":[s for s in PROGRESS_STAGES if s in raw.get("progress",[])]}

    def save_profile(self,group,notes="",guide="",tags=(),icon="auto",progress=()):
        self.group_path(group)
        if guide.strip() and not safe_guide_url(guide):
            raise ValueError("Usa una URL http:// o https:// válida / Use a valid web URL.")
        if icon not in PROFILE_ICONS:raise ValueError("Icono no válido / Invalid icon.")
        unique=[]
        for tag in tags:
            tag=tag.strip()[:80]
            if tag and search_key(tag) not in [search_key(t) for t in unique]:unique.append(tag)
        self.state.setdefault("build_metadata",{})[group]={
            "notes":notes[:30000],"guide":safe_guide_url(guide),"tags":unique[:30],
            "icon":icon,"progress":[s for s in PROGRESS_STAGES if s in progress]}
        self.save()

    def filtered_groups(self,query="",favorites_only=False,sort="name"):
        groups=self.groups()
        favorites=self.favorites() if favorites_only else set()
        q=search_key(query.strip())
        matched={g for g in groups if q in search_key(g+" "+" ".join(self.profile(g)["tags"])) and (not favorites_only or g in favorites)}
        visible=set(matched)
        for group in matched:
            parts=group.split("/")
            visible.update("/".join(parts[:i]) for i in range(1,len(parts)))
        children={}
        for g in groups:
            if g in visible:children.setdefault(g.rpartition("/")[0],[]).append(g)
        def key(g):
            name=search_key(g)
            if sort=="progress":return (-len(self.profile(g)["progress"]),name)
            if sort=="recent":
                folder=self.group_path(g)
                return (-max([folder.stat().st_mtime]+[p.stat().st_mtime for p in self.builds(g)]),name)
            return (name,)
        def walk(parent):
            result=[]
            for g in sorted(children.get(parent,[]),key=key):
                result.append(g);result.extend(walk(g))
            return result
        return walk("")
    def group_path(self,group):
        p=self.library
        for part in group.split("/"):
            p=p / clean_name(part)
            if not p.is_dir() or linked(p):
                raise ValueError("La build no existe.")
        return p
    def add_group(self,name,parent=None):
        name=clean_name(name)
        folder=self.group_path(parent) if parent else self.library
        if any(p.name.casefold()==name.casefold() for p in folder.iterdir()):
            raise ValueError("Ya existe ese nombre.")
        (folder/name).mkdir()
        return f"{parent}/{name}" if parent else name
    def _update_records(self,old,new,name=None,new_name=None):
        for manifest in self.state.get("managed",{}).values():
            for record in manifest.values():
                group=record.get("group","")
                if name is None and (group==old or group.startswith(old+"/")):
                    record["group"]=new+group[len(old):]
                elif name is not None and group==old and record.get("source")==name:
                    record["group"]=new
                    record["source"]=new_name
        self.save()
    def rename_group(self,group,name):
        p=self.group_path(group)
        name=clean_name(name)
        if name==p.name:return group
        if any(q.name.casefold()==name.casefold() for q in p.parent.iterdir()):
            raise ValueError("Ya existe ese nombre. Para cambiar solo mayúsculas, usa un nombre intermedio.")
        dest=p.with_name(name)
        p.rename(dest)
        new=dest.relative_to(self.library).as_posix()
        favorites=self.state.get("favorites",[])
        self.state["favorites"]=[new+g[len(group):] if g==group or g.startswith(group+"/") else g for g in favorites]
        profiles=self.state.get("build_metadata",{})
        self.state["build_metadata"]={new+g[len(group):] if g==group or g.startswith(group+"/") else g:v for g,v in profiles.items()}
        self._update_records(group,new)
        return new
    def remove_group(self,group):
        p=self.group_path(group)
        trash=self.base/"Papelera"
        trash.mkdir(exist_ok=True)
        dest=self._unique(trash,p.name)
        p.rename(dest)
        self.state["favorites"]=[g for g in self.state.get("favorites",[]) if g!=group and not g.startswith(group+"/")]
        self.state["build_metadata"]={g:v for g,v in self.state.get("build_metadata",{}).items() if g!=group and not g.startswith(group+"/")}
        self.save()
        # Active copies remain until deactivation; the original is recoverable.
        return dest
    def builds(self,group):
        return sorted([p for p in self.group_path(group).iterdir() if p.is_file() and not linked(p) and p.suffix.lower()==".build"],key=lambda p:p.name.casefold())
    def build(self,group,name):
        p=self.group_path(group)/clean_name(name)
        if p.suffix.lower()!=".build" or not p.is_file() or linked(p):
            raise ValueError("La build no existe.")
        return p
    def move_build(self,group,name,target):
        source=self.build(group,name)
        folder=self.group_path(target)
        if group==target:return source
        digest=fingerprint(source)
        if any(fingerprint(p)==digest for p in self.builds(target)):
            raise ValueError("El destino ya contiene una build idéntica.")
        dest=self._unique(folder,source.name)
        source.rename(dest)
        self._update_records(group,target,name,dest.name)
        return dest
    def library_duplicates(self,group,name):
        digest=fingerprint(self.build(group,name))
        return [(g,p.name) for g in self.groups() for p in self.builds(g)
                if (g,p.name)!=(group,name) and fingerprint(p)==digest]
    def _unique(self, folder, name):
        p=folder / name
        existing={f.name.casefold() for f in folder.iterdir()}
        i=2
        while p.name.casefold() in existing:
            p=folder / f"{Path(name).stem} ({i}){Path(name).suffix}"
            i+=1
        return p
    def _import_data(self,folder,name,data,known):
        digest=hashlib.sha256(data).hexdigest()
        if digest in known:
            self.last_duplicates.append((name,known[digest].name))
            return known[digest],False
        out=self._unique(folder,clean_name(name))
        atomic_write(out,data)
        known[digest]=out
        return out,True
    def import_files(self,group,files):
        folder=self.group_path(group)
        known={fingerprint(p):p for p in self.builds(group)}
        self.last_duplicates=[]
        imported=[]
        for file in files:
            file=Path(file)
            if file.suffix.lower()==".build":
                if file.stat().st_size>MAX_FILE: raise ValueError("Archivo demasiado grande.")
                out,added=self._import_data(folder,clean_name(file.name),file.read_bytes(),known)
                if added: imported.append(out)
            elif file.suffix.lower()==".zip":
                with zipfile.ZipFile(file) as z:
                    candidates=[i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(".build")]
                    if not candidates: raise ValueError("El ZIP no contiene archivos .build.")
                    if len(candidates)>500 or sum(i.file_size for i in candidates)>MAX_TOTAL or any(i.file_size>MAX_FILE for i in candidates):
                        raise ValueError("El ZIP contiene demasiados datos.")
                    for i in candidates:
                        name=clean_name(i.filename.replace("\\","/").rsplit("/",1)[-1])
                        out,added=self._import_data(folder,name,z.read(i),known)
                        if added: imported.append(out)
            else: raise ValueError("Solo se admiten .build y .zip.")
        return imported
    def game_builds(self):
        if not self.game.is_dir():return []
        return sorted([p for p in self.game.iterdir() if p.is_file() and not linked(p) and p.suffix.lower()==".build"],key=lambda p:p.name.casefold())
    def existing_builds(self):
        manifest=self._manifest()
        return [p for p in self.game_builds() if not (p.name in manifest and self._matches(p.name,manifest[p.name]))]
    def import_existing(self,group,names,archive=False):
        folder=self.group_path(group)
        known={fingerprint(p):p for p in self.builds(group)}
        allowed={p.name:p for p in self.existing_builds()}
        self.last_duplicates=[]
        selected=[]
        for name in dict.fromkeys(names):
            name=clean_name(name)
            if name not in allowed: raise ValueError("El archivo ya no está disponible o lo gestiona la aplicación: "+name)
            selected.append(allowed[name])
        imported=[]; archived=[]; archive_dir=None
        if archive and selected:
            root=self.base/"Respaldo BuildPlanner"
            root.mkdir(exist_ok=True)
            archive_dir=self._unique(root,datetime.now().strftime("%Y%m%d-%H%M%S"))
            archive_dir.mkdir()
        for source in selected:
            if source.stat().st_size>MAX_FILE:raise ValueError("Archivo demasiado grande: "+source.name)
            data=source.read_bytes()
            digest=hashlib.sha256(data).hexdigest()
            out,added=self._import_data(folder,source.name,data,known)
            if added:imported.append(out)
            if archive:
                backup=archive_dir/source.name
                # Copy first, verify both copies, then remove only the explicitly selected original.
                with backup.open("xb") as f:f.write(data)
                if fingerprint(out)==digest and fingerprint(backup)==digest and not linked(source) and fingerprint(source)==digest:
                    source.unlink()
                    manifest=self._manifest()
                    if source.name in manifest:
                        del manifest[source.name];self.save()
                    archived.append(backup)
                else:raise ValueError("El archivo cambió durante la operación; se conserva: "+source.name)
        return imported,archived,archive_dir
    def rename(self,group,name,new):
        p=self.build(group,name)
        new=clean_name(new)
        if not new.lower().endswith(".build"): new+=".build"
        dest=p.with_name(new)
        if dest.name.casefold()==p.name.casefold() and dest.name!=p.name:
            raise ValueError("Utiliza un nombre distinto, no solo cambios de mayúsculas.")
        if dest.exists() and dest!=p: raise ValueError("Ya existe esa build.")
        p.rename(dest)
        self._update_records(group,group,name,dest.name)
        return dest
    def remove(self,group,name):
        p=self.build(group,name)
        trash=self.base/"Papelera"
        trash.mkdir(exist_ok=True)
        p.rename(self._unique(trash,p.name))
    def _manifest(self):
        key=str(self.game.resolve())
        return self.state.setdefault("managed",{}).setdefault(key,{})
    def active_count(self):
        return sum(1 for name,record in self._manifest().items() if self._matches(name,record))
    def _matches(self,name,record):
        p=self.game/name
        return p.is_file() and not linked(p) and fingerprint(p)==record["hash"]
    def deactivate(self):
        manifest=self._manifest()
        preserved=[]
        for name,record in list(manifest.items()):
            # Never remove foreign, modified, symlinked, or missing files.
            p=self.game/clean_name(name)
            if self._matches(name,record):
                p.unlink()
            elif p.exists() or p.is_symlink():
                preserved.append(name)
            del manifest[name]
            self.save()
        return preserved
    def active_statuses(self,group):
        manifest=self._manifest()
        owned={record["hash"] for name,record in manifest.items() if self._matches(name,record)}
        external={fingerprint(p) for p in self.existing_builds()}
        result={}
        for p in self.builds(group):
            digest=fingerprint(p)
            result[p.name]="activa" if digest in owned else "externa" if digest in external else ""
        return result
    def activate(self,group,names):
        sources=[self.build(group,name) for name in dict.fromkeys(names)]
        if not sources:raise ValueError("Selecciona al menos una build.")
        # Read all inputs before deactivating. A duplicate content is never copied twice.
        pending=[(p,p.read_bytes()) for p in sources]
        self.game.mkdir(parents=True,exist_ok=True)
        preserved=self.deactivate()
        manifest=self._manifest()
        known={fingerprint(p) for p in self.game_builds()}
        self.last_activation_skipped=[]
        for source,data in pending:
            digest=hashlib.sha256(data).hexdigest()
            if digest in known:
                self.last_activation_skipped.append(source.name)
                continue
            # Flatten nested categories into safe filenames; the game only reads its root.
            dest=self._unique(self.game,group.replace("/"," - ")+" - "+source.name)
            with dest.open("xb") as f:f.write(data)
            manifest[dest.name]={"hash":digest,"group":group,"source":source.name}
            known.add(digest)
            self.save()
        return preserved
    def reset_library(self, archive_external=False):
        """Archive the library plus selected game copies; never delete originals without backup."""
        game=self.game.resolve()
        if game.name.casefold()!="buildplanner" or self.base.resolve() in game.parents or game in self.base.resolve().parents:
            raise ValueError("Carpeta BuildPlanner no válida para restablecer.")
        if linked(self.game) or linked(self.library):
            raise ValueError("No se restablecen carpetas enlazadas.")
        root=self.base/"Restablecimientos"
        root.mkdir(exist_ok=True)
        backup=self._unique(root,datetime.now().strftime("%Y%m%d-%H%M%S"))
        backup.mkdir()
        atomic_write(backup/"config.json",json.dumps(self.state,ensure_ascii=False,indent=2).encode())
        game_backup=backup/"BuildPlanner";game_backup.mkdir()
        manifest=self._manifest()
        candidates=[p for p in self.game_builds() if archive_external or
                    (p.name in manifest and self._matches(p.name,manifest[p.name]))]
        # Verify all backups before removing any game files.
        verified=[]
        for source in candidates:
            digest=fingerprint(source)
            dest=game_backup/source.name
            with source.open("rb") as src,dest.open("xb") as dst:
                shutil.copyfileobj(src,dst)
            if fingerprint(dest)!=digest or linked(source) or fingerprint(source)!=digest:
                raise ValueError("El archivo cambió durante el respaldo: "+source.name)
            verified.append((source,dest,digest))
        # Move the library without discarding it. Remains recoverable even if a game file is locked.
        self.library.rename(backup/"Biblioteca")
        self.library.mkdir()
        self.state["favorites"]=[]
        self.state["build_metadata"]={}
        self.save()
        removed=[]
        for source,dest,digest in verified:
            if not linked(source) and source.is_file() and fingerprint(source)==digest and fingerprint(dest)==digest:
                source.unlink()
                manifest.pop(source.name,None)
                self.save()
                removed.append(source.name)
        # Clear only current-path records whose copies are gone.
        for name in list(manifest):
            if not (self.game/clean_name(name)).exists():manifest.pop(name)
        self.save()
        return backup,removed

    def backup(self,destination):
        dest=Path(destination)
        if dest.exists(): raise ValueError("La copia ya existe.")
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            z.writestr("_manager_metadata.json",json.dumps({"build_metadata":self.state.get("build_metadata",{}),"favorites":self.state.get("favorites",[])},ensure_ascii=False,indent=2))
            for group in self.groups():
                for p in self.builds(group):
                    z.write(p, f"{group}/{p.name}")
        return dest


# Updates are deliberately separate from the library layer. The only writable
# destinations are the known application files in the installation directory.
UPDATE_REPO = "https://github.com/AaronML04/PoE2-Build-Manager.git"
UPDATE_REF = "refs/heads/develop"
UPDATE_FILES = ("app.pyw","manager.py","test_manager.py","app.ico","Abrir.cmd",
                "Crear_EXE.cmd","Actualizar.cmd","Restablecer.cmd","reset_data.py",
                "README.md","LEEME.md","PoE2BuildManager.exe")

def valid_revision(value):
    return isinstance(value,str) and re.fullmatch(r"[a-fA-F0-9]{40}",value) is not None

def installed_revision(target):
    try:
        value=(Path(target)/".installed-revision").read_text("ascii").strip()
        return value.lower() if valid_revision(value) else ""
    except (OSError,UnicodeError):
        return ""

def check_update(target):
    """Compare the recorded install with the fixed remote branch, without
    prompting for credentials or running code from the remote repository."""
    import subprocess
    git=shutil.which("git")
    if not git:return ("missing_git","")
    env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="never")
    try:
        result=subprocess.run([git,"ls-remote","--heads",UPDATE_REPO,UPDATE_REF],
                              capture_output=True,text=True,timeout=18,env=env,
                              creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    except (OSError,subprocess.TimeoutExpired):
        return ("unavailable","")
    if result.returncode:return ("unavailable","")
    rows=[line.split() for line in result.stdout.splitlines()]
    revisions=[row[0].lower() for row in rows if len(row)==2 and row[1]==UPDATE_REF and valid_revision(row[0])]
    if len(revisions)!=1:return ("unavailable","")
    remote=revisions[0]
    local=installed_revision(target)
    return ("current" if local==remote else "available" if local else "unknown",remote)

def install_update_files(stage,target,revision):
    """Install a verified, built staging directory. Keep an on-disk recovery
    copy until all replacements (including the revision marker) succeed."""
    stage,target=Path(stage),Path(target)
    if not valid_revision(revision):raise ValueError("Invalid revision.")
    if not target.is_dir() or linked(target):raise ValueError("Invalid installation folder.")
    if not all((stage/name).is_file() and not linked(stage/name) for name in UPDATE_FILES):
        raise ValueError("Incomplete staged application.")
    names=(*UPDATE_FILES,".installed-revision")
    for name in names:
        dest=target/name
        if linked(dest) or (dest.exists() and not dest.is_file()):
            raise ValueError("Unsafe application destination: "+name)
    work=Path(tempfile.mkdtemp(prefix=".poe-update-",dir=target))
    new=work/"new";old=work/"old";new.mkdir();old.mkdir()
    changed=[]
    try:
        for name in UPDATE_FILES:shutil.copy2(stage/name,new/name)
        (new/".installed-revision").write_text(revision.lower()+"\n",encoding="ascii")
        for name in names:
            if (target/name).exists():shutil.copy2(target/name,old/name)
        try:
            for name in names:
                os.replace(new/name,target/name)
                changed.append(name)
        except Exception as exc:
            failed=[]
            for name in reversed(changed):
                try:
                    if (old/name).exists():os.replace(old/name,target/name)
                    else:(target/name).unlink(missing_ok=True)
                except OSError:failed.append(name)
            if failed:
                raise RuntimeError("Rollback incomplete. Recovery files: "+str(work)) from exc
            shutil.rmtree(work,ignore_errors=True)
            raise
    except Exception:
        if not changed:shutil.rmtree(work,ignore_errors=True)
        raise
    else:
        shutil.rmtree(work,ignore_errors=True)

def wait_for_parent(pid):
    """Wait for the GUI to exit before overwriting its Windows executable."""
    if os.name!="nt":return
    import ctypes
    from ctypes import wintypes
    kernel=ctypes.WinDLL("kernel32",use_last_error=True)
    kernel.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
    kernel.OpenProcess.restype=wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes=[wintypes.HANDLE,wintypes.DWORD]
    kernel.WaitForSingleObject.restype=wintypes.DWORD
    kernel.CloseHandle.argtypes=[wintypes.HANDLE]
    handle=kernel.OpenProcess(0x00100000,False,pid)
    if not handle:
        if ctypes.get_last_error()==87:return  # process already gone
        raise OSError("Could not verify that the application has closed.")
    try:
        if kernel.WaitForSingleObject(handle,30000)!=0:
            raise OSError("Close the application before updating.")
    finally:kernel.CloseHandle(handle)

def run_update(target,revision,pid):
    """Called in a separate console with the system Python, never in the GUI."""
    import subprocess,sys
    target=Path(target).resolve()
    if os.name!="nt":raise OSError("Windows updater only.")
    if not valid_revision(revision) or not (target/"manager.py").is_file():raise ValueError("Invalid update request.")
    wait_for_parent(pid)
    git=shutil.which("git")
    if not git:raise OSError("Git for Windows is required.")
    with tempfile.TemporaryDirectory(prefix="PoE2Update-") as tmp:
        stage=Path(tmp)/"source"
        print("Descargando la revision de develop / Downloading develop...",flush=True)
        subprocess.run([git,"clone","--depth","1","--single-branch","--branch","develop",UPDATE_REPO,str(stage)],check=True,timeout=180)
        actual=subprocess.check_output([git,"-C",str(stage),"rev-parse","HEAD"],text=True,timeout=20).strip().lower()
        if actual!=revision.lower():raise ValueError("La rama cambio; vuelve a buscar actualizaciones. / Branch changed; check again.")
        print("Ejecutando pruebas / Running tests...",flush=True)
        subprocess.run([sys.executable,"-m","unittest","-q"],cwd=stage,check=True,timeout=120)
        print("Preparando el nuevo EXE / Building the new EXE...",flush=True)
        subprocess.run(["cmd.exe","/d","/c","Crear_EXE.cmd","/quiet"],cwd=stage,check=True,timeout=1200)
        print("Instalando / Installing...",flush=True)
        install_update_files(stage,target,actual)
    print("Actualizacion completada. / Update complete.",flush=True)
    # Installation succeeded even if automatic reopening is unavailable.
    try:subprocess.Popen([str(target/"PoE2BuildManager.exe")],cwd=target)
    except OSError:print("Abre PoE2BuildManager.exe manualmente. / Open the EXE manually.")

if __name__=="__main__":
    import sys
    if len(sys.argv)==5 and sys.argv[1]=="--update":
        try:run_update(sys.argv[2],sys.argv[3],int(sys.argv[4]))
        except Exception as exc:
            print("No se pudo completar la actualizacion / Update failed:",exc)
            print("La biblioteca no se ha modificado / The library was not changed.")
            try:input("Pulsa Enter para cerrar / Press Enter to close...")
            except EOFError:pass
            sys.exit(1)
    else:
        sys.exit("Use the Build Manager application.")
