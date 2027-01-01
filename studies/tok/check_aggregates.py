"""Check arithmetic on released aggregate tables only (Python 3 stdlib).

This does not re-estimate trajectory odds ratios, permutation distributions,
labels or any causal effects. No data downloads or model calls.
"""
from pathlib import Path
import json
from math import ceil, isclose

DATA = json.loads(Path(__file__).with_name("aggregate_results.json").read_text(encoding="utf-8"))


def close(actual, expected, tolerance=0.005):
    if not isclose(actual, expected, abs_tol=tolerance, rel_tol=0):
        raise AssertionError(f"{actual} != {expected}")


def precision_recall(cells):
    tp, fp, fn, tn = cells
    return tp / (tp + fp), tp / (tp + fn)


def agreement(cells):
    both, first_only, second_only, neither = cells
    n = sum(cells)
    observed = (both + neither) / n
    first = (both + first_only) / n
    second = (both + second_only) / n
    expected = first * second + (1 - first) * (1 - second)
    return observed, (observed - expected) / (1 - expected)


def feasible_fraction(bucket, minimum_fraction):
    n, y = bucket["n"], bucket["flags"]
    m = max(1, ceil(minimum_fraction * n))
    return max(0, m - (n - y)) / m, min(y, m) / m


def main():
    c = DATA["corpora"]
    m = DATA["measurement"]
    n = c["swe_smith"]["paired_turns"]
    assert sum(m["revised_labels"].values()) == n
    assert sum(c["swe_smith"]["split_observations"].values()) == n
    assert sum(s["count"] for s in c["swe_smith"]["slices"]) == 900
    assert sum(s["count"] for s in c["openhands"]["slices"]) == 480
    assert sum(s["rows"] for s in c["hh_rlhf"]["subsets"]) == 28247
    close(100 * m["legacy_flags"] / n, 33.67)
    close(100 * m["revised_labels"]["known_execution_error"] / n, 9.18)
    print("SWE-smith flag percentages: legacy, revised:",
          *(f"{100*x/n:.2f}%" for x in (m["legacy_flags"], m["revised_labels"]["known_execution_error"])))

    table = m["reference_audit"]["counts"]
    assert sum(m["reference_audit"]["labels"].values()) == 180
    for name, cells in table.items():
        assert sum(cells) == (175 if name.startswith("excluding") else 180)
        p, r = precision_recall(cells)
        print(f"Parser audit {name}: precision {p:.4f}, recall {r:.4f}")
    close(precision_recall(table["all_legacy"])[0], .1111, .0001)
    close(precision_recall(table["all_revised"])[0], .7059, .0001)
    close(precision_recall(table["excluding_ambiguous_revised"])[0], .8571, .0001)

    exp = DATA["mixed_active"]["swe_smith"]["exposed_after_two_or_more"]
    rr, other, top = exp["repeats"], exp["other"], exp["influential_trajectory"]
    total_n, total_y = rr["n"] + other["n"], rr["flags"] + other["flags"]
    assert (total_n, total_y) == (227, 65)
    close(100 * rr["n"] / total_n, 13.66)
    close(100 * rr["flags"] / total_y, 46.15)
    reduced = (total_y-top["flags"])/(total_n-top["n"])
    close(100*reduced, 18.27)
    print(f"Mixed sequence exposed: repeat share {rr['n']/total_n:.2%};"
          f" share of flags {rr['flags']/total_y:.2%};"
          f" risk {total_y/total_n:.2%} vs {reduced:.2%} after removing influential trajectory.")

    margins = DATA["shell"]["transition_margins"]
    total = sum(v["prior_flag"]["flags"] for v in margins.values())
    assert total == 969
    close(100*margins["same_command_after_recorded_edit"]["prior_flag"]["flags"]/total, 71.00)
    print(f"Same command after recorded editor action: 688/{total} ({688/total:.2%}) of post-error flags.")
    changed = margins["different_command"]
    expected = {0: (-100, 100), .5: (-30.39, 65.57),
                .85: (3.10, 38.38), 1: (17.63, 17.63)}
    for minimum, target in expected.items():
        a, b = feasible_fraction(changed["prior_flag"], minimum)
        c0, d = feasible_fraction(changed["prior_flag_absent"], minimum)
        low, high = 100*(a-d), 100*(b-c0)
        close(low, target[0]); close(high, target[1])
        print(f"Switch fraction >= {minimum:.0%}: feasible risk gap [{low:.2f}, {high:.2f}] pp")

    expected = {"acknowledgment": (.86, .7200),
                "substantive_repair": (.48, .0674),
                "persisting_or_new_failure": (.44, .0765),
                "evaluative_frustrated_wording": (.82, .5203)}
    for name, cells in DATA["dialogue"]["counts"].items():
        assert sum(cells) == DATA["dialogue"]["audit_n"]
        obs, kappa = agreement(cells)
        close(obs, expected[name][0], .0001)
        close(kappa, expected[name][1], .0001)
        print(f"Dialogue {name}: agreement {obs:.2%}, kappa {kappa:.4f}")

    print("All aggregate arithmetic checks passed. Model/trajectory estimates not rerun.")


if __name__ == "__main__":
    main()
