from io import BytesIO
from pathlib import Path
import unittest
from zipfile import ZipFile

from studies.ruhr.source import DIGEST, extract, read_geographies


IDS = ("05112000", "05113000")


def workbook(rows_by_sheet, strings):
    """Build a tiny workbook containing only the cells this audit reads."""
    shared = "".join(f"<si><t>{text}</t></si>" for text in strings)
    sheets = []
    overrides = []
    relations = []
    for index, (name, sheet_rows) in enumerate(rows_by_sheet.items(), start=1):
        cells = []
        for row_number, columns in sheet_rows.items():
            for column, value in columns.items():
                ref = f"{column}{row_number}"
                if isinstance(value, int):
                    cells.append(f'<c r="{ref}"><v>{value}</v></c>')
                else:
                    cells.append(f'<c r="{ref}" t="s"><v>{strings.index(value)}</v></c>')
        body = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f"<sheetData><row>{''.join(cells)}</row></sheetData></worksheet>"
        )
        sheets.append((f"xl/worksheets/sheet{index}.xml", body))
        overrides.append(
            f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
        relations.append(
            f'<Relationship Id="rId{index}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{index}.xml"/>'
        )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
        + "".join(
            f'<sheet name="{name}" sheetId="{index}" r:id="rId{index}"/>'
            for index, (name, _) in enumerate(rows_by_sheet.items(), start=1)
        )
        + "</sheets></workbook>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(relations)
        + "</Relationships>"
    )
    shared_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"{shared}</sst>"
    )
    buffer = BytesIO()
    with ZipFile(buffer, "w") as book:
        book.writestr("[Content_Types].xml", "<Types></Types>")
        book.writestr("xl/workbook.xml", workbook_xml)
        book.writestr("xl/_rels/workbook.xml.rels", rels)
        book.writestr("xl/sharedStrings.xml", shared_xml)
        for name, body in sheets:
            book.writestr(name, body)
    return buffer.getvalue()


class WorkbookReader(unittest.TestCase):
    def setUp(self):
        self.strings = ["05112000", "Krfr. Stadt Duisburg", "05113000", "Essen", "05999999", "Elsewhere"]
        self.rows = {
            "2024_AS_Abgänge_i": {
                19: {"C": "05112000", "D": "Krfr. Stadt Duisburg", "E": 4790, "F": 210},
                20: {"C": "05113000", "D": "Essen", "E": 5625, "F": 205},
                30: {"C": "05999999", "D": "Elsewhere", "E": 10, "F": 5},
            },
            "2025_AS_Abgänge_i": {
                19: {"C": "05112000", "D": "Krfr. Stadt Duisburg", "E": 4535, "F": 245},
                20: {"C": "05113000", "D": "Essen", "E": 5590, "F": 250},
            },
        }

    def write(self, folder, rows=None):
        path = Path(folder) / "sample.xlsx"
        path.write_bytes(workbook(rows or self.rows, self.strings))
        return path

    def test_selected_rows_prefix_and_ignored_area(self):
        with self._temp() as folder:
            rows = read_geographies(self.write(folder), IDS)
        self.assertEqual(rows[0]["name"], "Duisburg")
        self.assertEqual(rows[0]["row"], 19)
        self.assertEqual(rows[0]["2024"], {"total": 4790, "count": 210})
        self.assertEqual(rows[1]["name"], "Essen")
        self.assertEqual([row["id"] for row in rows], ["05112000", "05113000"])

    def test_changed_row_or_missing_sheet_fails(self):
        shifted = {
            key: dict(value) for key, value in self.rows.items()
        }
        shifted["2025_AS_Abgänge_i"] = dict(shifted["2025_AS_Abgänge_i"])
        shifted["2025_AS_Abgänge_i"][21] = shifted["2025_AS_Abgänge_i"].pop(20)
        with self._temp() as folder:
            with self.assertRaisesRegex(ValueError, "Ambiguous geography"):
                read_geographies(self.write(folder, shifted), IDS)
        del shifted["2025_AS_Abgänge_i"]
        with self._temp() as folder:
            with self.assertRaisesRegex(ValueError, "missing a departure sheet"):
                read_geographies(self.write(folder, shifted), IDS)

    def test_extract_requires_the_pinned_edition(self):
        with self._temp() as folder:
            with self.assertRaisesRegex(ValueError, "workbook edition"):
                extract(self.write(folder))
        self.assertEqual(DIGEST, "188c8cafc07d86023ed0a3962768b5be8a2bcfe179e00dcc2d49b188014dbbf0")

    def _temp(self):
        import tempfile
        return tempfile.TemporaryDirectory()


if __name__ == "__main__":
    unittest.main()
