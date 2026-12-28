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
