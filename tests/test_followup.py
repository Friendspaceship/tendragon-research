from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

import followup
import lab
from studies.ruhr.analysis import brief, counts, summarize


class Education(unittest.TestCase):
    def test_pooled_rates_and_omissions(self):
        rows = counts()
        result = summarize(rows)
        full = result["all"]
        self.assertEqual((full["2024"]["count"], full["2024"]["total"]), (2165, 49720))
        self.assertEqual((full["2025"]["count"], full["2025"]["total"]), (2390, 48965))
        self.assertAlmostEqual(full["delta"], 0.5266529222483856)
        self.assertEqual(len(result["omissions"]), 15)
        for area, check in zip(rows, result["omissions"]):
            self.assertEqual(check["name"], area["name"])
            self.assertGreater(check["delta"], 0)
            for year in ("2024", "2025"):
                ratio = ((full[year]["count"] - area[year]["count"]) /
                         (full[year]["total"] - area[year]["total"]))
                self.assertAlmostEqual(100 * ratio, check[year]["rate"])
        self.assertIn("0.42 to 0.64", brief()["draft"])

    def test_incomplete_or_duplicate_area_fails(self):
        rows = counts()
        for bad in (rows[:-1], [rows[1], *rows[1:]]):
            with self.assertRaises(ValueError):
                summarize(bad)

    def test_reject_inconsistent_counts(self):
        rows = counts()
        rows[0]["2024"]["count"] = rows[0]["2024"]["total"] + 5
        with self.assertRaises(ValueError):
            summarize(rows)


class FollowUp(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "run"
        self.case = brief()

    def prepare(self, after=None):
        return followup.start(self.folder, self.case, ["human", "human"], "human", after)

    @patch("lab.ask", side_effect=AssertionError("unexpected provider request"))
    def test_roles_and_pending_state(self, ask):
        plan = self.prepare()
        packet = lab.prompt(plan)
        self.assertNotIn(self.case["draft"], packet)
        self.assertNotIn('"calculation"', packet)
        self.assertIn(self.case["objection"], packet)
        self.assertIn("0 of 2", followup.report(self.folder))
        # Software-only role markers, never study evidence.
        lab.step(self.folder, 1, "test marker A")
        with self.assertRaises(ValueError):
            lab.step(self.folder, "review", "test marker")
        lab.step(self.folder, 2, "test marker B")
        state = lab.verify(self.folder)
        review = lab.prompt(plan, [state["answer-1"], state["answer-2"]])
        self.assertEqual(json.loads(review.split("\n", 1)[1])["calculation"], self.case["analysis"])
        self.assertNotIn(self.case["draft"], review)
        lab.step(self.folder, "review", "test marker\n![image](example)")
        note = followup.report(self.folder)
        self.assertIn("Pending.", note)
        self.assertIn("\n    ![image]", note)
        self.assertNotIn("decision", lab.verify(self.folder))
        ask.assert_not_called()

    def test_exact_prior_objection_and_stop(self):
        parent = self.folder.with_name("prior")
        followup.start(parent, self.case, ["human", "human"], "human")
        for role in (1, 2):
            lab.step(parent, role, f"test marker {role}")
        prior = lab.step(parent, "review", "test marker review")
        with self.assertRaisesRegex(ValueError, "exact objection"):
            self.prepare(parent)
        self.case["objection"] = prior["text"]
        self.assertEqual(self.prepare(parent)["previous"], prior["sha256"])
        lab.decide(parent, "stop", "test marker")
        self.assertIn("stop — test marker", followup.report(parent))
        self.folder = self.folder.with_name("blocked")
        with self.assertRaisesRegex(ValueError, "stopped"):
            self.prepare(parent)

    def test_provenance_required(self):
        del self.case["source"]["locator"]
        with self.assertRaises(ValueError):
            self.prepare()
        self.assertFalse(self.folder.exists())

    def test_report_verifies_record(self):
        plan = self.prepare()
        plan["study"]["local_draft"] = "changed"
        (self.folder / "plan.json").write_text(lab.encode(plan), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed record"):
            followup.report(self.folder)
