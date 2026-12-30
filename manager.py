"""Filesystem layer for PoE II Build Manager."""
from pathlib import Path
import hashlib, json, os, re, shutil, tempfile, time, zipfile, unicodedata, base64, struct, configparser
from datetime import datetime
from urllib.parse import urlsplit

CLASSES = ["Mercenario", "Hechicera", "Guerrero", "Exploradora", "Monje", "Bruja", "Druida", "Cazadora", "Otros"]
MAX_FILE = 25 * 1024 * 1024
MAX_TOTAL = 150 * 1024 * 1024

PROGRESS_STAGES = ("act1", "act2", "act3", "act4", "pre_endgame", "endgame")
MAX_COVER = 1024 * 1024
THEMES = ("gold", "emerald", "violet", "crimson")
PROFILE_ICONS = ("auto", "crossbow", "staff", "axe", "bow", "fist", "skull", "leaf", "daggers", "rune")

def encode_cover(raw):
    """Keep only bounded user-supplied PNGs, not arbitrary paths or URLs."""
    if len(raw)>MAX_COVER or len(raw)<33 or raw[:8]!=b"\x89PNG\r\n\x1a\n" or raw[12:16]!=b"IHDR":
        raise ValueError("Portada PNG no válida o demasiado grande (máx. 1 MB).")
    width,height=struct.unpack(">II",raw[16:24])
    if not (1<=width<=2048 and 1<=height<=2048):
        raise ValueError("Resolución máxima: 2048 × 2048.")
    return base64.b64encode(raw).decode("ascii")

def validate_cover(value):
    if not value:return ""
    if not isinstance(value,str) or len(value)>MAX_COVER*4//3+8:raise ValueError("Invalid cover.")
    try:return encode_cover(base64.b64decode(value,validate=True))
    except (ValueError,TypeError) as exc:raise ValueError("Invalid PNG cover.") from exc

def progress_fraction(progress):
    return len(set(progress)&set(PROGRESS_STAGES))/len(PROGRESS_STAGES)

def skill_icon_key(identifier):
    """Original category emblems, not the original game artwork."""
    key=search_key(identifier)
    rules=(("crossbow",("grenade","crossbow","bolt","shrapnel","explosive","oil")),
           ("bow",("arrow","bow","quiver","barrage")),
           ("skull",("minion","skeleton","zombie","spectre","curse","chaos")),
           ("staff",("spell","fireball","lightning","frost","ice","spark","meteor","flame")),
           ("axe",("axe","mace","slam","hammer","earthquake","warcry")),
           ("fist",("strike","palm","quarterstaff","unarmed")),
           ("leaf",("plant","vine","thorn","druid","wolf","bear")),
           ("daggers",("dagger","poison","assassin","blade")))
    return next((icon for icon,words in rules if any(word in key for word in words)),"rune")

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

# V2.0 build analysis; the game files are never rewritten.
def valid_interval(value):
    return value is None or (type(value) is int and 0<=value<=100) or (
        isinstance(value,list) and len(value)==2 and all(type(x) is int and 0<=x<=100 for x in value) and value[0]<=value[1])

def inspect_data(data):
    issues=[]
    if not isinstance(data,dict) or not isinstance(data.get("name"),str) or not data["name"].strip():
        return ["Falta un nombre válido / Missing valid name."]
    if type(data.get("version")) is int and data["version"]!=1:issues.append("Versión de formato no reconocida / Unknown format version.")
    def inspect(entries,category,field="id"):
        if not isinstance(entries,list):issues.append(category+": no es una lista / not a list.");return
        for i,entry in enumerate(entries):
            if len(issues)>=50:return
            if isinstance(entry,str) and entry.strip() and field=="id":continue
            if not isinstance(entry,dict) or not isinstance(entry.get(field),str) or not entry[field].strip():
                issues.append(f"{category} #{i+1}: identificador no válido / invalid identifier.");continue
            if not valid_interval(entry.get("level_interval")):issues.append(f"{category} #{i+1}: intervalo no reconocido / unknown interval.")
            if category=="skills" and "support_skills" in entry:inspect(entry["support_skills"],"supports")
    for key in ("skills","passives","inventory_slots"):
        if key in data:inspect(data[key],key,"inventory_id" if key=="inventory_slots" else "id")
    return issues

def level_matches(interval,level):
    if not valid_interval(interval) or interval is None:return True
    if isinstance(interval,list):return interval[0]<=level<=interval[1]
    return level==interval

def level_text(interval):
    if type(interval) is int:return str(interval)
    if isinstance(interval,list) and valid_interval(interval):return f"{interval[0]}–{interval[1]}"
    return "—"

def natural_key(name):
    return tuple((1,int(p)) if p.isdigit() else (0,p) for p in re.split(r"(\d+)",search_key(name)))

def variant_key(filename,data=None):
    """Explicit act labels, levels, then named endgame variants; no guessed act boundaries."""
    text=search_key(Path(filename).stem+" "+(data.get("name","") if isinstance(data,dict) and isinstance(data.get("name"),str) else ""))
    act=re.search(r"\b(?:act|acto)\s*[-:]?\s*(\d{1,2})\b",text)
    level=re.search(r"\b(?:level|lvl|nivel)\s*[-:]?\s*(\d{1,3})\b",text)
    if not level:level=re.match(r"^\s*(\d{1,3})(?:\s|[-_])",text)
    if act:return (0,int(act[1]),natural_key(filename))
    if level and 1<=int(level[1])<=100:return (1,int(level[1]),natural_key(filename))
    if re.search(r"\b(?:endgame|end game|final de juego|mapping|mapas)\b",text):return (2,0,natural_key(filename))
    return (3,0,natural_key(filename))

def objective_entries(data,level=None,include_passives=False):
    """IDs and notes from the original guide, with stable task IDs."""
    result=[];seen=set()
    def entry_value(entry,field):
        if isinstance(entry,str) and field=="id":return {"id":entry}
        return entry if isinstance(entry,dict) else {}
    def add(category,entry,parent="",field="id"):
        item=entry_value(entry,field);ident=item.get(field)
        if not isinstance(ident,str) or not ident.strip():return
        interval=item.get("level_interval")
        if level is not None and not level_matches(interval,level):return
        unique=item.get("unique_name","") if category=="gear" else ""
        unique=unique if isinstance(unique,str) else ""
        note=item.get("additional_text","");note=note if isinstance(note,str) else ""
        slots=[item.get("slot_x",0),item.get("slot_y",0)] if category=="gear" else [0,0]
        safe_slots=[x if type(x) is int else 0 for x in slots]
        # Include the parent skill, gear position and interval so variants are not conflated.
        identity=[category,ident,parent,interval if valid_interval(interval) else None,safe_slots,unique]
        key=hashlib.sha256(json.dumps(identity,ensure_ascii=True,sort_keys=True).encode()).hexdigest()
        if key in seen:return
        seen.add(key)
        name=re.sub(r"^(?:SkillGem|SupportGem)","",ident.rsplit("/",1)[-1])
        name=re.sub(r"(?<=[a-z])(?=[A-Z])"," ",name)
        if unique:name+=" · "+unique
        result.append({"key":key,"category":category,"id":ident,"parent":parent,"title":name[:350],
                       "interval":interval if valid_interval(interval) else None,"note":note[:3000]})
    for skill in build_entries(data,"skills")[:600]:
        item=entry_value(skill,"id")
        if level is not None and not level_matches(item.get("level_interval"),level):continue
        add("skills",skill)
        parent=item.get("id","")
        if isinstance(parent,str):
            for support in build_entries(item,"support_skills")[:40]:add("supports",support,parent)
    for slot in build_entries(data,"inventory_slots")[:600]:add("gear",slot,field="inventory_id")
    if include_passives:
        for passive in build_entries(data,"passives")[:2000]:add("passives",passive)
    return result

