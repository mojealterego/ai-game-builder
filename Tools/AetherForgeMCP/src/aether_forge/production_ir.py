"""Versioned, engine-neutral Canonical Game Production IR."""
from __future__ import annotations

import copy
import hashlib
import json
import math
import re
import unicodedata
from collections import defaultdict, deque
from types import MappingProxyType
from typing import Any
from urllib.parse import urlsplit

from .domain import (
    build_provenance_entry,
    preflight_asset,
    validate_android_profile,
    validate_narrative_graph,
    validate_world_sector,
)

CURRENT_SCHEMA_VERSION = "1.0.0"
LEGACY_SCHEMA_VERSION = "0.9.0"
SCHEMA_URI = "urn:aether-forge:schema:game-production-ir:1.0.0"
MAX_DOCUMENT_BYTES = 8 * 1024 * 1024
MAX_JSON_DEPTH = 64
MAX_JSON_NODES = 200_000
MAX_COLLECTION_ITEMS = 50_000
MAX_PROVENANCE_ENTRY_BYTES = 1 * 1024 * 1024

_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_MEDIA_TYPE_RE = re.compile(r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_ASSET_URI_RE = re.compile(
    r"^(?:asset|https|ipfs)://(?![^/?#]*@)(?![^?#]*%(?:0[0-9A-Fa-f]|1[0-9A-Fa-f]|7[Ff]))"
    r"(?:[A-Za-z0-9._~\-]+|\[[0-9A-Fa-f:.]+\])"
    r"(?::(?:[0-9]{1,4}|[1-5][0-9]{4}|6[0-4][0-9]{3}|65[0-4][0-9]{2}|655[0-2][0-9]|6553[0-5]))?"
    r"(?:/(?:[A-Za-z0-9._~!$&'()*+,;=:@/\-]|%[0-9A-Fa-f]{2})*)?$"
)
_INVALID_URI_PERCENT_ESCAPE_RE = re.compile(
    r"%(?![0-9A-Fa-f]{2})|%(?:0[0-9A-Fa-f]|1[0-9A-Fa-f]|7[Ff])"
)
_COMPONENT_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
_PARAMETER_TYPES = {"string", "integer", "number", "boolean", "object", "array", "json"}
_PORT_TYPES = {"flow", "any", "null", "boolean", "integer", "number", "string", "object", "array", "json"}
_GRAPH_KINDS = {"narrative", "logic", "data", "state"}
_CYCLE_POLICIES = {"forbidden", "allowed"}
_NODE_KINDS = {"start", "scene", "choice", "action", "condition", "event", "data", "flow_control", "ending"}
_TASK_STATUSES = {"queued", "running", "succeeded", "failed", "cancelled"}
_ENGINE_IDS = {"unity", "unreal", "godot"}

ROOT_KEYS = {
    "schema_version", "project", "worlds", "scenes", "entities", "components",
    "asset_refs", "graphs", "build_profiles", "agent_tasks", "provenance",
}

_ENGINE_MAPPING_CONTRACT_DATA: dict[str, dict[str, Any]] = {
    "unity": {
        "contract_version": "1.0.0",
        "mappings": {
            "Project": "project manifest and settings",
            "World": "world definition and scene collection",
            "Scene": "Unity Scene asset",
            "Entity": "GameObject",
            "Component": "built-in Component or MonoBehaviour",
            "AssetRef": "engine-neutral AssetRef resolved to AssetDatabase asset GUID",
            "Graph": "versioned graph payload mapped by a dedicated Unity graph adapter",
            "BuildProfile": "BuildTarget and PlayerSettings configuration",
            "AgentTask": "allow-listed Unity Editor automation task",
            "Provenance": "asset metadata sidecar",
        },
        "constraints": ["Do not execute imported project code during discovery.", "Preserve stable IR identifiers in adapter metadata."],
    },
    "unreal": {
        "contract_version": "1.0.0",
        "mappings": {
            "Project": "project descriptor and configuration",
            "World": "World Partition or world definition",
            "Scene": "Level or Map",
            "Entity": "Actor",
            "Component": "ActorComponent",
            "AssetRef": "engine-neutral AssetRef resolved to a Content Browser asset reference",
            "Graph": "Blueprint or other versioned graph payload",
            "BuildProfile": "target platform and build configuration",
            "AgentTask": "allow-listed Editor Utility task",
            "Provenance": "asset metadata record",
        },
        "constraints": ["Do not embed Unreal-specific object paths in canonical AssetRef URIs.", "Use versioned, allow-listed Blueprint mappings."],
    },
    "godot": {
        "contract_version": "1.0.0",
        "mappings": {
            "Project": "project.godot settings and project manifest",
            "World": "world definition and scene collection",
            "Scene": "PackedScene",
            "Entity": "Node",
            "Component": "Node property set, attached script, or Resource",
            "AssetRef": "engine-neutral AssetRef resolved to a Godot resource UID",
            "Graph": "versioned Resource graph payload",
            "BuildProfile": "export preset and feature configuration",
            "AgentTask": "allow-listed Editor automation task",
            "Provenance": "resource metadata record",
        },
        "constraints": ["Do not rely on unstable filesystem paths as resource identity.", "Preserve canonical identifiers alongside native resource UIDs."],
    },
}

ENGINE_MAPPING_CONTRACTS = MappingProxyType({
    engine: MappingProxyType({
        "contract_version": contract["contract_version"],
        "mappings": MappingProxyType(dict(contract["mappings"])),
        "constraints": tuple(contract["constraints"]),
    })
    for engine, contract in _ENGINE_MAPPING_CONTRACT_DATA.items()
})


class IRValidationError(ValueError):
    """Raised when an IR document cannot be safely serialized or migrated."""

    def __init__(self, errors: list[dict[str, str]]) -> None:
        self.errors = tuple(errors)
        message = "; ".join(f"{item['path']}: {item['message']}" for item in errors)
        super().__init__(message or "Invalid Game Production IR document.")


class _DuplicateJsonKey(ValueError):
    pass


def _issue(errors: list[dict[str, str]], path: str, message: str, code: str = "invalid_value") -> None:
    errors.append({"code": code, "path": path, "message": message})


def _normalise_json(value: Any, *, path: str = "$", depth: int = 0, counter: list[int] | None = None) -> Any:
    if counter is None:
        counter = [0]
    counter[0] += 1
    if counter[0] > MAX_JSON_NODES:
        raise ValueError(f"Document exceeds {MAX_JSON_NODES} JSON values.")
    if depth > MAX_JSON_DEPTH:
        raise ValueError(f"Document exceeds maximum JSON depth {MAX_JSON_DEPTH}.")
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalised = unicodedata.normalize("NFC", value)
        normalised.encode("utf-8", errors="strict")
        return normalised
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"Non-finite number at {path}.")
        return 0.0 if value == 0.0 else value
    if isinstance(value, list):
        return [
            _normalise_json(item, path=f"{path}[{index}]", depth=depth + 1, counter=counter)
            for index, item in enumerate(value)
        ]
    if isinstance(value, dict):
        result: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"Object key at {path} must be a string.")
            normalised_key = unicodedata.normalize("NFC", key)
            normalised_key.encode("utf-8", errors="strict")
            if normalised_key in result:
                raise ValueError(f"Object keys collide after Unicode NFC normalisation at {path}.")
            result[normalised_key] = _normalise_json(
                item, path=f"{path}.{normalised_key}", depth=depth + 1, counter=counter
            )
        return result
    raise ValueError(f"Unsupported JSON value {type(value).__name__} at {path}.")


