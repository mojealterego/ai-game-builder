"""Read-only, deterministic Unity project discovery adapter."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from pathlib import Path, PurePosixPath
from typing import Any, Iterator

MAX_FILES = 50_000
MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_ASSET_BYTES = 512 * 1024 * 1024
MAX_SCAN_SECONDS = 30.0
MAX_PLAN_OPERATIONS = 1000
ASSET_TYPES = {
    ".unity": "scene", ".prefab": "prefab", ".cs": "script", ".mat": "material",
    ".png": "texture", ".jpg": "texture", ".jpeg": "texture", ".tga": "texture",
    ".psd": "texture", ".tif": "texture", ".tiff": "texture", ".exr": "texture",
    ".hdr": "texture", ".asset": "asset", ".fbx": "model", ".obj": "model",
    ".gltf": "model", ".glb": "model", ".wav": "audio", ".mp3": "audio",
    ".ogg": "audio",
}
GUID_LINE = re.compile(r"(?m)^guid:\s*([0-9a-fA-F]{32})\s*$")
GUID_REF = re.compile(r"\\bguid:\\s*([0-9a-fA-F]{32})\\b", re.IGNORECASE)


def _failure(message: str, status: str = "Error") -> dict[str, Any]:
    return {"valid": False, "status": status, "errors": [message], "warnings": [], "assets": [], "stats": {}}


def _within(root: Path, path: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _raise_walk_error(error: OSError) -> None:
    raise error


def _check_deadline(deadline: float) -> None:
    if time.monotonic() > deadline:
        raise TimeoutError("Przekroczono limit czasu inwentaryzacji projektu Unity.")


def _walk(root: Path, deadline: float) -> Iterator[Path]:
    count = 0
    for current, dirs, names in os.walk(root, topdown=True, followlinks=False, onerror=_raise_walk_error):
        _check_deadline(deadline)
        base = Path(current)
        safe_dirs: list[str] = []
        for name in sorted(dirs):
            candidate = base / name
            if candidate.is_symlink():
                resolved = candidate.resolve(strict=False)
                if not _within(root, resolved):
                    raise ValueError(f"Symlink katalogu poza projektem: {candidate.relative_to(root).as_posix()}")
                continue
            safe_dirs.append(name)
        dirs[:] = safe_dirs
        for name in sorted(names):
            _check_deadline(deadline)
            path = base / name
            if path.is_symlink():
                resolved = path.resolve(strict=False)
                if not _within(root, resolved):
                    raise ValueError(f"Symlink poza katalogiem projektu: {path.relative_to(root).as_posix()}")
                continue
            if path.is_file():
                count += 1
                if count > MAX_FILES:
                    raise ValueError(f"Projekt przekracza limit {MAX_FILES} plików.")
                yield path


def _hash(path: Path, deadline: float) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            _check_deadline(deadline)
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _guid(meta: Path) -> str | None:
    try:
        if meta.stat().st_size > MAX_TEXT_BYTES:
            return None
        match = GUID_LINE.search(meta.read_text(encoding="utf-8"))
        return match.group(1).lower() if match else None
    except (OSError, UnicodeError):
        return None


def _project_root(root_value: Any) -> Path:
    if not isinstance(root_value, str) or not root_value.strip():
        raise ValueError("root musi być niepustą ścieżką tekstową.")
    supplied = Path(root_value).expanduser().absolute()
    if supplied.is_symlink():
        raise ValueError("Korzeń projektu nie może być dowiązaniem symbolicznym.")
    root = supplied.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("root nie jest katalogiem.")
    required = ("Assets", "Packages", "ProjectSettings")
    missing = [name for name in required if not (root / name).is_dir()]
    if missing:
        raise FileNotFoundError("Brak wymaganych katalogów: " + ", ".join(missing))
    for name in required:
        path = root / name
        if path.is_symlink() or not _within(root, path.resolve(strict=True)):
            raise ValueError(f"Katalog {name} wskazuje poza korzeń projektu.")
    return root


def inspect_unity_project(root_value: Any) -> dict[str, Any]:
    """Inventory a Unity project without modifying it or executing its contents."""
    try:
        root = _project_root(root_value)
        deadline = time.monotonic() + MAX_SCAN_SECONDS
        files = list(_walk(root, deadline))
    except FileNotFoundError as exc:
        message = str(exc)
        if message.startswith("Brak wymaganych katalogów:"):
            missing = message.removeprefix("Brak wymaganych katalogów: ").split(", ")
            return {
                "valid": False, "status": "Incomplete", "errors": [message],
                "warnings": [], "assets": [], "stats": {"missing_directories": missing},
            }
        return _failure(f"Nie można bezpiecznie odczytać projektu: {message}")
    except (OSError, RuntimeError, ValueError) as exc:
        return _failure(f"Nie można bezpiecznie odczytać projektu: {exc}")

    warnings: list[str] = []
    version = None
    version_file = root / "ProjectSettings" / "ProjectVersion.txt"
    if version_file.is_file() and not version_file.is_symlink():
        try:
            if version_file.stat().st_size > MAX_TEXT_BYTES:
                warnings.append("ProjectVersion.txt przekracza limit odczytu tekstu.")
            else:
                match = re.search(
                    r"(?m)^m_EditorVersion:\s*(\S+)\s*$",
                    version_file.read_text(encoding="utf-8"),
                )
                version = match.group(1) if match else None
        except (OSError, UnicodeError):
            warnings.append("Nie można odczytać ProjectVersion.txt.")
    else:
        warnings.append("Brak ProjectSettings/ProjectVersion.txt; wersja Unity jest nieznana.")

    dependencies: list[dict[str, str | None]] = []
    manifest_path = root / "Packages" / "manifest.json"
    lock_path = root / "Packages" / "packages-lock.json"
    requested: dict[str, str] = {}
    resolved: dict[str, dict[str, Any]] = {}
    if manifest_path.is_file() and not manifest_path.is_symlink():
        try:
            if manifest_path.stat().st_size > MAX_TEXT_BYTES:
                warnings.append("Packages/manifest.json przekracza limit odczytu tekstu.")
            else:
                manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
                package_values = manifest_data.get("dependencies") if isinstance(manifest_data, dict) else None
                if not isinstance(package_values, dict):
                    warnings.append("Packages/manifest.json nie zawiera obiektu dependencies.")
                else:
                    for package_name, package_version in package_values.items():
                        if isinstance(package_name, str) and isinstance(package_version, str):
                            requested[package_name] = package_version
                        else:
                            warnings.append("Packages/manifest.json zawiera nieprawidłową zależność.")
        except (OSError, UnicodeError, json.JSONDecodeError):
            warnings.append("Nie można poprawnie odczytać Packages/manifest.json.")
    else:
        warnings.append("Brak Packages/manifest.json; zależności pakietów są nieznane.")
    if lock_path.is_file() and not lock_path.is_symlink():
        try:
            if lock_path.stat().st_size > MAX_TEXT_BYTES:
                warnings.append("Packages/packages-lock.json przekracza limit odczytu tekstu.")
            else:
                lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
                lock_values = lock_data.get("dependencies") if isinstance(lock_data, dict) else None
                if isinstance(lock_values, dict):
                    resolved = {
                        name: value for name, value in lock_values.items()
                        if isinstance(name, str) and isinstance(value, dict)
                    }
                else:
                    warnings.append("Packages/packages-lock.json nie zawiera obiektu dependencies.")
        except (OSError, UnicodeError, json.JSONDecodeError):
            warnings.append("Nie można poprawnie odczytać Packages/packages-lock.json.")
    for package_name in sorted(set(requested) | set(resolved)):
        lock_entry = resolved.get(package_name, {})
        resolved_version = lock_entry.get("version") if isinstance(lock_entry.get("version"), str) else None
        source = lock_entry.get("source") if isinstance(lock_entry.get("source"), str) else None
        dependencies.append({
            "name": package_name, "requested": requested.get(package_name),
            "resolved": resolved_version, "source": source,
        })

    owners: dict[str, list[str]] = {}
    for path in files:
        try:
            _check_deadline(deadline)
        except TimeoutError as exc:
            return _failure(str(exc))
        if path.name.endswith(".meta"):
            guid = _guid(path)
            if guid:
                owners.setdefault(guid, []).append(path.relative_to(root).as_posix()[:-5])
    conflicts = {key: sorted(value) for key, value in owners.items() if len(value) > 1}

    assets: list[dict[str, Any]] = []
    missing_refs: list[dict[str, str]] = []
    unknown_types: dict[str, int] = {}
    for path in files:
        try:
            _check_deadline(deadline)
        except TimeoutError as exc:
            return _failure(str(exc))
        if path.name.endswith(".meta"):
            continue
        relative = path.relative_to(root).as_posix()
        kind = ASSET_TYPES.get(path.suffix.lower())
        if relative.startswith("Assets/") and not path.name.endswith(".meta") and not kind:
            extension = path.suffix.lower() or "<no-extension>"
            unknown_types[extension] = unknown_types.get(extension, 0) + 1
        try:
            size = path.stat().st_size
            if kind:
                if size > MAX_ASSET_BYTES:
                    warnings.append(f"Asset {relative} przekracza limit hashowania {MAX_ASSET_BYTES} B.")
                    digest = None
                    validation = "size_limit_exceeded"
                else:
                    digest = _hash(path, deadline)
                    validation = "valid"
                assets.append({
                    "path": relative, "uri": "unity://asset/" + relative, "type": kind,
                    "guid": _guid(path.with_name(path.name + ".meta")),
                    "size_bytes": size, "sha256": digest, "validation": validation,
                })
            if path.suffix.lower() in {".unity", ".prefab", ".asset", ".mat", ".controller", ".anim"}:
                if size > MAX_TEXT_BYTES:
                    warnings.append(f"Nie skanowano referencji GUID w {relative}: plik przekracza limit tekstu.")
                else:
                    content = path.read_text(encoding="utf-8")
                    for reference in sorted(set(value.lower() for value in GUID_REF.findall(content))):
                        if reference not in owners:
                            missing_refs.append({"source": relative, "guid": reference})
        except TimeoutError as exc:
            return _failure(str(exc))
        except (OSError, UnicodeError) as exc:
            warnings.append(f"Nie można odczytać {relative}: {exc.__class__.__name__}.")

    assets.sort(key=lambda item: (item["path"].casefold(), item["path"]))
    missing_refs.sort(key=lambda item: (item["source"], item["guid"]))
    return {
        "valid": not conflicts,
        "status": "Success" if not conflicts else "Error",
        "errors": ["Wykryto konflikty GUID."] if conflicts else [],
        "warnings": sorted(set(warnings)),
        "project": {"root_name": root.name, "unity_version": version, "read_only": True},
        "assets": assets,
        "dependencies": dependencies,
        "unknown_asset_types": [
            {"extension": extension, "count": count}
            for extension, count in sorted(unknown_types.items())
        ],
        "integrity": {"guid_conflicts": conflicts, "missing_references": missing_refs},
        "stats": {
            "file_count": len(files), "asset_count": len(assets),
            "scene_count": sum(item["type"] == "scene" for item in assets),
            "prefab_count": sum(item["type"] == "prefab" for item in assets),
            "script_count": sum(item["type"] == "script" for item in assets),
            "guid_count": len(owners), "missing_reference_count": len(missing_refs),
        },
    }


def _validated_asset_path(root: Path, relative: Any) -> tuple[Path | None, str | None]:
    if not isinstance(relative, str) or not relative or "\x00" in relative:
        return None, "path musi być niepustym tekstem bez NUL."
    if relative.startswith(("/", "\\\\")) or "\\" in relative:
        return None, "path musi być względną ścieżką POSIX."
    if any(ord(character) < 32 or ord(character) == 127 for character in relative):
        return None, "path zawiera niedozwolone znaki sterujące."
    pure = PurePosixPath(relative)
    parts = pure.parts
    if not parts or pure.is_absolute() or any(part in {"", ".", ".."} for part in parts):
        return None, "path zawiera niedozwolony segment."
    if pure.as_posix() != relative:
        return None, "path musi być kanoniczną ścieżką POSIX."
    if parts[0] != "Assets" or len(parts) < 2:
        return None, "operacje mogą dotyczyć wyłącznie ścieżek Assets/."
    candidate = root
    for part in parts:
        candidate = candidate / part
        if candidate.is_symlink():
            return None, "path nie może przechodzić przez dowiązanie symboliczne."
    resolved = candidate.resolve(strict=False)
    if not _within(root, resolved):
        return None, "path wskazuje poza korzeń projektu."
    return candidate, None


def plan_unity_changes(root_value: Any, operations: Any) -> dict[str, Any]:
    """Validate an Assets-only change proposal; never execute it."""
    if not isinstance(operations, list) or not operations:
        return {
            "valid": False, "status": "Error", "errors": ["operations musi być niepustą tablicą."],
            "plan": [], "executed": False,
        }
    if len(operations) > MAX_PLAN_OPERATIONS:
        return {
            "valid": False, "status": "Error",
            "errors": [f"Plan przekracza limit {MAX_PLAN_OPERATIONS} operacji."],
            "plan": [], "executed": False,
        }
    try:
        root = _project_root(root_value)
        deadline = time.monotonic() + MAX_SCAN_SECONDS
        files = list(_walk(root, deadline))
    except (OSError, RuntimeError, ValueError) as exc:
        return {
            "valid": False, "status": "Error",
            "errors": [f"Projekt Unity jest nieprawidłowy lub niekompletny: {exc}"],
            "plan": [], "executed": False,
        }
    known_files = {path.relative_to(root).as_posix() for path in files}
    plan: list[dict[str, str]] = []
    errors: list[str] = []
    seen: set[str] = set()

    for index, item in enumerate(operations):
        try:
            _check_deadline(deadline)
        except TimeoutError as exc:
            return {
                "valid": False, "status": "Error", "errors": [str(exc)],
                "plan": [], "executed": False,
            }
        if not isinstance(item, dict) or set(item) - {"action", "path", "content_sha256"}:
            errors.append(f"operations[{index}] ma nieprawidłowy kształt.")
            continue
        action = item.get("action")
        if action not in {"create_asset", "replace_asset", "remove_asset"}:
            errors.append(f"operations[{index}].action jest niedozwolone.")
            continue
        candidate, path_error = _validated_asset_path(root, item.get("path"))
        if path_error or candidate is None:
            errors.append(f"operations[{index}].path: {path_error}")
            continue
        relative = candidate.relative_to(root).as_posix()
        if relative in seen:
            errors.append(f"operations[{index}] powtarza ścieżkę {relative}.")
            continue
        seen.add(relative)
        exists = relative in known_files
        if (action == "create_asset" and exists) or (action != "create_asset" and not exists):
            errors.append(f"operations[{index}] ma konflikt ze stanem istniejącego pliku.")
            continue
        if action != "remove_asset":
            digest = item.get("content_sha256")
            if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
                errors.append(f"operations[{index}].content_sha256 musi być SHA-256.")
                continue
        plan.append({
            "action": action, "path": relative,
            "current_state": "exists" if exists else "absent",
            "execution": "not_performed",
        })

    report_payload = {
        "report_version": "1",
        "project": root.name,
        "errors": errors,
        "plan": plan,
        "executed": False,
    }
    canonical_report = json.dumps(
        report_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return {
        "valid": not errors,
        "status": "Success" if not errors else "Error",
        "errors": errors,
        "plan": plan,
        "executed": False,
        "report_version": "1",
        "plan_sha256": hashlib.sha256(canonical_report).hexdigest(),
    }


class FilesystemUnityProjectAdapter:
    """Concrete, read-only filesystem adapter implementing the Unity project port."""

    def inspect_project(self, root: str) -> dict[str, Any]:
        return inspect_unity_project(root)

    def plan_changes(self, root: str, operations: list[dict[str, Any]]) -> dict[str, Any]:
        return plan_unity_changes(root, operations)
