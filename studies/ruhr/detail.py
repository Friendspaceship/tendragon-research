"""Additional descriptive analyses of the retained IT.NRW extract.

All shares use pooled numerators and denominators. Rounding sensitivity is a
conditional arithmetic bound (nearest five), not a confidence interval.
"""
from fractions import Fraction
import json

from .analysis import counts, summarize


def rate_bounds(rows, year):
    c = sum(r[year]["count"] for r in rows)
    n = sum(r[year]["total"] for r in rows)
    # Each integer cell could differ by at most two under nearest-five rounding.
    # Independent extremes give a conservative envelope, not exact joint feasibility.
    e = 2 * len(rows)
    low_count = sum(max(0, r[year]["count"] - 2) for r in rows)
    low_total = sum(max(1, r[year]["total"] - 2) for r in rows)
    return Fraction(low_count, n + e), min(Fraction(1), Fraction(c + e, low_total))


def analyze(rows):
    base = summarize(rows)  # same validated geographies and count definitions
    t0 = base["all"]["2024"]["total"]
    t1 = base["all"]["2025"]["total"]
    c0 = base["all"]["2024"]["count"]
    c1 = base["all"]["2025"]["count"]
    delta = Fraction(c1, t1) - Fraction(c0, t0)
    within = Fraction(0)
    composition = Fraction(0)
    results = []
    for row in rows:
        a, b = row["2024"], row["2025"]
        p0, p1 = Fraction(a["count"], a["total"]), Fraction(b["count"], b["total"])
        w0, w1 = Fraction(a["total"], t0), Fraction(b["total"], t1)
        w_effect = (w0 + w1) / 2 * (p1 - p0)
        c_effect = (p0 + p1) / 2 * (w1 - w0)
        within += w_effect
        composition += c_effect
        rest = [r for r in rows if r["id"] != row["id"]]
        lo0, hi0 = rate_bounds(rest, "2024")
        lo1, hi1 = rate_bounds(rest, "2025")
        results.append({
            "name": row["name"], "id": row["id"],
            "2024_count": a["count"], "2024_total": a["total"], "2024_pct": float(100*p0),
            "2025_count": b["count"], "2025_total": b["total"], "2025_pct": float(100*p1),
            "delta_pp": float(100*(p1-p0)),
            "count_change": b["count"]-a["count"],
            "within_rate_pp": float(100*w_effect),
            "weight_shift_pp": float(100*c_effect),
            "omit_delta_pp": next(r["delta"] for r in base["omissions"] if r["name"]==row["name"]),
            "omit_rounding_low_pp": float(100*(lo1-hi0)),
            "omit_rounding_high_pp": float(100*(hi1-lo0)),
        })
    assert within + composition == delta
    lo0, hi0 = rate_bounds(rows, "2024")
    lo1, hi1 = rate_bounds(rows, "2025")
    return {
        "source": "IT.NRW, workbook 124_26.xlsx; selected rounded counts",
        "year_2024": base["all"]["2024"], "year_2025": base["all"]["2025"],
        "delta_pp": float(100*delta),
        "within_rate_pp": float(100*within), "weight_shift_pp": float(100*composition),
        "rounding_assumption": "nearest multiple of 5; independently vary each integer count by up to 2",
        "rounding_low_pp": float(100*(lo1-hi0)), "rounding_high_pp": float(100*(hi1-lo0)),
        "area_count": len(rows),
        "increases": sum(r["delta_pp"]>0 for r in results),
        "decreases": sum(r["delta_pp"]<0 for r in results),
        "unchanged": sum(r["delta_pp"]==0 for r in results),
        "areas": results,
    }


if __name__ == "__main__":
    print(json.dumps(analyze(counts()), indent=2, ensure_ascii=False))
