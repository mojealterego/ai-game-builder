"""Read-only, deterministic Unity project discovery adapter."""
from __future__ import annotations
import hashlib, os, re
from pathlib import Path
from typing import Any

MAX_FILES = 50000
MAX_TEXT_BYTES = 2 * 1024 * 1024
ASSET_TYPES = {
    ".unity":"scene", ".prefab":"prefab", ".cs":"script", ".mat":"material",
    ".png":"texture", ".jpg":"texture", ".jpeg":"texture", ".tga":"texture",
    ".psd":"texture", ".tif":"texture", ".tiff":"texture", ".exr":"texture",
    ".hdr":"texture", ".asset":"asset", ".fbx":"model", ".obj":"model",
    ".gltf":"model", ".glb":"model", ".wav":"audio", ".mp3":"audio", ".ogg":"audio"
}
GUID_LINE = re.compile(r"(?m)^guid:\s*([0-9a-fA-F]{32})\s*$")
GUID_REF = re.compile(r"(?<![0-9a-fA-F])([0-9a-fA-F]{32})(?![0-9a-fA-F])")

def _failure(message: str, status: str = "Error") -> dict[str, Any]:
    return {"valid":False,"status":status,"errors":[message],"warnings":[],"assets":[],"stats":{}}

def _within(root: Path, path: Path) -> bool:
    try: path.relative_to(root); return True
    except ValueError: return False

def _walk(root: Path):
    count = 0
    for current, dirs, names in os.walk(root, topdown=True, followlinks=False):
        base = Path(current)
        safe_dirs = []
        for name in sorted(dirs):
            candidate = base / name
            if candidate.is_symlink():
                if not _within(root, candidate.resolve(strict=False)):
                    raise ValueError(f"Symlink katalogu poza projektem: {candidate.relative_to(root).as_posix()}")
                continue
            safe_dirs.append(name)
        dirs[:] = safe_dirs
        for name in sorted(names):
            path = base/name
            if path.is_symlink():
                if not _within(root, path.resolve(strict=False)):
                    raise ValueError(f"Symlink poza katalogiem projektu: {path.relative_to(root).as_posix()}")
                continue
            if path.is_file():
                count += 1
                if count > MAX_FILES: raise ValueError(f"Projekt przekracza limit {MAX_FILES} plików.")
                yield path

def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024*1024): digest.update(chunk)
    return digest.hexdigest()

def _guid(meta: Path) -> str | None:
    try:
        if meta.stat().st_size > MAX_TEXT_BYTES: return None
        match = GUID_LINE.search(meta.read_text(encoding="utf-8"))
        return match.group(1).lower() if match else None
    except (OSError, UnicodeError): return None

