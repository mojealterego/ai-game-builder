"""Pure domain validators. No filesystem, network, engine, or model side effects."""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from collections import deque
from typing import Any


_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_ASSET_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
MAX_NARRATIVE_NODES = 50_000
MAX_NARRATIVE_EDGES = 50_000
MAX_PROVENANCE_ENTRY_BYTES = 1 * 1024 * 1024
_ALLOWED_NODE_KINDS = {"start", "scene", "ending"}
_ALLOWED_NORMAL_CONVENTIONS = {"opengl", "directx"}


def _is_number(value: Any) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, ValueError):
        return False


def _positive_number(data: dict[str, Any], key: str, errors: list[str], *, allow_zero: bool = False) -> float | None:
    value = data.get(key)
    valid = _is_number(value) and (float(value) >= 0 if allow_zero else float(value) > 0)
    if not valid:
        comparator = "nieujemną" if allow_zero else "dodatnią"
        errors.append(f"{key} musi być liczbą {comparator} i skończoną.")
        return None
    return float(value)


def _utilization_percent(usage: float | None, budget: float | None) -> float | None:
    if usage is None or budget is None or budget <= 0:
        return None
    percentage = (usage / budget) * 100.0
    if not math.isfinite(percentage):
        return None
    return round(percentage, 2)


def validate_narrative_graph(payload: Any) -> dict[str, Any]:
    """Validate graph integrity and structural reachability (not SMT condition solving)."""
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Wejście musi być obiektem JSON."], "warnings": [], "stats": {}}
    unknown_root = set(payload) - {"start_node", "nodes", "edges"}
    if unknown_root:
        errors.extend(f"Nieznane pole grafu: {key!r}." for key in sorted(unknown_root, key=repr))

    raw_nodes = payload.get("nodes")
    raw_edges = payload.get("edges", [])
    if not isinstance(raw_nodes, list) or not raw_nodes:
        return {"valid": False, "errors": ["nodes musi być niepustą tablicą."], "warnings": [], "stats": {}}
    if not isinstance(raw_edges, list):
        return {"valid": False, "errors": ["edges musi być tablicą."], "warnings": [], "stats": {}}
    if len(raw_nodes) > MAX_NARRATIVE_NODES:
        return {
            "valid": False,
            "errors": [f"nodes przekracza limit {MAX_NARRATIVE_NODES}."],
            "warnings": [],
            "stats": {"node_count": len(raw_nodes), "edge_count": len(raw_edges)},
        }
    if len(raw_edges) > MAX_NARRATIVE_EDGES:
        return {
            "valid": False,
            "errors": [f"edges przekracza limit {MAX_NARRATIVE_EDGES}."],
            "warnings": [],
            "stats": {"node_count": len(raw_nodes), "edge_count": len(raw_edges)},
        }

    nodes: dict[str, str] = {}
    for index, node in enumerate(raw_nodes):
        if not isinstance(node, dict):
            errors.append(f"nodes[{index}] musi być obiektem.")
            continue
        unknown_node = set(node) - {"id", "kind"}
        if unknown_node:
            errors.append(f"nodes[{index}] zawiera nieznane pola: {', '.join(sorted(unknown_node, key=repr))}.")
        node_id = node.get("id")
        kind = node.get("kind", "scene")
        if not isinstance(node_id, str) or len(node_id) > 128 or _ASSET_ID_RE.fullmatch(node_id) is None:
            errors.append(f"nodes[{index}].id musi być kanonicznym identyfikatorem do 128 znaków.")
            continue
        if node_id in nodes:
            errors.append(f"Zduplikowany identyfikator węzła: {node_id}.")
            continue
        if not isinstance(kind, str) or kind not in _ALLOWED_NODE_KINDS:
            errors.append(f"Węzeł {node_id} ma nieobsługiwany kind: {kind!r}.")
            continue
        nodes[node_id] = kind

    adjacency: dict[str, set[str]] = {node_id: set() for node_id in nodes}
    for index, edge in enumerate(raw_edges):
        if not isinstance(edge, dict):
            errors.append(f"edges[{index}] musi być obiektem.")
            continue
        unknown_edge = set(edge) - {"source", "target"}
        if unknown_edge:
            errors.append(f"edges[{index}] zawiera nieznane pola: {', '.join(sorted(unknown_edge, key=repr))}.")
        source = edge.get("source")
        target = edge.get("target")
        if not isinstance(source, str) or len(source) > 128 or _ASSET_ID_RE.fullmatch(source) is None or source not in nodes:
            errors.append(f"edges[{index}].source wskazuje nieznany węzeł lub ma niekanoniczne ID.")
            continue
        if not isinstance(target, str) or len(target) > 128 or _ASSET_ID_RE.fullmatch(target) is None or target not in nodes:
            errors.append(f"edges[{index}].target wskazuje nieznany węzeł lub ma niekanoniczne ID.")
            continue
        adjacency[source].add(target)

    explicit_start = payload.get("start_node")
    if "start_node" in payload and not isinstance(explicit_start, str):
        errors.append("start_node musi być tekstowym identyfikatorem.")
    start_nodes = [node_id for node_id, kind in nodes.items() if kind == "start"]
    if explicit_start is not None:
        if (
            not isinstance(explicit_start, str)
            or len(explicit_start) > 128
            or _ASSET_ID_RE.fullmatch(explicit_start) is None
            or explicit_start not in nodes
        ):
            errors.append("start_node musi wskazywać istniejący węzeł kanonicznym identyfikatorem.")
            start_id = None
        else:
            start_id = explicit_start
            if nodes[start_id] != "start":
                errors.append("start_node musi wskazywać węzeł kind=start.")
    elif len(start_nodes) == 1:
        start_id = start_nodes[0]
    else:
        start_id = None
        errors.append("Graf musi mieć dokładnie jeden węzeł kind=start lub poprawne start_node.")

    reachable: set[str] = set()
    if start_id is not None and start_id in adjacency:
        pending = deque([start_id])
        while pending:
            current = pending.popleft()
            if current in reachable:
                continue
            reachable.add(current)
            pending.extend(adjacency[current] - reachable)

    unreachable = sorted(set(nodes) - reachable)
    if unreachable:
        errors.append("Nieosiągalne węzły: " + ", ".join(unreachable) + ".")

    reachable_endings = sorted(node_id for node_id in reachable if nodes[node_id] == "ending")
    if not reachable_endings:
        errors.append("Graf nie zawiera osiągalnego zakończenia.")

    dead_ends = sorted(
        node_id for node_id in reachable
        if nodes[node_id] != "ending" and not adjacency[node_id]
    )
    if dead_ends:
        errors.append("Martwe zaułki (węzły bez wyjścia i bez kind=ending): " + ", ".join(dead_ends) + ".")

    if not errors:
        warnings.append("Warunki krawędzi są traktowane jako nieinterpretowane metadane; walidacja SMT/Z3 nie jest częścią tego rdzenia.")

    return {
        "valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "stats": {
            "node_count": len(nodes),
            "edge_count": sum(len(targets) for targets in adjacency.values()),
            "reachable_count": len(reachable),
            "ending_count": len(reachable_endings),
            "reachable_endings": reachable_endings,
        },
    }


