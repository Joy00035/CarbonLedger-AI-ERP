#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CarbonLedger AI-ERP — 2027 E化系統創意應用競賽決賽簡報產生器 (15頁 16:9 寬螢幕)
產出檔案: 專案根目錄 / deliverables / 決賽簡報_CarbonLedger_AI-ERP.pptx

設計規範:
- 尺寸: 16:9 寬螢幕 (13.333 x 7.5 in)
- 色彩: 深海藍 (#0F2C59) + 翠玉綠 (#0D9488) + 亮白卡片 (#FFFFFF) / 柔霧畫布 (#F8FAFC)
- 字型: Microsoft JhengHei (微軟正黑體，明確寫入 latin / ea / cs XML 節點防止字型回退)
- 規範: 零文字牆、每頁結論型標題 (Action Title)、完整 15 頁演講者備忘稿 (Speaker Notes)、
        真實高解析圖表與實機系統截圖等比例嵌入 (zero distortion)
- 匿名安全: 不含真實學校、指導教授或隊員真實姓名，以「碳鏈智造隊」呈現
"""

import argparse
import os
import sys
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

# ==============================================================================
# 1. 全案統一數值基準表 (METRICS) — 與書面報告 / App / 圖表 100% 同步
# ==============================================================================
METRICS = {
    "team_name": "碳鏈智造隊",
    "project_short": "CarbonLedger AI-ERP",
    "project_title": "以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台",
    "competition_name": "2027 E化系統創意應用競賽",
    "final_date_loc": "2027 年 3 月 20 日｜逢甲大學決賽",
    "sponsors": "指導：國科會 ｜ 主辦：逢甲大學 ｜ 承辦：中華企業資源規劃學會 (CERPS) ｜ 贊助：財團法人資誠教育基金會 (PwC Taiwan)",
    "demo_url": "http://localhost:3721",

    # 模擬標竿個案企業
    "company_name": "銳鋒精密工業股份有限公司",
    "company_note": "依據台灣扣件與鋁合金出口製造業公開產業參數建構之模擬標竿個案",
    "revenue": "NT$8.5 億",
    "employees": "185 人",
    "annual_output": "6,200 噸",
    "eu_share": "42%",
    "eu_export_tons": "2,604 噸",

    # 2026 年度碳排基線
    "scope1": "1,420",
    "scope2": "4,680",
    "scope3": "14,850",
    "scope12": "6,100",
    "scope_total": "20,950",
    "elec_ef_baseline": "0.474",
    "elec_ef_new_industry": "0.466",

    # 3 支 EU CBAM 納管 SKU (預設 -> 實測 BOM -> 綠色 MRP 最佳化)
    "skus": [
        {
            "code": "SKU-BOLT-M12",
            "name": "M12 高強度不鏽鋼螺栓",
            "cn": "CN 7318 15",
            "tons": "1,450 噸",
            "price": "NT$98,000/噸",
            "default": "2.86",
            "actual": "2.14",
            "opt": "1.58",
            "drop_vs_def": "-44.8%",
        },
        {
            "code": "SKU-FLANGE-AL6061",
            "name": "6061-T6 精密鋁合金法蘭",
            "cn": "CN 7616 99",
            "tons": "620 噸",
            "price": "NT$215,000/噸",
            "default": "8.40",
            "actual": "6.12",
            "opt": "3.85",
            "drop_vs_def": "-54.2%",
        },
        {
            "code": "SKU-NUT-S45C",
            "name": "S45C 碳鋼六角螺帽",
            "cn": "CN 7318 16",
            "tons": "534 噸",
            "price": "NT$76,000/噸",
            "default": "2.45",
            "actual": "1.92",
            "opt": "1.48",
            "drop_vs_def": "-39.6%",
        },
    ],

    # 核心量化與財務效益（100% 對齊 #12 數學與法規精算基準）
    "hours_before": "1,280",
    "hours_after": "192",
    "hours_drop": "-85.0%",
    "labor_saving": "NT$186 萬/年",
    "cbam_default_total": "10,663.3",
    "cbam_actual_total": "7,922.7",
    "cbam_opt_total": "5,468.3",
    "cbam_stage1_saved": "2,740.6",
    "cbam_stage2_saved": "2,454.4",
    "cbam_avoided_tons": "5,195",
    "cbam_avoided_exact": "5,194.98",
    "cbam_avoided_pct": "-48.7%",
    "cbam_avoided_detail": "實測省 2,741 噸 + 綠色 MRP 再省 2,454 噸",
    "ets_base": "€85/噸",
    "fx_rate": "35.0",
    "cbam_full_equiv_saving": "NT$1,545.5 萬/年",
    "cbam_saving_early": "NT$265 萬/年",
    "capex": "NT$240 萬",
    "opex": "NT$48 萬/年",
    "tco_3yr": "NT$384 萬",
    "annual_benefit": "NT$451 萬/年",
    "annual_net_cf": "NT$403 萬/年",
    "net_profit_3yr": "NT$969 萬",
    "payback": "7.2 個月",
    "payback_yr": "0.60 年",
    "roi_3yr": "252.3%",
    "irr": "158.2%",
    "npv_6pct": "NT$837.2 萬",
    "pareto_carbon_drop": "31.0%",
    "pareto_cost_drop": "6.8%",

    # 台灣碳費延伸試算（大型集團 32,000 tCO2e；交叉臨界點 31,250 tCO2e）
    "tw_group_tons": "32,000",
    "tw_threshold": "25,000",
    "tw_crossover": "31,250",
    "tw_taxable_std": "7,000",
    "tw_fee_std_300": "NT$210 萬",
    "tw_fee_b_100": "NT$70 萬",
    "tw_fee_a_50": "NT$35 萬",
    "tw_leakage_coeff": "0.2",
    "tw_leakage_taxable": "6,400",
    "tw_leakage_300": "NT$192 萬*",
    "tw_leakage_100": "NT$64 萬",
    "tw_leakage_50": "NT$32 萬",
}

# ==============================================================================
# 2. 路徑與色票常數
# ==============================================================================
ROOT_DIR = Path(__file__).resolve().parents[1]
DIAG_DIR = ROOT_DIR / "assets" / "diagrams"
SHOT_DIR = ROOT_DIR / "assets" / "screenshots"
OUT_PATH = ROOT_DIR / "deliverables" / "決賽簡報_CarbonLedger_AI-ERP.pptx"

IMAGES = {
    "fig01": DIAG_DIR / "fig01_industry_pain_points.png",
    "fig02": DIAG_DIR / "fig02_asis_tobe_process.png",
    "fig03": DIAG_DIR / "fig03_system_architecture.png",
    "fig04": DIAG_DIR / "fig04_erd_data_model.png",
    "fig05": DIAG_DIR / "fig05_pareto_optimization.png",
    "fig06": DIAG_DIR / "fig06_cbam_sensitivity_roi.png",
    "ss01": SHOT_DIR / "ss01_dashboard.png",
    "ss02": SHOT_DIR / "ss02_carbon_ledger.png",
    "ss03": SHOT_DIR / "ss03_bom_pcf.png",
    "ss04": SHOT_DIR / "ss04_ai_copilot.png",
    "ss05": SHOT_DIR / "ss05_green_mrp.png",
    "ss06": SHOT_DIR / "ss06_taiwan_carbon_fee.png",
}

FONT_NAME = "Microsoft JhengHei"

# 品牌與管理顧問色票
C_NAVY = RGBColor(0x0F, 0x2C, 0x59)       # 深海藍（主權威色）
C_DARK_NAVY = RGBColor(0x09, 0x1B, 0x3A)  # 午夜深藍（封面底色／對比框）
C_MID_NAVY = RGBColor(0x1B, 0x3F, 0x7A)   # 中深藍（次要強調）
C_TEAL = RGBColor(0x0D, 0x94, 0x88)       # 翠玉綠（永續／AI 創新主色）
C_TEAL_BRIGHT = RGBColor(0x14, 0xB8, 0xA6)# 亮翠綠（深底反白強調）
C_MINT_BG = RGBColor(0xF0, 0xFD, 0xFA)    # 柔薄荷底
C_MINT_BORDER = RGBColor(0x99, 0xF6, 0xE4)# 薄荷邊框
C_BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)   # 柔霧白畫布
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)      # 純白卡片
C_BORDER = RGBColor(0xCB, 0xD5, 0xE1)     # 細緻灰藍邊框
C_BORDER_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
C_INK = RGBColor(0x1E, 0x29, 0x3B)        # 主內文深灰黑
C_SLATE = RGBColor(0x47, 0x55, 0x69)      # 次內文石板灰
C_MUTED = RGBColor(0x64, 0x74, 0x8B)      # 頁尾／註解灰
C_AMBER = RGBColor(0xD9, 0x77, 0x06)      # 琥珀警示
C_AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)   # 淺琥珀底
C_CORAL = RGBColor(0xDC, 0x26, 0x26)      # 危機紅
C_CORAL_BG = RGBColor(0xFE, 0xF2, 0xF2)   # 淺紅底
C_ICE_BG = RGBColor(0xEF, 0xF6, 0xFF)     # 淺冰藍底
C_ICE_BORDER = RGBColor(0xBF, 0xDB, 0xFE) # 冰藍邊框
C_ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)    # 表格交錯列底

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

MISSING_IMAGES = []


# ==============================================================================
# 3. 視覺排版輔助元件庫
# ==============================================================================
def set_run_font(run, size_pt=12, bold=False, color=C_INK, font_name=FONT_NAME, italic=False):
    """精準設定字型（強制同步 latin / ea / cs 確保中文不回退新細明體）"""
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set("typeface", font_name)


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, fill_color=None, line_color=None, line_pt=1.0, rounded=False, radius=0.05):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            shp.adjustments[0] = radius
        except Exception:
            pass
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_textbox(
    slide, x, y, w, h, text="", size_pt=12, bold=False, color=C_INK,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18,
    margin_lr=0.05, margin_tb=0.03
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin_lr)
    tf.margin_right = Inches(margin_lr)
    tf.margin_top = Inches(margin_tb)
    tf.margin_bottom = Inches(margin_tb)
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = text
        set_run_font(run, size_pt=size_pt, bold=bold, color=color)
    return tb


def add_rich_bullets(
    slide, x, y, w, h, items, size_pt=11.5, color=C_INK, bullet_color=C_TEAL,
    line_spacing=1.2, space_after=5, bullet_char="▪ "
):
    """
    items: list of str or tuple(bold_prefix, regular_rest)
    """
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        r_bul = p.add_run()
        r_bul.text = bullet_char
        set_run_font(r_bul, size_pt=size_pt, bold=True, color=bullet_color)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = lead
            set_run_font(r1, size_pt=size_pt, bold=True, color=C_NAVY if color == C_INK else color)
            r2 = p.add_run()
            r2.text = body
            set_run_font(r2, size_pt=size_pt, bold=False, color=color)
        else:
            r = p.add_run()
            r.text = item
            set_run_font(r, size_pt=size_pt, bold=False, color=color)
    return tb


def add_header(slide, slide_num, section_kicker, action_title, badge_text=None):
    """統一管理顧問頁首：頂部色條 + 分類標籤 + 結論型標題 (Action Title) + 頁尾"""
    set_slide_bg(slide, C_BG_LIGHT)
    # 頂部雙色細條
    add_rect(slide, 0, 0, 9.6, 0.08, fill_color=C_NAVY)
    add_rect(slide, 9.6, 0, 3.733, 0.08, fill_color=C_TEAL)

    # 左側翠玉豎條
    add_rect(slide, 0.48, 0.24, 0.08, 0.86, fill_color=C_TEAL)

    # Eyebrow Kicker
    add_textbox(
        slide, 0.65, 0.20, 9.8, 0.28,
        text=f"{slide_num:02d}  |  {section_kicker}",
        size_pt=10, bold=True, color=C_TEAL, margin_lr=0.0, margin_tb=0.0
    )

    # Action Title
    add_textbox(
        slide, 0.65, 0.45, 10.6 if badge_text else 12.2, 0.68,
        text=action_title,
        size_pt=19.5, bold=True, color=C_NAVY, line_spacing=1.08,
        valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
    )

    # 右上角選配標籤 (例如 LIVE DEMO 亮點)
    if badge_text:
        bg_c = C_TEAL if "LIVE" in badge_text else C_NAVY
        pill = add_rect(slide, 11.15, 0.34, 1.72, 0.42, fill_color=bg_c, rounded=True, radius=0.45)
        tf = pill.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = badge_text
        set_run_font(r, size_pt=9.5, bold=True, color=C_WHITE)

    # 分隔細線
    add_rect(slide, 0.48, 1.18, 12.37, 0.015, fill_color=C_BORDER)

    # 頁尾
    add_rect(slide, 0.48, 7.12, 12.37, 0.012, fill_color=C_BORDER_LIGHT)
    add_textbox(
        slide, 0.48, 7.15, 9.5, 0.28,
        text=f"{METRICS['competition_name']}決賽 ｜ {METRICS['team_name']} ｜ {METRICS['project_short']}",
        size_pt=8.5, color=C_MUTED, margin_lr=0.0, margin_tb=0.0
    )
    add_textbox(
        slide, 11.4, 7.15, 1.45, 0.28,
        text=f"{slide_num} / 15",
        size_pt=8.5, bold=True, color=C_NAVY, align=PP_ALIGN.RIGHT, margin_lr=0.0, margin_tb=0.0
    )


def add_card(slide, x, y, w, h, title=None, accent_color=C_TEAL, fill_color=C_WHITE,
             border_color=C_BORDER, top_bar=False, left_bar=False, title_size=13):
    """精緻卡片容器，支援頂部色條或左側色條"""
    add_rect(slide, x, y, w, h, fill_color=fill_color, line_color=border_color, line_pt=1.0, rounded=True, radius=0.04)
    if top_bar:
        add_rect(slide, x + 0.02, y + 0.01, w - 0.04, 0.08, fill_color=accent_color)
    if left_bar:
        add_rect(slide, x + 0.01, y + 0.08, 0.07, h - 0.16, fill_color=accent_color)
    if title:
        tx = x + (0.18 if left_bar else 0.14)
        ty = y + (0.14 if top_bar else 0.10)
        add_textbox(
            slide, tx, ty, w - 0.28, 0.34,
            text=title, size_pt=title_size, bold=True, color=C_NAVY, margin_lr=0.0, margin_tb=0.0
        )


def add_kpi_tile(slide, x, y, w, h, value, label, sub="", accent=C_TEAL, dark=False):
    bg = C_MID_NAVY if dark else C_WHITE
    bd = C_TEAL_BRIGHT if dark else C_BORDER
    add_rect(slide, x, y, w, h, fill_color=bg, line_color=bd, line_pt=1.0, rounded=True, radius=0.08)
    add_rect(slide, x + 0.02, y + 0.02, w - 0.04, 0.07, fill_color=accent)
    val_color = C_WHITE if dark else accent
    lbl_color = RGBColor(0xE2, 0xE8, 0xF0) if dark else C_NAVY
    sub_color = RGBColor(0x94, 0xA3, 0xB8) if dark else C_SLATE

    add_textbox(
        slide, x + 0.10, y + 0.12, w - 0.20, 0.48,
        text=value, size_pt=22, bold=True, color=val_color,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
    )
    add_textbox(
        slide, x + 0.08, y + 0.58, w - 0.16, 0.26,
        text=label, size_pt=10.5, bold=True, color=lbl_color,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP, margin_lr=0.0, margin_tb=0.0
    )
    if sub:
        add_textbox(
            slide, x + 0.08, y + 0.82, w - 0.16, 0.28,
            text=sub, size_pt=8.8, color=sub_color,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.TOP, margin_lr=0.0, margin_tb=0.0
        )


def add_framed_image(slide, img_key, x, y, w, h, caption=None, pad=0.08):
    """白底細框等比例置中嵌入真實圖片，確保零變形與零溢出"""
    img_path = IMAGES[img_key]
    add_rect(slide, x, y, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True, radius=0.02)

    cap_h = 0.28 if caption else 0.0
    box_x = x + pad
    box_y = y + pad
    box_w = w - 2 * pad
    box_h = h - 2 * pad - cap_h

    if img_path.exists() and img_path.stat().st_size > 1000:
        with Image.open(img_path) as im:
            px_w, px_h = im.size
        img_ratio = px_w / px_h
        box_ratio = box_w / box_h
        if img_ratio > box_ratio:
            disp_w = box_w
            disp_h = box_w / img_ratio
        else:
            disp_h = box_h
            disp_w = box_h * img_ratio
        offset_x = box_x + (box_w - disp_w) / 2.0
        offset_y = box_y + (box_h - disp_h) / 2.0
        slide.shapes.add_picture(str(img_path), Inches(offset_x), Inches(offset_y), Inches(disp_w), Inches(disp_h))
    else:
        MISSING_IMAGES.append(str(img_path))
        add_rect(slide, box_x, box_y, box_w, box_h, fill_color=C_ROW_ALT, line_color=C_AMBER, line_pt=1.2)
        add_textbox(
            slide, box_x + 0.1, box_y + box_h / 2 - 0.35, box_w - 0.2, 0.7,
            text=f"[待嵌入高解析圖片：{img_path.name}]",
            size_pt=12, bold=True, color=C_AMBER, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE
        )

    if caption:
        add_rect(slide, x + 0.02, y + h - cap_h - 0.02, w - 0.04, cap_h, fill_color=C_ROW_ALT)
        add_textbox(
            slide, x + 0.12, y + h - cap_h - 0.01, w - 0.24, cap_h,
            text=caption, size_pt=8.8, color=C_SLATE,
            align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
        )


def style_cell(cell, text, size_pt=10, bold=False, color=C_INK, fill_color=None,
               align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.MIDDLE):
    cell.vertical_anchor = valign
    cell.margin_left = Inches(0.08)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.05)
    cell.margin_bottom = Inches(0.05)
    if fill_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill_color
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = 1.12
    r = p.add_run()
    r.text = text
    set_run_font(r, size_pt=size_pt, bold=bold, color=color)


def set_speaker_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.clear()
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = notes_text.strip()
    set_run_font(r, size_pt=11, bold=False, color=C_INK)


# ==============================================================================
# 4. 十五頁黃金敘事投影片建置
# ==============================================================================
def build_slide_01_cover(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_DARK_NAVY)

    # 左側裝飾斜塊與幾何層次
    add_rect(slide, 0, 0, 0.26, 7.5, fill_color=C_TEAL)
    add_rect(slide, 8.75, 0, 4.583, 7.5, fill_color=C_NAVY)
    add_rect(slide, 8.75, 0, 0.06, 7.5, fill_color=C_TEAL_BRIGHT)

    # 競賽認證標示頂帶
    pill = add_rect(slide, 0.72, 0.62, 7.55, 0.42, fill_color=C_MID_NAVY, line_color=C_TEAL_BRIGHT, line_pt=1.0, rounded=True, radius=0.4)
    tf = pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{METRICS['competition_name']} 決賽現場發表 ｜ 2027/03/20 逢甲大學"
    set_run_font(r, size_pt=11, bold=True, color=C_TEAL_BRIGHT)

    # 主標題
    add_textbox(
        slide, 0.70, 1.38, 7.75, 1.05,
        text=METRICS["project_short"],
        size_pt=44, bold=True, color=C_WHITE, margin_lr=0.0, margin_tb=0.0
    )

    # 副標題
    add_textbox(
        slide, 0.72, 2.48, 7.65, 1.05,
        text=METRICS["project_title"],
        size_pt=20, bold=True, color=RGBColor(0xCB, 0xD5, 0xE1), line_spacing=1.25,
        margin_lr=0.0, margin_tb=0.0
    )

    # 核心 Slogan 翠玉高亮卡
    add_rect(slide, 0.72, 3.82, 7.55, 0.88, fill_color=RGBColor(0x0B, 0x4F, 0x52), line_color=C_TEAL_BRIGHT, line_pt=1.2, rounded=True, radius=0.12)
    add_textbox(
        slide, 0.92, 3.92, 7.15, 0.68,
        text="「讓每一筆 ERP 交易，同步成為可確信的綠色碳帳與低碳利潤決策」",
        size_pt=14.5, bold=True, color=C_WHITE, valign=MSO_ANCHOR.MIDDLE, margin_lr=0.0, margin_tb=0.0
    )

    # 隊伍與主辦資訊
    add_textbox(
        slide, 0.72, 5.18, 7.5, 0.45,
        text=f"參賽隊伍：{METRICS['team_name']}",
        size_pt=16, bold=True, color=C_TEAL_BRIGHT, margin_lr=0.0, margin_tb=0.0
    )
    add_textbox(
        slide, 0.72, 5.72, 7.65, 0.95,
        text="指導單位：國家科學及技術委員會\n主辦單位：逢甲大學 ｜ 承辦單位：中華企業資源規劃學會 (CERPS)\n贊助單位：財團法人資誠教育基金會 (PwC Taiwan)",
        size_pt=10.5, color=RGBColor(0x94, 0xA3, 0xB8), line_spacing=1.45, margin_lr=0.0, margin_tb=0.0
    )

    # 右側：4 大奪冠量化焦點預覽卡片
    add_textbox(
        slide, 9.15, 0.72, 3.75, 0.36,
        text="AT A GLANCE ｜ 實證亮點搶先看",
        size_pt=10.5, bold=True, color=C_TEAL_BRIGHT, margin_lr=0.0, margin_tb=0.0
    )
    highlights = [
        (METRICS["hours_drop"], "盤查人時大幅縮減", f"{METRICS['hours_before']} → {METRICS['hours_after']} 小時／年"),
        (METRICS["roi_3yr"], "3 年期投資報酬率", f"回收期 {METRICS['payback']} ｜ NPV {METRICS['npv_6pct']}"),
        (f"{METRICS['cbam_avoided_tons']} 噸", "年避免超額隱含碳排", f"降幅 {METRICS['cbam_avoided_pct']}｜完全退場等效省 1,545 萬"),
        ("Live Demo", "全端實機系統即席驗證", "雙式帳本＋AI 憑證＋綠色採購"),
    ]
    for i, (val, lbl, sub) in enumerate(highlights):
        y = 1.28 + i * 1.42
        add_kpi_tile(slide, 9.15, y, 3.72, 1.22, val, lbl, sub, accent=C_TEAL_BRIGHT if i % 2 == 0 else C_AMBER, dark=True)

    set_speaker_notes(slide, f"""
[00:00–00:25｜25秒｜隊員 A（主講開場）]
各位評審委員大家好！我們是「{METRICS['team_name']}」。今天為各位帶來專為台灣出口製造業打造的次世代綠色 e 化決策平台——「{METRICS['project_short']}」。
2026 年歐盟 CBAM 正式起算、2027 年即將首次清繳憑證，台灣製造業正從「比成本」邁入「比碳帳」的生存戰。我們今天不只是報告一套概念，稍後 4 分鐘更將現場 Live Demo 真實可運作的系統，帶各位見證如何讓每一筆 ERP 交易，同步成為可確信的綠色碳帳與低碳利潤決策！
""")


def build_slide_02_crisis(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 2, "產業痛點與法規衝擊",
        "EU CBAM 正式開徵與台灣碳費夾擊下，傳統 ERP 碳資料斷鏈正吞噬出口毛利"
    )

    # 左圖：fig01
    add_framed_image(
        slide, "fig01", 0.48, 1.34, 7.82, 5.62,
        caption="圖 1：2026–2027 台灣出口製造業三重碳衝擊與傳統 ERP 碳資料斷鏈結構圖"
    )

    # 右側三張高對比危機卡
    cards = [
        (
            "① EU CBAM 正式期重擊出口毛利", C_CORAL, C_CORAL_BG,
            [
                ("2026/01/01 正式起算：", "扣件(CN 7318)、鋁件(CN 7616)逾 50 噸即納管。"),
                ("2027/09/30 首次清繳：", "缺乏實測 PCF 將被迫採懲罰性預設值，碳稅暴增。"),
            ]
        ),
        (
            "② 台灣碳費＋品牌 Scope 3 雙面夾殺", C_AMBER, C_AMBER_BG,
            [
                ("台灣碳費落地：", "2.5 萬噸起徵（300/100/50 元），2026 年首次繳費。"),
                ("供應鏈剛性要求：", "中小廠雖未達起徵門檻，卻須交出確信級產品碳足跡。"),
            ]
        ),
        (
            "③ 傳統 ERP 與碳盤查嚴重斷鏈", C_NAVY, C_ICE_BG,
            [
                ("事後拼湊延遲半年：", "Excel 人工整理憑證耗時費力，無法追溯至單筆交易。"),
                ("報價與採購盲目決策：", "接單時看不見 CBAM 成本，恐陷入「帳面賺、稅後賠」。"),
            ]
        ),
    ]
    for i, (title, accent, bg, bullets) in enumerate(cards):
        y = 1.34 + i * 1.92
        add_card(slide, 8.48, y, 4.37, 1.78, title=title, accent_color=accent, fill_color=bg, border_color=C_BORDER, left_bar=True, title_size=12.5)
        add_rich_bullets(slide, 8.66, y + 0.46, 4.08, 1.24, bullets, size_pt=10.8, bullet_color=accent, space_after=4)

    set_speaker_notes(slide, """
[00:25–00:55｜30秒｜隊員 A]
為什麼這件事刻不容緩？請看左側結構圖，台灣出口製造業在 2026 至 2027 年正面臨三重碳夾擊：
第一，歐盟 CBAM 依 Regulation 2023/956 與 2025/2083 Omnibus 修正案，2026 年已正式起算、2027 年 9 月底首次 100% 清繳憑證，只要對歐盟出口超過 50 噸扣件或鋁件就必須申報實測碳排，拿不出可確信數據就只能挨懲罰性預設值！
第二，台灣碳費與國際品牌 Scope 3 雙軌逼近；然而最致命的第三點在於——企業現有的 ERP 系統只管錢、不管碳！每年花半年用 Excel 事後補帳，業務報價看不到 CBAM 成本，採購也不知道買哪家鋼材最省稅。這就是我們要打破的結構性斷層。
""")


def build_slide_03_benchmark(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 3, "標竿個案診斷與流程改造",
        f"以「{METRICS['company_name']}」實證：從 {METRICS['hours_before']} 小時事後補帳，蛻變為 {METRICS['hours_after']} 小時即時記帳"
    )

    # 頂部 4 個個案基準 KPI 卡（精煉高度讓下方流程圖放大 60%）
    kpis = [
        (METRICS["revenue"], f"年營收（{METRICS['employees']}）", f"年產 {METRICS['annual_output']}｜模擬標竿個案", C_NAVY),
        (METRICS["eu_share"], "歐盟出口營收佔比", f"3 支 CBAM 納管 SKU（{METRICS['eu_export_tons']}/年）", C_AMBER),
        (f"{METRICS['scope_total']}", "2026 年度總碳排 (tCO2e)", f"S1 {METRICS['scope1']}｜S2 {METRICS['scope2']}｜S3 {METRICS['scope3']}", C_SLATE),
        (METRICS["hours_drop"], "碳盤查人時大幅節省", f"{METRICS['hours_before']} → {METRICS['hours_after']} 小時（年省 186 萬）", C_TEAL),
    ]
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_tile(slide, 0.48 + i * 3.13, 1.28, 2.98, 1.08, val, lbl, sub, accent=col)

    # 左下主視覺：fig02 依 1.60:1 黃金比例大圖滿框呈現
    add_framed_image(
        slide, "fig02", 0.48, 2.46, 8.26, 4.56,
        caption="圖 2：銳鋒精密 As-Is（人工補帳 1,280h）vs. To-Be（AI-ERP 即時控碳 192h）流程改造對比"
    )

    # 右側：四大營運痛點 → To-Be 改造對照卡
    pillars = [
        ("痛點 1｜憑證人工彙整延遲半年", "→ AI 多代理人秒級 OCR 解析入帳，人時 -85%", C_CORAL),
        ("痛點 2｜缺乏產品級碳排與毛利", "→ 多階 BOM 即時捲算 PCF 與碳調整毛利率", C_AMBER),
        ("痛點 3｜傳統採購唯低價是問", "→ 綠色 MRP 同步最小化採購成本與 CBAM 稅", C_TEAL),
        ("痛點 4｜稽核抽核斷鏈難確信", "→ 雙式借貸碳帳本全程留痕，直達確信標準", C_MID_NAVY),
    ]
    for i, (p_old, p_new, col) in enumerate(pillars):
        y = 2.46 + i * 1.16
        add_card(slide, 8.92, y, 3.93, 1.06, fill_color=C_WHITE, border_color=C_BORDER, left_bar=True, accent_color=col)
        add_textbox(slide, 9.10, y + 0.12, 3.64, 0.32, text=p_old, size_pt=10.5, bold=True, color=col, margin_lr=0, margin_tb=0)
        add_textbox(slide, 9.10, y + 0.46, 3.64, 0.50, text=p_new, size_pt=10.4, bold=True, color=C_NAVY, line_spacing=1.18, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, f"""
[00:55–01:25｜30秒｜隊員 A]
為守學術倫理並確保產業代表性，我們依據台灣扣件與鋁件出口製造業公開參數，建構模擬標竿個案「{METRICS['company_name']}」——年營收 {METRICS['revenue']}、{METRICS['employees']}、歐盟出口佔 {METRICS['eu_share']}，2026 基線總排放 {METRICS['scope_total']} 公噸，其中 Scope 3 外購原物料高達 71%。
透過中間這張跨部門泳道對比圖可以清楚看見：過去 As-Is 流程跨採購、生管、財務、環安衛四部門人工整理 Excel，年耗 {METRICS['hours_before']} 人時、資料延遲半年以上；導入 CarbonLedger AI-ERP 後，改造為 To-Be 交易級即時記帳與事前控碳，人時驟降至 {METRICS['hours_after']} 小時、直降 85%，光人力與顧問費每年就省下 186 萬元！
""")


def build_slide_04_solution(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 4, "核心解決方案與五大創新",
        "五大原生整合創新，徹底打破傳統 ERP「只管錢」與外掛碳工具「事後算」的結構斷層"
    )

    innovations = [
        ("01", "交易級\n雙式碳帳本", C_NAVY,
         "PO／WO／SO 營運單據同步過帳借貸平衡碳分錄（ΣDr=ΣCr），將碳排納入複式簿記紀律，直達 PwC 確信稽核標準。",
         "借貸差額 0.00 零漏算"),
        ("02", "多階 BOM\n動態 PCF", C_TEAL,
         "穿透原物料、加工電力與表面處理多階結構，即時捲算每支 SKU 產品碳足跡與「碳調整毛利率」，拒絕高碳賠本單。",
         "碳調整毛利 +4.1%p"),
        ("03", "多代理人 AI\n憑證解析", C_MID_NAVY,
         "專職代理人分工解析台電電費單、鋼廠 MTC 與油單，自動匹配能源署版本化係數並賦予 DQR 評等，人機協作零幻覺。",
         "DQR 1.1｜信心 98.7%"),
        ("04", "綠色 MRP\n帕累托最佳化", C_TEAL,
         "以多目標數學規劃同步考量採購價、產能與 CBAM 碳稅，自動調配高爐料與電爐再生料配比，實現降碳且降總成本。",
         "降碳 31.0%｜成本 -6.8%"),
        ("05", "雙軌合規\n法規沙盒", C_AMBER,
         "一鍵匯出 EU CBAM 申報 CSV/JSON，並內建台灣碳費 2.5 萬噸起徵門檻、300/100/50 三級費率與高碳洩漏係數 0.2 試算。",
         "優惠 A 級省 83.3%"),
    ]
    for i, (num, title, col, desc, kpi_tag) in enumerate(innovations):
        x = 0.48 + i * 2.51
        add_card(slide, x, 1.38, 2.34, 4.20, fill_color=C_WHITE, border_color=C_BORDER, top_bar=True, accent_color=col)
        # 編號圓形徽章
        badge = add_rect(slide, x + 0.16, 1.62, 0.54, 0.42, fill_color=col, rounded=True, radius=0.25)
        tf = badge.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = num
        set_run_font(r, size_pt=13, bold=True, color=C_WHITE)

        add_textbox(slide, x + 0.16, 2.14, 2.02, 0.68, text=title, size_pt=14.5, bold=True, color=C_NAVY, line_spacing=1.15, margin_lr=0, margin_tb=0)
        add_rect(slide, x + 0.16, 2.86, 0.65, 0.04, fill_color=col)
        add_textbox(slide, x + 0.16, 2.98, 2.02, 1.96, text=desc, size_pt=10.6, color=C_SLATE, line_spacing=1.26, margin_lr=0, margin_tb=0)
        # 卡片底部量化亮點徽章
        tag_box = add_rect(slide, x + 0.14, 5.04, 2.06, 0.40, fill_color=C_MINT_BG if col == C_TEAL else C_ROW_ALT, line_color=col, line_pt=0.8, rounded=True, radius=0.25)
        tf_t = tag_box.text_frame
        tf_t.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_t = tf_t.paragraphs[0]
        p_t.alignment = PP_ALIGN.CENTER
        r_t = p_t.add_run()
        r_t.text = kpi_tag
        set_run_font(r_t, size_pt=9.6, bold=True, color=col)

    # 底部價值定位對比橫幅
    add_rect(slide, 0.48, 5.78, 3.85, 1.18, fill_color=C_CORAL_BG, line_color=C_CORAL, line_pt=1.0, rounded=True, radius=0.06)
    add_textbox(slide, 0.64, 5.88, 3.55, 0.30, text="✕ 傳統 ERP 系統", size_pt=12, bold=True, color=C_CORAL, margin_lr=0, margin_tb=0)
    add_textbox(slide, 0.64, 6.20, 3.55, 0.68, text="只有財務總帳與料件成本，完全缺乏碳流追蹤與 CBAM 報價預警。", size_pt=10.2, color=C_INK, margin_lr=0, margin_tb=0)

    add_rect(slide, 4.54, 5.78, 3.85, 1.18, fill_color=C_AMBER_BG, line_color=C_AMBER, line_pt=1.0, rounded=True, radius=0.06)
    add_textbox(slide, 4.70, 5.88, 3.55, 0.30, text="△ 傳統外掛碳盤查工具", size_pt=12, bold=True, color=C_AMBER, margin_lr=0, margin_tb=0)
    add_textbox(slide, 4.70, 6.20, 3.55, 0.68, text="年底人工上傳報表「事後結算」，無法與採購排程連動、無助減碳決策。", size_pt=10.2, color=C_INK, margin_lr=0, margin_tb=0)

    add_rect(slide, 8.60, 5.78, 4.25, 1.18, fill_color=C_NAVY, line_color=C_TEAL_BRIGHT, line_pt=1.5, rounded=True, radius=0.06)
    add_textbox(slide, 8.76, 5.88, 3.95, 0.30, text="✓ CarbonLedger AI-ERP", size_pt=12.5, bold=True, color=C_TEAL_BRIGHT, margin_lr=0, margin_tb=0)
    add_textbox(slide, 8.76, 6.20, 3.95, 0.68, text="交易即記帳 × 事前控碳 × AI 防幻覺 × 確信就緒，把合規變獲利引擎！", size_pt=10.5, bold=True, color=C_WHITE, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[01:25–01:55｜30秒｜隊員 B（技術架構主講）]
面對這個斷層，我們提出 CarbonLedger AI-ERP 五大原生創新，將碳管理從「年底寫報告」升級為「每日營運決策」：
第一，交易級雙式碳帳本，讓每一張採購單、工單、銷貨單自動平衡入碳帳；
第二，多階 BOM 動態 PCF，即時穿透碳調整毛利；
第三，多代理人 AI 憑證解析與 DQR 防幻覺機制；
第四，綠色 MRP 帕累托最佳化，用數學規劃幫採購找出「更低碳又更省錢」的供應商配額；
第五，一次打通 EU CBAM 與台灣碳費雙軌法規沙盒。接下來我們拆解最核心的兩大技術護城河。
""")


