import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import interpretation as tool


class InterpretationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.packet = root / "excerpt.txt"
        self.packet.write_text("Passage A\nPassage B", encoding="utf-8")
        self.paths = [root / name for name in ("a.json", "b.json")]
        for i, path in enumerate(self.paths):
            sheet = tool.worksheet(self.packet)
            sheet["reading"] = dict.fromkeys(tool.QUESTIONS, f"Open question {i}")
            path.write_text(json.dumps(sheet))

    def test_compare_and_revisit(self):
        first = tool.compare(self.packet, self.paths)
        self.assertNotIn("later_account", first)
        later = self.packet.with_name("later.txt")
        later.write_text("Later evidence", encoding="utf-8")
        second = tool.compare(self.packet, self.paths, later)
        self.assertEqual(second.pop("later_account"), "Later evidence")
        self.assertEqual(first, second)
        self.assertEqual(first["comparison"][tool.QUESTIONS[0]], ["Open question 0", "Open question 1"])
        self.assertEqual(len(set(first["reading_hashes_in_input_order"])), 2)

    def test_context_change(self):
        self.packet.write_text("Passage A")
        with self.assertRaisesRegex(ValueError, "match"):
            tool.compare(self.packet, self.paths)

    def test_incomplete_or_reused(self):
        with self.assertRaisesRegex(ValueError, "repeated"):
            tool.compare(self.packet, [self.paths[0]] * 2)
        self.paths[0].write_text(json.dumps(tool.worksheet(self.packet)))
        with self.assertRaisesRegex(ValueError, "complete"):
            tool.compare(self.packet, self.paths)
        self.paths[0].write_text('{"reading": {}, "reading": {}}')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            tool.compare(self.packet, self.paths)

    def test_cli_preserves_existing_files(self):
        args = [sys.executable, tool.__file__, self.packet, self.paths[0]]
        before = self.paths[0].read_bytes()
        self.assertNotEqual(subprocess.run(args, capture_output=True).returncode, 0)
        self.assertEqual(before, self.paths[0].read_bytes())
        output = self.packet.with_name("joined.json")
        subprocess.run([*args[:-1], output, *self.paths], check=True)
        self.assertEqual(json.loads(output.read_text()), tool.compare(self.packet, self.paths))

    def test_public_school_packet_worksheet(self):
        packet = Path(__file__).resolve().parents[1] / "studies" / "schools" / "opening.json"
        sheet = tool.worksheet(packet)
        self.assertEqual(sheet["packet_sha256"], hashlib.sha256(packet.read_bytes()).hexdigest())
        self.assertEqual(sheet["reading"], dict.fromkeys(tool.QUESTIONS, ""))

    def test_agreement_preserved_without_claiming_independence(self):
        self.paths[1].write_bytes(self.paths[0].read_bytes())
        result = tool.compare(self.packet, self.paths)
        self.assertEqual(result["reading_hashes_in_input_order"][0],
                         result["reading_hashes_in_input_order"][1])
        self.assertEqual(result["comparison"][tool.QUESTIONS[0]],
                         ["Open question 0", "Open question 0"])
