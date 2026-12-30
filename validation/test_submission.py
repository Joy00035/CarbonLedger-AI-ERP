"""Tests for the public draft and the local cover workflow."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from docx import Document
from report import build_docx
from validation.verify_math_and_compliance import compare_submission_text, find_deliverable


class SubmissionTests(unittest.TestCase):
    def test_private_cover_requires_all_fields_and_three_to_six_people(self):
        with tempfile.TemporaryDirectory() as folder:
            config = Path(folder) / "team.json"
            for count in [2, 3, 6, 7]:
                members = [f"測試成員{i}" for i in range(count)]
                data = dict(school_dept="測試系所", advisor="測試教師", members=members)
                config.write_text(json.dumps(data), encoding="utf8")
                if count in (2, 7):
                    with self.assertRaises(ValueError):
                        build_docx.load_team(config)
                    continue
                team = build_docx.load_team(config)
                doc = build_docx.sh.create_base_document()
                build_docx.render_cover_page(doc, team)
                rows = {r.cells[0].text: r.cells[1].text for r in doc.tables[-1].rows}
                self.assertEqual(rows["團隊成員"], "、".join(members))
                self.assertEqual(rows["學校系所"], data["school_dept"])
                self.assertEqual(rows["指導教師"], data["advisor"])
            with self.assertRaises(ValueError):
                build_docx.load_team(Path(build_docx.REPORT_DIR) / "team.example.json")

    def test_integrated_report_has_current_screenshots_and_consistent_captions(self):
        from validation.verify_math_and_compliance import EXPECTED_SCREENSHOTS, ASSETS_SCREENSHOTS
        word = find_deliverable("*.docx")
        doc = Document(word)
        with zipfile.ZipFile(word) as z:
            embedded = {z.read(n) for n in z.namelist() if n.startswith("word/media/")}
        self.assertEqual(embedded, {(ASSETS_SCREENSHOTS / n).read_bytes() for n in EXPECTED_SCREENSHOTS})
        for prefix in ["圖 ", "表 "]:
            captions = [p.text for p in doc.paragraphs if p.text.startswith(prefix)]
            self.assertEqual([int(c.split()[1]) for c in captions], list(range(1, 14)))
        self.assertEqual(len(doc.inline_shapes), 13)

    def test_save_does_not_expose_local_editor(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.docx"
            doc = Document()
            doc.core_properties.last_modified_by = "local account"
            doc.save(path)
            build_docx.clean_word_editor(path)
            self.assertEqual(Document(path).core_properties.last_modified_by, "碳鏈智造隊")

    def test_text_comparison_catches_changed_content_even_with_same_page_count(self):
        word = find_deliverable("*.docx")
        pdf = find_deliverable("*.pdf")
        self.assertTrue(compare_submission_text(word, pdf)["matches"])
        with tempfile.TemporaryDirectory() as folder:
            changed = Path(folder) / word.name
            with zipfile.ZipFile(word) as src, zipfile.ZipFile(changed, "w") as dst:
                for item in src.infolist():
                    content = src.read(item)
                    if item.filename == "word/document.xml":
                        content = content.replace(b"CarbonLedger", b"OtherProject", 1)
                    dst.writestr(item, content)
            self.assertFalse(compare_submission_text(changed, pdf)["matches"])


if __name__ == "__main__":
    unittest.main()
