import json
import unittest

from aether_forge.domain import (
    build_provenance_entry,
    preflight_asset,
    validate_android_profile,
    validate_narrative_graph,
    validate_world_sector,
)


class NarrativeGraphTests(unittest.TestCase):
    def test_valid_foldback_graph(self):
        graph = {
            "nodes": [
                {"id": "start", "kind": "start"},
                {"id": "choice_a"},
                {"id": "choice_b"},
                {"id": "ending", "kind": "ending"},
            ],
            "edges": [
                {"source": "start", "target": "choice_a"},
                {"source": "start", "target": "choice_b"},
                {"source": "choice_a", "target": "ending"},
                {"source": "choice_b", "target": "ending"},
            ],
        }
        result = validate_narrative_graph(graph)
        self.assertTrue(result["valid"])
        self.assertEqual(result["stats"]["reachable_count"], 4)
        self.assertEqual(result["stats"]["ending_count"], 1)

    def test_rejects_unreachable_node_and_dead_end(self):
        result = validate_narrative_graph({
            "nodes": [{"id": "s", "kind": "start"}, {"id": "dead"}, {"id": "e", "kind": "ending"}],
            "edges": [{"source": "s", "target": "e"}],
        })
        self.assertFalse(result["valid"])
        self.assertTrue(any("Nieosiągalne" in error for error in result["errors"]))

    def test_rejects_duplicate_and_unknown_edge(self):
        result = validate_narrative_graph({
            "nodes": [{"id": "s", "kind": "start"}, {"id": "s"}, {"id": "e", "kind": "ending"}],
            "edges": [{"source": "s", "target": "missing"}],
        })
        self.assertFalse(result["valid"])
        self.assertTrue(any("Zduplikowany" in error for error in result["errors"]))
        self.assertTrue(any("nieznany" in error for error in result["errors"]))

    def test_rejects_missing_start_and_ending(self):
        result = validate_narrative_graph({"nodes": [{"id": "only"}], "edges": []})
        self.assertFalse(result["valid"])
        self.assertTrue(any("start" in error for error in result["errors"]))
        self.assertTrue(any("zakończenia" in error for error in result["errors"]))

    def test_rejects_invalid_top_level_and_node(self):
        self.assertFalse(validate_narrative_graph(None)["valid"])
        result = validate_narrative_graph({"nodes": ["bad"], "edges": "bad"})
        self.assertFalse(result["valid"])

    def test_rejects_unhashable_kind_without_crashing(self):
        result = validate_narrative_graph({"nodes": [{"id": "s", "kind": []}], "edges": []})
        self.assertFalse(result["valid"])

    def test_enforces_graph_collection_and_identifier_limits(self):
        too_many_nodes = validate_narrative_graph({
            "nodes": [{"id": "n", "kind": "start"}] * 50001,
            "edges": [],
        })
        self.assertFalse(too_many_nodes["valid"])
        self.assertIn("limit", too_many_nodes["errors"][0])

        too_many_edges = validate_narrative_graph({
            "nodes": [{"id": "start", "kind": "start"}, {"id": "end", "kind": "ending"}],
            "edges": [{"source": "start", "target": "end"}] * 50001,
        })
        self.assertFalse(too_many_edges["valid"])
        self.assertIn("limit", too_many_edges["errors"][0])

        long_identifier = validate_narrative_graph({
            "nodes": [{"id": "n" * 129, "kind": "start"}],
            "edges": [],
        })
        self.assertFalse(long_identifier["valid"])
        self.assertIn("kanonicznym", long_identifier["errors"][0])

        noncanonical_identifier = validate_narrative_graph({
            "nodes": [{"id": "../escape", "kind": "start"}],
            "edges": [],
        })
        self.assertFalse(noncanonical_identifier["valid"])

        padded_identifier = validate_narrative_graph({
            "nodes": [{"id": " start ", "kind": "start"}],
            "edges": [],
        })
        self.assertFalse(padded_identifier["valid"])


class WorldSectorTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "sector_id": "sector-01", "texture_budget_mb": 180, "texture_usage_mb": 120,
            "geometry_budget_mb": 40, "geometry_usage_mb": 20, "active_npc_count": 12,
            "max_active_npc_count": 20, "deterministic_seed": 42,
        }

    def test_valid_sector_metrics(self):
        result = validate_world_sector(self.valid_payload())
        self.assertTrue(result["valid"])
        self.assertEqual(result["metrics"]["texture_utilization_percent"], 66.67)

    def test_rejects_budget_overflow_and_invalid_seed(self):
        payload = self.valid_payload()
        payload.update(texture_usage_mb=181, active_npc_count=30, deterministic_seed=True)
        result = validate_world_sector(payload)
        self.assertFalse(result["valid"])
        self.assertGreaterEqual(len(result["errors"]), 3)

    def test_rejects_invalid_payload_and_numbers(self):
        self.assertFalse(validate_world_sector([])["valid"])
        payload = self.valid_payload()
        payload["geometry_budget_mb"] = float("nan")
        self.assertFalse(validate_world_sector(payload)["valid"])

    def test_overflowed_utilization_metric_is_null_and_json_safe(self):
        payload = self.valid_payload()
        payload.update(texture_budget_mb=5e-324, texture_usage_mb=1e308)
        result = validate_world_sector(payload)
        self.assertFalse(result["valid"])
        self.assertIsNone(result["metrics"]["texture_utilization_percent"])
        json.dumps(result, allow_nan=False)

    def test_rejects_unknown_graph_fields_directly_in_domain(self):
        cases = [
            {"nodes": [{"id": "s", "kind": "start", "script": "ignored"}], "edges": []},
            {"nodes": [{"id": "s", "kind": "start"}], "edges": [{"source": "s", "target": "s", "command": "ignored"}]},
            {"nodes": [{"id": "s", "kind": "start"}], "edges": [], "engine": "unity"},
            {"nodes": [{"id": "s", "kind": "start"}], "edges": [], "start_node": None},
        ]
        for graph in cases:
            with self.subTest(graph=graph):
                self.assertFalse(validate_narrative_graph(graph)["valid"])

    def test_rejects_noncanonical_or_oversized_sector_id(self):
        for sector_id in ("../escape", "s" * 129, "sector id"):
            with self.subTest(sector_id=sector_id):
                payload = self.valid_payload()
                payload["sector_id"] = sector_id
                self.assertFalse(validate_world_sector(payload)["valid"])


class AndroidProfileTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "profile_id": "mid", "target_fps": 30, "cpu_frame_ms": 20,
            "gpu_frame_ms": 22, "ram_budget_mb": 1400, "texture_budget_mb": 500,
            "thermal_headroom_percent": 25,
        }

    def test_valid_profile(self):
        result = validate_android_profile(self.valid_payload())
        self.assertTrue(result["valid"])
        self.assertAlmostEqual(result["frame_budget_ms"], 33.333, places=2)

    def test_rejects_frame_and_memory_overrun(self):
        payload = self.valid_payload()
        payload.update(target_fps=60, gpu_frame_ms=22, texture_budget_mb=1500)
        result = validate_android_profile(payload)
        self.assertFalse(result["valid"])
        self.assertTrue(any("gpu_frame_ms" in error for error in result["errors"]))
        self.assertTrue(any("texture_budget" in error for error in result["errors"]))

    def test_rejects_boolean_fps_and_invalid_payload(self):
        self.assertFalse(validate_android_profile("bad")["valid"])
        payload = self.valid_payload()
        payload["target_fps"] = True
        self.assertFalse(validate_android_profile(payload)["valid"])
        payload["target_fps"] = []
        self.assertFalse(validate_android_profile(payload)["valid"])

    def test_rejects_noncanonical_or_oversized_profile_id(self):
        for profile_id in ("../escape", "p" * 129, "profile id"):
            with self.subTest(profile_id=profile_id):
                payload = self.valid_payload()
                payload["profile_id"] = profile_id
                self.assertFalse(validate_android_profile(payload)["valid"])


