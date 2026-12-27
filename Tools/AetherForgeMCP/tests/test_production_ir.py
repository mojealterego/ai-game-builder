import copy
import json
import random
import re
import unittest
from pathlib import Path

from aether_forge.narrative_ir import (
    NarrativeGraphIR,
    NarrativeNodeIR,
    NarrativePortIR,
    NarrativeEdgeIR,
)

from aether_forge.production_ir import (
    CURRENT_SCHEMA_VERSION,
    ENGINE_MAPPING_CONTRACTS,
    IRValidationError,
    MAX_DOCUMENT_BYTES,
    MAX_JSON_DEPTH,
    SCHEMA_URI,
    build_engine_export_plan,
    canonical_json,
    canonical_sha256,
    deserialize_document,
    export_aef001_validation_payloads,
    get_engine_mapping_contract,
    import_aef001_validation_payloads,
    migrate_document,
    parse_document_json,
    serialize_document,
    validate_aef001_compatibility,
    validate_document,
    _ASSET_URI_RE,
)


def valid_document():
    digest = "a" * 64
    return {
        "schema_version": CURRENT_SCHEMA_VERSION,
        "project": {
            "id": "project-main",
            "name": "Example Game",
            "description": "A canonical test project",
            "tags": ["test", "android"],
            "metadata": {"owner": "AETHER-FORGE"},
        },
        "worlds": [{
            "id": "world-main",
            "project_id": "project-main",
            "name": "Main World",
            "scene_ids": ["scene-main"],
            "settings": {"seed": 42},
            "sector_budget": {
                "texture_budget_mb": 512,
                "texture_usage_mb": 256,
                "geometry_budget_mb": 256,
                "geometry_usage_mb": 128,
                "active_npc_count": 12,
                "max_active_npc_count": 40,
                "deterministic_seed": 42,
            },
        }],
        "scenes": [{
            "id": "scene-main",
            "world_id": "world-main",
            "name": "Main Scene",
            "entity_ids": ["entity-player"],
            "graph_ids": ["graph-story"],
            "metadata": {},
        }],
        "entities": [{
            "id": "entity-player",
            "scene_id": "scene-main",
            "name": "Player",
            "component_ids": ["component-transform"],
            "asset_ref_ids": ["asset-player"],
        }],
        "components": [{
            "id": "component-transform",
            "entity_id": "entity-player",
            "type": "Transform",
            "schema_version": "1.0.0",
            "parameters": [
                {"name": "speed", "type": "number", "value": 4.5},
                {"name": "enabled", "type": "boolean", "value": True},
            ],
            "asset_ref_ids": ["asset-player"],
            "metadata": {},
        }],
        "asset_refs": [{
            "id": "asset-player",
            "uri": "asset://characters/player.glb",
            "media_type": "model/gltf-binary",
            "content_sha256": digest,
            "license": "CC0",
            "metadata": {"source_kind": "generated"},
            "preflight": {
                "target_engine": "unity",
                "license": "CC0",
                "triangle_count": 700,
                "max_triangles": 1000,
                "texture_width": 1024,
                "texture_height": 1024,
                "scale_m": 1.0,
                "lod_count": 3,
                "normal_map_convention": "directx",
                "target_normal_map_convention": "directx",
            },
        }],
        "graphs": [{
            "id": "graph-story",
            "scene_id": "scene-main",
            "kind": "narrative",
            "start_node_id": "start",
            "nodes": [
                {
                    "id": "start",
                    "kind": "start",
                    "ports": [{"id": "out", "direction": "output", "data_type": "flow"}],
                    "config": {},
                },
                {
                    "id": "middle",
                    "kind": "scene",
                    "ports": [
                        {"id": "in", "direction": "input", "data_type": "flow", "required": True},
                        {"id": "out", "direction": "output", "data_type": "flow"},
                    ],
                    "component_id": "component-transform",
                    "asset_ref_ids": ["asset-player"],
                    "config": {"dialogue": "Start"},
                },
                {
                    "id": "ending",
                    "kind": "ending",
                    "ports": [{"id": "in", "direction": "input", "data_type": "flow", "required": True}],
                    "config": {},
                },
            ],
            "edges": [
                {
                    "id": "edge-start-middle",
                    "source_node_id": "start",
                    "source_port_id": "out",
                    "target_node_id": "middle",
                    "target_port_id": "in",
                },
                {
                    "id": "edge-middle-ending",
                    "source_node_id": "middle",
                    "source_port_id": "out",
                    "target_node_id": "ending",
                    "target_port_id": "in",
                },
            ],
            "metadata": {"authoring": "narrative"},
        }],
        "build_profiles": [{
            "id": "profile-android",
            "project_id": "project-main",
            "engine": "unity",
            "target_platform": "android",
            "settings": {"development_build": False},
            "android_performance": {
                "target_fps": 60,
                "cpu_frame_ms": 8.0,
                "gpu_frame_ms": 9.0,
                "ram_budget_mb": 4096,
                "texture_budget_mb": 1024,
                "thermal_headroom_percent": 30,
            },
        }],
        "agent_tasks": [{
            "id": "task-build-graph",
            "project_id": "project-main",
            "task_type": "validate_graph",
            "status": "queued",
            "input": {"graph_id": "graph-story"},
            "depends_on": [],
            "idempotency_key": "project-main:validate:graph-story",
        }],
        "provenance": [{
            "id": "provenance-player",
            "asset_ref_id": "asset-player",
            "source": "generated",
            "license": "CC0",
            "author": "AETHER-FORGE",
            "content_sha256": digest,
            "tool": "asset-generator",
            "prompt": "Stylized player character",
            "human_modifications": ["scale adjusted"],
        }],
    }



