# CarbonLedger AI-ERP ｜碳鏈智造隊

本機初賽修訂版。正式閱讀檔放在 deliverables。封面僅顯示隊名，個人資料留待團隊最後補入。尚未投稿。

## 執行

在專案根目錄使用 Node.js 26 執行 `node app/server.js`，以瀏覽器開啟 http://127.0.0.1:3721 。也可使用 app/start.ps1。只在本機運行，資料存於 app/ledger.db。請勿放入真實個資、機密單據或對外開放。

1. 初始狀態 M12 足跡 2.14。輸入覆核代號，預覽預設 PO-001 並確認，足跡會變成 1.76。重送同號會被拒絕。
2. 另一種示範方式是在空帳本直接匯入 validation/example.csv。這份資料含 PO-001 與 WO-001，若剛完成第一步，整批會因重號取消。單筆與批次是替代路徑。年度首筆會取代對應範例，之後累加，不可把片段資料當成全年。CSV 為無引號的六欄 UTF-8 格式，單批最多 50 筆且小於 3,600 bytes。
3. 年度採購是獨立模型。將內部碳價從 2,975 調為 1,000，可觀察綠電選擇改變。JSON 含原始模擬資料與覆核代號，請勿當作申報檔或直接公開。

## 重現驗證

- `node validation/check.js` 測試規則、交易與最佳化，使用記憶體資料庫。
- `node validation/evidence.js` 重新產生 results.json 與 candidates.csv。以 non_dominated = 1 篩選前緣，按 score_twd 升序比對建議方案。
- `node validation/screens.js` 需要可載入的 Playwright 與 Edge。以獨立記憶體資料庫重拍兩張畫面。
- 編輯 report/team.json 的字串陣列，每項是一行封面資料。隊長列首位，列出各成員學校系所，依主辦規定處理指導教師。個人資料請保留本機。直接編輯 Word 也可以，但下次建置會覆寫。
- 根目錄依序執行 `python report/build.py`、`./report/export.ps1`、`python validation/document.py`。需 python-docx、pypdf、pypdfium2、Pillow、Windows 桌面 Word。核對實際目錄頁碼、封面與表單資料。封面陣列空白時檢查器預期回傳 2，即使 Word 已手動填寫也須人工確認。
- 初賽規則 https://www.cerps.org.tw/zh-TW/article/seminar/ecomp2027

## 版本界線

archive/7791c21 保存原始報告、程式、圖表、簡報與腳本以供比對。請勿用舊版建置或投稿。原有台灣碳費沙盒、SO 展示、舊戰情儀表板和模擬代理人保留在該版，未併入新版介面。決賽資料仍是舊版本，不能作為新版的成果證據。

新版僅支援 PO、WO 與四項排放分攤，無完整庫存或跨期 BOM，沒有宣稱 OCR、RAG、MILP、法規合規或真實企業效益。影子碳價不等於可回收的現金。年度模型與產品帳本分開，尚未串接商業 ERP 或驗證實際供應商。
