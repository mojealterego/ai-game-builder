"""Small MCP stdio server with a deliberately narrow, allow-listed tool surface."""

from __future__ import annotations

import json
import math
import re
import sys
from typing import Any, TextIO

from . import __version__
from .ports import UnityProjectPort
from .unity_adapter import FilesystemUnityProjectAdapter
from .production_ir import (
    IRValidationError,
    MAX_DOCUMENT_BYTES,
    build_engine_export_plan,
    canonical_sha256,
    import_aef001_validation_payloads,
    migrate_document,
    serialize_document,
    validate_aef001_compatibility,
    validate_document,
)
from .domain import (
    build_provenance_entry,
    preflight_asset,
    validate_android_profile,
    validate_narrative_graph,
    validate_world_sector,
)

PROTOCOL_VERSION = "2025-11-25"
MAX_MESSAGE_BYTES = MAX_DOCUMENT_BYTES + 1_048_576
_STDIO_CHUNK_CHARS = 64 * 1024
_STDIO_MAX_DISCARD_BYTES = 1 * 1024 * 1024

_UNITY_FILESYSTEM_ADAPTER = FilesystemUnityProjectAdapter()
UNITY_PROJECT_PORT = UnityProjectPort(
    inspect_project=_UNITY_FILESYSTEM_ADAPTER.inspect_project,
    plan_changes=_UNITY_FILESYSTEM_ADAPTER.plan_changes,
)

