"""Developer-level robustness for the pinned METR completed-issue comparison.

The pooled percentages are recomputed from the public CSV and must match the
archived estimates before a leave-one-developer or equal-developer-weight
result is reported. The public file contains developer identifiers. This
module uses them only while calculating and does not write them out.
"""
import csv
from hashlib import sha256
import io
import json
from math import expm1, fsum, log
from pathlib import Path
from statistics import fmean
import sys

ARCHIVED = json.loads((Path(__file__).parent / "results" / "estimates.json").read_text(encoding="utf-8"))
CSV_SHA = ARCHIVED["csv_sha256"]


def percent_changes(groups):
    """Unrounded percent changes. Each arm contains (forecast, actual) pairs."""
    raw = [fmean(actual for _, actual in arm) for arm in groups]
    centers = []
    deviations = []
    for arm in groups:
        points = [(log(forecast), log(actual)) for forecast, actual in arm]
        center_x, center_y = (fmean(column) for column in zip(*points))
        centers.append((center_x, center_y))
        deviations.extend((x - center_x, y - center_y) for x, y in points)
    ss = fsum(x * x for x, _ in deviations)
    if not ss:
        raise ValueError("no within-group variation in forecast")
    slope = fsum(x * y for x, y in deviations) / ss
    (x0, y0), (x1, y1) = centers
    coefficient = (y1 - y0) - slope * (x1 - x0)
    return {
        "raw_pct": 100 * (raw[1] / raw[0] - 1),
        "adjusted_pct": 100 * expm1(coefficient),
    }


def observed_post_means(records):
    means = []
    for arm in (0, 1):
        observed = [record["post"] for record in records if record["arm"] == arm and record["post"] is not None]
        if not observed:
            raise ValueError("an arm has no observed post-review time")
        means.append(fmean(observed))
    return means


def arm_pairs(records, post_means):
    """post_means is None for initial time only, otherwise a pair of arm means."""
    groups = [[], []]
    for record in records:
        if post_means is None:
            actual = record["initial"]
        else:
            post = record["post"]
            if post is None:
                post = post_means[record["arm"]]
            actual = record["initial"] + post
        groups[record["arm"]].append((record["forecast"], actual))
    if not groups[0] or not groups[1]:
        raise ValueError("both arms are required")
    return groups


def fit(records):
    means = observed_post_means(records)
    return {
        "total": percent_changes(arm_pairs(records, means)),
        "initial": percent_changes(arm_pairs(records, None)),
        "post_means": means,
        "missing_post": [
            sum(record["arm"] == arm and record["post"] is None for record in records)
            for arm in (0, 1)
        ],
    }


def _by_developer(records):
    grouped = {}
    for record in records:
        grouped.setdefault(record["developer"], []).append(record)
    return grouped


def leave_one_out(records):
    grouped = _by_developer(records)
    if len(grouped) < 2:
        raise ValueError("leave-one-developer requires at least two developers")
    rows = []
    for developer, owned in grouped.items():
        reduced = [record for record in records if record["developer"] != developer]
        fitted = fit(reduced)
        rows.append({
            "removed_issues": len(owned),
            "n_remaining": len(reduced),
            "total_raw_pct": fitted["total"]["raw_pct"],
            "total_adjusted_pct": fitted["total"]["adjusted_pct"],
            "initial_raw_pct": fitted["initial"]["raw_pct"],
            "initial_adjusted_pct": fitted["initial"]["adjusted_pct"],
        })
    return rows


def _span(rows, key):
    values = [row[key] for row in rows]
    return {
        "min": min(values),
        "max": max(values),
        "n_positive": sum(value > 0 for value in values),
        "n_negative": sum(value < 0 for value in values),
        "n_zero": sum(value == 0 for value in values),
    }


def equal_developer_weight(records):
    """Geometric mean of within-developer ratios of arithmetic mean total time.

    Missing post-review times use the full-sample arm means. Each developer
    counts once, whatever that developer's number of issues.
    """
    means = observed_post_means(records)
    ratios = []
    for owned in _by_developer(records).values():
        groups = arm_pairs(owned, means)
        ratio = fmean(actual for _, actual in groups[1]) / fmean(actual for _, actual in groups[0])
        if not ratio > 0:
            raise ValueError("non-positive within-developer ratio")
        ratios.append((ratio, len(owned)))
    logs = [log(ratio) for ratio, _ in ratios]
    mean_log = fmean(logs)
    return {
        "developers": len(ratios),
        "equal_weight_pct": 100 * expm1(mean_log),
        "ratios_above_one": sum(ratio > 1 for ratio, _ in ratios),
        "ratios_below_one": sum(ratio < 1 for ratio, _ in ratios),
        "ratios_equal_one": sum(ratio == 1 for ratio, _ in ratios),
        "fewest_issues": min(count for _, count in ratios),
        "most_issues": max(count for _, count in ratios),
    }