def build_slide_05_carbon_ledger(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 5, "技術護城河（一）：雙式碳帳本引擎",
        "首創「財碳同步」雙式碳帳本：每筆營運交易借貸必平，直達 PwC 確信等級稽核軌跡"
    )

    # 左側：財碳同步分錄對照表
    add_textbox(slide, 0.48, 1.30, 8.1, 0.32, text="ERP 營運交易同步觸發「財務會計分錄 × 雙式碳帳本分錄」矩陣", size_pt=12.5, bold=True, color=C_NAVY, margin_lr=0, margin_tb=0)

    tbl_shape = slide.shapes.add_table(5, 4, Inches(0.48), Inches(1.66), Inches(8.18), Inches(4.52))
    tbl = tbl_shape.table
    col_widths = [1.58, 2.02, 2.78, 1.80]
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = Inches(w)

    headers = ["ERP 交易事件", "財務會計分錄", "雙式碳帳本分錄 (tCO2e)", "確信稽核價值"]
    for c, h_text in enumerate(headers):
        style_cell(tbl.cell(0, c), h_text, size_pt=10.5, bold=True, color=C_WHITE, fill_color=C_NAVY, align=PP_ALIGN.CENTER)

    rows = [
        (
            "① PO 採購收料\n（高爐/電爐鋼材）",
            "借 1141 原物料存貨\n貸 2141 應付帳款",
            "Dr. C-1101 原料碳資產\nCr. C-2101 供應鏈碳負債",
            "綁定 MTC / 供應商 PCF\n防止上游漏報與重複認列"
        ),
        (
            "② WO 工單領料\n與機台製程耗電",
            "借 1142 在製品存貨\n貸 1141 原物料 / 5121 水電費",
            "Dr. C-1201 在製碳資產\nCr. C-1101 原料 / C-2201 電力負債",
            "套用能源署 0.474 (114年\n產業 0.466) 時效版本係數"
        ),
        (
            "③ 完工成品入庫\n（多階 BOM 捲算）",
            "借 1143 製成品存貨\n貸 1142 在製品存貨",
            "Dr. C-1301 成品碳資產\nCr. C-1201 在製碳資產",
            "單位產品碳排自動結轉\n嚴守質量與碳流守恆"
        ),
        (
            "④ SO 歐盟出貨\n（CBAM 憑證認列）",
            "借 5111 銷貨成本 / CBAM費\n貸 1143 製成品 / 應付憑證",
            "Dr. C-5101 銷貨碳成本\nCr. C-1301 成品碳資產",
            "即時換算碳調整毛利\n產出可追溯 CBAM 申報明細"
        ),
    ]
    for r_idx, row_vals in enumerate(rows, start=1):
        bg = C_WHITE if r_idx % 2 == 1 else C_ROW_ALT
        for c_idx, val in enumerate(row_vals):
            is_carbon = (c_idx == 2)
            style_cell(
                tbl.cell(r_idx, c_idx), val,
                size_pt=9.6, bold=(c_idx == 0 or is_carbon),
                color=(C_TEAL if is_carbon else C_INK),
                fill_color=(C_MINT_BG if is_carbon and r_idx % 2 == 1 else bg)
            )

    # 底部恆等式強調帶
    add_rect(slide, 0.48, 6.28, 8.18, 0.68, fill_color=C_DARK_NAVY, rounded=True, radius=0.08)
    add_textbox(
        slide, 0.65, 6.35, 7.85, 0.54,
        text="核心會計恆等式：  Σ Dr_Carbon (資產/成本碳流)  ≡  Σ Cr_Carbon (排放負債/結轉)   ｜   理論奠基於 Kaplan & Ramanna (2021) HBR E-Liability",
        size_pt=10.5, bold=True, color=C_TEAL_BRIGHT, valign=MSO_ANCHOR.MIDDLE, margin_lr=0, margin_tb=0
    )

    # 右側三張 PwC 確信對齊亮點卡
    pwc_cards = [
        ("零重複計算防呆機制", C_TEAL, "碳流隨存貨「原料→在製→成品→銷貨」嚴格結轉，從會計科目結構根絕 Scope 2 與 Scope 3 邊界重疊或漏算。"),
        ("不可竄改稽核軌跡", C_NAVY, "每筆碳分錄強制關聯 ERP 單號、原始憑證影像 Hash、係數版本與核准人時間戳，修改一律採紅字沖銷留痕。"),
        ("ISO 14064-3 確信就緒", C_AMBER, "一鍵輸出會計師查核底稿（Audit Trail Package），協助 PwC 等第三方確信機構快速抽核，大幅縮短查證工時。"),
    ]
    for i, (t, col, desc) in enumerate(pwc_cards):
        y = 1.66 + i * 1.80
        add_card(slide, 8.86, y, 3.99, 1.64, title=t, accent_color=col, fill_color=C_WHITE, left_bar=True, title_size=12.5)
        add_textbox(slide, 9.04, y + 0.46, 3.68, 1.08, text=desc, size_pt=10.4, color=C_SLATE, line_spacing=1.24, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[01:55–02:30｜35秒｜隊員 B]
我們的第一道技術護城河，是師法哈佛商學院 Kaplan 與 Ramanna 在 HBR 提出的 E-Liability 環境負債會計理論，所設計的「交易級雙式碳帳本引擎」。
各位評審請看左側對照表：當企業在 ERP 執行採購收料、工單耗電、成品入庫到歐盟出貨時，系統在產生財務分錄的同一毫秒，同步過帳借貸必平的碳分錄——借方追蹤碳資產與銷貨碳成本，貸方記錄供應鏈與電力碳負債，並鎖死「借方合計恆等於貸方合計」。
這套架構特別回應資誠 PwC 等確信機構最在意的三大痛點：第一，碳流像存貨成本一樣嚴格結轉，杜絕重複計算；第二，每筆分錄綁定原始憑證、能源署係數版本與紅字沖銷紀錄；第三，一鍵匯出 ISO 14064-3 抽核底稿，讓企業真正達到「確信就緒」！
""")


def build_slide_06_architecture(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 6, "技術護城河（二）：系統架構與演算法",
        "五層雲地混合架構搭配遞迴 PCF 與多目標綠色 MRP，將減碳轉化為可求解之數學最佳化"
    )

    # 左側：fig03 系統架構圖
    add_framed_image(
        slide, "fig03", 0.48, 1.32, 7.52, 5.66,
        caption="圖 3：CarbonLedger AI-ERP 五層式雲地混合微服務架構（非侵入式介接既有 ERP 與智慧電表）"
    )

    # 右側：三大核心數學引擎卡片
    engines = [
        (
            "引擎 A｜多階 BOM 遞迴 PCF & 碳調整毛利", C_NAVY,
            "PCF(p) = Σ q(p,c)·PCF(c) + E_proc(p)·EF_elec + E_dir(p)\nGM_adj = (Rev − COGS − PCF·P_ETS·FX) / Rev",
            "遞迴穿透任意階層 BOM，隨原料批次與電費係數變動即時重算產品真實碳毛利。"
        ),
        (
            "引擎 B｜綠色 MRP 多目標帕累托規劃", C_TEAL,
            "min  α·Σ c_ij·x_ij + (1−α)·P_carb·Σ e_ij·x_ij\ns.t.  Σ x_ij ≥ D_j,  x_ij ≤ Cap_i,  Lead_ij ≤ L_max",
            "線性規劃掃描權重 α ∈ [0,1]，自動求解兼顧成本、產能、交期與 CBAM 碳稅之最佳採購配比。"
        ),
        (
            "引擎 C｜AI 多代理人與 DQR 數據治理", C_AMBER,
            "DQR = 0.25·TiR + 0.20·GeR + 0.20·TeR + 0.20·Comp + 0.15·Rel\nRule:  Confidence < 85%  ⇒  強制人工覆核佇列",
            "確定性公式引擎隔離 LLM 算術幻覺，低品質係數自動觸發審計警示並標記確信等級。"
        ),
    ]
    for i, (title, col, formula, note) in enumerate(engines):
        y = 1.32 + i * 1.92
        add_card(slide, 8.18, y, 4.67, 1.80, title=title, accent_color=col, fill_color=C_WHITE, top_bar=True, title_size=11.8)
        # 深色公式條
        add_rect(slide, 8.32, y + 0.46, 4.39, 0.64, fill_color=C_DARK_NAVY, rounded=True, radius=0.08)
        add_textbox(
            slide, 8.40, y + 0.48, 4.23, 0.60,
            text=formula, size_pt=9.2, bold=True, color=C_TEAL_BRIGHT,
            line_spacing=1.18, valign=MSO_ANCHOR.MIDDLE, margin_lr=0, margin_tb=0
        )
        add_textbox(slide, 8.32, y + 1.15, 4.39, 0.58, text=note, size_pt=9.8, color=C_SLATE, line_spacing=1.18, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[02:30–03:00｜30秒｜隊員 B]
第二道護城河體現在左側的五層雲地混合架構——我們刻意採用「非侵入式 API 閘道」介接既有鼎新、SAP 或 Oracle ERP，不取代原有系統就能快速上線。
核心層驅動右側三大數學引擎：第一，多階 BOM 遞迴 PCF 與碳調整毛利公式，讓業務一眼看出繳完 CBAM 還剩多少淨利；第二，綠色 MRP 多目標線性規劃，在產能與交期限制下同步最小化採購成本與碳稅；第三，DQR 數據品質五維評分搭配確定性計算隔離層——LLM 只負責讀取非結構化文件與推薦係數，絕不讓 LLM 自己做四則運算，徹底防堵 AI 幻覺！
""")


