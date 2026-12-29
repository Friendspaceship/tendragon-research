"""Prepare and compare exploratory readings of the same decision point."""
import argparse
import hashlib
import json
from pathlib import Path

from recovery import unique


QUESTIONS = (
    "What can you locate in the record? Cite the passage and note gaps.",
    "What purpose or meaning do you infer? What supports or challenges it?",
    "What else could the passage mean? What would distinguish the readings?",
    "What action was justified at that point? Where did its scope end?",
    "What remains open? What, if anything, requires the researcher's judgement?",
)


def worksheet(packet):
    data = packet.read_bytes()
    if not data.decode("utf-8").strip():
        raise ValueError("empty evidence packet")
    return {"packet_sha256": hashlib.sha256(data).hexdigest(),
            "reading": dict.fromkeys(QUESTIONS, "")}


def compare(packet, paths, later=None):
    template = worksheet(packet)
    if len(paths) < 2:
        raise ValueError("supply at least two readings")
    seen = set()
    readings = []
    for path in paths:
        identity = path.stat()
        key = identity.st_dev, identity.st_ino
        if key in seen:
            raise ValueError("repeated reading file")
        seen.add(key)
        data = path.read_bytes()
        note = json.loads(data, object_pairs_hook=unique)
        if (not isinstance(note, dict) or note.keys() != template.keys()
                or note["packet_sha256"] != template["packet_sha256"]):
            raise ValueError("worksheet does not match packet")
        answers = note["reading"]
        if (not isinstance(answers, dict) or answers.keys() != template["reading"].keys()
                or any(not isinstance(a, str) or not a.strip() for a in answers.values())):
            raise ValueError("complete the reading or explain what is unknown")
        readings.append((hashlib.sha256(data).hexdigest(), answers))
    result = {"packet_sha256": template["packet_sha256"],
              "reading_hashes_in_input_order": [h for h, _ in readings],
              "comparison": {q: [a[q] for _, a in readings] for q in QUESTIONS}}
    if later is not None:
        text = later.read_text(encoding="utf-8")
        if not text.strip():
            raise ValueError("empty later account")
        result["later_account"] = text
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("readings", nargs="*", type=Path)
    parser.add_argument("--later", type=Path)
    args = parser.parse_args()
    if args.later and not args.readings:
        parser.error("later accounts belong only in comparisons")
    result = compare(args.packet, args.readings, args.later) if args.readings else worksheet(args.packet)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