class AssetPreflightTests(unittest.TestCase):
    def valid_payload(self):
        return {
            "asset_id": "hero-prop-01", "target_engine": "unity", "license": "CC0",
            "triangle_count": 600, "max_triangles": 1000, "texture_width": 2048,
            "texture_height": 2048, "scale_m": 1.0, "lod_count": 3,
            "normal_map_convention": "opengl", "target_normal_map_convention": "opengl",
        }

    def test_valid_prop(self):
        self.assertTrue(preflight_asset(self.valid_payload())["valid"])

    def test_rejects_hero_without_human_review(self):
        payload = self.valid_payload()
        payload.update(hero_asset=True, human_reviewed=False, rig_validated=True)
        self.assertFalse(preflight_asset(payload)["valid"])

    def test_rejects_normal_map_mismatch_and_triangle_overrun(self):
        payload = self.valid_payload()
        payload.update(normal_map_convention="opengl", target_normal_map_convention="directx", triangle_count=2000)
        result = preflight_asset(payload)
        self.assertFalse(result["valid"])
        self.assertGreaterEqual(len(result["errors"]), 2)

    def test_rejects_invalid_payload_and_dimensions(self):
        self.assertFalse(preflight_asset(None)["valid"])
        payload = self.valid_payload()
        payload["texture_width"] = True
        self.assertFalse(preflight_asset(payload)["valid"])
        payload["texture_width"] = 2048
        payload["normal_map_convention"] = []
        self.assertFalse(preflight_asset(payload)["valid"])

    def test_rejects_non_boolean_asset_review_flags(self):
        for field in ("normal_map_converted", "hero_asset", "human_reviewed", "rig_validated"):
            with self.subTest(field=field):
                payload = self.valid_payload()
                payload[field] = "true"
                self.assertFalse(preflight_asset(payload)["valid"])

        payload = self.valid_payload()
        payload.update(hero_asset=True, human_reviewed=True, rig_validated=True)
        self.assertTrue(preflight_asset(payload)["valid"])

    def test_enforces_asset_id_and_metadata_length_limits(self):
        payload = self.valid_payload()
        payload["asset_id"] = "../escape"
        self.assertFalse(preflight_asset(payload)["valid"])

        payload = self.valid_payload()
        payload["target_engine"] = "e" * 129
        self.assertFalse(preflight_asset(payload)["valid"])

        payload = self.valid_payload()
        payload["license"] = "l" * 257
        self.assertFalse(preflight_asset(payload)["valid"])

    def test_warns_for_converted_normal_map_and_near_triangle_limit(self):
        payload = self.valid_payload()
        payload.update(triangle_count=950, normal_map_convention="opengl", target_normal_map_convention="directx", normal_map_converted=True)
        result = preflight_asset(payload)
        self.assertTrue(result["valid"])
        self.assertEqual(len(result["warnings"]), 2)

    def test_large_integer_triangle_budget_does_not_overflow(self):
        payload = self.valid_payload()
        payload.update(triangle_count=1, max_triangles=10 ** 1000)
        result = preflight_asset(payload)
        self.assertTrue(result["valid"], result["errors"])
        self.assertEqual(result["warnings"], [])


class ProvenanceTests(unittest.TestCase):
    def test_builds_deterministic_hash(self):
        payload = {
            "asset_id": "tree-01", "source": "generated", "license": "CC0",
            "author": "artist-01", "content_sha256": "a" * 64,
            "human_modifications": ["cleanup"],
        }
        first = build_provenance_entry(payload)
        second = build_provenance_entry(payload)
        self.assertTrue(first["valid"])
        self.assertEqual(first["entry_sha256"], second["entry_sha256"])

    def test_hash_normalizes_text_to_unicode_nfc(self):
        decomposed = {
            "asset_id": "tree-01",
            "source": "generated",
            "license": "CC0",
            "author": "Cafe\\u0301",
            "content_sha256": "a" * 64,
            "tool": "outils",
            "prompt": "Cafe\\u0301 character",
            "human_modifications": ["naïve Cafe\\u0301"],
        }
        composed = {
            "asset_id": "tree-01",
            "source": "generated",
            "license": "CC0",
            "author": "Café",
            "content_sha256": "a" * 64,
            "tool": "outils",
            "prompt": "Café character",
            "human_modifications": ["naïve Café"],
        }
        first = build_provenance_entry(decomposed)
        second = build_provenance_entry(composed)
        self.assertTrue(first["valid"])
        self.assertTrue(second["valid"])
        self.assertEqual(first["entry_sha256"], second["entry_sha256"])

    def test_rejects_bad_hash_and_modification_shape(self):
        payload = {"asset_id": "x", "source": "y", "license": "z", "author": "a", "content_sha256": "bad"}
        self.assertFalse(build_provenance_entry(payload)["valid"])
        payload["content_sha256"] = "0" * 64
        payload["human_modifications"] = "not-a-list"
        self.assertFalse(build_provenance_entry(payload)["valid"])

    def test_rejects_non_text_metadata_and_unbounded_modifications(self):
        valid = {
            "asset_id": "asset-01",
            "source": "generated",
            "license": "CC0",
            "author": "artist",
            "content_sha256": "a" * 64,
        }
        for field in ("tool", "prompt"):
            payload = dict(valid)
            payload[field] = {"unexpected": "object"}
            with self.subTest(field=field):
                self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["human_modifications"] = ["valid", 7]
        self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["human_modifications"] = ["x" * 4097]
        self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["source"] = "s" * 1025
        self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["asset_id"] = "../escape"
        self.assertFalse(build_provenance_entry(payload)["valid"])

    def test_rejects_unknown_keys_invalid_unicode_and_large_canonical_records(self):
        valid = {
            "asset_id": "asset-01",
            "source": "generated",
            "license": "CC0",
            "author": "artist",
            "content_sha256": "a" * 64,
        }

        payload = dict(valid)
        payload["unexpected"] = "value"
        self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["prompt"] = "\ud800"
        self.assertFalse(build_provenance_entry(payload)["valid"])

        payload = dict(valid)
        payload["human_modifications"] = ["x" * 25] * 50000
        result = build_provenance_entry(payload)
        self.assertFalse(result["valid"])
        self.assertTrue(any("bajtów" in error for error in result["errors"]))


if __name__ == "__main__":
    unittest.main()
