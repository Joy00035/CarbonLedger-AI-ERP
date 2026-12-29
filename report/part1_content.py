# -*- coding: utf-8 -*-
"""
part1_content.py
================================================================================
2027 E化系統創意應用競賽（CERPS）《競賽作品投稿書》— 前半部內容模組
100% 對齊官方《競賽投稿範本_2027.docx》（看板 #15）、法規文獻庫（#11）與精算數值基準（#12）！

【本模組負責範圍】
  - cover    ：官方封面頁（Section 1，不列頁碼；含「競賽作品投稿書」與官方 4 列資訊表）
  - abstract ：摘要與關鍵字（Section 2，小寫羅馬頁碼 i；精準 280–350 字＋5 關鍵字頓號分隔）
  - ch1      ：一、背景介紹（Section 3 起阿拉伯頁碼從 1 開始；背景動機、最新法規標準、23 筆文獻回顧）
  - ch2      ：二、問題描述（痛點、As-Is Process）（標竿個案銳鋒精密 2026 基線、四大痛點診斷、圖 2-1 fig01）
  - ch3      ：三、解決方案（To-Be Process）前半（整體解方定位、To-Be 跨部門流程改造、圖 3-1 fig02、表 3-1 KPI 對照）
  ※ 註：`三、解決方案（To-Be Process）` 後半（`（三）`五層架構 fig03、`（四）`ERD fig04、`（五）`四大核心演算法）
    由 `part2_content.py` 無縫接續，不重複 H1 標題。

【共用區塊 Schema 規格（供 build_docx.py 與 part2_content.py 統一對接）】
匯出變數：`PART1_SECTIONS`（dict），頂層鍵值：`meta`, `cover`, `abstract`, `ch1`, `ch2`, `ch3`。
標準區塊型別（支援 **粗體** 與 *斜體*）：
  1. {"type": "h1"|"h2"|"h3", "text": str}
  2. {"type": "p", "text": str, "indent": bool (default True)}
  3. {"type": "bullets", "items": list[str]}  # 或單筆 {"type": "bullet", "text": str}
  4. {"type": "callout", "title": str, "lines": list[str]}
  5. {"type": "table", "id": str, "caption": str, "headers": list[str],
      "rows": list[list[str]], "col_widths_cm": list[float],
      "font_size": float (optional), "right_align_cols": list[int] (optional),
      "source": str (optional)}
  6. {"type": "figure", "id": str, "filename": str, "path": str,
      "caption": str, "source": str, "width_cm": float, "max_height_cm": float (optional)}
  7. {"type": "formula", "title": str, "formula": str, "lines": list[str]}
================================================================================
"""

from __future__ import annotations

from pathlib import Path

# ------------------------------------------------------------------------------
# 全隊統一精確數值基準表（100% 對齊 compliance-auditor #12 與 researcher #11）
# ------------------------------------------------------------------------------
METRICS = {
    "company_name": "銳鋒精密工業股份有限公司",
    "revenue_ntd_100m": "8.5",
    "employees": "185",
    "annual_output_tons": "6,200",
    "eu_export_ratio_pct": "42.0%",
    "eu_export_tons": "2,604",
    "elec_ef_2024": "0.474",           # 113 年度官方電力係數（全案鎖定計算口徑）
    "elec_ef_2025_ind": "0.466",       # 114 年度首度產業分流最新係數（2026/06/02 公告）
    "elec_ef_2025_avg": "0.467",
    "scope1": "1,420",
    "scope2": "4,680",
    "scope12": "6,100",
    "scope3": "14,850",
    "total_ghg": "20,950",
    "group_ghg_scenario": "32,000",
    "asis_hours": "1,280",
    "tobe_hours": "192",
    "hours_reduction_pct": "85.0%",
    "annual_labor_consult_saving_wan": "186",
    "sku_default_total": "10,663.30",
    "sku_actual_total": "7,922.68",
    "sku_mrp_total": "5,468.32",
    "stage1_avoided_tco2e": "2,740.62",
    "stage2_avoided_tco2e": "2,454.36",
    "stage2_reduction_pct": "31.0%",   # 精確 30.98%
    "cbam_avoided_tco2e": "5,194.98",  # 約 5,195 tCO2e/年（總降 -48.72%）
    "cbam_total_reduction_pct": "48.7%",
    "ets_price_eur": "85",
    "fx_eur_twd": "35.0",
    "ets_price_twd": "2,975",
    "cbam_2034_equiv_saving_wan": "1,545.5",
    "cbam_early_benefit_wan": "265",
    "initial_capex_wan": "240",
    "annual_opex_wan": "48",
    "tco_3yr_wan": "384",
    "annual_benefit_wan": "451",
    "annual_net_cf_wan": "403",
    "cum_net_profit_3yr_wan": "969",
    "payback_months": "7.2",           # 精確 7.15 個月（0.60 年）
    "roi_3yr_pct": "252.3%",           # 精確 252.34%（TCO 基礎：969 / 384）
    "npv_6pct_wan": "837.2",
    "irr_pct": "158.2%",
}

