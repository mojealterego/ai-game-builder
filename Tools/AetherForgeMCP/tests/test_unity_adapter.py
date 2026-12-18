import tempfile
import unittest
from pathlib import Path
from aether_forge.unity_adapter import inspect_unity_project, plan_unity_changes

class UnityAdapterTests(unittest.TestCase):
    def make_project(self, root):
        for name in ("Assets","Packages","ProjectSettings"):
            (root/name).mkdir(parents=True,exist_ok=True)
        (root/"ProjectSettings"/"ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.20f1\n")
        (root/"Packages"/"manifest.json").write_text('{"dependencies":{}}')
        (root/"Assets"/"Scene.unity").write_text("guid: "+"b"*32)
        (root/"Assets"/"Scene.unity.meta").write_text("guid: "+"a"*32)
        (root/"Assets"/"Player.cs").write_text("class Player {}")
        (root/"Assets"/"Player.cs.meta").write_text("guid: "+"b"*32)
        return root

    def test_inventory_deterministic_and_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_project(Path(tmp)/"Game")
            before={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
            first=inspect_unity_project(str(root)); second=inspect_unity_project(str(root))
            after={p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertTrue(first["valid"]); self.assertEqual(first,second); self.assertEqual(before,after)
            self.assertEqual(first["project"]["unity_version"],"6000.0.20f1")
            self.assertEqual(first["stats"]["scene_count"],1)

    def test_incomplete_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/"Assets").mkdir()
            result=inspect_unity_project(str(root))
            self.assertEqual(result["status"],"Incomplete")
            self.assertIn("Packages",result["stats"]["missing_directories"])

    def test_guid_conflict_and_missing_reference(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_project(Path(tmp)/"Game")
            (root/"Assets"/"Duplicate.prefab").write_text("prefab")
            (root/"Assets"/"Duplicate.prefab.meta").write_text("guid: "+"b"*32)
            (root/"Assets"/"Scene.unity").write_text("guid: "+"c"*32)
            result=inspect_unity_project(str(root))
            self.assertFalse(result["valid"])
            self.assertIn("b"*32,result["integrity"]["guid_conflicts"])
            self.assertEqual(result["stats"]["missing_reference_count"],1)

    def test_external_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); root=self.make_project(base/"Game")
            outside=base/"outside"; outside.write_text("secret")
            (root/"Assets"/"escape").symlink_to(outside)
            result=inspect_unity_project(str(root))
            self.assertFalse(result["valid"]); self.assertIn("Symlink poza",result["errors"][0])

    def test_dry_run_and_path_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_project(Path(tmp)/"Game")
            result=plan_unity_changes(str(root),[
              {"action":"create_asset","path":"Assets/New.asset","content_sha256":"c"*64},
              {"action":"replace_asset","path":"Assets/Player.cs","content_sha256":"d"*64}])
            self.assertTrue(result["valid"]); self.assertFalse(result["executed"]); self.assertEqual(len(result["plan"]),2)
            bad=plan_unity_changes(str(root),[{"action":"remove_asset","path":"../../escape"}])
            self.assertFalse(bad["valid"]); self.assertFalse(bad["executed"])

    def test_invalid_inputs(self):
        self.assertFalse(inspect_unity_project("")["valid"])
        self.assertFalse(inspect_unity_project(None)["valid"])
        self.assertFalse(plan_unity_changes("/not/a/project",[])["valid"])

if __name__=="__main__": unittest.main()