def build_slide_07_ss01(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 7, "系統實機展示（一）：碳營運總覽儀表板",
        "實機展示（一）：碳營運總覽儀表板讓決策層一秒掌握全廠碳排、CBAM 曝險與減碳進度"
    )

    add_framed_image(
        slide, "ss01", 0.48, 1.32, 8.48, 5.66,
        caption="實機畫面 1：CarbonLedger AI-ERP 碳營運總覽儀表板（Green ERP Cockpit｜1440×900 實機截圖）"
    )

    callouts = [
        ("全廠排放即時可視化", C_NAVY,
         f"即時彙總 Scope 1 ({METRICS['scope1']})、Scope 2 ({METRICS['scope2']})、Scope 3 ({METRICS['scope3']}) 合計 {METRICS['scope_total']} tCO2e，月度趨勢與目標落差一目了然。"),
        ("碳風險直接財務化", C_TEAL,
         f"同步換算歐盟 CBAM 憑證曝險、年度預估節省金額與整體碳調整毛利率，讓 CFO 與廠長說同一種商業語言。"),
        ("主動式異常排碳預警", C_AMBER,
         "即時監測高耗能機台尖峰用電異常、供應商 PCF 到期與 DQR 偏低項目，於結帳前即時推播矯正行動。"),
    ]
    for i, (title, col, desc) in enumerate(callouts):
        y = 1.32 + i * 1.92
        add_card(slide, 9.14, y, 3.71, 1.78, title=title, accent_color=col, fill_color=C_WHITE, left_bar=True, title_size=12.5)
        add_textbox(slide, 9.32, y + 0.48, 3.40, 1.20, text=desc, size_pt=10.5, color=C_SLATE, line_spacing=1.25, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[03:00–03:20｜20秒｜隊員 C（系統展示主講）]
接下來第 7 到第 12 頁，各位看到的全部都是我們已經寫好、並將在稍後現場操作給各位看的真實系統畫面。
首先是「碳營運總覽儀表板」：它把過去散落在工廠電表、採購報表與環安衛資料夾裡的 20,950 噸碳排，整合到單一管理戰情室；更關鍵的是直接把公噸轉換為新台幣 CBAM 曝險金額與異常預警，讓管理層每天打開就能即時決策。
""")


def build_slide_08_ss02(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 8, "系統實機展示（二）：雙式碳帳本與 ERP 交易中心",
        "實機展示（二）：新增 PO／WO／SO 即刻過帳雙式碳帳本，試算平衡鎖死零誤差",
        badge_text="LIVE DEMO 亮點 #1"
    )

    add_framed_image(
        slide, "ss02", 0.48, 1.32, 8.48, 5.66,
        caption="實機畫面 2：雙式碳帳本與 ERP 交易中心（即時過帳財務分錄＋借貸碳分錄＋試算平衡驗算）"
    )

    callouts = [
        ("一鍵新增交易即時入帳", C_TEAL,
         "於系統輸入模擬採購單、工單或銷貨單，後端引擎立即同步寫入財務與碳排雙分錄，無需人工二次登打。"),
        ("試算表借貸平衡鎖死", C_NAVY,
         "畫面上方即時顯示總借方 (ΣDr) 與總貸方 (ΣCr) 差額檢核（0.00 tCO2e），不平衡交易自動阻斷。"),
        ("單據→憑證→係數全追溯", C_MID_NAVY,
         "每筆分錄標註來源單號、能源署係數版本（0.474 / 114年產業 0.466）與 DQR 等級，直接滿足外部確信抽核。"),
    ]
    for i, (title, col, desc) in enumerate(callouts):
        y = 1.32 + i * 1.92
        add_card(slide, 9.14, y, 3.71, 1.78, title=title, accent_color=col, fill_color=C_WHITE, left_bar=True, title_size=12.5)
        add_textbox(slide, 9.32, y + 0.48, 3.40, 1.20, text=desc, size_pt=10.5, color=C_SLATE, line_spacing=1.25, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[03:20–03:40｜20秒｜隊員 C]
第二個模組是我們 Live Demo 的第一個高潮——「雙式碳帳本與 ERP 交易中心」。
等一下我會在現場親自新增一筆工單交易，讓評審親眼看到：按下送出的一瞬間，右側借貸碳分錄自動生成、總帳試算表同步更新且借貸差額嚴格等於 0.00，真正把會計內控的嚴謹度帶進碳管理。
""")