TOOLS: list[dict[str, Any]] = [
    {
        "name": "ir_validate_document",
        "title": "Validate Canonical Game Production IR",
        "description": "Validates the versioned engine-neutral project model, references, relationships, typed parameters and graph integrity. No engine execution or project writes.",
        "inputSchema": {"type": "object", "required": ["document"], "properties": {"document": {"type": "object"}}, "additionalProperties": False},
    },
    {
        "name": "ir_canonicalize_document",
        "title": "Canonicalize Game Production IR",
        "description": "Validates and returns deterministic canonical JSON and SHA-256 for an IR document.",
        "inputSchema": {"type": "object", "required": ["document"], "properties": {"document": {"type": "object"}}, "additionalProperties": False},
    },
    {
        "name": "ir_migrate_document",
        "title": "Migrate Game Production IR",
        "description": "Deterministically migrates supported legacy IR schema 0.9.0 to current schema 1.0.0, then validates it.",
        "inputSchema": {"type": "object", "required": ["document"], "properties": {"document": {"type": "object"}}, "additionalProperties": False},
    },
    {
        "name": "ir_import_aef001_payloads",
        "title": "Import AEF-001 fixtures into Canonical IR",
        "description": "Merges AEF-001 narrative, sector, Android, asset-preflight and provenance payloads into an existing IR skeleton with explicit World/Scene/BuildProfile/AssetRef IDs. A Graph is updated by graph_id or created only with an explicit graph_id and scene_id resolving to an existing Scene. Read-only and deterministic; unresolved ownership never creates placeholder records.",
        "inputSchema": {"type": "object", "required": ["base_document", "payloads"], "properties": {
            "base_document": {"type": "object"},
            "payloads": {"type": "object"},
        }, "additionalProperties": False},
    },
    {
        "name": "ir_validate_aef001",
        "title": "Run AEF-001 validators on Canonical IR",
        "description": "Runs the existing narrative, world-sector, Android performance, asset preflight and provenance validators over a valid canonical IR document.",
        "inputSchema": {"type": "object", "required": ["document"], "properties": {"document": {"type": "object"}}, "additionalProperties": False},
    },
    {
        "name": "ir_build_engine_export_plan",
        "title": "Build engine export mapping plan",
        "description": "Builds a deterministic, read-only mapping manifest for Unity, Unreal or Godot. Never executes an engine or writes a project.",
        "inputSchema": {"type": "object", "required": ["document", "engine"], "properties": {
            "document": {"type": "object"}, "engine": {"type": "string", "enum": ["unity", "unreal", "godot"]}
        }, "additionalProperties": False},
    },
    {
        "name": "unity_inspect_project",
        "title": "Inspect Unity project",
        "description": "Read-only deterministic Unity inventory with hashes, GUID conflicts and missing references. No execution or writes.",
        "inputSchema": {"type": "object", "required": ["root"], "properties": {"root": {"type": "string", "maxLength": 4096}}, "additionalProperties": False},
    },
    {
        "name": "unity_plan_changes",
        "title": "Plan Unity changes (dry-run)",
        "description": "Validates an Assets-only change proposal. Never writes, deletes, imports or executes.",
        "inputSchema": {"type": "object", "required": ["root", "operations"], "properties": {
            "root": {"type": "string", "maxLength": 4096},
            "operations": {"type": "array", "minItems": 1, "maxItems": 1000, "items": {"type": "object", "required": ["action", "path"], "properties": {
                "action": {"type": "string", "enum": ["create_asset", "replace_asset", "remove_asset"]},
                "path": {"type": "string", "minLength": 1, "maxLength": 4096}, "content_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}
            }, "additionalProperties": False}}
        }, "additionalProperties": False},
    },
    {
        "name": "narrative_validate_graph",
        "title": "Validate narrative graph",
        "description": "Checks node/edge references, single start, reachability, endings and structural dead ends. Does not claim SMT/Z3 condition solving.",
        "inputSchema": {
            "type": "object",
            "required": ["nodes"],
            "properties": {
                "start_node": {"type": "string", "maxLength": 128},
                "nodes": {"type": "array", "minItems": 1, "maxItems": 50000, "items": {"type": "object", "required": ["id"], "properties": {"id": {"type": "string", "minLength": 1, "maxLength": 128}, "kind": {"type": "string", "enum": ["start", "scene", "ending"]}}, "additionalProperties": False}},
                "edges": {"type": "array", "maxItems": 50000, "items": {"type": "object", "required": ["source", "target"], "properties": {"source": {"type": "string", "minLength": 1, "maxLength": 128}, "target": {"type": "string", "minLength": 1, "maxLength": 128}}, "additionalProperties": False}},
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "world_validate_sector",
        "title": "Validate open-world sector budget",
        "description": "Checks texture, geometry, NPC and deterministic-seed budgets for one world sector.",
        "inputSchema": {"type": "object", "required": ["sector_id", "texture_budget_mb", "texture_usage_mb", "geometry_budget_mb", "geometry_usage_mb", "active_npc_count", "max_active_npc_count", "deterministic_seed"], "properties": {
            "sector_id": {"type": "string", "minLength": 1, "maxLength": 128}, "texture_budget_mb": {"type": "number", "exclusiveMinimum": 0}, "texture_usage_mb": {"type": "number", "minimum": 0}, "geometry_budget_mb": {"type": "number", "exclusiveMinimum": 0}, "geometry_usage_mb": {"type": "number", "minimum": 0}, "active_npc_count": {"type": "integer", "minimum": 0}, "max_active_npc_count": {"type": "integer", "minimum": 0}, "deterministic_seed": {"type": "integer"}
        }, "additionalProperties": False},
    },
    {
        "name": "android_validate_profile",
        "title": "Validate Android performance profile",
        "description": "Checks frame-time, RAM, texture and thermal-headroom design budgets for an Android tier.",
        "inputSchema": {"type": "object", "required": ["profile_id", "target_fps", "cpu_frame_ms", "gpu_frame_ms", "ram_budget_mb", "texture_budget_mb", "thermal_headroom_percent"], "properties": {
            "profile_id": {"type": "string", "minLength": 1, "maxLength": 128}, "target_fps": {"type": "integer", "enum": [30, 60, 90, 120]}, "cpu_frame_ms": {"type": "number", "minimum": 0}, "gpu_frame_ms": {"type": "number", "minimum": 0}, "ram_budget_mb": {"type": "number", "exclusiveMinimum": 0}, "texture_budget_mb": {"type": "number", "minimum": 0}, "thermal_headroom_percent": {"type": "number", "minimum": 0, "maximum": 100}
        }, "additionalProperties": False},
    },
    {
        "name": "asset_preflight",
        "title": "Validate game asset",
        "description": "Checks mesh/texture budgets, normal-map convention, license metadata and first-party hero-asset review gates.",
        "inputSchema": {"type": "object", "required": ["asset_id", "target_engine", "license", "triangle_count", "max_triangles", "texture_width", "texture_height", "scale_m", "lod_count", "normal_map_convention", "target_normal_map_convention"], "properties": {
            "asset_id": {"type": "string", "minLength": 1, "maxLength": 128}, "target_engine": {"type": "string", "minLength": 1, "maxLength": 128}, "license": {"type": "string", "minLength": 1, "maxLength": 256}, "triangle_count": {"type": "integer", "minimum": 1}, "max_triangles": {"type": "integer", "minimum": 1}, "texture_width": {"type": "integer", "minimum": 1}, "texture_height": {"type": "integer", "minimum": 1}, "scale_m": {"type": "number", "exclusiveMinimum": 0}, "lod_count": {"type": "integer", "minimum": 1}, "normal_map_convention": {"type": "string", "enum": ["opengl", "directx"]}, "target_normal_map_convention": {"type": "string", "enum": ["opengl", "directx"]}, "normal_map_converted": {"type": "boolean"}, "hero_asset": {"type": "boolean"}, "human_reviewed": {"type": "boolean"}, "rig_validated": {"type": "boolean"}
        }, "additionalProperties": False},
    },
    {
        "name": "provenance_build_entry",
        "title": "Build asset provenance record",
        "description": "Creates a canonical SHA-256-hashed provenance record in memory. It does not write files or certify legal ownership.",
        "inputSchema": {"type": "object", "required": ["asset_id", "source", "license", "author", "content_sha256"], "properties": {
            "asset_id": {"type": "string", "minLength": 1, "maxLength": 128}, "source": {"type": "string", "minLength": 1, "maxLength": 1024}, "license": {"type": "string", "minLength": 1, "maxLength": 1024}, "author": {"type": "string", "minLength": 1, "maxLength": 1024}, "content_sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"}, "tool": {"type": "string", "maxLength": 256}, "prompt": {"type": "string", "maxLength": 32768}, "human_modifications": {"type": "array", "maxItems": 50000, "items": {"type": "string", "maxLength": 4096}}
        }, "additionalProperties": False},
    },
]

_TOOL_FUNCTIONS = {
    "ir_validate_document": lambda args: validate_document(args["document"]),
    "ir_canonicalize_document": lambda args: _canonicalize_ir_tool(args["document"]),
    "ir_migrate_document": lambda args: _migrate_ir_tool(args["document"]),
    "ir_import_aef001_payloads": lambda args: import_aef001_validation_payloads(args["base_document"], args["payloads"]),
    "ir_validate_aef001": lambda args: validate_aef001_compatibility(args["document"]),
    "ir_build_engine_export_plan": lambda args: build_engine_export_plan(args["document"], args["engine"]),
    "unity_inspect_project": lambda args: UNITY_PROJECT_PORT.inspect_project(args["root"]),
    "unity_plan_changes": lambda args: UNITY_PROJECT_PORT.plan_changes(args["root"], args["operations"]),
    "narrative_validate_graph": validate_narrative_graph,
    "world_validate_sector": validate_world_sector,
    "android_validate_profile": validate_android_profile,
    "asset_preflight": preflight_asset,
    "provenance_build_entry": build_provenance_entry,
}


def _canonicalize_ir_tool(document: Any) -> dict[str, Any]:
    validation = validate_document(document)
    if not validation["valid"]:
        return {"valid": False, "errors": validation["errors"]}
    canonical = serialize_document(document)
    return {
        "valid": True,
        "schema_version": validation["schema_version"],
        "canonical_json": canonical,
        "sha256": canonical_sha256(document),
    }


def _migrate_ir_tool(document: Any) -> dict[str, Any]:
    migrated = migrate_document(document)
    validation = validate_document(migrated)
    if not validation["valid"]:
        return {"valid": False, "errors": validation["errors"]}
    return {"valid": True, "document": migrated, "schema_version": validation["schema_version"]}


def _unique_rpc_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON numeric constant {value} is forbidden.")


def _finite_json_float(value: str) -> float:
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ValueError("Non-finite JSON number is forbidden.")
    return parsed


def _rpc_result(request_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _rpc_error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


def _validate_schema(value: Any, schema: dict[str, Any], path: str = "arguments") -> list[str]:
    """Validate the JSON Schema subset used by this server's tool contracts."""
    errors: list[str] = []
    expected_type = schema.get("type")
    type_valid = True
    if expected_type == "object":
        type_valid = isinstance(value, dict)
    elif expected_type == "array":
        type_valid = isinstance(value, list)
    elif expected_type == "string":
        type_valid = isinstance(value, str)
    elif expected_type == "integer":
        type_valid = isinstance(value, int) and not isinstance(value, bool)
    elif expected_type == "number":
        type_valid = (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and (not isinstance(value, float) or math.isfinite(value))
        )
    elif expected_type == "boolean":
        type_valid = isinstance(value, bool)
    if not type_valid:
        return [f"{path} musi mieć typ {expected_type}."]

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path} ma wartość spoza enum.")
    if isinstance(value, dict):
        for required_key in schema.get("required", []):
            if required_key not in value:
                errors.append(f"{path}.{required_key} jest wymagane.")
        properties = schema.get("properties", {})
        for key, child in value.items():
            if key not in properties:
                if schema.get("additionalProperties") is False:
                    errors.append(f"{path}.{key} nie jest dozwolone.")
                continue
            errors.extend(_validate_schema(child, properties[key], f"{path}.{key}"))
    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path} jest krótsze niż minLength.")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path} przekracza maxLength.")
        if errors:
            return errors
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path} ma mniej elementów niż minItems.")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path} przekracza maxItems.")
            return errors
        if isinstance(schema.get("items"), dict):
            for index, child in enumerate(value):
                errors.extend(_validate_schema(child, schema["items"], f"{path}[{index}]"))
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path} jest mniejsze niż minimum.")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errors.append(f"{path} musi być większe niż exclusiveMinimum.")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path} przekracza maximum.")
    if isinstance(value, str) and "pattern" in schema:
        if re.fullmatch(schema["pattern"], value) is None:
            errors.append(f"{path} nie pasuje do wymaganego wzorca.")
    return errors


