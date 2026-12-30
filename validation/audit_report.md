# CarbonLedger AI-ERP 獨立數學模型、法規公式與交付物合規稽核報告

> **檢查未通過，請勿直接投稿。** 請查看第 3 節，封面資料須由團隊核對。

- 稽核時間：`2026-12-30T15:53:45`
- 稽核腳本：`validation/verify_math_and_compliance.py`

## 1. 個案數據與情境驗算

整合版的截圖與測試輸出見 [驗算紀錄](proposal-results.json)。主站與年度工作台使用不同情境，請分開比較。

- 主站出口三品項的營收加權毛利率依序為 14.54%、17.12%、18.49%。
- 年度工作台只換 M12 鋼材批次，單品毛利率由 17.48% 變為 18.64%。
- 主站列舉 273 組校準情境。年度 MILP 在綠電上限 40% 時列舉 2,592 組，新增預算 300 萬元時選到 2,989,980 元、4,103.038 tCO₂e 的配置。

### 1.1 組織碳盤查基線（銳鋒精密工業股份有限公司，2026 基準）
- 年營收 NT$8.5 億、員工 185 人、年產量 6,200 噸、歐盟出口佔比 42%（精確等於 `2,604.0 噸`，與 3 支 SKU 加總 `1,450 + 620 + 534 = 2,604 噸` **100% 吻合**）。
- Scope 1 = `1,420` tCO2e（6.78%）、Scope 2 = `4,680` tCO2e（22.34%）、Scope 3 = `14,850` tCO2e（70.88%），總計 = **`20,950` tCO2e**。
- 單廠 Scope 1+2 = `6,100` tCO2e（未達台灣碳費 25,000 tCO2e 起徵門檻）。
- 台灣電力排碳係數：經濟部能源署 113 年度（2024）為 `0.474 kgCO2e/kWh`（對應年用電量約 `9,873,418` 度）；114 年度（2025）最新公告首度分流，總平均 `0.467`、**產業電力排碳係數 `0.466 kgCO2e/kWh`**（套用同用電量則 Scope 2 為 `4,601.01` tCO2e）。

### 1.2 三項出口產品碳價情境
| SKU 編號 | 品名 (CN Code) | 歐盟年銷量 (噸) | 參照值 (t/t) | 個案 BOM (t/t) | 綠色 MRP (t/t) | 預設總排 (tCO2e) | 個案總排 (tCO2e) | 最佳化總排 (tCO2e) | 總減碳量 (tCO2e) | 總降幅 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SKU-BOLT-M12 | M12 高強度不鏽鋼結構螺栓 (CN 7318 15) | 1,450 | 2.86 | 2.14 | 1.58 | 4,147.00 | 3,103.00 | 2,291.00 | 1,856.00 | -44.76% |
| SKU-FLANGE-AL6061 | 6061-T6 精密鋁合金法蘭件 (CN 7616 99) | 620 | 8.40 | 6.12 | 3.85 | 5,208.00 | 3,794.40 | 2,387.00 | 2,821.00 | -54.17% |
| SKU-NUT-S45C | S45C 碳鋼六角螺帽 (CN 7318 16) | 534 | 2.45 | 1.92 | 1.48 | 1,308.30 | 1,025.28 | 790.32 | 517.98 | -39.59% |
| **合計** | **3 支 CBAM 核心產品** | **2,604** | — | — | — | **10,663.30** | **7,922.68** | **5,468.32** | **5,194.98** | **-48.72%** |

- 第一階段（個案 BOM 比較參照值）資料基準差額：**`2,740.62 tCO2e/年`**（降幅 `-25.70%`）。
- 第二階段（綠色 MRP 低碳配置較個案基線差額）：**`2,454.36 tCO2e/年`**（降幅 `-30.98%`）。
- 情境總差額：**`5,194.98 tCO2e/年`**（約 `5,195 tCO2e/年`）；以 ETS €85/t × 匯率 35.0（NT$2,975/t）估算，全額碳價差額 **`NT$1,545.51 萬/年`**。
- 本案使用合成資料和固定碳價，差額不代表法定稅費、查證減量或已實現現金收入。

