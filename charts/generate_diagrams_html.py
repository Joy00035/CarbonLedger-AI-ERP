# -*- coding: utf-8 -*-
"""
CarbonLedger AI-ERP — 2027 E化系統創意應用競賽
高解析度專業架構與流程圖生成腳本 (fig01 ~ fig04) — 終極精修版
- 100% 對齊 #11 盲審防洩密規範、114 年度產業分流係數 (0.466) 與 EU CBAM Omnibus (2025/2083)
- 100% 對齊 #12 統一精確數值基準表 (5,195 tCO2e、31.0%、252.3% ROI、NT$1,545.5 萬)
- 透過 Edge Playwright 以 2x 渲染 HTML/SVG 並寫入 300 DPI 元資料
"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT_DIR / "assets" / "diagrams"
OUT_DIR.mkdir(parents=True, exist_ok=True)

COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: "Microsoft JhengHei", "Segoe UI", Arial, sans-serif;
  background: #F8FAFC;
  color: #1E293B;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  background: #F8FAFC;
  padding: 26px 34px 24px 34px;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  border-bottom: 3px solid #0F2C59;
  padding-bottom: 11px;
  margin-bottom: 16px;
  flex-shrink: 0;
}
.header-left .tag {
  display: inline-block;
  background: #0F2C59;
  color: #FFFFFF;
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.8px;
  padding: 3px 10px;
  border-radius: 4px;
  margin-bottom: 5px;
}
.header-left h1 {
  font-size: 25px;
  font-weight: 800;
  color: #0F2C59;
  line-height: 1.24;
}
.header-left .subtitle {
  font-size: 13.5px;
  color: #475569;
  margin-top: 4px;
  font-weight: 600;
}
.header-right {
  text-align: right;
  font-size: 12px;
  color: #64748B;
  line-height: 1.45;
  flex-shrink: 0;
}
.header-right .brand {
  font-size: 14px;
  font-weight: 800;
  color: #0D9488;
}
.footer-note {
  margin-top: auto;
  padding-top: 9px;
  border-top: 1px solid #CBD5E1;
  display: flex;
  justify-content: space-between;
  font-size: 11.5px;
  color: #64748B;
  flex-shrink: 0;
}
"""