DIAGRAM_DIR = str(Path(__file__).resolve().parents[1] / "assets" / "diagrams")

# ------------------------------------------------------------------------------
# 封面資訊（cover）— 100% 對齊《競賽投稿範本_2027.docx》官方 4 列資訊表（Section 1，無頁碼）
# ------------------------------------------------------------------------------
COVER_INFO = {
    "doc_type": "競賽作品投稿書",
    "competition": "2027 E化系統創意應用競賽",
    "organizers": (
        "指導單位：國家科學及技術委員會　主辦單位：逢甲大學\n"
        "承辦單位：中華企業資源規劃學會（CERPS）　贊助單位：財團法人資誠教育基金會"
    ),
    "title": "CarbonLedger AI-ERP：以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台",
    "title_short": "CarbonLedger AI-ERP",
    "subtitle": "以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台",
    "project_title_en": (
        "CarbonLedger AI-ERP: A Real-Time Green E-Business Decision Platform for Manufacturing "
        "Driven by Double-Entry Carbon Ledger and Multi-Agent AI"
    ),
    "slogan": "交易級借貸平衡碳帳本 × 多階 BOM 產品碳足跡 × AI 多代理人憑證解析 × 綠色 MRP 多目標最佳化",
    "team_name": "碳鏈智造隊",
    "affiliation": "[請完整列出所有作者之學校與系所]",
    "advisor": "[請填寫指導教師姓名]",
    "members": "[請依序填寫所有作者姓名，組長列第一位]",
    "official_table_rows": [
        ["團隊名稱", "碳鏈智造隊"],
        ["學校系所", "[請完整列出所有作者之學校與系所]"],
        ["指導教師", "[請填寫指導教師姓名]"],
        ["團隊成員", "[請依序填寫所有作者姓名，組長列第一位]"],
    ],
    "date": "中華民國 115 年 12 月（2026 年 12 月）",
}

# ------------------------------------------------------------------------------
# 摘 要與關鍵字（abstract）— Section 2 獨立 1 頁（小寫羅馬頁碼 i），嚴守 280–350 字規定
# ------------------------------------------------------------------------------
ABSTRACT_PARAGRAPHS = [
    (
        "隨 EU CBAM 於 2026 年正式收費並於 2027 年首繳，加上台灣碳費與品牌範疇三稽核，出口製造業面臨合規與毛利雙重衝擊。"
        "惟現行 ERP 欠缺碳流引擎，人工事後補帳致數據延遲 6 至 10 個月、被迫適用懲罰預設值且缺確信軌跡。"
    ),
    (
        "本研究提出 **CarbonLedger AI-ERP**，整合交易級雙式碳帳本、多階 BOM 動態產品碳足跡與碳調整毛利、"
        "防幻覺多代理人 AI 憑證解析與 DQR 評等，及綠色 MRP 帕累托最佳化與雙法規沙盒。"
        f"經全端原型與模擬個案「銳鋒精密工業」實證，盤查人時降 {METRICS['hours_reduction_pct']}（1,280 降至 192 小時），"
        f"年避超額碳排 {METRICS['cbam_avoided_tco2e']} tCO2e（-{METRICS['cbam_total_reduction_pct']}），"
        f"三年期 ROI 達 {METRICS['roi_3yr_pct']}、NPV NT${METRICS['npv_6pct_wan']} 萬、回收期 {METRICS['payback_months']} 個月。"
    ),
]

ABSTRACT_KEYWORDS = [
    "雙式碳帳本",
    "綠色 ERP",
    "多代理人 AI",
    "歐盟碳邊境調整機制",
    "產品碳足跡",
]

ABSTRACT_SECTION = {
    "title": "摘　要",
    "paragraphs": ABSTRACT_PARAGRAPHS,
    "keywords": ABSTRACT_KEYWORDS,
}

