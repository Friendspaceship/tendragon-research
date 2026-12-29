"""From published school departure counts to a qualified regional finding."""
import hashlib
import json
from pathlib import Path

from .source import IDS, DIGEST

ROOT = Path(__file__).resolve().parent
URL = "https://www.it.nrw/system/files/media/document/file/124_26.xlsx"
CREDIT = ("© IT.NRW, Statistisches Landesamt, Düsseldorf, 2026. "
          "Data licence Germany – attribution – version 2.0 "
          "(https://www.govdata.de/dl-de/by-2-0). "
          "Modified extract and calculations by Agentic Research Lab.")
YEARS = ("2024", "2025")


def counts():
    raw = (ROOT / "counts.json").read_text(encoding="utf-8")
    if hashlib.sha256(raw.encode()).hexdigest() != "6c2101c957211c33a86b4d77a566bc589330e87b41964ac4ce34d59959a47e97":
        raise ValueError("Unrecognised extract. Check the original workbook.")
    return json.loads(raw)


def summarize(rows):
    if [r["id"] for r in rows] != IDS:
        raise ValueError("Expected the same 15 distinct areas in source order")
    for r in rows:
        for year in YEARS:
            c, n = r[year]["count"], r[year]["total"]
            if not (type(c) is int and type(n) is int and 0 <= c <= n and n > 0
                    and c % 5 == n % 5 == 0):
                raise ValueError("Invalid rounded counts")

    def estimate(omit):
        subset = [r for r in rows if r["id"] != omit]
        result = {}
        for year in YEARS:
            c = sum(r[year]["count"] for r in subset)
            n = sum(r[year]["total"] for r in subset)
            result[year] = dict(count=c, total=n, rate=100 * c / n)
        result["delta"] = result["2025"]["rate"] - result["2024"]["rate"]
        return result

    cases = [dict(name=r["name"], **estimate(r["id"])) for r in rows]
    return dict(all=estimate(None), omissions=cases)


def brief():
    rows = counts()
    results = summarize(rows)
    full = results["all"]
    changes = [r["delta"] for r in results["omissions"]]
    if min(changes) <= 0:
        raise ValueError("Revisit the proposed wording for the revised data")
    return {
        "question": "Did the regional increase depend on any one city or district?",
        "source": {"url": URL, "credit": CREDIT, "sha256": DIGEST,
                   "locator": "2024_AS_Abgänge_i and 2025_AS_Abgänge_i, C–F at the listed rows, notes 77–81 and 85"},
        "claim": "The share of school departures without a qualification rose in the Ruhr area.",
        "objection": "An increase in the pooled share might disappear when one large city or district is removed.",
        "assignment": ("Pool counts for each year. Remove one area at a time from both years. "
                       "Check the sign and range of changes. Explain what this can establish."),
        "evidence": {"areas": rows, "definition": (
            "School departures at general education schools excluding Weiterbildungskollegs. "
            "Count is Abgangszeugnis ohne Abschluss. Total is all departures. Counts are rounded "
            "to multiples of five. Compare school years ending in 2024 and 2025.")},
        "analysis": results,
        "draft": (f"Across 15 Ruhr cities and districts, the estimated share of school departures "
                  f"with an Abgangszeugnis ohne Abschluss rose from {full['2024']['rate']:.2f}% "
                  f"in 2024 to {full['2025']['rate']:.2f}% in 2025. Removing each area in turn "
                  f"left an increase of {min(changes):.2f} to {max(changes):.2f} percentage points. "
                  "These estimates use rounded counts from general education schools, excluding "
                  "Weiterbildungskollegs. The regional result does not imply an increase in every "
                  "area or explain why the share changed.")
    }