def _text_result(value: Any, *, is_error: bool = False) -> dict[str, Any]:
    text = json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)
    result: dict[str, Any] = {"content": [{"type": "text", "text": text}]}
    if is_error:
        result["isError"] = True
    return result


def _discard_line_remainder(input_stream: TextIO, chunk: str) -> bool:
    """Drain a rejected line with a strict bound; return False if resynchronization fails."""
    discarded_bytes = 0
    while chunk and not chunk.endswith("\n"):
        try:
            discarded_bytes += len(chunk.encode("utf-8", errors="strict"))
        except UnicodeEncodeError:
            discarded_bytes += len(chunk) * 4
        if discarded_bytes > _STDIO_MAX_DISCARD_BYTES:
            return False
        chunk = input_stream.readline(_STDIO_CHUNK_CHARS)
    return True


def _read_bounded_line(input_stream: TextIO) -> tuple[str | None, str | None]:
    """Read one UTF-8 line with a bounded buffer and a strict byte limit."""
    chunks: list[str] = []
    total_bytes = 0
    while True:
        chunk = input_stream.readline(_STDIO_CHUNK_CHARS)
        if not chunk:
            if not chunks:
                return None, None
            return "".join(chunks), None
        try:
            chunk_bytes = len(chunk.encode("utf-8", errors="strict"))
        except UnicodeEncodeError:
            drained = _discard_line_remainder(input_stream, chunk)
            return None, "invalid_utf8" if drained else "unrecoverable"
        if total_bytes + chunk_bytes > MAX_MESSAGE_BYTES:
            drained = _discard_line_remainder(input_stream, chunk)
            return None, "too_large" if drained else "unrecoverable"
        chunks.append(chunk)
        total_bytes += chunk_bytes
        if chunk.endswith("\n"):
            return "".join(chunks), None


