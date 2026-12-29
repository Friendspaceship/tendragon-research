"""Turn an objection into an assignment and a reviewable editorial note."""
import argparse
from textwrap import wrap
from pathlib import Path
import sys

import lab
from studies.ruhr.analysis import brief


def validate(case):
    for key in ("claim", "objection", "question", "assignment", "draft"):
        if not isinstance(case.get(key), str) or not case[key].strip():
            raise ValueError(f"missing {key}")
    for key in ("source", "evidence", "analysis"):
        if not isinstance(case.get(key), dict) or not case[key]:
            raise ValueError(f"missing {key}")
    if not case["source"].get("locator") or not case["source"].get("sha256"):
        raise ValueError("identify source version and location")


def start(folder, case, team, reviewer, after=None):
    validate(case)
    if after:
        prior = lab.verify(after)
        if case["objection"] not in prior.get("review", {}).get("text", ""):
            raise ValueError("select an exact objection from the prior review")
    # Keep the draft in the local plan. lab.prompt selects only the role's fields.
    study = {
        "question": case["question"],
        "source": case["source"],
        "evidence": {"claim": case["claim"], "objection": case["objection"],
                     "material": case["evidence"]},
        "task": case["assignment"],
        "review": ("Check the claim and objection against the source, supplied analysis and "
                   "independent returns. Identify any discrepancy, state what remains open "
                   "and propose a replacement passage with a source locator. "
                   "Leave the decision to the author."),
        "local_draft": case["draft"],
    }
    return lab.start(folder, study, team, reviewer, case["analysis"],
                     after=after, change=case["assignment"] if after else None)


def block(text):
    # Markdown code block. A copied answer must not introduce links or images.
    return "\n".join("    " + line for line in text.splitlines())


def prose(text):
    return block("\n".join(line for part in text.splitlines()
                           for line in (wrap(part, width=88) or [""])))


def report(folder):
    state = lab.verify(folder)
    plan = state["plan"]
    study = plan["study"]
    if plan["protocol"] != 1 or "local_draft" not in study:
        raise ValueError("expected a follow-up plan")
    evidence = study["evidence"]
    parts = ["# Research note", "## Question", prose(study["question"]),
             "## Initial claim", prose(evidence["claim"]),
             "## Objection", prose(evidence["objection"]),
             "## Assignment", prose(study["task"]),
             "## Source", block(lab.encode(study["source"])),
             "## Working draft", prose(study["local_draft"])]
    if "review" in state:
        parts += ["## Reviewer’s proposal", prose(state["review"]["text"])]
    else:
        done = sum(k.startswith("answer-") for k in state)
        parts += ["## Review pending", f"{done} of {len(plan['contributors'])} contributions recorded."]
    parts.append("## Author decision")
    if "decision" in state:
        d = state["decision"]
        parts.append(prose(d["choice"] + " — " + d["reason"]))
    else:
        parts.append("Pending. The draft has not been approved.")
    parts += ["## Evidence and analysis", block(lab.encode(evidence["material"])),
              block(lab.encode(plan["check"])), "## Record references"]
    if plan["previous"]:
        parts.append("Prior review or decision · " + plan["previous"])
    parts.append("\n".join(f"- {key} · {value['sha256']}" for key, value in state.items()))
    return "\n\n".join(parts) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("ruhr", help="print the calculated case as JSON")
    create = sub.add_parser("start", help="prepare work locally without contacting providers")
    create.add_argument("folder", type=Path)
    create.add_argument("case", help="case JSON file or the built-in name ruhr")
    create.add_argument("--team", nargs="+", required=True)
    create.add_argument("--reviewer", required=True)
    create.add_argument("--after", type=Path, help="verified previous round containing the objection")
    export = sub.add_parser("report", help="print a local Markdown note including the source data")
    export.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.action == "ruhr":
        print(lab.encode(brief()), end="")
    elif args.action == "start":
        case = brief() if args.case == "ruhr" else lab.read(args.case)
        start(args.folder, case, args.team, args.reviewer, args.after)
        print("Prepared local plan. Inspect the contributor packet before running steps.")
    else:
        print(report(args.folder), end="")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"Error: {exc}")