def inspect_unity_project(root_value: Any) -> dict[str, Any]:
    """Inventory a Unity project without modifying it or executing its contents."""
    if not isinstance(root_value,str) or not root_value.strip(): return _failure("root musi być niepustą ścieżką tekstową.")
    try:
        root = Path(root_value).expanduser().resolve(strict=True)
        if not root.is_dir(): return _failure("root nie jest katalogiem.")
        required = ("Assets","Packages","ProjectSettings")
        missing = [n for n in required if not (root/n).is_dir()]
        if missing:
            return {"valid":False,"status":"Incomplete","errors":["Brak wymaganych katalogów: "+", ".join(missing)],"warnings":[],"assets":[],"stats":{"missing_directories":missing}}
        for name in required:
            path=root/name
            if path.is_symlink() or not _within(root,path.resolve(strict=True)): return _failure(f"Katalog {name} wskazuje poza korzeń projektu.")
        files=list(_walk(root))
    except (OSError,RuntimeError,ValueError) as exc: return _failure(f"Nie można bezpiecznie odczytać projektu: {exc}")
    warnings=[]; version=None
    vf=root/"ProjectSettings"/"ProjectVersion.txt"
    if vf.is_file() and not vf.is_symlink():
        try:
            match=re.search(r"(?m)^m_EditorVersion:\s*(\S+)\s*$",vf.read_text(encoding="utf-8"))
            version=match.group(1) if match else None
        except (OSError,UnicodeError): warnings.append("Nie można odczytać ProjectVersion.txt.")
    else: warnings.append("Brak ProjectSettings/ProjectVersion.txt; wersja Unity jest nieznana.")
    owners={}
    for path in files:
        if path.name.endswith(".meta"):
            guid=_guid(path)
            if guid: owners.setdefault(guid,[]).append(path.relative_to(root).as_posix()[:-5])
    conflicts={k:sorted(v) for k,v in owners.items() if len(v)>1}
    assets=[]; missing_refs=[]
    for path in files:
        if path.name.endswith(".meta"): continue
        rel=path.relative_to(root).as_posix(); kind=ASSET_TYPES.get(path.suffix.lower())
        try:
            if kind:
                assets.append({"path":rel,"uri":"unity://asset/"+rel,"type":kind,"guid":_guid(path.with_name(path.name+".meta")),"size_bytes":path.stat().st_size,"sha256":_hash(path),"validation":"valid"})
            if path.suffix.lower() in {".unity",".prefab",".asset",".mat",".controller",".anim"} and path.stat().st_size<=MAX_TEXT_BYTES:
                content=path.read_text(encoding="utf-8")
                for ref in sorted(set(x.lower() for x in GUID_REF.findall(content))):
                    if ref not in owners: missing_refs.append({"source":rel,"guid":ref})
        except (OSError,UnicodeError) as exc: warnings.append(f"Nie można odczytać {rel}: {exc.__class__.__name__}.")
    assets.sort(key=lambda x:x["path"].casefold())
    missing_refs.sort(key=lambda x:(x["source"],x["guid"]))
    return {"valid":not conflicts,"status":"Success" if not conflicts else "Error","errors":["Wykryto konflikty GUID."] if conflicts else [],
      "warnings":warnings,"project":{"root_name":root.name,"unity_version":version,"read_only":True},"assets":assets,
      "integrity":{"guid_conflicts":conflicts,"missing_references":missing_refs},
      "stats":{"file_count":len(files),"asset_count":len(assets),"scene_count":sum(x["type"]=="scene" for x in assets),
       "prefab_count":sum(x["type"]=="prefab" for x in assets),"script_count":sum(x["type"]=="script" for x in assets),
       "guid_count":len(owners),"missing_reference_count":len(missing_refs)}}

def plan_unity_changes(root_value: Any, operations: Any) -> dict[str, Any]:
    """Validate an Assets-only change proposal; never execute it."""
    if not isinstance(operations,list) or not operations: return {"valid":False,"status":"Error","errors":["operations musi być niepustą tablicą."],"plan":[],"executed":False}
    inventory=inspect_unity_project(root_value)
    if "project" not in inventory or not inventory.get("valid"): return {"valid":False,"status":"Error","errors":["Projekt Unity jest nieprawidłowy, niekompletny lub ma konflikty GUID."],"plan":[],"executed":False}
    known={x["path"] for x in inventory["assets"]}; plan=[]; errors=[]
    for i,item in enumerate(operations):
        if not isinstance(item,dict) or set(item)-{"action","path","content_sha256"}:
            errors.append(f"operations[{i}] ma nieprawidłowy kształt."); continue
        action,path=item.get("action"),item.get("path")
        if action not in {"create_asset","replace_asset","remove_asset"}:
            errors.append(f"operations[{i}].action jest niedozwolone."); continue
        if not isinstance(path,str) or not path or path.startswith(("/","\\")) or "\\" in path or ".." in Path(path).parts:
            errors.append(f"operations[{i}].path jest niebezpieczna."); continue
        if not path.startswith("Assets/"): errors.append(f"operations[{i}] może dotyczyć wyłącznie Assets/."); continue
        exists=path in known
        if (action=="create_asset" and exists) or (action!="create_asset" and not exists):
            errors.append(f"operations[{i}] ma konflikt ze stanem istniejącego assetu."); continue
        if action!="remove_asset" and (not isinstance(item.get("content_sha256"),str) or not re.fullmatch(r"[0-9a-f]{64}",item["content_sha256"])):
            errors.append(f"operations[{i}].content_sha256 musi być SHA-256."); continue
        plan.append({"action":action,"path":path,"current_state":"exists" if exists else "absent","execution":"not_performed"})
    return {"valid":not errors,"status":"Success" if not errors else "Error","errors":errors,"plan":plan,"executed":False}