def _is_valid_rpc_id(value: Any) -> bool:
    """JSON-RPC 2.0 IDs are valid Unicode strings, finite numbers, or null."""
    if value is None:
        return True
    if isinstance(value, str):
        try:
            value.encode("utf-8", errors="strict")
        except UnicodeEncodeError:
            return False
        return True
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    return isinstance(value, float) and math.isfinite(value)


def dispatch(message: Any) -> dict[str, Any] | None:
    """Handle one decoded JSON-RPC message. Notifications return None."""
    if not isinstance(message, dict):
        return _rpc_error(None, -32600, "Invalid JSON-RPC request")

    has_id = "id" in message
    request_id = message.get("id")
    valid_id = not has_id or _is_valid_rpc_id(request_id)
    response_id = request_id if has_id and valid_id else None
    if message.get("jsonrpc") != "2.0":
        return _rpc_error(response_id, -32600, "Invalid JSON-RPC request")
    if not valid_id:
        return _rpc_error(None, -32600, "Invalid JSON-RPC request identifier")
    method = message.get("method")
    params = message.get("params", {})
    if not isinstance(method, str):
        return _rpc_error(request_id, -32600, "Missing method")
    try:
        method.encode("utf-8", errors="strict")
    except UnicodeEncodeError:
        return _rpc_error(request_id, -32600, "Method must contain valid Unicode text")

    is_notification = "id" not in message

    def reply(payload: dict[str, Any]) -> dict[str, Any] | None:
        return None if is_notification else payload

    if "params" in message and not isinstance(params, (dict, list)):
        return reply(_rpc_error(request_id, -32600, "Invalid request parameters"))

    if method.startswith("notifications/"):
        if is_notification:
            return None
        return reply(_rpc_error(request_id, -32601, "Notification methods cannot be invoked as requests"))
    if method == "initialize":
        requested = params.get("protocolVersion") if isinstance(params, dict) else None
        return reply(_rpc_result(request_id, {
            "protocolVersion": requested if requested == PROTOCOL_VERSION else PROTOCOL_VERSION,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "aether-forge-mcp", "version": __version__},
            "instructions": "AETHER-FORGE deterministic validation core. Engine writes and arbitrary code execution are not exposed.",
        }))
    if method == "ping":
        return reply(_rpc_result(request_id, {}))
    if method == "tools/list":
        return reply(_rpc_result(request_id, {"tools": TOOLS}))
    if method == "tools/call":
        if not isinstance(params, dict):
            return reply(_rpc_error(request_id, -32602, "params must be an object"))
        name = params.get("name")
        arguments = params.get("arguments", {})
        if not isinstance(name, str) or name not in _TOOL_FUNCTIONS:
            return reply(_rpc_result(request_id, _text_result({"error": "Unknown tool", "allowed_tools": sorted(_TOOL_FUNCTIONS)}, is_error=True)))
        if not isinstance(arguments, dict):
            return reply(_rpc_result(request_id, _text_result({"error": "Tool arguments must be an object"}, is_error=True)))
        tool_definition = next(tool for tool in TOOLS if tool["name"] == name)
        schema_errors = _validate_schema(arguments, tool_definition["inputSchema"])
        if schema_errors:
            return reply(_rpc_result(request_id, _text_result({"valid": False, "errors": schema_errors}, is_error=True)))
        try:
            value = _TOOL_FUNCTIONS[name](arguments)
        except (TypeError, ValueError, KeyError, OverflowError) as exc:
            result = _text_result({"error": "Invalid tool arguments", "detail": str(exc)}, is_error=True)
            return reply(_rpc_result(request_id, result))
        try:
            result = _text_result(value, is_error=value.get("valid") is False)
        except (TypeError, ValueError, OverflowError, UnicodeError, RecursionError):
            result = _text_result({"error": "Tool returned a value that is not valid finite JSON"}, is_error=True)
        return reply(_rpc_result(request_id, result))
    return reply(_rpc_error(request_id, -32601, f"Method not found: {method}"))