def compare_variants(a,b):
    def keyed(data):
        return {x["key"]:x for x in objective_entries(data,include_passives=True)}
    left,right=keyed(a),keyed(b)
    return {category:{"added":[v for k,v in right.items() if k not in left and v["category"]==category],
                      "removed":[v for k,v in left.items() if k not in right and v["category"]==category],
                      "changed":[v for k,v in right.items() if k in left and v["category"]==category and v["note"]!=left[k]["note"]],
                      "before":sum(v["category"]==category for v in left.values()),
                      "after":sum(v["category"]==category for v in right.values())}
            for category in ("skills","supports","gear","passives")}

GUIDE_SITES={"mobalytics":"https://mobalytics.gg/poe-2/builds","maxroll":"https://maxroll.gg/poe2/build-guides","poe":"https://pathofexile2.com/my-account/builds","pob":"https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases"}
def guide_search_url(provider,query):
    from urllib.parse import urlencode
    if provider not in GUIDE_SITES:raise ValueError("Unknown provider.")
    if not query.strip() or provider in ("poe","pob"):return GUIDE_SITES[provider]
    host="mobalytics.gg/poe-2" if provider=="mobalytics" else "maxroll.gg/poe2"
    return "https://www.google.com/search?"+urlencode({"q":"site:"+host+" "+query.strip()[:200]})

def direct_download_name(url):
    from urllib.parse import unquote
    if not safe_guide_url(url) or urlsplit(url).scheme.lower()!="https":return ""
    try:
        name=clean_name(unquote(urlsplit(url).path.rsplit("/",1)[-1]))
        return name if Path(name).suffix.lower() in (".build",".zip") else ""
    except ValueError:return ""

def download_guide_file(url):
    """User-initiated HTTPS direct file, with bounded bytes and no cookies,
    auth, scraping or unverified provider-specific endpoints."""
    import urllib.request,ipaddress,socket,io
    name=direct_download_name(url)
    if not name:raise ValueError("Usa un enlace HTTPS directo .build o .zip.")
    def public_url(value):
        if not safe_guide_url(value) or urlsplit(value).scheme.lower()!="https":raise ValueError("Insecure download URL.")
        host=urlsplit(value).hostname
        if host=="localhost" or host.endswith((".local",".internal",".localhost")):raise ValueError("Local download not allowed.")
        addrs=socket.getaddrinfo(host,urlsplit(value).port or 443,type=socket.SOCK_STREAM)
        if not addrs or any(not ipaddress.ip_address(a[4][0]).is_global for a in addrs):raise ValueError("Private address not allowed.")
    class PublicRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            public_url(newurl)
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    public_url(url)
    limit=MAX_FILE if name.lower().endswith(".build") else MAX_TOTAL
    opener=urllib.request.build_opener(PublicRedirect())
    req=urllib.request.Request(url,headers={"User-Agent":"PoE2BuildManager/2.2","Accept":"application/octet-stream, application/json, application/zip"})
    with opener.open(req,timeout=25) as response:
        length=response.headers.get("Content-Length")
        if length and length.isdigit() and int(length)>limit:raise ValueError("Download too large.")
        raw=response.read(limit+1)
    if len(raw)>limit:raise ValueError("Download too large.")
    if name.lower().endswith(".build"):
        try:data=json.loads(raw.decode("utf-8-sig"))
        except (ValueError,RecursionError) as exc:raise ValueError("El enlace no devuelve un archivo .build.") from exc
        if not isinstance(data,dict) or not isinstance(data.get("name"),str) or not data["name"].strip():raise ValueError("El enlace no devuelve una build.")
    elif not zipfile.is_zipfile(io.BytesIO(raw)):raise ValueError("El enlace no devuelve un ZIP.")
    return name,raw,hashlib.sha256(raw).hexdigest()

def normalized_integration(raw):
    raw=raw if isinstance(raw,dict) else {}
    def string(key,limit):
        value=raw.get(key,"");return value[:limit] if isinstance(value,str) else ""
    remote=string("remote",4096);digest=string("remote_hash",64)
    return {"pob":string("pob",250000),"patch":string("patch",50),
            "reviewed":string("reviewed",40),"remote":remote if direct_download_name(remote) else "",
            "remote_hash":digest if re.fullmatch(r"[a-f0-9]{64}",digest) else ""}

