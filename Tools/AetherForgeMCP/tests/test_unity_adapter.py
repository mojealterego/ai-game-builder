import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aether_forge import unity_adapter
from aether_forge.ports import UnityProjectPort
from aether_forge.unity_adapter import FilesystemUnityProjectAdapter, inspect_unity_project, plan_unity_changes


class UnityAdapterTests(unittest.TestCase):
    def make_project(self, root):
        for name in ("Assets", "Packages", "ProjectSettings"):
            (root / name).mkdir(parents=True, exist_ok=True)
        (root / "ProjectSettings" / "ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.20f1\n")
        (root / "Packages" / "manifest.json").write_text('{"dependencies":{}}')
        (root / "Assets" / "Scene.unity").write_text("guid: " + "b" * 32)
        (root / "Assets" / "Scene.unity.meta").write_text("guid: " + "a" * 32)
        (root / "Assets" / "Player.cs").write_text("class Player {}")
        (root / "Assets" / "Player.cs.meta").write_text("guid: " + "b" * 32)
        return root

    def test_inventory_is_deterministic_and_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            before = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            first = inspect_unity_project(str(root))
            second = inspect_unity_project(str(root))
            after = {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertTrue(first["valid"])
            self.assertEqual(first, second)
            self.assertEqual(before, after)
            self.assertEqual(first["project"]["unity_version"], "6000.0.20f1")
            self.assertEqual(first["stats"]["scene_count"], 1)

    def test_empty_but_well_formed_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "EmptyGame"
            for name in ("Assets", "Packages", "ProjectSettings"):
                (root / name).mkdir(parents=True, exist_ok=True)
            result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertEqual(result["status"], "Success")
            self.assertEqual(result["assets"], [])
            self.assertEqual(result["stats"]["asset_count"], 0)
            self.assertEqual(result["stats"]["scene_count"], 0)

    def test_incomplete_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Assets").mkdir()
            result = inspect_unity_project(str(root))
            self.assertEqual(result["status"], "Incomplete")
            self.assertIn("Packages", result["stats"]["missing_directories"])

    def test_guid_conflict_and_missing_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Assets" / "Duplicate.prefab").write_text("prefab")
            (root / "Assets" / "Duplicate.prefab.meta").write_text("guid: " + "b" * 32)
            (root / "Assets" / "Scene.unity").write_text("guid: " + "c" * 32)
            result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("b" * 32, result["integrity"]["guid_conflicts"])
            self.assertEqual(result["stats"]["missing_reference_count"], 1)

    def test_external_file_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = self.make_project(base / "Game")
            outside = base / "outside"
            outside.write_text("secret")
            (root / "Assets" / "escape").symlink_to(outside)
            result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("Symlink poza", result["errors"][0])

    def test_external_directory_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = self.make_project(base / "Game")
            outside = base / "outside"
            outside.mkdir()
            (root / "Assets" / "escape").symlink_to(outside, target_is_directory=True)
            result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("Symlink katalogu poza", result["errors"][0])

    def test_root_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = self.make_project(base / "Game")
            link = base / "GameLink"
            link.symlink_to(root, target_is_directory=True)
            result = inspect_unity_project(str(link))
            self.assertFalse(result["valid"])
            self.assertIn("Korzeń projektu", result["errors"][0])

    def test_dry_run_and_existing_unrecognized_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Assets" / "Notes.txt").write_text("notes")
            result = plan_unity_changes(str(root), [
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "c" * 64},
                {"action": "replace_asset", "path": "Assets/Notes.txt", "content_sha256": "d" * 64},
            ])
            self.assertTrue(result["valid"])
            self.assertFalse(result["executed"])
            self.assertEqual(len(result["plan"]), 2)
            repeated = plan_unity_changes(str(root), [
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "c" * 64},
                {"action": "replace_asset", "path": "Assets/Notes.txt", "content_sha256": "d" * 64},
            ])
            self.assertEqual(result["plan_sha256"], repeated["plan_sha256"])
            self.assertEqual(len(result["plan_sha256"]), 64)

    def test_dry_run_rejects_duplicate_and_noncanonical_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            result = plan_unity_changes(str(root), [
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "c" * 64},
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "d" * 64},
                {"action": "create_asset", "path": "Assets/./Other.asset", "content_sha256": "e" * 64},
            ])
            self.assertFalse(result["valid"])
            self.assertEqual(len(result["plan"]), 1)
            self.assertEqual(len(result["errors"]), 2)

    def test_dry_run_rejects_symlink_parent(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = self.make_project(base / "Game")
            outside = base / "outside"
            outside.mkdir()
            (root / "Assets" / "linked").symlink_to(outside, target_is_directory=True)
            result = plan_unity_changes(str(root), [
                {"action": "create_asset", "path": "Assets/linked/New.asset", "content_sha256": "c" * 64}
            ])
            self.assertFalse(result["valid"])
            self.assertFalse(result["executed"])

    def test_package_dependencies_and_lock_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Packages" / "manifest.json").write_text(
                '{"dependencies":{"com.unity.inputsystem":"1.11.2","com.unity.test-framework":"1.4.5"}}'
            )
            (root / "Packages" / "packages-lock.json").write_text(
                '{"dependencies":{"com.unity.inputsystem":{"version":"1.11.2","source":"registry"},'
                '"com.unity.test-framework":{"version":"1.4.5","source":"registry"},'
                '"com.unity.modules.physics":{"version":"1.0.0","source":"builtin"}}}'
            )
            result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertEqual(len(result["dependencies"]), 3)
            input_system = next(item for item in result["dependencies"] if item["name"] == "com.unity.inputsystem")
            self.assertEqual(input_system["requested"], "1.11.2")
            self.assertEqual(input_system["resolved"], "1.11.2")
            self.assertEqual(input_system["source"], "registry")
            transitive = next(item for item in result["dependencies"] if item["name"] == "com.unity.modules.physics")
            self.assertIsNone(transitive["requested"])
            self.assertEqual(transitive["resolved"], "1.0.0")

    def test_malformed_package_manifest_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Packages" / "manifest.json").write_text("{invalid")
            result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertTrue(any("manifest.json" in warning for warning in result["warnings"]))

    def test_unknown_asset_extensions_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Assets" / "Custom.assetdata").write_text("custom")
            result = inspect_unity_project(str(root))
            self.assertEqual(
                result["unknown_asset_types"],
                [{"extension": ".assetdata", "count": 1}],
            )

    def test_invalid_inputs(self):
        self.assertFalse(inspect_unity_project("")["valid"])
        self.assertFalse(inspect_unity_project(None)["valid"])
        self.assertFalse(plan_unity_changes("/not/a/project", [])["valid"])

    def test_file_limit_is_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Assets" / "extra.txt").write_text("x")
            with patch.object(unity_adapter, "MAX_FILES", 2):
                result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("limit", result["errors"][0])

    def test_hash_read_failure_is_reported_without_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            with patch.object(unity_adapter, "_hash", side_effect=PermissionError("denied")):
                result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertTrue(any("PermissionError" in warning for warning in result["warnings"]))

    def test_large_asset_is_not_fully_hashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            asset = root / "Assets" / "Large.png"
            asset.write_bytes(b"png")
            with patch.object(unity_adapter, "MAX_ASSET_BYTES", 2):
                result = inspect_unity_project(str(root))
            record = next(item for item in result["assets"] if item["path"] == "Assets/Large.png")
            self.assertEqual(record["validation"], "size_limit_exceeded")
            self.assertIsNone(record["sha256"])

    def test_filesystem_adapter_implements_transport_independent_port(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            adapter = FilesystemUnityProjectAdapter()
            port = UnityProjectPort(
                inspect_project=adapter.inspect_project,
                plan_changes=adapter.plan_changes,
            )
            inventory = port.inspect_project(str(root))
            plan = port.plan_changes(str(root), [
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "e" * 64}
            ])
            self.assertTrue(inventory["valid"])
            self.assertTrue(plan["valid"])
            self.assertFalse(plan["executed"])

    def test_unicode_paths_are_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            folder = root / "Assets" / "Świat"
            folder.mkdir()
            asset = folder / "Postać.prefab"
            asset.write_text("prefab")
            asset.with_name(asset.name + ".meta").write_text("guid: " + "c" * 32)
            result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertIn("Assets/Świat/Postać.prefab", [item["path"] for item in result["assets"]])

    def test_long_paths_are_supported_within_platform_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            nested = root / "Assets"
            for index in range(3):
                nested = nested / (f"segment{index}_" + "x" * 82)
            nested.mkdir(parents=True)
            asset = nested / "LongPath.prefab"
            asset.write_text("prefab")
            asset.with_name(asset.name + ".meta").write_text("guid: " + "d" * 32)
            result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertIn(asset.relative_to(root).as_posix(), [item["path"] for item in result["assets"]])

    def test_scan_timeout_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            with patch("aether_forge.unity_adapter.time.monotonic", side_effect=[0.0, 31.0]):
                result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("limit czasu", result["errors"][0])

    def test_interrupted_hash_read_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            with patch.object(unity_adapter, "_hash", side_effect=InterruptedError("interrupted")):
                result = inspect_unity_project(str(root))
            self.assertTrue(result["valid"])
            self.assertTrue(any("InterruptedError" in warning for warning in result["warnings"]))

    def test_hex_identifier_without_guid_key_is_not_a_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            (root / "Assets" / "Scene.unity").write_text("custom_id: " + "e" * 32)
            result = inspect_unity_project(str(root))
            self.assertEqual(result["stats"]["missing_reference_count"], 0)

    def test_timeout_during_asset_hash_fails_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            with patch.object(unity_adapter, "_hash", side_effect=TimeoutError("timeout")):
                result = inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("timeout", result["errors"][0])

    def test_dry_run_rejects_operation_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            operations = [
                {"action": "create_asset", "path": f"Assets/New{index}.asset", "content_sha256": "a" * 64}
                for index in range(2)
            ]
            with patch.object(unity_adapter, "MAX_PLAN_OPERATIONS", 1):
                result = plan_unity_changes(str(root), operations)
            self.assertFalse(result["valid"])
            self.assertIn("limit", result["errors"][0])
            self.assertFalse(result["executed"])

    def test_dry_run_never_changes_project_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            before = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*") if path.is_file()
            }
            result = plan_unity_changes(str(root), [
                {"action": "create_asset", "path": "Assets/New.asset", "content_sha256": "a" * 64},
                {"action": "replace_asset", "path": "Assets/Player.cs", "content_sha256": "b" * 64},
            ])
            after = {
                path.relative_to(root).as_posix(): path.read_bytes()
                for path in root.rglob("*") if path.is_file()
            }
            self.assertTrue(result["valid"])
            self.assertEqual(before, after)

    def test_invalid_operation_shapes_and_actions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.make_project(Path(tmp) / "Game")
            result = plan_unity_changes(str(root), [
                {"action": "execute", "path": "Assets/X.asset"},
                {"action": "create_asset", "path": "../outside", "content_sha256": "f" * 64},
                {"action": "create_asset", "path": "Assets/X.asset", "content_sha256": "bad"},
                {"action": "remove_asset", "path": "Assets/Absent.asset"},
                {"action": "create_asset", "path": "Assets/X.asset", "content_sha256": "a" * 64, "shell": "no"},
            ])
            self.assertFalse(result["valid"])
            self.assertEqual(len(result["errors"]), 5)
            self.assertFalse(result["executed"])


if __name__ == "__main__":
    unittest.main()
