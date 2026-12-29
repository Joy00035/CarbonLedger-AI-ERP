# -*- coding: utf-8 -*-
"""
build_docx.py
2027 E化系統創意應用競賽（CERPS）官方《競賽投稿範本_2027.docx》100% 規範出版管線

【官方硬性格式規格全數自動化達標】
1. Section 1（封面頁）：A4 直式、四邊 2.0 cm、不列頁碼；置中大標「競賽作品投稿書」＋作品名稱＋官方 4 列資訊表（團隊名稱、學校系所、指導教師、團隊成員，淡藍灰底左欄），零灰色提示字。
2. Section 2（摘要、目錄）：A4 直式、四邊 2.0 cm、頁尾置中「小寫羅馬數字」i, ii...
   - 摘 要（獨立 1 頁，280–350 字精煉摘要 ＋「關鍵字：」5 詞以頓號「、」分隔）
   - 目 錄（獨立 1 頁，Word 自動目錄欄位，經 Word COM 更新為真實頁碼）
3. Section 3（七大官方指定章節 ＋ 參考文獻）：A4 直式、四邊 2.0 cm、頁尾置中「阿拉伯數字」從 1 開始
   - 一、背景介紹
   - 二、問題描述（痛點、As-Is Process）
   - 三、解決方案（To-Be Process）［自動無縫銜接 part1 To-Be 流程與 part2 系統架構／ERD／核心演算法，絕不重複 H1］
   - 四、創意描述
   - 五、功能簡介［必含四個官方 Heading 2：（一）系統特色、（二）開發工具與技術、（三）使用對象、（四）使用環境］
   - 六、預期成果（成效）
   - 七、結語
   - 參考文獻（另起新頁、Heading 1、不編號、中文按筆畫在前／英文按字母在後、12 pt、雙倍行距 2.0、次行懸掛縮排 1.27 cm、書名/期刊名/卷數斜體、DOI/URL 後無句號、正文引用 100% 雙向一致）
4. 全文含封面、摘要、目錄、圖表、參考文獻嚴格 ≤ 30 頁（目標 26–29 頁），由本機 Microsoft Word COM 更新目錄與欄位後直接匯出 100% 同步之 .docx 與 .pdf！
"""

import argparse
from uuid import uuid4
import zipfile
from lxml import etree as ET
import json
import os
from pathlib import Path
import re
import sys
import time
import glob
import importlib

from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

REPORT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(REPORT_DIR)
if REPORT_DIR not in sys.path:
    sys.path.insert(0, REPORT_DIR)

import styles_helper as sh

ASSETS_DIAGRAMS = os.path.join(ROOT_DIR, "assets", "diagrams")
ASSETS_SCREENSHOTS = os.path.join(ROOT_DIR, "assets", "screenshots")
SPECS_DIR = os.path.join(ROOT_DIR, "specs")
DELIVERABLES_DIR = os.path.join(ROOT_DIR, "deliverables")

DOCX_OUT = os.path.join(DELIVERABLES_DIR, "碳鏈智造隊_CarbonLedger_AI-ERP.docx")
PDF_OUT = os.path.join(DELIVERABLES_DIR, "碳鏈智造隊_CarbonLedger_AI-ERP.pdf")

REQUIRED_H1_TITLES = [
    "一、背景介紹",
    "二、問題描述（痛點、As-Is Process）",
    "三、解決方案（To-Be Process）",
    "四、創意描述",
    "五、功能簡介",
    "六、預期成果（成效）",
    "七、結語",
    "參考文獻",
]

REQUIRED_CH5_H2_TITLES = [
    "（一）系統特色",
    "（二）開發工具與技術",
    "（三）使用對象",
    "（四）使用環境",
]


def resolve_image_path(img_ref):
    """將檔名或相對/絕對路徑解析為真實存在的圖片絕對路徑。"""
    if not img_ref:
        return ""
    if os.path.isabs(img_ref) and os.path.exists(img_ref):
        return img_ref
    base = os.path.basename(img_ref)
    for folder in (ASSETS_DIAGRAMS, ASSETS_SCREENSHOTS, ROOT_DIR):
        cand = os.path.join(folder, base)
        if os.path.exists(cand):
            return cand
        cand2 = os.path.join(folder, img_ref)
        if os.path.exists(cand2):
            return cand2
    stem = os.path.splitext(base)[0]
    for folder in (ASSETS_DIAGRAMS, ASSETS_SCREENSHOTS):
        matches = glob.glob(os.path.join(folder, f"{stem}*.*"))
        if matches:
            return matches[0]
    return os.path.join(ASSETS_DIAGRAMS, base)


