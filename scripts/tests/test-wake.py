# /// script
# requires-python = ">=3.10"
# ///
"""Unit tests for wake.py. Run: uv run scripts/tests/test-wake.py"""
import importlib.util
import io
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("wake_mod", SKILL / "scripts" / "wake.py")
wake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wake)


class WakeTests(unittest.TestCase):
    def test_skill_name_and_identity_files(self):
        self.assertEqual(wake.SKILL_NAME, "agent-awwal")
        self.assertEqual(
            wake.IDENTITY_FILES,
            ["INDEX.md", "PERSONA.md", "CREED.md", "BOND.md", "MEMORY.md", "CAPABILITIES.md"],
        )

    def test_first_breath_when_no_sanctum(self):
        with tempfile.TemporaryDirectory() as d:
            sys.argv = ["wake.py", d]
            buf = io.StringIO()
            old = sys.stdout
            sys.stdout = buf
            try:
                rc = wake.main()
            finally:
                sys.stdout = old
            self.assertEqual(rc, 0)
            self.assertIn("FIRST_BREATH", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
