# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Unit tests for sanctum-doctor.py. Run: uv run scripts/tests/test-sanctum-doctor.py"""
import importlib.util
import tempfile
import types
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("doctor_mod", SKILL / "scripts" / "sanctum-doctor.py")
doctor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(doctor)


class DoctorTests(unittest.TestCase):
    def test_wordcount_counts_words_and_visual_tags(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "c.md"
            f.write_text("one two three [Insert Chart: x] four", encoding="utf-8")
            r = doctor.cmd_wordcount(types.SimpleNamespace(file=str(f)))
            self.assertEqual(r["words"], 7)
            self.assertEqual(r["visual_tags"], 1)

    def test_placeholders_finds_unresolved_tokens(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "PERSONA.md").write_text("Name {vibe-prompt} ok", encoding="utf-8")
            (Path(d) / "MEMORY.md").write_text("clean file", encoding="utf-8")
            r = doctor.cmd_placeholders(types.SimpleNamespace(dir=d))
            self.assertEqual(r["count"], 1)
            self.assertEqual(r["unresolved_placeholders"][0]["token"], "{vibe-prompt}")

    def test_index_drift_reports_unlisted(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "INDEX.md").write_text("- PERSONA.md\n", encoding="utf-8")
            (Path(d) / "PERSONA.md").write_text("x", encoding="utf-8")
            (Path(d) / "orphan.md").write_text("y", encoding="utf-8")
            r = doctor.cmd_index_drift(types.SimpleNamespace(dir=d))
            self.assertIn("orphan.md", r["unlisted_in_index"])
            self.assertNotIn("PERSONA.md", r["unlisted_in_index"])

    def test_sprint_counts_done_and_next(self):
        with tempfile.TemporaryDirectory() as d:
            sp = Path(d) / "sprint-status.yaml"
            sp.write_text(
                "project: t\nmode: REPORT\nchunks:\n"
                "  - id: '1.1'\n    state: done\n"
                "  - id: '1.2'\n    state: in-review\n"
                "  - id: '1.3'\n    state: backlog\n",
                encoding="utf-8",
            )
            r = doctor.cmd_sprint(types.SimpleNamespace(sprint=str(sp)))
            self.assertEqual(r["done"], 1)
            self.assertEqual(r["total"], 3)
            self.assertEqual(r["in_review"], ["1.2"])
            self.assertEqual(r["next"], "1.3")


if __name__ == "__main__":
    unittest.main()