def build_slide_09_ss03(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 9, "系統實機展示（三）：多階 BOM 碳足跡與碳調整毛利",
        "實機展示（三）：穿透三支 CBAM 納管 SKU 多階 BOM，即時揭露「碳調整後真實毛利」"
    )

    add_framed_image(
        slide, "ss03", 0.48, 1.32, 8.05, 5.66,
        caption="實機畫面 3：多階 BOM 產品碳足跡展開與歐盟預設值／實測值／綠色最佳化毛利即時模擬"
    )

    # 右上：3 SKU 精簡實證對照表
    add_textbox(slide, 8.70, 1.32, 4.15, 0.30, text="3 支 CBAM 納管 SKU 單位碳排 (tCO2e/噸)", size_pt=11.5, bold=True, color=C_NAVY, margin_lr=0, margin_tb=0)
    t_shp = slide.shapes.add_table(4, 4, Inches(8.70), Inches(1.66), Inches(4.15), Inches(2.42))
    tbl = t_shp.table
    for idx, w in enumerate([1.62, 0.78, 0.85, 0.90]):
        tbl.columns[idx].width = Inches(w)

    for c, h_t in enumerate(["產品 SKU", "EU 預設", "實測 BOM", "綠色優化"]):
        style_cell(tbl.cell(0, c), h_t, size_pt=9.5, bold=True, color=C_WHITE, fill_color=C_NAVY, align=PP_ALIGN.CENTER)

    short_names = ["M12 不鏽鋼螺栓", "6061 鋁合金法蘭", "S45C 碳鋼螺帽"]
    for r_i, sku in enumerate(METRICS["skus"], start=1):
        bg = C_WHITE if r_i % 2 == 1 else C_ROW_ALT
        style_cell(tbl.cell(r_i, 0), f"{short_names[r_i-1]}\n({sku['cn']})", size_pt=9.0, bold=True, color=C_NAVY, fill_color=bg)
        style_cell(tbl.cell(r_i, 1), sku["default"], size_pt=9.8, color=C_CORAL, fill_color=bg, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(r_i, 2), sku["actual"], size_pt=9.8, bold=True, color=C_NAVY, fill_color=bg, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(r_i, 3), f"{sku['opt']}\n({sku['drop_vs_def']})", size_pt=9.2, bold=True, color=C_TEAL, fill_color=C_MINT_BG, align=PP_ALIGN.CENTER)

    # 右下：商業決策洞察卡
    add_card(slide, 8.70, 4.24, 4.15, 2.74, title="為什麼「碳調整毛利」決定生死？", accent_color=C_TEAL, fill_color=C_WHITE, top_bar=True, title_size=12)
    add_rich_bullets(
        slide, 8.84, 4.72, 3.86, 2.18,
        [
            ("鋁合金法蘭毛利修復 +5.3%p：", "歐盟預設碳後毛利由 26% 急墜至 14.38%；透過實測與綠色再生鋁壓至 3.85 噸（-54.2%），毛利強勢修復至 19.7%！"),
            ("全歐盟組合毛利 +4.1%p：", "三支 CBAM 產品加權碳調整毛利從 14.3% 升至 18.4%，於報價階段即守住獲利防線。"),
        ],
        size_pt=10.3, bullet_color=C_TEAL, space_after=6
    )

    set_speaker_notes(slide, """
[03:40–04:00｜20秒｜隊員 C]
第三個模組深入製造業的核心——多階 BOM 產品碳足跡。我們以銳鋒外銷歐盟的三支主力 CBAM 產品為例：高強度不鏽鋼螺栓、6061 鋁合金法蘭與碳鋼螺帽。
看右側表格最驚人的是鋁合金法蘭：如果拿不出實測數據，歐盟預設值高達每噸 8.40 噸碳排；透過系統展開 BOM 實測可降到 6.12 噸，再結合再生鋁綠色採購更可壓到 3.85 噸，大降 54.2%，直接把原本被碳稅吃掉的毛利完整救回來！
""")


