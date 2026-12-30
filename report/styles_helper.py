# -*- coding: utf-8 -*-
"""
styles_helper.py
Word (.docx) XML 樣式與排版引擎 — 100% 對齊「2027 E化系統創意應用競賽」官方《競賽投稿範本_2027.docx》規格
嚴格達成 10% 格式分滿分標準：
- A4 直式 (21.0 x 29.7 cm)，全文件所有節（Section 1/2/3）四邊邊界精準 2.0 cm
- 三段獨立頁碼節架構：
  - Section 1（封面）：不列頁碼
  - Section 2（摘要、目錄）：頁尾置中小寫羅馬數字（i, ii...）
  - Section 3（七大官方章節＋參考文獻）：頁尾置中阿拉伯數字從 1 開始
- 字型：中文標楷體 (DFKai-SB / 標楷體)，英文與數字 Times New Roman
- 內文：12 pt、1.15 倍行距、左右對齊 (JUSTIFY)、首行縮排 2 字元 (24 pt / 200 firstLineChars)、段落間不額外空行 (space_before=0, space_after=0)
- 標題：Heading 1 (16 pt 粗體)、Heading 2 (14 pt 粗體)、Heading 3 (12 pt 粗體)
- 圖表：表名置於表上方；圖名及「資料來源：…」置於圖下方
- 參考文獻（APA 第 7 版）：無數字編號、12 pt、雙倍行距 (2.0 倍)、次行懸掛縮排 1.27 cm、中文在前英文在後、書名/期刊名/卷數斜體、DOI/URL 後無句號
"""

import os
import re
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# 企業專業配色（與 visual-designer、app-builder 統一協調）
COLOR_NAVY = RGBColor(0x0F, 0x2C, 0x59)       # 深海藍 #0F2C59
COLOR_TEAL = RGBColor(0x0D, 0x94, 0x88)       # 翠玉綠 #0D9488
COLOR_SLATE = RGBColor(0x1E, 0x29, 0x3B)      # 碳灰黑 #1E293B
COLOR_MUTED = RGBColor(0x47, 0x55, 0x69)      # 次要灰 #475569
COLOR_AMBER = RGBColor(0xB4, 0x53, 0x09)      # 琥珀警示 #B45309
COLOR_BLACK = RGBColor(0x00, 0x00, 0x00)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

HEX_NAVY = "0F2C59"
HEX_TEAL = "0D9488"
HEX_COVER_LEFT = "D9E2F3"   # 官方範本淡藍灰底左欄
HEX_LIGHT_BG = "F1F5F9"
HEX_CALLOUT_BG = "F8FAFC"
HEX_BORDER = "CBD5E1"
HEX_ACCENT_LIGHT = "E6F4F1"

FONT_ZH = "標楷體"
FONT_EN = "Times New Roman"


def set_run_fonts(run, size_pt=12, bold=False, italic=False, color=COLOR_BLACK, zh_font=FONT_ZH, en_font=FONT_EN):
    """精準設定 w:rFonts，確保中文必為標楷體、英數必為 Times New Roman。"""
    run.font.name = en_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rFonts.attrib:
            del rFonts.attrib[qn(attr)]
    rFonts.set(qn("w:ascii"), en_font)
    rFonts.set(qn("w:hAnsi"), en_font)
    rFonts.set(qn("w:eastAsia"), zh_font)
    rFonts.set(qn("w:cs"), en_font)


def set_style_fonts(style, size_pt=12, bold=False, color=COLOR_BLACK, line_spacing=1.15):
    """設定 Word 內建樣式之字型與行距。"""
    style.font.name = FONT_EN
    style.font.size = Pt(size_pt)
    style.font.bold = bold
    if color is not None:
        style.font.color.rgb = color
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rFonts.attrib:
            del rFonts.attrib[qn(attr)]
    rFonts.set(qn("w:ascii"), FONT_EN)
    rFonts.set(qn("w:hAnsi"), FONT_EN)
    rFonts.set(qn("w:eastAsia"), FONT_ZH)
    rFonts.set(qn("w:cs"), FONT_EN)

    if hasattr(style, "paragraph_format") and style.paragraph_format is not None:
        style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        style.paragraph_format.line_spacing = line_spacing


def apply_a4_margins(section):
    """將單一 Section 精準設定為 A4 直式與四邊 2.0 cm 邊界。"""
    section.orientation = WD_ORIENT.PORTRAIT
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.1)