# ------------------------------------------------------------------------------
# 一、背景介紹（ch1）— Section 3 起始（阿拉伯頁碼 1），約 2.5 頁
# ------------------------------------------------------------------------------
CH1_BLOCKS = [
    {"type": "h1", "text": "一、背景介紹"},

    {"type": "h2", "text": "（一）研究背景與動機"},
    {
        "type": "p",
        "text": (
            "全球淨零轉型正由自願性永續揭露全面演進為具強制約束力之跨國碳定價壁壘。"
            "歐盟依據《碳邊境調整機制規章》（Regulation (EU) 2023/956，簡稱 EU CBAM）及其最新 Omnibus 簡化修正案（Regulation (EU) 2025/2083），"
            "已於 **2026 年 1 月 1 日正式結束過渡期邁入憑證收費期**；歐盟進口商凡單年累計輸入納管品項逾 **50 公噸**，"
            "須於 2027 年 2 月 1 日起購買憑證，並於 **2027 年 9 月 30 日前**完成 2026 年度首次申報與 100% 清繳（European Union, 2023, 2025）。"
            "首波納管之鋼鐵扣件（CN 7318）與精密鋁合金件（CN 7616）直擊台灣出口主力聚落；"
            "若製造商無法出具符合 ISO 14067 產品碳足跡標準（International Organization for Standardization [ISO], 2018a）且經第三方確信之實測數據，"
            "將被迫採用含懲罰性溢價之歐盟官方預設值，直接侵蝕產品報價與歐洲市場競爭力。"
        ),
    },
    {
        "type": "p",
        "text": (
            "國內外減碳法制與供應鏈稽核亦同步收緊。我國為落實 2050 淨零排放路徑（國家發展委員會，2022），"
            "於 2023 年修正公布《氣候變遷因應法》（總統府，2023），環境部更於 2024 年陸續發布《碳費收費辦法》（環境部，2024a）、《自主減量計畫管理辦法》（環境部，2024b）與《碳費徵收費率》（環境部，2024c）"
            "（一般費率 NT$300/tCO2e、優惠 B 級 NT$100/tCO2e、優惠 A 級 NT$50/tCO2e），針對年排放達 2.5 萬公噸以上事業自 2025 年起計費並於 2026 年 5 月底前首次繳納。"
            "縱使多數中小型出口製造廠單廠排放尚未達國內起徵門檻，卻同時承受上游鋼鋁廠碳費成本轉嫁，以及國際品牌商依溫室氣體盤查議定書（GHG Protocol）要求逐批揭露範疇三（Scope 3）產品碳排之壓力"
            "（World Resources Institute [WRI] & World Business Council for Sustainable Development [WBCSD], 2011；經濟部中小及新創企業署，2024）。"
        ),
    },
    {
        "type": "p",
        "text": (
            "然而，審視台灣製造業現行企業資源規劃（ERP）系統，雖已能以複式簿記精準控管「物流」與「金流」，卻普遍欠缺原生「碳流（Carbon Flow）」交易引擎（Chofreh et al., 2020）。"
            "企業被迫於年度結束後以人工 Excel 彙整台電電費單、中油油單與鋼廠材質證明（MTC），不僅造成碳資訊滯後 6 至 10 個月且錯誤頻傳，"
            "更因缺乏單據級稽核軌跡而推升會計師與查驗機構之第三方確信成本。"
            "如何將碳會計深度植入企業 e 化交易骨幹，並融合多代理人 AI 與運籌最佳化技術，化被動合規為主動降碳增利，乃台灣製造業數位與淨零雙軸轉型最關鍵之課題。"
        ),
    },

    {"type": "h2", "text": "（二）國內外碳盤查與強制碳定價法規標準解析"},
    {
        "type": "p",
        "text": (
            "為確保系統精準符合 2026–2027 年最新法規與國際確信要求，本研究梳理五大關鍵規範："
            "在國際標準方面，**ISO 14064-1:2018** 確立組織層級溫室氣體量化與五大盤查原則（ISO, 2018b）；"
            "**ISO 14067:2018** 規範產品碳足跡（PCF）「搖籃到大門」系統邊界與多產品分攤規則（ISO, 2018a）；"
            "**WBCSD PACT v3.0** 進一步訂定跨供應鏈 PCF 數位交換與數據品質評等（DQR）標準，成為國際品牌審核一次實測數據的核心依據（World Business Council for Sustainable Development [WBCSD], 2025）。"
            "在強制碳定價方面，歐盟 Omnibus 修正案除確立 50 噸豁免門檻與 2027/09/30 首度清繳外，亦將季度憑證持倉調降至 50%（European Union, 2025）；"
            "台灣碳費制度則區分「一般事業扣除起徵門檻 *K* = 25,000 噸」與「高碳洩漏風險事業具核定自主減量計畫者 *K* = 0 但適用第一期調整係數 0.2」（環境部，2024a, 2024b, 2024c）。"
            "尤須留意的是，經濟部能源署繼 2025 年 4 月公告 113 年度電力排碳係數為 **0.474 kgCO2e/kWh**（經濟部能源署，2025）後，"
            "於 2026 年 6 月 2 日公布 114 年度係數時**首度實施「產業／民生分流」新制**：整體平均 0.467、**產業電力排碳係數 0.466**、民生 0.471 kgCO2e/kWh（經濟部能源署，2026）。"
            "傳統寫死單一係數之 Excel 面對此分流新制極易失準，足見導入「係數版本時效治理」之迫切性（各法規對應之系統功能需求詳見**表 1-1**）。"
        ),
    },
    {
        "type": "table",
        "id": "表 1-1",
        "caption": "表 1-1 國內外核心碳管理法規標準與企業資訊系統功能需求對照表",
        "headers": ["法規 / 國際標準", "管制層級與對象", "2025–2027 核心規範與最新重點", "對綠色 ERP 系統之核心需求"],
        "col_widths_cm": [3.4, 2.8, 5.6, 5.2],
        "font_size": 9.0,
        "rows": [
            [
                "**ISO 14064-1:2018**\n（ISO, 2018b）",
                "組織層級\n（全廠範疇一～三）",
                "六大排放類別量化、重大性鑑別、基準年重算與五大盤查確信原則。",
                "按廠區／部門／期間彙總即時碳帳本，保留版本紀錄與確信抽核軌跡。"
            ],
            [
                "**ISO 14067:2018 與 PACT v3.0**\n（ISO, 2018a; WBCSD, 2025）",
                "產品層級\n（單一 SKU 價值鏈）",
                "搖籃到大門邊界、多階製程分攤，並以 DQR 量化一次實測數據品質。",
                "與 ERP 多階 BOM 及製程路由直接連動，動態捲算 PCF 並標註 DQR 等級。"
            ],
            [
                "**EU CBAM 與 Omnibus**\nReg. 2023/956 & 2025/2083\n（European Union, 2023, 2025）",
                "跨境產品層級\n（CN 7318 扣件 /\nCN 7616 鋁件）",
                "2026 正式起算、50 噸豁免、2027/09/30 首度清繳、季持倉 50%；缺實測值適用懲罰預設值。",
                "追蹤供應商批次 MTC 實測碳排、一鍵匯出 CBAM 申報檔並試算 ETS 曝險。"
            ],
            [
                "**台灣碳費三子法**\n（總統府，2023；\n環境部，2024a, 2024b, 2024c）",
                "國內組織層級\n（年排 ≥2.5 萬噸）",
                "一般 300 / 優惠 B 100 / 優惠 A 50 元；一般扣 K=25,000，高碳洩漏係數 0.2（K=0）。",
                "內建三級費率與高碳洩漏係數沙盒，自動判別 31,250 噸交叉最優方案。"
            ],
            [
                "**能源署電力係數新制**\n（經濟部能源署，2025, 2026）",
                "國內外購電力\n（Scope 2 核算）",
                "113 年為 0.474；114 年首度產業分流為 **0.466 kgCO2e/kWh**（民生 0.471）。",
                "建立「係數版本時效與用戶別治理」主檔，依用電月份自動套用正確係數。"
            ],
        ],
        "source": "資料來源：本研究彙整自國內外官方公告與國際標準（2026）。",
    },

    {"type": "h2", "text": "（三）相關學術文獻探討"},
    {"type": "h3", "text": "1. 永續 ERP（S-ERP）與綠色供應鏈績效"},
    {
        "type": "p",
        "text": (
            "Chofreh 等人（2020）提出永續企業資源規劃（S-ERP）實施框架，強調環境指標必須深度嵌入採購、製造、庫存與財務模組，方能避免碳管理淪為邊緣報表。"
            "Rizki 等人（2022）之實證亦證實綠色供應鏈管理與系統整合能力對企業環境與經濟績效皆具顯著正向貢獻。"
            "惟既有研究多停留於概念藍圖，缺乏面向中小製造業之低成本非侵入式交易級實作。"
        ),
    },
    {"type": "h3", "text": "2. 雙式碳會計與電子碳負債（E-Liability）理論"},
    {
        "type": "p",
        "text": (
            "為根治範疇三盤查之估計偏差與重複計算頑疾，Kaplan 與 Ramanna（2021）於 *Harvard Business Review* 提出開創性之**電子碳負債（E-Liability）會計法**，"
            "主張比照複式簿記與存貨成本累積原理：購入原料或耗電時貸記「碳負債」並借記「原料／電力碳資產」，隨工單加工轉入在製品與製成品，出貨時再轉列「銷貨碳成本」隨產品移轉買方。"
            "此法不僅在數學上恆保借貸平衡（Σ*Dr* = Σ*Cr*），更賦予碳數據等同財報之**審計確信力**，成為本研究「交易級雙式碳帳本」之學理基石。"
        ),
    },
    {"type": "h3", "text": "3. 多模態文件理解與多代理人 AI 治理"},
    {
        "type": "p",
        "text": (
            "針對大量異質 PDF 與紙本憑證，Huang 等人（2022）提出之 **LayoutLMv3** 透過統一文字與圖像預訓練顯著提升表格型企業單據之擷取精準度。"
            "結合自主代理人範式，Wang 等人（2024）指出基於大型語言模型之多代理人協作可透過任務拆解、工具調用與角色覆核強化企業工作流可靠性。"
            "本研究更進一步採「語意擷取與決定性官方係數查表嚴格隔離」架構，結合 WBCSD PACT v3.0 數據品質評等（WBCSD, 2025）與人機核准關卡，從底層杜絕 LLM 幻覺污染碳帳本。"
        ),
    },
    {"type": "h3", "text": "4. 碳定價約束下之綠色供應鏈與多目標最佳化"},
    {
        "type": "p",
        "text": (
            "Benjaafar 等人（2013）於 *IEEE Transactions on Automation Science and Engineering* 證明，在碳定價約束下調整採購批量與供應商配置，常能以遠低於硬體汰換之成本達成顯著減碳。"
            "後續學者進一步深化此領域：Tirkolaee 等人（2020）以多目標規劃解決永續可靠供應商選擇問題；"
            "Gautam 等人（2021）整合綠色供應鏈與再生資源回收決策；Bodendorf 等人（2022）建構供應鏈網路碳足跡熱點評估機制。"
            "本研究承襲上述運籌理論，將歐盟 ETS 碳價、台灣碳費與再生料／綠電比例內生化至綠色 MRP 帕累托最佳化模型，實現成本與減碳雙贏決策。"
        ),
    },
]

