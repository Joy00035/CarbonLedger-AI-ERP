# CarbonLedger AI-ERP

> **2027 E化系統創意應用競賽（中華企業資源規劃學會 CERPS 主辦）參賽作品**  
> **以雙式碳帳本與多代理人 AI 驅動之製造業即時綠色 e 化決策平台**

## 專案結構

- `deliverables/`：初賽與決賽正式交付物
  - `碳鏈智造隊_CarbonLedger_AI-ERP.docx`（29 頁，完全對齊 2027 官方投稿範本）
  - `碳鏈智造隊_CarbonLedger_AI-ERP.pdf`（與 Word 100% 同步匯出）
  - `決賽簡報_CarbonLedger_AI-ERP.pptx`（15 頁 16:9 寬螢幕簡報＋完整講者備忘稿）
  - `決賽演示腳本與評審QA防禦手冊.md`（10 分鐘分秒腳本＋12 題評審 QA 防禦）
- `app/`：CarbonLedger AI-ERP 全端系統原型（零外部依賴，11 支 REST API）
- `assets/`：6 張 300 DPI 系統架構與量化分析圖（`diagrams/`）＋ 6 張 2x 實機截圖（`screenshots/`）
- `charts/`：圖表與架構圖產製腳本
- `report/`：Word/PDF 與 PPTX 自動化編排建置腳本及章節內容模組
- `specs/`：2027 CERPS 競賽規範、最新法規參數與 23 筆 APA 第 7 版文獻庫
- `validation/`：獨立數學模型、法規公式與格式合規自動化驗證腳本與稽核報告

## 快速啟動全端原型（Live Demo）

```powershell
node app\server.js
# 或直接執行 .\app\start.ps1
```

啟動後於瀏覽器開啟：`http://localhost:3721`

## 原型帳本持久化與稽核

- 帳本資料存放在 `app/data/runtime/ledger-store.json`，第一次寫入後會建立；交易與稽核事件以原子檔案替換保存，重新啟動會載回資料。
- `GET /api/audit` 可查看帶 SHA-256 前序雜湊鏈的本機操作紀錄。這提供竄改跡象檢查，不提供登入身分驗證或不可否認性。
- 已過帳交易不提供直接修改；使用帳本畫面的「沖銷」新增借貸相反的沖銷分錄並保留原始分錄。
- 每筆新交易需有唯一請求鍵，並記錄批次、SKU 與廠區。財務帳與碳帳分別按科目彙總借貸。
- 本機 JSON 儲存適合單機展示原型，不適合多使用者並行或正式 ERP。正式上線應遷移到交易型資料庫並加上登入、權限、備份及受控稽核儲存。