def robustness_summary(records):
    fitted = fit(records)
    omitted = leave_one_out(records)
    weighted = equal_developer_weight(records)
    return {
        "completed": len(records),
        "developers": len(_by_developer(records)),
        "arm_counts": [sum(record["arm"] == arm for record in records) for arm in (0, 1)],
        "missing_post": fitted["missing_post"],
        "pooled": {
            "total_raw_pct": fitted["total"]["raw_pct"],
            "total_adjusted_pct": fitted["total"]["adjusted_pct"],
            "initial_raw_pct": fitted["initial"]["raw_pct"],
            "initial_adjusted_pct": fitted["initial"]["adjusted_pct"],
        },
        "leave_one_developer": {
            "total_raw_pct": _span(omitted, "total_raw_pct"),
            "total_adjusted_pct": _span(omitted, "total_adjusted_pct"),
            "initial_raw_pct": _span(omitted, "initial_raw_pct"),
            "initial_adjusted_pct": _span(omitted, "initial_adjusted_pct"),
        },
        "equal_developer_weight": weighted,
    }


def load_records(path):
    source = Path(path)
    data = source.read_bytes()
    if sha256(data).hexdigest() != CSV_SHA:
        raise ValueError("unexpected CSV bytes, check the revision and line endings")
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    records = []
    for row in rows:
        arm = int(float(row["ai_treatment"]))
        post_text = row["post_review_implementation_time"]
        post = None if post_text == "" else float(post_text)
        forecast = float(row["predicted_time_no_ai"])
        initial = float(row["initial_implementation_time"])
        if arm not in (0, 1) or not forecast > 0 or not initial > 0:
            raise ValueError("invalid completed-issue row")
        if post is not None and (post < 0 or initial + post <= 0):
            raise ValueError("invalid completed-issue row")
        records.append({
            "developer": row["dev_id"],
            "arm": arm,
            "forecast": forecast,
            "initial": initial,
            "post": post,
        })
    return records


def matches_archived_baseline(summary):
    pooled = summary["pooled"]
    targets = {
        "total_raw_pct": ARCHIVED["group_mean"]["raw_pct"],
        "total_adjusted_pct": ARCHIVED["group_mean"]["adjusted_pct"],
        "initial_raw_pct": ARCHIVED["initial_only"]["raw_pct"],
        "initial_adjusted_pct": ARCHIVED["initial_only"]["adjusted_pct"],
    }
    counts_ok = (
        summary["completed"] == ARCHIVED["completed"]
        and summary["developers"] == ARCHIVED["developers"]
        and summary["arm_counts"] == ARCHIVED["counts"]
        and summary["missing_post"] == ARCHIVED["missing_post_review"]
    )
    values_ok = all(
        abs(pooled[name] - target) <= 0.0001 and round(pooled[name], 4) == target
        for name, target in targets.items()
    )
    return counts_ok and values_ok


def public_summary(summary):
    """Return the aggregate report once the archived baseline has matched."""
    if not matches_archived_baseline(summary):
        raise ValueError("baseline validation failed")
    return {
        "source": ARCHIVED["url"],
        "csv_sha256": CSV_SHA,
        "completed": summary["completed"],
        "developers": summary["developers"],
        "arm_counts": summary["arm_counts"],
        "missing_post": summary["missing_post"],
        "pooled_matches_archive": True,
        "leave_one_developer": summary["leave_one_developer"],
        "equal_developer_weight": {
            key: summary["equal_developer_weight"][key]
            for key in (
                "developers",
                "equal_weight_pct",
                "ratios_above_one",
                "ratios_below_one",
                "ratios_equal_one",
                "fewest_issues",
                "most_issues",
            )
        },
        "limits": (
            "Early-2025 external benchmark. Leave-one-developer refits ask whether "
            "one developer determines the pooled sign. The equal-developer-weight "
            "percentage gives each developer one vote and is a different estimand "
            "from the issue-weighted comparison. Neither quantity is a plan for "
            "current laboratory operations, a confidence interval, or a ranking."
        ),
    }


if __name__ == "__main__":
    try:
        loaded = load_records(sys.argv[1])
        print(json.dumps(public_summary(robustness_summary(loaded)), indent=2))
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(str(exc))
