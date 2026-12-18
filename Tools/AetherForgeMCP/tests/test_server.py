import io
import json
import unittest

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