### 1.3 三年期財務模型（樂觀假設，單位為新台幣萬元）
- 初期建置投資（Year 0 CapEx）：**NT$240 萬**（開發授權 120 + ERP 介接 60 + 電表閘道 35 + 訓練與確信輔導 25）。
- 年維運費（OpEx）：**NT$48 萬/年**；3 年總持有成本（TCO）= `240 + 48 × 3` = **NT$384 萬**。
- 樂觀假設每年工時與外部服務效益 186 萬元，另有 265 萬元淨效益，合計 451 萬元。兩項均無實績佐證。
- 年效益改採 93 萬元或 186 萬元，三年 ROI 分別為 −27.34% 或 45.31%。
- 年淨現金流：`451 - 48` = **NT$403 萬/年**；3 年總效益 = **NT$1353 萬**；3 年淨現金流入 = **NT$1209 萬**；3 年累計淨利益 = **NT$969 萬**。
- **3 年期 ROI（TCO 基礎）** = `(1,353 - 384) / 384 = 969 / 384` = **`252.34%`（252.3%）**（若以初期投資 NT$240 萬為分母則為 `403.75%`）。
- **投資回收期（Payback）** = `240 / 403` = **`0.5955` 年 = `7.15` 個月**（約 7.2 個月 / 0.60 年；6% 折現回收期 `7.58` 個月）。
- **淨現值 NPV（折現率 6%）** = `-240 + 380.19 + 358.67 + 338.37` = **`NT$837.22 萬`**（NT$837.2 萬）；**IRR** = **`158.16%`**。

### 1.4 台灣碳費情境試算（單廠擴產情境：年排放 32,000 tCO2e）
- 法源依據：環境部《碳費收費辦法》第 3、5、6 條（2024/08/29 發布）及《碳費徵收費率》（2024/10/21 公告）。
- 核心公式：`碳費 = (年排放量 E - K) × 排放量調整係數值 × 徵收費率`。
- **關鍵臨界點**：比較一般扣除 `K = 25,000`（`E - 25,000`）與高碳洩漏第一期調整係數 `0.2`（`K = 0`，`0.2E`），交叉臨界點為 **`E = 31,250 tCO2e`**。本情境 `32,000 > 31,250`，採高碳洩漏係數 0.2（收費排放量 6,400 噸）優於一般扣 K（7,000 噸）。

| 費率等級 | 費率 (NT$/t) | 一般事業（扣 K=25,000 → 7,000 噸） | 高碳洩漏第一期（K=0, 係數 0.2 → 6,400 噸） |
|---|---:|---:|---:|
| 一般費率 | 300 | NT$210.0 萬 | NT$192.0 萬* |
| 優惠費率 B 級（技術標竿） | 100 | NT$70.0 萬 | NT$64.0 萬 |
| 優惠費率 A 級（行業別削減） | 50 | NT$35.0 萬 | NT$32.0 萬 |

> `*` 註：依《碳費收費辦法》第 6 條，高碳洩漏風險事業須檢具並經核定「自主減量計畫」始適用排放量調整係數 0.2（不適用 K=2.5 萬噸免徵額），優惠費率 B（64 萬）或 A（32 萬）須另核對資格。

## 2. 第一性原理稽核發現之原始草稿算術偏差（已通知全隊修正）
- **[MATH-01 | CRITICAL] 3 支 SKU 歐盟出口總避免隱含碳排 (tCO2e/年)**
  - 原草稿值：3,120 tCO2e（實測取代預設 1,810 + 綠色 MRP 1,310；完全退場等效年省 NT$928 萬）
  - 精確核算值：5,194.98 tCO2e（個案 BOM 與參照差額 2,740.62 + 綠色 MRP 2,454.36；全額碳價試算差額 NT$1,545.51 萬）
  - 說明：依各 SKU 出口噸數 × 單位排放差精確相乘加總：M12 螺栓 1,450×(2.86-1.58)=1,856.00、鋁法蘭 620×(8.40-3.85)=2,821.00、S45C 螺帽 534×(2.45-1.48)=517.98，三項精確合計為 5,194.98 tCO2e （參照 10,663.30 → 個案 BOM 7,922.68 → 綠色 MRP 5,468.32）。原草稿 3,120 與逐項加總相差 2,074.98 tCO2e，整合版已採用重算值。
- **[MATH-02 | HIGH] 綠色 MRP 較個案基線的差異百分比 (%)**
  - 原草稿值：29.4%
  - 精確核算值：30.98% (31.0%)
  - 說明：精算 (7,922.68 - 5,468.32) / 7,922.68 = 30.98%（總降幅較歐盟預設值為 48.72%）。
