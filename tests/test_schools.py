"""Offline case checks. Software markers exercise routing only."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lab

CASES = Path(__file__).resolve().parents[1] / "studies" / "schools"


class Schools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.first = self.root / "first"
        self.next = self.root / "next"
        self.opening = lab.read(CASES / "opening.json")
        self.sequence = lab.read(CASES / "sequence.json")
        self.team = ["external:a", "external:b"]
        self.reviewer = "external:third"
        lab.start(self.first, self.opening, self.team, self.reviewer)

    def follow(self, team=None):
        return lab.start(self.next, self.sequence, team or self.team,
                         self.reviewer, after=self.first, change="Read all eight exchanges.")

    def collect(self):
        for i in [1, 2]:
            lab.step(self.first, i, f"software marker {i}")
        return lab.step(self.first, "review", "review marker")

    def test_same_opening_and_provenance(self):
        self.assertEqual(self.opening["source"], self.sequence["source"])
        self.assertEqual(self.opening["question"], self.sequence["question"])
        self.assertEqual(self.opening["evidence"], self.sequence["evidence"][:1])
        self.assertEqual([r["pair"] for r in self.sequence["evidence"]], list(range(1, 9)))
        self.assertIn("Open Parliament Licence", self.opening["source"]["credit"])

    @patch("lab.ask", side_effect=AssertionError("unexpected provider request"))
    def test_review_and_link_without_prior_answers(self, ask):
        with self.assertRaises(ValueError):
            self.follow()
        plan = lab.verify(self.first)["plan"]
        self.assertNotIn("flourishing", lab.prompt(plan))
        review = self.collect()
        later = self.follow()
        self.assertEqual(later["previous"], review["sha256"])
        packet = lab.prompt(later)
        self.assertIn("flourishing", packet)
        self.assertNotIn("marker", packet)
        self.assertNotIn("decision", lab.verify(self.next))
        ask.assert_not_called()

    def test_stopped_case_and_automated_followup(self):
        self.collect()
        with self.assertRaisesRegex(ValueError, "human revise decision"):
            self.follow(["ollama:example", "human"])
        lab.decide(self.first, "stop", "test marker")
        with self.assertRaisesRegex(ValueError, "stopped"):
            self.follow()
        self.assertFalse(self.next.exists())

    def test_invalid_author_even_with_valid_digest(self):
        self.collect()
        lab.decide(self.first, "revise", "test marker")
        path = self.first / "decision.json"
        event = json.loads(path.read_text(encoding="utf-8"))
        event.pop("sha256")
        event["actor"] = "external:third"
        event["sha256"] = lab.digest(event)
        path.write_text(lab.encode(event), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "decision"):
            self.follow()