# ==============================================================================
# FIG 01: 台灣出口製造業 2026-2027 雙重碳衝擊與傳統 ERP 碳資料斷鏈四大痛點
# ==============================================================================
HTML_FIG01 = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><style>
{COMMON_CSS}
.canvas {{ width: 1600px; height: 960px; }}
.main-grid {{
  display: grid;
  grid-template-columns: 565px 58px 1fr;
  gap: 0;
  align-items: stretch;
  height: 690px;
}}
.panel {{
  background: #FFFFFF;
  border: 1.5px solid #CBD5E1;
  border-radius: 12px;
  padding: 17px 20px;
  box-shadow: 0 3px 10px rgba(15, 44, 89, 0.05);
  display: flex;
  flex-direction: column;
}}
.panel-title {{
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 17px;
  font-weight: 800;
  color: #0F2C59;
  padding-bottom: 10px;
  margin-bottom: 13px;
  border-bottom: 2px solid #E2E8F0;
}}
.panel-title .pill {{
  font-size: 11.5px;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 99px;
  color: #FFFFFF;
}}
.pill-navy {{ background: #0F2C59; }}
.pill-red {{ background: #B91C1C; }}

.shock-card {{
  border-radius: 9px;
  padding: 11px 14px;
  margin-bottom: 10px;
  border-left: 5px solid #0F2C59;
  background: #F8FAFC;
  border-top: 1px solid #E2E8F0;
  border-right: 1px solid #E2E8F0;
  border-bottom: 1px solid #E2E8F0;
}}
.shock-card.cbam {{ border-left-color: #DC2626; background: #FEF2F2; }}
.shock-card.twfee {{ border-left-color: #D97706; background: #FFFBEB; }}
.shock-card.scope3 {{ border-left-color: #0F2C59; background: #EFF6FF; }}
.shock-head {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}}
.shock-title {{ font-size: 14.8px; font-weight: 800; color: #0F172A; }}
.shock-badge {{
  font-size: 10.8px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 4px;
  color: #FFF;
}}
.b-red {{ background: #DC2626; }}
.b-amber {{ background: #D97706; }}
.b-navy {{ background: #1E3A8A; }}
.shock-body {{ font-size: 12.5px; color: #334155; line-height: 1.5; }}
.shock-body strong {{ color: #0F172A; }}

.baseline-box {{
  margin-top: auto;
  background: #0F2C59;
  color: #FFFFFF;
  border-radius: 9px;
  padding: 13px 15px;
}}
.baseline-title {{
  font-size: 12.6px;
  font-weight: 700;
  color: #93C5FD;
  margin-bottom: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.baseline-title span.total {{ color: #5EEAD4; font-size: 13.8px; font-weight: 800; }}
.stack-bar {{
  height: 23px;
  border-radius: 6px;
  overflow: hidden;
  display: flex;
  margin-bottom: 9px;
  border: 1px solid rgba(255,255,255,0.25);
}}
.seg-s1 {{ width: 6.8%; background: #F59E0B; }}
.seg-s2 {{ width: 22.3%; background: #38BDF8; }}
.seg-s3 {{ width: 70.9%; background: #0D9488; }}
.legend-row {{
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 6px;
  font-size: 11.4px;
}}
.legend-item {{ display: flex; align-items: center; gap: 5px; color: #E2E8F0; }}
.dot {{ width: 9px; height: 9px; border-radius: 2px; flex-shrink: 0; }}

.connector {{
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}}
.connector-label {{
  writing-mode: vertical-rl;
  font-size: 12.5px;
  font-weight: 800;
  color: #B91C1C;
  letter-spacing: 2px;
  background: #FEE2E2;
  border: 1px solid #FCA5A5;
  padding: 10px 4px;
  border-radius: 6px;
  margin-bottom: 10px;
}}

.pain-grid {{
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 14px;
  flex: 1;
}}
.pain-card {{
  border: 1.5px solid #CBD5E1;
  border-top: 4px solid #334155;
  border-radius: 10px;
  padding: 13px 16px;
  background: #FFFFFF;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.pain-card.p1 {{ border-top-color: #DC2626; }}
.pain-card.p2 {{ border-top-color: #D97706; }}
.pain-card.p3 {{ border-top-color: #0F2C59; }}
.pain-card.p4 {{ border-top-color: #0D9488; }}
.pain-num {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}}
.pain-num .code {{
  font-size: 12px;
  font-weight: 800;
  color: #FFFFFF;
  padding: 2px 8px;
  border-radius: 4px;
}}
.p1 .code {{ background: #DC2626; }}
.p2 .code {{ background: #D97706; }}
.p3 .code {{ background: #0F2C59; }}
.p4 .code {{ background: #0D9488; }}
.pain-num .eng {{ font-size: 10.8px; color: #64748B; font-weight: 700; }}
.pain-title {{ font-size: 15.8px; font-weight: 800; color: #0F172A; margin-bottom: 7px; }}
.pain-list {{
  list-style: none;
  font-size: 12.5px;
  color: #334155;
  line-height: 1.52;
}}
.pain-list li {{
  padding-left: 14px;
  position: relative;
  margin-bottom: 4px;
}}
.pain-list li::before {{
  content: "▸";
  position: absolute;
  left: 0;
  color: #64748B;
  font-weight: 700;
}}
.pain-kpi {{
  margin-top: 8px;
  background: #F1F5F9;
  border-radius: 6px;
  padding: 7px 10px;
  font-size: 12px;
  font-weight: 700;
  color: #0F2C59;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.pain-kpi .val {{ color: #B91C1C; font-size: 13.5px; font-weight: 800; }}

.bridge-banner {{
  margin-top: 13px;
  background: linear-gradient(90deg, #0F2C59 0%, #0D9488 100%);
  color: #FFFFFF;
  border-radius: 10px;
  padding: 12px 22px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.bridge-left {{ font-size: 14.5px; font-weight: 800; }}
.bridge-left span {{ color: #99F6E4; }}
.bridge-pills {{ display: flex; gap: 10px; }}
.bridge-pill {{
  background: rgba(255,255,255,0.16);
  border: 1px solid rgba(255,255,255,0.35);
  padding: 5px 12px;
  border-radius: 6px;
  font-size: 12.4px;
  font-weight: 700;
}}
</style></head><body>
<div class="canvas">
  <div class="header">
    <div class="header-left">
      <div class="tag">FIGURE 01 ｜ INDUSTRY DRIVERS &amp; ERP CARBON DISCONNECT</div>
      <h1>台灣出口製造業 2026–2027 雙重碳衝擊與傳統 ERP 碳資料斷鏈四大痛點</h1>
      <div class="subtitle">標竿實證個案：銳鋒精密工業股份有限公司（年營收 NT$8.5 億｜年產 6,200 噸｜歐盟出口 42%｜員工 185 人）</div>
    </div>
    <div class="header-right">
      <div class="brand">CarbonLedger AI-ERP</div>
      <div>2027 E化系統創意應用競賽</div>
    </div>
  </div>

  <div class="main-grid">
    <!-- Left Column -->
    <div class="panel">
      <div class="panel-title">
        <span class="pill pill-red">外部衝擊</span>
        2026–2027 雙重碳合規與供應鏈壓力
      </div>

      <div class="shock-card cbam">
        <div class="shock-head">
          <div class="shock-title">1. 歐盟 EU CBAM 正式期與 Omnibus 新制</div>
          <span class="shock-badge b-red">2026 起算 / 2027.09 清繳</span>
        </div>
        <div class="shock-body">
          依 (EU) 2023/956 與 2025/2083 修正案，直接納管扣件（<strong>CN 7318</strong>）與鋁件（<strong>CN 7616</strong>）。ETS 基準 <strong>€85/t</strong> 下，若採歐盟懲罰性預設值，完全退場等效曝險高達 <strong>NT$3,172.3 萬/年</strong>。
        </div>
      </div>

      <div class="shock-card twfee">
        <div class="shock-head">
          <div class="shock-title">2. 台灣《氣候變遷因應法》碳費正式開徵</div>
          <span class="shock-badge b-amber">三級費率 300/100/50 元</span>
        </div>
        <div class="shock-body">
          一般費率 <strong>NT$300/t</strong>，提自主減量計畫享優惠 B（<strong>100 元</strong>）或優惠 A（<strong>50 元</strong>）；起徵門檻 2.5 萬噸（高碳洩漏事業採係數 0.2 且不另扣 K 值），上游鋼鋁母廠碳費轉嫁迫在眉睫。
        </div>
      </div>

      <div class="shock-card scope3">
        <div class="shock-head">
          <div class="shock-title">3. 歐美品牌商 Scope 3 料號級碳揭露剛性要求</div>
          <span class="shock-badge b-navy">佔總排 70.9%</span>
        </div>
        <div class="shock-body">
          歐美車廠與機械買主將 <strong>ISO 14067 產品碳足跡（PCF）</strong>與數據品質評等（DQR）列為 RFQ 報價門檻；無法提供可稽核實測數據之中小製造商面臨直接轉單淘汰風險。
        </div>
      </div>

      <div class="baseline-box">
        <div class="baseline-title">
          <span>銳鋒精密 2026 基準碳排（主計 0.474｜支援 114 年分流 0.466）</span>
          <span class="total">合計 20,950 tCO2e</span>
        </div>
        <div class="stack-bar">
          <div class="seg-s1"></div>
          <div class="seg-s2"></div>
          <div class="seg-s3"></div>
        </div>
        <div class="legend-row">
          <div class="legend-item"><span class="dot" style="background:#F59E0B"></span>Scope 1: 1,420 t (6.8%)</div>
          <div class="legend-item"><span class="dot" style="background:#38BDF8"></span>Scope 2: 4,680 t (22.3%)</div>
          <div class="legend-item"><span class="dot" style="background:#0D9488"></span>Scope 3: 14,850 t (70.9%)</div>
        </div>
      </div>
    </div>

    <!-- Center Arrows -->
    <div class="connector">
      <div class="connector-label">衝擊傳導至企業內部</div>
      <svg width="46" height="90" viewBox="0 0 46 90">
        <polygon points="8,10 30,45 8,80 18,80 40,45 18,10" fill="#B91C1C"/>
      </svg>
    </div>

    <!-- Right Column -->
    <div class="panel">
      <div class="panel-title">
        <span class="pill pill-navy">內部瓶頸</span>
        傳統 ERP 系統碳資料斷鏈四大結構性痛點
      </div>

      <div class="pain-grid">
        <div class="pain-card p1">
          <div>
            <div class="pain-num"><span class="code">痛點 01</span><span class="eng">TEMPORAL DISCONNECT</span></div>
            <div class="pain-title">時間斷鏈：年度事後 Excel 補帳</div>
            <ul class="pain-list">
              <li>碳盤查獨立於 ERP 交易之外，僅於年終人工向各廠催收表單彙整。</li>
              <li>管理層落後 <strong>6–12 個月</strong> 才得知碳排結果，無法納入月結與接單報價。</li>
              <li>跨部門反覆人工對帳與外部顧問協作造成沉重行政負擔。</li>
            </ul>
          </div>
          <div class="pain-kpi"><span>年度盤查耗時</span><span class="val">1,280 人時／年</span></div>
        </div>

        <div class="pain-card p2">
          <div>
            <div class="pain-num"><span class="code">痛點 02</span><span class="eng">GRANULARITY DISCONNECT</span></div>
            <div class="pain-title">顆粒度斷鏈：廠級總量無法拆解至 BOM</div>
            <ul class="pain-list">
              <li>既有盤查僅產出組織邊界總量，無法沿多階 BOM 分攤至單一料號。</li>
              <li>M12 螺栓（2.86）、6061 法蘭（8.40）、S45C 螺帽（2.45）被迫採用高懲罰 EU 預設值。</li>
              <li>無法精算單支 SKU 的「碳調整後毛利率」。</li>
            </ul>
          </div>
          <div class="pain-kpi"><span>歐盟預設值較實測高估</span><span class="val">+28% ～ +37%</span></div>
        </div>

        <div class="pain-card p3">
          <div>
            <div class="pain-num"><span class="code">痛點 03</span><span class="eng">AUDIT &amp; EVIDENCE DISCONNECT</span></div>
            <div class="pain-title">稽核斷鏈：非結構化憑證與係數版本失控</div>
            <ul class="pain-list">
              <li>台電高壓電費單、鋼廠材質證明（MTC）、柴油油單皆為 PDF／紙本。</li>
              <li>人工鍵入易出錯，排放係數版本未控管，第三方查證需大量抽憑補件。</li>
              <li>缺乏符合 ISO 14064-1 / 14067 要求之不可竄改借貸追蹤軌跡。</li>
            </ul>
          </div>
          <div class="pain-kpi"><span>憑證人工對帳與查證風險</span><span class="val">無交易級稽核軌跡</span></div>
        </div>

        <div class="pain-card p4">
          <div>
            <div class="pain-num"><span class="code">痛點 04</span><span class="eng">DECISION DISCONNECT</span></div>
            <div class="pain-title">決策斷鏈：傳統 MRP 唯價採購盲區</div>
            <ul class="pain-list">
              <li>傳統 MRP 僅以最低採購單價配額（如高爐初生鋼、原鋁錠），忽略隱含碳稅。</li>
              <li>未同步優化「原料成本＋CBAM 碳成本＋再生料配比＋綠電滲透率」。</li>
              <li>導致帳面採購省小錢、出口歐洲卻吞下鉅額碳憑證罰款。</li>
            </ul>
          </div>
          <div class="pain-kpi"><span>碳成本未內部化代價</span><span class="val">年度毛利嚴重侵蝕</span></div>
        </div>
      </div>
    </div>
  </div>

  <div class="bridge-banner">
    <div class="bridge-left">破局解方 ➔ 導入 <span>CarbonLedger AI-ERP</span>：打造「財務流 × 物流 × 碳流」三流即時合一的新世代綠色 ERP</div>
    <div class="bridge-pills">
      <div class="bridge-pill">① 交易級雙式碳帳本</div>
      <div class="bridge-pill">② 多階 BOM 實測 PCF</div>
      <div class="bridge-pill">③ AI 多代理人憑證稽核</div>
      <div class="bridge-pill">④ 綠色 MRP 帕累托決策</div>
    </div>
  </div>

  <div class="footer-note">
    <div>資料來源：歐盟 (EU) 2023/956 &amp; 2025/2083 CBAM 法規、台灣環境部《碳費收費辦法》、經濟部能源署電力排碳係數公告及銳鋒精密工業實證模擬基準。</div>
    <div>CarbonLedger AI-ERP 系統視覺規範｜300 DPI</div>
  </div>
</div>
</body></html>"""

# ==============================================================================
# FIG 02: As-Is vs. To-Be 跨部門泳道流程改造對比圖 (精準無懸空箭頭 + 跨泳道實線連接)
# ==============================================================================
HTML_FIG02 = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><style>
{COMMON_CSS}
.canvas {{ width: 1660px; height: 1040px; }}
.section-box {{
  background: #FFFFFF;
  border: 1.5px solid #CBD5E1;
  border-radius: 11px;
  overflow: hidden;
  margin-bottom: 14px;
  box-shadow: 0 2px 8px rgba(15,44,89,0.05);
  position: relative;
}}
.sec-header {{
  padding: 9px 18px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #FFFFFF;
  font-weight: 800;
  font-size: 15.2px;
}}
.sec-asis {{ background: linear-gradient(90deg, #7C2D12 0%, #B45309 100%); }}
.sec-tobe {{ background: linear-gradient(90deg, #0F2C59 0%, #0D9488 100%); }}
.sec-metric {{
  background: rgba(255,255,255,0.18);
  padding: 3px 12px;
  border-radius: 99px;
  font-size: 12.3px;
  font-weight: 700;
}}
.lane-wrap {{ position: relative; }}
.flow-svg {{
  position: absolute;
  top: 0; left: 0;
  width: 100%; height: 100%;
  pointer-events: none;
  z-index: 3;
}}
.swim-table {{
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
  position: relative;
  z-index: 2;
}}
.swim-table td {{
  border-bottom: 1px solid #E2E8F0;
  vertical-align: middle;
  padding: 8px 12px;
}}
.swim-table tr:last-child td {{ border-bottom: none; }}
.lane-label {{
  width: 130px;
  background: #F1F5F9;
  border-right: 2px solid #CBD5E1;
  text-align: center;
  font-weight: 800;
  font-size: 13px;
  color: #0F2C59;
  line-height: 1.35;
}}
.lane-ai {{
  background: #CCFBF1;
  color: #0F766E;
  border-right-color: #0D9488;
}}
.lane-flow {{ background: #FFFFFF; }}
.lane-flow.ai-row {{ background: #F0FDFA; }}
.steps-row {{
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 28px;
  align-items: center;
}}
.node {{
  border-radius: 7px;
  padding: 7px 10px;
  font-size: 12px;
  line-height: 1.38;
  border: 1.5px solid #CBD5E1;
  background: #F8FAFC;
  position: relative;
  min-height: 54px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}}
.node .nt {{ font-weight: 800; color: #0F172A; font-size: 12.4px; margin-bottom: 2px; }}
.node .ns {{ color: #475569; font-size: 11.1px; }}
.node.pain {{ background: #FEF2F2; border-color: #F87171; }}
.node.pain .nt {{ color: #991B1B; }}
.node.warn {{ background: #FFFBEB; border-color: #FBBF24; }}
.node.warn .nt {{ color: #92400E; }}
.node.smart {{ background: #EFF6FF; border-color: #3B82F6; }}
.node.smart .nt {{ color: #1E3A8A; }}
.node.ai {{
  background: #FFFFFF;
  border: 2px solid #0D9488;
  box-shadow: 0 2px 6px rgba(13,148,136,0.14);
}}
.node.ai .nt {{ color: #0F766E; }}
.node.empty {{ visibility: hidden; }}

.badge-float {{
  display: inline-block;
  font-size: 10px;
  font-weight: 800;
  padding: 1px 6px;
  border-radius: 3px;
  margin-left: 4px;
  vertical-align: middle;
}}
.bf-red {{ background: #DC2626; color: #FFF; }}
.bf-teal {{ background: #0D9488; color: #FFF; }}
.bf-navy {{ background: #0F2C59; color: #FFF; }}

.kpi-strip {{
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-bottom: 4px;
}}
.kpi-card {{
  background: #FFFFFF;
  border: 1.5px solid #CBD5E1;
  border-left: 5px solid #0D9488;
  border-radius: 9px;
  padding: 10px 14px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.kpi-card .kl {{ font-size: 11.8px; font-weight: 700; color: #475569; }}
.kpi-card .kv {{ font-size: 15.2px; font-weight: 800; color: #0F2C59; margin-top: 2px; }}
.kpi-card .kd {{
  background: #CCFBF1;
  color: #0F766E;
  font-weight: 800;
  font-size: 12.2px;
  padding: 4px 9px;
  border-radius: 6px;
  text-align: center;
  flex-shrink: 0;
}}
</style></head><body>
<div class="canvas">
  <div class="header">
    <div class="header-left">
      <div class="tag">FIGURE 02 ｜ AS-IS VS. TO-BE PROCESS REENGINEERING (BPMN SWIMLANE)</div>
      <h1>As-Is 與 To-Be 跨部門碳管理泳道流程改造對比圖</h1>
      <div class="subtitle">從「年終人工 Excel 事後補帳（1,280 人時）」躍升為「CarbonLedger AI-ERP 交易級即時記帳與綠色 MRP（192 人時）」</div>
    </div>
    <div class="header-right">
      <div class="brand">效率提升 85.0%｜年省 NT$186 萬</div>
      <div>盤查週期：6–12 個月 ➔ 即時 T+0</div>
    </div>
  </div>

  <!-- AS-IS SECTION -->
  <div class="section-box">
    <div class="sec-header sec-asis">
      <div>【As-Is 現況流程】傳統 ERP 與人工 Excel 事後補帳模式（三流斷鏈）</div>
      <div class="sec-metric">耗時 1,280 人時/年 ｜ 落後 6–12 個月 ｜ 僅能採 EU 高懲罰預設值（曝險 3,172.3 萬）</div>
    </div>
    <div class="lane-wrap" id="wrap-asis">
      <svg class="flow-svg" id="svg-asis"></svg>
      <table class="swim-table">
        <tr>
          <td class="lane-label">採購部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Procurement</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node warn" id="a_p1"><div class="nt">1. 唯低價下單採購</div><div class="ns">未考量原料碳排與 CBAM 成本</div></div>
              <div class="node pain" id="a_p2"><div class="nt">2. 收料與紙本 MTC <span class="badge-float bf-red">斷層</span></div><div class="ns">材質證明/PDF 散落各信箱未建檔</div></div>
              <div class="node empty"></div>
              <div class="node warn" id="a_p4"><div class="nt">4. 年終補催供應商資料</div><div class="ns">回覆率低，缺乏一級實測係數</div></div>
              <div class="node empty"></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">生管製造部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Production</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node" id="a_m2"><div class="nt">2. 傳統 MRP 排程投產</div><div class="ns">僅計產能與料況，無製程能耗標記</div></div>
              <div class="node pain" id="a_m3"><div class="nt">3. 全廠電費總額紀錄 <span class="badge-float bf-red">粗算</span></div><div class="ns">無法分攤至各工單與多階 BOM 料號</div></div>
              <div class="node empty"></div>
              <div class="node empty"></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">財務會計部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Finance</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node" id="a_f3"><div class="nt">3. ERP 僅記財務分錄</div><div class="ns">傳票有金額無碳量，毛利未計碳稅</div></div>
              <div class="node warn" id="a_f4"><div class="nt">4. 影印電費/油單交 ESG</div><div class="ns">人工跨部門調閱憑證，重複對帳</div></div>
              <div class="node empty"></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">環安衛 ESG<br><span style="font-weight:600;font-size:11px;color:#64748B;">EHS / ESG</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node pain" id="a_e4"><div class="nt">4. 人工貼表 Excel 試算 <span class="badge-float bf-red">瓶頸</span></div><div class="ns">耗時 1,280 人時、易錯、係數混亂</div></div>
              <div class="node pain" id="a_e5"><div class="nt">5. 事後補交預設值申報</div><div class="ns">被迫套預設值，曝險 3,172.3 萬</div></div>
            </div>
          </td>
        </tr>
      </table>
    </div>
  </div>

  <!-- TO-BE SECTION -->
  <div class="section-box" style="border-color:#0D9488;">
    <div class="sec-header sec-tobe">
      <div>【To-Be 改造流程】CarbonLedger AI-ERP 交易級即時碳帳本與綠色 MRP 閉環決策</div>
      <div class="sec-metric">僅需 192 人時/年 (-85%) ｜ T+0 同步過帳 ｜ 較實測再降碳 31.0%（較預設降 48.7%）且總成本降 6.8%</div>
    </div>
    <div class="lane-wrap" id="wrap-tobe">
      <svg class="flow-svg" id="svg-tobe"></svg>
      <table class="swim-table">
        <tr>
          <td class="lane-label">採購部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Procurement</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node smart" id="t_p1"><div class="nt">1. 依綠色 MRP 建議下單</div><div class="ns">平衡價格與碳排（再生鋼/再生鋁配額）</div></div>
              <div class="node smart" id="t_p2"><div class="nt">2. PO 收料同步上傳 MTC</div><div class="ns">單據即時觸發事件匯流排過帳</div></div>
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node smart" id="t_p5"><div class="nt">5. 動態供應商碳績效議價</div><div class="ns">回饋下一輪 RFQ 低碳採購閉環</div></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">生管製造部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Production</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node smart" id="t_m2"><div class="nt">2. 工單 WO 領料與電表連動</div><div class="ns">IoT 智慧電表自動寫入製程耗電 kWh</div></div>
              <div class="node smart" id="t_m3"><div class="nt">3. 即時監控 BOM 碳足跡</div><div class="ns">料號實測 PCF（M12:1.58 / 法蘭:3.85）</div></div>
              <div class="node empty"></div>
              <div class="node empty"></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">財務會計部<br><span style="font-weight:600;font-size:11px;color:#64748B;">Finance</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node smart" id="t_f3"><div class="nt">3. 財碳雙軌同步月結</div><div class="ns">SO 出貨同步檢視「碳調整後毛利率」</div></div>
              <div class="node smart" id="t_f4"><div class="nt">4. CBAM 負債即時提列</div><div class="ns">依 ETS 碳價動態預測現金流曝險</div></div>
              <div class="node empty"></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label">環安衛 ESG<br><span style="font-weight:600;font-size:11px;color:#64748B;">EHS / ESG</span></td>
          <td class="lane-flow">
            <div class="steps-row">
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node empty"></div>
              <div class="node smart" id="t_e4"><div class="nt">4. 例外核決與 DQR 覆核</div><div class="ns">僅針對 AI 標記低信心項目人工複審</div></div>
              <div class="node smart" id="t_e5"><div class="nt">5. 一鍵匯出合規申報包 <span class="badge-float bf-navy">查證</span></div><div class="ns">EU CBAM CSV/JSON、ISO 14064/14067</div></div>
            </div>
          </td>
        </tr>
        <tr>
          <td class="lane-label lane-ai">CarbonLedger<br>AI 核心引擎<br><span style="font-weight:700;font-size:10.5px;">AI-ERP Engine</span></td>
          <td class="lane-flow ai-row">
            <div class="steps-row">
              <div class="node ai" id="t_ai1"><div class="nt">綠色 MRP 多目標求解 <span class="badge-float bf-teal">AI</span></div><div class="ns">帕累托前緣最佳化採購與碳總成本</div></div>
              <div class="node ai" id="t_ai2"><div class="nt">多代理人 OCR ＋係數匹配</div><div class="ns">自動解析電費/MTC 並賦予 DQR 評等</div></div>
              <div class="node ai" id="t_ai3"><div class="nt">雙式碳帳本借貸過帳</div><div class="ns">Dr. 原料/在製/銷貨碳 ↔ Cr. 碳負債</div></div>
              <div class="node ai" id="t_ai4"><div class="nt">多階 BOM 遞迴捲算 PCF</div><div class="ns">自動試算平衡、異常排碳即時預警</div></div>
              <div class="node ai" id="t_ai5"><div class="nt">CBAM / 碳費合規引擎</div><div class="ns">完整憑證雜湊與不可竄改稽核軌跡</div></div>
            </div>
          </td>
        </tr>
      </table>
    </div>
  </div>

  <!-- BOTTOM KPI DELTA STRIP -->
  <div class="kpi-strip">
    <div class="kpi-card">
      <div><div class="kl">年度盤查投入人時</div><div class="kv">1,280 ➔ 192 小時</div></div>
      <div class="kd">-85.0%</div>
    </div>
    <div class="kpi-card">
      <div><div class="kl">碳帳務結算與預警時效</div><div class="kv">6–12 個月 ➔ T+0 即時</div></div>
      <div class="kd">即時閉環</div>
    </div>
    <div class="kpi-card">
      <div><div class="kl">年避免 EU 隱含碳排（三 SKU）</div><div class="kv">10,663 ➔ 5,468 tCO2e</div></div>
      <div class="kd">-48.7%</div>
    </div>
    <div class="kpi-card">
      <div><div class="kl">綠色 MRP 最佳折衷解成效</div><div class="kv">降碳 31.0%｜總成本降 6.8%</div></div>
      <div class="kd">帕累托雙贏</div>
    </div>
  </div>

  <div class="footer-note">
    <div>說明：To-Be 架構以事件驅動模式自動連動 ERP 單據（PO/WO/SO）與 AI 核心引擎，將環安衛人員自重複手工貼表解放至高價值例外治理。</div>
    <div>CarbonLedger AI-ERP 流程改造對比｜300 DPI</div>
  </div>
</div>

<script>
// Draw clean, zero-dangling orthogonal arrows inside As-Is and To-Be swimlanes
(function() {{
  const NS = "http://www.w3.org/2000/svg";
  function makeSvgTools(wrapId, svgId) {{
    const wrap = document.getElementById(wrapId);
    const svg = document.getElementById(svgId);
    const wr = wrap.getBoundingClientRect();

    // Add arrowhead marker definitions
    const defs = document.createElementNS(NS, 'defs');
    [['arr-red','#DC2626'],['arr-gray','#64748B'],['arr-blue','#1D4ED8'],['arr-teal','#0D9488']].forEach(([id, col]) => {{
      const m = document.createElementNS(NS, 'marker');
      m.setAttribute('id', wrapId + '_' + id);
      m.setAttribute('markerWidth', '7'); m.setAttribute('markerHeight', '7');
      m.setAttribute('refX', '6'); m.setAttribute('refY', '3.5');
      m.setAttribute('orient', 'auto');
      const poly = document.createElementNS(NS, 'polygon');
      poly.setAttribute('points', '0,0.5 6.5,3.5 0,6.5');
      poly.setAttribute('fill', col);
      m.appendChild(poly);
      defs.appendChild(m);
    }});
    svg.appendChild(defs);

    function box(id) {{
      const r = document.getElementById(id).getBoundingClientRect();
      return {{ l: r.left-wr.left, r: r.right-wr.left, t: r.top-wr.top, b: r.bottom-wr.top, cx: (r.left+r.right)/2-wr.left, cy: (r.top+r.bottom)/2-wr.top }};
    }}
    function arrow(pts, col, markerKey, dashed=false) {{
      const p = document.createElementNS(NS, 'path');
      const d = pts.map((pt, i) => (i===0?'M':'L') + pt[0].toFixed(1) + ',' + pt[1].toFixed(1)).join(' ');
      p.setAttribute('d', d);
      p.setAttribute('fill', 'none');
      p.setAttribute('stroke', col);
      p.setAttribute('stroke-width', dashed ? '1.6' : '2.0');
      if (dashed) p.setAttribute('stroke-dasharray', '4,3');
      p.setAttribute('marker-end', `url(#${{wrapId}}_${{markerKey}})`);
      svg.appendChild(p);
    }}
    return {{ box, arrow }};
  }}

  // AS-IS arrows
  const A = makeSvgTools('wrap-asis', 'svg-asis');
  const ap1=A.box('a_p1'), ap2=A.box('a_p2'), ap4=A.box('a_p4'), am2=A.box('a_m2'), am3=A.box('a_m3'), af3=A.box('a_f3'), af4=A.box('a_f4'), ae4=A.box('a_e4'), ae5=A.box('a_e5');
  A.arrow([[ap1.r, ap1.cy], [ap2.l-2, ap2.cy]], '#64748B', 'arr-gray');
  A.arrow([[ap2.cx, ap2.b], [am2.cx, am2.t-2]], '#DC2626', 'arr-red', true);
  A.arrow([[am2.r, am2.cy], [am3.l-2, am3.cy]], '#64748B', 'arr-gray');
  A.arrow([[am3.cx, am3.b], [af3.cx, af3.t-2]], '#64748B', 'arr-gray', true);
  A.arrow([[af3.r, af3.cy], [af4.l-2, af4.cy]], '#64748B', 'arr-gray');
  // Annual manual handoffs into Excel bottleneck
  A.arrow([[ap4.cx, ap4.b], [ap4.cx, af4.t-2]], '#DC2626', 'arr-red', true);
  A.arrow([[af4.cx, af4.b], [ae4.cx, ae4.t-2]], '#DC2626', 'arr-red', true);
  A.arrow([[ae4.r, ae4.cy], [ae5.l-2, ae5.cy]], '#DC2626', 'arr-red');

  // TO-BE arrows
  const T = makeSvgTools('wrap-tobe', 'svg-tobe');
  const tp1=T.box('t_p1'), tp2=T.box('t_p2'), tp5=T.box('t_p5');
  const tm2=T.box('t_m2'), tm3=T.box('t_m3');
  const tf3=T.box('t_f3'), tf4=T.box('t_f4');
  const te4=T.box('t_e4'), te5=T.box('t_e5');
  const ai1=T.box('t_ai1'), ai2=T.box('t_ai2'), ai3=T.box('t_ai3'), ai4=T.box('t_ai4'), ai5=T.box('t_ai5');

  // Horizontal business flows
  T.arrow([[tp1.r, tp1.cy], [tp2.l-2, tp2.cy]], '#1D4ED8', 'arr-blue');
  T.arrow([[tm2.r, tm2.cy], [tm3.l-2, tm3.cy]], '#1D4ED8', 'arr-blue');
  T.arrow([[tf3.r, tf3.cy], [tf4.l-2, tf4.cy]], '#1D4ED8', 'arr-blue');
  T.arrow([[te4.r, te4.cy], [te5.l-2, te5.cy]], '#1D4ED8', 'arr-blue');
  // Continuous AI core backbone
  T.arrow([[ai1.r, ai1.cy], [ai2.l-2, ai2.cy]], '#0D9488', 'arr-teal');
  T.arrow([[ai2.r, ai2.cy], [ai3.l-2, ai3.cy]], '#0D9488', 'arr-teal');
  T.arrow([[ai3.r, ai3.cy], [ai4.l-2, ai4.cy]], '#0D9488', 'arr-teal');
  T.arrow([[ai4.r, ai4.cy], [ai5.l-2, ai5.cy]], '#0D9488', 'arr-teal');
  // Vertical event hooks between business lanes and AI core
  T.arrow([[ai1.cx, ai1.t], [tp1.cx, tp1.b+2]], '#0D9488', 'arr-teal', true);
  T.arrow([[tp2.cx, tp2.b], [tm2.cx, tm2.t-2]], '#1D4ED8', 'arr-blue', true);
  T.arrow([[tm2.cx, tm2.b], [ai2.cx, ai2.t-2]], '#0D9488', 'arr-teal', true);
  T.arrow([[ai3.cx, ai3.t], [tf3.cx, tf3.b+2]], '#0D9488', 'arr-teal', true);
  T.arrow([[ai4.cx, ai4.t], [te4.cx, te4.b+2]], '#0D9488', 'arr-teal', true);
  T.arrow([[ai5.cx, ai5.t], [te5.cx, te5.b+2]], '#0D9488', 'arr-teal', true);
  T.arrow([[te5.cx, te5.t], [tp5.cx, tp5.b+2]], '#0D9488', 'arr-teal', true);
}})();
</script>
</body></html>"""

# ==============================================================================
# FIG 03: CarbonLedger AI-ERP 五層式系統架構圖
# ==============================================================================
HTML_FIG03 = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><style>
{COMMON_CSS}
.canvas {{ width: 1660px; height: 1060px; }}
.arch-wrapper {{
  display: grid;
  grid-template-columns: 74px 1fr 74px;
  gap: 14px;
  align-items: stretch;
  height: 855px;
}}
.side-pillar {{
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 16px 8px;
  color: #FFFFFF;
  text-align: center;
  box-shadow: 0 3px 10px rgba(15,44,89,0.1);
}}
.pillar-left {{ background: linear-gradient(180deg, #0F2C59 0%, #1E3A8A 100%); }}
.pillar-right {{ background: linear-gradient(180deg, #0F766E 0%, #0D9488 100%); }}
.pillar-text {{
  writing-mode: vertical-rl;
  font-size: 14.5px;
  font-weight: 800;
  letter-spacing: 3px;
  line-height: 1.5;
}}
.pillar-sub {{
  writing-mode: vertical-rl;
  font-size: 11.5px;
  color: #CBD5E1;
  margin-top: 14px;
  letter-spacing: 1.5px;
}}

.layers-col {{
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 8px;
}}
.layer-card {{
  background: #FFFFFF;
  border: 1.5px solid #CBD5E1;
  border-radius: 10px;
  padding: 11px 16px;
  box-shadow: 0 2px 6px rgba(15,44,89,0.04);
  display: grid;
  grid-template-columns: 222px 1fr;
  gap: 14px;
  align-items: center;
}}
.layer-card.core {{
  border: 2px solid #0D9488;
  background: #F0FDFA;
  box-shadow: 0 4px 14px rgba(13,148,136,0.12);
}}
.layer-card.ai {{ border-left: 6px solid #0284C7; }}
.layer-card.pres {{ border-left: 6px solid #0F2C59; }}
.layer-card.data {{ border-left: 6px solid #475569; }}
.layer-card.infra {{ border-left: 6px solid #D97706; }}

.layer-meta {{
  border-right: 1.5px solid #E2E8F0;
  padding-right: 12px;
}}
.layer-num {{
  display: inline-block;
  font-size: 11px;
  font-weight: 800;
  color: #FFFFFF;
  background: #0F2C59;
  padding: 2px 8px;
  border-radius: 4px;
  margin-bottom: 4px;
}}
.core .layer-num {{ background: #0D9488; }}
.ai .layer-num {{ background: #0284C7; }}
.data .layer-num {{ background: #475569; }}
.infra .layer-num {{ background: #D97706; }}
.layer-name {{ font-size: 15px; font-weight: 800; color: #0F172A; line-height: 1.28; }}
.layer-eng {{ font-size: 10.8px; color: #64748B; font-weight: 600; margin-top: 2px; }}

.mod-grid-5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 9px; }}
.mod-grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
.mod-grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; }}

.mod {{
  background: #F8FAFC;
  border: 1px solid #CBD5E1;
  border-radius: 7px;
  padding: 9px 10px;
}}
.mod .mt {{ font-size: 13px; font-weight: 800; color: #0F2C59; margin-bottom: 3px; }}
.mod .md {{ font-size: 11.4px; color: #475569; line-height: 1.4; }}

.mod.agent {{ background: #F0F9FF; border-color: #7DD3FC; }}
.mod.agent .mt {{ color: #0369A1; }}

.mod.engine {{
  background: #FFFFFF;
  border: 1.5px solid #0D9488;
  padding: 11px 13px;
}}
.mod.engine .mt {{
  color: #0F766E;
  font-size: 13.6px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.mod.engine .tag-core {{
  background: #CCFBF1;
  color: #0F766E;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
}}
.mod.engine .formula {{
  margin-top: 5px;
  background: #F8FAFC;
  border-left: 3px solid #0D9488;
  padding: 4px 7px;
  font-family: "Consolas", "Microsoft JhengHei", monospace;
  font-size: 11px;
  color: #0F2C59;
  font-weight: 700;
}}
.mod.store {{ background: #F8FAFC; border-color: #94A3B8; }}
.mod.edge {{ background: #FFFBEB; border-color: #FCD34D; }}
.mod.edge .mt {{ color: #92400E; }}

.flow-sep {{
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 28px;
  height: 18px;
  font-size: 11px;
  font-weight: 700;
  color: #0F2C59;
}}
.flow-chip {{
  background: #E2E8F0;
  padding: 1px 10px;
  border-radius: 99px;
  color: #334155;
}}
</style></head><body>
<div class="canvas">
  <div class="header">
    <div class="header-left">
      <div class="tag">FIGURE 03 ｜ FIVE-LAYER SYSTEM ARCHITECTURE</div>
      <h1>CarbonLedger AI-ERP 五層式系統架構圖</h1>
      <div class="subtitle">結合「事件驅動雙式碳帳本」、「多階 BOM 碳足跡捲算」、「多代理人 AI 憑證稽核」與「多目標綠色 MRP 引擎」之企業級架構</div>
    </div>
    <div class="header-right">
      <div class="brand">微服務 API-First 模組化架構</div>
      <div>支援地端 ERP 零侵入掛鉤與雲地混合部署</div>
    </div>
  </div>

  <div class="arch-wrapper">
    <div class="side-pillar pillar-left">
      <div class="pillar-text">資安權限・RBAC 與不可竄改稽核軌跡</div>
      <div class="pillar-sub">SHA-256 憑證雜湊｜SSO｜操作日誌</div>
    </div>

    <div class="layers-col">
      <div class="layer-card pres">
        <div class="layer-meta">
          <div class="layer-num">LAYER 5</div>
          <div class="layer-name">決策呈現層</div>
          <div class="layer-eng">Presentation &amp; Decision Cockpit</div>
        </div>
        <div class="mod-grid-5">
          <div class="mod"><div class="mt">碳營運總覽儀表板</div><div class="md">Scope 1/2/3 KPI、月度減碳路徑、異常排碳即時告警</div></div>
          <div class="mod"><div class="mt">雙式碳帳本中心</div><div class="md">PO/WO/SO 財碳分錄查詢、試算平衡驗證、一鍵模擬過帳</div></div>
          <div class="mod"><div class="mt">BOM PCF 與毛利視圖</div><div class="md">多階樹狀拆解、預設 vs. 實測 vs. 最佳化碳調整毛利率</div></div>
          <div class="mod"><div class="mt">AI 憑證審查工作台</div><div class="md">憑證上傳、AI 推理軌跡檢視、DQR 評等與一鍵核決</div></div>
          <div class="mod"><div class="mt">綠色 MRP 與合規沙盒</div><div class="md">權重/ETS/綠電拉桿模擬、CBAM CSV 與台灣碳費三級試算</div></div>
        </div>
      </div>

      <div class="flow-sep"><span>▲▼ RESTful JSON API / WebSocket 即時推播</span><span class="flow-chip">決策指令下行 ＆ 即時 KPI 上行</span></div>

      <div class="layer-card ai">
        <div class="layer-meta">
          <div class="layer-num">LAYER 4</div>
          <div class="layer-name">AI 多代理人服務層</div>
          <div class="layer-eng">Multi-Agent AI Orchestration</div>
        </div>
        <div class="mod-grid-4">
          <div class="mod agent"><div class="mt">① OCR 憑證擷取代理人</div><div class="md">多模態版面解析台電電費單、鋼廠 MTC 材質證明與油單，轉為標準 JSON</div></div>
          <div class="mod agent"><div class="mt">② 係數語意比對代理人</div><div class="md">檢索增強生成 (RAG) 精準匹配能源署、EU CBAM 與 Ecoinvent 係數</div></div>
          <div class="mod agent"><div class="mt">③ DQR 品質稽核代理人</div><div class="md">依技術/時間/地理 5 維度評定 DQR 分數、信心度與離群值預警</div></div>
          <div class="mod agent"><div class="mt">④ 綠色決策副駕駛代理人</div><div class="md">自動生成降碳採購建議、高碳料號根因診斷與減量情境摘要</div></div>
        </div>
      </div>

      <div class="flow-sep"><span>▲▼ 結構化碳事件匯流排 (Event Bus) ＋ 核決過帳介面</span><span class="flow-chip">人工覆核 (Human-in-the-Loop) 閘道</span></div>

      <div class="layer-card core">
        <div class="layer-meta">
          <div class="layer-num">LAYER 3 ★ CORE</div>
          <div class="layer-name">核心運算引擎層</div>
          <div class="layer-eng">Carbon-ERP Core Engines</div>
        </div>
        <div class="mod-grid-3">
          <div class="mod engine">
            <div class="mt">雙式碳帳本引擎 <span class="tag-core">Double-Entry</span></div>
            <div class="md">以交易事件同步寫入借貸平衡碳分錄（原料/在製/銷貨碳資產 ↔ 供應鏈/電力碳負債），確保跨期結轉零漏記。</div>
            <div class="formula">Σ Debit(CO2e) ≡ Σ Credit(CO2e)</div>
          </div>
          <div class="mod engine">
            <div class="mt">多階 BOM PCF 捲算引擎 <span class="tag-core">Recursive BOM</span></div>
            <div class="md">沿母子料號 BOM 樹遞迴捲算原料、製程電力、表面處理與物流碳排，即時輸出單位 PCF 與碳調整毛利。</div>
            <div class="formula">PCF_i = Σ(a_ij·PCF_j) + E_proc·EF_grid</div>
          </div>
          <div class="mod engine">
            <div class="mt">綠色 MRP 多目標最佳化 <span class="tag-core">Pareto LP</span></div>
            <div class="md">在產能、交期、再生比限制下聯立求解「採購＋CBAM 總成本」與「碳排」帕累托前緣最佳配額。</div>
            <div class="formula">min λ·(C_proc + C_CBAM) + (1-λ)·E_tot</div>
          </div>
        </div>
      </div>

      <div class="flow-sep"><span>▲▼ ORM 交易鎖定 / ACID 資料庫讀寫</span><span class="flow-chip">版本控管與時序生效區間驗證</span></div>

      <div class="layer-card data">
        <div class="layer-meta">
          <div class="layer-num">LAYER 2</div>
          <div class="layer-name">資料與係數治理層</div>
          <div class="layer-eng">Data &amp; Factor Governance</div>
        </div>
        <div class="mod-grid-4">
          <div class="mod store"><div class="mt">雙式碳帳本資料庫</div><div class="md">ERP_TXN、CARBON_JOURNAL 表頭/明細、CBAM 申報批次</div></div>
          <div class="mod store"><div class="mt">排放係數版本主檔</div><div class="md">能源署 0.474（支援 114 年產業分流 0.466）、EU 預設值與 Ecoinvent 版控</div></div>
          <div class="mod store"><div class="mt">多階 BOM 與綠色報價庫</div><div class="md">SKU 結構樹、製程能耗、供應商單價/PCF/再生比例檔</div></div>
          <div class="mod store"><div class="mt">憑證原件與稽核倉儲</div><div class="md">AI_DOC_AUDIT、OCR JSON、原始影像雜湊與向量索引</div></div>
        </div>
      </div>

      <div class="flow-sep"><span>▲▼ ETL / Webhook / Modbus-MQTT 閘道器</span><span class="flow-chip">零侵入異質系統整併</span></div>

      <div class="layer-card infra">
        <div class="layer-meta">
          <div class="layer-num">LAYER 1</div>
          <div class="layer-name">地端 ERP／IoT<br>與外部法規介接層</div>
          <div class="layer-eng">ERP, IoT &amp; Regulatory APIs</div>
        </div>
        <div class="mod-grid-4">
          <div class="mod edge"><div class="mt">既有地端 ERP 介接</div><div class="md">SAP / 鼎新 Workflow ERP（PO 收料、WO 工單、SO 出貨 API）</div></div>
          <div class="mod edge"><div class="mt">工廠 IoT / 智慧電表</div><div class="md">機台 SCADA 與分區電表即時擷取 kWh 與天然氣流量</div></div>
          <div class="mod edge"><div class="mt">供應商綠色門戶</div><div class="md">鋼廠／鋁廠上傳 MTC 材質證明、再生比例與一級 PCF</div></div>
          <div class="mod edge"><div class="mt">外部法規與市場 API</div><div class="md">EU ETS 碳價行情、能源署電力係數、台灣環境部碳費參數</div></div>
        </div>
      </div>
    </div>

    <div class="side-pillar pillar-right">
      <div class="pillar-text">國際與國內法規合規標準引擎</div>
      <div class="pillar-sub">ISO 14064-1｜ISO 14067｜EU CBAM｜台灣碳費</div>
    </div>
  </div>

  <div class="footer-note">
    <div>架構設計原則：核心運算層採零侵入事件驅動模式掛鉤既有中小企業 ERP，初期建置成本壓低至 NT$240 萬，6 個月內可完成上線。</div>
    <div>CarbonLedger AI-ERP 系統架構圖｜300 DPI</div>
  </div>
</div>
</body></html>"""

# ==============================================================================
# FIG 04: 核心資料庫實體關聯圖 (ERD) — 寬裕通道、零重疊標籤與 Crow's Foot 精準連線
# ==============================================================================
HTML_FIG04 = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8"><style>
{COMMON_CSS}
.canvas {{ width: 1740px; height: 1130px; }}
.erd-stage {{
  position: relative;
  width: 1672px;
  height: 942px;
}}
#erd-svg {{
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 3;
}}
.erd-grid {{
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: 484px 484px 484px;
  grid-template-rows: 274px 274px 274px;
  column-gap: 110px;
  row-gap: 54px;
}}
.tbl {{
  background: #FFFFFF;
  border: 1.8px solid #0F2C59;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 3px 10px rgba(15,44,89,0.08);
  display: flex;
  flex-direction: column;
}}
.tbl.core {{ border-color: #0D9488; border-width: 2.2px; }}
.tbl-head {{
  background: #0F2C59;
  color: #FFFFFF;
  padding: 7px 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}}
.tbl.core .tbl-head {{ background: #0D9488; }}
.tbl-name {{
  font-family: "Consolas", "Segoe UI", monospace;
  font-size: 13.3px;
  font-weight: 800;
  letter-spacing: 0.2px;
}}
.tbl-zh {{
  font-size: 11.4px;
  font-weight: 700;
  color: #CBD5E1;
}}
.tbl.core .tbl-zh {{ color: #CCFBF1; }}
.tbl-body {{
  padding: 6px 10px;
  font-size: 11.5px;
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-evenly;
}}
.col {{
  display: grid;
  grid-template-columns: 42px 186px 104px 1fr;
  align-items: center;
  padding: 2.5px 4px;
  border-bottom: 1px dashed #E2E8F0;
}}
.col:last-child {{ border-bottom: none; }}
.col.pk-row {{ background: #FEFCE8; border-radius: 3px; }}
.col.fk-row {{ background: #F0FDFA; border-radius: 3px; }}
.kbadge {{
  display: inline-block;
  font-size: 9.8px;
  font-weight: 800;
  text-align: center;
  width: 32px;
  padding: 1px 0;
  border-radius: 3px;
}}
.k-pk {{ background: #D97706; color: #FFFFFF; }}
.k-fk {{ background: #0D9488; color: #FFFFFF; }}
.k-none {{ color: #CBD5E1; }}
.cname {{
  font-family: "Consolas", monospace;
  font-weight: 700;
  color: #0F172A;
  font-size: 11.4px;
}}
.ctype {{
  font-family: "Consolas", monospace;
  color: #64748B;
  font-size: 10.5px;
}}
.cdesc {{
  color: #475569;
  font-size: 10.8px;
  text-align: right;
}}

.legend-card {{
  background: #FFFFFF;
  border: 1.5px dashed #94A3B8;
  border-radius: 8px;
  padding: 13px 16px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}}
.leg-title {{
  font-size: 14px;
  font-weight: 800;
  color: #0F2C59;
  border-bottom: 2px solid #E2E8F0;
  padding-bottom: 6px;
  margin-bottom: 8px;
}}
.leg-row {{
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  color: #334155;
  margin-bottom: 6px;
}}
.rule-box {{
  background: #F0FDFA;
  border-left: 4px solid #0D9488;
  padding: 8px 10px;
  border-radius: 4px;
  font-size: 11.4px;
  color: #0F172A;
  line-height: 1.5;
}}
</style></head><body>
<div class="canvas">
  <div class="header">
    <div class="header-left">
      <div class="tag">FIGURE 04 ｜ ENTITY-RELATIONSHIP DIAGRAM (3NF RELATIONAL DATA MODEL)</div>
      <h1>CarbonLedger AI-ERP 核心資料庫實體關聯圖（ERD）</h1>
      <div class="subtitle">涵蓋 ERP 交易、雙式碳帳本表頭／明細、多階 BOM、係數版本主檔、AI 憑證稽核、供應商綠色報價與 CBAM 申報批次（共 8 張核心資料表）</div>
    </div>
    <div class="header-right">
      <div class="brand">ACID 雙式借貸完整約束</div>
      <div>Crow's Foot 1:N 關聯標記</div>
    </div>
  </div>

  <div class="erd-stage" id="stage">
    <svg id="erd-svg"></svg>

    <div class="erd-grid">
      <!-- R1C1: ERP_TXN -->
      <div class="tbl" id="t_erp">
        <div class="tbl-head"><span class="tbl-name">ERP_TXN</span><span class="tbl-zh">ERP 原始交易主檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">txn_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">交易單據編號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">txn_type</span><span class="ctype">ENUM</span><span class="cdesc">PO / WO / SO</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">sku_code</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">料號代碼</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">quote_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">供應商報價</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">qty_ton</span><span class="ctype">DECIMAL(12,3)</span><span class="cdesc">交易數量(噸)</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">amount_ntd</span><span class="ctype">DECIMAL(14,2)</span><span class="cdesc">財務交易金額</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">txn_date</span><span class="ctype">TIMESTAMP</span><span class="cdesc">單據過帳時間</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">carbon_posted</span><span class="ctype">BOOLEAN</span><span class="cdesc">碳帳過帳狀態</span></div>
        </div>
      </div>

      <!-- R1C2: CARBON_JOURNAL_HEADER -->
      <div class="tbl core" id="t_hdr">
        <div class="tbl-head"><span class="tbl-name">CARBON_JOURNAL_HEADER</span><span class="tbl-zh">雙式碳帳本表頭</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">journal_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">碳傳票編號</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">txn_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">來源 ERP 單據</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">audit_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">AI 憑證稽核碼</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">posting_date</span><span class="ctype">DATE</span><span class="cdesc">碳會計記帳日</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">scope_type</span><span class="ctype">ENUM</span><span class="cdesc">Scope 1/2/3</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">total_debit_t</span><span class="ctype">DECIMAL(12,4)</span><span class="cdesc">借方碳總量</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">total_credit_t</span><span class="ctype">DECIMAL(12,4)</span><span class="cdesc">貸方碳總量</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">is_balanced</span><span class="ctype">BOOLEAN</span><span class="cdesc">DR ≡ CR 驗證</span></div>
        </div>
      </div>

      <!-- R1C3: AI_DOC_AUDIT -->
      <div class="tbl" id="t_ai">
        <div class="tbl-head"><span class="tbl-name">AI_DOC_AUDIT</span><span class="tbl-zh">AI 憑證解析稽核檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">audit_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">憑證稽核編號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">doc_type</span><span class="ctype">ENUM</span><span class="cdesc">電費/MTC/油單</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">file_sha256</span><span class="ctype">CHAR(64)</span><span class="cdesc">原件防竄改雜湊</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">extracted_json</span><span class="ctype">JSONB</span><span class="cdesc">OCR 結構化欄位</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">dqr_score</span><span class="ctype">DECIMAL(3,2)</span><span class="cdesc">數據品質 1–5</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">confidence_pct</span><span class="ctype">DECIMAL(5,2)</span><span class="cdesc">AI 信心分數 %</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">review_status</span><span class="ctype">ENUM</span><span class="cdesc">自動/人工核准</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">reviewed_by</span><span class="ctype">VARCHAR(32)</span><span class="cdesc">覆核人員 ID</span></div>
        </div>
      </div>

      <!-- R2C1: BOM_STRUCTURE -->
      <div class="tbl" id="t_bom">
        <div class="tbl-head"><span class="tbl-name">BOM_STRUCTURE</span><span class="tbl-zh">多階 BOM 與製程結構檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">bom_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">BOM 節點編號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">parent_sku</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">母件料號(成品)</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">child_sku</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">子件料號(原料)</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">bom_level</span><span class="ctype">INT</span><span class="cdesc">BOM 展開階層</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">qty_per_unit</span><span class="ctype">DECIMAL(10,4)</span><span class="cdesc">單位用量比</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">process_kwh</span><span class="ctype">DECIMAL(10,2)</span><span class="cdesc">製程耗電 kWh/t</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">factor_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">綁定排放係數</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">unit_pcf_tco2e</span><span class="ctype">DECIMAL(8,4)</span><span class="cdesc">捲算單位 PCF</span></div>
        </div>
      </div>

      <!-- R2C2: CARBON_JOURNAL_LINE -->
      <div class="tbl core" id="t_line">
        <div class="tbl-head"><span class="tbl-name">CARBON_JOURNAL_LINE</span><span class="tbl-zh">雙式碳分錄明細</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">line_id</span><span class="ctype">BIGINT</span><span class="cdesc">明細流水號</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">journal_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">所屬碳傳票</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">account_code</span><span class="ctype">VARCHAR(16)</span><span class="cdesc">碳會計科目碼</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">dc_flag</span><span class="ctype">ENUM</span><span class="cdesc">DR 借 / CR 貸</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">activity_qty</span><span class="ctype">DECIMAL(12,3)</span><span class="cdesc">活動數據量</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">factor_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">引用係數版本</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">co2e_qty</span><span class="ctype">DECIMAL(12,4)</span><span class="cdesc">當量 tCO2e</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">sku_code</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">歸屬料號</span></div>
        </div>
      </div>

      <!-- R2C3: EMISSION_FACTOR_MASTER -->
      <div class="tbl" id="t_ef">
        <div class="tbl-head"><span class="tbl-name">EMISSION_FACTOR_MASTER</span><span class="tbl-zh">排放係數版本主檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">factor_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">係數主鍵編號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">factor_name</span><span class="ctype">VARCHAR(80)</span><span class="cdesc">係數品項名稱</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">source_org</span><span class="ctype">VARCHAR(40)</span><span class="cdesc">能源署/EU/Eco</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">co2e_value</span><span class="ctype">DECIMAL(10,5)</span><span class="cdesc">0.474 / 0.466</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">unit</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">計算基準單位</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">dqr_tier</span><span class="ctype">ENUM</span><span class="cdesc">實測/二級/預設</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">valid_from</span><span class="ctype">DATE</span><span class="cdesc">版本生效日</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">valid_to</span><span class="ctype">DATE</span><span class="cdesc">版本失效日</span></div>
        </div>
      </div>

      <!-- R3C1: SUPPLIER_GREEN_QUOTE -->
      <div class="tbl" id="t_sup">
        <div class="tbl-head"><span class="tbl-name">SUPPLIER_GREEN_QUOTE</span><span class="tbl-zh">供應商綠色報價檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">quote_id</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">綠色報價編號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">supplier_name</span><span class="ctype">VARCHAR(60)</span><span class="cdesc">中鋼/豐興/鋁廠</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">sku_code</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">供應原料料號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">unit_price_ntd</span><span class="ctype">DECIMAL(12,2)</span><span class="cdesc">採購單價 NT$/t</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">pcf_tco2e_ton</span><span class="ctype">DECIMAL(8,4)</span><span class="cdesc">原料碳足跡</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">recycled_ratio</span><span class="ctype">DECIMAL(5,2)</span><span class="cdesc">再生料比例 %</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">capacity_ton</span><span class="ctype">DECIMAL(10,2)</span><span class="cdesc">最大月供應量</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">lead_time_days</span><span class="ctype">INT</span><span class="cdesc">交期天數</span></div>
        </div>
      </div>

      <!-- R3C2: CBAM_REPORT_BATCH -->
      <div class="tbl" id="t_cbam">
        <div class="tbl-head"><span class="tbl-name">CBAM_REPORT_BATCH</span><span class="tbl-zh">EU CBAM 申報批次檔</span></div>
        <div class="tbl-body">
          <div class="col pk-row"><span class="kbadge k-pk">PK</span><span class="cname">batch_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">申報批次主鍵</span></div>
          <div class="col fk-row"><span class="kbadge k-fk">FK</span><span class="cname">journal_id</span><span class="ctype">VARCHAR(24)</span><span class="cdesc">關聯銷貨碳傳票</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">report_quarter</span><span class="ctype">VARCHAR(10)</span><span class="cdesc">申報季別 2026Q1</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">cn_code</span><span class="ctype">VARCHAR(12)</span><span class="cdesc">7318 15 / 7616</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">sku_code</span><span class="ctype">VARCHAR(20)</span><span class="cdesc">出口歐盟料號</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">export_ton</span><span class="ctype">DECIMAL(10,2)</span><span class="cdesc">出口重量(噸)</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">embedded_tco2e</span><span class="ctype">DECIMAL(12,4)</span><span class="cdesc">實測隱含碳排</span></div>
          <div class="col"><span class="kbadge k-none">•</span><span class="cname">est_liability_ntd</span><span class="ctype">DECIMAL(14,2)</span><span class="cdesc">預估憑證負債</span></div>
        </div>
      </div>

      <!-- R3C3: LEGEND & INTEGRITY RULES -->
      <div class="legend-card">
        <div>
          <div class="leg-title">圖例說明與資料庫完整性約束</div>
          <div class="leg-row"><span class="kbadge k-pk">PK</span> <strong>主鍵 (Primary Key)</strong>：唯一識別每一筆資料紀錄</div>
          <div class="leg-row"><span class="kbadge k-fk">FK</span> <strong>外來鍵 (Foreign Key)</strong>：維持跨表參照完整性</div>
          <div class="leg-row">
            <svg width="54" height="16" style="flex-shrink:0;">
              <line x1="2" y1="8" x2="48" y2="8" stroke="#0F2C59" stroke-width="2.2"/>
              <line x1="8" y1="3" x2="8" y2="13" stroke="#0F2C59" stroke-width="2.2"/>
              <line x1="40" y1="8" x2="50" y2="3" stroke="#0F2C59" stroke-width="2"/>
              <line x1="40" y1="8" x2="50" y2="13" stroke="#0F2C59" stroke-width="2"/>
            </svg>
            <span><strong>1 : N 關聯 (Crow's Foot)</strong>：一對多父子參照</span>
          </div>
          <div class="leg-row">
            <span style="display:inline-block;width:16px;height:12px;background:#0D9488;border-radius:3px;"></span>
            <span><strong>翠玉綠標頭</strong>：雙式碳帳本核心交易資料表</span>
          </div>
        </div>
        <div class="rule-box">
          <strong>核心會計與確信約束：</strong><br>
          ① <code>CHECK (total_debit_t = total_credit_t)</code> 強制每筆碳傳票借貸必平。<br>
          ② <code>EMISSION_FACTOR_MASTER</code> 採生效區間版控，歷史碳帳本永不被覆寫。<br>
          ③ <code>AI_DOC_AUDIT.file_sha256</code> 鎖定原件雜湊，滿足 ISO 14064-3 確信。
        </div>
      </div>
    </div>
  </div>

  <div class="footer-note">
    <div>資料模型設計：採第三正規化 (3NF) 並保留不可變雙式分錄快照，確保跨年度係數更新時歷史碳足跡與 CBAM 申報數據 100% 可重現。</div>
    <div>CarbonLedger AI-ERP 實體關聯圖 (ERD)｜300 DPI</div>
  </div>
</div>

<script>
(function() {{
  const stage = document.getElementById('stage');
  const svg = document.getElementById('erd-svg');
  const sr = stage.getBoundingClientRect();

  function box(id) {{
    const r = document.getElementById(id).getBoundingClientRect();
    return {{
      l: r.left - sr.left, r: r.right - sr.left,
      t: r.top - sr.top, b: r.bottom - sr.top,
      cx: (r.left + r.right)/2 - sr.left, cy: (r.top + r.bottom)/2 - sr.top
    }};
  }}

  const NS = "http://www.w3.org/2000/svg";
  function el(tag, attrs) {{
    const node = document.createElementNS(NS, tag);
    for (const [k,v] of Object.entries(attrs)) node.setAttribute(k, v);
    return node;
  }}

  function drawOneMark(x, y, dir, color) {{
    const off = 9;
    if (dir === 'R') svg.appendChild(el('line', {{x1:x+off, y1:y-7, x2:x+off, y2:y+7, stroke:color, 'stroke-width':2.2}}));
    if (dir === 'L') svg.appendChild(el('line', {{x1:x-off, y1:y-7, x2:x-off, y2:y+7, stroke:color, 'stroke-width':2.2}}));
    if (dir === 'D') svg.appendChild(el('line', {{x1:x-7, y1:y+off, x2:x+7, y2:y+off, stroke:color, 'stroke-width':2.2}}));
    if (dir === 'U') svg.appendChild(el('line', {{x1:x-7, y1:y-off, x2:x+7, y2:y-off, stroke:color, 'stroke-width':2.2}}));
  }}

  function drawManyMark(x, y, dir, color) {{
    const len = 12, sp = 7;
    if (dir === 'R') {{
      svg.appendChild(el('line', {{x1:x-len, y1:y, x2:x, y2:y-sp, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x-len, y1:y, x2:x, y2:y+sp, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x-len, y1:y-6, x2:x-len, y2:y+6, stroke:color, 'stroke-width':2}}));
    }} else if (dir === 'L') {{
      svg.appendChild(el('line', {{x1:x+len, y1:y, x2:x, y2:y-sp, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x+len, y1:y, x2:x, y2:y+sp, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x+len, y1:y-6, x2:x+len, y2:y+6, stroke:color, 'stroke-width':2}}));
    }} else if (dir === 'D') {{
      svg.appendChild(el('line', {{x1:x, y1:y-len, x2:x-sp, y2:y, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x, y1:y-len, x2:x+sp, y2:y, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x-6, y1:y-len, x2:x+6, y2:y-len, stroke:color, 'stroke-width':2}}));
    }} else if (dir === 'U') {{
      svg.appendChild(el('line', {{x1:x, y1:y+len, x2:x-sp, y2:y, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x, y1:y+len, x2:x+sp, y2:y, stroke:color, 'stroke-width':2.1}}));
      svg.appendChild(el('line', {{x1:x-6, y1:y+len, x2:x+6, y2:y+len, stroke:color, 'stroke-width':2}}));
    }}
  }}

  function drawLabel(label, lx, ly, color) {{
    // Accurate visual width for mixed ASCII + CJK text
    let w = 14;
    for (const ch of label) w += (ch.charCodeAt(0) > 127 ? 10.6 : 6.2);
    svg.appendChild(el('rect', {{
      x: lx - w/2, y: ly - 9.5, width: w, height: 19, rx: 4,
      fill: '#FFFFFF', stroke: color, 'stroke-width': 1.1
    }}));
    const t = el('text', {{
      x: lx, y: ly + 3.8, 'text-anchor': 'middle',
      fill: color, 'font-size': '10.2', 'font-weight': '800',
      'font-family': 'Microsoft JhengHei, Consolas, sans-serif'
    }});
    t.textContent = label;
    svg.appendChild(t);
  }}

  function connect(pts, startDir, endDir, color, label, lx, ly) {{
    const d = pts.map((p,i) => (i===0?'M':'L') + p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
    svg.appendChild(el('path', {{d, fill:'none', stroke:color, 'stroke-width':2.1, 'stroke-linejoin':'round'}}));
    drawOneMark(pts[0][0], pts[0][1], startDir, color);
    const last = pts[pts.length-1];
    drawManyMark(last[0], last[1], endDir, color);
    if (label) drawLabel(label, lx, ly, color);
  }}

  const erp = box('t_erp'), hdr = box('t_hdr'), ai = box('t_ai');
  const bom = box('t_bom'), line = box('t_line'), ef = box('t_ef');
  const sup = box('t_sup'), cbam = box('t_cbam');

  const gCol12 = (erp.r + hdr.l) / 2;
  const gCol23 = (hdr.r + ai.l) / 2;
  const gRow12 = (erp.b + bom.t) / 2;
  const gRow23 = (bom.b + sup.t) / 2;

  // 1. ERP_TXN (1) -> (N) CARBON_JOURNAL_HEADER
  connect([[erp.r, erp.cy - 22], [hdr.l, hdr.cy - 22]], 'R', 'R', '#0F2C59', '1:N 觸發', gCol12, erp.cy - 40);

  // 2. AI_DOC_AUDIT (1) -> (N) CARBON_JOURNAL_HEADER
  connect([[ai.l, ai.cy], [hdr.r, hdr.cy]], 'L', 'L', '#0284C7', '1:N 佐證', gCol23, ai.cy - 17);

  // 3. CARBON_JOURNAL_HEADER (1) -> (N) CARBON_JOURNAL_LINE
  connect([[hdr.cx, hdr.b], [line.cx, line.t]], 'D', 'D', '#0D9488', '1:N 分錄明細', hdr.cx + 66, gRow12 + 9);

  // 4. EMISSION_FACTOR_MASTER (1) -> (N) CARBON_JOURNAL_LINE
  connect([[ef.l, ef.cy], [line.r, line.cy]], 'L', 'L', '#475569', '1:N 引用係數', gCol23, ef.cy - 17);

  // 5. EMISSION_FACTOR_MASTER (1) -> (N) BOM_STRUCTURE [top lane of R1/R2 gutter]
  connect([
    [ef.cx, ef.t],
    [ef.cx, gRow12 - 12],
    [bom.cx + 55, gRow12 - 12],
    [bom.cx + 55, bom.t]
  ], 'U', 'D', '#64748B', '1:N 製程係數', gCol23 + 110, gRow12 - 12);

  // 6. BOM_STRUCTURE (1) -> (N) ERP_TXN
  connect([[bom.cx - 85, bom.t], [erp.cx - 85, erp.b]], 'U', 'U', '#0F2C59', '1:N 料號主檔', erp.cx - 148, gRow12);

  // 7. SUPPLIER_GREEN_QUOTE (1) -> (N) ERP_TXN [left track of Col1-Col2 gutter, label neatly in upper-mid]
  connect([
    [sup.r, sup.cy - 10],
    [gCol12 - 22, sup.cy - 10],
    [gCol12 - 22, erp.cy + 56],
    [erp.r, erp.cy + 56]
  ], 'R', 'L', '#D97706', '1:N 採購報價', gCol12 - 22, bom.cy - 55);

  // 8. CARBON_JOURNAL_HEADER (1) -> (N) CBAM_REPORT_BATCH [right track of Col1-Col2 gutter, label neatly in lower-mid]
  connect([
    [hdr.l, hdr.cy + 56],
    [gCol12 + 22, hdr.cy + 56],
    [gCol12 + 22, cbam.cy + 15],
    [cbam.l, cbam.cy + 15]
  ], 'L', 'R', '#0D9488', '1:N 彙總申報', gCol12 + 22, bom.cy + 60);

  // 9. BOM_STRUCTURE (1) -> (N) CBAM_REPORT_BATCH [cleanly along R2/R3 gutter, label centered over CBAM left-top]
  connect([
    [bom.cx + 90, bom.b],
    [bom.cx + 90, gRow23],
    [cbam.cx - 60, gRow23],
    [cbam.cx - 60, cbam.t]
  ], 'D', 'D', '#1E3A8A', '1:N 實測 PCF', cbam.cx - 135, gRow23);
}})();
</script>
</body></html>"""


SPECS = [
    ("fig01_industry_pain_points.png", HTML_FIG01, 1600, 960),
    ("fig02_asis_tobe_process.png", HTML_FIG02, 1660, 1040),
    ("fig03_system_architecture.png", HTML_FIG03, 1660, 1060),
    ("fig04_erd_data_model.png", HTML_FIG04, 1740, 1130),
]


def render_all():
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        for filename, html, w, h in SPECS:
            page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            page.set_content(html, wait_until="load")
            page.wait_for_timeout(200)
            out_path = OUT_DIR / filename
            page.screenshot(path=str(out_path), full_page=False)
            page.close()
            with Image.open(out_path) as img:
                img.save(out_path, dpi=(300, 300), optimize=True)
                print(f"[OK] {out_path.name} -> {img.size[0]}x{img.size[1]} px @ 300 DPI")
        browser.close()


if __name__ == "__main__":
    render_all()