def serve(input_stream: TextIO, output_stream: TextIO, error_stream: TextIO | None = None) -> None:
    """Serve newline-delimited JSON-RPC messages over stdio with bounded input reads."""
    while True:
        raw_line, read_error = _read_bounded_line(input_stream)
        if raw_line is None and read_error is None:
            return
        fatal_read = read_error == "unrecoverable"
        if fatal_read:
            response = _rpc_error(None, -32700, "Cannot safely resynchronize after rejected input; closing stream")
        elif read_error == "invalid_utf8":
            response = _rpc_error(None, -32700, "Input is not valid UTF-8 text")
        elif read_error == "too_large":
            response = _rpc_error(None, -32700, "Message exceeds maximum size")
        else:
            assert raw_line is not None
            try:
                message = json.loads(
                    raw_line,
                    object_pairs_hook=_unique_rpc_object,
                    parse_constant=_reject_json_constant,
                    parse_float=_finite_json_float,
                )
            except (json.JSONDecodeError, RecursionError, ValueError):
                response = _rpc_error(None, -32700, "Parse error, duplicate keys, non-finite number or excessive nesting")
            else:
                response = dispatch(message)
        if response is not None:
            output_stream.write(json.dumps(response, ensure_ascii=True, separators=(",", ":")) + "\n")
            output_stream.flush()
        if fatal_read:
            return

def main() -> None:
    """Console entry point. Protocol output is stdout; diagnostics are stderr only."""
    try:
        serve(sys.stdin, sys.stdout, sys.stderr)
    except BrokenPipeError:
        return


if __name__ == "__main__":
    main()
