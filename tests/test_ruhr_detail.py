import unittest
from studies.ruhr.analysis import counts
from studies.ruhr.detail import analyze


class RegionalDetail(unittest.TestCase):
    def setUp(self):
        self.result = analyze(counts())

    def test_pooled_and_local_directions(self):
        q = self.result
        self.assertEqual(q["area_count"], 15)
        self.assertEqual((q["increases"], q["decreases"], q["unchanged"]), (9, 6, 0))
        self.assertEqual(q["year_2024"]["count"], 2165)
        self.assertEqual(q["year_2025"]["count"], 2390)
        self.assertAlmostEqual(q["delta_pp"], 0.5266529222483856)

    def test_decomposition_and_bounds(self):
        q = self.result
        self.assertAlmostEqual(q["within_rate_pp"] + q["weight_shift_pp"], q["delta_pp"], places=12)
        self.assertAlmostEqual(q["within_rate_pp"], 0.533846459766713)
        self.assertTrue(q["rounding_low_pp"] < q["delta_pp"] < q["rounding_high_pp"])
        for area in q["areas"]:
            self.assertLess(area["omit_rounding_low_pp"], area["omit_delta_pp"])
            self.assertGreater(area["omit_rounding_high_pp"], area["omit_delta_pp"])
            self.assertGreater(area["omit_rounding_low_pp"], 0)


if __name__ == "__main__":
    unittest.main()
