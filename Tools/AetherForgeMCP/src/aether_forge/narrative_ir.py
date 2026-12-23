"""Engine-independent, typed narrative authoring model.

Narrative IR is declarative content. It never imports, compiles or executes engine code.
Semantic graph validation is performed by production_ir.validate_document.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Mapping

_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
_NODE_KINDS = {"start", "scene", "choice", "action", "condition", "event", "data", "flow_control", "ending"}
_CYCLE_POLICIES = {"forbidden", "allowed"}
_PORT_DIRECTIONS = {"input", "output"}
_PORT_TYPES = {"flow", "any", "null", "boolean", "integer", "number", "string", "object", "array", "json"}
_MAX_NARRATIVE_ITEMS = 50_000
_MAX_NARRATIVE_BYTES = 8 * 1024 * 1024


def _require_id(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or _ID_RE.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be a canonical non-empty IR identifier.")
    return value


def _freeze_json(
    value: Any,
    *,
    path: str = "$",
    depth: int = 0,
    count: list[int] | None = None,
    byte_count: list[int] | None = None,
) -> Any:
    if count is None:
        count = [0]
    if byte_count is None:
        byte_count = [0]
    count[0] += 1
    if count[0] > 100_000:
        raise ValueError("Narrative IR config exceeds 100,000 JSON values.")
    if depth > 64:
        raise ValueError("Narrative IR config exceeds maximum JSON depth 64.")

    def account(raw_size: int) -> None:
        byte_count[0] += raw_size
        if byte_count[0] > _MAX_NARRATIVE_BYTES:
            raise ValueError(f"Narrative IR config exceeds {_MAX_NARRATIVE_BYTES} UTF-8 bytes.")

    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalised = unicodedata.normalize("NFC", value)
        encoded = normalised.encode("utf-8", errors="strict")
        account(len(encoded))
        return normalised
    if isinstance(value, int):
        account(len(str(value)))
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"Narrative IR config contains a non-finite number at {path}.")
        normalised_float = 0.0 if value == 0.0 else value
        account(len(repr(normalised_float)))
        return normalised_float
    if isinstance(value, (list, tuple)):
        if len(value) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"Narrative IR array at {path} exceeds {_MAX_NARRATIVE_ITEMS} items.")
        return tuple(
            _freeze_json(
                item,
                path=f"{path}[{index}]",
                depth=depth + 1,
                count=count,
                byte_count=byte_count,
            )
            for index, item in enumerate(value)
        )
    if isinstance(value, Mapping):
        if len(value) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"Narrative IR object at {path} exceeds {_MAX_NARRATIVE_ITEMS} fields.")
        frozen: dict[str, Any] = {}
        for key, item in value.items():
            if not isinstance(key, str):
                raise ValueError(f"Narrative IR config key at {path} must be a string.")
            normalised_key = unicodedata.normalize("NFC", key)
            encoded_key = normalised_key.encode("utf-8", errors="strict")
            account(len(encoded_key))
            if normalised_key in frozen:
                raise ValueError(f"Narrative IR config keys collide after Unicode NFC normalization at {path}.")
            frozen[normalised_key] = _freeze_json(
                item,
                path=f"{path}.{normalised_key}",
                depth=depth + 1,
                count=count,
                byte_count=byte_count,
            )
        return MappingProxyType(frozen)
    raise ValueError(f"Narrative IR config contains unsupported value {type(value).__name__} at {path}.")

def _thaw_json(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _thaw_json(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json(item) for item in value]
    return value


def _freeze_json_document(value: Any, *, path: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{path} must be a JSON object.")
    frozen = _freeze_json(value, path=path)
    canonical = json.dumps(
        _thaw_json(frozen),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    if len(canonical.encode("utf-8")) > _MAX_NARRATIVE_BYTES:
        raise ValueError(f"{path} exceeds {_MAX_NARRATIVE_BYTES} canonical UTF-8 bytes.")
    return frozen


def _require_mapping(value: Any, field_name: str, allowed: set[str], required: set[str]) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{field_name} must be an object.")
    if any(not isinstance(key, str) for key in value):
        raise ValueError(f"{field_name} keys must be strings.")
    missing = required - set(value)
    unknown = set(value) - allowed
    if missing:
        raise ValueError(f"{field_name} is missing fields: {', '.join(sorted(missing))}.")
    if unknown:
        raise ValueError(f"{field_name} contains unknown fields: {', '.join(sorted(unknown))}.")
    return value


@dataclass(frozen=True, slots=True)
class NarrativePortIR:
    id: str
    direction: str
    data_type: str
    required: bool = False

    def __post_init__(self) -> None:
        _require_id(self.id, "NarrativePortIR.id")
        if not isinstance(self.direction, str) or self.direction not in _PORT_DIRECTIONS:
            raise ValueError("NarrativePortIR.direction must be input or output.")
        if not isinstance(self.data_type, str) or self.data_type not in _PORT_TYPES:
            raise ValueError(f"Unsupported narrative port data type {self.data_type!r}.")
        if not isinstance(self.required, bool):
            raise ValueError("NarrativePortIR.required must be boolean.")

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "NarrativePortIR":
        value = _require_mapping(record, "port", {"id", "direction", "data_type", "required"},
                                 {"id", "direction", "data_type"})
        return cls(value["id"], value["direction"], value["data_type"], value.get("required", False))

    def to_record(self) -> dict[str, Any]:
        return {"id": self.id, "direction": self.direction, "data_type": self.data_type, "required": self.required}


@dataclass(frozen=True, slots=True)
class NarrativeNodeIR:
    id: str
    kind: str
    ports: tuple[NarrativePortIR, ...]
    component_id: str | None = None
    asset_ref_ids: tuple[str, ...] = ()
    config: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_id(self.id, "NarrativeNodeIR.id")
        if not isinstance(self.kind, str) or self.kind not in _NODE_KINDS:
            raise ValueError(f"Unsupported narrative node kind {self.kind!r}.")
        if not isinstance(self.ports, tuple) or len(self.ports) > _MAX_NARRATIVE_ITEMS or any(not isinstance(port, NarrativePortIR) for port in self.ports):
            raise ValueError(f"NarrativeNodeIR.ports must be a tuple of at most {_MAX_NARRATIVE_ITEMS} NarrativePortIR values.")
        port_ids = [port.id for port in self.ports]
        if len(set(port_ids)) != len(port_ids):
            raise ValueError("NarrativeNodeIR port IDs must be unique within a node.")
        if self.component_id is not None:
            _require_id(self.component_id, "NarrativeNodeIR.component_id")
        if not isinstance(self.asset_ref_ids, tuple) or len(self.asset_ref_ids) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"NarrativeNodeIR.asset_ref_ids must be a tuple of at most {_MAX_NARRATIVE_ITEMS} identifiers.")
        for asset_id in self.asset_ref_ids:
            _require_id(asset_id, "NarrativeNodeIR.asset_ref_ids")
        if len(set(self.asset_ref_ids)) != len(self.asset_ref_ids):
            raise ValueError("NarrativeNodeIR asset references must be unique.")
        if not isinstance(self.config, Mapping):
            raise ValueError("NarrativeNodeIR.config must be an object.")
        object.__setattr__(self, "config", _freeze_json_document(self.config, path="$.config"))

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "NarrativeNodeIR":
        value = _require_mapping(
            record, "node",
            {"id", "kind", "ports", "component_id", "asset_ref_ids", "config"},
            {"id", "kind", "ports"},
        )
        if not isinstance(value["ports"], list) or len(value["ports"]) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"node.ports must be an array of at most {_MAX_NARRATIVE_ITEMS} records.")
        raw_asset_ids = value.get("asset_ref_ids", [])
        if not isinstance(raw_asset_ids, list) or len(raw_asset_ids) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"node.asset_ref_ids must be an array of at most {_MAX_NARRATIVE_ITEMS} identifiers.")
        return cls(
            value["id"],
            value["kind"],
            tuple(NarrativePortIR.from_record(port) for port in value["ports"]),
            value.get("component_id"),
            tuple(raw_asset_ids),
            value.get("config", {}),
        )

    def to_record(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "id": self.id,
            "kind": self.kind,
            "ports": [port.to_record() for port in self.ports],
            "asset_ref_ids": list(self.asset_ref_ids),
            "config": _thaw_json(self.config),
        }
        if self.component_id is not None:
            result["component_id"] = self.component_id
        return result


@dataclass(frozen=True, slots=True)
class NarrativeEdgeIR:
    id: str
    source_node_id: str
    source_port_id: str
    target_node_id: str
    target_port_id: str

    def __post_init__(self) -> None:
        for name in ("id", "source_node_id", "source_port_id", "target_node_id", "target_port_id"):
            _require_id(getattr(self, name), f"NarrativeEdgeIR.{name}")

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "NarrativeEdgeIR":
        value = _require_mapping(
            record, "edge",
            {"id", "source_node_id", "source_port_id", "target_node_id", "target_port_id"},
            {"id", "source_node_id", "source_port_id", "target_node_id", "target_port_id"},
        )
        return cls(
            value["id"], value["source_node_id"], value["source_port_id"],
            value["target_node_id"], value["target_port_id"],
        )

    def to_record(self) -> dict[str, str]:
        return {
            "id": self.id,
            "source_node_id": self.source_node_id,
            "source_port_id": self.source_port_id,
            "target_node_id": self.target_node_id,
            "target_port_id": self.target_port_id,
        }


@dataclass(frozen=True, slots=True)
class NarrativeGraphIR:
    id: str
    scene_id: str
    start_node_id: str
    nodes: tuple[NarrativeNodeIR, ...]
    edges: tuple[NarrativeEdgeIR, ...]
    metadata: Mapping[str, Any] = field(default_factory=dict)
    cycle_policy: str = "forbidden"

    def __post_init__(self) -> None:
        _require_id(self.id, "NarrativeGraphIR.id")
        _require_id(self.scene_id, "NarrativeGraphIR.scene_id")
        _require_id(self.start_node_id, "NarrativeGraphIR.start_node_id")
        if not isinstance(self.cycle_policy, str) or self.cycle_policy not in _CYCLE_POLICIES:
            raise ValueError("NarrativeGraphIR.cycle_policy must be forbidden or allowed.")
        if (
            not isinstance(self.nodes, tuple)
            or not self.nodes
            or len(self.nodes) > _MAX_NARRATIVE_ITEMS
            or any(not isinstance(node, NarrativeNodeIR) for node in self.nodes)
        ):
            raise ValueError(
                f"NarrativeGraphIR.nodes must be a non-empty tuple of at most "
                f"{_MAX_NARRATIVE_ITEMS} NarrativeNodeIR values."
            )
        if not isinstance(self.edges, tuple) or len(self.edges) > _MAX_NARRATIVE_ITEMS or any(not isinstance(edge, NarrativeEdgeIR) for edge in self.edges):
            raise ValueError(f"NarrativeGraphIR.edges must be a tuple of at most {_MAX_NARRATIVE_ITEMS} NarrativeEdgeIR values.")
        if len({node.id for node in self.nodes}) != len(self.nodes):
            raise ValueError("NarrativeGraphIR node IDs must be unique.")
        if len({edge.id for edge in self.edges}) != len(self.edges):
            raise ValueError("NarrativeGraphIR edge IDs must be unique.")
        if not isinstance(self.metadata, Mapping):
            raise ValueError("NarrativeGraphIR.metadata must be an object.")
        frozen_metadata = _freeze_json_document(self.metadata, path="$.metadata")
        object.__setattr__(self, "metadata", frozen_metadata)

        envelope = {
            "id": self.id,
            "scene_id": self.scene_id,
            "kind": "narrative",
            "start_node_id": self.start_node_id,
            "cycle_policy": self.cycle_policy,
            "nodes": [],
            "edges": [],
            "metadata": _thaw_json(frozen_metadata),
        }
        encoded_size = len(json.dumps(
            envelope, ensure_ascii=False, allow_nan=False,
            sort_keys=True, separators=(",", ":"),
        ).encode("utf-8"))
        for index, node in enumerate(self.nodes):
            encoded_size += len(json.dumps(
                node.to_record(), ensure_ascii=False, allow_nan=False,
                sort_keys=True, separators=(",", ":"),
            ).encode("utf-8"))
            if index:
                encoded_size += 1
            if encoded_size > _MAX_NARRATIVE_BYTES:
                raise ValueError(f"NarrativeGraphIR exceeds {_MAX_NARRATIVE_BYTES} canonical UTF-8 bytes.")
        for index, edge in enumerate(self.edges):
            encoded_size += len(json.dumps(
                edge.to_record(), ensure_ascii=False, allow_nan=False,
                sort_keys=True, separators=(",", ":"),
            ).encode("utf-8"))
            if index:
                encoded_size += 1
            if encoded_size > _MAX_NARRATIVE_BYTES:
                raise ValueError(f"NarrativeGraphIR exceeds {_MAX_NARRATIVE_BYTES} canonical UTF-8 bytes.")

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "NarrativeGraphIR":
        value = _require_mapping(
            record, "graph",
            {"id", "scene_id", "kind", "start_node_id", "cycle_policy", "nodes", "edges", "metadata"},
            {"id", "scene_id", "kind", "start_node_id", "nodes", "edges"},
        )
        if not isinstance(value["kind"], str) or value["kind"] != "narrative":
            raise ValueError("NarrativeGraphIR can only parse graph records with kind='narrative'.")
        if (
            not isinstance(value["nodes"], list)
            or not value["nodes"]
            or len(value["nodes"]) > _MAX_NARRATIVE_ITEMS
        ):
            raise ValueError(f"NarrativeGraphIR nodes must be a non-empty array of at most {_MAX_NARRATIVE_ITEMS} records.")
        if not isinstance(value["edges"], list) or len(value["edges"]) > _MAX_NARRATIVE_ITEMS:
            raise ValueError(f"NarrativeGraphIR edges must be an array of at most {_MAX_NARRATIVE_ITEMS} records.")
        return cls(
            value["id"],
            value["scene_id"],
            value["start_node_id"],
            tuple(NarrativeNodeIR.from_record(node) for node in value["nodes"]),
            tuple(NarrativeEdgeIR.from_record(edge) for edge in value["edges"]),
            value.get("metadata", {}),
            value.get("cycle_policy", "forbidden"),
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "scene_id": self.scene_id,
            "kind": "narrative",
            "start_node_id": self.start_node_id,
            "cycle_policy": self.cycle_policy,
            "nodes": [node.to_record() for node in self.nodes],
            "edges": [edge.to_record() for edge in self.edges],
            "metadata": _thaw_json(self.metadata),
        }