def normalized_assistant(raw):
    raw=raw if isinstance(raw,dict) else {}
    level=raw.get("level",1)
    variants=raw.get("checked",{})
    checks={}
    if isinstance(variants,dict):
        for filehash,values in list(variants.items())[:500]:
            if isinstance(filehash,str) and re.fullmatch(r"[a-f0-9]{64}",filehash) and isinstance(values,list):
                checks[filehash]=list(dict.fromkeys(v for v in values[:4000] if isinstance(v,str) and re.fullmatch(r"[a-f0-9]{64}",v)))
    return {"level":level if type(level) is int and 1<=level<=100 else 1,"checked":checks}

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
        self.state["schema"] = 6
        self._analysis_cache={}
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
                "progress":[s for s in PROGRESS_STAGES if s in raw.get("progress",[])],
                "cover":raw.get("cover","")}

    def set_guide(self,group,guide):
        """Edit only the guide URL; keep metadata from older versions intact."""
        self.group_path(group)
        if not isinstance(guide,str):raise ValueError("Enlace no válido / Invalid link.")
        value=safe_guide_url(guide)
        if guide.strip() and not value:
            raise ValueError("Usa una URL http:// o https:// válida / Use a valid web URL.")
        self.state.setdefault("build_metadata",{}).setdefault(group,{})["guide"]=value
        self.save()
        return value

    def save_profile(self,group,notes="",guide="",tags=(),icon="auto",progress=(),cover=None):
        self.group_path(group)
        if guide.strip() and not safe_guide_url(guide):
            raise ValueError("Usa una URL http:// o https:// válida / Use a valid web URL.")
        if icon not in PROFILE_ICONS:raise ValueError("Icono no válido / Invalid icon.")
        unique=[]
        for tag in tags:
            tag=tag.strip()[:80]
            if tag and search_key(tag) not in [search_key(t) for t in unique]:unique.append(tag)
        cover=self.profile(group)["cover"] if cover is None else validate_cover(cover)
        self.state.setdefault("build_metadata",{})[group]={
            "notes":notes[:30000],"guide":safe_guide_url(guide),"tags":unique[:30],
            "icon":icon,"progress":[s for s in PROGRESS_STAGES if s in progress],"cover":cover}
        self.save()

    def recent_groups(self):
        available=set(self.groups())
        return {g:t for g,t in self.state.get("recent_groups",{}).items() if g in available and isinstance(t,(int,float))}

    def record_used(self,group):
        self.group_path(group)
        recent=self.recent_groups();recent[group]=time.time()
        self.state["recent_groups"]=dict(sorted(recent.items(),key=lambda x:-x[1])[:30])
        self.save()

    def filtered_groups(self,query="",favorites_only=False,sort="name",archived_only=False):
        groups=self.groups()
        favorites=self.favorites() if favorites_only else set()
        q=search_key(query.strip())
        matched={g for g in groups if self.is_archived(g)==archived_only and q in search_key(g+" "+" ".join(self.profile(g)["tags"])+" "+self.profile(g)["guide"]) and (not favorites_only or g in favorites)}
        visible=set(matched)
        for group in matched:
            parts=group.split("/")
            visible.update("/".join(parts[:i]) for i in range(1,len(parts)))
        children={}
        for g in groups:
            if g in visible:children.setdefault(g.rpartition("/")[0],[]).append(g)
        last_used=self.recent_groups() if sort=="used" else {}
        def key(g):
            name=search_key(g)
            if sort=="used":return (-last_used.get(g,0),name)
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
        history=self.state.get("recent_groups",{})
        self.state["recent_groups"]={new+g[len(group):] if g==group or g.startswith(group+"/") else g:t for g,t in history.items()}
        for table in ("assistant","integrations"):
            self.state[table]={new+g[len(group):] if g==group or g.startswith(group+"/") else g:v for g,v in self.state.get(table,{}).items()}
        self.state["archived_groups"]=[new+g[len(group):] if g==group or g.startswith(group+"/") else g for g in self.state.get("archived_groups",[])]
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
        self.state["recent_groups"]={g:t for g,t in self.state.get("recent_groups",{}).items() if g!=group and not g.startswith(group+"/")}
        for table in ("assistant","integrations"):
            self.state[table]={g:v for g,v in self.state.get(table,{}).items() if g!=group and not g.startswith(group+"/")}
        self.state["archived_groups"]=[g for g in self.state.get("archived_groups",[]) if g!=group and not g.startswith(group+"/")]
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
        old_state=self.assistant_state(group);new_state=self.assistant_state(target)
        if digest in old_state["checked"]:
            new_state["checked"][digest]=old_state["checked"].pop(digest)
            self.state.setdefault("assistant",{})[group]=old_state
            self.state["assistant"][target]=new_state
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
    def managed_groups(self):
        """Groups with at least one unchanged managed copy in the current game folder."""
        existing=set(self.groups())
        return {r.get("group") for name,r in self._manifest().items()
                if r.get("group") in existing and self._matches(name,r)}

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
        self.record_used(group)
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
        self.state["recent_groups"]={}
        self.state["assistant"]={};self.state["integrations"]={};self.state["archived_groups"]=[]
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

    def redundant_archives(self):
        """Return only archived .build copies with identical bytes in the library.
        Reset snapshots are intentionally excluded: they carry historical config."""
        if linked(self.library):return []
        known={}
        for group in self.groups():
            for p in self.builds(group):
                try:known[fingerprint(p)]=p
                except OSError:pass
        found=[]
        for name in ("Papelera","Respaldo BuildPlanner"):
            root=self.base/name
            if not root.is_dir() or linked(root):continue
            for folder,dirs,files in os.walk(root,followlinks=False):
                folder=Path(folder)
                dirs[:]=[d for d in dirs if not linked(folder/d)]
                for file in files:
                    p=folder/file
                    if p.suffix.lower()!=".build" or linked(p) or not p.is_file():continue
                    try:
                        digest=fingerprint(p)
                        if digest in known:found.append((p,known[digest],digest))
                    except OSError:pass
        return found

    def clean_redundant_archives(self):
        removed=[];size=0
        for archive,original,digest in self.redundant_archives():
            try:
                if linked(archive) or linked(original) or fingerprint(original)!=digest or fingerprint(archive)!=digest:continue
                n=archive.stat().st_size
                archive.unlink();removed.append(archive);size+=n
                parent=archive.parent
                while parent!=self.base and parent.name not in ("Papelera","Respaldo BuildPlanner"):
                    try:parent.rmdir()
                    except OSError:break
                    parent=parent.parent
            except OSError:continue
        for name in ("Papelera","Respaldo BuildPlanner"):
            folder=self.base/name
            if not linked(folder):
                try:folder.rmdir()
                except OSError:pass
        return removed,size

    def is_archived(self,group):
        return any(group==g or group.startswith(g+"/") for g in self.state.get("archived_groups",[]))

    def archive_group(self,group,archive=True):
        self.group_path(group)
        archived=set(self.state.get("archived_groups",[]))
        if archive:archived.add(group)
        else:archived={g for g in archived if g!=group and not group.startswith(g+"/")}
        self.state["archived_groups"]=sorted(archived);self.save()

    def analysis(self,group,name):
        path=self.build(group,name);stat=path.stat()
        key=(str(path),stat.st_size,stat.st_mtime_ns)
        if key not in self._analysis_cache:
            if len(self._analysis_cache)>64:self._analysis_cache.clear()
            try:data=read_build(path);issues=inspect_data(data)
            except (OSError,ValueError) as exc:data={};issues=[str(exc)]
            self._analysis_cache[key]=(data,issues)
        return self._analysis_cache[key]

    def sorted_builds(self,group,sort="progression"):
        files=self.builds(group)
        if sort=="progression":
            files.sort(key=lambda p:variant_key(p.name,self.analysis(group,p.name)[0]))
        return files

    def integration(self,group):
        self.group_path(group)
        return normalized_integration(self.state.get("integrations",{}).get(group,{}))

    def save_integration(self,group,**changes):
        previous=self.integration(group);previous.update(changes)
        value=normalized_integration(previous)
        self.state.setdefault("integrations",{})[group]=value;self.save()
        return value

    def assistant_state(self,group):
        self.group_path(group)
        return normalized_assistant(self.state.get("assistant",{}).get(group,{}))

    def set_assistant_level(self,group,level):
        state=self.assistant_state(group);state["level"]=max(1,min(100,int(level)))
        self.state.setdefault("assistant",{})[group]=state;self.save()

    def goals(self,group,name,level=None):
        data,issues=self.analysis(group,name)
        if not data:return [],issues
        digest=fingerprint(self.build(group,name))
        checked=set(self.assistant_state(group)["checked"].get(digest,[]))
        return [dict(goal,done=goal["key"] in checked) for goal in objective_entries(data,level)],issues

    def toggle_goal(self,group,name,key):
        goals,_=self.goals(group,name)
        if key not in {g["key"] for g in goals}:raise ValueError("Objetivo no válido.")
        digest=fingerprint(self.build(group,name));state=self.assistant_state(group)
        checked=set(state["checked"].get(digest,[]))
        if key in checked:checked.remove(key)
        else:checked.add(key)
        state["checked"][digest]=sorted(checked)
        self.state.setdefault("assistant",{})[group]=state;self.save()

    def export_profile(self,group,destination):
        self.group_path(group)
        files=self.builds(group)
        if len(files)>500 or sum(p.stat().st_size for p in files)>MAX_TOTAL or any(p.stat().st_size>MAX_FILE for p in files):raise ValueError("Perfil demasiado grande.")
        manifest={"format":"poe2-build-manager-profile","version":1,"name":group.rsplit("/",1)[-1],
                  "profile":self.profile(group),"assistant":self.assistant_state(group),"integration":self.integration(group),
                  "favorite":group in self.favorites()}
        raw=json.dumps(manifest,ensure_ascii=False).encode("utf-8")
        if len(raw)>4*1024*1024:raise ValueError("Perfil demasiado grande.")
        dest=Path(destination)
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            z.writestr("_poe2_profile.json",raw)
            for p in files:z.write(p,"files/"+p.name)
        return dest

    def import_profile(self,source):
        with zipfile.ZipFile(source) as z:
            entries=z.infolist()
            if len(entries)>501 or sum(i.file_size for i in entries)>MAX_TOTAL+4*1024*1024:raise ValueError("Perfil demasiado grande.")
            metadata=[i for i in entries if i.filename=="_poe2_profile.json"]
            if len(metadata)!=1 or metadata[0].file_size>4*1024*1024:raise ValueError("No es un perfil exportado por el gestor.")
            manifest=json.loads(z.read(metadata[0]).decode("utf-8"))
            if not isinstance(manifest,dict) or manifest.get("format")!="poe2-build-manager-profile" or manifest.get("version")!=1:raise ValueError("Perfil incompatible.")
            if not isinstance(manifest.get("name"),str):raise ValueError("Nombre de perfil no válido.")
            name=clean_name(manifest["name"]);raw=manifest.get("profile",{})
            if not isinstance(raw,dict):raise ValueError("Perfil no válido.")
            def strval(k,default=""):
                v=raw.get(k,default);return v if isinstance(v,str) else default
            tags=raw.get("tags",[]);tags=[t for t in tags[:30] if isinstance(t,str)] if isinstance(tags,list) else []
            progress=raw.get("progress",[]);progress=progress if isinstance(progress,list) else []
            icon=strval("icon","auto");icon=icon if icon in PROFILE_ICONS else "auto"
            cover=validate_cover(strval("cover"))
            existing={p.name.casefold() for p in self.library.iterdir()};group=name;count=2
            while group.casefold() in existing:group=f"{name} ({count})";count+=1
            seen=set();total=0
            with tempfile.TemporaryDirectory(prefix="ProfileImport-",dir=self.base) as tmp:
                stage=Path(tmp)/"build";stage.mkdir()
                hashes=set()
                for entry in entries:
                    if entry.filename=="_poe2_profile.json":continue
                    parts=entry.filename.split("/")
                    if len(parts)!=2 or parts[0]!="files" or entry.is_dir() or entry.file_size>MAX_FILE:raise ValueError("Entrada de perfil no válida.")
                    filename=clean_name(parts[1])
                    if Path(filename).suffix.lower()!=".build" or filename.casefold() in seen:raise ValueError("Archivo de perfil no válido.")
                    seen.add(filename.casefold());total+=entry.file_size
                    if total>MAX_TOTAL:raise ValueError("Perfil demasiado grande.")
                    data=z.read(entry);(stage/filename).write_bytes(data);hashes.add(hashlib.sha256(data).hexdigest())
                assistant=normalized_assistant(manifest.get("assistant",{}))
                assistant["checked"]={k:v for k,v in assistant["checked"].items() if k in hashes}
                integration=normalized_integration(manifest.get("integration",{}))
                target=self.library/group
                if target.exists():raise ValueError("Ya existe esa build.")
                before=json.dumps(self.state)
                stage.rename(target)
                try:
                    self.state.setdefault("assistant",{})[group]=assistant
                    self.state.setdefault("integrations",{})[group]=integration
                    if manifest.get("favorite") is True:self.state.setdefault("favorites",[]).append(group)
                    self.save_profile(group,strval("notes"),safe_guide_url(strval("guide")),tags,icon,progress,cover)
                except Exception:
                    self.state=json.loads(before);shutil.rmtree(target,ignore_errors=True)
                    raise
        return group

    def backup(self,destination):
        dest=Path(destination)
        if dest.exists(): raise ValueError("La copia ya existe.")
        with zipfile.ZipFile(dest,"x",zipfile.ZIP_DEFLATED) as z:
            z.writestr("_manager_metadata.json",json.dumps({"build_metadata":self.state.get("build_metadata",{}),"favorites":self.state.get("favorites",[]),"recent_groups":self.state.get("recent_groups",{}),"assistant":self.state.get("assistant",{}),"integrations":self.state.get("integrations",{}),"archived_groups":self.state.get("archived_groups",[])},ensure_ascii=False,indent=2))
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
NOTICE_FILES = ("LICENSE","THIRD_PARTY_NOTICES.txt")