def canonical_json(document: Any, *, validate: bool = True) -> str:
    """Return stable UTF-8 JSON with sorted keys, compact separators and NFC strings."""
    if validate:
        validation = validate_document(document)
        if not validation["valid"]:
            raise IRValidationError(validation["errors"])
    normalised = _normalise_json(document)
    encoded = json.dumps(
        normalised,
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    if len(encoded.encode("utf-8")) > MAX_DOCUMENT_BYTES:
        raise ValueError(f"Canonical document exceeds {MAX_DOCUMENT_BYTES} bytes.")
    return encoded


def canonical_sha256(document: Any) -> str:
    """Hash the validated canonical document using SHA-256."""
    return hashlib.sha256(canonical_json(document).encode("utf-8")).hexdigest()


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON numeric constant {value} is forbidden.")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise _DuplicateJsonKey(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def parse_document_json(source: str) -> dict[str, Any]:
    """Parse strict JSON, rejecting duplicate keys, non-finite numbers and oversized input."""
    if not isinstance(source, str):
        raise TypeError("JSON source must be a string.")
    try:
        source_size = len(source.encode("utf-8", errors="strict"))
    except UnicodeEncodeError as exc:
        raise ValueError("JSON source contains invalid Unicode text.") from exc
    if source_size > MAX_DOCUMENT_BYTES:
        raise ValueError(f"JSON input exceeds {MAX_DOCUMENT_BYTES} bytes.")
    try:
        value = json.loads(
            source,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (json.JSONDecodeError, RecursionError, _DuplicateJsonKey, ValueError) as exc:
        raise ValueError(f"Invalid strict JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("Game Production IR root must be a JSON object.")
    try:
        normalized = _normalise_json(value)
    except (TypeError, ValueError, RecursionError, UnicodeError) as exc:
        raise ValueError(f"Invalid JSON value tree: {exc}") from exc
    return normalized


def migrate_document(document: Any) -> dict[str, Any]:
    """Upgrade the supported legacy 0.9.0 shape to the current 1.0.0 schema."""
    if not isinstance(document, dict):
        raise IRValidationError([{"code": "invalid_root", "path": "$", "message": "IR root must be an object."}])
    version = document.get("schema_version")
    migration_errors: list[dict[str, str]] = []
    if not _check_json_tree(document, migration_errors):
        raise IRValidationError(migration_errors)
    if version == CURRENT_SCHEMA_VERSION:
        current_validation = validate_document(document)
        if not current_validation["valid"]:
            raise IRValidationError(current_validation["errors"])
        return copy.deepcopy(document)
    if version != LEGACY_SCHEMA_VERSION:
        raise IRValidationError([{
            "code": "unsupported_schema_version",
            "path": "$.schema_version",
            "message": f"Supported versions are {LEGACY_SCHEMA_VERSION} and {CURRENT_SCHEMA_VERSION}; received {version!r}.",
        }])

    migrated = copy.deepcopy(document)
    if "asset_refs" in migrated or "graphs" in migrated:
        raise IRValidationError([{
            "code": "ambiguous_legacy_document",
            "path": "$",
            "message": "Legacy 0.9.0 documents must use assets and narrative_graphs, not current field names.",
        }])
    for collection in ("worlds", "scenes", "entities", "components", "assets", "narrative_graphs",
                       "build_profiles", "agent_tasks", "provenance"):
        if collection in migrated and not isinstance(migrated[collection], list):
            raise IRValidationError([{
                "code": "invalid_legacy_collection",
                "path": f"$.{collection}",
                "message": "Legacy collection must be an array.",
            }])

    migrated["asset_refs"] = migrated.pop("assets", [])
    migrated["graphs"] = migrated.pop("narrative_graphs", [])
    for scene in migrated.get("scenes", []):
        if isinstance(scene, dict) and "graph_id" in scene:
            if "graph_ids" in scene:
                raise IRValidationError([{
                    "code": "ambiguous_legacy_scene_graphs",
                    "path": "$.scenes.graph_id",
                    "message": "A legacy scene cannot contain both graph_id and graph_ids.",
                }])
            legacy_graph_id = scene.pop("graph_id")
            if legacy_graph_id is None:
                scene["graph_ids"] = []
            elif isinstance(legacy_graph_id, str):
                scene["graph_ids"] = [legacy_graph_id]
            elif isinstance(legacy_graph_id, list) and all(isinstance(item, str) for item in legacy_graph_id):
                scene["graph_ids"] = list(legacy_graph_id)
            else:
                raise IRValidationError([{
                    "code": "invalid_legacy_graph_reference",
                    "path": "$.scenes.graph_id",
                    "message": "Legacy graph_id must be a string, an array of strings, or null.",
                }])
    for component in migrated.get("components", []):
        if isinstance(component, dict):
            component.setdefault("schema_version", "1.0.0")
            component.setdefault("parameters", [])
            component.setdefault("asset_ref_ids", [])
    for graph_index, graph in enumerate(migrated.get("graphs", [])):
        if not isinstance(graph, dict):
            raise IRValidationError([{
                "code": "invalid_legacy_graph",
                "path": f"$.graphs[{graph_index}]",
                "message": "Legacy graph must be an object.",
            }])
        graph.setdefault("kind", "narrative")
        graph.setdefault("cycle_policy", "allowed" if graph.get("kind") == "state" else "forbidden")
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])
        if not isinstance(nodes, list) or not isinstance(edges, list):
            raise IRValidationError([{
                "code": "invalid_legacy_graph_collections",
                "path": f"$.graphs[{graph_index}]",
                "message": "Legacy graph nodes and edges must be arrays.",
            }])
        start_nodes = []
        for node in nodes:
            if not isinstance(node, dict):
                raise IRValidationError([{
                    "code": "invalid_legacy_node",
                    "path": f"$.graphs[{graph_index}].nodes",
                    "message": "Legacy graph nodes must be objects.",
                }])
            node_kind = node.get("kind", "scene")
            if node_kind == "start":
                start_nodes.append(node.get("id"))
                default_ports = [{"id": "out", "direction": "output", "data_type": "flow"}]
            elif node_kind == "ending":
                default_ports = [{"id": "in", "direction": "input", "data_type": "flow"}]
            else:
                default_ports = [
                    {"id": "in", "direction": "input", "data_type": "flow"},
                    {"id": "out", "direction": "output", "data_type": "flow"},
                ]
            node.setdefault("ports", default_ports)
            node.setdefault("asset_ref_ids", [])
            node.setdefault("config", {})
        if graph.get("start_node_id") is None and len(start_nodes) == 1:
            graph["start_node_id"] = start_nodes[0]
        for index, edge in enumerate(edges):
            if not isinstance(edge, dict):
                raise IRValidationError([{
                    "code": "invalid_legacy_edge",
                    "path": f"$.graphs[{graph_index}].edges[{index}]",
                    "message": "Legacy graph edges must be objects.",
                }])
            edge.setdefault("id", f"{graph.get('id', 'graph')}:edge:{index}")
            if ("source" in edge and "source_node_id" in edge) or ("target" in edge and "target_node_id" in edge):
                raise IRValidationError([{
                    "code": "ambiguous_legacy_edge_endpoints",
                    "path": f"$.graphs[{graph_index}].edges[{index}]",
                    "message": "A legacy edge cannot mix source/target with source_node_id/target_node_id.",
                }])
            if "source" in edge:
                edge["source_node_id"] = edge.pop("source")
            if "target" in edge:
                edge["target_node_id"] = edge.pop("target")
            edge.setdefault("source_port_id", "out")
            edge.setdefault("target_port_id", "in")
        graph.setdefault("edges", [])
    for task in migrated.get("agent_tasks", []):
        if isinstance(task, dict) and "idempotency_key" not in task:
            identity_payload = {
                "id": task.get("id"),
                "project_id": task.get("project_id"),
                "task_type": task.get("task_type"),
                "input": task.get("input", {}),
                "depends_on": task.get("depends_on", []),
            }
            identity_json = json.dumps(
                _normalise_json(identity_payload),
                ensure_ascii=False,
                allow_nan=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            task["idempotency_key"] = "migrated:" + hashlib.sha256(identity_json.encode("utf-8")).hexdigest()
    migrated["schema_version"] = CURRENT_SCHEMA_VERSION
    migrated_validation = validate_document(migrated)
    if not migrated_validation["valid"]:
        raise IRValidationError(migrated_validation["errors"])
    return migrated


def _check_json_tree(document: Any, errors: list[dict[str, str]]) -> bool:
    try:
        normalised = _normalise_json(document)
        encoded = json.dumps(normalised, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":"))
        if len(encoded.encode("utf-8")) > MAX_DOCUMENT_BYTES:
            _issue(errors, "$", f"IR document exceeds {MAX_DOCUMENT_BYTES} bytes.", "document_too_large")
            return False
        return True
    except (TypeError, ValueError, RecursionError, UnicodeError) as exc:
        _issue(errors, "$", str(exc), "invalid_json_value")
        return False


def _check_object(
    value: Any,
    path: str,
    required: set[str],
    allowed: set[str],
    errors: list[dict[str, str]],
) -> bool:
    if not isinstance(value, dict):
        _issue(errors, path, "Expected an object.", "type_error")
        return False
    for field in sorted(required - value.keys()):
        _issue(errors, f"{path}.{field}", "Required field is missing.", "missing_field")
    for field in sorted(value.keys() - allowed):
        _issue(errors, f"{path}.{field}", "Field is not part of this schema version.", "unknown_field")
    return True


def _check_id(value: Any, path: str, errors: list[dict[str, str]]) -> bool:
    if not isinstance(value, str) or _ID_RE.fullmatch(value) is None:
        _issue(errors, path, "Identifier must match [A-Za-z0-9][A-Za-z0-9._:-]{0,127}.", "invalid_identifier")
        return False
    return True


def _check_text(value: Any, path: str, errors: list[dict[str, str]], *, max_length: int = 512) -> bool:
    if not isinstance(value, str) or not value.strip() or len(value) > max_length:
        _issue(errors, path, f"Expected non-empty text of at most {max_length} characters.", "invalid_text")
        return False
    return True


def _check_id_list(value: Any, path: str, errors: list[dict[str, str]]) -> list[str]:
    if not isinstance(value, list) or len(value) > MAX_COLLECTION_ITEMS:
        _issue(errors, path, f"Expected an array of at most {MAX_COLLECTION_ITEMS} identifiers.", "type_error")
        return []
    result: list[str] = []
    seen: set[str] = set()
    for index, item in enumerate(value):
        if _check_id(item, f"{path}[{index}]", errors):
            if item in seen:
                _issue(errors, f"{path}[{index}]", f"Duplicate identifier {item!r}.", "duplicate_reference")
            else:
                seen.add(item)
                result.append(item)
    return result


def _records(
    document: dict[str, Any],
    name: str,
    errors: list[dict[str, str]],
    global_ids: dict[str, str],
) -> dict[str, dict[str, Any]]:
    raw = document.get(name)
    if not isinstance(raw, list) or len(raw) > MAX_COLLECTION_ITEMS:
        _issue(errors, f"$.{name}", f"Expected an array of at most {MAX_COLLECTION_ITEMS} records.", "type_error")
        return {}
    result: dict[str, dict[str, Any]] = {}
    for index, record in enumerate(raw):
        path = f"$.{name}[{index}]"
        if not isinstance(record, dict):
            _issue(errors, path, "Expected an object.", "type_error")
            continue
        record_id = record.get("id")
        if not _check_id(record_id, f"{path}.id", errors):
            continue
        if record_id in global_ids:
            _issue(errors, f"{path}.id", f"Identifier {record_id!r} already belongs to {global_ids[record_id]}.", "duplicate_identifier")
            continue
        global_ids[record_id] = path
        result[record_id] = record
    return result


def _check_reference(
    value: Any,
    target: dict[str, Any],
    path: str,
    errors: list[dict[str, str]],
) -> bool:
    if not isinstance(value, str) or value not in target:
        _issue(errors, path, f"Reference {value!r} does not resolve.", "unresolved_reference")
        return False
    return True


def _is_listed_id(record: dict[str, Any], field: str, expected_id: str) -> bool:
    values = record.get(field)
    return isinstance(values, list) and expected_id in values


def _check_reciprocal(
    owner_id: str,
    references: list[str],
    target_records: dict[str, dict[str, Any]],
    target_field: str,
    path: str,
    errors: list[dict[str, str]],
) -> None:
    for index, target_id in enumerate(references):
        target = target_records.get(target_id)
        if target is not None and target.get(target_field) != owner_id:
            _issue(
                errors,
                f"{path}[{index}]",
                f"Reference {target_id!r} is not reciprocal through {target_field}.",
                "relationship_mismatch",
            )


def _parameter_value_matches(parameter_type: str, value: Any) -> bool:
    if parameter_type == "string":
        return isinstance(value, str)
    if parameter_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if parameter_type == "number":
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return False
        try:
            return math.isfinite(float(value))
        except (OverflowError, ValueError):
            return False
    if parameter_type == "boolean":
        return isinstance(value, bool)
    if parameter_type == "object":
        return isinstance(value, dict)
    if parameter_type == "array":
        return isinstance(value, list)
    if parameter_type == "json":
        return True
    return False


def _validate_parameters(component: dict[str, Any], path: str, errors: list[dict[str, str]]) -> None:
    parameters = component.get("parameters", [])
    if not isinstance(parameters, list) or len(parameters) > MAX_COLLECTION_ITEMS:
        _issue(errors, f"{path}.parameters", f"Expected an array of at most {MAX_COLLECTION_ITEMS} parameters.", "type_error")
        return
    names: set[str] = set()
    for index, parameter in enumerate(parameters):
        parameter_path = f"{path}.parameters[{index}]"
        if not _check_object(parameter, parameter_path, {"name", "type", "value"}, {"name", "type", "value"}, errors):
            continue
        name = parameter.get("name")
        parameter_type = parameter.get("type")
        if not _check_text(name, f"{parameter_path}.name", errors, max_length=128):
            continue
        if name in names:
            _issue(errors, f"{parameter_path}.name", f"Duplicate parameter {name!r}.", "duplicate_parameter")
        names.add(name)
        if not isinstance(parameter_type, str) or parameter_type not in _PARAMETER_TYPES:
            _issue(errors, f"{parameter_path}.type", f"Unsupported parameter type {parameter_type!r}.", "unsupported_type")
        elif "value" in parameter and not _parameter_value_matches(parameter_type, parameter["value"]):
            _issue(errors, f"{parameter_path}.value", f"Value does not match declared type {parameter_type!r}.", "type_mismatch")


def _port_type_compatible(source_type: str, target_type: str) -> bool:
    if source_type == target_type:
        return True
    if source_type == "flow" or target_type == "flow":
        return False
    if source_type == "any" or target_type == "any":
        return True
    if source_type == "integer" and target_type == "number":
        return True
    return False


def _find_graph_cycles(node_ids: list[str], adjacency: dict[str, set[str]]) -> list[list[str]]:
    """Return exact strongly connected components which contain a directed cycle."""
    reverse: dict[str, set[str]] = {node_id: set() for node_id in node_ids}
    for source, targets in adjacency.items():
        for target in targets:
            reverse[target].add(source)

    visited: set[str] = set()
    finish_order: list[str] = []
    for root in sorted(node_ids):
        if root in visited:
            continue
        visited.add(root)
        stack: list[tuple[str, Any]] = [(root, iter(sorted(adjacency[root])))]
        while stack:
            current, neighbours = stack[-1]
            try:
                neighbour = next(neighbours)
            except StopIteration:
                finish_order.append(current)
                stack.pop()
                continue
            if neighbour not in visited:
                visited.add(neighbour)
                stack.append((neighbour, iter(sorted(adjacency[neighbour]))))

    assigned: set[str] = set()
    cycles: list[list[str]] = []
    for root in reversed(finish_order):
        if root in assigned:
            continue
        component: list[str] = []
        pending = [root]
        assigned.add(root)
        while pending:
            current = pending.pop()
            component.append(current)
            for neighbour in sorted(reverse[current], reverse=True):
                if neighbour not in assigned:
                    assigned.add(neighbour)
                    pending.append(neighbour)
        component.sort()
        if len(component) > 1 or component[0] in adjacency[component[0]]:
            cycles.append(component)

    return sorted(cycles, key=lambda component: component[0])


def _validate_graph(
    graph: dict[str, Any],
    path: str,
    component_records: dict[str, dict[str, Any]],
    asset_records: dict[str, dict[str, Any]],
    errors: list[dict[str, str]],
) -> None:
    _check_object(
        graph,
        path,
        {"id", "scene_id", "kind", "nodes", "edges"},
        {"id", "scene_id", "kind", "start_node_id", "cycle_policy", "nodes", "edges", "metadata"},
        errors,
    )
    kind = graph.get("kind")
    if not isinstance(kind, str) or kind not in _GRAPH_KINDS:
        _issue(errors, f"{path}.kind", f"Unsupported graph kind {kind!r}.", "unsupported_type")
    if "metadata" in graph and not isinstance(graph["metadata"], dict):
        _issue(errors, f"{path}.metadata", "metadata must be an object.", "type_error")
    nodes_raw = graph.get("nodes")
    edges_raw = graph.get("edges")
    if not isinstance(nodes_raw, list) or not nodes_raw or len(nodes_raw) > MAX_COLLECTION_ITEMS:
        _issue(errors, f"{path}.nodes", f"Expected a non-empty array of at most {MAX_COLLECTION_ITEMS} graph nodes.", "type_error")
        nodes_raw = []
    if not isinstance(edges_raw, list) or len(edges_raw) > MAX_COLLECTION_ITEMS:
        _issue(errors, f"{path}.edges", "Expected a bounded array of graph edges.", "type_error")
        edges_raw = []

    nodes: dict[str, dict[str, Any]] = {}
    node_port_maps: dict[str, dict[str, dict[str, Any]]] = {}
    adjacency: dict[str, set[str]] = {}
    node_order: list[str] = []
    for index, node in enumerate(nodes_raw):
        node_path = f"{path}.nodes[{index}]"
        if not isinstance(node, dict):
            _issue(errors, node_path, "Expected an object.", "type_error")
            continue
        _check_object(
            node,
            node_path,
            {"id", "kind", "ports"},
            {"id", "kind", "ports", "component_id", "asset_ref_ids", "config"},
            errors,
        )
        node_id = node.get("id")
        if not _check_id(node_id, f"{node_path}.id", errors):
            continue
        if node_id in nodes:
            _issue(errors, f"{node_path}.id", f"Duplicate node identifier {node_id!r}.", "duplicate_identifier")
            continue
        node_kind = node.get("kind")
        if not isinstance(node_kind, str) or node_kind not in _NODE_KINDS:
            _issue(errors, f"{node_path}.kind", f"Unsupported node kind {node_kind!r}.", "unsupported_type")
        nodes[node_id] = node
        adjacency[node_id] = set()
        node_order.append(node_id)

        component_id = node.get("component_id")
        if component_id is not None:
            _check_reference(component_id, component_records, f"{node_path}.component_id", errors)
        for ref_index, asset_id in enumerate(_check_id_list(node.get("asset_ref_ids", []), f"{node_path}.asset_ref_ids", errors)):
            _check_reference(asset_id, asset_records, f"{node_path}.asset_ref_ids[{ref_index}]", errors)

        config = node.get("config", {})
        if not isinstance(config, dict):
            _issue(errors, f"{node_path}.config", "Node config must be an object.", "type_error")

        ports_raw = node.get("ports")
        if not isinstance(ports_raw, list) or len(ports_raw) > MAX_COLLECTION_ITEMS:
            _issue(errors, f"{node_path}.ports", f"Ports must be an array of at most {MAX_COLLECTION_ITEMS} items.", "type_error")
            continue
        port_map: dict[str, dict[str, Any]] = {}
        for port_index, port in enumerate(ports_raw):
            port_path = f"{node_path}.ports[{port_index}]"
            if not isinstance(port, dict):
                _issue(errors, port_path, "Expected an object.", "type_error")
                continue
            _check_object(port, port_path, {"id", "direction", "data_type"}, {"id", "direction", "data_type", "required"}, errors)
            port_id = port.get("id")
            if not _check_id(port_id, f"{port_path}.id", errors):
                continue
            if port_id in port_map:
                _issue(errors, f"{port_path}.id", f"Duplicate port identifier {port_id!r} in node.", "duplicate_identifier")
                continue
            direction = port.get("direction")
            data_type = port.get("data_type")
            if not isinstance(direction, str) or direction not in {"input", "output"}:
                _issue(errors, f"{port_path}.direction", "Port direction must be input or output.", "invalid_port")
            if not isinstance(data_type, str) or data_type not in _PORT_TYPES:
                _issue(errors, f"{port_path}.data_type", f"Unsupported port data type {data_type!r}.", "unsupported_type")
            if "required" in port and not isinstance(port["required"], bool):
                _issue(errors, f"{port_path}.required", "required must be boolean.", "type_error")
            port_map[port_id] = port
        node_port_maps[node_id] = port_map

    indegree = {node_id: 0 for node_id in node_order}
    connected_inputs: dict[tuple[str, str], int] = defaultdict(int)
    edge_ids: set[str] = set()
    for index, edge in enumerate(edges_raw):
        edge_path = f"{path}.edges[{index}]"
        if not isinstance(edge, dict):
            _issue(errors, edge_path, "Expected an object.", "type_error")
            continue
        _check_object(
            edge,
            edge_path,
            {"id", "source_node_id", "source_port_id", "target_node_id", "target_port_id"},
            {"id", "source_node_id", "source_port_id", "target_node_id", "target_port_id"},
            errors,
        )
        edge_id = edge.get("id")
        if not _check_id(edge_id, f"{edge_path}.id", errors):
            continue
        if edge_id in edge_ids:
            _issue(errors, f"{edge_path}.id", f"Duplicate edge identifier {edge_id!r}.", "duplicate_identifier")
            continue
        edge_ids.add(edge_id)
        source_id = edge.get("source_node_id")
        target_id = edge.get("target_node_id")
        source = nodes.get(source_id) if isinstance(source_id, str) else None
        target = nodes.get(target_id) if isinstance(target_id, str) else None
        if source is None:
            _issue(errors, f"{edge_path}.source_node_id", "Source node does not resolve.", "unresolved_reference")
        if target is None:
            _issue(errors, f"{edge_path}.target_node_id", "Target node does not resolve.", "unresolved_reference")
        if source is None or target is None:
            continue
        source_port_id = edge.get("source_port_id")
        target_port_id = edge.get("target_port_id")
        source_port = node_port_maps.get(source_id, {}).get(source_port_id) if isinstance(source_port_id, str) else None
        target_port = node_port_maps.get(target_id, {}).get(target_port_id) if isinstance(target_port_id, str) else None
        if source_port is None:
            _issue(errors, f"{edge_path}.source_port_id", "Source output port does not resolve.", "unresolved_reference")
        elif source_port.get("direction") != "output":
            _issue(errors, f"{edge_path}.source_port_id", "Edge source port must have output direction.", "invalid_port")
        if target_port is None:
            _issue(errors, f"{edge_path}.target_port_id", "Target input port does not resolve.", "unresolved_reference")
        elif target_port.get("direction") != "input":
            _issue(errors, f"{edge_path}.target_port_id", "Edge target port must have input direction.", "invalid_port")
        if source_port is not None and target_port is not None:
            source_type = source_port.get("data_type")
            target_type = target_port.get("data_type")
            if (isinstance(source_type, str) and source_type in _PORT_TYPES
                    and isinstance(target_type, str) and target_type in _PORT_TYPES
                    and not _port_type_compatible(source_type, target_type)):
                _issue(errors, edge_path, f"Incompatible port types: {source_type!r} -> {target_type!r}.", "type_mismatch")
            connected_inputs[(target_id, target_port_id)] += 1
            if connected_inputs[(target_id, target_port_id)] > 1:
                _issue(errors, edge_path, "An input port may have at most one incoming edge.", "port_cardinality")
        if target_id not in adjacency[source_id]:
            adjacency[source_id].add(target_id)
            indegree[target_id] += 1

    for node_id, node in nodes.items():
        for port_id, port in node_port_maps.get(node_id, {}).items():
            if port.get("direction") == "input" and port.get("required") is True:
                if connected_inputs[(node_id, port_id)] == 0:
                    _issue(errors, f"{path}.nodes[{node_id}].ports[{port_id}]", "Required input port is not connected.", "unconnected_port")

    cycle_policy = graph.get("cycle_policy", "allowed" if kind == "state" else "forbidden")
    if not isinstance(cycle_policy, str) or cycle_policy not in _CYCLE_POLICIES:
        _issue(errors, f"{path}.cycle_policy", "cycle_policy must be forbidden or allowed.", "invalid_cycle_policy")
        cycle_policy = "forbidden"
    cycles = _find_graph_cycles(node_order, adjacency)
    if cycles and cycle_policy == "forbidden":
        _issue(errors, f"{path}.edges", f"Directed cycle detected through nodes: {', '.join(cycles[0])}.", "graph_cycle")

    start_node_id = graph.get("start_node_id")
    starts = sorted(node_id for node_id, node in nodes.items() if node.get("kind") == "start")
    endings = sorted(node_id for node_id, node in nodes.items() if node.get("kind") == "ending")
    if kind == "narrative":
        if len(starts) != 1:
            _issue(errors, f"{path}.nodes", "Narrative graph must contain exactly one start node.", "invalid_graph_start")
        if not endings:
            _issue(errors, f"{path}.nodes", "Narrative graph must contain at least one ending node.", "missing_graph_ending")
        if starts and start_node_id != starts[0]:
            _issue(errors, f"{path}.start_node_id", "start_node_id must equal the unique start node identifier.", "invalid_graph_start")
    if kind == "state" and start_node_id is None:
        _issue(errors, f"{path}.start_node_id", "State graphs require an explicit initial state.", "missing_field")

    reachable: set[str] = set()
    if start_node_id is not None:
        if not isinstance(start_node_id, str) or start_node_id not in nodes:
            _issue(errors, f"{path}.start_node_id", "Start node reference does not resolve.", "unresolved_reference")
        else:
            pending = deque([start_node_id])
            while pending:
                current = pending.popleft()
                if current in reachable:
                    continue
                reachable.add(current)
                pending.extend(sorted(adjacency[current] - reachable))
    elif kind in {"logic", "data"}:
        roots = sorted(node_id for node_id in nodes if indegree[node_id] == 0)
        pending = deque(roots)
        while pending:
            current = pending.popleft()
            if current in reachable:
                continue
            reachable.add(current)
            pending.extend(sorted(adjacency[current] - reachable))

    unreachable = sorted(set(nodes) - reachable)
    if unreachable:
        _issue(errors, f"{path}.nodes", f"Unreachable graph nodes: {', '.join(unreachable)}.", "unreachable_state")
    if kind == "narrative":
        dead_ends = sorted(
            node_id for node_id in reachable
            if nodes[node_id].get("kind") != "ending" and not adjacency[node_id]
        )
        if dead_ends:
            _issue(errors, f"{path}.nodes", f"Narrative dead ends: {', '.join(dead_ends)}.", "dead_end")


def _validate_task_dependencies(tasks: dict[str, dict[str, Any]], errors: list[dict[str, str]]) -> None:
    adjacency: dict[str, set[str]] = {task_id: set() for task_id in tasks}
    for task_id, task in tasks.items():
        depends_on = _check_id_list(task.get("depends_on", []), f"$.agent_tasks[{task_id}].depends_on", errors)
        for index, dependency_id in enumerate(depends_on):
            if dependency_id not in tasks:
                _issue(errors, f"$.agent_tasks[{task_id}].depends_on[{index}]", "Agent task dependency does not resolve.", "unresolved_reference")
            elif dependency_id == task_id:
                _issue(errors, f"$.agent_tasks[{task_id}].depends_on[{index}]", "A task cannot depend on itself.", "dependency_cycle")
            else:
                adjacency[dependency_id].add(task_id)
    cycles = _find_graph_cycles(sorted(tasks), adjacency)
    if cycles:
        _issue(errors, "$.agent_tasks", f"Agent task dependency cycle detected: {', '.join(cycles[0])}.", "dependency_cycle")


def validate_document(document: Any) -> dict[str, Any]:
    """Validate schema, references, graph structure, types and relationship invariants."""
    errors: list[dict[str, str]] = []
    if not isinstance(document, dict):
        _issue(errors, "$", "IR root must be an object.", "type_error")
        return {"valid": False, "errors": errors, "schema_version": None}
    if not _check_json_tree(document, errors):
        return {"valid": False, "errors": errors, "schema_version": document.get("schema_version")}

    _check_object(document, "$", ROOT_KEYS, ROOT_KEYS, errors)
    version = document.get("schema_version")
    if version != CURRENT_SCHEMA_VERSION:
        _issue(errors, "$.schema_version", f"Expected schema version {CURRENT_SCHEMA_VERSION!r}.", "unsupported_schema_version")

    project = document.get("project")
    if _check_object(project, "$.project", {"id", "name"}, {"id", "name", "description", "tags", "metadata"}, errors):
        project_id = project.get("id")
        _check_id(project_id, "$.project.id", errors)
        _check_text(project.get("name"), "$.project.name", errors, max_length=256)
        if "description" in project and not isinstance(project["description"], str):
            _issue(errors, "$.project.description", "description must be text.", "type_error")
        if "tags" in project:
            tags = project["tags"]
            if not isinstance(tags, list) or len(tags) > MAX_COLLECTION_ITEMS or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
                _issue(errors, "$.project.tags", f"tags must be an array of at most {MAX_COLLECTION_ITEMS} non-empty strings.", "type_error")
        if "metadata" in project and not isinstance(project["metadata"], dict):
            _issue(errors, "$.project.metadata", "metadata must be an object.", "type_error")
    else:
        project_id = None

    global_ids: dict[str, str] = {}
    if isinstance(project_id, str) and _ID_RE.fullmatch(project_id):
        global_ids[project_id] = "$.project.id"

    worlds = _records(document, "worlds", errors, global_ids)
    scenes = _records(document, "scenes", errors, global_ids)
    entities = _records(document, "entities", errors, global_ids)
    components = _records(document, "components", errors, global_ids)
    assets = _records(document, "asset_refs", errors, global_ids)
    graphs = _records(document, "graphs", errors, global_ids)
    build_profiles = _records(document, "build_profiles", errors, global_ids)
    agent_tasks = _records(document, "agent_tasks", errors, global_ids)
    provenance = _records(document, "provenance", errors, global_ids)

    for name, records in (("worlds", worlds), ("scenes", scenes), ("entities", entities), ("components", components),
                          ("asset_refs", assets), ("graphs", graphs), ("build_profiles", build_profiles),
                          ("agent_tasks", agent_tasks), ("provenance", provenance)):
        for record_id, record in records.items():
            path = f"$.{name}[{record_id}]"
            if name == "worlds":
                _check_object(record, path, {"id", "project_id", "name", "scene_ids"}, {"id", "project_id", "name", "scene_ids", "settings", "sector_budget"}, errors)
                if record.get("project_id") != project_id:
                    _issue(errors, f"{path}.project_id", "Project reference must resolve to the root project.", "unresolved_reference")
                _check_text(record.get("name"), f"{path}.name", errors, max_length=256)
                scene_ids = _check_id_list(record.get("scene_ids"), f"{path}.scene_ids", errors)
                _check_reciprocal(record_id, scene_ids, scenes, "world_id", f"{path}.scene_ids", errors)
                if "settings" in record and not isinstance(record["settings"], dict):
                    _issue(errors, f"{path}.settings", "settings must be an object.", "type_error")
                sector_budget = record.get("sector_budget")
                if isinstance(sector_budget, dict) and "sector_id" in sector_budget and sector_budget["sector_id"] != record_id:
                    _issue(errors, f"{path}.sector_budget.sector_id", "Sector budget ID must match its owning World ID.", "relationship_mismatch")
            elif name == "scenes":
                _check_object(record, path, {"id", "world_id", "name", "entity_ids", "graph_ids"}, {"id", "world_id", "name", "entity_ids", "graph_ids", "metadata"}, errors)
                _check_reference(record.get("world_id"), worlds, f"{path}.world_id", errors)
                _check_text(record.get("name"), f"{path}.name", errors, max_length=256)
                entity_ids = _check_id_list(record.get("entity_ids"), f"{path}.entity_ids", errors)
                graph_ids = _check_id_list(record.get("graph_ids"), f"{path}.graph_ids", errors)
                _check_reciprocal(record_id, entity_ids, entities, "scene_id", f"{path}.entity_ids", errors)
                _check_reciprocal(record_id, graph_ids, graphs, "scene_id", f"{path}.graph_ids", errors)
                if "metadata" in record and not isinstance(record["metadata"], dict):
                    _issue(errors, f"{path}.metadata", "metadata must be an object.", "type_error")
            elif name == "entities":
                _check_object(record, path, {"id", "scene_id", "name", "component_ids"}, {"id", "scene_id", "name", "component_ids", "asset_ref_ids", "metadata"}, errors)
                _check_reference(record.get("scene_id"), scenes, f"{path}.scene_id", errors)
                _check_text(record.get("name"), f"{path}.name", errors, max_length=256)
                component_ids = _check_id_list(record.get("component_ids"), f"{path}.component_ids", errors)
                asset_ids = _check_id_list(record.get("asset_ref_ids", []), f"{path}.asset_ref_ids", errors)
                _check_reciprocal(record_id, component_ids, components, "entity_id", f"{path}.component_ids", errors)
                for index, asset_id in enumerate(asset_ids):
                    _check_reference(asset_id, assets, f"{path}.asset_ref_ids[{index}]", errors)
                if "metadata" in record and not isinstance(record["metadata"], dict):
                    _issue(errors, f"{path}.metadata", "metadata must be an object.", "type_error")
            elif name == "components":
                _check_object(record, path, {"id", "entity_id", "type", "schema_version", "parameters"}, {"id", "entity_id", "type", "schema_version", "parameters", "asset_ref_ids", "metadata"}, errors)
                _check_reference(record.get("entity_id"), entities, f"{path}.entity_id", errors)
                _check_text(record.get("type"), f"{path}.type", errors, max_length=128)
                if not isinstance(record.get("schema_version"), str) or _COMPONENT_VERSION_RE.fullmatch(record.get("schema_version", "")) is None:
                    _issue(errors, f"{path}.schema_version", "Component schema_version must be a semantic numeric version.", "invalid_version")
                _validate_parameters(record, path, errors)
                asset_ids = _check_id_list(record.get("asset_ref_ids", []), f"{path}.asset_ref_ids", errors)
                for index, asset_id in enumerate(asset_ids):
                    _check_reference(asset_id, assets, f"{path}.asset_ref_ids[{index}]", errors)
                if "metadata" in record and not isinstance(record["metadata"], dict):
                    _issue(errors, f"{path}.metadata", "metadata must be an object.", "type_error")
            elif name == "asset_refs":
                _check_object(record, path, {"id", "uri", "media_type", "content_sha256", "license"}, {"id", "uri", "media_type", "content_sha256", "license", "metadata", "preflight"}, errors)
                uri = record.get("uri")
                if not isinstance(uri, str):
                    _issue(errors, f"{path}.uri", "AssetRef uri must be text.", "type_error")
                else:
                    try:
                        parsed_uri = urlsplit(uri)
                        raw_scheme = uri.partition(":")[0]
                        scheme = parsed_uri.scheme.lower()
                        authority = parsed_uri.netloc
                        hostname = parsed_uri.hostname
                        port = parsed_uri.port
                        has_credentials = parsed_uri.username is not None or parsed_uri.password is not None
                    except ValueError:
                        raw_scheme = ""
                        scheme = ""
                        authority = ""
                        hostname = None
                        port = None
                        has_credentials = True
                    uri_has_controls = any(ord(character) <= 32 or ord(character) == 127 for character in uri)
                    if (
                        len(uri) > 4096
                        or _ASSET_URI_RE.fullmatch(uri) is None
                        or _INVALID_URI_PERCENT_ESCAPE_RE.search(uri) is not None
                        or "%" in authority
                        or authority.endswith(":")
                        or scheme not in {"asset", "https", "ipfs"}
                        or not authority
                        or not hostname
                        or raw_scheme != scheme
                        or not uri.isascii()
                        or uri_has_controls
                        or has_credentials
                        or "?" in uri
                        or "#" in uri
                    ):
                        _issue(
                            errors,
                            f"{path}.uri",
                            "Canonical AssetRef URI must use lowercase asset://, https:// or ipfs:// with an ASCII hostname/authority and no credentials, query, fragment or control characters.",
                            "invalid_asset_uri",
                        )
                if not isinstance(record.get("media_type"), str) or _MEDIA_TYPE_RE.fullmatch(record.get("media_type", "")) is None:
                    _issue(errors, f"{path}.media_type", "media_type must be a valid type/subtype media type.", "invalid_media_type")
                if not isinstance(record.get("content_sha256"), str) or _SHA256_RE.fullmatch(record.get("content_sha256", "")) is None:
                    _issue(errors, f"{path}.content_sha256", "content_sha256 must be a lowercase SHA-256 hex digest.", "invalid_hash")
                _check_text(record.get("license"), f"{path}.license", errors, max_length=256)
                if "metadata" in record and not isinstance(record["metadata"], dict):
                    _issue(errors, f"{path}.metadata", "metadata must be an object.", "type_error")
                if "preflight" in record and not isinstance(record["preflight"], dict):
                    _issue(errors, f"{path}.preflight", "preflight must be an object.", "type_error")
                preflight = record.get("preflight")
                if isinstance(preflight, dict):
                    if "asset_id" in preflight and preflight["asset_id"] != record_id:
                        _issue(errors, f"{path}.preflight.asset_id", "Preflight asset_id must match its owning AssetRef ID.", "relationship_mismatch")
                    if "license" in preflight and preflight["license"] != record.get("license"):
                        _issue(errors, f"{path}.preflight.license", "Preflight license must match the owning AssetRef license.", "provenance_license_mismatch")
            elif name == "graphs":
                _validate_graph(record, path, components, assets, errors)
            elif name == "build_profiles":
                _check_object(record, path, {"id", "project_id", "engine", "target_platform", "settings"}, {"id", "project_id", "engine", "target_platform", "settings", "android_performance"}, errors)
                if record.get("project_id") != project_id:
                    _issue(errors, f"{path}.project_id", "Project reference must resolve to the root project.", "unresolved_reference")
                if not isinstance(record.get("engine"), str) or record.get("engine") not in _ENGINE_IDS:
                    _issue(errors, f"{path}.engine", f"Unsupported engine {record.get('engine')!r}.", "unsupported_engine")
                _check_text(record.get("target_platform"), f"{path}.target_platform", errors, max_length=128)
                if not isinstance(record.get("settings"), dict):
                    _issue(errors, f"{path}.settings", "settings must be an object.", "type_error")
                if "android_performance" in record and not isinstance(record["android_performance"], dict):
                    _issue(errors, f"{path}.android_performance", "android_performance must be an object.", "type_error")
                android_performance = record.get("android_performance")
                if isinstance(android_performance, dict) and "profile_id" in android_performance and android_performance["profile_id"] != record_id:
                    _issue(errors, f"{path}.android_performance.profile_id", "Android performance profile_id must match its owning BuildProfile ID.", "relationship_mismatch")
            elif name == "agent_tasks":
                _check_object(record, path, {"id", "project_id", "task_type", "status", "input", "depends_on", "idempotency_key"}, {"id", "project_id", "task_type", "status", "input", "output", "depends_on", "idempotency_key"}, errors)
                if record.get("project_id") != project_id:
                    _issue(errors, f"{path}.project_id", "Project reference must resolve to the root project.", "unresolved_reference")
                _check_text(record.get("task_type"), f"{path}.task_type", errors, max_length=128)
                if not isinstance(record.get("status"), str) or record.get("status") not in _TASK_STATUSES:
                    _issue(errors, f"{path}.status", f"Unsupported task status {record.get('status')!r}.", "unsupported_status")
                if not isinstance(record.get("input"), dict):
                    _issue(errors, f"{path}.input", "input must be an object.", "type_error")
                if "output" in record and not isinstance(record["output"], dict):
                    _issue(errors, f"{path}.output", "output must be an object.", "type_error")
                if record.get("status") == "succeeded" and not isinstance(record.get("output"), dict):
                    _issue(errors, f"{path}.output", "A succeeded task must contain an output object.", "missing_field")
                _check_text(record.get("idempotency_key"), f"{path}.idempotency_key", errors, max_length=256)
            elif name == "provenance":
                _check_object(record, path, {"id", "asset_ref_id", "source", "license", "author", "content_sha256"}, {"id", "asset_ref_id", "source", "license", "author", "content_sha256", "tool", "prompt", "human_modifications"}, errors)
                _check_reference(record.get("asset_ref_id"), assets, f"{path}.asset_ref_id", errors)
                for field in ("source", "license", "author"):
                    _check_text(record.get(field), f"{path}.{field}", errors, max_length=1024)
                if not isinstance(record.get("content_sha256"), str) or _SHA256_RE.fullmatch(record.get("content_sha256", "")) is None:
                    _issue(errors, f"{path}.content_sha256", "content_sha256 must be a lowercase SHA-256 hex digest.", "invalid_hash")
                if "tool" in record:
                    _check_text(record["tool"], f"{path}.tool", errors, max_length=256)
                if "prompt" in record:
                    if not isinstance(record["prompt"], str) or len(record["prompt"]) > 32768:
                        _issue(errors, f"{path}.prompt", "prompt must be text of at most 32768 characters.", "invalid_text")
                if "human_modifications" in record and (
                    not isinstance(record["human_modifications"], list)
                    or len(record["human_modifications"]) > MAX_COLLECTION_ITEMS
                    or any(not isinstance(value, str) or len(value) > 4096 for value in record["human_modifications"])
                ):
                    _issue(errors, f"{path}.human_modifications", f"human_modifications must be an array of at most {MAX_COLLECTION_ITEMS} strings, each at most 4096 characters.", "type_error")
                try:
                    canonical_provenance = _normalise_json(record)
                    provenance_size = len(json.dumps(
                        canonical_provenance, ensure_ascii=False, allow_nan=False,
                        sort_keys=True, separators=(",", ":"),
                    ).encode("utf-8", errors="strict"))
                except (TypeError, ValueError, UnicodeError, RecursionError):
                    provenance_size = MAX_PROVENANCE_ENTRY_BYTES + 1
                if provenance_size > MAX_PROVENANCE_ENTRY_BYTES:
                    _issue(errors, path, f"Provenance record exceeds {MAX_PROVENANCE_ENTRY_BYTES} canonical UTF-8 bytes.", "provenance_too_large")

    for world_id, world in worlds.items():
        for scene_id in _check_id_list(world.get("scene_ids"), f"$.worlds[{world_id}].scene_ids", errors):
            _check_reference(scene_id, scenes, f"$.worlds[{world_id}].scene_ids", errors)
        if "sector_budget" in world and not isinstance(world["sector_budget"], dict):
            _issue(errors, f"$.worlds[{world_id}].sector_budget", "sector_budget must be an object.", "type_error")
    for scene_id, scene in scenes.items():
        world_id = scene.get("world_id")
        world = worlds.get(world_id) if isinstance(world_id, str) else None
        if world is not None and not _is_listed_id(world, "scene_ids", scene_id):
            _issue(errors, f"$.scenes[{scene_id}].world_id", "Owning world does not list this scene in scene_ids.", "relationship_mismatch")
        for entity_id in _check_id_list(scene.get("entity_ids"), f"$.scenes[{scene_id}].entity_ids", errors):
            _check_reference(entity_id, entities, f"$.scenes[{scene_id}].entity_ids", errors)
        for graph_id in _check_id_list(scene.get("graph_ids"), f"$.scenes[{scene_id}].graph_ids", errors):
            _check_reference(graph_id, graphs, f"$.scenes[{scene_id}].graph_ids", errors)
    for entity_id, entity in entities.items():
        scene_id_ref = entity.get("scene_id")
        scene = scenes.get(scene_id_ref) if isinstance(scene_id_ref, str) else None
        if scene is not None and not _is_listed_id(scene, "entity_ids", entity_id):
            _issue(errors, f"$.entities[{entity_id}].scene_id", "Owning scene does not list this entity in entity_ids.", "relationship_mismatch")
        for component_id in _check_id_list(entity.get("component_ids"), f"$.entities[{entity_id}].component_ids", errors):
            _check_reference(component_id, components, f"$.entities[{entity_id}].component_ids", errors)
    for graph_id, graph in graphs.items():
        _check_reference(graph.get("scene_id"), scenes, f"$.graphs[{graph_id}].scene_id", errors)
        scene_id_ref = graph.get("scene_id")
        scene = scenes.get(scene_id_ref) if isinstance(scene_id_ref, str) else None
        if scene is not None and not _is_listed_id(scene, "graph_ids", graph_id):
            _issue(errors, f"$.graphs[{graph_id}].scene_id", "Owning scene does not list this graph in graph_ids.", "relationship_mismatch")
    for component_id, component in components.items():
        entity_id_ref = component.get("entity_id")
        entity = entities.get(entity_id_ref) if isinstance(entity_id_ref, str) else None
        if entity is not None and not _is_listed_id(entity, "component_ids", component_id):
            _issue(errors, f"$.components[{component_id}].entity_id", "Owning entity does not list this component in component_ids.", "relationship_mismatch")
    task_idempotency_keys: dict[str, str] = {}
    for task_id, task in agent_tasks.items():
        idempotency_key = task.get("idempotency_key")
        if idempotency_key is not None:
            if isinstance(idempotency_key, str) and idempotency_key in task_idempotency_keys:
                _issue(errors, f"$.agent_tasks[{task_id}].idempotency_key",
                       f"Idempotency key is already used by task {task_idempotency_keys[idempotency_key]!r}.",
                       "duplicate_idempotency_key")
            elif isinstance(idempotency_key, str):
                task_idempotency_keys[idempotency_key] = task_id
    for provenance_id, provenance_record in provenance.items():
        asset_id = provenance_record.get("asset_ref_id")
        asset_record = assets.get(asset_id) if isinstance(asset_id, str) else None
        if asset_record is not None:
            if provenance_record.get("content_sha256") != asset_record.get("content_sha256"):
                _issue(errors, f"$.provenance[{provenance_id}].content_sha256",
                       "Provenance content hash must match the referenced AssetRef.", "provenance_hash_mismatch")
            if provenance_record.get("license") != asset_record.get("license"):
                _issue(errors, f"$.provenance[{provenance_id}].license",
                       "Provenance license must match the referenced AssetRef license.", "provenance_license_mismatch")
    _validate_task_dependencies(agent_tasks, errors)

    return {
        "valid": not errors,
        "errors": errors,
        "schema_version": version,
        "record_counts": {
            "worlds": len(worlds), "scenes": len(scenes), "entities": len(entities),
            "components": len(components), "asset_refs": len(assets), "graphs": len(graphs),
            "build_profiles": len(build_profiles), "agent_tasks": len(agent_tasks),
            "provenance": len(provenance),
        },
    }


def serialize_document(document: Any) -> str:
    """Validate then serialize a canonical current-version IR document."""
    return canonical_json(document, validate=True)


def deserialize_document(source: str) -> dict[str, Any]:
    """Parse, migrate a supported legacy version and validate a document."""
    parsed = parse_document_json(source)
    migrated = migrate_document(parsed)
    result = validate_document(migrated)
    if not result["valid"]:
        raise IRValidationError(result["errors"])
    return migrated


def export_aef001_validation_payloads(document: Any) -> dict[str, list[dict[str, Any]]]:
    """Project canonical IR records into payloads accepted by the AEF-001 validators."""
    validation = validate_document(document)
    if not validation["valid"]:
        raise IRValidationError(validation["errors"])

    narrative_graphs: list[dict[str, Any]] = []
    for graph in document["graphs"]:
        if graph["kind"] != "narrative":
            continue
        narrative_graphs.append({
            "graph_id": graph["id"],
            "scene_id": graph["scene_id"],
            "start_node": graph["start_node_id"],
            "nodes": [{"id": node["id"], "kind": node["kind"]} for node in graph["nodes"]],
            "edges": [
                {"source": edge["source_node_id"], "target": edge["target_node_id"]}
                for edge in graph["edges"]
            ],
        })

    world_sectors = []
    for world in document["worlds"]:
        if "sector_budget" in world:
            payload = copy.deepcopy(world["sector_budget"])
            payload.setdefault("sector_id", world["id"])
            world_sectors.append(payload)

    android_profiles = []
    for profile in document["build_profiles"]:
        if "android_performance" in profile:
            payload = copy.deepcopy(profile["android_performance"])
            payload.setdefault("profile_id", profile["id"])
            android_profiles.append(payload)

    asset_preflights = []
    for asset in document["asset_refs"]:
        if "preflight" in asset:
            payload = copy.deepcopy(asset["preflight"])
            payload.setdefault("asset_id", asset["id"])
            asset_preflights.append(payload)

    provenance_entries = []
    for entry in document["provenance"]:
        provenance_entries.append({
            "asset_id": entry["asset_ref_id"],
            "source": entry["source"],
            "license": entry["license"],
            "author": entry["author"],
            "content_sha256": entry["content_sha256"],
            "tool": entry.get("tool", "manual"),
            "prompt": entry.get("prompt", ""),
            "human_modifications": copy.deepcopy(entry.get("human_modifications", [])),
        })

    return {
        "narrative_graphs": narrative_graphs,
        "world_sectors": world_sectors,
        "android_profiles": android_profiles,
        "asset_preflights": asset_preflights,
        "provenance_entries": provenance_entries,
    }


def import_aef001_validation_payloads(base_document: Any, payloads: Any) -> dict[str, Any]:
    """Merge validated AEF-001 fixture payloads into an existing canonical IR skeleton.

    The caller must provide explicit World, Scene, BuildProfile and AssetRef
    identities in the base document. A Graph can be updated by its explicit ID or
    created with a new explicit graph_id and an existing scene_id. Ownership records
    are never invented.
    """
    base_validation = validate_document(base_document)
    if not base_validation["valid"]:
        raise IRValidationError(base_validation["errors"])
    if not isinstance(payloads, dict):
        raise IRValidationError([{
            "code": "invalid_aef001_payloads",
            "path": "$",
            "message": "AEF-001 payload bundle must be an object.",
        }])

    allowed_sections = {
        "narrative_graphs", "world_sectors", "android_profiles",
        "asset_preflights", "provenance_entries",
    }
    non_string_sections = [key for key in payloads if not isinstance(key, str)]
    if non_string_sections:
        raise IRValidationError([{
            "code": "invalid_aef001_section_key",
            "path": "$",
            "message": "AEF-001 section names must be strings.",
        }])

    unknown_sections = sorted(key for key in payloads if key not in allowed_sections)
    if unknown_sections:
        raise IRValidationError([{
            "code": "unknown_aef001_section",
            "path": "$",
            "message": "Unsupported AEF-001 sections: " + ", ".join(unknown_sections) + ".",
        }])

    try:
        normalized_payloads = _normalise_json(payloads)
        serialized_payloads = json.dumps(
            normalized_payloads, ensure_ascii=False, allow_nan=False,
            sort_keys=True, separators=(",", ":"),
        )
        if len(serialized_payloads.encode("utf-8")) > MAX_DOCUMENT_BYTES:
            raise ValueError(f"AEF-001 payload bundle exceeds {MAX_DOCUMENT_BYTES} bytes.")
    except (TypeError, ValueError, RecursionError, UnicodeError) as exc:
        raise IRValidationError([{
            "code": "invalid_aef001_payloads",
            "path": "$",
            "message": str(exc),
        }]) from exc

    sections: dict[str, list[dict[str, Any]]] = {}
    payload_errors: list[dict[str, str]] = []
    for section_name in sorted(allowed_sections):
        items = normalized_payloads.get(section_name, [])
        if not isinstance(items, list) or len(items) > MAX_COLLECTION_ITEMS:
            _issue(
                payload_errors,
                f"$.{section_name}",
                f"Expected an array of at most {MAX_COLLECTION_ITEMS} objects.",
                "type_error",
            )
            continue
        valid_items: list[dict[str, Any]] = []
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                _issue(payload_errors, f"$.{section_name}[{index}]", "Expected an object.", "type_error")
            else:
                valid_items.append(item)
        sections[section_name] = valid_items
    if payload_errors:
        raise IRValidationError(payload_errors)

    result = copy.deepcopy(base_document)
    world_index = {item["id"]: item for item in result["worlds"]}
    scene_index = {item["id"]: item for item in result["scenes"]}
    graph_index = {item["id"]: item for item in result["graphs"]}
    profile_index = {item["id"]: item for item in result["build_profiles"]}
    asset_index = {item["id"]: item for item in result["asset_refs"]}
    imported_world_ids: set[str] = set()
    imported_profile_ids: set[str] = set()
    imported_asset_ids: set[str] = set()
    imported_graph_ids: set[str] = set()

    for index, budget in enumerate(sections["world_sectors"]):
        world_id = budget.get("sector_id")
        if isinstance(world_id, str) and world_id in imported_world_ids:
            _issue(payload_errors, f"$.world_sectors[{index}].sector_id", "Duplicate sector_id in AEF-001 import bundle.", "duplicate_reference")
            continue
        if isinstance(world_id, str):
            imported_world_ids.add(world_id)
        world = world_index.get(world_id) if isinstance(world_id, str) else None
        if world is None:
            _issue(payload_errors, f"$.world_sectors[{index}].sector_id", "sector_id must resolve to an existing World.", "unresolved_reference")
            continue
        world["sector_budget"] = copy.deepcopy(budget)

    for index, profile in enumerate(sections["android_profiles"]):
        profile_id = profile.get("profile_id")
        if isinstance(profile_id, str) and profile_id in imported_profile_ids:
            _issue(payload_errors, f"$.android_profiles[{index}].profile_id", "Duplicate profile_id in AEF-001 import bundle.", "duplicate_reference")
            continue
        if isinstance(profile_id, str):
            imported_profile_ids.add(profile_id)
        target = profile_index.get(profile_id) if isinstance(profile_id, str) else None
        if target is None:
            _issue(payload_errors, f"$.android_profiles[{index}].profile_id", "profile_id must resolve to an existing BuildProfile.", "unresolved_reference")
            continue
        target["android_performance"] = copy.deepcopy(profile)

    for index, preflight in enumerate(sections["asset_preflights"]):
        asset_id = preflight.get("asset_id")
        if isinstance(asset_id, str) and asset_id in imported_asset_ids:
            _issue(payload_errors, f"$.asset_preflights[{index}].asset_id", "Duplicate asset_id in AEF-001 import bundle.", "duplicate_reference")
            continue
        if isinstance(asset_id, str):
            imported_asset_ids.add(asset_id)
        target = asset_index.get(asset_id) if isinstance(asset_id, str) else None
        if target is None:
            _issue(payload_errors, f"$.asset_preflights[{index}].asset_id", "asset_id must resolve to an existing AssetRef.", "unresolved_reference")
            continue
        target["preflight"] = copy.deepcopy(preflight)

    for index, graph_payload in enumerate(sections["narrative_graphs"]):
        graph_id = graph_payload.get("graph_id")
        if not isinstance(graph_id, str) or _ID_RE.fullmatch(graph_id) is None:
            _issue(payload_errors, f"$.narrative_graphs[{index}].graph_id", "graph_id must be a canonical IR identifier.", "invalid_identifier")
            continue
        if graph_id in imported_graph_ids:
            _issue(payload_errors, f"$.narrative_graphs[{index}].graph_id", "Duplicate graph_id in AEF-001 import bundle.", "duplicate_reference")
            continue
        imported_graph_ids.add(graph_id)
        target = graph_index.get(graph_id)
        if target is None:
            scene_id = graph_payload.get("scene_id")
            target_scene = scene_index.get(scene_id) if isinstance(scene_id, str) else None
            if target_scene is None:
                _issue(payload_errors, f"$.narrative_graphs[{index}].scene_id", "A new Graph requires an explicit scene_id that resolves to an existing Scene.", "unresolved_reference")
                continue
            target = {"id": graph_id, "scene_id": scene_id}
            graph_index[graph_id] = target
            result["graphs"].append(target)
            target_scene["graph_ids"].append(graph_id)
        elif target.get("kind") != "narrative":
            _issue(payload_errors, f"$.narrative_graphs[{index}].graph_id", "AEF-001 narrative payload can only update an existing Graph whose kind is narrative.", "graph_kind_mismatch")
            continue
        elif "scene_id" in graph_payload and graph_payload["scene_id"] != target.get("scene_id"):
            _issue(payload_errors, f"$.narrative_graphs[{index}].scene_id", "Imported graph scene_id does not match the existing Graph owner.", "relationship_mismatch")
            continue
        allowed_graph_fields = {"graph_id", "scene_id", "start_node", "nodes", "edges", "cycle_policy", "metadata"}
        for field_name in sorted(set(graph_payload) - allowed_graph_fields):
            _issue(payload_errors, f"$.narrative_graphs[{index}].{field_name}", "Unknown AEF-001 narrative graph field.", "unknown_field")
        nodes_raw = graph_payload.get("nodes")
        edges_raw = graph_payload.get("edges", [])
        if not isinstance(nodes_raw, list) or not nodes_raw or len(nodes_raw) > MAX_COLLECTION_ITEMS:
            _issue(payload_errors, f"$.narrative_graphs[{index}].nodes", "nodes must be a non-empty bounded array.", "type_error")
            continue
        if not isinstance(edges_raw, list) or len(edges_raw) > MAX_COLLECTION_ITEMS:
            _issue(payload_errors, f"$.narrative_graphs[{index}].edges", "edges must be a bounded array.", "type_error")
            continue
        converted_nodes: list[dict[str, Any]] = []
        for node_index, node in enumerate(nodes_raw):
            node_path = f"$.narrative_graphs[{index}].nodes[{node_index}]"
            if not isinstance(node, dict):
                _issue(payload_errors, node_path, "Expected an object.", "type_error")
                continue
            if set(node) - {"id", "kind"}:
                _issue(payload_errors, node_path, "AEF-001 narrative nodes may contain only id and kind.", "unknown_field")
            node_id = node.get("id")
            node_kind = node.get("kind", "scene")
            ports: list[dict[str, Any]] = []
            if node_kind == "start":
                ports.append({"id": "out", "direction": "output", "data_type": "flow"})
            elif node_kind == "ending":
                ports.append({"id": "in", "direction": "input", "data_type": "flow"})
            else:
                ports.extend([
                    {"id": "in", "direction": "input", "data_type": "flow"},
                    {"id": "out", "direction": "output", "data_type": "flow"},
                ])
            converted_nodes.append({
                "id": node_id,
                "kind": node_kind,
                "ports": ports,
                "asset_ref_ids": [],
                "config": {},
            })

        converted_edges: list[dict[str, Any]] = []
        for edge_index, edge in enumerate(edges_raw):
            edge_path = f"$.narrative_graphs[{index}].edges[{edge_index}]"
            if not isinstance(edge, dict):
                _issue(payload_errors, edge_path, "Expected an object.", "type_error")
                continue
            if set(edge) - {"source", "target"}:
                _issue(payload_errors, edge_path, "AEF-001 narrative edges may contain only source and target.", "unknown_field")
            converted_edges.append({
                "id": f"edge-{edge_index:06d}",
                "source_node_id": edge.get("source"),
                "source_port_id": "out",
                "target_node_id": edge.get("target"),
                "target_port_id": "in",
            })

        target.update({
            "kind": "narrative",
            "start_node_id": graph_payload.get("start_node"),
            "cycle_policy": graph_payload.get("cycle_policy", "forbidden"),
            "nodes": converted_nodes,
            "edges": converted_edges,
        })
        if "metadata" in graph_payload:
            target["metadata"] = copy.deepcopy(graph_payload["metadata"])

    existing_provenance = {item["id"]: item for item in result["provenance"]}
    for index, entry in enumerate(sections["provenance_entries"]):
        allowed_provenance_fields = {
            "asset_id", "source", "license", "author", "content_sha256",
            "tool", "prompt", "human_modifications",
        }
        for field_name in sorted(set(entry) - allowed_provenance_fields):
            _issue(payload_errors, f"$.provenance_entries[{index}].{field_name}", "Unknown AEF-001 provenance field.", "unknown_field")
        asset_id = entry.get("asset_id")
        if not isinstance(asset_id, str) or asset_id not in asset_index:
            _issue(payload_errors, f"$.provenance_entries[{index}].asset_id", "asset_id must resolve to an existing AssetRef.", "unresolved_reference")
            continue
        identity = hashlib.sha256(
            json.dumps(entry, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest()
        provenance_id = f"prov-{identity[:32]}"
        provenance_record = {
            "id": provenance_id,
            "asset_ref_id": asset_id,
            "source": entry.get("source"),
            "license": entry.get("license"),
            "author": entry.get("author"),
            "content_sha256": entry.get("content_sha256"),
        }
        for optional_field in ("tool", "prompt", "human_modifications"):
            if optional_field in entry:
                provenance_record[optional_field] = copy.deepcopy(entry[optional_field])
        previous = existing_provenance.get(provenance_id)
        if previous is not None and previous != provenance_record:
            _issue(payload_errors, f"$.provenance_entries[{index}]", "Deterministic provenance ID collision.", "duplicate_identifier")
        elif previous is None:
            existing_provenance[provenance_id] = provenance_record
            result["provenance"].append(provenance_record)

    if payload_errors:
        raise IRValidationError(payload_errors)

    validation = validate_document(result)
    if not validation["valid"]:
        raise IRValidationError(validation["errors"])
    compatibility = validate_aef001_compatibility(result)
    if not compatibility["valid"]:
        errors = [
            {
                "code": "aef001_validation_failed",
                "path": f"$.{item['section']}[{item['index']}]",
                "message": "; ".join(item["errors"]),
            }
            for item in compatibility["errors"]
        ]
        raise IRValidationError(errors)
    return result


def validate_aef001_compatibility(document: Any) -> dict[str, Any]:
    """Run the existing AEF-001 validators over compatible canonical IR records."""
    payloads = export_aef001_validation_payloads(document)
    results = {
        "narrative_graphs": [validate_narrative_graph(item) for item in payloads["narrative_graphs"]],
        "world_sectors": [validate_world_sector(item) for item in payloads["world_sectors"]],
        "android_profiles": [validate_android_profile(item) for item in payloads["android_profiles"]],
        "asset_preflights": [preflight_asset(item) for item in payloads["asset_preflights"]],
        "provenance_entries": [build_provenance_entry(item) for item in payloads["provenance_entries"]],
    }
    errors = [
        {"section": section, "index": index, "errors": result.get("errors", [])}
        for section, items in results.items()
        for index, result in enumerate(items)
        if not result.get("valid", False)
    ]
    return {"valid": not errors, "errors": errors, "results": results}


def get_engine_mapping_contract(engine: str) -> dict[str, Any]:
    """Return a copy of the documented IR-to-engine mapping contract."""
    if not isinstance(engine, str) or engine not in ENGINE_MAPPING_CONTRACTS:
        raise ValueError(f"Unsupported engine {engine!r}; expected unity, unreal or godot.")
    contract = ENGINE_MAPPING_CONTRACTS[engine]
    return {
        "engine": engine,
        "contract_version": contract["contract_version"],
        "mappings": dict(contract["mappings"]),
        "constraints": list(contract["constraints"]),
    }


def build_engine_export_plan(document: Any, engine: str) -> dict[str, Any]:
    """Build a deterministic mapping manifest; it does not mutate or execute an engine project."""
    validation = validate_document(document)
    if not validation["valid"]:
        raise IRValidationError(validation["errors"])
    contract = get_engine_mapping_contract(engine)
    return {
        "ir_schema_version": CURRENT_SCHEMA_VERSION,
        "adapter_contract_version": contract["contract_version"],
        "engine": engine,
        "mappings": contract["mappings"],
        "records": {
            "project_id": document["project"]["id"],
            "world_ids": sorted(item["id"] for item in document["worlds"]),
            "scene_ids": sorted(item["id"] for item in document["scenes"]),
            "entity_ids": sorted(item["id"] for item in document["entities"]),
            "component_ids": sorted(item["id"] for item in document["components"]),
            "asset_ref_ids": sorted(item["id"] for item in document["asset_refs"]),
            "graph_ids": sorted(item["id"] for item in document["graphs"]),
            "build_profile_ids": sorted(item["id"] for item in document["build_profiles"]),
        },
        "constraints": contract["constraints"],
        "execution": "not_performed",
    }
