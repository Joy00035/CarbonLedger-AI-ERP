**整合版請依[專案根目錄說明](../README.md)啟動，從左側選單進入年度工作台。** 下列為原分支獨立執行與驗證說明，指令路徑以 `annual-planning/` 為基準。模型與虛擬環境需在新電腦上安裝。

# CarbonLedger AI-ERP ｜碳鏈智造隊

本機初賽修訂版。正式閱讀檔放在 deliverables。封面僅顯示隊名，個人資料留待團隊最後補入。尚未投稿。

## 執行

本機已備妥 .venv 與 .models。換電腦時請在 Windows x64 搭配 Python 3.12、Node.js 26，先從專案根目錄執行 ./setup.ps1。這會安裝 requirements.txt 並下載約 491 MB 的 Qwen2.5-0.5B-Instruct GGUF Q4_K_M（https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF ）。模型、虛擬環境及個別帳本不納入 Git。無須 API 金鑰，安裝後可離線使用。

在專案根目錄使用 Node.js 26 執行 `node app/server.js`，以瀏覽器開啟 http://127.0.0.1:3721 。也可使用 app/start.ps1。只在本機運行，資料存於 app/ledger.db。請勿放入真實個資、機密單據或對外開放。

1. 初始狀態 M12 足跡 2.14。輸入覆核代號，預覽預設 PO-001 並確認，足跡會變成 1.76。重送同號會被拒絕。
2. 另一種示範方式是在空帳本直接匯入 validation/example.csv。這份資料含 PO-001 與 WO-001，若剛完成第一步，整批會因重號取消。單筆與批次是替代路徑。年度首筆會取代對應範例，之後累加，不可把片段資料當成全年。CSV 為無引號的六欄 UTF-8 格式，單批最多 50 筆且小於 3,600 bytes。
3. 年度採購是獨立模型。將內部碳價從 2,975 調為 1,000，可觀察綠電選擇改變。JSON 含原始模擬資料與覆核代號，請勿當作申報檔或直接公開。

## 重現驗證

- `node validation/check.js` 測試規則、交易與最佳化，使用記憶體資料庫。
- `node validation/evidence.js` 重新產生 results.json 與 candidates.csv。以 non_dominated = 1 篩選前緣，按 score_twd 升序比對建議方案。
- `node validation/screens.js` 需要可載入的 Playwright 與 Edge。以獨立記憶體資料庫重拍各頁面、驗證辨識過帳與有預算限制的求解。
- 編輯 report/team.json 的字串陣列，每項是一行封面資料。隊長列首位，列出各成員學校系所，依主辦規定處理指導教師。個人資料請保留本機。直接編輯 Word 也可以，但下次建置會覆寫。
- 根目錄依序執行 `python report/build.py`、`./report/export.ps1`、`python validation/document.py`。需 python-docx、pypdf、pypdfium2、Pillow、Windows 桌面 Word。核對實際目錄頁碼、封面與表單資料。封面陣列空白時檢查器預期回傳 2，即使 Word 已手動填寫也須人工確認。
- 初賽規則 https://www.cerps.org.tw/zh-TW/article/seminar/ecomp2027

## 多代理人、銷貨與碳費操作

1. AI 憑證內選擇鋁材或其他樣本，按辨識圖片。也可上傳相同四欄格式的 PNG/JPEG。讀取器要求每行一欄 DOC、SKU、ITEM、QTY，例如 assets/TX-456.png。文字輸入略過 OCR。請逐欄核對後才填代號按過帳。曾經使用的單號會被拒絕。
2. app/agents.py 依序呼叫四個角色。RapidOCR 取得文字後，由本機 Qwen 分類。第二個代理人以字元 TF-IDF 搜尋 app/factors.json 的四筆模擬資料，取前兩筆交給同一模型受限生成引用及提示。提示若不符預期則隱藏。品質稽核及分錄代理人依規則決定是否退件，後端驗證後才允許人工核准。非四套獨立模型。OCR 分數與內部 DQR 都不能代替專業查證。
3. FO 柴油以 L × kgCO₂e/L ÷ 1000 取代加工層。SO 銷貨可帶入當前產品足跡（五位小數），僅記碳移轉，沒有庫存扣量。戰情室保留獨立全廠月資料，財務對照為模擬單價。台灣碳費沙盒與出口 CSV 皆為情境試算。
4. 年度採購頁可以限制整數元預算並執行 SciPy / HiGHS MILP。下方為未受預算限制的前緣。每次求解另與窮舉結果核對。模型與帳本使用同一碳價，但物料需求獨立。AI 與 MILP 共用單工執行槽，請等目前運算完成。

## 測試與限制

- .venv/Scripts/python.exe -X utf8 validation/ai.py 讀取五張固定合成圖片並輸出 validation/ai.json。validation/fixtures.py 可於有 Arial 的 Windows 重製圖檔。
- .venv/Scripts/python.exe validation/milp.py 將七組測試的解、差距與窮舉結果寫入 validation/milp.json。
- 上述版本沒有多期庫存、真實供應商資料或法定申報介接。商用 ERP 仍透過自訂 CSV 交換資料。僅限單機示範。
- archive/7791c21 是原始報告、程式、圖表、決賽簡報和腳本，用於比對。本目錄的文件僅供歷史對照，初賽請使用專案根目錄的整合版加上完整封面。