def artifact_tree_size(path):
    """Skip a tree entirely if it contains links, junctions or build data."""
    if not path.is_dir() or linked(path):return None
    size=0
    try:
        def fail(exc):raise exc
        for folder,dirs,files in os.walk(path,followlinks=False,onerror=fail):
            folder=Path(folder)
            for name in dirs+files:
                child=folder/name
                if linked(child):return None
                if child.is_file():
                    if child.suffix.casefold()==".build" or child.name in ("config.json","Biblioteca","Papelera","Restablecimientos","Respaldo BuildPlanner") or child.name.startswith(".poe-update-"):return None
                    size+=child.stat().st_size
        return size
    except OSError:return None

def clean_generated_files(target,temp_root=None,now=None):
    """Only proven PyInstaller/manager artifacts. No user backups, recovery
    directories, unknown TEMP folders or other applications are touched."""
    target=Path(target);temp_root=Path(temp_root or tempfile.gettempdir())
    now=time.time() if now is None else now
    removed=[];errors=[];size=0
    if linked(target) or not all((target/n).is_file() and not linked(target/n) for n in ("PoE2BuildManager.exe","manager.py","app.pyw")):
        return removed,size,errors
    def remove(path,is_dir=False):
        nonlocal size
        try:
            if linked(path):return
            n=artifact_tree_size(path) if is_dir else path.stat().st_size
            if n is None:return
            if is_dir:shutil.rmtree(path)
            else:path.unlink()
            removed.append(path);size+=n
        except OSError as exc:errors.append(str(path)+": "+str(exc))
    env=target/".buildenv"
    if (env/"pyvenv.cfg").is_file() and ((env/"Lib/site-packages/PyInstaller").is_dir() or (env/"Scripts/pyinstaller.exe").is_file()):remove(env,True)
    build=target/"build"/"PoE2BuildManager"
    if not linked(build.parent) and build.is_dir() and any((build/f).is_file() for f in ("Analysis-00.toc","PYZ-00.toc","EXE-00.toc")):remove(build,True)
    if not linked(build.parent):
        try:build.parent.rmdir()
        except OSError:pass
    spec=target/"PoE2BuildManager.spec"
    if spec.is_file() and not linked(spec):
        try:
            if spec.stat().st_size<100000:
                contents=spec.read_text("utf-8",errors="replace")
                if "Analysis(" in contents and "app.pyw" in contents and "PoE2BuildManager" in contents:remove(spec)
        except OSError:pass
    cache=target/"__pycache__"
    if cache.is_dir() and not linked(cache):
        for p in cache.iterdir():
            if p.is_file() and re.fullmatch(r"(?:manager|app|test_manager|reset_data)\.cpython-\d+(?:\.opt-\d+)?\.pyc",p.name):remove(p)
        try:cache.rmdir()
        except OSError:pass
    dist=target/"dist"
    exe=dist/"PoE2BuildManager.exe"
    if not linked(dist) and exe.is_file() and not linked(exe):
        try:
            if fingerprint(exe)==fingerprint(target/"PoE2BuildManager.exe"):remove(exe)
        except OSError:pass
    if not linked(dist):
        try:dist.rmdir()
        except OSError:pass
    if temp_root.is_dir() and not linked(temp_root):
        for p in temp_root.iterdir():
            if not p.is_dir() or linked(p) or not p.name.startswith(("PoE2Update-","PoE2Compiler-")):continue
            try:
                if now-p.stat().st_mtime<86400:continue
                owned=False
                marker=p/".poe2-build-manager-compiler"
                if p.name.startswith("PoE2Compiler-") and marker.is_file() and not linked(marker):
                    owned=marker.read_text("ascii").strip()=="PoE2BuildManager"
                elif p.name.startswith("PoE2Update-"):
                    for clone in (p,p/"source"):
                        git=clone/".git";cfg=git/"config"
                        if linked(clone) or linked(git) or linked(cfg) or not cfg.is_file():continue
                        c=configparser.ConfigParser(interpolation=None)
                        c.read(cfg,encoding="utf-8")
                        if c.get('remote "origin"',"url",fallback="")==UPDATE_REPO:owned=True
                if owned:remove(p,True)
            except (OSError,ValueError,configparser.Error):continue
    return removed,size,errors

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
    files=(*UPDATE_FILES,*(n for n in NOTICE_FILES if (stage/n).is_file() and not linked(stage/n)))
    names=(*files,".installed-revision")
    for name in names:
        dest=target/name
        if linked(dest) or (dest.exists() and not dest.is_file()):
            raise ValueError("Unsafe application destination: "+name)
    work=Path(tempfile.mkdtemp(prefix=".poe-update-",dir=target))
    new=work/"new";old=work/"old";new.mkdir();old.mkdir()
    changed=[]
    try:
        for name in files:shutil.copy2(stage/name,new/name)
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