# ------------------------------------------------------------------------------
# 二、問題描述（痛點、As-Is Process）（ch2）— 約 2.3 頁（含標竿個案、表 2-1、圖 2-1 fig01）
# ------------------------------------------------------------------------------
CH2_BLOCKS = [
    {"type": "h1", "text": "二、問題描述（痛點、As-Is Process）"},

    {"type": "h2", "text": "（一）標竿個案企業介紹與 2026 基線數據"},
    {
        "type": "callout",
        "title": "【學術倫理與模擬標竿個案資料來源聲明】",
        "lines": [
            (
                f"本研究標竿個案「**{METRICS['company_name']}**」係為恪守學術研究倫理與企業營業秘密保護原則，"
                "依據經濟部中小企業製造統計（經濟部中小及新創企業署，2024）、台灣扣件與鋁件出口公開產業結構、"
                f"經濟部能源署 113 年度官方電力排碳係數（{METRICS['elec_ef_2024']} kgCO2e/kWh；經濟部能源署，2025）"
                "及 EU CBAM 公開稅則參數建構之**實證模擬標竿個案（Empirical Simulation Benchmark Case）**，"
                "全篇報告、系統原型與數學驗證腳本之數據維持 100% 數學一致。"
            ),
        ],
    },
    {
        "type": "p",
        "text": (
            f"「{METRICS['company_name']}」為位於台灣中部精密機械聚落之扣件與精密鋁合金加工出口中小企業，"
            f"年營收 **NT${METRICS['revenue_ntd_100m']} 億元**、員工 **{METRICS['employees']} 人**、年總產量 **{METRICS['annual_output_tons']} 公噸**，"
            f"其中銷往歐盟車用與工業市場佔比高達 **{METRICS['eu_export_ratio_pct']}（精準為 {METRICS['eu_export_tons']} 公噸）**。"
            "廠內涵蓋抽線、冷鍛成型、連續熱處理退火、CNC 精密加工與委外陽極／電鍍等製程，現行僅運行地端標準進銷存與製令 ERP，欠缺碳管理與機台用電自動整合介面。"
        ),
    },
    {
        "type": "p",
        "text": (
            f"依 ISO 14064-1:2018 與 GHG Protocol（ISO, 2018b; WRI & WBCSD, 2011）建立之 2026 年度盤查基線顯示，"
            f"銳鋒精密全廠總排放量為 **{METRICS['total_ghg']} tCO2e**：包含**範疇一（Scope 1）{METRICS['scope1']} tCO2e（6.8%）**"
            "（熱處理天然氣、堆高機柴油與冷媒逸散）；**範疇二（Scope 2）{scope2} tCO2e（22.3%）**"
            "（外購電力約 987.3 萬度，全案統一鎖定 113 年度係數 0.474 kgCO2e/kWh 核算，系統另支援 114 年度產業分流係數 0.466 動態切換）；"
            f"以及高達 **{METRICS['scope3']} tCO2e（70.9%）之範疇三（Scope 3）**（外購鋼鐵線材、6061 鋁錠與委外表面處理隱含碳排）。"
            f"雖單廠範疇一加二為 **{METRICS['scope12']} tCO2e**（未達台灣碳費 2.5 萬公噸起徵門檻；本系統另於第六章納入年排 **{METRICS['group_ghg_scenario']} tCO2e** 之大型母集團情境驗證台灣碳費三級費率），"
            "然因 42.0% 產量直銷歐盟且屬 CBAM 首波納管稅則，正首當其衝承受跨境碳定價壓力。三支代表性 CBAM 納管 SKU 之規格與三軌碳排基準詳見**表 2-1**。"
        ).format(scope2=METRICS["scope2"]),
    },
    {
        "type": "table",
        "id": "表 2-1",
        "caption": "表 2-1 銳鋒精密工業 2026 年度基線與三支 EU CBAM 納管核心 SKU 規格參數表",
        "headers": [
            "產品料號 (SKU) 與品名",
            "歐盟 CN 稅則",
            "年銷歐盟\n(噸)",
            "單位售價\n(NT$/噸)",
            "歐盟預設值\n(tCO2e/噸)",
            "實測 BOM 值\n(tCO2e/噸)",
            "綠色 MRP\n(tCO2e/噸)",
            "總降碳幅度\n(對預設)"
        ],
        "col_widths_cm": [4.2, 1.8, 1.5, 1.9, 1.9, 1.9, 1.9, 1.9],
        "font_size": 8.8,
        "right_align_cols": [2, 3, 4, 5, 6, 7],
        "rows": [
            [
                "**SKU-BOLT-M12**\nM12 高強度不鏽鋼結構螺栓",
                "CN 7318 15",
                "1,450",
                "98,000",
                "2.86",
                "2.14",
                "1.58",
                "-44.8%"
            ],
            [
                "**SKU-FLANGE-AL6061**\n6061-T6 精密鋁合金法蘭件",
                "CN 7616 99",
                "620",
                "215,000",
                "8.40",
                "6.12",
                "3.85",
                "-54.2%"
            ],
            [
                "**SKU-NUT-S45C**\nS45C 碳鋼六角螺帽",
                "CN 7318 16",
                "534",
                "76,000",
                "2.45",
                "1.92",
                "1.48",
                "-39.6%"
            ],
            [
                "**合計 / 加權平均**（歐盟佔比 42.0%）",
                "3 項 CBAM",
                "**2,604**",
                "**121,346**",
                "**4.10**",
                "**3.04**",
                "**2.10**",
                "**-48.7%**"
            ],
        ],
        "source": "資料來源：本研究依據台灣扣件／鋁加工出口公開產業參數與 EU CBAM 稅則建構。",
    },

    {"type": "h2", "text": "（二）現行作業流程（As-Is Process）與四大痛點量化診斷"},
    {
        "type": "p",
        "text": (
            "深入訪析台灣出口製造業面臨之雙重碳衝擊與現行 ERP 斷鏈病徵（詳見**圖 2-1**），銳鋒精密於導入前之現行（As-Is）跨部門盤查、申報與報價作業暴露出四大嚴重結構性痛點："
        ),
    },
    {
        "type": "figure",
        "id": "圖 2-1",
        "filename": "fig01_industry_pain_points.png",
        "path": f"{DIAGRAM_DIR}/fig01_industry_pain_points.png",
        "caption": "圖 2-1 台灣出口製造業 2026–2027 雙重碳衝擊與傳統 ERP 碳資料斷鏈四大痛點示意圖",
        "source": "資料來源：本研究整理繪製。",
        "width_cm": 15.0,
        "max_height_cm": 8.0,
    },
    {
        "type": "bullets",
        "items": [
            f"**痛點一｜跨部門人工補帳負荷沉重（年耗 {METRICS['asis_hours']} 人時）**：採購、生管、財會與環安衛四部門每年須自地端 ERP 匯出上萬筆進銷存明細，並人工彙整 12 期高壓電費單、中油油單及逾 350 份異質 PDF 鋼廠材質證明（MTC），年耗 **{METRICS['asis_hours']} 人時**，連同外部盤查顧問費年耗逾 NT$220 萬元。",
            "**痛點二｜碳排資訊嚴重滯後（延遲 6 至 10 個月）**：受限於年度結束後始人工補帳，待盤查清冊產出時當期訂單早已出貨結案，管理階層完全無法於原物料選商、工單派工與業務報價當下採取預警矯正。",
            f"**痛點三｜缺乏確信證據鏈被迫適用歐盟懲罰性預設值**：因 Excel 試算表欠缺批次憑證溯源與會計防呆稽核，遭歐盟進口商判定實測不可採信而被迫回退預設值。三支主力 SKU 按預設值合計隱含碳排高達 **{METRICS['sku_default_total']} tCO2e/年**，較廠內實測值 **{METRICS['sku_actual_total']} tCO2e/年** 憑空溢估 **{METRICS['stage1_avoided_tco2e']} tCO2e（+34.6%）**；以 SKU-FLANGE-AL6061（8.40 vs. 6.12 tCO2e/噸）為例，在 ETS €85/t（NT$2,975/t）下每公噸即多背負逾 NT$6,780 元潛在碳成本。",
            "**痛點四｜報價與毛利核算未內生化碳成本**：現行 ERP 僅核算直接材料、人工與製造費用，業務部門沿用傳統毛利率對高碳產品報價，未扣除潛在 CBAM 轉嫁成本，導致高碳鋁合金法蘭件實質「碳調整後毛利率」遭隱性侵蝕 4 至 7 個百分點，陷入越接單越失血之決策黑箱。",
        ],
    },
]

