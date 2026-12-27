import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aether_forge.server import MAX_MESSAGE_BYTES, dispatch, serve, _TOOL_FUNCTIONS


def valid_ir_document():
    return {
        "schema_version": "1.0.0",
        "project": {"id": "project-test", "name": "Test Project"},
        "worlds": [],
        "scenes": [],
        "entities": [],
        "components": [],
        "asset_refs": [],
        "graphs": [],
        "build_profiles": [],
        "agent_tasks": [],
        "provenance": [],
    }


class McpProtocolTests(unittest.TestCase):
    def test_initialize_negotiates_protocol(self):
        response = dispatch({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}})
        self.assertEqual(response["result"]["protocolVersion"], "2025-11-25")
        self.assertIn("tools", response["result"]["capabilities"])

    def test_tools_list_and_call(self):
        listing = dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {tool["name"] for tool in listing["result"]["tools"]}
        self.assertIn("narrative_validate_graph", names)
        self.assertIn("ir_validate_document", names)
        self.assertIn("ir_canonicalize_document", names)
        self.assertIn("ir_migrate_document", names)
        self.assertIn("ir_validate_aef001", names)
        self.assertIn("ir_import_aef001_payloads", names)
        self.assertIn("ir_build_engine_export_plan", names)
        call = dispatch({
            "jsonrpc": "2.0", "id": 3, "method": "tools/call",
            "params": {"name": "android_validate_profile", "arguments": {
                "profile_id": "mid", "target_fps": 30, "cpu_frame_ms": 20,
                "gpu_frame_ms": 20, "ram_budget_mb": 1000,
                "texture_budget_mb": 400, "thermal_headroom_percent": 20,
            }},
        })
        self.assertEqual(call["result"]["content"][0]["type"], "text")
        self.assertIn('"valid": true', call["result"]["content"][0]["text"])


    def test_ir_validate_and_canonicalize_tools(self):
        document = valid_ir_document()
        validation = dispatch({
            "jsonrpc": "2.0", "id": 31, "method": "tools/call",
            "params": {"name": "ir_validate_document", "arguments": {"document": document}},
        })
        validation_payload = json.loads(validation["result"]["content"][0]["text"])
        self.assertTrue(validation_payload["valid"])

        canonical = dispatch({
            "jsonrpc": "2.0", "id": 32, "method": "tools/call",
            "params": {"name": "ir_canonicalize_document", "arguments": {"document": document}},
        })
        canonical_payload = json.loads(canonical["result"]["content"][0]["text"])
        self.assertTrue(canonical_payload["valid"])
        self.assertEqual(len(canonical_payload["sha256"]), 64)
        self.assertIn('"schema_version":"1.0.0"', canonical_payload["canonical_json"])

    def test_ir_migration_and_aef001_interop_tools(self):
        legacy = valid_ir_document()
        legacy["schema_version"] = "0.9.0"
        legacy["assets"] = legacy.pop("asset_refs")
        legacy["narrative_graphs"] = legacy.pop("graphs")
        migrated = dispatch({
            "jsonrpc": "2.0", "id": 33, "method": "tools/call",
            "params": {"name": "ir_migrate_document", "arguments": {"document": legacy}},
        })
        migrated_payload = json.loads(migrated["result"]["content"][0]["text"])
        self.assertTrue(migrated_payload["valid"])
        self.assertEqual(migrated_payload["schema_version"], "1.0.0")

        compatibility = dispatch({
            "jsonrpc": "2.0", "id": 34, "method": "tools/call",
            "params": {"name": "ir_validate_aef001", "arguments": {"document": valid_ir_document()}},
        })
        compatibility_payload = json.loads(compatibility["result"]["content"][0]["text"])
        self.assertTrue(compatibility_payload["valid"])

    def test_ir_aef001_import_tool_merges_empty_fixture_bundle(self):
        base = valid_ir_document()
        response = dispatch({
            "jsonrpc": "2.0", "id": 37, "method": "tools/call",
            "params": {
                "name": "ir_import_aef001_payloads",
                "arguments": {
                    "base_document": base,
                    "payloads": {
                        "narrative_graphs": [],
                        "world_sectors": [],
                        "android_profiles": [],
                        "asset_preflights": [],
                        "provenance_entries": [],
                    },
                },
            },
        })
        result = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(result, base)
        self.assertNotIn("isError", response["result"])

    def test_ir_engine_export_plan_is_read_only(self):
        plan = dispatch({
            "jsonrpc": "2.0", "id": 35, "method": "tools/call",
            "params": {
                "name": "ir_build_engine_export_plan",
                "arguments": {"document": valid_ir_document(), "engine": "unreal"},
            },
        })
        payload = json.loads(plan["result"]["content"][0]["text"])
        self.assertEqual(payload["engine"], "unreal")
        self.assertEqual(payload["execution"], "not_performed")

    def test_ir_tool_rejects_malformed_documents_without_mutation(self):
        document = valid_ir_document()
        document["project"]["id"] = "../invalid"
        before = json.loads(json.dumps(document))
        response = dispatch({
            "jsonrpc": "2.0", "id": 36, "method": "tools/call",
            "params": {"name": "ir_canonicalize_document", "arguments": {"document": document}},
        })
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertTrue(response["result"]["isError"])
        self.assertFalse(payload["valid"])
        self.assertEqual(document, before)

    def test_unity_tools_are_exposed_and_inspection_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Game"
            for name in ("Assets", "Packages", "ProjectSettings"):
                (root / name).mkdir(parents=True, exist_ok=True)
            (root / "Packages" / "manifest.json").write_text('{"dependencies":{}}')
            (root / "ProjectSettings" / "ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.20f1\n")
            (root / "Assets" / "Main.unity").write_text("scene")
            listing = dispatch({"jsonrpc": "2.0", "id": 20, "method": "tools/list"})
            names = {tool["name"] for tool in listing["result"]["tools"]}
            self.assertIn("unity_inspect_project", names)
            self.assertIn("unity_plan_changes", names)
            call = dispatch({
                "jsonrpc": "2.0", "id": 21, "method": "tools/call",
                "params": {"name": "unity_inspect_project", "arguments": {"root": str(root)}},
            })
            payload = json.loads(call["result"]["content"][0]["text"])
            self.assertTrue(payload["valid"])
            self.assertEqual(payload["project"]["unity_version"], "6000.0.20f1")
            self.assertTrue(payload["project"]["read_only"])

    def test_unity_dry_run_never_executes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "Game"
            for name in ("Assets", "Packages", "ProjectSettings"):
                (root / name).mkdir(parents=True, exist_ok=True)
            (root / "Packages" / "manifest.json").write_text('{"dependencies":{}}')
            before = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*") if path.is_file()
            }
            params = {"name": "unity_plan_changes", "arguments": {
                "root": str(root),
                "operations": [{"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "a" * 64}],
            }}
            call = dispatch({"jsonrpc": "2.0", "id": 22, "method": "tools/call", "params": params})
            repeated = dispatch({"jsonrpc": "2.0", "id": 23, "method": "tools/call", "params": params})
            payload = json.loads(call["result"]["content"][0]["text"])
            repeated_payload = json.loads(repeated["result"]["content"][0]["text"])
            after = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*") if path.is_file()
            }
            self.assertTrue(payload["valid"])
            self.assertFalse(payload["executed"])
            self.assertEqual(payload["plan"][0]["execution"], "not_performed")
            self.assertEqual(payload["plan_sha256"], repeated_payload["plan_sha256"])
            self.assertEqual(before, after)

    def test_unknown_tool_and_method(self):
        unknown_tool = dispatch({"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "shell_exec", "arguments": {}}})
        self.assertTrue(unknown_tool["result"]["isError"])
        unknown_method = dispatch({"jsonrpc": "2.0", "id": 5, "method": "engine/delete_all"})
        self.assertEqual(unknown_method["error"]["code"], -32601)

    def test_notification_has_no_response(self):
        self.assertIsNone(dispatch({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_invalid_request_and_parameters(self):
        self.assertEqual(dispatch({"method": "ping"})["error"]["code"], -32600)
        bad = dispatch({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": []})
        self.assertEqual(bad["error"]["code"], -32602)
        invalid_args = dispatch({"jsonrpc": "2.0", "id": 8, "method": "tools/call", "params": {"name": "android_validate_profile", "arguments": {"profile_id": "mid", "target_fps": [30]}}})
        self.assertTrue(invalid_args["result"]["isError"])
        self.assertIn("ram_budget_mb", invalid_args["result"]["content"][0]["text"])

    def test_stdio_parser_rejects_duplicate_json_keys(self):
        input_stream = io.StringIO(
            '{"jsonrpc":"2.0","id":9,"method":"ping","params":{"value":1,"value":2}}\n'
        )
        output_stream = io.StringIO()
        serve(input_stream, output_stream)
        response = json.loads(output_stream.getvalue())
        self.assertEqual(response["error"]["code"], -32700)
        self.assertIn("duplicate keys", response["error"]["message"])

    def test_stdio_parser_rejects_invalid_unicode_and_keeps_stream_alive(self):
        input_stream = io.StringIO('{"jsonrpc":"2.0","id":11,"method":"\ud800"}\n' + '{"jsonrpc":"2.0","id":12,"method":"ping"}\n')
        output_stream = io.StringIO()
        serve(input_stream, output_stream)
        responses = [json.loads(line) for line in output_stream.getvalue().splitlines()]
        self.assertEqual(len(responses), 2)
        self.assertEqual(responses[0]["error"]["code"], -32700)
        self.assertEqual(responses[1]["result"], {})

    def test_stdio_parser_rejects_non_finite_json_numbers(self):
        input_stream = io.StringIO('{"jsonrpc":"2.0","id":10,"method":"ping","params":{"value":1e999}}\n')
        output_stream = io.StringIO()
        serve(input_stream, output_stream)
        response = json.loads(output_stream.getvalue())
        self.assertEqual(response["error"]["code"], -32700)

    def test_tool_schemas_enforce_string_and_collection_limits(self):
        long_root = dispatch({
            "jsonrpc": "2.0",
            "id": 60,
            "method": "tools/call",
            "params": {
                "name": "unity_inspect_project",
                "arguments": {"root": "x" * 4097},
            },
        })
        self.assertTrue(long_root["result"]["isError"])
        self.assertIn("maxLength", long_root["result"]["content"][0]["text"])

        empty_operations = dispatch({
            "jsonrpc": "2.0",
            "id": 61,
            "method": "tools/call",
            "params": {
                "name": "unity_plan_changes",
                "arguments": {"root": "/not/read", "operations": []},
            },
        })
        self.assertTrue(empty_operations["result"]["isError"])
        self.assertIn("minItems", empty_operations["result"]["content"][0]["text"])

        too_many_operations = dispatch({
            "jsonrpc": "2.0",
            "id": 62,
            "method": "tools/call",
            "params": {
                "name": "unity_plan_changes",
                "arguments": {
                    "root": "/not/read",
                    "operations": [{"action": "remove_asset", "path": "Assets/file.asset"}] * 1001,
                },
            },
        })
        self.assertTrue(too_many_operations["result"]["isError"])
        self.assertIn("maxItems", too_many_operations["result"]["content"][0]["text"])

        long_asset_path = dispatch({
            "jsonrpc": "2.0",
            "id": 63,
            "method": "tools/call",
            "params": {
                "name": "unity_plan_changes",
                "arguments": {
                    "root": "/not/read",
                    "operations": [{"action": "remove_asset", "path": "Assets/" + ("x" * 4090)}],
                },
            },
        })
        self.assertTrue(long_asset_path["result"]["isError"])
        self.assertIn("maxLength", long_asset_path["result"]["content"][0]["text"])

        long_graph_node_id = dispatch({
            "jsonrpc": "2.0",
            "id": 64,
            "method": "tools/call",
            "params": {
                "name": "narrative_validate_graph",
                "arguments": {
                    "nodes": [{"id": "n" * 129, "kind": "start"}],
                    "edges": [],
                },
            },
        })
        self.assertTrue(long_graph_node_id["result"]["isError"])
        self.assertIn("maxLength", long_graph_node_id["result"]["content"][0]["text"])

    def test_narrative_graph_tool_rejects_unknown_node_and_edge_fields(self):
        node_response = dispatch({
            "jsonrpc": "2.0",
            "id": 70,
            "method": "tools/call",
            "params": {
                "name": "narrative_validate_graph",
                "arguments": {
                    "nodes": [
                        {"id": "start", "kind": "start", "script": "not-executed"},
                        {"id": "end", "kind": "ending"},
                    ],
                    "edges": [{"source": "start", "target": "end"}],
                },
            },
        })
        self.assertTrue(node_response["result"]["isError"])
        self.assertIn("arguments.nodes[0].script", node_response["result"]["content"][0]["text"])

        edge_response = dispatch({
            "jsonrpc": "2.0",
            "id": 71,
            "method": "tools/call",
            "params": {
                "name": "narrative_validate_graph",
                "arguments": {
                    "nodes": [
                        {"id": "start", "kind": "start"},
                        {"id": "end", "kind": "ending"},
                    ],
                    "edges": [{"source": "start", "target": "end", "command": "ignored"}],
                },
            },
        })
        self.assertTrue(edge_response["result"]["isError"])
        self.assertIn("arguments.edges[0].command", edge_response["result"]["content"][0]["text"])

    def test_json_rpc_rejects_non_object_or_array_params(self):
        for invalid_params in ("invalid", 1, 1.5, True, None):
            with self.subTest(invalid_params=repr(invalid_params)):
                response = dispatch({
                    "jsonrpc": "2.0",
                    "id": 50,
                    "method": "ping",
                    "params": invalid_params,
                })
                self.assertEqual(response["error"]["code"], -32600)

        array_params = dispatch({
            "jsonrpc": "2.0",
            "id": 51,
            "method": "ping",
            "params": [],
        })
        self.assertEqual(array_params["result"], {})

        notification = dispatch({
            "jsonrpc": "2.0",
            "method": "ping",
            "params": "invalid",
        })
        self.assertIsNone(notification)

    def test_tool_schema_rejects_non_finite_numeric_arguments(self):
        for invalid_number in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(invalid_number=repr(invalid_number)):
                response = dispatch({
                    "jsonrpc": "2.0",
                    "id": 40,
                    "method": "tools/call",
                    "params": {
                        "name": "android_validate_profile",
                        "arguments": {
                            "profile_id": "mid",
                            "target_fps": 60,
                            "cpu_frame_ms": invalid_number,
                            "gpu_frame_ms": 8.0,
                            "ram_budget_mb": 2048,
                            "texture_budget_mb": 512,
                            "thermal_headroom_percent": 20,
                        },
                    },
                })
                self.assertTrue(response["result"]["isError"])
                payload = json.loads(response["result"]["content"][0]["text"])
                self.assertFalse(payload["valid"])
                self.assertTrue(any("arguments.cpu_frame_ms" in error for error in payload["errors"]))

    def test_invalid_json_rpc_ids_are_rejected(self):
        invalid_ids = (True, [], {}, float("inf"), float("nan"))
        for invalid_id in invalid_ids:
            with self.subTest(invalid_id=invalid_id):
                response = dispatch({"jsonrpc": "2.0", "id": invalid_id, "method": "ping"})
                self.assertEqual(response["error"]["code"], -32600)
                self.assertIsNone(response["id"])

        valid_number_id = dispatch({"jsonrpc": "2.0", "id": 1.5, "method": "ping"})
        self.assertEqual(valid_number_id["id"], 1.5)
        self.assertEqual(valid_number_id["result"], {})

        invalid_unicode_id = dispatch({"jsonrpc": "2.0", "id": "\\ud800", "method": "ping"})
        self.assertEqual(invalid_unicode_id["error"]["code"], -32600)
        self.assertIsNone(invalid_unicode_id["id"])

        invalid_unicode_with_bad_version = dispatch({"jsonrpc": "1.0", "id": "\\ud800", "method": "ping"})
        self.assertEqual(invalid_unicode_with_bad_version["error"]["code"], -32600)
        self.assertIsNone(invalid_unicode_with_bad_version["id"])

        valid_id_with_bad_version = dispatch({"jsonrpc": "1.0", "id": "request-1", "method": "ping"})
        self.assertEqual(valid_id_with_bad_version["error"]["code"], -32600)
        self.assertEqual(valid_id_with_bad_version["id"], "request-1")

    def test_json_rpc_notifications_without_id_never_receive_a_response(self):
        self.assertIsNone(dispatch({"jsonrpc": "2.0", "method": "ping"}))
        self.assertIsNone(dispatch({"jsonrpc": "2.0", "method": "tools/list"}))

    def test_tool_result_non_finite_values_return_controlled_json_error(self):
        with patch.dict(_TOOL_FUNCTIONS, {"android_validate_profile": lambda arguments: {"valid": True, "metric": float("nan")}}):
            response = dispatch({
                "jsonrpc": "2.0",
                "id": 73,
                "method": "tools/call",
                "params": {
                    "name": "android_validate_profile",
                    "arguments": {
                        "profile_id": "mid",
                        "target_fps": 60,
                        "cpu_frame_ms": 8,
                        "gpu_frame_ms": 8,
                        "ram_budget_mb": 2048,
                        "texture_budget_mb": 512,
                        "thermal_headroom_percent": 20,
                    },
                },
            })
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertTrue(response["result"]["isError"])
        self.assertIn("not valid finite JSON", payload["error"])

    def test_json_rpc_rejects_non_unicode_method_name(self):
        response = dispatch({"jsonrpc": "2.0", "id": 74, "method": "\\ud800"})
        self.assertEqual(response["error"]["code"], -32600)
        self.assertEqual(response["id"], 74)

    def test_notification_method_with_request_id_returns_method_error(self):
        response = dispatch({
            "jsonrpc": "2.0",
            "id": 72,
            "method": "notifications/initialized",
        })
        self.assertEqual(response["id"], 72)
        self.assertEqual(response["error"]["code"], -32601)

    def test_stdio_discard_budget_closes_unrecoverable_stream(self):
        class EndlessChunkReader:
            def __init__(self):
                self.read_count = 0

            def readline(self, size=-1):
                self.read_count += 1
                return "x" * size

        reader = EndlessChunkReader()
        output_stream = io.StringIO()
        serve(reader, output_stream)

        responses = [json.loads(line) for line in output_stream.getvalue().splitlines()]
        self.assertEqual(len(responses), 1)
        self.assertEqual(responses[0]["error"]["code"], -32700)
        self.assertIn("closing stream", responses[0]["error"]["message"])
        maximum_reads = (MAX_MESSAGE_BYTES // (64 * 1024)) + 18
        self.assertLessEqual(reader.read_count, maximum_reads)

    def test_stdio_oversized_line_is_drained_with_bounded_reads(self):
        class TrackingStringIO(io.StringIO):
            def __init__(self, value):
                super().__init__(value)
                self.requested_sizes = []

            def readline(self, size=-1):
                self.requested_sizes.append(size)
                return super().readline(size)

        source = "x" * (MAX_MESSAGE_BYTES + 1) + "\n"
        source += "🙂" * (MAX_MESSAGE_BYTES // 4 + 1) + "\n"
        source += json.dumps({"jsonrpc": "2.0", "id": 13, "method": "ping"}) + "\n"
        input_stream = TrackingStringIO(source)
        output_stream = io.StringIO()

        serve(input_stream, output_stream)

        responses = [json.loads(line) for line in output_stream.getvalue().splitlines()]
        self.assertEqual(len(responses), 3)
        for response in responses[:2]:
            self.assertEqual(response["error"]["code"], -32700)
            self.assertIn("maximum size", response["error"]["message"])
        self.assertEqual(responses[2]["result"], {})
        self.assertTrue(input_stream.requested_sizes)
        self.assertEqual(set(input_stream.requested_sizes), {64 * 1024})

    def test_stdio_stream_parse_error_and_normal_request(self):
        input_stream = io.StringIO("not-json\n" + json.dumps({"jsonrpc": "2.0", "id": 7, "method": "ping"}) + "\n" + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        output_stream = io.StringIO()
        serve(input_stream, output_stream)
        lines = output_stream.getvalue().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[0])["error"]["code"], -32700)
        self.assertEqual(json.loads(lines[1])["id"], 7)


if __name__ == "__main__":
    unittest.main()