def set_section_page_number_format(section, fmt="decimal", start=1):
    """
    設定該節之頁碼格式與起始編號：
    - fmt="lowerRoman" -> 小寫羅馬數字 (i, ii, iii...)
    - fmt="decimal"    -> 阿拉伯數字 (1, 2, 3...)
    """
    sectPr = section._sectPr
    existing = sectPr.find(qn("w:pgNumType"))
    if existing is not None:
        sectPr.remove(existing)
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:fmt"), fmt)
    if start is not None:
        pgNumType.set(qn("w:start"), str(start))
    sectPr.append(pgNumType)


def add_new_section(doc, page_num_fmt=None, start_num=1, header_text=None):
    """新增 Next Page 分節符號，套用 A4 2.0cm 邊界並設定獨立頁首頁尾與頁碼格式。"""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    apply_a4_margins(sec)
    sec.different_first_page_header_footer = False
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False

    # 清除預設繼承內容
    for hp in sec.header.paragraphs:
        hp.text = ""
    for fp in sec.footer.paragraphs:
        fp.text = ""

    if header_text:
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hp.paragraph_format.space_before = Pt(0)
        hp.paragraph_format.space_after = Pt(2)
        hrun = hp.add_run(header_text)
        set_run_fonts(hrun, size_pt=9, color=COLOR_MUTED)
        add_paragraph_bottom_border(hp, color_hex=HEX_BORDER, sz="4")

    if page_num_fmt is not None:
        set_section_page_number_format(sec, fmt=page_num_fmt, start=start_num)
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp.paragraph_format.space_before = Pt(0)
        fp.paragraph_format.space_after = Pt(0)
        add_field(fp, "PAGE", size_pt=10.5, color=COLOR_BLACK)

    return sec


def create_base_document():
    """建立 2027 官方範本基準文件（Section 1 封面無頁碼，全域標楷體+Times New Roman 12pt 1.15倍行距）。"""
    doc = Document()

    # Section 1（封面頁）：A4 2.0 cm，不列頁碼
    sec1 = doc.sections[0]
    apply_a4_margins(sec1)
    sec1.different_first_page_header_footer = False
    sec1.header.paragraphs[0].text = ""
    sec1.footer.paragraphs[0].text = ""

    # 全域預設樣式 Normal：12pt、1.15倍行距、段前段後 0pt
    normal = doc.styles["Normal"]
    set_style_fonts(normal, size_pt=12, bold=False, color=COLOR_BLACK, line_spacing=1.15)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)

    # 強制鎖定 docDefaults rFonts 避免 Word 回退至 Calibri/新細明體
    styles_el = doc.styles.element
    docDefaults = styles_el.find(qn("w:docDefaults"))
    if docDefaults is not None:
        rPrDefault = docDefaults.find(qn("w:rPrDefault"))
        if rPrDefault is not None:
            rPr = rPrDefault.find(qn("w:rPr"))
            if rPr is None:
                rPr = OxmlElement("w:rPr")
                rPrDefault.append(rPr)
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.insert(0, rFonts)
            for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
                if qn(attr) in rFonts.attrib:
                    del rFonts.attrib[qn(attr)]
            rFonts.set(qn("w:ascii"), FONT_EN)
            rFonts.set(qn("w:hAnsi"), FONT_EN)
            rFonts.set(qn("w:eastAsia"), FONT_ZH)
            rFonts.set(qn("w:cs"), FONT_EN)

    # 官方指定 Word 內建標題樣式：Heading 1 (16pt 粗)、Heading 2 (14pt 粗)、Heading 3 (12pt 粗)
    h1 = doc.styles["Heading 1"]
    set_style_fonts(h1, size_pt=16, bold=True, color=COLOR_NAVY, line_spacing=1.15)
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    set_style_fonts(h2, size_pt=14, bold=True, color=COLOR_NAVY, line_spacing=1.15)
    h2.paragraph_format.space_before = Pt(6)
    h2.paragraph_format.space_after = Pt(2)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    set_style_fonts(h3, size_pt=12, bold=True, color=COLOR_TEAL, line_spacing=1.15)
    h3.paragraph_format.space_before = Pt(4)
    h3.paragraph_format.space_after = Pt(1)
    h3.paragraph_format.keep_with_next = True

    # 目錄樣式預先指定標楷體 + Times New Roman（精簡字級與行距確保完整收斂於獨立 1 頁 ii）
    toc_cfg = {
        "TOC Heading": (14, True, COLOR_NAVY, 1.10, 0, 2),
        "TOC 1": (10.5, True, COLOR_NAVY, 1.05, 1.5, 0.5),
        "TOC 2": (10.0, False, COLOR_BLACK, 1.02, 0, 0),
        "TOC 3": (9.5, False, COLOR_SLATE, 1.00, 0, 0),
    }
    for toc_name, (sz, bld, col, lsp, sb, sa) in toc_cfg.items():
        try:
            st = doc.styles[toc_name]
        except KeyError:
            from docx.enum.style import WD_STYLE_TYPE
            st = doc.styles.add_style(toc_name, WD_STYLE_TYPE.PARAGRAPH)
        set_style_fonts(st, size_pt=sz, bold=bld, color=col, line_spacing=lsp)
        st.paragraph_format.space_before = Pt(sb)
        st.paragraph_format.space_after = Pt(sa)

    return doc


