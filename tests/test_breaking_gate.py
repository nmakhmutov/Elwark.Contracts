"""Exercise the actual compatibility gate with an incompatible wire change."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BUF = os.environ.get("BUF", "buf")


@unittest.skipUnless(shutil.which(BUF), "Buf CLI is required for compatibility integration tests")
class BreakingGateTests(unittest.TestCase):
    def test_wire_type_change_is_rejected_but_identical_schema_is_accepted(self):
        with tempfile.TemporaryDirectory(prefix="elwark-breaking-test-") as directory:
            fixture = Path(directory)
            shutil.copytree(ROOT / "proto", fixture / "proto")
            shutil.copyfile(ROOT / "buf.yaml", fixture / "buf.yaml")
            baseline = fixture / "baseline.binpb"
            subprocess.run([BUF, "build", "-o", str(baseline), "--as-file-descriptor-set"],
                           cwd=ROOT, check=True, capture_output=True, text=True, timeout=60)
            unchanged = subprocess.run([BUF, "breaking", "--against", str(baseline)], cwd=fixture,
                                       capture_output=True, text=True, timeout=60)
            self.assertEqual(unchanged.returncode, 0, unchanged.stdout + unchanged.stderr)

            schema = fixture / "proto/elwark/identity/messaging/v1/messaging_service.proto"
            original = schema.read_text()
            mutated = original.replace("string source_message_id = 2;", "int64 source_message_id = 2;", 1)
            self.assertNotEqual(mutated, original, "Fixture must change the existing source-message wire type")
            schema.write_text(mutated)
            broken = subprocess.run([BUF, "breaking", "--against", str(baseline)], cwd=fixture,
                                    capture_output=True, text=True, timeout=60)
            self.assertNotEqual(broken.returncode, 0)
            self.assertIn("source_message_id", broken.stdout + broken.stderr)


if __name__ == "__main__":
    unittest.main()