def build_slide_10_ss04(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 10, "系統實機展示（四）：AI 多代理人憑證解析工作台",
        "實機展示（四）：多代理人 AI 秒級解析台電／MTC／油單，以 DQR 人機協作根治幻覺",
        badge_text="LIVE DEMO 亮點 #2"
    )

    add_framed_image(
        slide, "ss04", 0.48, 1.32, 8.48, 5.66,
        caption="實機畫面 4：AI 多代理人憑證解析工作台（OCR 擷取 → 係數庫匹配 → DQR 評等 → 一鍵核准入帳）"
    )

    steps = [
        ("Step 1｜文件視覺 OCR 代理人", C_NAVY, "自動解析台電高壓電費單（347,500 kWh）、鋼廠 MTC 與中油油單，精準驗算尖峰／半尖峰／離峰度數零誤差。"),
        ("Step 2｜RAG 係數與 DQR 代理人", C_TEAL, "匹配能源署版本化係數（0.474 / 114年產業 0.466）並評定 DQR 1.1 A+ 級與信心度 98.7%，確定性引擎隔離算術幻覺。"),
        ("Step 3｜Human-in-the-Loop 覆核", C_AMBER, "生成 C-1201／C-2201 雙式分錄草稿；人員並列核對原單後點選「一鍵核准過帳至碳帳本」，同步留存確信佐證。"),
    ]
    for i, (title, col, desc) in enumerate(steps):
        y = 1.32 + i * 1.92
        add_card(slide, 9.14, y, 3.71, 1.78, title=title, accent_color=col, fill_color=C_WHITE, left_bar=True, title_size=12.0)
        add_textbox(slide, 9.32, y + 0.48, 3.40, 1.20, text=desc, size_pt=10.4, color=C_SLATE, line_spacing=1.24, margin_lr=0, margin_tb=0)

    set_speaker_notes(slide, """
[04:00–04:20｜20秒｜隊員 C]
第四個模組是 Live Demo 第二個高潮——「AI 多代理人憑證解析工作台」。
許多資誠會計師最擔心導入生成式 AI 會產生「幻覺」導致碳盤查違規。我們透過三層防線徹底解決：第一，多代理人把「OCR 擷取、係數匹配、DQR 數據評分、分錄草稿」明確切分；第二，所有乘除計算由確定性程式引擎執行；第三，搭配人機協作一鍵覆核機制，讓每一張電費單與鋼廠 MTC 都能秒級入帳且經得起確信考驗。
""")


