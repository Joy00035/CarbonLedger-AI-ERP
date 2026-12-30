# CarbonLedger AI-ERP

> **2027 E化系統創意應用競賽參賽作品**
> **從採購憑證到碳調整毛利的製造業決策平台**

## 送件狀態

[競賽公告](https://www.cerps.org.tw/zh-TW/article/seminar/ecomp2027) 的初賽截止日為 **2026-12-31**。依 [投稿範本](https://docs.google.com/document/d/1r1VOI_E0k9gY3uBJ_yMJ7sbvWFPwIydC/edit) 填寫所有作者資料，組長列第一位。`deliverables/` 保留無個資草稿，**不可直接投稿**。請先核實隊伍名稱「碳鏈智造隊」與作品名稱，並檢查[規格清單](specs/competition_rules.md)。

整合版由 `report/proposal.py` 編寫，採用 [實機驗算結果](validation/proposal-results.json)。主站三產品營收加權毛利率由 14.54% 變為 18.49%。年度工作台只替換 M12 原料的示例為 17.48% 至 18.64%。三年 ROI 的保守、僅工時與服務、樂觀情境分別為 −27.34%、45.31%、252.34%，均待企業資料驗證。原先分支的企劃書、決賽簡報與演練腳本不列入本次初賽交件。

### 建立本機送件版本

在 Windows 安裝桌面版 Word、標楷體與 Python 3.12，於專案根目錄執行。只有初次設定需要複製範本。

```powershell
python -m pip install python-docx pywin32 pypdf Pillow python-pptx
if (-not (Test-Path report/team.local.json)) {
    Copy-Item report/team.example.json report/team.local.json
}
```

在 `report/team.local.json` 填入 `school_dept`、`advisor` 與 `members`。成員用陣列列出 3 至 6 名在學學生，組長排第一。跨校時請核對校系與成員對應。此設定、含個資的輸出與本機驗證報告均已加入 Git 忽略清單。

```powershell
python report/build_docx.py --team report/team.local.json
python validation/verify_math_and_compliance.py --full --submission-dir submission-local --output-dir validation/local
```

請檢查 `validation/local/audit_report.md`，再逐頁覆核 `submission-local/` 的 Word 和 PDF。文字比對以本專案的 Word 匯出版型為基礎，無法驗證圖片、引註真偽或參賽資格。直接跑 `--full` 預設檢查公開草稿，會因封面未填而回傳非零結束碼。無 `--team` 的建置會更新公開草稿。

## 專案結構

- `deliverables/`：初賽草稿與決賽演練材料
  - `碳鏈智造隊_CarbonLedger_AI-ERP.docx`（23 頁，封面待填）
  - `碳鏈智造隊_CarbonLedger_AI-ERP.pdf`（同版 Word 匯出，封面待填）
  - `決賽簡報_CarbonLedger_AI-ERP.pptx`（15 頁 16:9 寬螢幕簡報＋完整講者備忘稿）
  - `決賽演示腳本與評審QA防禦手冊.md`（10 分鐘分秒腳本＋12 題評審 QA 防禦）
- `app/`：CarbonLedger AI-ERP 全端系統原型、共用 SQLite 帳本及稽核 API
- `assets/`：6 張 300 DPI 系統架構與量化分析圖（`diagrams/`）＋ 13 張整合版 2x 實機截圖（`screenshots/`）
- `charts/`：圖表與架構圖產製腳本
- `report/`：Word/PDF 與 PPTX 自動化編排建置腳本及章節內容模組
- `specs/`：2027 CERPS 競賽規範、最新法規參數與 23 筆 APA 第 7 版文獻庫
- `validation/`：獨立數學模型、法規公式與格式合規自動化驗證腳本與稽核報告

## 快速啟動全端原型（Live Demo）

```powershell
node app\server.js
# 或使用本機 PowerShell 啟動（可自動尋找 Codex 隨附的 Node）
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\app\start.ps1
```

啟動後於瀏覽器開啟：`http://localhost:3721`


### 整合版年度採購、AI 與動態毛利

請使用根目錄的 `app/server.js` 啟動。主站左側選單可進入 [年度工作台](http://127.0.0.1:3721/lab/)，兩個介面共用服務、單號、過帳交易和沖銷紀錄。勿另開 `annual-planning/app/server.js`，該入口只供原版獨立驗證，會寫入另一個帳本。

新電腦如需年度工作台的 RapidOCR、Qwen 與預算限制 MILP，請先在 Windows x64、Python 3.12 環境執行一次下列指令。安裝會下載套件與約 491 MB 的模型，校驗後留在本機。一般帳本、年度批次、毛利與列舉試算不需下載模型。

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File .\annual-planning\setup.ps1
```

1. 在年度工作台選「AI 憑證」，以鋼材範例辨識圖片。檢查係數和檢索結果，填寫覆核人代號後過帳。也可用「碳帳與毛利」手動輸入，或匯入 [年度 CSV 範例](annual-planning/validation/example.csv)。整批上限 50 筆，請避免重複匯入同一批活動。
2. 年度批次按示範日期 2026-12-28 入帳，財務值依模擬單價估算。PO 使用公噸，WO 使用 kWh，FO 使用公升，SO 僅移轉碳。主站按月份將新增排放加到組織基線。年度工作台按 SKU 將同類型第一筆全年資料取代範例層，後續同類型再累加。主站單筆與一般 ERP 匯入不會取代全年資料。兩種口徑的總量不可相加。
3. 點「回共用帳本與沖銷」，找到原分錄並輸入沖銷原因。原分錄留在主帳本，年度試算會排除已沖銷批次。工作台情境 JSON 可能包含辨識文字與覆核人代號，請勿對外公開。
4. 「年度採購」可輸入預算，透過 SciPy HiGHS 求解 MILP，再以獨立列舉驗算。綠電上限 40% 時共 2,592 組。主站綠色 MRP 保留報告使用的 273 組校準情境，兩者假設不同。

原版年度工作台的文件和驗證資料保留於 `annual-planning/`，其 README 路徑以該目錄為準。初賽採用 `deliverables/` 的整合版，`annual-planning/deliverables/` 僅作歷史對照。舊版獨立 JSON、ledger.db 及個人資料不會匯入。

## 驗證與展示

使用 Node.js 22.13 以上，建議 24。服務只監聽本機。帳本預設寫入 `app/runtime/carbonledger-v2.sqlite`，重啟後保留。此版本僅供單機單程序使用，沒有身分驗證，請使用去識別化資料。舊資料庫不會自動匯入。可用 `CARBON_DB` 指定新檔案路徑。預演時在獨立 PowerShell 視窗設定 `$env:CARBON_DB = ":memory:"` 再啟動，重啟即回到 7 筆初始分錄。

### ERP 檔案匯入

需有 Python 3.10 以上，可用 `PYTHON` 指定解譯器。打開「雙式碳帳本與交易中心」的批次匯入區，下載 [CSV 範本](app/public/erp-template.csv)。使用 UTF-8 CSV 或單一工作表 XLSX，欄位順序依範本，每批限 500 筆與 1 MB。日期限 2026 年，金額為正整數新台幣，單號全帳本唯一。支援 PO、WO、SO 及範本中的三個 SKU。Excel 公式請先貼成值。

`POST /api/erp/preview` 接收檔案原始位元組。預覽所有分錄及組織排放增量後，`POST /api/erp/confirm` 以 `{"importId":"…"}` 確認。伺服器保留最近十批未確認預覽，重啟即失效。重複單號或錯誤列會阻止整批寫入。

### 圖片憑證

「AI 多代理人憑證工作台」中選「圖片辨識／貼上憑證」。`POST /api/copilot/ocr?lang=zh` 或 `lang=en` 接收 PNG、JPEG 原始位元組（5 MB 以內），由本機 Windows OCR 辨識。需 Windows PowerShell 和對應語言套件。請逐一核對原圖、數量、單位及金額。圖片不會寫入 SQLite，也不會傳到雲端。只保留單一活動量再解析，金額可人工填入，空白將採示範估價。辨識結果可能有錯，修改文字後的憑證可能無法自動判斷為重複。

```powershell
node --test app/server.test.js
node annual-planning/validation/check.js
# 選用，需 Node Playwright、Edge、上述本機模型與運算套件，使用記憶體帳本。
node validation/merge-smoke.js
# 選用，重拍初賽 13 張截圖並驗算毛利、AI、沖銷與 MILP。需同上環境。
node validation/proposal.js
# 更新截圖後需重新製作 Word 與 PDF。以下命令只會產生無個資草稿。
python report/build_docx.py
```

- **帳本**　以預設 PO 新增 25 × 1.58，總排放由 20,950 變成 20,989.5 tCO2e。指定 ERP 單號再重送，筆數不變。SO 只結轉，不計入新增排放。單廠碳費使用固定基線。
- **憑證**　範例為預設分析，貼上文字以單位規則試算。自訂噸數假設為鋼材、公升為柴油、電力固定用 0.474，金額依示範單價估算。`POST /api/copilot/analyze` 會回傳 `draftId`，核准時只需送 `{"draftId":"…"}` 至 `POST /api/copilot/approve`。只保留最近 100 份待核准草稿，30 分鐘後失效。相同範例單號或正規化後相同的自訂文字會擋下重複過帳。
- **採購**　固定碳價後比較 273 個滑桿組合。€85/t 時，報告基準為權重 65% 與綠電 40%，成本最低的候選為 70% 與 40%。輸出為年度全額碳價情境，產品明細依基準減量比例分攤，不能用作正式申報。

後續需驗證ERP 即時介接、帳號與權限、OCR 準確率與係數版本檢索、供應商交期和產能限制，以及企業實際工時與成本。決賽簡報仍需依最新版演示重錄畫面並核對講稿。

## 共用帳本與稽核

在「雙式碳帳本」可依 SKU、廠區、批次與範疇查看分錄淨額、財務試算表及係數版本。沖銷會保留原始交易，於原月份新增反向分錄。示範分錄與出貨移轉不會改變年度盤查量。新增及沖銷 API 支援傳入 8 至 128 字的 idempotencyKey，相同鍵和內容重送會回傳原結果。若省略，系統會生成新鍵，請保留 ERP 單號以防重複。

SQLite 首次升級會把現存分錄當作稽核起點（BASELINE）。過帳與稽核事件在同一交易寫入。啟動時及讀取 GET /api/audit 時驗證 SHA-256 雜湊鏈，GET /api/reference-data 提供係數與法規版本。此機制可檢查資料不一致，無法驗證升級前歷史、登入身分或防止整庫重寫。適合本機單一服務展示，請勿同時啟動不同版本寫入同一資料庫。
