# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown", "pyyaml"]
# ///
"""Unit tests for export.py. Run: uv run scripts/tests/test-export.py"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


export = _load("export_mod", "export.py")


class ExportTests(unittest.TestCase):
    def test_html_has_title_and_rendered_markdown(self):
        html = export.md_to_html("# Hi\n\ntext **b**", "MyTitle")
        self.assertIn("<title>MyTitle</title>", html)
        self.assertIn("<h1", html)
        self.assertIn("<strong>b</strong>", html)

    def test_text_strips_markdown(self):
        t = export.md_to_text("# Head\n\n**bold** and `code`")
        self.assertNotIn("#", t)
        self.assertNotIn("*", t)
        self.assertNotIn("`", t)
        self.assertIn("bold", t)

    def test_sprint_stitches_done_in_order_and_flags_partial(self):
        with tempfile.TemporaryDirectory() as d:
            proj = Path(d)
            (proj / "draft").mkdir()
            (proj / "draft" / "1.1.md").write_text("alpha", encoding="utf-8")
            (proj / "draft" / "1.2.md").write_text("beta", encoding="utf-8")
            sprint = proj / "sprint-status.yaml"
            sprint.write_text(
                "project: t\nchunks:\n"
                "  - id: '1.1'\n    state: done\n"
                "  - id: '1.2'\n    state: in-review\n",
                encoding="utf-8",
            )
            md, rep = export.load_from_sprint(str(sprint))
            self.assertEqual(md.strip(), "alpha")
            self.assertEqual(rep["included"], ["1.1"])
            self.assertTrue(rep["partial"])

            md2, rep2 = export.load_from_sprint(str(sprint), include_pending=True)
            self.assertEqual(rep2["included"], ["1.1", "1.2"])
            self.assertIn("alpha", md2)
            self.assertIn("beta", md2)
            self.assertFalse(rep2["partial"])


if __name__ == "__main__":
    unittest.main()
