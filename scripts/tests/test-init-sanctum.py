# /// script
# requires-python = ">=3.11"
# ///
"""Unit tests for init-sanctum.py. Run: uv run scripts/tests/test-init-sanctum.py"""
import importlib.util
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(name, SKILL / "scripts" / fname)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


init = _load("init_mod", "init-sanctum.py")


class InitSanctumTests(unittest.TestCase):
    def test_substitute_replaces_all_runtime_tokens(self):
        content = ("Name {user_name} born {birth_date} at {sanctum_path} "
                   "in {communication_language} root {project_root}")
        out = init.substitute_vars(content, {
            "user_name": "X", "birth_date": "D", "sanctum_path": "S",
            "communication_language": "L", "project_root": "R",
        })
        for tok in ("{user_name}", "{birth_date}", "{sanctum_path}",
                    "{communication_language}", "{project_root}"):
            self.assertNotIn(tok, out)

    def test_discovers_four_capabilities_with_codes(self):
        caps = init.discover_capabilities(SKILL / "references", "references")
        codes = sorted(c["code"] for c in caps)
        self.assertEqual(codes, ["EX", "RS", "RV", "SL"])
        for c in caps:
            self.assertTrue(c["source"].startswith("references/"))

    def test_evolvable_false_emits_no_learned_section(self):
        md = init.generate_capabilities_md(
            [{"code": "SL", "name": "Sprint Loop", "description": "d",
              "source": "references/sprint-loop.md"}],
            evolvable=False,
        )
        self.assertNotIn("## Learned", md)
        self.assertIn("## Built-in", md)

    def test_template_list_matches_assets(self):
        for t in init.TEMPLATE_FILES:
            self.assertTrue((SKILL / "assets" / t).is_file(), f"missing {t}")


if __name__ == "__main__":
    unittest.main()
