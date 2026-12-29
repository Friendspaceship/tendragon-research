"""Offline role and counting checks using software markers."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import editions
import lab
from tests.test_recovery import event


class Editions(unittest.TestCase):
    def setUp(self):
        self.data = {"works": {"W": ["x"], "Y": ["y"], "Z": ["z"]},
                     "events": [event("a", 3, lead_for="W"), event("b", 4, lead_for="W"),
                                event("a", 6, lead_for="W"), event("x", 9),
                                event("c", 2, lead_for="Y"), event("z", 1),
                                dict(kind="lookup", ok=True, engine="a", id="y")]}
        self.notes = {"claim": "claim marker", "sources": {
            code: dict(reference="ref " + code, locator="marker", observation="obs-" + code)
            for code in ("a", "b", "c", "x", "y", "z")}}

    def test_compare_without_reclassifying_input(self):
        original = lab.digest(self.data)
        report, result = editions.compare(self.data, [9, 3, 5, 5])
        self.assertEqual(original, lab.digest(self.data))
        self.assertEqual(report["works"]["Y"]["status"], "lookup_only")
        self.assertEqual([(r["depth"], r["target_only"], r["with_candidates"],
                           r["additional_works"]) for r in result["comparisons"]],
                         [(3, 1, 3, ["W", "Y"]), (5, 1, 3, ["W", "Y"]),
                          (9, 2, 3, ["Y"]), (None, 2, 3, ["Y"])])

    def test_ambiguous_leads(self):
        for extra in [event("x", lead_for="Y"), event("a", lead_for="Y"),
                      event("a"), event(None, lead_for="W")]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                editions.compare(dict(self.data, events=self.data["events"] + [extra]), [5])
        with self.assertRaises(ValueError):
            editions.compare(self.data, [0])

    def test_no_invented_evidence(self):
        report, result = editions.compare(self.data, [5])
        with self.assertRaisesRegex(ValueError, "candidate"):
            editions.prepare(report, result, "Z", "hash", self.notes)
        del self.notes["sources"]["a"]
        with self.assertRaisesRegex(ValueError, "missing source"):
            editions.prepare(report, result, "W", "hash", self.notes)

    @patch("lab.ask", side_effect=AssertionError("unexpected provider request"))
    def test_cli_prepares_blind_packets_and_review(self, ask):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            inputs, notes, run = root / "events.json", root / "notes.json", root / "run"
            inputs.write_text(lab.encode(self.data), encoding="utf-8")
            notes.write_text(lab.encode(self.notes), encoding="utf-8")
            args = ["editions.py", str(inputs), "--prepare", "W", str(notes), str(run)]
            with patch("sys.argv", args), patch("builtins.print"):
                editions.main()
                with self.assertRaises(FileExistsError):
                    editions.main()
            plan = lab.verify(run)["plan"]
            packet = lab.prompt(plan)
            self.assertIn("obs-a", packet)
            self.assertNotIn("obs-c", packet)
            self.assertNotIn("changes_discovery_at", packet)
            returns = [lab.step(run, role, f"test marker {role}") for role in (1, 2)]
            review = json.loads(lab.prompt(plan, returns).split("\n", 1)[1])
            self.assertEqual(review["calculation"], {"changes_discovery_at": [5]})
            lab.step(run, "review", "test marker")
            self.assertNotIn("decision", lab.verify(run))
            self.assertIn("test marker 1", lab.prompt(lab.discuss(root / "next", run)))
            ask.assert_not_called()

    def make_round(self, root, team=("external:alpha", "human")):
        raw = lab.encode(self.data).encode()
        report, result = editions.compare(self.data, [3, 5])
        study, check = editions.prepare(report, result, "W", editions.sha256(raw).hexdigest(),
                                        self.notes)
        lab.start(root / "run", study, list(team), "external:critic", check)
        return raw, root / "run"

    @patch("lab.ask", side_effect=AssertionError("unexpected provider request"))
    def test_external_files_and_pending_roles(self, ask):
        with TemporaryDirectory() as tmp:
            raw, run = self.make_round(Path(tmp))
            pending = editions.report_note(raw, run)
            self.assertEqual(pending.count("Pending"), 4)
            self.assertIn("| 3 | none | 1 |", pending)
            self.assertIn("| All | 4 | 1, 2, 3 |", pending)
            self.assertNotIn("obs-c", pending)
            with self.assertRaisesRegex(ValueError, "submit"):
                lab.step(run, 1)
            with self.assertRaisesRegex(ValueError, "empty"):
                lab.step(run, 1, " ")
            lab.step(run, 1, "first\n# test heading")
            with self.assertRaisesRegex(ValueError, "every answer"):
                lab.review_packet(lab.verify(run))
            lab.step(run, 2, "second")
            packet = lab.review_packet(lab.verify(run))
            self.assertNotIn("alpha", packet)
            self.assertIn("changes_discovery_at", packet)
            lab.step(run, "review", "review text")
            note = editions.report_note(raw, run)
            self.assertIn("alpha (operator-reported)", note)
            self.assertIn("human (self-reported)", note)
            self.assertIn("critic (operator-reported)", note)
            self.assertIn("\n    # test heading", note)
            self.assertIn("## Author decision\n\nPending", note)
            lab.decide(run, "revise", "decision marker")
            self.assertIn("revise — decision marker", editions.report_note(raw, run))
            lab.discuss(Path(tmp) / "next", run)
            with self.assertRaisesRegex(ValueError, "original"):
                editions.report_note(raw, Path(tmp) / "next")
            ask.assert_not_called()

    def test_report_rechecks_source_and_returns(self):
        with TemporaryDirectory() as tmp:
            raw, run = self.make_round(Path(tmp))
            with self.assertRaisesRegex(ValueError, "do not match"):
                editions.report_note(raw + b" ", run)
            lab.step(run, 1, "marker")
            path = run / "answer-1.json"
            path.write_text(path.read_text().replace("marker", "changed"))
            with self.assertRaisesRegex(ValueError, "changed record"):
                editions.report_note(raw, run)

    @patch("lab.ask", side_effect=AssertionError("unexpected provider request"))
    def test_invalid_manual_roles(self, ask):
        with TemporaryDirectory() as tmp:
            _, run = self.make_round(Path(tmp), ("external: ", "ollama:test"))
            for role in [1, 2]:
                with self.assertRaises(ValueError):
                    lab.step(run, role, "marker")
            self.assertEqual(list(lab.verify(run)), ["plan"])
            ask.assert_not_called()
