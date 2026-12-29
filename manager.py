"""Filesystem layer for PoE II Build Manager."""
from pathlib import Path
import hashlib, json, os, re, shutil, tempfile, time, zipfile

CLASSES = ["Mercenario", "Hechicera", "Guerrero", "Exploradora", "Monje", "Bruja", "Druida", "Cazadora", "Otros"]
MAX_FILE = 25 * 1024 * 1024
MAX_TOTAL = 150 * 1024 * 1024

def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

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
        for group in CLASSES:
            (self.library / group).mkdir(exist_ok=True)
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
        return sorted([p.name for p in self.library.iterdir() if p.is_dir() and not p.is_symlink()],key=str.casefold)
    def add_group(self,name):
        (self.library / clean_name(name)).mkdir(exist_ok=False)
    def group_path(self,group):
        p = self.library / clean_name(group)
        if not p.is_dir() or p.is_symlink():
            raise ValueError("La categoría no existe.")
        return p
    def builds(self,group):
        return sorted([p for p in self.group_path(group).iterdir() if p.is_file() and not p.is_symlink() and p.suffix.lower()==".build"],key=lambda p:p.name.casefold())
    def build(self,group,name):
        p = self.group_path(group) / clean_name(name)
        if p.suffix.lower() != ".build" or not p.is_file() or p.is_symlink():
            raise ValueError("La build no existe.")
        return p
    def _unique(self, folder, name):
        p=folder / name
        existing={f.name.casefold() for f in folder.iterdir()}
        i=2
        while p.name.casefold() in existing:
            p=folder / f"{Path(name).stem} ({i}){Path(name).suffix}"
            i+=1
        return p
    def import_files(self,group,files):
        folder=self.group_path(group)
        imported=[]
        for file in files:
            file=Path(file)
            if file.suffix.lower()==".build":
                if file.stat().st_size>MAX_FILE: raise ValueError("Archivo demasiado grande.")
                out=self._unique(folder,clean_name(file.name))
                atomic_write(out,file.read_bytes())
                imported.append(out)
            elif file.suffix.lower()==".zip":
                with zipfile.ZipFile(file) as z:
                    candidates=[i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(".build")]
                    if not candidates: raise ValueError("El ZIP no contiene archivos .build.")
                    if len(candidates)>500 or sum(i.file_size for i in candidates)>MAX_TOTAL or any(i.file_size>MAX_FILE for i in candidates):
                        raise ValueError("El ZIP contiene demasiados datos.")
                    for i in candidates:
                        # Only use basename; never extract any archive paths.
                        name=clean_name(i.filename.replace("\\","/").rsplit("/",1)[-1])
                        out=self._unique(folder,name)
                        atomic_write(out,z.read(i))
                        imported.append(out)
            else:
                raise ValueError("Solo se admiten .build y .zip.")
        return imported
    def rename(self,group,name,new):
        p=self.build(group,name)
        new=clean_name(new)
        if not new.lower().endswith(".build"): new+=".build"
        dest=p.with_name(new)
        if dest.name.casefold()==p.name.casefold() and dest.name!=p.name:
            raise ValueError("Utiliza un nombre distinto, no solo cambios de mayúsculas.")
        if dest.exists() and dest!=p: raise ValueError("Ya existe esa build.")
        p.rename(dest)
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
        return p.is_file() and not p.is_symlink() and fingerprint(p)==record["hash"]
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
    def activate(self,group,names):
        sources=[self.build(group,name) for name in dict.fromkeys(names)]
        if not sources: raise ValueError("Selecciona al menos una build.")
        self.game.mkdir(parents=True,exist_ok=True)
        preserved=self.deactivate()
        manifest=self._manifest()
        for source in sources:
            # A unique name avoids touching existing builds the user installed.
            dest=self._unique(self.game,group+" - "+source.name)
            data=source.read_bytes()
            # Exclusive create also guards against a concurrent file writer.
            with dest.open("xb") as f: f.write(data)
            manifest[dest.name]={"hash":hashlib.sha256(data).hexdigest(),"group":group,"source":source.name}
            self.save()
        return preserved
    def backup(self,destination):
        dest=Path(destination)
        if dest.exists(): raise ValueError("La copia ya existe.")
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            for group in self.groups():
                for p in self.builds(group):
                    z.write(p, f"{group}/{p.name}")
        return dest