def validate_world_sector(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Wejście musi być obiektem JSON."], "metrics": {}}

    sector_id = payload.get("sector_id")
    if not isinstance(sector_id, str) or _ASSET_ID_RE.fullmatch(sector_id) is None:
        errors.append("sector_id musi być kanonicznym identyfikatorem IR do 128 znaków.")

    numeric_keys = ("texture_budget_mb", "texture_usage_mb", "geometry_budget_mb", "geometry_usage_mb")
    values = {key: _positive_number(payload, key, errors, allow_zero=key.endswith("usage_mb")) for key in numeric_keys}
    for budget_key, usage_key in (("texture_budget_mb", "texture_usage_mb"), ("geometry_budget_mb", "geometry_usage_mb")):
        budget, usage = values[budget_key], values[usage_key]
        if budget is not None and usage is not None and usage > budget:
            errors.append(f"{usage_key} przekracza {budget_key}.")

    npc_count = payload.get("active_npc_count")
    npc_limit = payload.get("max_active_npc_count")
    for key, value in (("active_npc_count", npc_count), ("max_active_npc_count", npc_limit)):
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            errors.append(f"{key} musi być nieujemną liczbą całkowitą.")
    if isinstance(npc_count, int) and not isinstance(npc_count, bool) and isinstance(npc_limit, int) and not isinstance(npc_limit, bool) and npc_count > npc_limit:
        errors.append("active_npc_count przekracza max_active_npc_count.")

    seed = payload.get("deterministic_seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        errors.append("deterministic_seed musi być liczbą całkowitą.")

    return {
        "valid": not errors,
        "errors": errors,
        "metrics": {
            "texture_utilization_percent": _utilization_percent(
                values["texture_usage_mb"], values["texture_budget_mb"]
            ),
            "geometry_utilization_percent": _utilization_percent(
                values["geometry_usage_mb"], values["geometry_budget_mb"]
            ),
            "active_npc_count": npc_count if isinstance(npc_count, int) and not isinstance(npc_count, bool) else None,
        },
    }


def validate_android_profile(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Wejście musi być obiektem JSON."], "frame_budget_ms": None}

    profile_id = payload.get("profile_id")
    if not isinstance(profile_id, str) or _ASSET_ID_RE.fullmatch(profile_id) is None:
        errors.append("profile_id musi być kanonicznym identyfikatorem IR do 128 znaków.")

    target_fps = payload.get("target_fps")
    if not isinstance(target_fps, int) or isinstance(target_fps, bool) or target_fps not in (30, 60, 90, 120):
        errors.append("target_fps musi należeć do zbioru 30, 60, 90, 120.")
        frame_budget = None
    else:
        frame_budget = 1000.0 / target_fps

    cpu_ms = _positive_number(payload, "cpu_frame_ms", errors, allow_zero=True)
    gpu_ms = _positive_number(payload, "gpu_frame_ms", errors, allow_zero=True)
    ram_mb = _positive_number(payload, "ram_budget_mb", errors)
    texture_mb = _positive_number(payload, "texture_budget_mb", errors, allow_zero=True)
    thermal_headroom = payload.get("thermal_headroom_percent")
    if not _is_number(thermal_headroom) or not 0 <= float(thermal_headroom) <= 100:
        errors.append("thermal_headroom_percent musi należeć do przedziału 0–100.")

    if frame_budget is not None:
        if cpu_ms is not None and cpu_ms > frame_budget:
            errors.append("cpu_frame_ms przekracza budżet klatki dla target_fps.")
        if gpu_ms is not None and gpu_ms > frame_budget:
            errors.append("gpu_frame_ms przekracza budżet klatki dla target_fps.")
    if ram_mb is not None and texture_mb is not None and texture_mb > ram_mb:
        errors.append("texture_budget_mb nie może przekraczać ram_budget_mb.")

    return {"valid": not errors, "errors": errors, "frame_budget_ms": round(frame_budget, 3) if frame_budget is not None else None}


def preflight_asset(payload: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Wejście musi być obiektem JSON."], "warnings": []}

    for key in ("normal_map_converted", "hero_asset", "human_reviewed", "rig_validated"):
        if key in payload and not isinstance(payload[key], bool):
            errors.append(f"{key} musi być wartością boolean.")

    asset_id = payload.get("asset_id")
    if not isinstance(asset_id, str) or _ASSET_ID_RE.fullmatch(asset_id) is None:
        errors.append("asset_id musi być kanonicznym identyfikatorem IR do 128 znaków.")

    target_engine = payload.get("target_engine")
    if not isinstance(target_engine, str) or not target_engine.strip() or len(target_engine) > 128:
        errors.append("target_engine musi być niepustym tekstem do 128 znaków.")

    license_value = payload.get("license")
    if not isinstance(license_value, str) or not license_value.strip() or len(license_value) > 256:
        errors.append("license musi być niepustym tekstem do 256 znaków.")

    for key in ("normal_map_convention", "target_normal_map_convention"):
        value = payload.get(key)
        if not isinstance(value, str) or len(value) > 32:
            errors.append(f"{key} musi być tekstem do 32 znaków.")

    triangles = payload.get("triangle_count")
    maximum = payload.get("max_triangles")
    for key, value in (("triangle_count", triangles), ("max_triangles", maximum)):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f"{key} musi być dodatnią liczbą całkowitą.")
    if isinstance(triangles, int) and not isinstance(triangles, bool) and isinstance(maximum, int) and not isinstance(maximum, bool) and triangles > maximum:
        errors.append("triangle_count przekracza max_triangles.")

    for key in ("texture_width", "texture_height", "lod_count"):
        value = payload.get(key)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f"{key} musi być dodatnią liczbą całkowitą.")

    scale = _positive_number(payload, "scale_m", errors)
    if scale is not None and scale > 10000:
        errors.append("scale_m przekracza bezpieczny zakres 10 000 m.")

    source_normal = payload.get("normal_map_convention")
    target_normal = payload.get("target_normal_map_convention")
    source_normal_valid = isinstance(source_normal, str) and source_normal in _ALLOWED_NORMAL_CONVENTIONS
    target_normal_valid = isinstance(target_normal, str) and target_normal in _ALLOWED_NORMAL_CONVENTIONS
    if not source_normal_valid:
        errors.append("normal_map_convention musi mieć wartość opengl albo directx.")
    if not target_normal_valid:
        errors.append("target_normal_map_convention musi mieć wartość opengl albo directx.")
    if source_normal_valid and target_normal_valid and source_normal != target_normal:
        if payload.get("normal_map_converted") is True:
            warnings.append("Konwersja normal map została oznaczona jako wykonana; zweryfikuj obraz wynikowy testem materiału.")
        else:
            errors.append("Konwencja normal map niezgodna z celem; wymagana jawna konwersja.")

    if payload.get("hero_asset") is True:
        if payload.get("human_reviewed") is not True:
            errors.append("Asset pierwszoplanowy wymaga human_reviewed=true.")
        if payload.get("rig_validated") is not True:
            errors.append("Asset pierwszoplanowy wymaga rig_validated=true.")

    if not errors and triangles is not None and maximum is not None and triangles * 10 > maximum * 9:
        warnings.append("Asset wykorzystuje ponad 90% limitu trójkątów.")

    return {"valid": not errors, "errors": errors, "warnings": warnings}


def build_provenance_entry(payload: Any) -> dict[str, Any]:
    """Build a bounded canonical provenance record without disk or authorship side effects."""
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["Wejście musi być obiektem JSON."]}

    errors: list[str] = []
    allowed_keys = {"asset_id", "source", "license", "author", "content_sha256", "tool", "prompt", "human_modifications"}
    if any(not isinstance(key, str) for key in payload) or set(payload) - allowed_keys:
        errors.append("Provenance zawiera nieznane lub nie-tekstowe klucze.")

    asset_id = payload.get("asset_id")
    if not isinstance(asset_id, str) or _ASSET_ID_RE.fullmatch(asset_id) is None:
        errors.append("asset_id musi być kanonicznym identyfikatorem IR.")

    text_limits = {"source": 1024, "license": 1024, "author": 1024}
    normalized_text: dict[str, str] = {}
    for key, maximum in text_limits.items():
        value = payload.get(key)
        if not isinstance(value, str) or not value.strip() or len(value) > maximum:
            errors.append(f"{key} musi być niepustym tekstem o maksymalnej długości {maximum}.")
        else:
            normalized_text[key] = unicodedata.normalize("NFC", value.strip())

    content_sha256 = payload.get("content_sha256")
    if not isinstance(content_sha256, str) or not _SHA256_RE.fullmatch(content_sha256):
        errors.append("content_sha256 musi być 64-znakowym SHA-256 w zapisie hex.")

    tool = payload.get("tool", "manual")
    if not isinstance(tool, str) or not tool.strip() or len(tool) > 256:
        errors.append("tool musi być niepustym tekstem o maksymalnej długości 256.")

    prompt = payload.get("prompt", "")
    if not isinstance(prompt, str) or len(prompt) > 32768:
        errors.append("prompt musi być tekstem o maksymalnej długości 32768.")

    human_modifications = payload.get("human_modifications", [])
    if (
        not isinstance(human_modifications, list)
        or len(human_modifications) > 50000
        or any(not isinstance(item, str) or len(item) > 4096 for item in human_modifications)
    ):
        errors.append("human_modifications musi być tablicą maksymalnie 50000 tekstów o długości do 4096.")

    if errors:
        return {"valid": False, "errors": errors}

    entry = {
        "asset_id": asset_id,
        **normalized_text,
        "content_sha256": content_sha256,
        "tool": unicodedata.normalize("NFC", tool.strip()),
        "prompt": unicodedata.normalize("NFC", prompt),
        "human_modifications": [unicodedata.normalize("NFC", item) for item in human_modifications],
    }
    canonical = json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    try:
        canonical_bytes = canonical.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return {"valid": False, "errors": ["Provenance zawiera nieprawidłowy Unicode."]}
    if len(canonical_bytes) > MAX_PROVENANCE_ENTRY_BYTES:
        return {
            "valid": False,
            "errors": [f"Provenance przekracza limit {MAX_PROVENANCE_ENTRY_BYTES} bajtów."],
        }
    digest = hashlib.sha256(canonical_bytes).hexdigest()
    return {"valid": True, "entry": entry, "entry_sha256": digest}
