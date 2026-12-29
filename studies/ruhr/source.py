"""Optional source audit. Reads the pinned IT.NRW workbook from local disk.

The reader uses the standard-library zip and XML modules. It uses stored cell
values, which is the appropriate reading for this workbook because the count
columns contain numbers rather than formulas. A different edition fails the
SHA-256 check before any row is interpreted.
"""
import hashlib
import json
from pathlib import Path
import sys
from xml.etree import ElementTree as XML
from zipfile import ZipFile

DIGEST = "188c8cafc07d86023ed0a3962768b5be8a2bcfe179e00dcc2d49b188014dbbf0"
IDS = """05112000 05113000 05117000 05119000 05170000 05512000 05513000
05562000 05911000 05913000 05914000 05915000 05916000 05954000 05978000""".split()

_MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_SHEET_REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
_PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _column(ref):
    letters = []
    for character in ref:
        if not character.isalpha():
            break
        letters.append(character)
    return "".join(letters)


def _row_number(ref):
    digits = "".join(character for character in ref if character.isdigit())
    if not digits:
        raise ValueError("worksheet cell has no row")
    return int(digits)


def _shared_strings(book):
    try:
        root = XML.fromstring(book.read("xl/sharedStrings.xml"))
    except KeyError:
        return []
    strings = []
    for item in root.findall(f"{_MAIN}si"):
        strings.append("".join(node.text or "" for node in item.iter(f"{_MAIN}t")))
    return strings


def _cell_value(cell, strings):
    kind = cell.attrib.get("t")
    if kind == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(f"{_MAIN}t"))
    node = cell.find(f"{_MAIN}v")
    if node is None or node.text is None:
        return None
    text = node.text
    if kind == "s":
        return strings[int(text)]
    if kind == "str":
        return text
    if text.lstrip("-").isdigit():
        return int(text)
    return float(text)


def _sheet_paths(book):
    workbook = XML.fromstring(book.read("xl/workbook.xml"))
    relations = XML.fromstring(book.read("xl/_rels/workbook.xml.rels"))
    targets = {}
    for relation in relations.findall(f"{_PKG}Relationship"):
        target = relation.attrib["Target"]
        if target.startswith("/"):
            target = target[1:]
        elif not target.startswith("xl/"):
            target = "xl/" + target
        targets[relation.attrib["Id"]] = target
    paths = {}
    for sheet in workbook.findall(f"{_MAIN}sheets/{_MAIN}sheet"):
        name = sheet.attrib["name"]
        if name in paths:
            raise ValueError("duplicate worksheet name")
        paths[name] = targets[sheet.attrib[_SHEET_REL]]
    return paths


def _sheet_rows(book, path, strings):
    root = XML.fromstring(book.read(path))
    rows = {}
    for cell in root.iter(f"{_MAIN}c"):
        ref = cell.attrib.get("r")
        if not ref:
            continue
        column = _column(ref)
        if column not in {"C", "D", "E", "F"}:
            continue
        row_number = _row_number(ref)
        if not 15 <= row_number <= 74:
            continue
        rows.setdefault(row_number, {})[column] = _cell_value(cell, strings)
    return rows


def read_geographies(path, ids=None):
    """Return selected areas from a workbook, without checking its digest."""
    selected = tuple(IDS if ids is None else ids)
    with ZipFile(path) as book:
        strings = _shared_strings(book)
        sheets = _sheet_paths(book)
        records = {}
        for year in ("2024", "2025"):
            sheet_name = year + "_AS_Abgänge_i"
            if sheet_name not in sheets:
                raise ValueError("Workbook is missing a departure sheet")
            for row_number, columns in _sheet_rows(book, sheets[sheet_name], strings).items():
                code = columns.get("C")
                if code not in selected:
                    continue
                name = columns.get("D")
                total = columns.get("E")
                count = columns.get("F")
                if not isinstance(name, str) or type(total) is not int or type(count) is not int:
                    raise ValueError("Incomplete geography row")
                name = name.removeprefix("Krfr. Stadt ")
                entry = records.setdefault(code, {"id": code, "name": name, "row": row_number})
                if year in entry or (entry["name"], entry["row"]) != (name, row_number):
                    raise ValueError("Ambiguous geography or changed row")
                entry[year] = {"total": total, "count": count}
    missing = [
        code for code in selected
        if code not in records or "2024" not in records[code] or "2025" not in records[code]
    ]
    if missing:
        raise ValueError("Missing geography")
    return [records[code] for code in selected]


def extract(path):
    source = Path(path)
    if hashlib.sha256(source.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check workbook edition before using this source.")
    return read_geographies(source)


if __name__ == "__main__":
    actual = extract(Path(sys.argv[1]))
    expected = json.loads(Path(__file__).with_name("counts.json").read_text(encoding="utf-8"))
    if actual != expected:
        sys.exit("Extract differs from source")
    print("Verified workbook digest, 15 geographies and both school years.")
