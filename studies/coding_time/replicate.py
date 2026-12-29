"""Recompute the time comparisons from the pinned METR CSV, using only Python."""
import argparse
import csv
from hashlib import sha256
import io
import json
from math import expm1, fsum, log
from pathlib import Path
from statistics import fmean
import sys

REVISION = "7ff2d7670235f531dff77eff58355bd77392f396"
CSV_SHA = "1493fc46dc379b15d2c39273fa7a7ee98767ff0d90dea113f300d7338f165746"
SOURCE = ("https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/blob/"
          + REVISION + "/data_complete.csv")
RESULT = Path(__file__).parent / "results/estimates.json"


def compare(groups):
    """Return percent changes. Each arm contains (forecast, actual) pairs in minutes."""
    raw = [fmean(actual for _, actual in arm) for arm in groups]
    # In log(actual) ~ intercept + access + log(forecast), centering within
    # access groups removes both intercepts. Fit the common slope on residuals.
    centers = []
    deviations = []
    for arm in groups:
        points = [(log(x), log(y)) for x, y in arm]
        cx, cy = (fmean(column) for column in zip(*points))
        centers.append((cx, cy))
        deviations.extend((x - cx, y - cy) for x, y in points)
    ss = fsum(x * x for x, _ in deviations)
    if not ss:
        raise ValueError("no within-group variation in forecast")
    slope = fsum(x * y for x, y in deviations) / ss
    (x0, y0), (x1, y1) = centers
    coefficient = (y1 - y0) - slope * (x1 - x0)
    return {"adjusted_pct": round(100 * expm1(coefficient), 4),
            "raw_pct": round(100 * (raw[1] / raw[0] - 1), 4)}


def calculate(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != CSV_SHA:
        raise ValueError("unexpected CSV bytes, check the revision and line endings")
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
    groups = [[], []]
    for row in rows:
        arm = int(float(row["ai_treatment"]))
        post = row["post_review_implementation_time"]
        groups[arm].append((float(row["predicted_time_no_ai"]),
                            float(row["initial_implementation_time"]),
                            float(post) if post else None))
    observed = [fmean(p for _, _, p in group if p is not None) for group in groups]

    def estimate(fill):
        times = []
        for arm, group in enumerate(groups):
            times.append([(x, y if fill is None else y + (fill[arm] if p is None else p))
                          for x, y, p in group])
        return compare(times)

    return dict(url=SOURCE, csv_sha256=CSV_SHA,
                developers=len({row["dev_id"] for row in rows}),
                completed=len(rows), arms=["disallowed", "allowed"],
                counts=[len(group) for group in groups],
                missing_post_review=[sum(p is None for _, _, p in group) for group in groups],
                group_mean=estimate(observed), hour_allowed=estimate([0, 60]),
                hour_disallowed=estimate([60, 0]), initial_only=estimate(None))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    try:
        result = calculate(parser.parse_args().csv)
        print(json.dumps(result, indent=2))
        if result != json.loads(RESULT.read_text(encoding="utf-8")):
            sys.exit("Estimates differ from the archive")
        print("Matched the archived estimates.")
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