class NarrativeIRModelTests(unittest.TestCase):
    def test_typed_narrative_ir_round_trip(self):
        record = valid_document()["graphs"][0]
        narrative = NarrativeGraphIR.from_record(record)
        restored = NarrativeGraphIR.from_record(narrative.to_record())
        self.assertEqual(restored, narrative)
        self.assertEqual(restored.id, "graph-story")
        self.assertEqual(restored.nodes[0].kind, "start")
        self.assertEqual(restored.edges[0].source_port_id, "out")

    def test_narrative_ir_cycle_policy_round_trip(self):
        record = valid_document()["graphs"][0]
        record["cycle_policy"] = "allowed"
        narrative = NarrativeGraphIR.from_record(record)
        restored = NarrativeGraphIR.from_record(narrative.to_record())
        self.assertEqual(restored.cycle_policy, "allowed")
        self.assertEqual(restored, narrative)

    def test_narrative_ir_config_is_deeply_immutable_and_detached(self):
        record = valid_document()["graphs"][0]
        record["nodes"][1]["config"] = {"nested": {"values": [1, 2]}}
        narrative = NarrativeGraphIR.from_record(record)
        record["nodes"][1]["config"]["nested"]["values"].append(3)
        node = next(item for item in narrative.nodes if item.id == "middle")
        self.assertEqual(node.config["nested"]["values"], (1, 2))
        with self.assertRaises(TypeError):
            node.config["nested"]["new"] = "blocked"
        with self.assertRaises(TypeError):
            node.config["nested"]["values"][0] = 9
        exported = narrative.to_record()
        exported["nodes"][1]["config"]["nested"]["values"].append(4)
        self.assertEqual(node.config["nested"]["values"], (1, 2))

    def test_narrative_ir_rejects_non_json_and_non_finite_config(self):
        record = valid_document()["graphs"][0]
        record["nodes"][1]["config"] = {"not_json": {1, 2}}
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)
        record["nodes"][1]["config"] = {"not_finite": float("inf")}
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_ir_config_byte_budget_includes_json_structure_overhead(self):
        record = valid_document()["graphs"][0]
        record["nodes"][1]["config"] = {"x": "x" * (MAX_DOCUMENT_BYTES - 4)}
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_ir_config_rejects_size_limit_overflow(self):
        record = valid_document()["graphs"][0]
        record["nodes"][1]["config"] = {"large": "x" * (MAX_DOCUMENT_BYTES + 1)}
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_graph_enforces_aggregate_canonical_byte_budget(self):
        large_value = "x" * (MAX_DOCUMENT_BYTES // 2 + 1024)
        nodes = (
            NarrativeNodeIR("node-start", "start", (
                NarrativePortIR("out", "output", "flow"),
            ), config={"payload": large_value}),
            NarrativeNodeIR("node-ending", "ending", (
                NarrativePortIR("in", "input", "flow"),
            ), config={"payload": large_value}),
        )
        with self.assertRaises(ValueError):
            NarrativeGraphIR(
                id="graph-large",
                scene_id="scene-main",
                start_node_id="node-start",
                nodes=nodes,
                edges=(),
            )

    def test_narrative_ir_from_record_checks_array_limits_before_object_creation(self):
        record = valid_document()["graphs"][0]
        record["nodes"][0]["ports"] = [None] * 50001
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

        record = valid_document()["graphs"][0]
        record["nodes"][0]["asset_ref_ids"] = ["asset-player"] * 50001
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

        record = valid_document()["graphs"][0]
        record["nodes"] = [None] * 50001
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

        record = valid_document()["graphs"][0]
        record["edges"] = [None] * 50001
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_ir_node_rejects_collection_limit_overflow(self):
        with self.assertRaises(ValueError):
            NarrativeNodeIR(
                id="node-size",
                kind="scene",
                ports=(NarrativePortIR("in", "input", "flow"),),
                asset_ref_ids=tuple("asset-size" for _ in range(50001)),
            )

    def test_narrative_ir_normalizes_nested_config_to_unicode_nfc(self):
        record = valid_document()["graphs"][0]
        record["nodes"][1]["config"] = {"label": "Cafe\u0301"}
        narrative = NarrativeGraphIR.from_record(record)
        node = next(item for item in narrative.nodes if item.id == "middle")
        self.assertEqual(node.config["label"], "Café")

    def test_narrative_ir_rejects_non_narrative_graph(self):
        record = valid_document()["graphs"][0]
        record["kind"] = "logic"
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_ir_rejects_engine_specific_fields(self):
        record = valid_document()["graphs"][0]
        record["unity_prefab_path"] = "Assets/Story.prefab"
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_port_rejects_invalid_direction_and_type(self):
        with self.assertRaises(ValueError):
            NarrativePortIR("port-x", [], "flow")
        with self.assertRaises(ValueError):
            NarrativePortIR("port-x", "output", [])

    def test_narrative_node_rejects_duplicate_port_ids(self):
        port = NarrativePortIR("same", "output", "flow")
        with self.assertRaises(ValueError):
            NarrativeNodeIR("node-x", "scene", (port, port))

    def test_narrative_ir_rejects_unhashable_node_kind_without_type_error(self):
        record = valid_document()["graphs"][0]
        record["nodes"][0]["kind"] = []
        with self.assertRaises(ValueError):
            NarrativeGraphIR.from_record(record)

    def test_narrative_ir_record_rejects_non_string_keys_deterministically(self):
        record = valid_document()["graphs"][0]
        record["nodes"][0][1] = "unexpected-integer-key"
        with self.assertRaisesRegex(ValueError, "keys must be strings"):
            NarrativeGraphIR.from_record(record)

    def test_narrative_graph_constructor_rejects_empty_nodes(self):
        with self.assertRaisesRegex(ValueError, "non-empty tuple"):
            NarrativeGraphIR(
                id="graph-empty",
                scene_id="scene-main",
                start_node_id="node-start",
                nodes=(),
                edges=(),
            )

    def test_narrative_edge_requires_all_typed_identifiers(self):
        with self.assertRaises(ValueError):
            NarrativeEdgeIR("edge-x", "start", "", "end", "in")

class CanonicalSchemaTests(unittest.TestCase):
    def test_published_asset_uri_pattern_matches_runtime_policy(self):
        schema_path = Path(__file__).parents[1] / "schemas" / "game-production-ir-1.0.0.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        pattern = schema["$defs"]["AssetRef"]["properties"]["uri"]["pattern"]
        self.assertEqual(pattern, _ASSET_URI_RE.pattern)
        accepted = (
            "asset://characters/player.glb",
            "https://example.test/player.glb",
            "ipfs://bafybeix/model.glb",
            "https://example.test:80/player.glb",
            "https://example.test:65535/player.glb",
        )
        rejected = (
            "unity://asset/Assets/Player.prefab",
            "HTTPS://example.test/player.glb",
            "https://user:secret@example.test/player.glb",
            "https://example.test/player.glb?token=secret",
            "https://example.test/player.glb#fragment",
            "asset://characters/café.glb",
            "https://example.test:65536/player.glb",
            "https://example.test:99999/player.glb",
            "https://example.test:",
            "https://[::1]:/player.glb",
            "https://example.test/player%ZZ.glb",
            "https://example.test/player%0d%0aHeader.glb",
            "https://exa%00mple.test/player.glb",
        )
        for uri in accepted:
            self.assertIsNotNone(re.fullmatch(pattern, uri), uri)
            document = valid_document()
            document["asset_refs"][0]["uri"] = uri
            self.assertTrue(validate_document(document)["valid"], uri)
        for uri in rejected:
            self.assertIsNone(re.fullmatch(pattern, uri), uri)
            document = valid_document()
            document["asset_refs"][0]["uri"] = uri
            self.assertFalse(validate_document(document)["valid"], uri)

        oversized_uri = "asset://" + ("a" * 4100)
        document = valid_document()
        document["asset_refs"][0]["uri"] = oversized_uri
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]))

    def test_provenance_size_limit_uses_canonical_nfc_bytes(self):
        document = valid_document()
        decomposed = "e\\u0301" * 8
        document["provenance"][0]["human_modifications"] = [decomposed] * 50000
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_provenance_records_enforce_metadata_limits(self):
        for mutation in (
            lambda record: record.update(tool="t" * 257),
            lambda record: record.update(prompt="p" * 32769),
            lambda record: record.update(human_modifications=["m" * 4097]),
            lambda record: record.update(human_modifications=["x" * 25] * 50000),
        ):
            document = valid_document()
            mutation(document["provenance"][0])
            self.assertFalse(validate_document(document)["valid"])

        valid = valid_document()
        valid["provenance"][0]["tool"] = "asset-builder"
        valid["provenance"][0]["prompt"] = "Create a low-poly prop"
        valid["provenance"][0]["human_modifications"] = ["scale adjusted"]
        self.assertTrue(validate_document(valid)["valid"])

    def test_published_schema_declares_runtime_collection_limits(self):
        schema_path = Path(__file__).parents[1] / "schemas" / "game-production-ir-1.0.0.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(schema["$defs"]["Project"]["properties"]["tags"]["maxItems"], 50000)
        self.assertEqual(schema["$defs"]["Component"]["properties"]["parameters"]["maxItems"], 50000)
        self.assertEqual(schema["$defs"]["Graph"]["properties"]["nodes"]["maxItems"], 50000)
        self.assertEqual(schema["$defs"]["Node"]["properties"]["ports"]["maxItems"], 50000)

    def test_published_json_schema_matches_runtime_contract(self):
        schema_path = Path(__file__).parents[1] / "schemas" / "game-production-ir-1.0.0.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["$id"], SCHEMA_URI)
        required = {
            "schema_version", "project", "worlds", "scenes", "entities", "components",
            "asset_refs", "graphs", "build_profiles", "agent_tasks", "provenance",
        }
        self.assertEqual(set(schema["required"]), required)
        self.assertEqual(schema["properties"]["schema_version"]["const"], CURRENT_SCHEMA_VERSION)
        self.assertIn("idempotency_key", schema["$defs"]["AgentTask"]["required"])
        self.assertEqual(schema["$defs"]["Graph"]["properties"]["cycle_policy"]["enum"], ["forbidden", "allowed"])
        self.assertEqual(schema["$defs"]["Graph"]["properties"]["nodes"]["minItems"], 1)
        self.assertEqual(schema["$defs"]["AssetRef"]["properties"]["uri"]["maxLength"], 4096)
        self.assertEqual(schema["$defs"]["Provenance"]["properties"]["tool"]["maxLength"], 256)
        self.assertEqual(schema["$defs"]["Provenance"]["properties"]["prompt"]["maxLength"], 32768)
        self.assertEqual(schema["$defs"]["Provenance"]["properties"]["human_modifications"]["items"]["maxLength"], 4096)
        self.assertEqual(schema["$defs"]["Provenance"]["x-aether-forge-max-canonical-bytes"], 1048576)

    def test_valid_document_has_expected_record_counts(self):
        result = validate_document(valid_document())
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["schema_version"], "1.0.0")
        self.assertEqual(result["record_counts"]["worlds"], 1)
        self.assertEqual(result["record_counts"]["components"], 1)
        self.assertEqual(result["record_counts"]["graphs"], 1)

    def test_required_root_collections_are_enforced(self):
        document = valid_document()
        del document["asset_refs"]
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["path"] == "$.asset_refs" for error in result["errors"]))

    def test_unknown_root_field_is_rejected(self):
        document = valid_document()
        document["unity_scene_path"] = "Assets/Main.unity"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unknown_field" for error in result["errors"]))

    def test_global_ids_must_be_unique(self):
        document = valid_document()
        document["asset_refs"][0]["id"] = "world-main"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "duplicate_identifier" for error in result["errors"]))

    def test_invalid_identifier_is_rejected(self):
        document = valid_document()
        document["entities"][0]["id"] = "../player"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "invalid_identifier" for error in result["errors"]))

    def test_engine_specific_asset_uri_is_rejected(self):
        document = valid_document()
        document["asset_refs"][0]["uri"] = "unity://asset/Assets/Player.prefab"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]))

    def test_malformed_url_authority_returns_validation_error(self):
        document = valid_document()
        document["asset_refs"][0]["uri"] = "https://["
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]))

    def test_canonical_uri_scheme_must_be_lowercase(self):
        document = valid_document()
        document["asset_refs"][0]["uri"] = "HTTPS://example.test/player.glb"
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]))

    def test_media_type_must_use_canonical_lowercase(self):
        document = valid_document()
        document["asset_refs"][0]["media_type"] = "Model/GLTF-Binary"
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["code"] == "invalid_media_type" for error in result["errors"]))

    def test_large_project_tag_collection_is_rejected(self):
        document = valid_document()
        document["project"]["tags"] = ["tag"] * 50001
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any("$.project.tags" == error["path"] for error in result["errors"]))

    def test_large_component_parameter_collection_is_rejected(self):
        document = valid_document()
        document["components"][0]["parameters"] = [None] * 50001
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["path"].endswith(".parameters") for error in result["errors"]))

    def test_asset_uri_rejects_invalid_ports(self):
        for uri in (
            "https://example.test:99999/player.glb",
            "https://example.test:not-a-port/player.glb",
            "asset://characters:12:34/player.glb",
        ):
            document = valid_document()
            document["asset_refs"][0]["uri"] = uri
            result = validate_document(document)
            self.assertFalse(result["valid"], uri)
            self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]), uri)

    def test_asset_uri_rejects_embedded_credentials_query_and_fragment(self):
        for uri in (
            "https://user:secret@example.test/player.glb",
            "https://example.test/player.glb?token=secret",
            "https://example.test/player.glb#fragment",
            "asset://characters/player.glb\n",
            "asset://characters/café.glb",
        ):
            document = valid_document()
            document["asset_refs"][0]["uri"] = uri
            result = validate_document(document)
            self.assertFalse(result["valid"], uri)
            self.assertTrue(any(error["code"] == "invalid_asset_uri" for error in result["errors"]), uri)

    def test_https_asset_uri_requires_authority(self):
        document = valid_document()
        document["asset_refs"][0]["uri"] = "https:player.glb"
        result = validate_document(document)
        self.assertFalse(result["valid"])

    def test_invalid_asset_hash_and_media_type_are_rejected(self):
        document = valid_document()
        document["asset_refs"][0]["content_sha256"] = "NOT-A-HASH"
        document["asset_refs"][0]["media_type"] = "gltf"
        result = validate_document(document)
        codes = {error["code"] for error in result["errors"]}
        self.assertIn("invalid_hash", codes)
        self.assertIn("invalid_media_type", codes)

    def test_component_parameter_types_are_checked(self):
        document = valid_document()
        document["components"][0]["parameters"][0]["value"] = "fast"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "type_mismatch" for error in result["errors"]))

    def test_boolean_is_not_accepted_as_integer_parameter(self):
        document = valid_document()
        document["components"][0]["parameters"] = [{"name": "count", "type": "integer", "value": True}]
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "type_mismatch" for error in result["errors"]))

    def test_overflowing_integer_is_rejected_as_number_without_exception(self):
        document = valid_document()
        document["components"][0]["parameters"][0]["value"] = 10 ** 1000
        result = validate_document(document)
        self.assertFalse(result["valid"])
        self.assertTrue(any(error["code"] == "type_mismatch" for error in result["errors"]))

    def test_duplicate_component_parameter_name_is_rejected(self):
        document = valid_document()
        document["components"][0]["parameters"].append({"name": "speed", "type": "number", "value": 2})
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "duplicate_parameter" for error in result["errors"]))

    def test_cross_collection_references_are_validated(self):
        document = valid_document()
        document["scenes"][0]["world_id"] = "missing-world"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unresolved_reference" for error in result["errors"]))

    def test_relationships_must_be_reciprocal(self):
        document = valid_document()
        document["worlds"][0]["scene_ids"] = []
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "relationship_mismatch" for error in result["errors"]))

    def test_scene_entity_relationship_must_be_reciprocal(self):
        document = valid_document()
        document["scenes"][0]["entity_ids"] = []
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "relationship_mismatch" for error in result["errors"]))

    def test_provenance_must_reference_existing_asset(self):
        document = valid_document()
        document["provenance"][0]["asset_ref_id"] = "missing-asset"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unresolved_reference" for error in result["errors"]))

    def test_agent_task_requires_non_empty_idempotency_key(self):
        document = valid_document()
        document["agent_tasks"][0].pop("idempotency_key")
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "missing_field" and error["path"].endswith(".idempotency_key") for error in result["errors"]))

        document = valid_document()
        document["agent_tasks"][0]["idempotency_key"] = ""
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "invalid_text" and error["path"].endswith(".idempotency_key") for error in result["errors"]))

    def test_task_status_requires_output_on_success(self):
        document = valid_document()
        document["agent_tasks"][0]["status"] = "succeeded"
        result = validate_document(document)
        self.assertTrue(any("succeeded task" in error["message"] for error in result["errors"]))

    def test_embedded_world_sector_id_must_match_world_owner(self):
        document = valid_document()
        document["worlds"][0]["sector_budget"]["sector_id"] = "other-world"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "relationship_mismatch" for error in result["errors"]))

    def test_embedded_android_profile_id_must_match_build_profile_owner(self):
        document = valid_document()
        document["build_profiles"][0]["android_performance"]["profile_id"] = "other-profile"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "relationship_mismatch" for error in result["errors"]))

    def test_asset_preflight_identity_and_license_must_match_asset_ref(self):
        document = valid_document()
        document["asset_refs"][0]["preflight"]["asset_id"] = "other-asset"
        document["asset_refs"][0]["preflight"]["license"] = "GPL-3.0"
        result = validate_document(document)
        self.assertGreaterEqual(
            sum(error["code"] in {"relationship_mismatch", "provenance_license_mismatch"} for error in result["errors"]),
            2,
        )

    def test_provenance_license_must_match_asset_ref_license(self):
        document = valid_document()
        document["provenance"][0]["license"] = "GPL-3.0"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "provenance_license_mismatch" for error in result["errors"]))

    def test_provenance_hash_must_match_asset_content_hash(self):
        document = valid_document()
        document["provenance"][0]["content_sha256"] = "b" * 64
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "provenance_hash_mismatch" for error in result["errors"]))

    def test_agent_task_idempotency_keys_must_be_unique(self):
        document = valid_document()
        second = copy.deepcopy(document["agent_tasks"][0])
        second["id"] = "task-build-graph-copy"
        document["agent_tasks"].append(second)
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "duplicate_idempotency_key" for error in result["errors"]))

    def test_task_dependency_cycle_is_rejected(self):
        document = valid_document()
        document["agent_tasks"] = [
            {"id": "task-a", "project_id": "project-main", "task_type": "a", "status": "queued", "input": {}, "depends_on": ["task-b"], "idempotency_key": "project-main:task-a"},
            {"id": "task-b", "project_id": "project-main", "task_type": "b", "status": "queued", "input": {}, "depends_on": ["task-a"], "idempotency_key": "project-main:task-b"},
        ]
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "dependency_cycle" for error in result["errors"]))

    def test_malformed_world_scene_membership_does_not_raise(self):
        for malformed in (None, 42, "not-an-array", {"scene-main": True}):
            document = valid_document()
            document["worlds"][0]["scene_ids"] = malformed
            result = validate_document(document)
            self.assertFalse(result["valid"])

    def test_malformed_scene_membership_lists_do_not_raise(self):
        for field in ("entity_ids", "graph_ids"):
            for malformed in (None, 42, "not-an-array", {"id": "value"}):
                document = valid_document()
                document["scenes"][0][field] = malformed
                result = validate_document(document)
                self.assertFalse(result["valid"])

    def test_malformed_entity_component_membership_does_not_raise(self):
        for malformed in (None, 42, "not-an-array", {"id": "value"}):
            document = valid_document()
            document["entities"][0]["component_ids"] = malformed
            result = validate_document(document)
            self.assertFalse(result["valid"])

    def test_unhashable_malformed_references_return_errors_not_exceptions(self):
        document = valid_document()
        document["scenes"][0]["world_id"] = ["bad"]
        document["entities"][0]["scene_id"] = ["bad"]
        document["components"][0]["entity_id"] = {"bad": "value"}
        document["graphs"][0]["scene_id"] = ["bad"]
        document["build_profiles"][0]["engine"] = []
        document["agent_tasks"][0]["status"] = []
        result = validate_document(document)
        self.assertFalse(result["valid"])

    def test_invalid_nested_graph_config_type_is_rejected(self):
        document = valid_document()
        document["graphs"][0]["nodes"][0]["config"] = []
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "type_error" for error in result["errors"]))