def build_slide_11_ss05_fig05(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 11, "系統實機展示（五）：綠色 MRP 帕累托最佳化與 CBAM 沙盒",
        "實機展示（五）：綠色 MRP 動態權衡採購與碳稅，達成「降碳且降成本」雙贏",
        badge_text="LIVE DEMO 亮點 #3"
    )

    # 左右雙圖對稱佈局
    add_framed_image(
        slide, "ss05", 0.48, 1.32, 6.08, 4.76,
        caption="實機畫面 5：綠色 MRP 多目標最佳化與 EU CBAM 申報沙盒"
    )
    add_framed_image(
        slide, "fig05", 6.76, 1.32, 6.09, 4.76,
        caption="圖 5：綠色 MRP 帕累托前緣最佳化曲線與三支 SKU 減碳成效對比"
    )

    # 底部亮點總結條
    add_rect(slide, 0.48, 6.20, 12.37, 0.80, fill_color=C_MINT_BG, line_color=C_TEAL, line_pt=1.2, rounded=True, radius=0.08)
    add_textbox(
        slide, 0.70, 6.28, 11.95, 0.64,
        text=f"實證雙贏解：即時拉動 ETS 碳價 (€60–€150) 與成本／碳排權重 → 自動調配高爐鋼／電爐再生鋼／再生鋁錠採購配比 → 降碳 {METRICS['pareto_carbon_drop']}、含碳總採購成本反降 {METRICS['pareto_cost_drop']}，並支援一鍵匯出 EU CBAM 申報 CSV／JSON！",
        size_pt=11.0, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.22, margin_lr=0, margin_tb=0
    )

    set_speaker_notes(slide, f"""
[04:20–04:40｜20秒｜隊員 C]
第五個模組是全系統最具商業價值的核心引擎，也是 Live Demo 的第三個高潮——「綠色 MRP 帕累托最佳化」。
左側是我們的互動決策沙盒，右側則是數學模型算出的帕累托前緣圖：傳統採購一味壓低單價，加上歐盟碳稅後反而最貴；透過我們的綠色 MRP 調配電爐再生鋼與再生鋁錠採購配額，不僅降低碳排 {METRICS['pareto_carbon_drop']}，連同碳稅後的年度總成本反而降低 {METRICS['pareto_cost_drop']}，還能一鍵匯出 EU CBAM 申報檔！
""")


