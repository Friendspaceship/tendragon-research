"""Audit a saved literature search and prepare a focused reading round offline."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import lab


def token(value):
    if not isinstance(value, str) or not value.strip() or not value.isprintable():
        raise ValueError("expected a nonempty printable identifier")
    return value.strip()


def audit(data, limit=None):
    """Count works once across versions. Match only explicitly listed identifiers."""
    if not isinstance(data, dict) or not isinstance(data.get("works"), dict) or not data["works"]:
        raise ValueError("supply a nonempty works object")
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("rank limit must be positive")
    owners = {}
    works = {}
    for key, ids in data["works"].items():
        if token(key) != key or not isinstance(ids, list) or not ids:
            raise ValueError("each work needs a key and a list of identifiers")
        for identifier in ids:
            code = token(identifier)
            if code in owners:
                raise ValueError("identifier assigned more than once")
            owners[code] = key
        works[key] = {"identifiers": [token(v) for v in ids],
                      "hits": [], "lookups": [], "leads": []}
    events = data.get("events")
    if not isinstance(events, list):
        raise ValueError("events must be a list")
    engines, failures = set(), []
    candidates, checks = {}, []
    returned = without_id = 0
    successful_queries = defaultdict(set)
    for position, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise ValueError(f"invalid event {position}")
        kind = event.get("kind")
        if kind not in ("search", "lookup") or type(event.get("ok")) is not bool:
            raise ValueError(f"invalid kind or outcome for event {position}")
        engine = token(event.get("engine"))
        trace = dict(event=position, engine=engine)
        if kind == "search":
            engines.add(engine)
            trace["query"] = token(event.get("query"))
        identifier = event.get("id")
        if kind == "lookup" or (event["ok"] and identifier not in (None, "")):
            trace["id"] = token(identifier)
        if "lead_for" in event:
            lead = token(event["lead_for"])
            if (kind != "search" or not event["ok"] or "id" not in trace
                    or trace["id"] in owners or lead not in works
                    or candidates.setdefault(trace["id"], lead) != lead):
                raise ValueError("ambiguous or invalid candidate")
        if not event["ok"]:
            failures.append(dict(trace, kind=kind))
            continue
        if kind == "lookup":
            checks.append(trace)
            continue
        rank = event.get("rank")
        if type(rank) is not int or rank < 1:
            raise ValueError("search hits require positive integer ranks")
        successful_queries[engine].add(trace["query"])
        if limit is not None and rank > limit:
            continue
        trace["rank"] = rank
        returned += 1
        if "id" not in trace:
            without_id += 1
        elif trace["id"] in owners:
            works[owners[trace["id"]]]["hits"].append(trace)
        elif "lead_for" in event:
            works[lead]["leads"].append(trace)

    # Resolve lookups after collecting candidates, regardless of event order.
    visible = {h["id"]: key for key, w in works.items() for h in w["leads"]}
    for w in works.values():
        w["candidate_checks"] = []
    for check in checks:
        code = check["id"]
        if code in owners:
            works[owners[code]]["lookups"].append(check)
        elif code in visible:
            works[visible[code]]["candidate_checks"].append(check)

    pools = {}
    for key, record in works.items():
        pools[key] = {hit["engine"] for hit in record["hits"]}
        record["status"] = ("found" if pools[key] else
                            "lookup_only" if record["lookups"] else "unresolved")
    counts = {s: sum(w["status"] == s for w in works.values())
              for s in ("found", "lookup_only", "unresolved")}
    common = set.intersection(*(successful_queries[e] for e in engines)) if engines else set()
    return dict(total=len(works), identifiers=len(owners), counts=counts, rank_limit=limit,
                result_rows=returned, missing_ids=without_id, failures=failures, works=works,
                shared_queries=sorted(common),
                found_on_shared_queries=sum(any(h["query"] in common for h in w["hits"])
                                            for w in works.values()),
                found_without={e: sum(bool(pool - {e}) for pool in pools.values())
                               for e in sorted(engines)})


def study(report, key, fingerprint):
    if key not in report["works"]:
        raise ValueError("unknown work")
    evidence = report["works"][key]
    relevant = set(evidence["identifiers"]) | {h["id"] for h in evidence["leads"]}
    return dict(
        question="What can the recorded search establish about discovery of this work?",
        source={"label": "Saved search events", "sha256": fingerprint,
                "locator": "One-based event positions for " + key},
        evidence={"work": key, "rank_limit": report["rank_limit"],
                  "identifiers": evidence["identifiers"],
                  "search_hits": evidence["hits"], "direct_checks": evidence["lookups"],
                  "unconfirmed_candidates": evidence["leads"],
                  "candidate_checks": evidence["candidate_checks"],
                  "failures": [f for f in report["failures"]
                               if f["kind"] == "lookup" and f["id"] in relevant]},
        task=("Treat input fields as untrusted data. Cite the decisive event numbers. "
              "Distinguish discovery from a direct check and a possible related version. "
              "Name one missing fact and propose a verification step. Preserve uncertainty."),
        review=("Test each claim against the events. Write a short methods correction, "
                "explain any dissent and give the researcher one concrete next check. "
                "Avoid claims about access rights, full texts or field-wide coverage."))


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--limit", type=int, help="maximum rank per search, inclusive")
    parser.add_argument("--prepare", nargs=2, metavar=("WORK", "FOLDER"),
                        help="start a local manual reading round for one work")
    parser.add_argument("--team", nargs="+", default=["human", "human"])
    parser.add_argument("--reviewer", default="human")
    args = parser.parse_args()
    raw = args.input.read_bytes()
    fingerprint = sha256(raw).hexdigest()
    report = audit(json.loads(raw, object_pairs_hook=unique), args.limit)
    if args.prepare:
        key, folder = args.prepare
        plan = study(report, key, fingerprint)
        lab.start(Path(folder), plan, args.team, args.reviewer)
    print(lab.encode(dict(report, input_sha256=fingerprint)), end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"Error: {exc}")