- **[MATH-03 | CRITICAL] 3 年期投資報酬率 (ROI)**
  - 原草稿值：247.5%
  - 精確核算值：252.34% (252.3%，以 3 年 TCO = NT$384 萬為分母；若以初期投資 240 萬為分母則為 403.75%)
  - 說明：3 年總效益 = 451 × 3 = 1,353 萬；3 年總持有成本 TCO = 240 + 48 × 3 = 384 萬；3 年累計淨利益 = 1,353 - 384 = 969 萬。依標準 TCO 基礎 ROI = 969 / 384 = 252.34%（非 247.5%）。同時檢核 NPV (6%) = NT$837.22 萬（吻合 837 萬）、未折現回收期 = 240/403 = 0.5955 年 = 7.15 個月（約 7.2 個月）。

## 3. 最終交付物自動化合規稽核結果

### 3.1 圖片資源檢查（決賽圖 fig01..06、初賽截圖 ss01..13） — `PASS`
| 類別 | 檔名 | 存在 | 尺寸 | 大小 (KB) | 狀態 |
|---|---|---|---:|---:|---|
| 架構分析圖 | fig01_industry_pain_points.png | True | 3200x1920 | 668.4 | PASS |
| 架構分析圖 | fig02_asis_tobe_process.png | True | 3320x2080 | 664.0 | PASS |
| 架構分析圖 | fig03_system_architecture.png | True | 3320x2120 | 617.8 | PASS |
| 架構分析圖 | fig04_erd_data_model.png | True | 3480x2260 | 678.8 | PASS |
| 架構分析圖 | fig05_pareto_optimization.png | True | 4620x2160 | 901.4 | PASS |
| 架構分析圖 | fig06_cbam_sensitivity_roi.png | True | 4620x2160 | 909.6 | PASS |
| 系統截圖 | ss01_dashboard.png | True | 2880x1800 | 649.5 | PASS |
| 系統截圖 | ss02_carbon_ledger.png | True | 2880x1800 | 804.0 | PASS |
| 系統截圖 | ss03_bom_pcf.png | True | 2880x1800 | 716.5 | PASS |
| 系統截圖 | ss04_ai_copilot.png | True | 2880x1800 | 652.0 | PASS |
| 系統截圖 | ss05_green_mrp.png | True | 2880x1800 | 663.4 | PASS |
| 系統截圖 | ss06_taiwan_carbon_fee.png | True | 2880x1800 | 608.1 | PASS |
| 系統截圖 | ss07_import.png | True | 2312x652 | 84.3 | PASS |
| 系統截圖 | ss08_milp.png | True | 2312x1968 | 246.2 | PASS |
| 系統截圖 | ss09_ai.png | True | 2312x1254 | 243.2 | PASS |
| 系統截圖 | ss10_blocked.png | True | 2312x1198 | 173.2 | PASS |
| 系統截圖 | ss11_annual.png | True | 2312x1952 | 295.1 | PASS |
| 系統截圖 | ss12_margin.png | True | 2312x2086 | 211.7 | PASS |
| 系統截圖 | ss13_audit.png | True | 2312x1754 | 230.6 | PASS |