# ------------------------------------------------------------------------------
# 三、解決方案（To-Be Process）前半（ch3）— 約 1.7 頁（後半架構/ERD/演算法由 part2 接續）
# ------------------------------------------------------------------------------
CH3_BLOCKS = [
    {"type": "h1", "text": "三、解決方案（To-Be Process）"},

    {"type": "h2", "text": "（一）CarbonLedger AI-ERP 整體解決方案定位"},
    {
        "type": "p",
        "text": (
            "針對第二章診斷出之交易斷鏈、數據滯後、憑證重工與報價黑箱四大痛點，本研究以企業流程再造（BPR）思維提出 **CarbonLedger AI-ERP** 製造業即時綠色 e 化決策平台。"
            "本平台不要求中小企業汰換昂貴既有地端 ERP，而是透過標準 RESTful API／Webhook 非侵入式掛接採購（PO）、製令（WO）與銷貨（SO）單據流，"
            "於底層植入「**交易級雙式碳帳本**」、「**多階 BOM 動態 PCF 與碳調整毛利**」、「**防幻覺多代理人 AI 憑證解析**」與「**綠色 MRP 多目標最佳化**」四大核心引擎，"
            "將企業碳管理由年度被動合規全面重構為即時主動決策閉環。"
        ),
    },

    {"type": "h2", "text": "（二）To-Be 交易級即時綠色 e 化流程改造設計"},
    {
        "type": "p",
        "text": (
            "導入 CarbonLedger AI-ERP 後，銳鋒精密跨部門（採購、生管製造、財務會計、環安衛 ESG 與 AI 碳帳本引擎）之 As-Is 與 To-Be 泳道流程改造對比如**圖 3-1** 所示。"
        ),
    },
    {
        "type": "figure",
        "id": "圖 3-1",
        "filename": "fig02_asis_tobe_process.png",
        "path": f"{DIAGRAM_DIR}/fig02_asis_tobe_process.png",
        "caption": "圖 3-1 銳鋒精密工業 As-Is 傳統人工盤查 vs. To-Be 交易級即時綠色 e 化跨部門流程改造對比圖",
        "source": "資料來源：本研究整理繪製。",
        "width_cm": 15.0,
        "max_height_cm": 8.2,
    },
    {
        "type": "p",
        "text": (
            "如**圖 3-1** 所示，To-Be 流程改造精準打通五大自動化節點："
            "（1）**憑證進件即解析**：供應商 MTC、台電高壓電費單與中油油單上傳後，由多代理人 AI 自動擷取欄位、查詢時效控管之官方係數庫並標註 DQR 等級，人員僅須覆核例外項目後一鍵核准過帳；"
            "（2）**單據觸發雙式同步記帳**：地端 ERP 開立 PO 收料、WO 領料耗電、完工入庫或 SO 出貨單時，系統於 1 秒內同步產生財務分錄與借貸平衡碳分錄（Σ*Dr* = Σ*Cr*），徹底消除跨部門對帳與重複計算；"
            "（3）**多階 BOM 動態 PCF 與報價護欄**：交易過帳即時更新三支 SKU 實測碳足跡與碳調整後毛利率，使業務部門於報價階段即掌握碳價風險；"
            "（4）**綠色 MRP 帕累托智慧選商**：將歐盟 ETS 碳價內生化至採購與排程決策，動態求取傳統高爐料、電爐再生鋼、低碳再生鋁錠及綠電最佳組合，在實測基線上再降碳 **{stage2_pct}（再避 {stage2_t} tCO2e/年）**；"
            "（5）**合規申報與確信底稿一鍵輸出**：自動產製 EU CBAM 結構化申報檔（CSV/JSON）及具憑證雜湊存證與審批日誌之第三方確信查核包，協助會計師快速完成查證。"
            "As-Is 與 To-Be 流程改造前後之核心 KPI 效益彙整如**表 3-1**，後續第（三）至（五）節將進一步闡述五層系統架構、資料庫模型與四大核心數學演算法設計。"
        ).format(
            stage2_pct=METRICS["stage2_reduction_pct"],
            stage2_t=METRICS["stage2_avoided_tco2e"],
        ),
    },
    {
        "type": "table",
        "id": "表 3-1",
        "caption": "表 3-1 銳鋒精密工業 As-Is 現行作業與 To-Be 綠色 e 化核心 KPI 改造對照表",
        "headers": ["評估構面與 KPI 指標", "As-Is（現行人工模式）", "To-Be（CarbonLedger AI-ERP）", "量化改善成效"],
        "col_widths_cm": [3.8, 4.3, 4.7, 4.2],
        "font_size": 9.0,
        "rows": [
            [
                "**年度盤查與對帳人時**",
                f"跨四部門人工彙整 {METRICS['asis_hours']} 人時/年",
                f"AI 解析＋自動過帳僅 {METRICS['tobe_hours']} 人時/年",
                f"**縮減 {METRICS['hours_reduction_pct']}**（年省 NT${METRICS['annual_labor_consult_saving_wan']} 萬）"
            ],
            [
                "**碳排資訊更新時效**",
                "事後年度補帳，延遲 6–10 個月",
                "ERP 單據即時過帳（< 1 秒延遲）",
                "**年度靜態躍升交易即時可視**"
            ],
            [
                "**碳帳本稽核與確信度**",
                "Excel 單向加總，缺單據溯源",
                "雙式借貸平衡＋雜湊存證＋DQR",
                "**100% 試算平衡、直通第三方確信**"
            ],
            [
                "**EU CBAM 年度隱含碳排**",
                f"採懲罰預設值 {METRICS['sku_default_total']} tCO2e",
                f"實測 {METRICS['sku_actual_total']} → 綠色 MRP {METRICS['sku_mrp_total']}",
                f"**年避 {METRICS['cbam_avoided_tco2e']} tCO2e（-{METRICS['cbam_total_reduction_pct']}）**"
            ],
            [
                "**CBAM 完全退場等效曝險**",
                "ETS €85 下曝險 NT$3,172.3 萬/年",
                "最佳化後曝險降至 NT$1,626.8 萬/年",
                f"**2034 等效年省 NT${METRICS['cbam_2034_equiv_saving_wan']} 萬**"
            ],
            [
                "**業務報價與毛利透明化**",
                "僅核算料工費，忽略碳價侵蝕",
                "報價即時檢視碳調整後毛利率",
                "**防範高碳訂單隱性虧損**"
            ],
            [
                "**採購與製程最佳化決策**",
                "單一最低採購價導向（高碳料）",
                "綠色 MRP 雙目標帕累托動態配額",
                f"**較實測再降碳 {METRICS['stage2_reduction_pct']} 並降總成本**"
            ],
            [
                "**三年期專案財務回報**",
                "純合規沉沒成本，無投資回報",
                f"初期 240 萬／年淨現金流 {METRICS['annual_net_cf_wan']} 萬",
                f"**ROI {METRICS['roi_3yr_pct']}、NPV {METRICS['npv_6pct_wan']} 萬、回本 {METRICS['payback_months']} 月**"
            ],
        ],
        "source": "資料來源：本研究標竿個案實證模型評估彙整（詳細驗證與敏感度分析見第六章）。",
    },
]