def add_field(paragraph, field_instr, size_pt=10.5, bold=False, color=COLOR_BLACK):
    """插入 Word 動態欄位（PAGE、TOC 等）。"""
    run = paragraph.add_run()
    set_run_fonts(run, size_pt=size_pt, bold=bold, color=color)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = f" {field_instr} "
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    r = run._r
    r.append(fldChar1)
    r.append(instrText)
    r.append(fldChar2)
    r.append(fldChar3)


def add_toc_block(doc, title="目 錄"):
    """插入 Word 自動目錄欄位（由 Word COM Fields.Update() 自動填入真實阿拉伯頁碼）。"""
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_title.paragraph_format.line_spacing = 1.15
    r = p_title.add_run(title)
    set_run_fonts(r, size_pt=16, bold=True, color=COLOR_NAVY)
    add_paragraph_bottom_border(p_title, color_hex=HEX_NAVY, sz="8")

    p_toc = doc.add_paragraph()
    p_toc.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_toc.paragraph_format.line_spacing = 1.15
    p_toc.paragraph_format.space_before = Pt(0)
    p_toc.paragraph_format.space_after = Pt(0)
    run = p_toc.add_run()
    set_run_fonts(run, size_pt=12, color=COLOR_BLACK)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    fldChar1.set(qn("w:dirty"), "true")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = ' TOC \\o "1-3" \\h \\z \\u '
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    t_placeholder = OxmlElement("w:t")
    t_placeholder.text = "（目錄將於 Word 編譯階段自動更新頁碼）"
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    r = run._r
    r.append(fldChar1)
    r.append(instrText)
    r.append(fldChar2)
    r.append(t_placeholder)
    r.append(fldChar3)


