import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import evidence


# Own calculation excerpt adapted from IT.NRW data (Statistisches Landesamt, Düsseldorf, 2026,
# dl-de/by-2-0, https://www.it.nrw/system/files/media/document/file/124_26.xlsx).
RUHR_SOURCE = (
    "Im Ruhrgebiet stieg der geschätzte Anteil der Schulabgänge mit einem Abgangszeugnis "
    "ohne Abschluss von 4,35 % im Jahr 2024 auf 4,88 % im Jahr 2025. Auch wenn man jeweils "
    "eine der 15 Gebietskörperschaften weglässt, bleibt ein Anstieg von 0,42 bis 0,64 Prozentpunkten. "
    "Die Berechnung beruht auf gerundeten Fallzahlen der allgemeinbildenden Schulen ohne Weiterbildungskollegs."
)


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.digest = evidence.source_sha256(RUHR_SOURCE)

    def test_exact_extraction_on_public_excerpt(self):
        quote = "4,35 % im Jahr 2024 auf 4,88 % im Jahr 2025"
        reply = json.dumps({"decision": "extract", "quote": quote}, ensure_ascii=False)
        record = evidence.verify_extraction(reply, RUHR_SOURCE, self.digest)
        self.assertEqual(record["decision"], "extract")
        self.assertEqual(record["occurrence_count"], 1)
        self.assertFalse(record["ambiguous"])
        start = record["span"]["start"]
        end = record["span"]["end"]
        self.assertEqual(RUHR_SOURCE[start:end], quote)

    def test_abstention(self):
        reply = json.dumps({"decision": "abstain", "quote": ""})
        record = evidence.verify_extraction(reply, RUHR_SOURCE, self.digest)
        self.assertEqual(record["decision"], "abstain")
        self.assertIsNone(record["span"])
        self.assertEqual(record["occurrence_count"], 0)
        self.assertFalse(record["ambiguous"])
        self.assertEqual(record["all_starts"], [])

    def test_ambiguous_repeated_quote(self):
        repeated = "Alpha beta. Alpha beta."
        reply = json.dumps({"decision": "extract", "quote": "Alpha beta"})
        record = evidence.verify_extraction(reply, repeated, evidence.source_sha256(repeated))
        self.assertEqual(record["occurrence_count"], 2)
        self.assertTrue(record["ambiguous"])
        self.assertEqual(record["all_starts"], [0, 12])

    def test_rejects_mismatch_duplicates_and_bad_checksum(self):
        bad_quote = json.dumps({"decision": "extract", "quote": "4,35% im Jahr 2024"})
        with self.assertRaises(evidence.EvidenceMismatch):
            evidence.verify_extraction(bad_quote, RUHR_SOURCE, self.digest)
        with self.assertRaisesRegex(ValueError, "checksum"):
            evidence.verify_extraction(json.dumps({"decision": "abstain", "quote": ""}), RUHR_SOURCE, "0" * 64)
        with self.assertRaisesRegex(ValueError, "unique"):
            evidence.verify_extraction('{"decision": "abstain", "decision": "abstain", "quote": ""}', RUHR_SOURCE, self.digest)
        with self.assertRaisesRegex(ValueError, "only decision and quote"):
            evidence.verify_extraction(json.dumps({"decision": "abstain", "quote": "", "extra": 1}), RUHR_SOURCE, self.digest)

    def test_cli_round_trip_and_crlf_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source.txt"
            ext = root / "extraction.json"
            crlf_text = "Line one\r\n0,42 bis 0,64 Prozentpunkten\r\n"
            src.write_bytes(crlf_text.encode("utf-8"))
            expected = evidence.source_sha256(crlf_text)
            ext.write_text(
                json.dumps({"decision": "extract", "quote": "0,42 bis 0,64 Prozentpunkten"}, ensure_ascii=False),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, evidence.__file__, str(src), str(ext), "--expected-sha256", expected],
                capture_output=True,
                text=True,
                check=True,
            )
            parsed = json.loads(proc.stdout)
            self.assertTrue(parsed["checksum_pinned"])
            self.assertEqual(parsed["span"]["start"], 10)
            self.assertEqual(parsed["source_sha256"], expected)

            unpinned = subprocess.run(
                [sys.executable, evidence.__file__, str(src), str(ext)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertFalse(json.loads(unpinned.stdout)["checksum_pinned"])