def _uninstall_tree_safe(path):
    if linked(path):return False
    def fail(exc):raise exc
    for folder,dirs,files in os.walk(path,followlinks=False,onerror=fail):
        if any(linked(Path(folder)/name) for name in dirs+files):return False
    return True

def _unlink_retry(path):
    for attempt in range(20):
        try:path.unlink(missing_ok=True);return
        except PermissionError:
            if attempt==19:raise
            time.sleep(.25)

def uninstall_app(target,base,temp_root=None):
    """Remove only a recognized installation and its dedicated data folder.
    No arbitrary recursive deletion of the install directory or game folder."""
    target,base=Path(target),Path(base)
    if linked(target) or linked(base) or base.name.casefold()!="poe2buildmanager":
        raise ValueError("Unsafe application path.")
    target,base=target.resolve(),base.resolve()
    if target==base or target in base.parents or base in target.parents:
        raise ValueError("Overlapping installation and data folders.")
    exe=target/"PoE2BuildManager.exe"
    if not exe.is_file() or linked(exe) or not (target/"manager.py").is_file() or linked(target/"manager.py"):
        raise ValueError("Unrecognized installation.")
    config=base/"config.json"
    if not config.is_file() or not _uninstall_tree_safe(base):
        raise ValueError("Data folder is missing or contains linked files; no data was erased.")
    state=json.loads(config.read_text("utf-8"))
    if not isinstance(state,dict) or not isinstance(state.get("managed",{}),dict):
        raise ValueError("Unrecognized app configuration.")
    managed=state.get("managed",{})
    removed=[];preserved=[]
    # Only game copies actually recorded as created by this manager, with their
    # original SHA-256. Do not remove any game directory or external builds.
    candidates=[]
    for folder,records in managed.items():
        game=Path(folder)
        if not game.is_absolute() or game.name.casefold()!="buildplanner" or not game.is_dir() or linked(game) or any(linked(p) for p in game.parents):
            preserved.append(str(game));continue
        game=game.resolve()
        if game==base or base in game.parents or game in base.parents or game==target or target in game.parents or game in target.parents:
            preserved.append(str(game));continue
        if not isinstance(records,dict):continue
        for name,record in records.items():
            try:
                if clean_name(name)!=name or not name.lower().endswith(".build"):continue
            except (ValueError,TypeError):continue
            copy=game/name
            if not copy.exists() and not linked(copy):continue
            digest=record.get("hash") if isinstance(record,dict) else None
            if linked(copy) or not copy.is_file() or not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest):
                preserved.append(str(copy));continue
            if fingerprint(copy)!=digest:preserved.append(str(copy));continue
            candidates.append((copy,digest))
    # Validate all whitelisted installation destinations first: never follow a
    # linked file or silently delete a directory that happens to have its name.
    for name in (*UPDATE_FILES,*NOTICE_FILES,".installed-revision"):
        p=target/name
        if linked(p) or (p.exists() and not p.is_file()):
            raise ValueError("Unsafe application file: "+str(p))
    cleaned,_,errors=clean_generated_files(target,temp_root)
    removed.extend(str(p) for p in cleaned)
    # A running EXE (including another instance) must not be left holding the
    # app data while it is being removed. Retry transient bootloader locks.
    fd,held_name=tempfile.mkstemp(prefix=".poe-uninstall-",suffix=".exe",dir=target)
    os.close(fd);held=Path(held_name)
    try:
        for attempt in range(20):
            try:os.replace(exe,held);break
            except PermissionError:
                if attempt==19:raise
                time.sleep(.25)
    except OSError:
        held.unlink(missing_ok=True)
        raise
    try:
        for copy,digest in candidates:
            if linked(copy) or not copy.is_file() or fingerprint(copy)!=digest:
                preserved.append(str(copy));continue
            _unlink_retry(copy);removed.append(str(copy))
        shutil.rmtree(base);removed.append(str(base))
    except OSError as exc:
        # Restore the executable if a locked file blocks data removal.
        errors.append(str(exc))
        try:os.replace(held,exe)
        except OSError as restore:errors.append(str(restore))
        return removed,preserved,errors
    try:_unlink_retry(held);removed.append(str(exe))
    except OSError as exc:errors.append(str(exc))
    # Explicit uninstallation also discards identifiable old update rollback
    # directories; unknown or mixed-content folders remain untouched.
    allowed=set(UPDATE_FILES)|set(NOTICE_FILES)|{".installed-revision"}
    for recovery in target.glob(".poe-update-*"):
        try:
            if linked(recovery) or not recovery.is_dir() or not _uninstall_tree_safe(recovery):continue
            children=list(recovery.iterdir())
            if not children or any(p.name not in ("old","new") or not p.is_dir() for p in children):continue
            if any(not p.is_file() or p.name not in allowed for d in children for p in d.iterdir()):continue
            shutil.rmtree(recovery);removed.append(str(recovery))
        except OSError as exc:errors.append(str(exc))
    # If data could not be removed, leave source/scripts for a manual recovery.
    if not base.exists():
        for name in (*UPDATE_FILES,*NOTICE_FILES,".installed-revision"):
            p=target/name
            if p==exe or not p.exists():continue
            try:_unlink_retry(p);removed.append(str(p))
            except OSError as exc:errors.append(str(exc))
        # Remove a duplicate/older app executable in dist, but no other files.
        dist=target/"dist";old_exe=dist/"PoE2BuildManager.exe"
        if not linked(dist) and old_exe.is_file() and not linked(old_exe):
            try:_unlink_retry(old_exe);removed.append(str(old_exe))
            except OSError as exc:errors.append(str(exc))
        if not linked(dist):
            try:dist.rmdir()
            except OSError:pass
        try:target.rmdir();removed.append(str(target))
        except OSError:pass # unrelated user files or Git checkout are kept
    return removed,preserved,errors