class GraphValidationTests(unittest.TestCase):
    def test_empty_graph_is_rejected(self):
        document = valid_document()
        document["graphs"][0]["nodes"] = []
        document["graphs"][0]["edges"] = []
        result = validate_document(document)
        self.assertTrue(any(error["path"].endswith(".nodes") for error in result["errors"]))

    def test_state_graph_requires_an_initial_state(self):
        document = self._cyclic_state_graph_document()
        document["graphs"][0].pop("start_node_id")
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "missing_field" for error in result["errors"]))

    def test_logic_graph_without_start_uses_all_source_nodes_for_reachability(self):
        document = valid_document()
        graph = document["graphs"][0]
        graph["kind"] = "logic"
        graph.pop("start_node_id")
        graph["nodes"] = [
            {"id": "source-a", "kind": "data", "ports": [{"id": "out", "direction": "output", "data_type": "number"}]},
            {"id": "source-b", "kind": "data", "ports": [{"id": "out", "direction": "output", "data_type": "number"}]},
            {"id": "target", "kind": "data", "ports": [
                {"id": "a", "direction": "input", "data_type": "number"},
                {"id": "b", "direction": "input", "data_type": "number"},
            ]},
        ]
        graph["edges"] = [
            {"id": "edge-a", "source_node_id": "source-a", "source_port_id": "out", "target_node_id": "target", "target_port_id": "a"},
            {"id": "edge-b", "source_node_id": "source-b", "source_port_id": "out", "target_node_id": "target", "target_port_id": "b"},
        ]
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_graph_ports_and_acyclic_edges_are_valid(self):
        result = validate_document(valid_document())
        self.assertTrue(result["valid"], result["errors"])

    def test_unresolved_node_and_port_references_are_rejected(self):
        document = valid_document()
        document["graphs"][0]["edges"][0]["source_port_id"] = "missing"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unresolved_reference" for error in result["errors"]))

    def test_edge_must_connect_output_to_input(self):
        document = valid_document()
        document["graphs"][0]["edges"][0]["target_port_id"] = "out"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "invalid_port" for error in result["errors"]))

    def test_incompatible_port_data_types_are_rejected(self):
        document = valid_document()
        document["graphs"][0]["nodes"][0]["ports"][0]["data_type"] = "integer"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "type_mismatch" for error in result["errors"]))

    def test_any_output_port_can_feed_concrete_non_flow_input(self):
        document = valid_document()
        document["graphs"][0]["nodes"][0]["ports"][0]["data_type"] = "any"
        document["graphs"][0]["nodes"][1]["ports"][0]["data_type"] = "string"
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_flow_output_cannot_feed_any_data_input(self):
        document = valid_document()
        document["graphs"][0]["nodes"][1]["ports"][0]["data_type"] = "any"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "type_mismatch" for error in result["errors"]))

    def test_integer_output_can_feed_number_input(self):
        document = valid_document()
        document["graphs"][0]["nodes"][0]["ports"][0]["data_type"] = "integer"
        document["graphs"][0]["nodes"][1]["ports"][0]["data_type"] = "number"
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_required_input_port_must_be_connected(self):
        document = valid_document()
        document["graphs"][0]["nodes"][1]["ports"][0]["required"] = True
        document["graphs"][0]["edges"] = [document["graphs"][0]["edges"][1]]
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unconnected_port" for error in result["errors"]))

    def test_parallel_edges_between_same_nodes_do_not_create_false_cycle(self):
        document = valid_document()
        graph = document["graphs"][0]
        graph["nodes"][1]["ports"].append({
            "id": "alternate-in", "direction": "input", "data_type": "flow",
        })
        graph["edges"].append({
            "id": "edge-start-middle-alternate",
            "source_node_id": "start",
            "source_port_id": "out",
            "target_node_id": "middle",
            "target_port_id": "alternate-in",
        })
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def _cyclic_state_graph_document(self):
        document = valid_document()
        graph = document["graphs"][0]
        graph["kind"] = "state"
        graph["nodes"][0]["ports"].append({
            "id": "loop-in", "direction": "input", "data_type": "flow",
        })
        graph["edges"].append({
            "id": "edge-loop",
            "source_node_id": "middle",
            "source_port_id": "out",
            "target_node_id": "start",
            "target_port_id": "loop-in",
        })
        return document

    def test_state_graph_cycles_are_allowed_by_default(self):
        document = self._cyclic_state_graph_document()
        result = validate_document(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_state_graph_can_explicitly_forbid_cycles(self):
        document = self._cyclic_state_graph_document()
        document["graphs"][0]["cycle_policy"] = "forbidden"
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "graph_cycle" for error in result["errors"]))

    def test_cycle_policy_is_validated(self):
        document = valid_document()
        document["graphs"][0]["cycle_policy"] = []
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "invalid_cycle_policy" for error in result["errors"]))

    def test_cycle_diagnostic_excludes_downstream_non_cyclic_nodes(self):
        document = valid_document()
        graph = document["graphs"][0]
        graph["kind"] = "logic"
        graph.pop("start_node_id")
        graph["nodes"] = [
            {"id": "root", "kind": "data", "ports": [{"id": "out", "direction": "output", "data_type": "flow"}]},
            {"id": "loop", "kind": "data", "ports": [
                {"id": "in", "direction": "input", "data_type": "flow"},
                {"id": "out", "direction": "output", "data_type": "flow"},
            ]},
            {"id": "tail", "kind": "data", "ports": [{"id": "in", "direction": "input", "data_type": "flow"}]},
        ]
        graph["edges"] = [
            {"id": "root-loop", "source_node_id": "root", "source_port_id": "out", "target_node_id": "loop", "target_port_id": "in"},
            {"id": "loop-self", "source_node_id": "loop", "source_port_id": "out", "target_node_id": "loop", "target_port_id": "in"},
            {"id": "loop-tail", "source_node_id": "loop", "source_port_id": "out", "target_node_id": "tail", "target_port_id": "in"},
        ]
        result = validate_document(document)
        cycle_errors = [error for error in result["errors"] if error["code"] == "graph_cycle"]
        self.assertEqual(len(cycle_errors), 1)
        self.assertIn("loop", cycle_errors[0]["message"])
        self.assertNotIn("tail", cycle_errors[0]["message"])

    def test_graph_cycles_are_rejected(self):
        document = valid_document()
        graph = document["graphs"][0]
        graph["edges"].append({
            "id": "edge-back",
            "source_node_id": "ending",
            "source_port_id": "in",
            "target_node_id": "start",
            "target_port_id": "out",
        })
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "graph_cycle" for error in result["errors"]))

    def test_narrative_unreachable_state_is_rejected(self):
        document = valid_document()
        document["graphs"][0]["nodes"].append({
            "id": "orphan",
            "kind": "scene",
            "ports": [
                {"id": "in", "direction": "input", "data_type": "flow"},
                {"id": "out", "direction": "output", "data_type": "flow"},
            ],
        })
        result = validate_document(document)
        self.assertTrue(any(error["code"] == "unreachable_state" for error in result["errors"]))

    def test_narrative_requires_exactly_one_start_and_one_or_more_endings(self):
        document = valid_document()
        document["graphs"][0]["nodes"] = [document["graphs"][0]["nodes"][1]]
        document["graphs"][0]["edges"] = []
        document["graphs"][0].pop("start_node_id")
        result = validate_document(document)
        codes = {error["code"] for error in result["errors"]}
        self.assertIn("invalid_graph_start", codes)
        self.assertIn("missing_graph_ending", codes)

    def test_validator_does_not_mutate_input_graph_nodes(self):
        document = valid_document()
        before = copy.deepcopy(document)
        validate_document(document)
        self.assertEqual(document, before)
        self.assertNotIn("_validated_ports", document["graphs"][0]["nodes"][0])