def build_slide_12_ss06_tw_fee(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 12, "台灣在地法規亮點：環境部碳費情境模組",
        "貼合台灣在地法規：內建 2.5 萬噸起徵門檻、300／100／50 三級費率與高碳洩漏係數試算"
    )

    add_framed_image(
        slide, "ss06", 0.48, 1.32, 7.72, 5.66,
        caption="實機畫面 6：台灣碳費三級費率與自主減量計畫合規模擬（支援一般事業與高碳洩漏風險切換）"
    )

    # 右上：法規精準試算表（32,000 噸大型集團情境）
    add_textbox(
        slide, 8.38, 1.32, 4.47, 0.34,
        text=f"大型集團延伸情境（年排 {METRICS['tw_group_tons']} tCO2e）",
        size_pt=12, bold=True, color=C_NAVY, margin_lr=0, margin_tb=0
    )
    t_shp = slide.shapes.add_table(4, 3, Inches(8.38), Inches(1.66), Inches(4.47), Inches(2.26))
    tbl = t_shp.table
    for idx, w in enumerate([1.65, 1.41, 1.41]):
        tbl.columns[idx].width = Inches(w)

    for c, h_t in enumerate(["碳費適用費率", "一般扣除 2.5 萬噸\n(應繳 7,000 噸)", "高碳洩漏係數 0.2\n(應繳 6,400 噸)"]):
        style_cell(tbl.cell(0, c), h_t, size_pt=9.2, bold=True, color=C_WHITE, fill_color=C_NAVY, align=PP_ALIGN.CENTER)

    fee_rows = [
        ("一般費率\nNT$300 / 噸", METRICS["tw_fee_std_300"], METRICS["tw_leakage_300"], C_CORAL),
        ("優惠 B 級 (技術標竿)\nNT$100 / 噸", METRICS["tw_fee_b_100"], METRICS["tw_leakage_100"], C_AMBER),
        ("優惠 A 級 (行業減量)\nNT$50 / 噸", METRICS["tw_fee_a_50"], METRICS["tw_leakage_50"], C_TEAL),
    ]
    for r_i, (tier, v1, v2, col) in enumerate(fee_rows, start=1):
        bg = C_WHITE if r_i % 2 == 1 else C_ROW_ALT
        style_cell(tbl.cell(r_i, 0), tier, size_pt=9.0, bold=True, color=C_NAVY, fill_color=bg)
        style_cell(tbl.cell(r_i, 1), v1, size_pt=10.8, bold=True, color=col, fill_color=bg, align=PP_ALIGN.CENTER)
        style_cell(tbl.cell(r_i, 2), v2, size_pt=10.8, bold=True, color=col, fill_color=C_MINT_BG if r_i == 3 else bg, align=PP_ALIGN.CENTER)

    # 右下：法規精準度亮點卡（拉大卡片高度讓內文從容呼吸）
    add_card(slide, 8.38, 4.08, 4.47, 2.90, title="在地合規細節零死角（對齊環境部最新辦法）", accent_color=C_TEAL, fill_color=C_WHITE, left_bar=True, title_size=11.6)
    add_rich_bullets(
        slide, 8.56, 4.52, 4.18, 2.38,
        [
            ("單廠 vs. 集團＋台歐抵減：", f"銳鋒單廠 S1+S2 ({METRICS['scope12']}t) 免繳；集團逾 2.5 萬噸繳納之台灣碳費，可依 CBAM 主張境外已付碳價抵減。"),
            ("法規排他公式與臨界點：", f"高碳洩漏係數 0.2（須核定減量計畫，*192萬僅對照）且 K=0；32,000 > 交叉點 {METRICS['tw_crossover']} 噸，採 0.2 係數更優！"),
            ("自主減量 ROI 評估：", "優惠 A 級較一般費率大省 83.3%，精準引導企業提報自主減量計畫！"),
        ],
        size_pt=9.6, bullet_color=C_TEAL, space_after=5
    )

    set_speaker_notes(slide, f"""
[04:40–05:00｜20秒｜隊員 C]
除了接軌歐盟，我們也深度落地台灣環境部最新《碳費收費辦法》。銳鋒單廠 Scope 1+2 為 6,100 噸雖未達 2.5 萬噸起徵門檻，但我們為大型集團打造了三級費率情境模擬：
以年排 32,000 噸集團為例，系統精準實作「一般事業扣除 2.5 萬噸 $K$ 值」與「高碳洩漏風險事業套用 0.2 調整係數且不重複扣減免徵額」兩種法定公式；從一般費率 300 元降到優惠 A 級 50 元，碳費可大省 83.3%，直接為企業提報自主減量計畫提供精準財務依據。
""")


def build_slide_13_roi(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 13, "實證量化效益與財務評估",
        f"建置 {METRICS['capex']}、{METRICS['payback']}回本：3 年 ROI 達 {METRICS['roi_3yr']} 且具備高度抗碳價波動韌性"
    )

    # 頂部 4 大財務 KPI 橫排
    kpis = [
        (METRICS["payback"], "投資回收期", f"僅 {METRICS['payback_yr']}（精確 7.15 個月）", C_TEAL),
        (METRICS["roi_3yr"], "3 年期投資報酬率 (ROI)", f"3 年 TCO {METRICS['tco_3yr']}｜IRR {METRICS['irr']}", C_NAVY),
        (METRICS["npv_6pct"], "3 年淨現值 (NPV @ 6%)", f"累計淨利益 {METRICS['net_profit_3yr']}", C_TEAL),
        (METRICS["annual_benefit"], "保守估計年度總效益", f"人工顧問 186 萬＋CBAM/綠單 265 萬", C_AMBER),
    ]
    for i, (val, lbl, sub, col) in enumerate(kpis):
        add_kpi_tile(slide, 0.48 + i * 3.13, 1.28, 2.98, 1.06, val, lbl, sub, accent=col)

    # 中段主圖：fig06（加大顯示高度讓雙圖更銳利清晰）
    add_framed_image(
        slide, "fig06", 0.48, 2.42, 12.37, 3.86,
        caption="圖 6：歐盟 ETS 碳價敏感度分析（€60–€150/tCO2e）與 CarbonLedger AI-ERP 三年期累積淨現金流回本曲線"
    )

    # 底部精算說明帶
    add_rect(slide, 0.48, 6.36, 12.37, 0.66, fill_color=C_WHITE, line_color=C_NAVY, line_pt=1.0, rounded=True, radius=0.06)
    add_textbox(
        slide, 0.66, 6.40, 12.0, 0.58,
        text=f"敏感度壓力測試洞察：歐盟 CBAM 三支 SKU 年避免超額隱含碳排達 {METRICS['cbam_avoided_exact']} tCO2e（-48.7%），於 €85/噸完全退場等效年省 {METRICS['cbam_full_equiv_saving']}；若 ETS 攀升至 €120～€150/噸，等效年避稅效益更擴大至 NT$2,182 萬～2,727 萬，碳價越高護城河越強！",
        size_pt=10.5, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.20, margin_lr=0, margin_tb=0
    )

    set_speaker_notes(slide, f"""
[05:00–05:30｜30秒｜隊員 D（商業價值與落地主講）]
系統再強，老闆最關心的還是「投這筆錢划不划算？」我們以嚴謹保守口徑進行完整 3 年期財務精算：
初期建置 {METRICS['capex']}（含授權、ERP 介接、電表閘道與確信輔導），年維運 {METRICS['opex']}，3 年總持有成本 TCO 為 {METRICS['tco_3yr']}；而光盤查人力顧問年省 186 萬、加上初期保守的 CBAM 與低碳轉單效益 265 萬，年總效益達 {METRICS['annual_benefit']}、年淨現金流 {METRICS['annual_net_cf']}——只要 {METRICS['payback']}（精確 7.15 個月）就能回本，3 年期 ROI 高達 {METRICS['roi_3yr']}、IRR 達 {METRICS['irr']}、折現率 6% 下 NPV 達 {METRICS['npv_6pct']}！
看左側敏感度曲線更震撼：三支 CBAM 產品年避免超額碳排高達 {METRICS['cbam_avoided_exact']} 噸，在 €85 完全退場時等效年省 {METRICS['cbam_full_equiv_saving']}，未來歐盟碳價若衝上 €150，年避稅價值更上看 2,727 萬！
""")


def build_slide_14_roadmap_comp(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, 14, "落地藍圖、競品比較與產業擴散",
        "6 個月非侵入式分期上線，以 1/5 成本完勝國際大廠，賦能台灣 5 萬家出口中小製造業"
    )

    # 上左：4 階段 6 個月導入藍圖
    add_textbox(slide, 0.48, 1.28, 7.6, 0.30, text="四階段 6 個月輕量導入藍圖（不替換既有 ERP）", size_pt=12, bold=True, color=C_NAVY, margin_lr=0, margin_tb=0)
    phases = [
        ("M1", "盤點與介接", "ERP API 串接\n係數庫建置", C_NAVY),
        ("M2", "帳本與 BOM", "雙式碳帳本上線\n3 SKU PCF 驗證", C_MID_NAVY),
        ("M3", "AI 憑證試跑", "多代理人 OCR 訓練\n智慧電表自動收數", C_TEAL),
        ("M4–M6", "綠採與確信", "綠色 MRP 排程\nPwC 預確信演練", C_AMBER),
    ]
    for i, (m, t, d, col) in enumerate(phases):
        x = 0.48 + i * 2.02
        add_rect(slide, x, 1.62, 1.90, 1.56, fill_color=C_WHITE, line_color=col, line_pt=1.2, rounded=True, radius=0.06)
        add_rect(slide, x, 1.62, 1.90, 0.36, fill_color=col)
        add_textbox(slide, x, 1.64, 1.90, 0.32, text=f"{m}｜{t}", size_pt=10.2, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin_lr=0, margin_tb=0)
        add_textbox(slide, x + 0.08, 2.06, 1.74, 1.04, text=d, size_pt=9.8, color=C_INK, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, line_spacing=1.28, margin_lr=0, margin_tb=0)

    # 上右：中小企業擴散潛力卡
    add_card(slide, 8.68, 1.32, 4.17, 1.86, title="台灣中小製造業高複製擴散潛力", accent_color=C_TEAL, fill_color=C_MINT_BG, border_color=C_TEAL, left_bar=True, title_size=12)
    add_rich_bullets(
        slide, 8.86, 1.74, 3.88, 1.38,
        [
            ("目標市場：", "台灣逾 5 萬家扣件、手工具、鋁件與精密機械外銷中小廠。"),
            ("訂閱分級：", "提供 SaaS 輕量版（月費 3.8 萬起）降低中小企業導入門檻。"),
            ("生態介接：", "標準 Connector 支援鼎新 Workflow/T100、SAP 與 Oracle。"),
        ],
        size_pt=9.6, bullet_color=C_TEAL, space_after=3
    )

    # 下半部：競品優勢對照矩陣
    add_textbox(slide, 0.48, 3.34, 12.37, 0.30, text="市售主流方案 vs. CarbonLedger AI-ERP 核心競爭力比較矩陣", size_pt=12, bold=True, color=C_NAVY, margin_lr=0, margin_tb=0)
    t_shp = slide.shapes.add_table(6, 5, Inches(0.48), Inches(3.68), Inches(12.37), Inches(3.28))
    tbl = t_shp.table
    for idx, w in enumerate([2.57, 2.70, 2.40, 2.40, 2.30]):
        tbl.columns[idx].width = Inches(w)

    c_headers = ["比較維度", "CarbonLedger AI-ERP (本系統)", "國際大廠 (如 SAP SFM)", "本土外掛碳盤查平台", "傳統 ERP + Excel"]
    for c, h_t in enumerate(c_headers):
        bg = C_TEAL if c == 1 else C_NAVY
        style_cell(tbl.cell(0, c), h_t, size_pt=10, bold=True, color=C_WHITE, fill_color=bg, align=PP_ALIGN.CENTER)

    comp_rows = [
        ("導入成本與時程", "★ 240萬 / 6個月 (支援訂閱)", "高昂 (千萬級 / 12–18個月)", "中低 (50–150萬 / 2–4個月)", "軟體低，隱性人力成本極高"),
        ("交易級雙式碳帳本", "★ 原生借貸平衡＋確信底稿", "○ 需高度客製搭配 S/4HANA", "✕ 僅年度／月度彙總填報", "✕ 無帳本、極易重複計算"),
        ("多階 BOM 碳調整毛利", "★ 實時捲算＋接單前試算", "◎ 強，但高度綁定原廠 ERP", "△ 多停留在組織型盤查", "✕ 無法穿透多階製程碳排"),
        ("AI 憑證解析與防幻覺", "★ 多代理人＋DQR＋人工覆核", "△ 部分模組另購，在地單據弱", "△ 基礎 OCR，缺 DQR 確信控管", "✕ 全人工鍵入與對帳"),
        ("綠色 MRP＋台灣碳費", "★ 帕累托綠採＋CBAM/碳費雙軌", "△ 偏重歐盟，缺乏台灣碳費細節", "△ 有報表，但無 MRP 採購最佳化", "✕ 完全無法最佳化"),
    ]
    for r_i, vals in enumerate(comp_rows, start=1):
        bg = C_WHITE if r_i % 2 == 1 else C_ROW_ALT
        for c_i, val in enumerate(vals):
            is_ours = (c_i == 1)
            style_cell(
                tbl.cell(r_i, c_i), val,
                size_pt=9.4, bold=(c_i == 0 or is_ours),
                color=(C_TEAL if is_ours else (C_NAVY if c_i == 0 else C_INK)),
                fill_color=(C_MINT_BG if is_ours else bg),
                align=PP_ALIGN.LEFT if c_i == 0 else PP_ALIGN.CENTER
            )

    set_speaker_notes(slide, """
[05:30–05:50｜20秒｜隊員 D]
最後在落地與商業擴散上，我們設計 6 個月四階段非侵入式導入路徑，完全不替換企業既有 ERP。
請看下方競品比較表：國際大廠如 SAP SFM 動輒千萬起跳且高度綁定 S/4HANA，中小企業根本買不起；而台灣本土碳盤查工具大多屬於「事後填報」，缺乏雙式碳帳本與綠色 MRP 採購最佳化。CarbonLedger AI-ERP 精準卡位「高確信度 × 事前減碳決策 × 中小企業可負擔」的黃金甜蜜點，更可推出 SaaS 訂閱版擴散至全台逾 5 萬家出口中小製造業！
""")


