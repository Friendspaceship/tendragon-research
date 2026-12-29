"""Software markers for offline search accounting."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lab
import recovery


def event(code, rank=1, engine="a", query="q", **extra):
    return dict(kind="search", ok=True, engine=engine, query=query, rank=rank, id=code, **extra)


class Recovery(unittest.TestCase):
    def setUp(self):
        self.data = {"works": {"W": ["x", "v"], "Y": ["y"], "Z": ["z"]},
                     "events": [event("x"), event("v", 4), event("x", 5, "b"),
                                event("other", 2, lead_for="Y"), event(None, 3),
                                dict(kind="lookup", ok=True, engine="b", id="y"),
                                dict(kind="search", engine="b", query="r", ok=False),
                                event("z", 8, query="r")]}

    def test_versions_missing_and_failure(self):
        r = recovery.audit(self.data)
        self.assertEqual(r["counts"], dict(found=2, lookup_only=1, unresolved=0))
        self.assertEqual(r["found_without"], {"a": 1, "b": 2})
        self.assertEqual(r["shared_queries"], ["q"])
        self.assertEqual(r["found_on_shared_queries"], 1)
        self.assertEqual(r["missing_ids"], 1)
        self.assertEqual(r["failures"][0]["event"], 7)
        self.assertEqual(r["works"]["Y"]["leads"][0]["event"], 4)
        self.assertEqual(r["works"]["Y"]["lookups"][0]["event"], 6)
        self.assertEqual(recovery.audit(self.data, 5)["counts"]["unresolved"], 1)

    def test_reject_ambiguous_inputs(self):
        for value in (0, True, 2.5):
            with self.assertRaises(ValueError):
                recovery.audit(self.data, value)
        with self.assertRaises(ValueError):
            json.loads('{"a":1,"a":2}', object_pairs_hook=recovery.unique)
        for edit in ({"rank": 0}, {"ok": "true"}, {"kind": "unknown"}, {"lead_for": "W"}):
            with self.assertRaises(ValueError):
                recovery.audit(dict(self.data, events=[dict(event("x"), **edit)]))
        self.data["works"]["Z"].append("v")
        with self.assertRaises(ValueError):
            recovery.audit(self.data)

    @patch("lab.ask", side_effect=AssertionError("unexpected provider call"))
    def test_review_and_discussion(self, ask):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            plan = recovery.study(recovery.audit(self.data), "Y", "0" * 64)
            run = base / "first"
            packet = lab.prompt(lab.start(run, plan, ["human", "human"], "human"))
            self.assertNotIn("lookup_only", packet)
            self.assertNotIn('"id": "x"', packet)
            self.assertIn('"event": 4', packet)
            for role in [1, 2, "review"]:
                lab.step(run, role, f"software marker {role}")
            next_plan = lab.discuss(base / "next", run)
            self.assertEqual(next_plan["previous"], lab.verify(run)["review"]["sha256"])
            self.assertNotIn("decision", lab.verify(run))
            ask.assert_not_called()
