"""Read a bounded CSV or single-sheet XLSX from stdin, never evaluate formulas."""
import csv
from datetime import date, timedelta
import io
import json
import re
import sys
from zipfile import ZipFile
from xml.etree import ElementTree as ET

FIELDS = "erpDocNo,date,docType,sku,quantity,unitEmission,amountNTD,counterparty".split(",")


def sheet(data):
    with ZipFile(io.BytesIO(data)) as archive:
        if len(archive.infolist()) > 200 or sum(f.file_size for f in archive.infolist()) > 12_000_000:
            raise ValueError("Excel 解壓縮後過大")
        sheets = [n for n in archive.namelist() if re.fullmatch(r"xl/worksheets/[^/]+\.xml", n)]
        if len(sheets) != 1:
            raise ValueError("請只保留一張工作表")

        def strings(node):
            return "".join(t.text or "" for t in node.findall(".//{*}t"))

        props = ET.fromstring(archive.read("xl/workbook.xml")).find("{*}workbookPr")
        mac = props is not None and props.get("date1904") in ("true", "1")
        epoch = date(1904, 1, 1) if mac else date(1899, 12, 30)
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            shared = [strings(si) for si in ET.fromstring(archive.read("xl/sharedStrings.xml"))]
        xml = ET.fromstring(archive.read(sheets[0]))
        for row in xml.findall("./{*}sheetData/{*}row"):
            values = [""] * len(FIELDS)
            for cell in row.findall("{*}c"):
                if cell.find("{*}f") is not None:
                    raise ValueError("請將公式貼成值再匯入")
                value = cell.findtext("{*}v", "")
                kind = cell.get("t")
                if kind == "inlineStr":
                    value = strings(cell)
                elif kind == "s":
                    value = shared[int(value)]
                if not value:
                    continue
                ref = cell.get("r", "")
                if not re.fullmatch(r"[A-H]\d+", ref):
                    raise ValueError("請使用範本 A 至 H 欄")
                if ref[0] == "B" and kind in (None, "n") and re.fullmatch(r"\d{5}(?:\.0+)?", value):
                    value = (epoch + timedelta(days=int(float(value)))).isoformat()
                values[ord(ref[0]) - 65] = value
            yield int(row.get("r")), values


def parse(data):
    if data.startswith(b"PK"):
        rows = sheet(data)
    else:
        rows = enumerate(csv.reader(io.StringIO(data.decode("utf-8-sig")), strict=True), 1)
    header = next(rows, (0, []))[1]
    if [v.lstrip("\ufeff").strip() for v in header] != FIELDS:
        raise ValueError("欄名或順序不符，請下載範本")
    result = []
    for number, values in rows:
        if not any(v.strip() for v in values):
            continue
        if len(values) != len(FIELDS):
            raise ValueError(f"第 {number} 列欄位數不符")
        item = dict(zip(FIELDS, (v.strip() for v in values)))
        item["row"] = number
        result.append(item)
        if len(result) > 500:
            raise ValueError("一次最多 500 筆")
    if not result:
        raise ValueError("缺少資料列")
    return result


if __name__ == "__main__":
    try:
        print(json.dumps({"rows": parse(sys.stdin.buffer.read())}))
    except (UnicodeError, IndexError, KeyError, ET.ParseError, csv.Error):
        print(json.dumps({"error": "請使用 UTF-8 CSV 或單張工作表 XLSX"}))
    except ValueError as exc:
        print(json.dumps({"error": str(exc)[:100]}))
