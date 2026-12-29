"""Verify proposed verbatim evidence spans against a UTF-8 source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


class EvidenceMismatch(ValueError):
    """The proposed quote does not appear verbatim in the source."""


def unique_fields(pairs):
    """Reject duplicate keys when decoding JSON objects."""
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON fields")
    return fields


def source_sha256(text):
    """Return the UTF-8 SHA-256 hex digest of a source text."""
    return sha256(text.encode("utf-8")).hexdigest()


def _find_all_starts(source, quote):
    starts = []
    pos = 0
    while True:
        idx = source.find(quote, pos)
        if idx == -1:
            break
        starts.append(idx)
        pos = idx + 1
    return starts


def verify_extraction(reply, source, expected_sha256):
    """Return Python character offsets for a literal extraction, or an abstention record."""
    if source_sha256(source) != expected_sha256:
        raise ValueError("source checksum mismatch")
    try:
        result = json.loads(reply, object_pairs_hook=unique_fields)
    except (TypeError, ValueError) as error:
        raise ValueError("extraction must be JSON with unique fields") from error
    if (
        not isinstance(result, dict)
        or result.keys() != {"decision", "quote"}
        or not isinstance(result["quote"], str)
    ):
        raise ValueError("extraction must contain only decision and quote")
    decision, quote = result["decision"], result["quote"]
    if decision == "abstain" and quote == "":
        return {
            "decision": "abstain",
            "source_sha256": expected_sha256,
            "span": None,
            "occurrence_count": 0,
            "ambiguous": False,
            "all_starts": [],
        }
    if decision != "extract" or not quote.strip():
        raise ValueError("expect extract with nonempty quote or abstain with empty quote")
    starts = _find_all_starts(source, quote)
    if not starts:
        raise EvidenceMismatch("quote is not a literal contiguous source span")
    start = starts[0]
    return {
        "decision": "extract",
        "source_sha256": expected_sha256,
        "span": {"start": start, "end": start + len(quote), "text": quote},
        "occurrence_count": len(starts),
        "ambiguous": len(starts) > 1,
        "all_starts": starts,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Path to the UTF-8 source text.")
    parser.add_argument("extraction", type=Path, help="Path to the extraction JSON file.")
    parser.add_argument("--expected-sha256", help="Expected SHA-256 hex digest of source.")
    args = parser.parse_args(argv)
    # Read raw bytes so CRLF line endings are preserved consistently with sha256sum.
    source = args.source.read_bytes().decode("utf-8")
    pinned = args.expected_sha256 is not None
    expected = args.expected_sha256 if pinned else source_sha256(source)
    reply = args.extraction.read_bytes().decode("utf-8")
    record = verify_extraction(reply, source, expected)
    record["checksum_pinned"] = pinned
    json.dump(record, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