class CanonicalSerializationTests(unittest.TestCase):
    def test_canonical_json_and_hash_ignore_dictionary_insertion_order(self):
        first = valid_document()
        second = json.loads(json.dumps(first))
        second["project"] = dict(reversed(list(second["project"].items())))
        second["worlds"][0] = dict(reversed(list(second["worlds"][0].items())))
        self.assertEqual(canonical_json(first), canonical_json(second))
        self.assertEqual(canonical_sha256(first), canonical_sha256(second))

    def test_unicode_is_normalised_to_nfc(self):
        first = valid_document()
        second = valid_document()
        first["project"]["name"] = "Cafe\u0301"
        second["project"]["name"] = "Café"
        self.assertEqual(canonical_json(first), canonical_json(second))
        self.assertEqual(canonical_sha256(first), canonical_sha256(second))

    def test_non_finite_numbers_are_rejected(self):
        document = valid_document()
        document["components"][0]["parameters"][0]["value"] = float("nan")
        result = validate_document(document)
        self.assertFalse(result["valid"])

    def test_negative_zero_has_stable_canonical_representation(self):
        first = valid_document()
        second = valid_document()
        first["components"][0]["parameters"][0]["value"] = -0.0
        second["components"][0]["parameters"][0]["value"] = 0.0
        self.assertEqual(canonical_json(first), canonical_json(second))

    def test_serialize_deserialize_round_trip(self):
        document = valid_document()
        serialized = serialize_document(document)
        restored = deserialize_document(serialized)
        self.assertEqual(restored, document)
        self.assertEqual(canonical_sha256(restored), canonical_sha256(document))

    def test_serializer_rejects_invalid_document(self):
        document = valid_document()
        document["graphs"][0]["edges"] = []
        with self.assertRaises(IRValidationError):
            serialize_document(document)

    def test_parse_rejects_duplicate_json_keys(self):
        source = '{"schema_version":"1.0.0","schema_version":"0.9.0"}'
        with self.assertRaises(ValueError):
            parse_document_json(source)

    def test_strict_json_parser_rejects_invalid_unicode_and_nfc_key_collisions(self):
        with self.assertRaises(ValueError):
            parse_document_json('{"value":"\\ud800"}')
        with self.assertRaises(ValueError):
            parse_document_json("\ud800")
        with self.assertRaises(ValueError):
            parse_document_json('{"Café":1,"Cafe\u0301":2}')

    def test_parse_rejects_non_standard_nan(self):
        source = '{"value":NaN}'
        with self.assertRaises(ValueError):
            parse_document_json(source)

    def test_json_depth_and_size_limits_are_enforced(self):
        deeply_nested = {"value": 0}
        for _ in range(MAX_JSON_DEPTH + 3):
            deeply_nested = {"value": deeply_nested}
        with self.assertRaises(ValueError):
            canonical_json(deeply_nested, validate=False)
        oversized = {"value": "x" * MAX_DOCUMENT_BYTES}
        with self.assertRaises(ValueError):
            canonical_json(oversized, validate=False)


