import io
import json
import tempfile
import unittest
from pathlib import Path

from aether_forge.server import dispatch, serve


class McpProtocolTests(unittest.TestCase):
    def test_initialize_negotiates_protocol(self):
        response = dispatch({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}})
        self.assertEqual(response["result"]["protocolVersion"], "2025-11-25")
        self.assertIn("tools", response["result"]["capabilities"])

    def test_tools_list_and_call(self):
        listing = dispatch({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {tool["name"] for tool in listing["result"]["tools"]}
        self.assertIn("narrative_validate_graph", names)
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