### 3.2 初賽 Word 檔（`.docx`）合規檢查 — `FAIL`
- 檔案：`碳鏈智造隊_CarbonLedger_AI-ERP.docx`
- Word COM 精確總頁數：`23` 頁（規範：≤ 30 頁）
- 內嵌圖片數量：`13` 張（逐張比對 13 個原始截圖檔）
- 區段版面配置與三段頁碼：`section_numbering_ok=True`；`[{"section": 1, "width_cm": 21.001, "height_cm": 29.7, "a4_portrait_ok": true, "margins_cm": {"top": 2.0, "bottom": 2.0, "left": 2.0, "right": 2.0}, "margins_2cm_ok": true, "pgNumFmt": null, "pgNumStart": null}, {"section": 2, "width_cm": 21.001, "height_cm": 29.7, "a4_portrait_ok": true, "margins_cm": {"top": 2.0, "bottom": 2.0, "left": 2.0, "right": 2.0}, "margins_2cm_ok": true, "pgNumFmt": "lowerRoman", "pgNumStart": "1"}, {"section": 3, "width_cm": 21.001, "height_cm": 29.7, "a4_portrait_ok": true, "margins_cm": {"top": 2.0, "bottom": 2.0, "left": 2.0, "right": 2.0}, "margins_2cm_ok": true, "pgNumFmt": null, "pgNumStart": "1"}]`
- 官方 7 大章節＋第 5 章 4 次標題檢查：`{"h1_found": ["一、背景介紹", "二、問題描述（痛點、As-Is Process）", "三、解決方案（To-Be Process）", "四、創意描述", "五、功能簡介", "六、預期成果（成效）", "七、結語", "參考文獻"], "missing_h1": [], "ch5_h2_missing": [], "ok": true}`
- 摘要字數與關鍵字檢查：`{"char_count": 286, "recommended_range": "200-350 chars", "len_ok": true, "keywords_line": "關鍵字：綠色 ERP、雙式碳帳本、多代理人 AI、產品碳足跡、採購最佳化", "keywords_dunhao_ok": true}`
- 字型、行距、左右對齊與首行縮排：`{"styles_summary": {"Normal": {"styleId": "a1", "fonts": {"ascii": "Times New Roman", "eastAsia": "標楷體", "hAnsi": "Times New Roman", "cs": "Times New Roman"}, "size_pt": 12.0, "line_spacing": 1.15, "bold": false}, "Heading1": {"styleId": "1", "fonts": {"ascii": "Times New Roman", "eastAsia": "標楷體", "hAnsi": "Times New Roman", "cs": "Times New Roman"}, "size_pt": 16.0, "line_spacing": 1.15, "bold": true}, "Heading2": {"styleId": "21", "fonts": {"ascii": "Times New Roman", "eastAsia": "標楷體", "hAnsi": "Times New Roman", "cs": "Times New Roman"}, "size_pt": 14.0, "line_spacing": 1.15, "bold": true}, "Heading3": {"styleId": "31", "fonts": {"ascii": "Times New Roman", "eastAsia": "標楷體", "hAnsi": "Times New Roman", "cs": "Times New Roman"}, "size_pt": 12.0, "line_spacing": 1.15, "bold": true}}, "body_east_asia_fonts_seen": [], "body_ascii_fonts_seen": [], "body_sizes_pt_seen": [9.5], "body_line_spacings_seen": [1.1], "body_prose_sampled": 78, "body_justified_ratio": 0.83, "body_first_line_indent_ratio": 0.83, "east_asia_dfkai_ok": true, "ascii_tnr_ok": true, "size_12pt_ok": true, "line_spacing_115_ok": true}`
- APA7 參考文獻檢查（無編號/1.27cm/雙倍行距/URL無句點）：`{"entry_count": 16, "numbered_violations": 0, "url_trailing_dot_violations": 0, "hanging_1_27cm_count": 16, "double_spaced_2x_count": 16}`
- 關鍵精算數值存在檢查：`{"5194.98_or_5195": true, "export_weighted_margins": true, "annual_lot_margins": true, "milp_budget_case": true, "roi_sensitivity": true, "roi_252.3": true, "npv_837": true, "payback_7.15_or_7.2": true, "tw_fee_210_70_35": true, "tw_fee_hcl_64_32": true, "ef_0474": true, "ef_0466": true}`
- 殘留佔位符：`[{'pattern': '[［\\[]\\s*請', 'count': 3}]`；舊版未對齊數字：`[]`
- 發現問題：
  - ❌ 封面待填：學校系所、指導教師、團隊成員
  - ❌ Forbidden placeholder found: [［\[]\s*請 (3x)

### 3.3 初賽 PDF 檔（`.pdf`）一致性檢查 — `FAIL`
- 檔案：`碳鏈智造隊_CarbonLedger_AI-ERP.pdf`
- PDF 總頁數：`23` 頁；與 DOCX 頁數完全一致：`True`
- Word 與 PDF 正規化文字比對（不含圖片）：`{"matches": true, "docx_chars": 14007, "pdf_chars": 14007}`
- 殘留佔位符：`[{'pattern': '[［\\[]\\s*請', 'count': 3}]`；舊版未對齊數字：`[]`
- 發現問題：
  - ❌ Forbidden placeholder in PDF: [［\[]\s*請 (3x)

### 3.4 決賽簡報（`.pptx`）檢查 — `PASS`
- 檔案：`決賽簡報_CarbonLedger_AI-ERP.pptx`
- 投影片頁數：`15` 頁；含講者備忘稿頁數：`15` 頁；內嵌媒體數：`11`
- 殘留佔位符：`[]`；舊版未對齊數字：`[]`

### 3.5 應用程式、圖表及交付目錄文字檔的舊數字掃描 — `PASS`
- ✅ 已掃描範圍（app/、charts/、deliverables/）零舊版未對齊數字（3,120 / 247.5% 等）殘留！