# ------------------------------------------------------------------------------
# 統一匯出結構（供 build_docx.py 直接 import）
# ------------------------------------------------------------------------------
PART1_SECTIONS = {
    "meta": {
        "module": "part1_content",
        "version": "3.0-official-2027-template",
        "aligned_with": [
            "Official Template 競賽投稿範本_2027.docx (#15)",
            "specs/competition_rules.md & specs/references_apa7.md (#11, 23 refs)",
            "validation/math_verification.json (#12)",
            "report/build_docx.py",
        ],
        "metrics": METRICS,
        "chapters_covered": [
            "一、背景介紹",
            "二、問題描述（痛點、As-Is Process）",
            "三、解決方案（To-Be Process）［前半：（一）（二）；後半（三）～（五）由 part2_content.py 接續］",
        ],
        "figures_referenced": [
            "fig01_industry_pain_points.png",
            "fig02_asis_tobe_process.png",
        ],
        "tables_defined": ["表 1-1", "表 2-1", "表 3-1"],
    },
    "cover": COVER_INFO,
    "abstract": ABSTRACT_SECTION,
    "ch1": CH1_BLOCKS,
    "ch2": CH2_BLOCKS,
    "ch3": CH3_BLOCKS,
}


if __name__ == "__main__":
    import re

    # 1. 官方摘要字數驗證（硬規定建議 200–350 字，目標 280–350 字）
    abs_text = "".join(ABSTRACT_PARAGRAPHS).replace("**", "").replace("*", "")
    print(f"[Self-Check] Abstract length (chars, no markdown): {len(abs_text)}")
    assert 280 <= len(abs_text) <= 350, f"Abstract length {len(abs_text)} MUST be in [280, 350]!"

    # 2. 掃描 Part 1 全部文字檢查：舊錯誤數值殘留、23 筆文獻覆蓋率、各章字數預算
    chunks = list(ABSTRACT_PARAGRAPHS)
    for key in ("ch1", "ch2", "ch3"):
        blocks = PART1_SECTIONS[key]
        ch_chars = 0
        for b in blocks:
            for fld in ("text", "caption", "title", "source"):
                if fld in b and isinstance(b[fld], str):
                    chunks.append(b[fld])
                    ch_chars += len(b[fld])
            if "items" in b:
                chunks.extend(b["items"])
                ch_chars += sum(len(x) for x in b["items"])
            if "lines" in b:
                chunks.extend(b["lines"])
                ch_chars += sum(len(x) for x in b["lines"])
            if "rows" in b:
                for r in b["rows"]:
                    chunks.extend(str(c) for c in r)
                    ch_chars += sum(len(str(c)) for c in r)
        print(f"[Self-Check] {key}: {len(blocks)} blocks, ~{ch_chars} chars")

    full_text = "\n".join(chunks)

    # 檢查不得出現已淘汰之舊數字、未渲染 LaTeX 或 Markdown 反引號
    banned_nums = ["3,120", "1,810", "1,310", "928 萬", "29.4%", "247.5%", "\\sum", "`"]
    found_banned = [x for x in banned_nums if x in full_text]
    assert not found_banned, f"Found outdated numbers or raw syntax: {found_banned}"
    # 確認沒有殘留 $...$ 數學符號（排除 NT$）
    raw_latex = re.findall(r"(?<!NT)\$[^$\n]+\$", full_text)
    assert not raw_latex, f"Found unrendered LaTeX: {raw_latex}"
    print("[Self-Check] Outdated numbers & Word-clean typography check: PASS (0 issues)")

    # 檢查 APA7 23 筆引用覆蓋（100% 使用 build_docx.audit_citations 完全相同之 Regex）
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
    cited = [k for k, pat in key_patterns.items() if re.search(pat, full_text)]
    missing = [k for k in key_patterns if k not in cited]
    print(f"[Self-Check] APA7 refs cited in Part 1: {len(cited)}/23 | Missing: {missing}")
    assert len(missing) == 0, f"Missing APA7 citations: {missing}"
    print("[Self-Check] ALL CHECKS PASSED 100%!")