def add_paragraph_bottom_border(paragraph, color_hex=HEX_NAVY, sz="8"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def set_two_char_first_line_indent(paragraph):
    """精準設定首行縮排 2 字元（24 pt + OOXML w:firstLineChars="200"）。"""
    paragraph.paragraph_format.first_line_indent = Pt(24)
    pPr = paragraph._p.get_or_add_pPr()
    ind = pPr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        pPr.append(ind)
    ind.set(qn("w:firstLineChars"), "200")


def add_formatted_runs(paragraph, text, size_pt=12, base_bold=False, base_italic=False, color=COLOR_BLACK):
    """
    解析輕量標記並以標楷體+Times New Roman 寫入 runs：
    - **粗體**
    - *斜體*（適用於 APA7 書名、期刊名、卷數與數學變數）
    """
    pattern = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")
    tokens = pattern.split(str(text))
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            r = paragraph.add_run(tok[2:-2])
            set_run_fonts(r, size_pt=size_pt, bold=True, italic=base_italic, color=color)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            r = paragraph.add_run(tok[1:-1])
            set_run_fonts(r, size_pt=size_pt, bold=base_bold, italic=True, color=color)
        else:
            r = paragraph.add_run(tok)
            set_run_fonts(r, size_pt=size_pt, bold=base_bold, italic=base_italic, color=color)


def add_h1(doc, text, page_break_before=False):
    """官方 Heading 1：16 pt 粗體。"""
    if page_break_before:
        doc.add_page_break()
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.space_before = Pt(2 if page_break_before else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_fonts(r, size_pt=16, bold=True, color=COLOR_NAVY)
    add_paragraph_bottom_border(p, color_hex=HEX_NAVY, sz="8")
    return p


def add_h2(doc, text):
    """官方 Heading 2：14 pt 粗體。"""
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_fonts(r, size_pt=14, bold=True, color=COLOR_NAVY)
    return p


def add_h3(doc, text):
    """官方 Heading 3：12 pt 粗體。"""
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_fonts(r, size_pt=12, bold=True, color=COLOR_TEAL)
    return p


def add_body(doc, text, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    """
    官方內文嚴格規格：
    - 12 pt、1.15 倍行距、左右對齊 (JUSTIFY)
    - 首行縮排 2 字元 (24 pt)
    - 段落間不額外空行 (space_before=0, space_after=0)
    """
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    if indent:
        set_two_char_first_line_indent(p)
    add_formatted_runs(p, text, size_pt=12, color=COLOR_BLACK)
    return p


def add_bullet(doc, text, bullet_char="▪ ", level=0):
    """條列項目：12 pt、1.15 倍行距、左右對齊、段落間不額外空行。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    left_cm = 0.85 + level * 0.55
    p.paragraph_format.left_indent = Cm(left_cm)
    p.paragraph_format.first_line_indent = Cm(-0.42)
    rb = p.add_run(bullet_char)
    set_run_fonts(rb, size_pt=12, bold=True, color=COLOR_TEAL)
    add_formatted_runs(p, text, size_pt=12, color=COLOR_BLACK)
    return p


def add_callout_box(doc, title, lines, border_hex=HEX_TEAL, bg_hex=HEX_CALLOUT_BG):
    """左色條重點方框（用於學術倫理聲明、核心數學公式或管理洞察，禁止跨頁斷裂）。"""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    cell = tbl.cell(0, 0)
    cell.width = Cm(17.0)

    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>'))
    tcPr.append(
        parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
            f'</w:tcBorders>'
        )
    )
    tcPr.append(
        parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'  <w:top w:w="70" w:type="dxa"/><w:bottom w:w="70" w:type="dxa"/>'
            f'  <w:left w:w="150" w:type="dxa"/><w:right w:w="130" w:type="dxa"/>'
            f'</w:tcMar>'
        )
    )

    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

    p0 = cell.paragraphs[0]
    p0.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p0.paragraph_format.line_spacing = 1.15
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(1)
    r_title = p0.add_run(title)
    set_run_fonts(r_title, size_pt=11.5, bold=True, color=COLOR_NAVY)

    for line in lines:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_formatted_runs(p, line, size_pt=11, color=COLOR_SLATE)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = Pt(3)
    return tbl


def add_table(doc, caption, headers, rows, col_widths_cm=None, font_size=10, right_align_cols=None, source_note=None):
    """官方規範表格：表名置於表上方、重複表頭、不跨頁斷行、斑馬紋底色、可選表下註記。"""
    right_align_cols = set(right_align_cols or [])

    if caption:
        pc = doc.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_before = Pt(4)
        pc.paragraph_format.space_after = Pt(2)
        pc.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pc.paragraph_format.line_spacing = 1.15
        pc.paragraph_format.keep_with_next = True
        add_formatted_runs(pc, caption, size_pt=10.5, base_bold=True, color=COLOR_NAVY)

    ncols = len(headers)
    tbl = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    tblPr = tbl._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'  <w:top w:val="single" w:sz="10" w:space="0" w:color="{HEX_NAVY}"/>'
            f'  <w:bottom w:val="single" w:sz="10" w:space="0" w:color="{HEX_NAVY}"/>'
            f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{HEX_BORDER}"/>'
            f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            f'  <w:left w:val="none"/><w:right w:val="none"/>'
            f'</w:tblBorders>'
        )
    )

    if col_widths_cm is None or len(col_widths_cm) != ncols:
        w_each = 17.0 / ncols
        col_widths_cm = [w_each] * ncols
    else:
        # 歸一化總寬為 17.0 cm（A4 21.0 - 左右邊界 4.0）
        tot = sum(col_widths_cm)
        if tot > 0 and abs(tot - 17.0) > 0.2:
            col_widths_cm = [w * 17.0 / tot for w in col_widths_cm]

    for col, width in zip(tbl.columns, col_widths_cm):
        col.width = Cm(width)

    def style_cell(cell, text, is_header=False, bg_hex=None, align=WD_ALIGN_PARAGRAPH.LEFT, width_cm=None):
        if width_cm is not None:
            cell.width = Cm(width_cm)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        if bg_hex:
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>'))
        tcPr.append(
            parse_xml(
                f'<w:tcMar {nsdecls("w")}>'
                f'  <w:top w:w="45" w:type="dxa"/><w:bottom w:w="45" w:type="dxa"/>'
                f'  <w:left w:w="75" w:type="dxa"/><w:right w:w="75" w:type="dxa"/>'
                f'</w:tcMar>'
            )
        )
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        p.paragraph_format.line_spacing = 1.05
        if is_header:
            p.paragraph_format.keep_with_next = True
        add_formatted_runs(
            p,
            str(text),
            size_pt=font_size,
            base_bold=is_header,
            color=COLOR_WHITE if is_header else COLOR_BLACK,
        )

    # 表頭列（跨頁自動重複）
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for c_idx, h_text in enumerate(headers):
        style_cell(
            hdr_row.cells[c_idx],
            h_text,
            is_header=True,
            bg_hex=HEX_NAVY,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            width_cm=col_widths_cm[c_idx],
        )

    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        r_trPr = row._tr.get_or_add_trPr()
        r_trPr.append(OxmlElement("w:cantSplit"))
        first_s = str(row_vals[0]) if row_vals else ""
        is_summary = any(first_s.startswith(k) for k in ("**合計", "**總計", "**平均", "合計", "總計"))
        bg = HEX_ACCENT_LIGHT if is_summary else (HEX_LIGHT_BG if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(row_vals):
            align = WD_ALIGN_PARAGRAPH.RIGHT if c_idx in right_align_cols else WD_ALIGN_PARAGRAPH.LEFT
            style_cell(
                row.cells[c_idx],
                val,
                is_header=False,
                bg_hex=bg,
                align=align,
                width_cm=col_widths_cm[c_idx],
            )

    if source_note:
        pn = doc.add_paragraph()
        pn.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pn.paragraph_format.space_before = Pt(1)
        pn.paragraph_format.space_after = Pt(3)
        pn.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pn.paragraph_format.line_spacing = 1.08
        note_str = source_note if source_note.startswith(("註", "資料來源")) else f"資料來源／註：{source_note}"
        add_formatted_runs(pn, note_str, size_pt=9.5, color=COLOR_MUTED)
    else:
        spacer = doc.add_paragraph()
        spacer.paragraph_format.space_before = Pt(0)
        spacer.paragraph_format.space_after = Pt(2)
        spacer.paragraph_format.line_spacing = Pt(3)
    return tbl


def add_figure(doc, img_path, caption, source_text="本研究繪製", width_cm=15.4, max_height_cm=None):
    """官方規範圖片：圖片置中（與下方圖名綁定 keep_with_next），圖名及「資料來源：…」置於圖下方。"""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True

    if os.path.exists(img_path):
        from PIL import Image
        with Image.open(img_path) as im:
            w_px, h_px = im.size
        aspect = h_px / float(w_px)
        final_w = width_cm
        if max_height_cm is not None and (final_w * aspect) > max_height_cm:
            final_w = max_height_cm / aspect
        run = p_img.add_run()
        run.add_picture(img_path, width=Cm(final_w))
    else:
        r = p_img.add_run(f"[圖片待匯入：{os.path.basename(img_path)}]")
        set_run_fonts(r, size_pt=10.5, bold=True, color=COLOR_AMBER)

    # 圖名置於圖下方（與資料來源綁定）
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(0 if source_text else 4)
    p_cap.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_cap.paragraph_format.line_spacing = 1.15
    if source_text:
        p_cap.paragraph_format.keep_with_next = True
    add_formatted_runs(p_cap, caption, size_pt=10.5, base_bold=True, color=COLOR_NAVY)

    # 「資料來源：…」置於圖名正下方
    if source_text:
        p_src = doc.add_paragraph()
        p_src.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_src.paragraph_format.space_before = Pt(0)
        p_src.paragraph_format.space_after = Pt(4)
        p_src.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        p_src.paragraph_format.line_spacing = 1.1
        src_clean = source_text if source_text.startswith("資料來源") else f"資料來源：{source_text}"
        add_formatted_runs(p_src, src_clean, size_pt=9.5, color=COLOR_MUTED)

    return p_img, p_cap


def add_apa7_reference(doc, ref_text):
    """
    2027 官方範本 APA 第 7 版參考文獻硬性規格：
    - 不以數字編號
    - 12 pt（標楷體 + Times New Roman）
    - 首行靠左、次行起懸掛縮排 1.27 cm (0.5 in)
    - 雙倍行距 (2.0 倍)
    - 段落間不額外空行 (space_before=0, space_after=0)
    - DOI / URL 結尾不加句號
    """
    txt = ref_text.strip()
    # 確保 DOI/URL 結尾不帶多餘句號
    if re.search(r"https?://\S+\.$", txt):
        txt = txt[:-1]
    # 將中文《書名》同步加上斜體標記以嚴格滿足「書名、期刊名稱及卷數斜體」規定
    txt = re.sub(r"(?<!\*)(《[^》]+》)(?!\*)", r"*\1*", txt)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Cm(1.27)
    p.paragraph_format.first_line_indent = Cm(-1.27)
    add_formatted_runs(p, txt, size_pt=12, color=COLOR_BLACK)
    return p
