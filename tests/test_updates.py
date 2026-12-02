import importlib.util
from pathlib import Path
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "check_updates.py"


class ReleaseParsingTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("check_updates", TOOL)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)

    def test_numeric_versions_and_annotated_commit_are_respected(self):
        refs = "\n".join([
            "a" * 40 + "\trefs/tags/v1.9.0",
            "b" * 40 + "\trefs/tags/v1.10.0",
            "c" * 40 + "\trefs/tags/v1.10.0^{}",
            "d" * 40 + "\trefs/tags/v2.0.0-rc1",
        ])
        version, commit = self.module.latest_release(refs)
        self.assertEqual(version, (1, 10, 0))
        self.assertEqual(commit, "c" * 40)

    def test_no_stable_release_is_explicit(self):
        with self.assertRaises(ValueError):
            self.module.latest_release("a" * 40 + "\trefs/heads/main")


if __name__ == "__main__":
    unittest.main()
