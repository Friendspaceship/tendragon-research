import json
from math import sqrt
from pathlib import Path
import unittest

from studies.coding_time.replicate import compare
from studies.coding_time.robustness import (
    arm_pairs,
    equal_developer_weight,
    fit,
    observed_post_means,
    percent_changes,
    robustness_summary,
)


def record(developer, arm, forecast, initial, post):
    return {
        "developer": developer,
        "arm": arm,
        "forecast": forecast,
        "initial": initial,
        "post": post,
    }


def sample():
    return [
        record("DEV-KEEP-OUT-A", 0, 10, 10, 0),
        record("DEV-KEEP-OUT-A", 0, 30, 20, 0),
        record("DEV-KEEP-OUT-A", 1, 10, 30, 0),
        record("DEV-KEEP-OUT-A", 1, 30, 40, 0),
        record("DEV-KEEP-OUT-B", 0, 15, 15, 0),
        record("DEV-KEEP-OUT-B", 0, 45, 30, 0),
        record("DEV-KEEP-OUT-B", 1, 15, 15, 0),
        record("DEV-KEEP-OUT-B", 1, 45, 15, 0),
    ]


class DeveloperRobustness(unittest.TestCase):
    def test_zero_post_is_observed_and_blank_is_imputed(self):
        records = [
            record("DEV-KEEP-OUT-A", 0, 10, 10, 0),
            record("DEV-KEEP-OUT-A", 0, 20, 10, None),
            record("DEV-KEEP-OUT-A", 1, 10, 10, 6),
            record("DEV-KEEP-OUT-A", 1, 30, 12, None),
            record("DEV-KEEP-OUT-B", 0, 15, 20, 4),
            record("DEV-KEEP-OUT-B", 0, 25, 20, 0),
            record("DEV-KEEP-OUT-B", 1, 15, 20, 2),
            record("DEV-KEEP-OUT-B", 1, 35, 20, 2),
        ]
        self.assertEqual(observed_post_means(records)[0], 4 / 3)
        filled = []
        for item in records:
            post = 4 / 3 if item["arm"] == 0 and item["post"] is None else item["post"]
            post = 10 / 3 if item["arm"] == 1 and item["post"] is None else post
            filled.append(dict(item, post=post))
        self.assertEqual(fit(records)["total"], fit(filled)["total"])

    def test_hand_calculated_ratios_and_no_identifiers(self):
        records = sample()
        pooled = fit(records)["total"]["raw_pct"]
        self.assertAlmostEqual(pooled, 100 * (25 / 18.75 - 1))
        weighted = equal_developer_weight(records)
        self.assertAlmostEqual(weighted["equal_weight_pct"], 100 * (sqrt(14) / 3 - 1))
        self.assertEqual(
            (
                weighted["ratios_above_one"],
                weighted["ratios_below_one"],
            ),
            (1, 1),
        )
        summary = robustness_summary(records)
        raw = summary["leave_one_developer"]["total_raw_pct"]
        self.assertAlmostEqual(raw["min"], 100 * (15 / 22.5 - 1))
        self.assertAlmostEqual(raw["max"], 100 * (35 / 15 - 1))
        self.assertEqual((raw["n_positive"], raw["n_negative"]), (1, 1))
        rendered = str(summary)
        self.assertNotIn("DEV-KEEP-OUT", rendered)

    def test_adjusted_percent_matches_the_archived_rounding(self):
        records = sample()
        groups = arm_pairs(records, observed_post_means(records))
        mine = percent_changes(groups)
        archived = compare(groups)
        self.assertEqual(archived["raw_pct"], round(mine["raw_pct"], 4))
        self.assertEqual(archived["adjusted_pct"], round(mine["adjusted_pct"], 4))

    def test_published_summary_has_no_identifier_strings(self):
        document = json.loads(
            (Path(__file__).parents[1] / "studies" / "coding_time" / "results" / "robustness.json").read_text()
        )
        strings = []

        def walk(value):
            if isinstance(value, str):
                strings.append(value)
            elif isinstance(value, dict):
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)

        walk(document)
        self.assertEqual(
            strings,
            [
                document["source"],
                document["csv_sha256"],
                document["limits"],
            ],
        )
        weight = document["equal_developer_weight"]
        self.assertEqual(
            set(weight),
            {
                "developers", "equal_weight_pct", "ratios_above_one", "ratios_below_one",
                "ratios_equal_one", "fewest_issues", "most_issues",
            },
        )
        self.assertEqual(
            (weight["ratios_above_one"], weight["ratios_below_one"], weight["developers"]),
            (12, 4, 16),
        )
        self.assertAlmostEqual(weight["equal_weight_pct"], 40.8516919273, places=8)
        spans = document["leave_one_developer"]
        for key in spans:
            self.assertEqual((spans[key]["n_positive"], spans[key]["n_negative"], spans[key]["n_zero"]), (16, 0, 0))
        self.assertAlmostEqual(spans["total_adjusted_pct"]["min"], 15.0871425928, places=8)


if __name__ == "__main__":
    unittest.main()