def build_slide_15_closing_demo(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_DARK_NAVY)

    # 頂部與底部裝飾色帶
    add_rect(slide, 0, 0, 13.333, 0.14, fill_color=C_TEAL_BRIGHT)
    add_rect(slide, 0, 7.36, 13.333, 0.14, fill_color=C_TEAL)

    # 核心總結金句
    add_textbox(
        slide, 0.8, 0.52, 11.73, 0.36,
        text="SUMMARY & LIVE SYSTEM DEMONSTRATION",
        size_pt=11, bold=True, color=C_TEAL_BRIGHT, align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0
    )
    add_textbox(
        slide, 0.8, 0.96, 11.73, 0.82,
        text="從「被動合規成本」邁向「主動低碳競爭力」",
        size_pt=34, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0
    )

    # 三大總結支柱
    pillars = [
        ("即時化", "交易即碳帳", "ERP 單據同步平衡過帳\n盤查人時直降 85%"),
        ("智慧化", "AI 控碳與綠採", "DQR 防幻覺解析憑證\n綠色 MRP 降碳又省錢"),
        ("確信化", "審計零斷層", "全鏈路稽核軌跡留痕\n雙軌合規 CBAM＋碳費"),
    ]
    for i, (tag, title, desc) in enumerate(pillars):
        x = 0.85 + i * 4.02
        add_rect(slide, x, 2.04, 3.60, 1.56, fill_color=C_NAVY, line_color=C_TEAL_BRIGHT, line_pt=1.2, rounded=True, radius=0.08)
        add_textbox(slide, x + 0.18, 2.16, 3.24, 0.30, text=tag, size_pt=11, bold=True, color=C_TEAL_BRIGHT, align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0)
        add_textbox(slide, x + 0.18, 2.48, 3.24, 0.38, text=title, size_pt=17, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0)
        add_textbox(slide, x + 0.18, 2.92, 3.24, 0.60, text=desc, size_pt=10.5, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER, line_spacing=1.22, margin_lr=0, margin_tb=0)

    # Live Demo 啟動大卡
    add_rect(slide, 0.85, 3.92, 11.63, 2.48, fill_color=RGBColor(0x0B, 0x4F, 0x52), line_color=C_TEAL_BRIGHT, line_pt=2.0, rounded=True, radius=0.08)
    add_textbox(
        slide, 1.15, 4.08, 7.2, 0.44,
        text="▶  現場實機系統演示（Live Demo）即刻啟動",
        size_pt=20, bold=True, color=C_WHITE, margin_lr=0, margin_tb=0
    )
    # 右上 URL 膠囊
    url_pill = add_rect(slide, 8.65, 4.08, 3.55, 0.48, fill_color=C_DARK_NAVY, line_color=C_TEAL_BRIGHT, line_pt=1.2, rounded=True, radius=0.4)
    tf = url_pill.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = METRICS["demo_url"]
    set_run_font(r, size_pt=14, bold=True, color=C_TEAL_BRIGHT)

    # 高潮三連擊步驟卡
    demo_steps = [
        ("高潮 ①｜雙式碳帳本", "現場新增模擬工單 (WO)\n毫秒生成借貸碳分錄＋試算平衡"),
        ("高潮 ②｜AI 憑證解析", "一鍵解析台電高壓電費單\n展示多代理人推理＋DQR 核准入帳"),
        ("高潮 ③｜綠色 MRP 沙盒", "即時拉動歐盟 ETS 碳價拉桿\n動態重算採購配比＋匯出 CBAM 檔"),
    ]
    for i, (t, d) in enumerate(demo_steps):
        x = 1.15 + i * 3.74
        add_rect(slide, x, 4.74, 3.52, 1.42, fill_color=C_DARK_NAVY, line_color=C_TEAL, line_pt=1.0, rounded=True, radius=0.08)
        add_textbox(slide, x + 0.14, 4.86, 3.24, 0.36, text=t, size_pt=12.5, bold=True, color=C_TEAL_BRIGHT, align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0)
        add_textbox(slide, x + 0.14, 5.26, 3.24, 0.80, text=d, size_pt=10.5, color=C_WHITE, align=PP_ALIGN.CENTER, line_spacing=1.28, margin_lr=0, margin_tb=0)

    # 致謝底欄
    add_textbox(
        slide, 0.85, 6.66, 11.63, 0.45,
        text=f"感謝各位評審委員聆聽與指導 ｜ {METRICS['team_name']} ｜ 立即切換瀏覽器實機演示",
        size_pt=13, bold=True, color=RGBColor(0xCB, 0xD5, 0xE1), align=PP_ALIGN.CENTER, margin_lr=0, margin_tb=0
    )

    set_speaker_notes(slide, f"""
[05:50–06:00｜10秒｜隊員 A（銜接 Live Demo）]
各位評審，CarbonLedger AI-ERP 透過即時化、智慧化、確信化三大價值，幫助台灣製造業把被動合規成本轉化為主動低碳競爭力。
接下來最後 4 分鐘，我們不紙上談兵，請直接切換至本機實機系統 {METRICS['demo_url']}，為各位現場演出「即時新增工單自動過帳、AI 解析台電電費單、以及拉動歐盟 ETS 碳價拉桿」高潮三連擊！（切換視窗至瀏覽器）
""")


# ==============================================================================
# 5. 主程式入口
# ==============================================================================
def build_deck(strict=False):
    global MISSING_IMAGES
    MISSING_IMAGES = []

    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # 設定匿名安全簡報中繼資料 (不洩漏學校或個人姓名)
    prs.core_properties.title = f"{METRICS['project_short']} 決賽現場簡報"
    prs.core_properties.author = METRICS["team_name"]
    prs.core_properties.subject = f"{METRICS['competition_name']}｜雙式碳帳本與多代理人 AI 綠色 ERP"

    builders = [
        build_slide_01_cover,
        build_slide_02_crisis,
        build_slide_03_benchmark,
        build_slide_04_solution,
        build_slide_05_carbon_ledger,
        build_slide_06_architecture,
        build_slide_07_ss01,
        build_slide_08_ss02,
        build_slide_09_ss03,
        build_slide_10_ss04,
        build_slide_11_ss05_fig05,
        build_slide_12_ss06_tw_fee,
        build_slide_13_roi,
        build_slide_14_roadmap_comp,
        build_slide_15_closing_demo,
    ]
    for fn in builders:
        fn(prs)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT_PATH))

    print(f"[OK] Saved {len(prs.slides)}-slide presentation to: {OUT_PATH}")
    if MISSING_IMAGES:
        print(f"[WARN] {len(MISSING_IMAGES)} image(s) not found yet (placeholders inserted):")
        for m in MISSING_IMAGES:
            print(f"   - {m}")
        if strict:
            print("[FAIL] --strict mode requires all referenced images to exist!")
            sys.exit(1)
    else:
        print("[OK] All 11 referenced high-resolution diagrams & live screenshots embedded cleanly!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build CarbonLedger AI-ERP 15-slide final pitch deck.")
    parser.add_argument("--strict", action="store_true", help="Fail if any referenced diagram or screenshot is missing.")
    args = parser.parse_args()
    build_deck(strict=args.strict)