class MigrationAndInteropTests(unittest.TestCase):
    def legacy_document(self):
        legacy = valid_document()
        legacy["schema_version"] = "0.9.0"
        legacy["assets"] = legacy.pop("asset_refs")
        legacy["narrative_graphs"] = legacy.pop("graphs")
        legacy["scenes"][0]["graph_id"] = legacy["scenes"][0].pop("graph_ids")[0]
        for component in legacy["components"]:
            component.pop("schema_version")
            component.pop("asset_ref_ids")
        graph = legacy["narrative_graphs"][0]
        graph.pop("kind")
        graph.pop("start_node_id")
        graph.pop("metadata")
        for node in graph["nodes"]:
            node.pop("ports")
            node.pop("config")
            node.pop("asset_ref_ids", None)
        for edge in graph["edges"]:
            edge["source"] = edge.pop("source_node_id")
            edge["target"] = edge.pop("target_node_id")
            edge.pop("id")
            edge.pop("source_port_id")
            edge.pop("target_port_id")
        return legacy

    def test_legacy_090_migrates_to_current_version(self):
        migrated = migrate_document(self.legacy_document())
        self.assertEqual(migrated["schema_version"], CURRENT_SCHEMA_VERSION)
        self.assertIn("asset_refs", migrated)
        self.assertIn("graphs", migrated)
        self.assertTrue(validate_document(migrated)["valid"], validate_document(migrated)["errors"])

    def test_legacy_migration_is_deterministic_and_idempotent(self):
        legacy = self.legacy_document()
        first = migrate_document(legacy)
        second = migrate_document(legacy)
        self.assertEqual(first, second)
        self.assertEqual(migrate_document(first), first)

    def test_legacy_migration_generates_deterministic_agent_task_idempotency_key(self):
        legacy = self.legacy_document()
        legacy["agent_tasks"][0].pop("idempotency_key")
        first = migrate_document(legacy)
        second = migrate_document(legacy)
        migrated_key = first["agent_tasks"][0]["idempotency_key"]
        self.assertTrue(migrated_key.startswith("migrated:"))
        self.assertEqual(len(migrated_key), len("migrated:") + 64)
        self.assertEqual(migrated_key, second["agent_tasks"][0]["idempotency_key"])
        self.assertTrue(validate_document(first)["valid"])

    def test_migration_round_trip_serialization(self):
        migrated = deserialize_document(json.dumps(self.legacy_document()))
        self.assertTrue(validate_document(migrated)["valid"])
        self.assertEqual(migrated["schema_version"], CURRENT_SCHEMA_VERSION)

    def test_migration_rejects_invalid_current_and_legacy_documents(self):
        current = valid_document()
        current["graphs"][0]["edges"] = []
        with self.assertRaises(IRValidationError):
            migrate_document(current)

        legacy = self.legacy_document()
        legacy["project"]["name"] = ""
        with self.assertRaises(IRValidationError):
            migrate_document(legacy)

    def test_unsupported_schema_version_is_rejected(self):
        document = valid_document()
        document["schema_version"] = "2.0.0"
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_migration_depth_guard_runs_before_deep_copy(self):
        nested = {"value": "ok"}
        for _ in range(MAX_JSON_DEPTH + 4):
            nested = {"value": nested}
        document = {"schema_version": "0.9.0", "nested": nested}
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_migration_rejects_mixed_legacy_and_current_scene_graph_fields(self):
        document = self.legacy_document()
        document["scenes"][0]["graph_ids"] = ["graph-story"]
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_migration_rejects_mixed_legacy_and_current_edge_endpoints(self):
        document = self.legacy_document()
        document["narrative_graphs"][0]["edges"][0]["source_node_id"] = "start"
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_migration_rejects_malformed_legacy_graph_reference(self):
        document = self.legacy_document()
        document["scenes"][0]["graph_id"] = {"bad": "value"}
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_migration_rejects_non_array_legacy_graph_nodes(self):
        document = self.legacy_document()
        document["narrative_graphs"][0]["nodes"] = {"bad": "shape"}
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_legacy_document_with_conflicting_field_names_is_rejected(self):
        document = self.legacy_document()
        document["asset_refs"] = []
        with self.assertRaises(IRValidationError):
            migrate_document(document)

    def test_aef001_payloads_import_round_trip_into_explicit_ir_skeleton(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)

        base = copy.deepcopy(full_document)
        base["worlds"][0].pop("sector_budget")
        base["build_profiles"][0].pop("android_performance")
        base["asset_refs"][0].pop("preflight")
        base["provenance"] = []
        before = copy.deepcopy(base)

        imported = import_aef001_validation_payloads(base, payloads)
        repeated = import_aef001_validation_payloads(base, payloads)
        self.assertEqual(imported, repeated)
        self.assertEqual(canonical_sha256(imported), canonical_sha256(repeated))
        self.assertEqual(base, before)
        self.assertIn("sector_budget", imported["worlds"][0])
        self.assertIn("android_performance", imported["build_profiles"][0])
        self.assertIn("preflight", imported["asset_refs"][0])
        self.assertEqual(len(imported["provenance"]), 1)
        self.assertTrue(validate_aef001_compatibility(imported)["valid"])

    def test_aef001_import_can_create_graph_with_explicit_existing_scene_owner(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)

        base = copy.deepcopy(full_document)
        base["graphs"] = []
        base["scenes"][0]["graph_ids"] = []
        imported = import_aef001_validation_payloads(base, payloads)
        self.assertEqual(len(imported["graphs"]), 1)
        self.assertEqual(imported["graphs"][0]["id"], "graph-story")
        self.assertEqual(imported["graphs"][0]["scene_id"], "scene-main")
        self.assertEqual(imported["scenes"][0]["graph_ids"], ["graph-story"])
        self.assertTrue(validate_document(imported)["valid"])

    def test_aef001_import_rejects_unhashable_graph_id_without_raising_type_error(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)
        payloads["narrative_graphs"][0]["graph_id"] = ["malformed"]
        with self.assertRaises(IRValidationError) as raised:
            import_aef001_validation_payloads(full_document, payloads)
        self.assertTrue(any(error["code"] == "invalid_identifier" for error in raised.exception.errors))

    def test_aef001_narrative_import_cannot_overwrite_non_narrative_graph(self):
        base = valid_document()
        payloads = export_aef001_validation_payloads(base)
        base["graphs"][0]["kind"] = "state"
        base["graphs"][0]["cycle_policy"] = "allowed"
        with self.assertRaises(IRValidationError) as raised:
            import_aef001_validation_payloads(base, payloads)
        self.assertTrue(any(error["code"] == "graph_kind_mismatch" for error in raised.exception.errors))

    def test_aef001_import_cannot_create_graph_without_explicit_scene_owner(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)
        payloads["narrative_graphs"][0]["scene_id"] = None
        base = copy.deepcopy(full_document)
        base["graphs"] = []
        base["scenes"][0]["graph_ids"] = []
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(base, payloads)

    def test_aef001_import_rejects_duplicate_section_identities(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)
        payloads["world_sectors"].append(copy.deepcopy(payloads["world_sectors"][0]))
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(full_document, payloads)

    def test_aef001_import_requires_existing_scene_asset_world_and_profile_records(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)
        payloads["narrative_graphs"][0]["graph_id"] = "new-graph"
        payloads["narrative_graphs"][0]["scene_id"] = "missing-scene"
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(full_document, payloads)

        payloads = export_aef001_validation_payloads(full_document)
        payloads["world_sectors"][0]["sector_id"] = "missing-world"
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(full_document, payloads)

        payloads = export_aef001_validation_payloads(full_document)
        payloads["android_profiles"][0]["profile_id"] = "missing-profile"
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(full_document, payloads)

        payloads = export_aef001_validation_payloads(full_document)
        payloads["asset_preflights"][0]["asset_id"] = "missing-asset"
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(full_document, payloads)

    def test_aef001_import_rejects_unknown_payload_sections_and_bad_collections(self):
        base = valid_document()
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(base, {"unexpected": []})
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(base, {"world_sectors": {"not": "an array"}})

    def test_aef001_import_rejects_non_string_section_keys_without_type_error(self):
        base = valid_document()
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(base, {1: [], "unexpected": []})
        with self.assertRaises(IRValidationError):
            import_aef001_validation_payloads(base, {False: []})

    def test_aef001_import_provenance_ids_are_content_deterministic(self):
        full_document = valid_document()
        payloads = export_aef001_validation_payloads(full_document)
        base = copy.deepcopy(full_document)
        base["worlds"][0].pop("sector_budget")
        base["build_profiles"][0].pop("android_performance")
        base["asset_refs"][0].pop("preflight")
        base["provenance"] = []
        first = import_aef001_validation_payloads(base, payloads)
        second = import_aef001_validation_payloads(base, payloads)
        self.assertEqual(first["provenance"][0]["id"], second["provenance"][0]["id"])
        self.assertTrue(first["provenance"][0]["id"].startswith("prov-"))

    def test_existing_aef001_validators_accept_exported_ir_payloads(self):
        document = valid_document()
        payloads = export_aef001_validation_payloads(document)
        self.assertEqual(len(payloads["narrative_graphs"]), 1)
        self.assertEqual(len(payloads["world_sectors"]), 1)
        self.assertEqual(len(payloads["android_profiles"]), 1)
        self.assertEqual(len(payloads["asset_preflights"]), 1)
        self.assertEqual(len(payloads["provenance_entries"]), 1)
        self.assertEqual(payloads["narrative_graphs"][0]["graph_id"], "graph-story")
        self.assertEqual(payloads["narrative_graphs"][0]["scene_id"], "scene-main")
        result = validate_aef001_compatibility(document)
        self.assertTrue(result["valid"], result["errors"])

    def test_aef001_compatibility_returns_section_errors(self):
        document = valid_document()
        document["worlds"][0]["sector_budget"]["texture_usage_mb"] = 1000
        budget_result = validate_aef001_compatibility(document)
        self.assertFalse(budget_result["valid"])
        self.assertEqual(budget_result["errors"][0]["section"], "world_sectors")

        malformed = valid_document()
        malformed["graphs"][0]["nodes"].append({
            "id": "unreachable", "kind": "scene",
            "ports": [
                {"id": "in", "direction": "input", "data_type": "flow"},
                {"id": "out", "direction": "output", "data_type": "flow"},
            ],
        })
        with self.assertRaises(IRValidationError):
            validate_aef001_compatibility(malformed)

    def test_engine_mapping_contracts_exist_for_all_three_engines(self):
        for engine in ("unity", "unreal", "godot"):
            contract = get_engine_mapping_contract(engine)
            self.assertEqual(contract["engine"], engine)
            self.assertEqual(contract["contract_version"], "1.0.0")
            self.assertEqual(set(contract["mappings"]), {
                "Project", "World", "Scene", "Entity", "Component",
                "AssetRef", "Graph", "BuildProfile", "AgentTask", "Provenance",
            })

    def test_engine_export_plans_are_deterministic_and_do_not_execute(self):
        document = valid_document()
        for engine in ("unity", "unreal", "godot"):
            first = build_engine_export_plan(document, engine)
            second = build_engine_export_plan(document, engine)
            self.assertEqual(first, second)
            self.assertEqual(first["execution"], "not_performed")
            self.assertEqual(first["records"]["scene_ids"], ["scene-main"])

    def test_engine_mapping_contracts_are_immutable_and_return_detached_copies(self):
        with self.assertRaises(TypeError):
            ENGINE_MAPPING_CONTRACTS["unity"]["mappings"]["Project"] = "mutated"
        copy_contract = get_engine_mapping_contract("unity")
        copy_contract["mappings"]["Project"] = "caller mutation"
        copy_contract["constraints"].append("caller mutation")
        fresh_contract = get_engine_mapping_contract("unity")
        self.assertNotEqual(fresh_contract["mappings"]["Project"], "caller mutation")
        self.assertNotIn("caller mutation", fresh_contract["constraints"])

    def test_unknown_engine_mapping_is_rejected(self):
        with self.assertRaises(ValueError):
            get_engine_mapping_contract("unknown")

    def test_seeded_fuzzing_of_malformed_json_values_never_raises(self):
        rng = random.Random(20261222)

        def random_value(depth=0):
            if depth >= 4:
                return rng.choice([None, True, 17, 1.5, "invalid", []])
            choice = rng.randrange(6)
            if choice == 0:
                return None
            if choice == 1:
                return rng.choice([True, False, rng.randint(-10, 10)])
            if choice == 2:
                return "bad-" + str(rng.randint(0, 100))
            if choice == 3:
                return [random_value(depth + 1) for _ in range(rng.randrange(4))]
            if choice == 4:
                return {f"key-{i}": random_value(depth + 1) for i in range(rng.randrange(4))}
            return 0.5

        for _ in range(500):
            value = valid_document()
            section = rng.choice(["worlds", "scenes", "entities", "components", "asset_refs", "graphs", "build_profiles", "agent_tasks", "provenance"])
            value[section] = random_value()
            result = validate_document(value)
            self.assertIn("valid", result)
            self.assertIn("errors", result)


if __name__ == "__main__":
    unittest.main()