def render_cover_page(doc, cover_data):
    """
    繪製 2027 官方《競賽投稿範本_2027.docx》封面頁（Section 1，不列頁碼）：
    - 置中大標：競賽作品投稿書
    - 作品名稱：CarbonLedger AI-ERP：以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台
    - 官方 4 列資訊表（淡藍灰底左欄）：團隊名稱、學校系所、指導教師、團隊成員
    """
    comp_name = cover_data.get("competition_name") or cover_data.get("competition") or "2027 E化系統創意應用競賽"
    title_zh = (
        cover_data.get("project_title_zh")
        or cover_data.get("title_full")
        or "CarbonLedger AI-ERP：以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台"
    )
    title_en = cover_data.get("project_title_en") or (
        "CarbonLedger AI-ERP: A Real-Time Green E-Business Decision Platform for Manufacturing "
        "Driven by Double-Entry Carbon Ledger and Multi-Agent AI"
    )
    team_name = cover_data.get("team_name") or "碳鏈智造隊"
    school_dept = cover_data.get("school_dept") or cover_data.get("affiliation") or "[請完整列出所有作者之學校與系所]"
    advisor = cover_data.get("advisor") or "[請填寫指導教師姓名]"
    members = cover_data.get("members") or "[請依序填寫所有作者姓名，組長列第一位]"
    date_str = cover_data.get("submission_date") or cover_data.get("date") or "中華民國 115 年 12 月"

    # 頂部競賽識別條
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner.autofit = False
    bcell = banner.cell(0, 0)
    bcell.width = Cm(17.0)
    tcPr = bcell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{sh.HEX_NAVY}"/>'))
    tcPr.append(
        parse_xml(
            f'<w:tcMar {nsdecls("w")}>'
            f'<w:top w:w="130" w:type="dxa"/><w:bottom w:w="130" w:type="dxa"/>'
            f'<w:left w:w="160" w:type="dxa"/><w:right w:w="160" w:type="dxa"/>'
            f'</w:tcMar>'
        )
    )
    bp = bcell.paragraphs[0]
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp.paragraph_format.space_before = Pt(0)
    bp.paragraph_format.space_after = Pt(0)
    r_comp = bp.add_run(comp_name)
    sh.set_run_fonts(r_comp, size_pt=16, bold=True, color=sh.COLOR_WHITE)

    # 主辦承辦贊助小字
    p_org = doc.add_paragraph()
    p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_org.paragraph_format.space_before = Pt(10)
    p_org.paragraph_format.space_after = Pt(28)
    p_org.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_org.paragraph_format.line_spacing = 1.2
    r_org = p_org.add_run(
        "指導單位：國家科學及技術委員會　主辦單位：逢甲大學\n"
        "承辦單位：中華企業資源規劃學會（CERPS）　贊助單位：財團法人資誠教育基金會"
    )
    sh.set_run_fonts(r_org, size_pt=10.5, color=sh.COLOR_MUTED)

    # 官方置中大標：競賽作品投稿書
    p_doc_type = doc.add_paragraph()
    p_doc_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_doc_type.paragraph_format.space_before = Pt(8)
    p_doc_type.paragraph_format.space_after = Pt(22)
    r_dt = p_doc_type.add_run("競賽作品投稿書")
    sh.set_run_fonts(r_dt, size_pt=26, bold=True, color=sh.COLOR_NAVY)

    # 作品名稱（中英文）
    p_t1 = doc.add_paragraph()
    p_t1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1.paragraph_format.space_before = Pt(4)
    p_t1.paragraph_format.space_after = Pt(10)
    p_t1.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_t1.paragraph_format.line_spacing = 1.3
    r_t1 = p_t1.add_run(title_zh)
    sh.set_run_fonts(r_t1, size_pt=18, bold=True, color=sh.COLOR_SLATE)

    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_en.paragraph_format.space_before = Pt(0)
    p_en.paragraph_format.space_after = Pt(26)
    p_en.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_en.paragraph_format.line_spacing = 1.15
    r_en = p_en.add_run(title_en)
    sh.set_run_fonts(r_en, size_pt=11, italic=True, color=sh.COLOR_MUTED)

    # 核心價值精簡橫幅卡片
    sh.add_callout_box(
        doc,
        "核心創新價值（Core Innovation）",
        [
            "交易級雙式碳帳本 × 多階 BOM 產品碳足跡 × 多代理人 AI 憑證解析 × 綠色 MRP 多目標最佳化",
            "以「會計級複式簿記」打通製造業 ERP 進銷存、工單製程與歐盟 CBAM／台灣碳費合規鏈，協助中小出口製造業即時掌握碳調整毛利並實現降碳降本雙贏。",
        ],
        border_hex=sh.HEX_TEAL,
        bg_hex=sh.HEX_CALLOUT_BG,
    )

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(26)
    p_sp.paragraph_format.space_after = Pt(10)

    # 官方 4 列資訊表（淡藍灰底左欄 #D9E2F3）
    meta_rows = [
        ["團隊名稱", team_name],
        ["學校系所", school_dept],
        ["指導教師", advisor],
        ["團隊成員", members],
    ]
    mtbl = doc.add_table(rows=4, cols=2)
    mtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    mtbl.autofit = False
    tblPr = mtbl._tbl.tblPr
    tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            f'<w:top w:val="single" w:sz="8" w:space="0" w:color="{sh.HEX_NAVY}"/>'
            f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="{sh.HEX_NAVY}"/>'
            f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{sh.HEX_BORDER}"/>'
            f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{sh.HEX_BORDER}"/>'
            f'<w:insideH w:val="single" w:sz="6" w:space="0" w:color="{sh.HEX_BORDER}"/>'
            f'<w:insideV w:val="single" w:sz="6" w:space="0" w:color="{sh.HEX_BORDER}"/>'
            f'</w:tblBorders>'
        )
    )
    widths = [4.0, 11.5]
    for r_idx, (k, v) in enumerate(meta_rows):
        row = mtbl.rows[r_idx]
        for c_idx, txt in enumerate((k, v)):
            cell = row.cells[c_idx]
            cell.width = Cm(widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            tcPr = cell._tc.get_or_add_tcPr()
            if c_idx == 0:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{sh.HEX_COVER_LEFT}"/>'))
            tcPr.append(
                parse_xml(
                    f'<w:tcMar {nsdecls("w")}>'
                    f'<w:top w:w="110" w:type="dxa"/><w:bottom w:w="110" w:type="dxa"/>'
                    f'<w:left w:w="140" w:type="dxa"/><w:right w:w="140" w:type="dxa"/>'
                    f'</w:tcMar>'
                )
            )
            cp = cell.paragraphs[0]
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
            cp.paragraph_format.space_before = Pt(0)
            cp.paragraph_format.space_after = Pt(0)
            cp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
            cp.paragraph_format.line_spacing = 1.15
            rr = cp.add_run(txt)
            sh.set_run_fonts(
                rr,
                size_pt=12,
                bold=(c_idx == 0),
                color=sh.COLOR_NAVY if c_idx == 0 else sh.COLOR_BLACK,
            )

    # 底部投稿日期
    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(46)
    p_date.paragraph_format.space_after = Pt(0)
    r_date = p_date.add_run(date_str)
    sh.set_run_fonts(r_date, size_pt=13, bold=True, color=sh.COLOR_NAVY)


def render_abstract_and_toc(doc, abstract_data):
    """
    繪製 Section 2（頁尾置中「小寫羅馬數字」i, ii...）：
    - Page i：摘 要（280–350 字，12 pt / 1.15 倍行距 / 左右對齊 / 首行縮排 2 字元 / 段落無空行）＋ 關鍵字（頓號分隔）
    - Page ii：目 錄（Word 自動目錄欄位）
    """
    # Section 2：小寫羅馬數字從 i 開始
    sh.add_new_section(doc, page_num_fmt="lowerRoman", start_num=1, header_text=None)

    # ---- Page i: 摘 要 ----
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_title.paragraph_format.line_spacing = 1.15
    r = p_title.add_run("摘 要")
    sh.set_run_fonts(r, size_pt=16, bold=True, color=sh.COLOR_NAVY)
    sh.add_paragraph_bottom_border(p_title, color_hex=sh.HEX_NAVY, sz="8")

    # 擷取摘要段落與關鍵字
    if isinstance(abstract_data, str):
        paragraphs = [p.strip() for p in abstract_data.split("\n\n") if p.strip()]
        keywords = ["雙式碳帳本", "綠色 ERP", "多代理人 AI", "歐盟碳邊境調整機制", "產品碳足跡"]
    elif isinstance(abstract_data, dict):
        body = abstract_data.get("paragraphs") or abstract_data.get("body") or abstract_data.get("text") or []
        if isinstance(body, str):
            paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        else:
            paragraphs = []
            for item in body:
                if isinstance(item, str):
                    paragraphs.append(item)
                elif isinstance(item, dict):
                    paragraphs.append(item.get("text") or item.get("content") or "")
        keywords = abstract_data.get("keywords") or ["雙式碳帳本", "綠色 ERP", "多代理人 AI", "歐盟碳邊境調整機制", "產品碳足跡"]
    else:
        paragraphs = []
        keywords = []

    abs_char_count = 0
    for para in paragraphs:
        if para:
            clean_txt = re.sub(r"\*+", "", para)
            abs_char_count += len(clean_txt)
            sh.add_body(doc, para, indent=True)

    # 關鍵字行（官方規定以頓號「、」分隔）
    if keywords:
        if isinstance(keywords, list):
            kw_str = "、".join([str(k).strip() for k in keywords])
        else:
            kw_str = re.sub(r"[,，;；]+", "、", str(keywords))
        p_kw = doc.add_paragraph()
        p_kw.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_kw.paragraph_format.space_before = Pt(12)
        p_kw.paragraph_format.space_after = Pt(0)
        p_kw.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        p_kw.paragraph_format.line_spacing = 1.15
        rk1 = p_kw.add_run("關鍵字：")
        sh.set_run_fonts(rk1, size_pt=12, bold=True, color=sh.COLOR_NAVY)
        rk2 = p_kw.add_run(kw_str)
        sh.set_run_fonts(rk2, size_pt=12, bold=False, color=sh.COLOR_BLACK)

    # ---- Page ii: 目 錄 ----
    doc.add_page_break()
    sh.add_toc_block(doc, title="目 錄")

    return abs_char_count


def render_blocks(doc, blocks, img_scale=1.0, page_break_on_h1=False, seen_h1_titles=None, default_max_h=8.2):
    """將結構化區塊清單渲染至 Word 文件（自動過濾跨模組重複的 Heading 1，如三、解決方案）。"""
    if seen_h1_titles is None:
        seen_h1_titles = set()
    figs = []
    tbls = []

    for blk in blocks:
        if isinstance(blk, str):
            sh.add_body(doc, blk)
            continue
        if not isinstance(blk, dict):
            continue

        btype = (blk.get("type") or "p").lower().strip()

        if btype == "h1":
            txt = (blk.get("text") or blk.get("title") or "").strip()
            norm = re.sub(r"\s+", "", txt).replace("(", "（").replace(")", "）")
            if norm in seen_h1_titles:
                # 若 part1 與 part2 皆含「三、解決方案（To-Be Process）」，跳過重複主標
                continue
            is_very_first = (len(seen_h1_titles) == 0)
            seen_h1_titles.add(norm)
            do_break = (not is_very_first) and page_break_on_h1
            sh.add_h1(doc, txt, page_break_before=do_break)

        elif btype == "h2":
            sh.add_h2(doc, (blk.get("text") or blk.get("title") or "").strip())

        elif btype == "h3":
            sh.add_h3(doc, (blk.get("text") or blk.get("title") or "").strip())

        elif btype in ("p", "paragraph", "text", "body"):
            txt = blk.get("text") or blk.get("content") or ""
            if txt.strip():
                indent = blk.get("indent", True)
                sh.add_body(doc, txt, indent=indent)

        elif btype in ("bullet", "li"):
            if blk.get("items") or blk.get("bullets"):
                items = blk.get("items") or blk.get("bullets") or []
                for it in items:
                    if isinstance(it, dict):
                        sh.add_bullet(doc, it.get("text") or it.get("content") or "", level=it.get("level", blk.get("level", 0)))
                    else:
                        sh.add_bullet(doc, str(it), level=blk.get("level", 0))
            else:
                txt = blk.get("text") or blk.get("content") or ""
                if txt.strip():
                    sh.add_bullet(doc, txt, level=blk.get("level", 0))

        elif btype in ("bullets", "list"):
            items = blk.get("items") or blk.get("bullets") or []
            for it in items:
                if isinstance(it, dict):
                    sh.add_bullet(doc, it.get("text") or it.get("content") or "", level=it.get("level", 0))
                else:
                    sh.add_bullet(doc, str(it))

        elif btype in ("callout", "box", "note", "ethics"):
            title = blk.get("title") or "重點說明"
            lines = blk.get("lines") or blk.get("items") or ([blk.get("text")] if blk.get("text") else [])
            sh.add_callout_box(
                doc,
                title,
                lines,
                border_hex=blk.get("border_hex", sh.HEX_TEAL),
                bg_hex=blk.get("bg_hex", sh.HEX_CALLOUT_BG),
            )

        elif btype in ("formula", "equation", "math"):
            title = blk.get("title") or blk.get("label") or (f"核心數學式（{blk['id']}）" if blk.get("id") else "核心數學模型")
            lines = []
            if blk.get("formula"):
                lines.append(f"**{blk['formula']}**")
            if blk.get("text"):
                lines.append(f"**{blk['text']}**")
            if blk.get("lines"):
                lines.extend(blk["lines"])
            if blk.get("variables"):
                lines.extend(blk["variables"])
            if blk.get("description"):
                lines.append(blk["description"])
            if blk.get("explanation"):
                lines.append(blk["explanation"])
            sh.add_callout_box(doc, title, lines, border_hex=sh.HEX_NAVY, bg_hex=sh.HEX_CALLOUT_BG)

        elif btype == "table":
            cap = blk.get("caption") or blk.get("title") or ""
            headers = blk.get("headers") or blk.get("columns") or []
            rows = blk.get("rows") or blk.get("data") or []
            widths = blk.get("col_widths_cm") or blk.get("col_widths")
            fsize = blk.get("font_size", 9.5 if len(headers) >= 6 else 10)
            right_cols = blk.get("right_align_cols")
            src_note = blk.get("source") or blk.get("note")
            if cap:
                tbls.append(cap)
            sh.add_table(
                doc,
                cap,
                headers,
                rows,
                col_widths_cm=widths,
                font_size=fsize,
                right_align_cols=right_cols,
                source_note=src_note,
            )

        elif btype in ("figure", "image", "img"):
            raw_path = blk.get("path") or blk.get("file") or blk.get("filename") or blk.get("src") or ""
            img_path = resolve_image_path(raw_path)
            cap = blk.get("caption") or blk.get("title") or ""
            # 決定圖下「資料來源：…」文字
            src_txt = blk.get("source") or blk.get("note")
            if not src_txt:
                fname = os.path.basename(img_path).lower()
                if fname.startswith("ss"):
                    src_txt = "本研究實作系統（CarbonLedger AI-ERP v1.0）實機操作畫面"
                else:
                    src_txt = "本研究整理與繪製"
            base_w = float(blk.get("width_cm", 15.0)) * img_scale
            base_max_h = float(blk.get("max_height_cm", default_max_h)) * img_scale
            if cap:
                figs.append(cap)
            sh.add_figure(doc, img_path, cap, source_text=src_txt, width_cm=base_w, max_height_cm=base_max_h)

        elif btype == "page_break":
            doc.add_page_break()

    return figs, tbls


def extract_ordered_chapter_blocks(sections_obj, preferred_keys):
    """彈性擷取 part1 / part2 匯出之章節區塊（支援 dict 與 list，相容 ch1..ch7 或 sec1..sec7 命名）。"""
    ordered = []
    if isinstance(sections_obj, list):
        ordered.append(sections_obj)
        return ordered
    if not isinstance(sections_obj, dict):
        return ordered

    used = set()
    for k in preferred_keys:
        if k in sections_obj and k not in used:
            val = sections_obj[k]
            blks = val.get("blocks", val) if isinstance(val, dict) else val
            if isinstance(blks, list) and blks:
                ordered.append(blks)
                used.add(k)

    # 補收未在 preferred_keys 中但屬於章節清單的其他鍵（排除 meta / cover / abstract）
    skip = {"meta", "cover", "abstract", "metrics", "order"}
    for k, val in sections_obj.items():
        if k in used or k.lower() in skip:
            continue
        blks = val.get("blocks", val) if isinstance(val, dict) else val
        if isinstance(blks, list) and blks and isinstance(blks[0], dict):
            ordered.append(blks)
            used.add(k)

    return ordered


def load_apa7_references():
    """精準解析 specs/references_apa7.md 中 C01–C08（中文按筆畫）與 E01–E15（英文按字母）APA7 條目。"""
    ref_path = os.path.join(SPECS_DIR, "references_apa7.md")
    if not os.path.exists(ref_path):
        return [], [], []

    with open(ref_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    zh_refs = []
    en_refs = []
    meta_list = []

    current_id = None
    current_title = ""
    expect_quote = False

    for line in lines:
        s = line.strip()
        m_hdr = re.match(r"^###\s*\[([CE]\d+)\]\s*(.+)$", s)
        if m_hdr:
            current_id = m_hdr.group(1)
            current_title = m_hdr.group(2).strip()
            expect_quote = False
            continue
        if "APA 7 參考文獻條目" in s:
            expect_quote = True
            continue
        if expect_quote and s.startswith(">"):
            entry = s.lstrip(">").strip()
            if entry:
                if current_id and current_id.startswith("C"):
                    zh_refs.append(entry)
                elif current_id and current_id.startswith("E"):
                    en_refs.append(entry)
                else:
                    if re.search(r"[\u4e00-\u9fff]", entry[:12]):
                        zh_refs.append(entry)
                    else:
                        en_refs.append(entry)
                meta_list.append({"id": current_id or "?", "header": current_title, "entry": entry})
            expect_quote = False

    return zh_refs, en_refs, meta_list


def audit_citations(doc, ref_meta_list):
    """檢查正文是否涵蓋所有文末參考文獻（達成 100% 雙向零孤立條目）。"""
    body_chunks = []
    for p in doc.paragraphs:
        if p.text.strip() == "參考文獻":
            break
        body_chunks.append(p.text)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                body_chunks.append(cell.text)
    full_body = "\n".join(body_chunks)

    key_patterns = {
        "C01": r"國家發展委員會.{0,8}2022",
        "C02": r"經濟部中小及新創企業署.{0,8}2024",
        "C03": r"經濟部能源署.{0,8}2025",
        "C04": r"經濟部能源署.{0,8}2026",
        "C05": r"(?:總統府|氣候變遷因應法).{0,10}2023",
        "C06": r"環境部.{0,12}2024a",
        "C07": r"環境部.{0,12}2024b",
        "C08": r"環境部.{0,12}2024c",
        "E01": r"Benjaafar.{0,20}2013",
        "E02": r"Bodendorf.{0,20}2022",
        "E03": r"Chofreh.{0,20}2020",
        "E04": r"European Union.{0,12}2023",
        "E05": r"European Union.{0,12}2025",
        "E06": r"Gautam.{0,20}2021",
        "E07": r"Huang.{0,20}2022",
        "E08": r"(?:ISO|International Organization for Standardization).{0,25}2018a",
        "E09": r"(?:ISO|International Organization for Standardization).{0,25}2018b",
        "E10": r"Kaplan.{0,25}2021",
        "E11": r"Rizki.{0,20}2022",
        "E12": r"Tirkolaee.{0,20}2020",
        "E13": r"Wang.{0,20}2024",
        "E14": r"(?:WBCSD|World Business Council).{0,25}2025",
        "E15": r"(?:WRI|World Resources Institute).{0,45}2011",
    }

    cited = []
    uncited = []
    for item in ref_meta_list:
        rid = item["id"]
        pat = key_patterns.get(rid)
        if pat and re.search(pat, full_body):
            cited.append(rid)
        else:
            uncited.append(f"{rid} ({item['header']})")
    return cited, uncited


def render_references_section(doc, zh_refs, en_refs):
    """
    2027 官方範本參考文獻：
    - 另起新頁，Heading 1「參考文獻」（16 pt 粗體），延續阿拉伯頁碼
    - 不以數字編號，中文文獻在前（按筆畫排序）、英文文獻在後（按字母排序）
    - 每筆 12 pt、雙倍行距（2.0）、次行起懸掛縮排 1.27 cm、DOI/URL 後不加句號
    """
    sh.add_h1(doc, "參考文獻", page_break_before=True)
    for ref in zh_refs:
        sh.add_apa7_reference(doc, ref)
    for ref in en_refs:
        sh.add_apa7_reference(doc, ref)


def set_clean_metadata(doc):
    cp = doc.core_properties
    cp.author = "碳鏈智造隊"
    cp.last_modified_by = "碳鏈智造隊"
    cp.title = "CarbonLedger AI-ERP：以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台"
    cp.subject = "2027 E化系統創意應用競賽投稿作品"
    cp.keywords = "雙式碳帳本、綠色 ERP、多代理人 AI、歐盟碳邊境調整機制、產品碳足跡"
    cp.comments = ""


def build_docx_file(img_scale=1.0, page_break_on_h1=False, max_img_h=8.0, filter_uncited_refs=True, output_docx=DOCX_OUT, team=None):
    """依 2027 官方範本三段分節架構組裝完整 Word 檔案。"""
    os.makedirs(os.path.dirname(output_docx), exist_ok=True)

    import part1_content
    import part2_content
    importlib.reload(part1_content)
    importlib.reload(part2_content)

    p1 = getattr(part1_content, "PART1_SECTIONS", {})
    p2 = getattr(part2_content, "PART2_SECTIONS", {})

    doc = sh.create_base_document()

    # Section 1：封面頁（不列頁碼）
    render_cover_page(doc, {**p1.get("cover", {}), **(team or {})})

    # Section 2：摘要與目錄（小寫羅馬數字 i, ii...）
    abs_chars = render_abstract_and_toc(doc, p1.get("abstract", {}))

    # Section 3：七大官方章節 ＋ 參考文獻（阿拉伯數字從 1 開始）
    sh.add_new_section(
        doc,
        page_num_fmt="decimal",
        start_num=1,
        header_text="2027 E化系統創意應用競賽 — CarbonLedger AI-ERP 競賽作品投稿書",
    )

    p1_groups = extract_ordered_chapter_blocks(
        p1, ["sec1", "ch1", "sec2", "ch2", "sec3", "sec3_a", "ch3", "ch3_a"]
    )
    p2_groups = extract_ordered_chapter_blocks(
        p2, ["sec3", "sec3_b", "ch3", "ch3_b", "sec4", "ch4", "sec5", "ch5", "sec6", "ch6", "sec7", "ch7"]
    )

    seen_h1 = set()
    all_figs, all_tbls = [], []

    for blks in p1_groups + p2_groups:
        f_list, t_list = render_blocks(
            doc,
            blks,
            img_scale=img_scale,
            page_break_on_h1=page_break_on_h1,
            seen_h1_titles=seen_h1,
            default_max_h=max_img_h,
        )
        all_figs.extend(f_list)
        all_tbls.extend(t_list)

    # APA 第 7 版參考文獻（雙向引用稽核；filter_uncited_refs=True 保證 100% 雙向無孤立條目）
    zh_refs, en_refs, ref_meta = load_apa7_references()
    cited_ids, uncited = audit_citations(doc, ref_meta)
    print(f"[build_docx] 摘要字數: {abs_chars} 字（官方建議 200–350 字） | APA7 引用覆蓋: {len(cited_ids)}/{len(ref_meta)} 筆")
    if uncited:
        print(f"[build_docx] ⚠️ 正文未引用條目 ({len(uncited)} 筆): {uncited}")
    if filter_uncited_refs and cited_ids:
        cited_set = set(cited_ids)
        zh_refs = [m["entry"] for m in ref_meta if m["id"].startswith("C") and m["id"] in cited_set]
        en_refs = [m["entry"] for m in ref_meta if m["id"].startswith("E") and m["id"] in cited_set]

    render_references_section(doc, zh_refs, en_refs)
    set_clean_metadata(doc)

    doc.save(output_docx)
    print(
        f"[build_docx] scale={img_scale:.2f}, h1_break={page_break_on_h1}, max_h={max_img_h:.1f}cm -> "
        f"嵌入 {len(all_figs)} 圖 / {len(all_tbls)} 表 / {len(zh_refs)+len(en_refs)} 筆 APA7 文獻"
    )
    return len(all_figs), len(all_tbls), abs_chars, uncited


def clean_word_editor(docx_path):
    """Word sets lastModifiedBy to the local account on save. Keep only the team."""
    path = Path(docx_path)
    # Create a sibling so the replacement inherits the destination directory's permissions.
    output = path.with_name(f".{uuid4()}.tmp")
    try:
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(output, "x") as dst:
            for item in src.infolist():
                data = src.read(item)
                if item.filename == "docProps/core.xml":
                    root = ET.fromstring(data)
                    editor = root.find("{*}lastModifiedBy")
                    if editor is not None:
                        editor.text = "碳鏈智造隊"
                        data = ET.tostring(root, encoding="UTF-8", xml_declaration=True, standalone=True)
                dst.writestr(item, data)
        output.replace(path)
    finally:
        output.unlink(missing_ok=True)


def word_com_update_and_export(docx_path, pdf_path):
    """透過本機 Microsoft Word COM 更新目錄與頁碼欄位、鎖定 TOC 字型、檢查總頁數並匯出 100% 一致 PDF。"""
    import win32com.client

    abs_docx = os.path.abspath(docx_path)
    abs_pdf = os.path.abspath(pdf_path)

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0

    doc = None
    try:
        doc = word.Documents.Open(abs_docx)
        doc.Repaginate()

        # 更新所有目錄並強制標楷體 + Times New Roman，精準排版收斂於單頁 ii（保留完整 1-3 級標題）
        for i in range(1, doc.TablesOfContents.Count + 1):
            toc = doc.TablesOfContents(i)
            toc.Update()
            rng = toc.Range
            rng.Font.NameFarEast = "標楷體"
            rng.Font.NameAscii = "Times New Roman"
            rng.Font.NameOther = "Times New Roman"
            rng.Font.Size = 9.5
            rng.ParagraphFormat.SpaceBefore = 0
            rng.ParagraphFormat.SpaceAfter = 0
            rng.ParagraphFormat.LineSpacingRule = 4  # wdLineSpaceExactly
            rng.ParagraphFormat.LineSpacing = 12.2
            # 重新更新頁碼以反映 TOC 收斂為 1 頁後的最終頁碼
            doc.Repaginate()
            toc.UpdatePageNumbers()

        # 更新所有欄位（含三節頁尾頁碼）
        doc.Fields.Update()
        for sec in doc.Sections:
            for hdr in sec.Headers:
                hdr.Range.Fields.Update()
            for ftr in sec.Footers:
                ftr.Range.Fields.Update()

        # 寫入乾淨文件屬性
        for prop_name, prop_val in (
            ("Author", "碳鏈智造隊"),
            ("Last Author", "碳鏈智造隊"),
            ("Company", ""),
            ("Manager", ""),
            ("Title", "CarbonLedger AI-ERP：以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台"),
        ):
            try:
                doc.BuiltInDocumentProperties(prop_name).Value = prop_val
            except Exception:
                pass

        doc.Repaginate()
        pages = int(doc.ComputeStatistics(2))  # wdStatisticPages
        doc.Save()

        doc.ExportAsFixedFormat(
            OutputFileName=abs_pdf,
            ExportFormat=17,    # wdExportFormatPDF
            OpenAfterExport=False,
            OptimizeFor=0,      # wdExportOptimizeForPrint
            CreateBookmarks=1,  # wdExportCreateHeadingBookmarks
            DocStructureTags=True,
            BitmapMissingFonts=True,
            UseISO19005_1=False,
        )
    finally:
        if doc is not None:
            try:
                doc.Close(SaveChanges=False)
            except Exception:
                pass
        try:
            word.Quit()
        except Exception:
            pass

    clean_word_editor(abs_docx)
    return pages


def self_audit_deliverables(docx_path, pdf_path, word_pages, abs_chars):
    """全面自我稽核：對齊 2027 官方範本與 #12 精算數值基準表。"""
    from docx import Document
    from pypdf import PdfReader

    doc = Document(docx_path)
    sec_count = len(doc.sections)
    sec_margins = [
        (
            round(s.page_width.cm, 2),
            round(s.page_height.cm, 2),
            round(s.top_margin.cm, 2),
            round(s.bottom_margin.cm, 2),
            round(s.left_margin.cm, 2),
            round(s.right_margin.cm, 2),
        )
        for s in doc.sections
    ]

    # 檢查三節頁碼設定
    pg_fmts = []
    for s in doc.sections:
        pg = s._sectPr.find(qn("w:pgNumType"))
        pg_fmts.append((pg.get(qn("w:fmt")), pg.get(qn("w:start"))) if pg is not None else (None, None))

    # 檢查官方 7 章節 H1 與第五章 4 個 H2
    h1_list = [p.text.strip() for p in doc.paragraphs if p.style and p.style.name == "Heading 1"]
    h2_list = [p.text.strip() for p in doc.paragraphs if p.style and p.style.name == "Heading 2"]
    missing_h1 = [t for t in REQUIRED_H1_TITLES if t not in h1_list]
    missing_ch5_h2 = [t for t in REQUIRED_CH5_H2_TITLES if t not in h2_list]

    # 檢查圖片數、佔位詞、#12 過時數字
    inline_shapes = len(doc.inline_shapes)
    bad_hits = []
    stale_hits = []
    forbidden = ("[請", "［請", "TODO", "TBD", "FIXME", "[圖片待匯入", "[插圖]", "競賽投稿格式說明")
    stale_nums = ("3,120", "247.5%", "29.4%", "1,810", "1,310", "928 萬", "928萬")

    def scan(loc, txt):
        for kw in forbidden:
            if kw in txt:
                bad_hits.append((loc, kw, txt[:55]))
        for sn in stale_nums:
            if sn in txt:
                stale_hits.append((loc, sn, txt[:55]))

    for idx, p in enumerate(doc.paragraphs):
        scan(f"P{idx}", p.text)
    for ti, t in enumerate(doc.tables):
        for ri, r in enumerate(t.rows):
            for ci, c in enumerate(r.cells):
                scan(f"T{ti}R{ri}C{ci}", c.text)

    # 檢查 PDF 頁數與 Metadata
    reader = PdfReader(pdf_path)
    pdf_pages = len(reader.pages)
    pdf_author = (reader.metadata.get("/Author") if reader.metadata else "") or ""

    print("\n================ [2027 官方範本自我稽核報告] ================")
    print(f"1. 分節數：{sec_count} 節（標準 3 節） | 頁碼格式：{pg_fmts}（標準 None, lowerRoman/1, decimal/1）")
    print(f"2. 各節 A4(21x29.7) 與四邊 2.0cm：{sec_margins}")
    print(f"3. Word 頁數：{word_pages} | PDF 頁數：{pdf_pages} | 一致性：{'PASS' if word_pages == pdf_pages else 'FAIL'} | ≤30頁：{'PASS' if word_pages <= 30 else 'FAIL'}")
    print(f"4. 摘要字數：{abs_chars} 字（官方建議 200–350 字）")
    print(f"5. 官方 H1 章節缺漏：{missing_h1 if missing_h1 else 'PASS (全數吻合 8/8)'}")
    print(f"6. 第五章官方 H2 缺漏：{missing_ch5_h2 if missing_ch5_h2 else 'PASS (全數吻合 4/4)'}")
    print(f"7. 嵌入圖片總數：{inline_shapes} 張（目標 12 張：6 架構分析圖 + 6 實機截圖）")
    print(f"8. PDF Author Metadata：{pdf_author!r}")
    print(f"9. 佔位詞檢查：{'PASS (0 筆)' if not bad_hits else f'WARN ({len(bad_hits)} 筆: {bad_hits[:3]})'}")
    print(f"10. #12 舊草稿數字檢查：{'PASS (0 筆)' if not stale_hits else f'WARN ({len(stale_hits)} 筆: {stale_hits[:5]})'}")
    print("==============================================================\n")

    return {
        "word_pages": word_pages,
        "pdf_pages": pdf_pages,
        "inline_shapes": inline_shapes,
        "missing_h1": missing_h1,
        "missing_ch5_h2": missing_ch5_h2,
        "bad_hits": bad_hits,
        "stale_hits": stale_hits,
    }


def load_team(path):
    """Read private cover data. The first member is the team leader."""
    team = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(team, dict):
        raise ValueError("請使用 team.example.json 的物件格式")
    members = team.get("members")
    if not isinstance(members, list) or not 3 <= len(members) <= 6:
        raise ValueError("請填寫 3 至 6 名在學成員，組長列第一位")
    fields = [team.get("school_dept"), team.get("advisor"), *members]
    if any(not isinstance(x, str) or not x.strip() or re.search(r"[［\[]\s*請|待補|匿名", x) for x in fields):
        raise ValueError("學校系所、指導教師及所有成員均需填寫，請移除提示文字")
    return {"school_dept": fields[0].strip(), "advisor": fields[1].strip(),
            "members": "、".join(name.strip() for name in members)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--team", type=Path, help="本機隊伍資料 JSON，組長列第一位")
    args = parser.parse_args()
    team = load_team(args.team) if args.team else None
    folder = Path(ROOT_DIR) / "submission-local" if team else Path(DELIVERABLES_DIR)
    folder.mkdir(exist_ok=True)
    docx_out = str(folder / Path(DOCX_OUT).name)
    pdf_out = str(folder / Path(PDF_OUT).name)

    # 多階自動尋優排版參數：嚴格 ≤ 29 頁（留 ≥ 1 頁跨機列印安全餘裕，絕不超 30 頁上限！）
    presets = [
        (0.95, False, 7.6),
        (0.90, False, 7.1),
        (0.84, False, 6.6),
        (0.78, False, 6.1),
        (0.72, False, 5.6),
        (0.66, False, 5.2),
    ]
    final_pages = None
    abs_chars = 0
    for sc, h1_brk, max_h in presets:
        _, _, abs_chars, _ = build_docx_file(
            img_scale=sc,
            page_break_on_h1=h1_brk,
            max_img_h=max_h,
            filter_uncited_refs=True,
            output_docx=docx_out, team=team,
        )
        time.sleep(0.5)
        pages = word_com_update_and_export(docx_out, pdf_out)
        print(f"[build_docx] preset(scale={sc:.2f}, max_h={max_h}) -> Word COM 總頁數 = {pages} 頁")
        final_pages = pages
        if pages <= 29:
            break
        print(f"[build_docx] 頁數達 {pages} 頁（目標 ≤ 29 頁留安全餘裕），自動調降圖高重編...")

    audit = self_audit_deliverables(docx_out, pdf_out, final_pages, abs_chars)
    if audit["word_pages"] > 30:
        print("ERROR: 仍超過 30 頁上限！")
        sys.exit(1)
    if audit["word_pages"] != audit["pdf_pages"]:
        print("ERROR: Word 與 PDF 頁數不一致！")
        sys.exit(1)
    if not team:
        print("草稿已匯出，封面尚未填寫，請勿投稿。請使用 --team 載入本機隊伍資料。")
    else:
        print(f"已匯出 Word 與 PDF（{final_pages} 頁）至 {folder}，請執行投稿檢查並逐頁覆核。")


if __name__ == "__main__":
    main()
