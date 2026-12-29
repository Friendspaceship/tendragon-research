"""Offline checks for the optional project launcher."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAB = Path(__file__).resolve().parents[1] / "lab.py"


class ProjectTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "second project"
        self.root.mkdir()
        (self.root / "job.py").write_text(
            "from pathlib import Path\nimport sys\n"
            "Path('receipt').write_text(sys.argv[1])\n"
            "sys.exit(7)\n", encoding="utf-8")

    def invoke(self, *args):
        return subprocess.run([sys.executable, str(LAB), "project", *map(str, args)],
                              capture_output=True, text=True)

    def test_preview_does_not_run(self):
        result = self.invoke(self.root, "job.py", "test")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(str(self.root), result.stdout)
        self.assertFalse((self.root / "receipt").exists())

    def test_arguments_and_exit_status(self):
        arg = "one argument & two"
        result = self.invoke("--run", self.root, "job.py", arg)
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertEqual((self.root / "receipt").read_text(), arg)

    def test_reject_outside_or_local_entry(self):
        other = self.root.parent / "other.py"
        other.write_text("pass\n")
        for root, name in [(LAB.parent, LAB.name), (self.root, other),
                           (self.root, "../other.py"), (self.root, "missing.py")]:
            with self.subTest(name=name):
                self.assertNotEqual(self.invoke("--run", root, name).returncode, 0)

    def test_reject_external_symlink(self):
        other = self.root.parent / "other.py"
        other.write_text("pass\n")
        try:
            (self.root / "linked.py").symlink_to(other)
        except OSError:
            self.skipTest("symlinks unavailable")
        self.assertNotEqual(self.invoke("--run", self.root, "linked.py").returncode, 0)