def run_uninstall(target,base,pid):
    if os.name!="nt":raise OSError("Windows uninstaller only.")
    expected=Path(os.environ.get("LOCALAPPDATA",Path.home()))/"PoE2BuildManager"
    if Path(base).resolve()!=expected.resolve() or linked(expected):
        raise ValueError("Unexpected app data folder.")
    wait_for_parent(pid)
    target=Path(target)
    native=None
    marker=target/".installed-by-setup"
    if marker.is_file() and not linked(marker):
        try:
            if marker.read_text("ascii").strip()=="PoE2BuildManager":
                candidates=[p for p in target.glob("unins*.exe") if not linked(p) and p.with_suffix(".dat").is_file() and not linked(p.with_suffix(".dat"))]
                if len(candidates)==1:native=candidates[0]
        except (OSError,UnicodeError):pass
    removed,preserved,errors=uninstall_app(target,base)
    if native and not Path(base).exists() and not errors:
        import subprocess
        try:subprocess.run([str(native),"/VERYSILENT","/SUPPRESSMSGBOXES","/NORESTART"],cwd=target.parent,check=True,timeout=90,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        except (OSError,subprocess.SubprocessError) as exc:errors.append(str(exc))
    if errors:
        print("Desinstalacion incompleta / Uninstall incomplete:")
        for error in errors:print(error)
    else:print("Desinstalacion completada / Uninstall complete.")
    print("Elementos retirados / Removed:",len(removed))
    if preserved:
        print("Copias del juego modificadas o no verificables conservadas / Unverified or modified game copies kept:")
        for path in preserved:print(path)
    if Path(target).exists():print("Se conserva la carpeta de instalacion si contiene otros archivos / Installation folder kept if nonempty.")
    return not errors

def remove_uninstall_worker():
    folder=Path(__file__).resolve().parent
    marker=folder/".poe2-uninstall-worker"
    if folder.name.startswith("PoE2Uninstall-") and not linked(folder) and marker.is_file() and not linked(marker):
        try:
            if marker.read_text("ascii").strip()=="PoE2BuildManager":
                Path(__file__).unlink();marker.unlink();folder.rmdir()
        except OSError:pass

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

UPDATE_STEPS = (
    ("Preparar actualización","Prepare update"),
    ("Descargar nueva versión","Download new version"),
    ("Comprobar archivos y pruebas","Check files and tests"),
    ("Compilar ejecutable","Build executable"),
    ("Instalar actualización","Install update"),
)

def update_command(args,timeout,*,cwd=None,log=None,env=None):
    """In GUI mode every subprocess (including cmd.exe) has no console.
    Capture its output for an optional diagnostic panel, not the main screen."""
    import subprocess
    kwargs={"cwd":cwd,"timeout":timeout,"check":False,"text":True,"errors":"replace","env":env}
    if log is not None:
        kwargs.update(stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                      creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    result=subprocess.run(args,**kwargs)
    if log is not None and result.stdout:log(result.stdout[-24000:])
    if result.returncode:raise subprocess.CalledProcessError(result.returncode,args)
    return result.stdout or ""

def perform_update(target,revision,pid,progress,log):
    """Transactional update shared by the console fallback and visual updater."""
    import sys,subprocess
    target=Path(target).resolve()
    if not valid_revision(revision) or not (target/"manager.py").is_file():raise ValueError("Invalid update request.")
    progress(0)
    wait_for_parent(pid)
    git=shutil.which("git")
    if not git:raise OSError("Git for Windows is required.")
    # Pythonw itself might suppress Python test output. Use its console sibling
    # (with CREATE_NO_WINDOW) where present; no command window is shown.
    python=Path(sys.executable)
    if python.name.lower()=="pythonw.exe" and python.with_name("python.exe").is_file():
        python=python.with_name("python.exe")
    with tempfile.TemporaryDirectory(prefix="PoE2Update-") as tmp:
        stage=Path(tmp)/"source"
        progress(1)
        update_command([git,"clone","--depth","1","--single-branch","--branch","develop",UPDATE_REPO,str(stage)],180,log=log,env=dict(os.environ,GIT_TERMINAL_PROMPT="0") if log is not None else None)
        result=subprocess.run([git,"-C",str(stage),"rev-parse","HEAD"],capture_output=True,text=True,errors="replace",check=True,timeout=20,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        actual=result.stdout.strip().lower()
        if actual!=revision.lower():raise ValueError("La rama cambio; vuelve a buscar actualizaciones. / Branch changed; check again.")
        progress(2)
        update_command([str(python),"-m","unittest","-q"],120,cwd=stage,log=log)
        progress(3)
        update_command(["cmd.exe","/d","/c","Crear_EXE.cmd","/quiet"],1200,cwd=stage,log=log)
        progress(4)
        install_update_files(stage,target,actual)
    progress(len(UPDATE_STEPS))

def run_update(target,revision,pid):
    """Console fallback supported for existing installations."""
    import subprocess
    if os.name!="nt":raise OSError("Windows updater only.")
    def stage(i):
        if i<len(UPDATE_STEPS):print(UPDATE_STEPS[i][0]+"...",flush=True)
    perform_update(target,revision,pid,stage,None)
    print("Actualizacion completada. / Update complete.",flush=True)
    try:subprocess.Popen([str(Path(target)/"PoE2BuildManager.exe")],cwd=target)
    except OSError:print("Abre PoE2BuildManager.exe manualmente. / Open the EXE manually.")

def visual_update(target,revision,pid,language,theme,ready):
    """Independent, windowed updater; no Tk calls from the worker thread."""
    import tkinter as tk
    from tkinter import ttk
    import queue,threading,subprocess
    if os.name!="nt":raise OSError("Windows updater only.")
    es=language!="en"
    def l(a,b):return a if es else b
    bg="#101318";panel="#1A2028";tile="#252D38";text="#F1F1F0";muted="#A0AAB8";green="#82D3A7";red="#F2A5AA"
    accent={"gold":"#E5BE76","emerald":"#8CDBBA","violet":"#C6A7F2","crimson":"#F0A5A9"}.get(theme,"#E5BE76")
    root=tk.Tk();root.title(l("Actualizando · Build Manager","Updating · Build Manager"));root.configure(bg=bg)
    root.option_add("*Font",("Segoe UI",10));root.resizable(False,False)
    icon=Path(target)/"app.ico"
    try:root.iconbitmap(default=str(icon))
    except tk.TclError:pass
    width=min(560,root.winfo_screenwidth()-40)
    frame=tk.Frame(root,bg=bg,padx=24,pady=20);frame.pack(fill="both",expand=True)
    top=tk.Frame(frame,bg=bg);top.pack(fill="x")
    emblem=tk.Canvas(top,width=50,height=50,bg=panel,highlightthickness=0)
    emblem.pack(side="left",padx=(0,12))
    emblem.create_polygon(25,5,45,25,25,45,5,25,outline=accent,fill="",width=2)
    emblem.create_polygon(25,13,35,25,25,37,15,25,outline=accent,fill=accent)
    title=tk.Frame(top,bg=bg);title.pack(side="left",fill="x",expand=True)
    tk.Label(title,text="Build Manager",bg=bg,fg=text,font=("Segoe UI",19,"bold"),anchor="w").pack(fill="x")
    subtitle=tk.Label(title,text=l("Actualizando aplicación","Updating application"),fg=muted,bg=bg,anchor="w")
    subtitle.pack(fill="x")
    tk.Frame(frame,bg="#313A47",height=1).pack(fill="x",pady=16)
    status=tk.Label(frame,text=l("Preparando…","Preparing…"),bg=bg,fg=accent,font=("Segoe UI",13,"bold"),anchor="w",wraplength=width-55,justify="left")
    status.pack(fill="x")
    style=ttk.Style(root);style.theme_use("clam")
    style.configure("Update.Horizontal.TProgressbar",background=accent,troughcolor=tile,bordercolor=tile,lightcolor=accent,darkcolor=accent,thickness=8)
    bar=ttk.Progressbar(frame,mode="indeterminate",style="Update.Horizontal.TProgressbar")
    bar.pack(fill="x",pady=(9,14));bar.start(14)
    steps=tk.Frame(frame,bg=panel,padx=14,pady=12);steps.pack(fill="x")
    indicators=[];states=[]
    for i,(spanish,english) in enumerate(UPDATE_STEPS):
        row=tk.Frame(steps,bg=panel);row.pack(fill="x",pady=4)
        marker=tk.Label(row,text="○",fg=muted,bg=panel,width=3,font=("Segoe UI",12,"bold"));marker.pack(side="left")
        tk.Label(row,text=l(spanish,english),bg=panel,fg=text,anchor="w").pack(side="left",fill="x",expand=True)
        state=tk.Label(row,text=l("Pendiente","Pending"),fg=muted,bg=panel);state.pack(side="right")
        indicators.append(marker);states.append(state)
    note=tk.Label(frame,text=l("Tus builds y datos personales se conservan.","Your builds and personal data are preserved."),fg=muted,bg=bg,anchor="w",wraplength=width-55,justify="left")
    note.pack(fill="x",pady=(12,0))
    footer=tk.Frame(frame,bg=bg);footer.pack(fill="x",pady=(13,0))
    logs=[]
    detail=tk.Text(frame,bg=panel,fg=text,wrap="word",height=8,relief="flat",padx=8,pady=7,font=("Consolas",9),state="disabled")
    showing=[False];done=[False];events=queue.Queue();active=[0];opened=[False]
    def toggle_details():
        if showing[0]:
            detail.pack_forget();showing[0]=False;details.config(text=l("Ver detalles","Show details"))
        else:
            detail.pack(fill="both",expand=True,pady=(9,0));showing[0]=True;details.config(text=l("Ocultar detalles","Hide details"))
        root.update_idletasks();root.geometry(f"{width}x{min(root.winfo_reqheight(),root.winfo_screenheight()-70)}")
    details=tk.Button(footer,text=l("Ver detalles","Show details"),bg=tile,fg=muted,activebackground=panel,activeforeground=text,relief="flat",padx=12,pady=8,command=toggle_details)
    details.pack(side="left")
    def reopen():
        if opened[0]:return
        try:
            subprocess.Popen([str(Path(target)/"PoE2BuildManager.exe")],cwd=target)
            opened[0]=True;root.destroy()
        except OSError as exc:note.config(text=str(exc),fg=red)
    action=tk.Button(footer,text=l("Cerrar","Close"),bg=accent,fg=bg,activebackground=text,relief="flat",padx=14,pady=8,state="disabled",command=root.destroy)
    action.pack(side="right")
    def append_log(value):
        logs.append(str(value))
        detail.config(state="normal");detail.insert("end",str(value)+"\n")
        if int(detail.index("end-1c").split(".")[0])>500:detail.delete("1.0","end-500lines")
        detail.see("end");detail.config(state="disabled")
    def set_stage(i):
        active[0]=i
        for n in range(len(UPDATE_STEPS)):
            finished=n<i
            current=n==i
            indicators[n].config(text="✓" if finished else "●" if current else "○",fg=green if finished else accent if current else muted)
            states[n].config(text=l("Listo","Done") if finished else l("En curso","In progress") if current else l("Pendiente","Pending"),fg=green if finished else accent if current else muted)
        if i<len(UPDATE_STEPS):status.config(text=l(*UPDATE_STEPS[i])+f"  ·  {i+1}/{len(UPDATE_STEPS)}")
    def worker():
        try:
            perform_update(target,revision,pid,lambda i:events.put(("progress",i)),lambda value:events.put(("log",value)))
            events.put(("success",None))
        except Exception as exc:events.put(("error",str(exc)))
    def poll():
        try:
            while True:
                kind,value=events.get_nowait()
                if kind=="progress":set_stage(value)
                elif kind=="log":append_log(value)
                elif kind=="success":
                    bar.stop();bar.config(mode="determinate",maximum=100,value=100)
                    status.config(text=l("Actualización completada","Update complete"),fg=green)
                    note.config(text=l("La nueva versión está lista. Se abrirá automáticamente.","The new version is ready. It will open automatically."))
                    done[0]=True;action.config(text=l("Abrir app","Open app"),state="normal",command=reopen)
                    root.after(1600,reopen)
                elif kind=="error":
                    bar.stop();bar.config(mode="determinate",value=0)
                    status.config(text=l("No se pudo completar","Update failed"),fg=red)
                    if active[0]<len(states):
                        indicators[active[0]].config(text="!",fg=red);states[active[0]].config(text=l("Error","Failed"),fg=red)
                    append_log(value)
                    note.config(text=l("No se ha modificado la biblioteca. Consulta el detalle del error; si hay una recuperación pendiente, no borres sus archivos.","The library was not changed. See the error details; if recovery is pending, do not delete recovery files."),fg=red)
                    done[0]=True;action.config(state="normal",text=l("Cerrar","Close"),command=root.destroy)
                    if not showing[0]:toggle_details()
        except queue.Empty:pass
        if not done[0]:root.after(120,poll)
    root.protocol("WM_DELETE_WINDOW",lambda:root.destroy() if done[0] else None)
    root.update_idletasks();height=min(root.winfo_reqheight(),root.winfo_screenheight()-70)
    root.geometry(f"{width}x{height}+{max(0,(root.winfo_screenwidth()-width)//2)}+{max(0,(root.winfo_screenheight()-height)//2)}")
    root.update()
    try:
        import ctypes
        from ctypes import wintypes
        find=ctypes.windll.user32.GetParent;find.argtypes=[wintypes.HWND];find.restype=wintypes.HWND
        hwnd=find(root.winfo_id()) or root.winfo_id()
        flag=ctypes.c_int(1)
        for attr in (20,19):
            if ctypes.windll.dwmapi.DwmSetWindowAttribute(wintypes.HWND(hwnd),attr,ctypes.byref(flag),ctypes.sizeof(flag))==0:break
    except Exception:pass
    # Readiness handshake: the parent only closes once a real window exists.
    Path(ready).write_text("ready",encoding="ascii")
    threading.Thread(target=worker,daemon=True).start();root.after(100,poll);root.mainloop()

APP_VERSION="2.2"
def find_iscc():
    found=shutil.which("ISCC.exe") or shutil.which("iscc")
    if found:return found
    for variable in ("ProgramFiles(x86)","ProgramFiles","LOCALAPPDATA"):
        base=os.environ.get(variable)
        if base:
            for path in (Path(base)/"Inno Setup 6"/"ISCC.exe",Path(base)/"Programs"/"Inno Setup 6"/"ISCC.exe"):
                if path.is_file():return str(path)
    return ""

def installer_script(files,version=APP_VERSION):
    """Inno Setup per-user wizard, app-only native uninstall, no admin."""
    if not re.fullmatch(r"\d+(?:\.\d+){1,2}",version):raise ValueError("Invalid installer version.")
    allowed=set(UPDATE_FILES)|set(NOTICE_FILES)|{".installed-revision",".installed-by-setup"}
    if any(n not in allowed for n in files):raise ValueError("Unexpected installer file.")
    header=fr'''[Setup]
AppId=PoE2BuildManager.AaronML04
AppName=PoE II Build Manager
AppVersion={version}
AppPublisher=AaronML04
DefaultDirName={{localappdata}}\Programs\PoE2BuildManager
DefaultGroupName=PoE II Build Manager
PrivilegesRequired=lowest
WizardStyle=modern
SetupIconFile=app.ico
UninstallDisplayIcon={{app}}\PoE2BuildManager.exe
OutputBaseFilename=PoE2BuildManager-Setup-{version}
Compression=lzma2
SolidCompression=yes
DisableProgramGroupPage=yes
CloseApplications=yes
RestartApplications=no
[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: "desktopicon"; Description: "Desktop shortcut / Acceso directo en escritorio"; Flags: unchecked
[Files]
'''
    lines=[f'Source: "{n}"; DestDir: "{{app}}"; Flags: ignoreversion' for n in files]
    return header+"\n".join(lines)+r'''
[Icons]
Name: "{autoprograms}\PoE II Build Manager"; Filename: "{app}\PoE2BuildManager.exe"
Name: "{autodesktop}\PoE II Build Manager"; Filename: "{app}\PoE2BuildManager.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\PoE2BuildManager.exe"; Description: "Open Build Manager / Abrir Build Manager"; Flags: nowait postinstall skipifsilent
'''

def build_installer(target,output,compiler=None,log=None):
    """Compile the actual EXE plus its update sources into an installer."""
    import subprocess
    target,output=Path(target).resolve(),Path(output).resolve()
    compiler=compiler or find_iscc()
    if not compiler:raise OSError("Inno Setup 6 (ISCC.exe) no está instalado.")
    if not all((target/n).is_file() and not linked(target/n) for n in UPDATE_FILES):raise ValueError("No se encontró la instalación completa.")
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="PoE2Installer-") as tmp:
        stage=Path(tmp);files=list(UPDATE_FILES)+[n for n in NOTICE_FILES if (target/n).is_file() and not linked(target/n)]
        for n in files:shutil.copy2(target/n,stage/n)
        revision=installed_revision(target)
        if revision:
            (stage/".installed-revision").write_text(revision+"\n",encoding="ascii");files.append(".installed-revision")
        (stage/".installed-by-setup").write_text("PoE2BuildManager",encoding="ascii");files.append(".installed-by-setup")
        spec=stage/"Setup.iss";spec.write_text(installer_script(files),encoding="utf-8-sig")
        update_command([str(compiler),"/Q",f"/O{output}",str(spec)],180,cwd=stage,log=log)
    result=output/f"PoE2BuildManager-Setup-{APP_VERSION}.exe"
    if not result.is_file():raise OSError("No se creó el instalador.")
    return result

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
    elif len(sys.argv)==8 and sys.argv[1]=="--update-ui":
        visual_update(sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5],sys.argv[6],sys.argv[7])
    elif len(sys.argv)==5 and sys.argv[1]=="--uninstall":
        success=False
        try:success=run_uninstall(sys.argv[2],sys.argv[3],int(sys.argv[4]))
        except Exception as exc:print("No se pudo completar la desinstalacion / Uninstall failed:",exc)
        finally:remove_uninstall_worker()
        try:input("Pulsa Enter para cerrar / Press Enter to close...")
        except EOFError:pass
        sys.exit(0 if success else 1)
    elif len(sys.argv)==4 and sys.argv[1]=="--build-installer":
        print(build_installer(sys.argv[2],sys.argv[3]))
    elif len(sys.argv)==4 and sys.argv[1]=="--install-exe":
        source,target=Path(sys.argv[2]),Path(sys.argv[3])
        if not source.is_file() or source.name!="PoE2BuildManager.exe" or target.name!="PoE2BuildManager.exe" or linked(target):
            sys.exit("Invalid executable.")
        fd,tmp=tempfile.mkstemp(prefix=".poe-exe-",dir=target.parent)
        os.close(fd)
        try:
            shutil.copy2(source,tmp);os.replace(tmp,target)
        finally:
            Path(tmp).unlink(missing_ok=True)
    else:
        sys.exit("Use the Build Manager application.")
