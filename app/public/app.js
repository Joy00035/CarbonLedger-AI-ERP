// CarbonLedger AI-ERP — Full-Stack Interactive Frontend Application
import {
  renderMonthlyTrajectoryChart,
  renderScopeDonutChart,
  renderBomComparisonChart,
  renderParetoChart,
  renderTaiwanFeeChart
} from '/charts.js';

const VIEW_META = {
  dashboard: {
    title: '碳營運總覽儀表板 (Green ERP Cockpit)',
    subtitle: '銳鋒精密工業 2026 年度盤查基準即時監控 · 113 電力係數 0.474（模擬基線）'
  },
  ledger: {
    title: '雙式碳帳本與 ERP 交易中心 (Double-Entry Carbon Ledger)',
    subtitle: 'ERP 交易單據同步產生「財務傳票 + 借貸平衡碳分錄」，支援ERP 批次匯入與試算表稽核'
  },
  bom: {
    title: '多階 BOM 碳足跡與碳調整毛利分析 (Multi-Level BOM PCF)',
    subtitle: '針對 EU CBAM 納管三大核心 SKU 動態展開四階碳結構，實時精算碳調整後真實毛利率'
  },
  copilot: {
    title: 'AI 多代理人憑證解析工作台 (AI Document Copilot)',
    subtitle: '離線原型 · 範例展示四階段流程，自訂文字採規則解析，請覆核後過帳'
  },
  mrp: {
    title: '綠色 MRP 多目標最佳化與 CBAM 沙盒 (Green-MRP)',
    subtitle: '即時調整成本 vs. 碳排權重、歐盟 ETS 碳價與綠電比例，比較採購方案並匯出年度試算'
  },
  'taiwan-fee': {
    title: '台灣碳費三級費率合規試算 (Taiwan Carbon Fee)',
    subtitle: '單廠基線 (6,100 tCO2e) vs. 集團合併門檻 (32,000 tCO2e) 三級費率 (300 / 100 / 50 元) 與 EU CBAM 抵減精算'
  }
};

const state = {
  activeView: 'dashboard',
  dashboard: null,
  ledger: null,
  bom: null,
  selectedSku: 'SKU-FLANGE-AL6061',
  bomScenario: 'optimized', // 'default' | 'actual' | 'optimized'
  copilotSamples: [],
  selectedSampleId: 'DOC-TPC-202612',
  copilotResult: null,
  copilotCustomMode: false,
  customText: '台電高壓契約電費補充帳單\n廠區：銳鋒精密岡山一廠熱處理區\n計費月份：2026/12\n實測總用電度數：128,000 kWh\n應繳金額：NT$499,200',
  analysisVersion: 0,
  voucherURL: null,
  voucherAmount: '',
  ocrLang: 'zh',
  mrpParams: { carbonWeight: 65, etsPrice: 85, greenPowerPct: 40 },
  mrpResult: null,
  twFeeParams: { mode: 'group', emissionsTCO2e: 32000, highCarbonLeakage: false, etsPriceEUR: 85 },
  twFeeResult: null
};

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ error: res.statusText }));
    throw new Error(err.error || 'API request failed');
  }
  return res.json();
}

function escapeHtml(text) {
  return String(text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
}

function fmtNTD(n) {
  return 'NT$' + Math.round(Number(n) || 0).toLocaleString('zh-TW');
}

function fmtWan(n) {
  return 'NT$' + (Number(n) / 10000).toFixed(1) + ' 萬';
}

function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.remove('hidden');
  clearTimeout(window.__toastTimer);
  window.__toastTimer = setTimeout(() => el.classList.add('hidden'), 3400);
}

function updateTopbarFromState() {
  if (state.ledger) {
    const tb = state.ledger.trialBalance;
    const countEl = document.getElementById('navLedgerCount');
    if (countEl) countEl.textContent = tb.entryCount;
    const chip = document.getElementById('ledgerBalanceChip');
    if (chip) {
      chip.innerHTML = `<span class="chip-dot"></span><span>雙式碳帳本借貸平衡 ✓ ${tb.carbonDiff.toFixed(2)} tCO2e (${tb.entryCount} 筆)</span>`;
    }
  }
  if (state.dashboard) {
    const tot = document.getElementById('topbarTotalEmission');
    if (tot) tot.textContent = Number(state.dashboard.kpis.liveTotalEmissions).toLocaleString('zh-TW');
  }
}

// =========================================================================
// VIEW 1: GREEN ERP COCKPIT DASHBOARD
// =========================================================================
function renderDashboard() {
  const d = state.dashboard;
  if (!d) return;
  const k = d.kpis;
  const container = document.getElementById('view-dashboard');

  const skuRows = d.skuSummary
    .map((s) => {
      const redPct = (((s.defaultPcf - s.optimizedPcf) / s.defaultPcf) * 100).toFixed(1);
      return `
        <div class="mini-sku-row">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:3px;">
            <div>
              <strong style="font-size:12px;">${s.sku}</strong>
              <span class="muted" style="font-size:11px;margin-left:5px;">${s.cnCode} · ${s.euAnnualTons.toLocaleString()}t</span>
            </div>
            <span class="badge emerald">-${redPct}% 碳強度</span>
          </div>
          <div style="display:flex;justify-content:space-between;font-size:11px;color:#475569;margin-bottom:4px;">
            <span>預設 ${s.defaultPcf} → 實測 ${s.actualPcf} → <strong>最佳化 ${s.optimizedPcf} t/t</strong></span>
            <span>碳後毛利 <strong>${s.adjMarginDefault}% → ${s.adjMarginOpt}%</strong></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${(100 - Number(redPct)).toFixed(0)}%"></div>
          </div>
        </div>
      `;
    })
    .join('');

  const alertsHtml = d.alerts
    .map((a) => {
      const sevLabel = a.severity === 'high' ? '高優先異常' : a.severity === 'medium' ? '合規提醒' : 'AI 最佳化建議';
      const sevBadge = a.severity === 'high' ? 'rose' : a.severity === 'medium' ? 'amber' : 'emerald';
      return `
        <div class="alert-card ${a.severity}">
          <div class="alert-head">
            <span class="badge ${sevBadge}">${sevLabel} · ${a.category}</span>
            <span class="muted" style="font-size:11px;">${a.time}</span>
          </div>
          <div class="alert-title">${a.title}</div>
          <p class="alert-desc">${a.detail}</p>
          <div style="margin-top:7px;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:11px;font-weight:700;color:${a.impactTCO2e < 0 ? '#047857' : '#b91c1c'};">
              預估碳排影響：${a.impactTCO2e > 0 ? '+' : ''}${a.impactTCO2e} tCO2e
            </span>
            <span class="badge slate">${a.status}</span>
          </div>
        </div>
      `;
    })
    .join('');

  container.innerHTML = `
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">2026 年度企業總排放量</span>
          <span class="badge emerald">ISO 14064-1</span>
        </div>
        <div class="kpi-value">${k.liveTotalEmissions.toLocaleString('zh-TW')}<span class="kpi-unit">tCO2e</span></div>
        <div class="kpi-foot">
          <span>${[k.scope1, k.scope2, k.scope3].map((v, i) => `S${i+1} ${v.toLocaleString()}`).join(' · ')}</span>
          <span class="badge slate">S1+2 ${(k.scope1 + k.scope2).toLocaleString()}t</span>
        </div>
      </div>

      <div class="kpi-card blue">
        <div class="kpi-top">
          <span class="kpi-label">EU CBAM 滿額等效年省</span>
          <span class="badge blue">ETS €85/t</span>
        </div>
        <div class="kpi-value">NT$1,545.5 萬<span class="kpi-unit">/年</span></div>
        <div class="kpi-foot">
          <span>避超額排放 <strong>5,195 t</strong> (-48.7%)</span>
          <span class="muted">初期估算 265萬</span>
        </div>
      </div>

      <div class="kpi-card indigo">
        <div class="kpi-top">
          <span class="kpi-label">EU 出口碳調整後毛利率</span>
          <span class="badge emerald">+4.1%p 修復</span>
        </div>
        <div class="kpi-value">${k.avgCarbonAdjMarginAfter}%<span class="kpi-unit">vs ${k.avgCarbonAdjMarginBefore}%</span></div>
        <div class="kpi-foot">
          <span>三大 CBAM 納管 SKU 加權毛利</span>
          <span>2,604 噸/年</span>
        </div>
      </div>

      <div class="kpi-card amber">
        <div class="kpi-top">
          <span class="kpi-label">3 年期 ROI 與盤查減工</span>
          <span class="badge amber">回收 7.2 月</span>
        </div>
        <div class="kpi-value">${k.roi3YrPct}%<span class="kpi-unit">NPV 837.2萬</span></div>
        <div class="kpi-foot">
          <span>盤查 1,280→192 hr (<strong>-85.0%</strong>)</span>
          <span>IRR 158.2%</span>
        </div>
      </div>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">2026 月度範疇碳排趨勢與綠色 MRP 減碳路徑</h2>
            <div class="card-sub">年度基線 ${d.baseline.total.toLocaleString()} tCO2e · 新增 ${d.baseline.newPostedTCO2e.toLocaleString()} tCO2e，出貨結轉不重複計入</div>
          </div>
          <div class="legend-row">
            <span class="legend-item"><span class="legend-swatch" style="background:#0f766e"></span>Scope 1</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#2563eb"></span>Scope 2</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#93c5fd"></span>Scope 3</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#d97706"></span>年度目標</span>
            <span class="legend-item"><span class="legend-swatch" style="background:#059669"></span>綠色 MRP 路徑</span>
          </div>
        </div>
        <div class="chart-box">
          ${renderMonthlyTrajectoryChart(d.monthlyTrajectory)}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">範疇排放結構與 CBAM 核心 SKU 減碳績效</h2>
            <div class="card-sub">Scope 3 佔 ${(100 * k.scope3 / k.liveTotalEmissions).toFixed(1)}% · 下方為年度產品情境</div>
          </div>
        </div>
        <div class="chart-box" style="margin-bottom:8px;">
          ${renderScopeDonutChart(k.scope1, k.scope2, k.scope3)}
        </div>
        <div>${skuRows}</div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2 class="card-title">AI 異常排碳監控與即時決策預警 (Real-Time Carbon Alerts)</h2>
          <div class="card-sub">模擬預警案例 · 機台能效偏移、供應商憑證缺口與採購價差</div>
        </div>
        <button class="btn btn-secondary btn-sm" id="dashGoMrpBtn">前往綠色 MRP 沙盒採納建議 →</button>
      </div>
      <div class="grid-3">${alertsHtml}</div>
    </div>
  `;

  document.getElementById('dashGoMrpBtn')?.addEventListener('click', () => switchView('mrp'));
}

// =========================================================================
// VIEW 2: DOUBLE-ENTRY CARBON LEDGER
// =========================================================================
function bindImport(container) {
  const file = container.querySelector('#erpFile');
  const status = container.querySelector('#erpStatus');
  const preview = container.querySelector('#erpPreview');
  const confirm = container.querySelector('#erpConfirm');
  let importId;
  file.onchange = async () => {
    importId = null;
    preview.replaceChildren();
    confirm.style.display = 'none';
    const input = file.files[0];
    if (!input) return;
    file.disabled = true;
    status.textContent = '正在驗證資料…';
    try {
      const result = await api('/api/erp/preview', { method: 'POST', body: input, headers: { 'Content-Type': 'application/octet-stream' } });
      importId = result.importId;
      const added = result.entries.reduce((sum, e) => sum + (e.docType === 'SO' ? 0 : e.carbonEntry.tCO2e), 0);
      status.textContent = `待確認 ${result.entries.length} 筆 · 組織排放增加 ${added.toFixed(2)} tCO2e（出貨只結轉）`;
      preview.innerHTML = `<table><thead><tr><th>日期</th><th>單號</th><th>對象</th><th>交易摘要</th><th>金額</th><th>碳當量</th></tr></thead>
        <tbody>${result.entries.map(e => `<tr><td>${e.date}</td><td>${e.erpDocNo}</td>
        <td>${escapeHtml(e.counterparty)}</td><td>${escapeHtml(e.summary)}</td>
        <td>${fmtNTD(e.financialEntry.amountNTD)}</td><td>${e.carbonEntry.tCO2e}</td></tr>`).join('')}</tbody></table>`;
      confirm.style.display = 'inline-flex';
    } catch (error) {
      status.textContent = error.message;
    } finally {
      file.disabled = false;
      file.value = '';
    }
  };
  confirm.onclick = async () => {
    if (!importId) return;
    confirm.disabled = file.disabled = true;
    try {
      const result = await api('/api/erp/confirm', { method: 'POST', body: JSON.stringify({ importId }) });
      importId = null;
      await refreshLedgerAndDashboard();
      renderLedger();
      showToast(`已匯入 ${result.count} 筆 ERP 單據`);
    } catch (error) {
      status.textContent = error.message;
      confirm.style.display = 'none';
    } finally {
      confirm.disabled = file.disabled = false;
    }
  };
}

function renderLedger() {
  const data = state.ledger;
  if (!data) return;
  const tb = data.trialBalance;
  const container = document.getElementById('view-ledger');

  const reversed = new Set(data.entries.map(e => e.reversalOf));
  const rowsHtml = data.entries
    .map((e) => {
      const typeBadge =
        e.docType === 'PO' ? 'blue' : e.docType === 'WO' ? 'amber' : 'indigo';
      return `
        <tr>
          <td>
            <div style="font-family:var(--font-mono);font-weight:700;font-size:11.5px;">${e.erpDocNo}</div>
            <div class="muted" style="font-size:10.5px;">${e.date} · ${e.id}</div>
          </td>
          <td>
            <span class="badge ${typeBadge}">${e.docType} ${e.docTypeLabel}</span>
            <div class="muted" style="font-size:10.5px;margin-top:2px;">${e.source}</div>
          </td>
          <td style="max-width:215px;">
            <div style="font-weight:700;font-size:11.8px;">${escapeHtml(e.counterparty)}</div>
            <div class="muted" style="font-size:11px;line-height:1.3;">${escapeHtml(e.summary)}</div>
            ${e.postedAt ? `<details><summary>過帳紀錄</summary>${e.scope} · ${new Date(e.postedAt).toLocaleString('zh-TW')}<br>${escapeHtml(e.factorSource || '未記錄係數來源')} · ${escapeHtml(e.factorVersion || '未記錄版本')}</details>` : ''}
          </td>
          <td>
            <div class="entry-pair">
              <span class="fin-dr">借 ${e.financialEntry.debitAcc}</span>
              <span class="fin-cr">貸 ${e.financialEntry.creditAcc}</span>
              <span class="muted num" style="padding-left:10px;font-size:11px;">${fmtNTD(e.financialEntry.amountNTD)}</span>
            </div>
          </td>
          <td>
            <div class="entry-pair">
              <span class="dr-line">Dr. ${e.carbonEntry.debitAcc}</span>
              <span class="cr-line">Cr. ${e.carbonEntry.creditAcc}</span>
            </div>
          </td>
          <td class="text-right num">
            <strong style="font-size:13px;color:#047857;">${e.carbonEntry.tCO2e < 0.01 ? e.carbonEntry.tCO2e : Number(e.carbonEntry.tCO2e).toFixed(2)}</strong>
            <div class="muted" style="font-size:10.5px;">tCO2e</div>
          </td>
          <td class="text-center">
            <span class="badge emerald">${e.dqr}</span>
            <div class="muted">${escapeHtml(e.traceability.facility)}<br>${escapeHtml(e.traceability.batchId)}</div>
            ${e.reversalOf ? `沖銷 ${e.reversalOf}` : reversed.has(e.id) ? '已沖銷' :
              `<button type="button" class="btn btn-secondary btn-sm" data-reverse="${e.id}">沖銷</button>`}
          </td>
        </tr>
      `;
    })
    .join('');

  const trialRowsHtml = tb.accounts
    .map(
      (a) => `
      <div class="trial-row">
        <div>
          <strong style="font-size:11.5px;">${a.code}</strong>
          <span style="margin-left:4px;color:#334155;">${a.name.split(' ')[0]}</span>
        </div>
        <div class="num" style="display:flex;gap:10px;">
          <span style="color:#047857;">借 ${a.debit.toFixed(2)}</span>
          <span style="color:#1d4ed8;">貸 ${a.credit.toFixed(2)}</span>
        </div>
      </div>
    `
    )
    .join('');

  container.innerHTML = `
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-top">
          <span class="kpi-label">試算表借貸平衡稽核</span>
          <span class="badge emerald">IFRS S2 / ISO 稽核軌跡</span>
        </div>
        <div class="kpi-value" style="color:#047857;">${tb.balanced ? "✓ 平衡" : "失衡"} ${tb.carbonDiff.toFixed(2)}<span class="kpi-unit">tCO2e 差額</span></div>
        <div class="kpi-foot"><span>每筆 ERP 單據強制成對借貸過帳</span><span>${tb.entryCount} 筆分錄</span></div>
      </div>
      <div class="kpi-card blue">
        <div class="kpi-top"><span class="kpi-label">本期碳帳本借方合計 (Dr.)</span><span class="badge blue">碳資產/成本</span></div>
        <div class="kpi-value">${tb.totalCarbonDr.toFixed(2)}<span class="kpi-unit">tCO2e</span></div>
        <div class="kpi-foot"><span>Dr. 原料 / 在製 / 成品 / 銷貨碳成本</span></div>
      </div>
      <div class="kpi-card indigo">
        <div class="kpi-top"><span class="kpi-label">本期碳帳本貸方合計 (Cr.)</span><span class="badge indigo">碳負債/結轉</span></div>
        <div class="kpi-value">${tb.totalCarbonCr.toFixed(2)}<span class="kpi-unit">tCO2e</span></div>
        <div class="kpi-foot"><span>Cr. 供應鏈 / 電力 / 直接燃料碳負債</span></div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-top"><span class="kpi-label">同步對應財務傳票總額</span><span class="badge amber">財碳一體</span></div>
        <div class="kpi-value">${fmtWan(tb.totalFinDr)}<span class="kpi-unit">TWD</span></div>
        <div class="kpi-foot"><span>單一真相來源 (Single Source of Truth)</span></div>
      </div>
    </div>

    <details class="card upload-panel" id="auditPanel">
      <summary>財務試算、批次追蹤與稽核紀錄（${state.audit.revision} 筆）</summary>
      <h3>財務科目 · 新台幣</h3>
      ${tb.financialAccounts.map(a => `<div class="trial-row"><strong>${a.code} ${a.name}</strong>
        <span>借 ${fmtNTD(a.debit)}</span><span>貸 ${fmtNTD(a.credit)}</span></div>`).join('')}
      ${Object.entries({ bySku: 'SKU', byFacility: '廠區', byBatch: '批次', byScope: '範疇' }).map(([key, name]) => `
        <details><summary>依${name}彙總分錄淨額（含移轉）</summary>
        ${Object.entries(tb.traceability[key]).map(([label, n]) => `<p>${escapeHtml(label)} · ${n} tCO₂e</p>`).join('')}</details>`).join('')}
      <h3>最近 100 筆操作 · SHA-256 雜湊鏈</h3>
      ${state.audit.entries.map(e => `<p>${new Date(e.timestamp).toLocaleString('zh-TW')} · ${e.action} · ${escapeHtml(e.erpDocNo)}
        <code title="${e.hash}">${e.hash.slice(0, 16)}…</code> ${escapeHtml(e.details.reason || '')}</p>`).join('') || '尚無新增分錄'}
      <h3>係數版本與法規參考</h3>
      ${[...state.refs.factors, ...state.refs.regulations].map(r => `<p>${r.name || r.version} ·
        ${r.value !== undefined ? `${r.value} ${r.unit}` : r.effectiveFrom} · ${r.reviewStatus}
        ${r.sourceUrl ? `<a href="${r.sourceUrl}" target="_blank" rel="noreferrer">來源</a>` : ''}</p>`).join('')}
    </details>
    <details class="card upload-panel" id="erpPanel">
      <summary>批次匯入 ERP 單據 · CSV / Excel</summary>
      <p>請使用 UTF-8 CSV 或單張工作表 XLSX（最多 500 筆、1 MB）。日期欄使用文字 YYYY-MM-DD，數量為公噸，係數為 tCO2e/噸。整批確認後才會寫入。</p>
      <div class="upload-actions">
        <a href="/erp-template.csv" download class="btn btn-secondary btn-sm">下載 CSV 範本</a>
        <input aria-label="選擇 ERP 檔案" id="erpFile" type="file" accept=".csv,.xlsx">
      </div>
      <p role="status" id="erpStatus"></p>
      <div id="erpPreview" class="table-wrap"></div>
      <button class="btn btn-primary" id="erpConfirm" style="display:none">確認整批過帳</button>
    </details>
    <div class="grid-2 ledger-split">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">交易級雙式碳帳本分錄明細 (ERP ↔ Carbon Ledger Sync)</h2>
            <div class="card-sub">PO 收料、WO 工單、FO 燃料、SO 出貨 · <a href="/lab/">開啟年度批次與動態毛利</a></div>
          </div>
          <span class="badge emerald">即時同步中</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ERP 單號 / 日期</th>
                <th>單據類型</th>
                <th>往來對象與交易摘要</th>
                <th>連動財務分錄</th>
                <th>雙式碳分錄 (Dr. / Cr.)</th>
                <th class="text-right">碳當量</th>
                <th class="text-center">品質</th>
              </tr>
            </thead>
            <tbody>${rowsHtml}</tbody>
          </table>
        </div>
      </div>

      <div style="display:flex;flex-direction:column;gap:12px;">
        <div class="card" style="border-color:var(--emerald-border);background:linear-gradient(180deg,#f5fef9 0%,#ffffff 100%);">
          <div class="card-header" style="margin-bottom:8px;">
            <div>
              <h2 class="card-title">+ 即時新增 ERP 模擬單據並過帳</h2>
              <div class="card-sub">${data.persistent ? "SQLite 本機保存，重啟後保留分錄" : "演示模式，重啟後清除分錄"}</div>
            </div>
          </div>
          <form id="newLedgerForm" class="form-grid">
            <div class="form-group">
              <label class="form-label">ERP 單據類型</label>
              <select class="form-select" id="fDocType">
                <option value="PO">PO 採購收料 (原料碳資產 / 供應鏈碳負債)</option>
                <option value="WO">WO 工單耗電 (在製碳資產 / 電力碳負債)</option>
                <option value="SO">SO 銷貨出貨 (銷貨碳成本 / 成品碳資產)</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">對應產品 SKU</label>
              <select class="form-select" id="fSku">
                <option value="SKU-BOLT-M12">SKU-BOLT-M12 (M12 不鏽鋼螺栓)</option>
                <option value="SKU-FLANGE-AL6061">SKU-FLANGE-AL6061 (6061 鋁法蘭)</option>
                <option value="SKU-NUT-S45C">SKU-NUT-S45C (S45C 碳鋼螺帽)</option>
              </select>
            </div>
            <div class="form-group">
              <label class="form-label">數量 (公噸)</label>
              <input class="form-input" id="fQty" type="number" min="0.01" step="any" value="25" required />
            </div>
            <div class="form-group">
              <label class="form-label">實測係數 (tCO2e/噸)</label>
              <input class="form-input" id="fEf" type="number" min="0.0001" step="any" value="1.58" required />
            </div>
            <div class="form-group full">
              <label class="form-label" for="fBatchId">批次（留空沿用單號）</label>
              <input class="form-input" id="fBatchId" maxlength="100" />
              <label class="form-label" for="fFacility">廠區</label>
              <input class="form-input" id="fFacility" maxlength="100" required value="示範廠" />
              <label class="form-label" for="fFactorSource">係數來源</label>
              <input class="form-input" id="fFactorSource" maxlength="240" required value="手動輸入，待覆核" />
              <label class="form-label" for="fFactorVersion">係數版本</label>
              <input class="form-input" id="fFactorVersion" maxlength="80" required value="manual-v1" />
              <label class="form-label" for="fDocNo">ERP 單號（留空自動編號）</label>
              <input class="form-input" id="fDocNo" maxlength="60" placeholder="英數、底線或連字號，重複單號會擋下" />
            </div>
            <div class="form-group full">
              <label class="form-label">對象 / 備註摘要</label>
              <input class="form-input" id="fCounterparty" maxlength="120" type="text" value="豐興鋼鐵 EAF 低碳盤元批號 FH-2612Z" required />
            </div>
            <div class="form-group full">
              <button class="btn btn-primary btn-block" type="submit" id="btnPostLedger">
                ✓ 執行財碳雙式過帳並驗算平衡
              </button>
            </div>
          </form>
        </div>

        <div class="card">
          <div class="card-header" style="margin-bottom:6px;">
            <h2 class="card-title">碳會計科目即時試算表 (Trial Balance)</h2>
            <span class="badge emerald">Dr = Cr</span>
          </div>
          <div>${trialRowsHtml}</div>
          <div style="margin-top:8px;padding-top:8px;border-top:1.5px solid #cbd5e1;display:flex;justify-content:space-between;font-weight:800;font-size:12px;">
            <span>試算合計 (tCO2e)</span>
            <span class="num" style="color:#047857;">借 ${tb.totalCarbonDr.toFixed(2)} = 貸 ${tb.totalCarbonCr.toFixed(2)}</span>
          </div>
        </div>
      </div>
    </div>
  `;

  bindImport(container);
  for (const button of container.querySelectorAll('[data-reverse]')) {
    button.onclick = async () => {
      const id = button.dataset.reverse;
      const reason = prompt(`請輸入 ${id} 的沖銷原因。確認後會新增反向分錄並保留原始資料。`)?.trim();
      if (!reason) return;
      button.disabled = true;
      try {
        await api(`/api/ledger/entries/${id}/reverse`, {
          method: 'POST', body: JSON.stringify({ reason, idempotencyKey: crypto.randomUUID() })
        });
        await refreshLedgerAndDashboard();
        renderLedger();
        showToast(`已沖銷 ${id}`);
      } catch (error) {
        button.disabled = false;
        showToast(error.message);
      }
    };
  }

  // Auto-suggest EF when docType or SKU changes
  const fDocType = document.getElementById('fDocType');
  const fSku = document.getElementById('fSku');
  const fEf = document.getElementById('fEf');
  const fCp = document.getElementById('fCounterparty');
  const updatePreset = () => {
    const dt = fDocType.value;
    const sku = fSku.value;
    if (dt === 'PO') {
      fEf.value = sku === 'SKU-FLANGE-AL6061' ? '2.92' : sku === 'SKU-NUT-S45C' ? '1.12' : '1.16';
      fCp.value = sku === 'SKU-FLANGE-AL6061' ? '歐規 65% 再生鋁圓棒供應商' : '豐興鋼鐵 EAF 低碳盤元批號 FH-2612Z';
    } else if (dt === 'WO') {
      fEf.value = sku === 'SKU-FLANGE-AL6061' ? '0.49' : '0.19';
      fCp.value = '岡山二廠智慧產線 (含 40% T-REC 綠電)';
    } else {
      fEf.value = sku === 'SKU-FLANGE-AL6061' ? '3.85' : sku === 'SKU-NUT-S45C' ? '1.48' : '1.58';
      fCp.value = 'Bosch Rexroth AG (德國漢堡港 CBAM 出貨)';
    }
  };
  fDocType?.addEventListener('change', updatePreset);
  fSku?.addEventListener('change', updatePreset);

  document.getElementById('newLedgerForm')?.addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const docType = fDocType.value;
    const sku = fSku.value;
    const quantity = Number(document.getElementById('fQty').value);
    const unitEmission = Number(fEf.value);
    const counterparty = fCp.value.trim();
    const amountNTD = Math.round(quantity * (sku === 'SKU-FLANGE-AL6061' ? 145000 : 52000));

    const erpDocNo = document.getElementById('fDocNo').value.trim() || undefined;
    const btn = document.getElementById('btnPostLedger');
    if (btn.disabled) return;
    btn.disabled = true;
    try {
      const resp = await api('/api/ledger/entries', {
        method: 'POST',
        body: JSON.stringify({ docType, sku, quantity, unitEmission, counterparty, amountNTD, erpDocNo,
          batchId: document.getElementById('fBatchId').value.trim() || undefined,
          facility: document.getElementById('fFacility').value,
          factorSource: document.getElementById('fFactorSource').value,
          factorVersion: document.getElementById('fFactorVersion').value,
          idempotencyKey: crypto.randomUUID() })
      });
      await refreshLedgerAndDashboard();
      renderLedger();
      showToast(`✓ 已過帳 ${resp.entry.erpDocNo}（${resp.entry.carbonEntry.tCO2e} tCO2e）`);
    } catch (error) {
      showToast(error.message);
    } finally {
      btn.disabled = false;
    }
  });
}

// =========================================================================
// VIEW 3: MULTI-LEVEL BOM PCF & CARBON-ADJUSTED MARGIN
// =========================================================================
function renderBom() {
  const bom = state.bom;
  if (!bom) return;
  const container = document.getElementById('view-bom');
  const activeSku = bom.items.find((i) => i.sku === state.selectedSku) || bom.items[0];
  const scKey = state.bomScenario;
  const sc = activeSku.scenarios[scKey];
  const defSc = activeSku.scenarios.default;
  const savingVsDefaultNTD = defSc.annualCbamNTD - sc.annualCbamNTD;
  const scLabel =
    scKey === 'default'
      ? '歐盟預設值 (EU Default)'
      : scKey === 'actual'
        ? '實測 BOM 數據 (Actual)'
        : '綠色 MRP 最佳化 (Green-MRP)';

  const skuTabsHtml = bom.items
    .map((s) => {
      const isAct = s.sku === activeSku.sku;
      return `
        <button class="sku-tab ${isAct ? 'active' : ''}" data-sku="${s.sku}">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="sku-tab-code">${s.sku}</span>
            <span class="badge ${isAct ? 'emerald' : 'slate'}">${s.cnCode}</span>
          </div>
          <div class="sku-tab-name">${s.name}</div>
          <div class="sku-tab-meta">
            <span>EU 年銷 <strong>${s.euAnnualTons.toLocaleString()} 噸</strong></span>
            <span>單價 ${fmtNTD(s.unitPriceNTD)}/t</span>
          </div>
          <div style="margin-top:5px;font-size:11px;color:#047857;font-weight:700;">
            PCF: ${s.pcf.default} → ${s.pcf.actual} → ${s.pcf.optimized} tCO2e/t
          </div>
        </button>
      `;
    })
    .join('');

  const bomRowsHtml = activeSku.bomTree
    .map((node, idx) => {
      const val =
        scKey === 'default'
          ? node.defaultEmission
          : scKey === 'actual'
            ? node.actualEmission
            : node.optimizedEmission;
      const sharePct = ((val / sc.pcf) * 100).toFixed(1);
      const diffPct = (((val - node.defaultEmission) / node.defaultEmission) * 100).toFixed(1);
      const shortDqr = node.dqr.split(' ')[0] + ' ' + (node.dqr.split(' ')[1] || '');
      return `
        <tr>
          <td>
            <div style="display:flex;align-items:flex-start;">
              <span class="bom-level-pill" style="margin-top:2px;">${node.level}</span>
              <div>
                <div style="font-weight:700;font-size:12px;">${node.name}</div>
                <div class="muted" style="font-size:10.5px;">${node.supplier} · ${node.scope}</div>
                <div style="font-size:10.5px;color:#047857;margin-top:1px;">✦ ${node.optNote} ${scKey !== 'default' ? `(${diffPct}%)` : ''}</div>
              </div>
            </div>
          </td>
          <td class="text-center"><span class="badge slate">${shortDqr}</span></td>
          <td class="text-right num muted">${node.defaultEmission.toFixed(2)}</td>
          <td class="text-right num" style="color:#2563eb;font-weight:600;">${node.actualEmission.toFixed(2)}</td>
          <td class="text-right num" style="color:#047857;font-weight:800;">${node.optimizedEmission.toFixed(2)}</td>
          <td style="width:108px;">
            <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:2px;">
              <strong>${val.toFixed(2)} t</strong>
              <span class="muted">${sharePct}%</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill ${idx === 0 ? 'blue' : ''}" style="width:${sharePct}%"></div>
            </div>
          </td>
        </tr>
      `;
    })
    .join('');

  const marginCompareHtml = bom.items
    .map((s) => {
      const dM = s.scenarios.default.adjMarginPct;
      const aM = s.scenarios.actual.adjMarginPct;
      const oM = s.scenarios.optimized.adjMarginPct;
      const tM = s.scenarios.default.tradMarginPct;
      return `
        <div class="mini-sku-row">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong style="font-size:12px;">${s.sku}</strong>
            <span class="badge emerald">最佳化修復 +${(oM - dM).toFixed(1)}%p</span>
          </div>
          <div style="display:flex;justify-content:space-between;font-size:11.2px;color:#475569;margin-top:3px;">
            <span>傳統毛利 ${tM}%</span>
            <span style="color:#dc2626;">預設碳後 ${dM}%</span>
            <span style="color:#2563eb;">實測 ${aM}%</span>
            <span style="color:#047857;font-weight:800;">最佳化 ${oM}%</span>
          </div>
        </div>
      `;
    })
    .join('');

  container.innerHTML = `
    <div class="sku-selector-grid">${skuTabsHtml}</div>

    <div class="card" style="padding:10px 15px;margin-bottom:13px;display:flex;align-items:center;justify-content:space-between;gap:12px;">
      <div style="display:flex;align-items:center;gap:10px;">
        <span style="font-weight:800;font-size:12.5px;">碳足跡評估情境切換：</span>
        <div class="segmented" id="bomScenarioToggle">
          <button class="seg-btn ${scKey === 'default' ? 'active' : ''}" data-sc="default">歐盟預設值 (EU Default)</button>
          <button class="seg-btn ${scKey === 'actual' ? 'active' : ''}" data-sc="actual">實測 BOM 數據 (Actual)</button>
          <button class="seg-btn ${scKey === 'optimized' ? 'active' : ''}" data-sc="optimized">綠色 MRP 最佳化 (Green-MRP)</button>
        </div>
      </div>
      <div style="font-size:12px;color:#475569;">
        EU ETS 基準：<strong>€${bom.etsPrice}/t × ${bom.fxRate.toFixed(1)} = ${fmtNTD(bom.carbonPriceNTD)}/tCO2e</strong>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-top"><span class="kpi-label">單位產品碳足跡 (PCF)</span><span class="badge emerald">${scLabel.split(' ')[0]}</span></div>
        <div class="kpi-value">${sc.pcf.toFixed(2)}<span class="kpi-unit">tCO2e / 噸</span></div>
        <div class="kpi-foot"><span>歐盟預設基準 ${defSc.pcf.toFixed(2)} t/t</span><span style="color:#047857;font-weight:700;">${scKey === 'default' ? '基準情境' : `-${(((defSc.pcf - sc.pcf) / defSc.pcf) * 100).toFixed(1)}%`}</span></div>
      </div>
      <div class="kpi-card rose">
        <div class="kpi-top"><span class="kpi-label">單噸 EU CBAM 碳成本</span><span class="badge rose">${activeSku.cnCode}</span></div>
        <div class="kpi-value">${fmtNTD(sc.cbamCostPerTonNTD)}<span class="kpi-unit">/ 噸</span></div>
        <div class="kpi-foot"><span>預設值單噸碳稅 ${fmtNTD(defSc.cbamCostPerTonNTD)}</span><span>售價 ${fmtNTD(activeSku.unitPriceNTD)}</span></div>
      </div>
      <div class="kpi-card blue">
        <div class="kpi-top"><span class="kpi-label">碳調整後真實毛利率</span><span class="badge blue">傳統 ${sc.tradMarginPct}%</span></div>
        <div class="kpi-value">${sc.adjMarginPct}%<span class="kpi-unit">(${scKey === 'default' ? `-${sc.marginDropPct}%p` : `+${(sc.adjMarginPct - defSc.adjMarginPct).toFixed(1)}%p vs 預設`})</span></div>
        <div class="kpi-foot"><span>含製造成本與 CBAM 憑證扣減</span></div>
      </div>
      <div class="kpi-card amber">
        <div class="kpi-top"><span class="kpi-label">本 SKU 年度 CBAM 成本節省</span><span class="badge emerald">${activeSku.euAnnualTons} 噸/年</span></div>
        <div class="kpi-value">${fmtWan(savingVsDefaultNTD)}<span class="kpi-unit">/年</span></div>
        <div class="kpi-foot"><span>年度隱含排放 ${sc.annualEmissions.toLocaleString()} tCO2e</span></div>
      </div>
    </div>

    <div class="grid-2" style="grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">多階 BOM 樹狀碳結構捲算 — ${activeSku.name} (${activeSku.sku})</h2>
            <div class="card-sub">由 L1 前驅物原料至 L4 港前物流逐階加總，與上方 PCF 數值 100% 精確勾稽</div>
          </div>
          <span class="badge emerald">ISO 14067 遞迴捲算</span>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>BOM 階層、投入項目與減碳工程對策</th>
                <th class="text-center">品質</th>
                <th class="text-right">預設值</th>
                <th class="text-right">實測 BOM</th>
                <th class="text-right">最佳化</th>
                <th>當前情境佔比</th>
              </tr>
            </thead>
            <tbody>
              ${bomRowsHtml}
              <tr style="background:#f0fdf7;font-weight:800;">
                <td colspan="2">合計單位產品碳足跡 (PCF, tCO2e/噸) · 三 SKU 總減排 ${bom.totals.savingOptVsDefaultTCO2e.toLocaleString()} t/年</td>
                <td class="text-right num">${activeSku.pcf.default.toFixed(2)}</td>
                <td class="text-right num" style="color:#2563eb;">${activeSku.pcf.actual.toFixed(2)}</td>
                <td class="text-right num" style="color:#047857;">${activeSku.pcf.optimized.toFixed(2)}</td>
                <td><strong style="color:#047857;">${sc.pcf.toFixed(2)} t (100%)</strong></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">三大 EU CBAM SKU 碳強度與毛利保護對比</h2>
            <div class="card-sub">紅：歐盟預設 ｜ 藍：實測 BOM ｜ 綠：綠色 MRP 最佳化</div>
          </div>
        </div>
        <div class="chart-box" style="margin-bottom:8px;">
          ${renderBomComparisonChart(bom.items)}
        </div>
        <div>${marginCompareHtml}</div>
      </div>
    </div>
  `;

  container.querySelectorAll('.sku-tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.selectedSku = btn.dataset.sku;
      renderBom();
    });
  });

  container.querySelectorAll('#bomScenarioToggle .seg-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.bomScenario = btn.dataset.sc;
      renderBom();
    });
  });
}

// =========================================================================
// VIEW 4: AI MULTI-AGENT DOCUMENT & FACTOR COPILOT
// =========================================================================
function renderCopilot() {
  const container = document.getElementById('view-copilot');
  const samples = state.copilotSamples;
  const activeSample = samples.find((s) => s.id === state.selectedSampleId) || samples[0];
  const res = state.copilotResult;
  const posted = res && state.ledger.entries.find(e => e.erpDocNo === res.erpDocNo);

  const sampleButtons = samples
    .map(
      (s) => `
      <button class="sku-tab ${!state.copilotCustomMode && s.id === state.selectedSampleId ? 'active' : ''}" data-sample="${s.id}" style="padding:9px 11px;overflow:hidden;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">
          <span class="badge emerald">${s.badge}</span>
          <span class="muted" style="font-size:10.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${s.id}</span>
        </div>
        <div style="font-weight:800;font-size:12.5px;margin-top:4px;color:#0f172a;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${s.title}</div>
      </button>
    `
    )
    .join('');

  const stepsHtml = res
    ? res.steps
        .map(
          (st) => `
        <div class="agent-step">
          <div class="agent-step-head">
            <span class="agent-step-name">✓ ${st.agent}</span>
            <span class="agent-step-time">${st.durationMs ? `範例 ${st.durationMs} ms` : '規則試算'}</span>
          </div>
          <p class="agent-step-text">${st.output}</p>
        </div>
      `
        )
        .join('')
    : '<div class="muted">點擊左側「啟動多代理人 AI 解析」即可觀看 4-Agent 推理軌跡。</div>';

  container.innerHTML = `
    <div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr)) auto;gap:10px;margin-bottom:13px;align-items:stretch;">
      ${sampleButtons}
      <button class="sku-tab ${state.copilotCustomMode ? 'active' : ''}" id="btnCustomDocMode" style="min-width:130px;text-align:center;display:flex;flex-direction:column;justify-content:center;align-items:center;">
        <span style="font-size:16px;color:#059669;">＋</span>
        <span style="font-weight:800;font-size:12.5px;margin-top:2px;">圖片辨識／貼上憑證</span>
        <span class="muted" style="font-size:10.5px;">Windows 本機 OCR</span>
      </button>
    </div>

    <div class="grid-2 copilot-split">
      <div class="card" style="display:flex;flex-direction:column;gap:10px;">
        <div class="card-header" style="margin-bottom:2px;">
          <div>
            <h2 class="card-title">企業憑證文字</h2>
            <div class="card-sub">${state.copilotCustomMode ? '可自由輸入電費度數 (kWh)、鋼材公噸數或柴油公升數' : `檔案：${activeSample?.filename || ''} · 供應商：${activeSample?.vendor || ''}`}</div>
          </div>
          <span class="badge blue">${state.copilotCustomMode ? '單筆活動量' : '模擬範例'}</span>
        </div>

        ${state.copilotCustomMode ? `
        <div class="upload-actions">
          <select id="ocrLang" aria-label="辨識語言"><option value="zh">繁體中文</option><option value="en" ${state.ocrLang === "en" ? "selected" : ""}>English</option></select>
          <input id="ocrFile" type="file" accept="image/png,image/jpeg" aria-label="選擇憑證圖片">
        </div>
        <div id="ocrStatus" role="status" class="muted">PNG / JPG 上限 5 MB。請核對原圖並修正文字，只保留一個活動量。</div>
        ${state.voucherURL ? `<img alt="待核對的憑證" class="voucher-image" src="${state.voucherURL}">` : ''}` : ''}
        ${state.copilotCustomMode ? `<label class="form-label">核對後金額（NT$，留空依示範單價估算）
          <input id="voucherAmount" class="form-input" type="number" min="1" step="1" placeholder="請對照原始憑證輸入" value="${state.voucherAmount}">
        </label>` : ''}
        <textarea id="copilotTextarea" class="form-textarea" rows="13" maxlength="10000" ${state.copilotCustomMode ? '' : 'readonly'}></textarea>

        <div style="display:flex;gap:8px;">
          <button class="btn btn-primary" style="flex:1;" id="btnRunCopilot">
            解析憑證與匹配係數
          </button>
        </div>

        <div style="background:#f8fafc;border:1px solid var(--border);border-radius:9px;padding:10px 12px;font-size:11.5px;color:#475569;">
          <strong style="color:#0f172a;">個案效益假設：</strong>
          傳統人工辨識紙本電費單、英文 MTC 材質證明與查找排放係數平均需耗時 1,280 小時/年；透過本多代理人工作台自動化擷取與稽核，年盤查工時大幅縮減至 <strong>192 小時（-85.0%）</strong>，年省人力與查證成本 <strong>NT$186 萬</strong>。
        </div>
      </div>

      <div class="card">
        <div class="card-header" style="margin-bottom:9px;">
          <div>
            <h2 class="card-title">解析與覆核紀錄</h2>
            <div class="card-sub">${state.copilotCustomMode ? '依單位套用示範係數與單價，請核對後再過帳。' : '範例使用預設解析結果、信心分數與評等。'}</div>
          </div>
          ${res?.confidence ? `<span class="badge emerald">範例信心分數 ${res.confidence}% · DQR ${res.dqrScore}</span>` : ''}
        </div>

        ${
          res
            ? `
          <div class="kpi-grid" style="margin-bottom:10px;gap:9px;">
            <div class="kpi-card" style="padding:9px 11px;">
              <div class="kpi-label" style="font-size:11px;">擷取活動數據</div>
              <div class="kpi-value" style="font-size:17px;">${Number(res.activityValue).toLocaleString()}<span class="kpi-unit">${res.activityUnit}</span></div>
            </div>
            <div class="kpi-card blue" style="padding:9px 11px;">
              <div class="kpi-label" style="font-size:11px;">匹配排放係數</div>
              <div class="kpi-value" style="font-size:17px;">${res.emissionFactor}<span class="kpi-unit">${res.factorUnit}</span></div>
              <div class="muted">${escapeHtml(res.factorVersion)} · ${escapeHtml(res.reviewStatus || '待覆核')}
              ${res.factorValidTo ? `（適用至 ${res.factorValidTo}）` : ''}</div>
            </div>
            <div class="kpi-card indigo" style="padding:9px 11px;">
              <div class="kpi-label" style="font-size:11px;">精算溫室氣體排放</div>
              <div class="kpi-value" style="font-size:17px;color:#047857;">${res.calculatedTCO2e}<span class="kpi-unit">tCO2e</span></div>
            </div>
            <div class="kpi-card amber" style="padding:9px 11px;">
              <div class="kpi-label" style="font-size:11px;">數據品質評等</div>
              <div class="kpi-value" style="font-size:17px;">${res.dqrScore ? `DQR ${res.dqrScore} · ${res.dqrGrade.split(' ')[0]}` : posted ? '已人工覆核' : '待人工覆核'}</div>
            </div>
          </div>

          <div class="agent-steps">${stepsHtml}</div>

          <div class="draft-box">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;">
              <div>
                <div style="font-size:11.5px;font-weight:800;color:#065f46;margin-bottom:3px;">
                  雙式碳帳本分錄${posted ? "紀錄" : "草案"}（${res.scope} · ${res.erpDocNo}）
                </div>
                <div style="font-size:12px;">
                  <span class="dr-line">Dr. ${res.debitCarbonAcc} ${res.calculatedTCO2e} tCO2e</span>
                  <span style="margin:0 8px;color:#94a3b8;">|</span>
                  <span class="cr-line" style="padding-left:0;">Cr. ${res.creditCarbonAcc} ${res.calculatedTCO2e} tCO2e</span>
                </div>
                <div class="muted" style="font-size:11px;margin-top:2px;">
                  連動財務：借 ${res.debitFinAcc} / 貸 ${res.creditFinAcc}（${fmtNTD(res.amountNTD)}）
                </div>
              </div>
              <button class="btn btn-primary" id="btnApproveCopilot" ${posted ? 'disabled' : ''}>
                ${posted ? `已過帳 ${posted.id}` : '✓ 一鍵核准過帳至碳帳本'}
              </button>
            </div>
          </div>
        `
            : '<p class="muted">請確認左側文字，按「解析憑證與匹配係數」產生草稿。</p>'
        }
      </div>
    </div>
  `;

  const textarea = document.getElementById('copilotTextarea');
  textarea.value = state.copilotCustomMode ? state.customText : activeSample.rawText;
  const upload = container.querySelector('#ocrFile');
  if (upload) upload.onchange = async () => {
    const file = upload.files[0];
    if (!file) return;
    const version = ++state.analysisVersion;
    const lang = container.querySelector('#ocrLang').value;
    state.ocrLang = lang;
    state.voucherAmount = '';
    if (state.voucherURL) URL.revokeObjectURL(state.voucherURL);
    state.voucherURL = URL.createObjectURL(file);
    state.customText = '';
    state.copilotResult = null;
    renderCopilot();
    const message = container.querySelector('#ocrStatus');
    const field = container.querySelector('#copilotTextarea');
    const run = container.querySelector('#btnRunCopilot');
    field.disabled = run.disabled = container.querySelector('#voucherAmount').disabled = true;
    message.textContent = '本機辨識中…';
    try {
      const result = await api(`/api/copilot/ocr?lang=${lang}`, {
        method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: file
      });
      if (version !== state.analysisVersion) return;
      state.customText = result.text;
      renderCopilot();
    } catch (error) {
      message.textContent = error.message;
      if (message.isConnected) container.querySelector("#voucherAmount").disabled = false;
    } finally {
      field.disabled = run.disabled = false;
    }
  };
  const amount = container.querySelector('#voucherAmount');
  if (amount) amount.oninput = () => {
    state.voucherAmount = amount.value;
    state.analysisVersion++;
    if (state.copilotResult) {
      state.copilotResult = null;
      renderCopilot();
      container.querySelector('#voucherAmount').focus();
    }
  };
  textarea.addEventListener('input', () => {
    state.customText = textarea.value;
    state.analysisVersion++;
    if (state.copilotResult) {
      state.copilotResult = null;
      renderCopilot();
      const next = document.getElementById('copilotTextarea');
      next.focus();
      next.setSelectionRange(textarea.selectionStart, textarea.selectionEnd);
    }
  });

  async function analyze() {
    const version = ++state.analysisVersion;
    const payload = state.copilotCustomMode ? {
      customText: state.customText, viaOCR: Boolean(state.voucherURL),
      verifiedAmount: state.voucherAmount ? Number(state.voucherAmount) : undefined
    } : { sampleId: state.selectedSampleId };
    state.copilotResult = null;
    renderCopilot();
    try {
      const result = await api('/api/copilot/analyze', { method: 'POST', body: JSON.stringify(payload) });
      if (version !== state.analysisVersion) return;
      state.copilotResult = result;
      renderCopilot();
    } catch (error) {
      if (version === state.analysisVersion) showToast(error.message);
    }
  }

  container.querySelectorAll('[data-sample]').forEach(btn => {
    btn.addEventListener('click', () => {
      state.copilotCustomMode = false;
      state.selectedSampleId = btn.dataset.sample;
      analyze();
    });
  });
  document.getElementById('btnCustomDocMode').addEventListener('click', () => {
    state.analysisVersion++;
    state.copilotCustomMode = true;
    state.copilotResult = null;
    renderCopilot();
  });
  document.getElementById('btnRunCopilot').addEventListener('click', analyze);
  document.getElementById('btnApproveCopilot')?.addEventListener('click', async event => {
    if (!res || posted || res !== state.copilotResult) return;
    event.currentTarget.disabled = true;
    try {
      const result = await api('/api/copilot/approve', {
        method: 'POST', body: JSON.stringify({ draftId: res.draftId })
      });
      await refreshLedgerAndDashboard();
      renderCopilot();
      showToast(`✓ 已核准 ${result.entry.id}（${result.entry.carbonEntry.tCO2e} tCO2e）`);
    } catch (error) {
      if (res === state.copilotResult) state.copilotResult = null;
      renderCopilot();
      showToast(error.message);
    }
  });
}

// =========================================================================
// VIEW 5: GREEN-MRP MULTI-OBJECTIVE OPTIMIZATION & CBAM SANDBOX
// =========================================================================
function renderMrp() {
  const m = state.mrpResult;
  if (!m) return;
  const container = document.getElementById('view-mrp');
  const p = m.params;

  const supRows = m.suppliers
    .map(
      (s) => `
      <tr>
        <td style="padding:4.5px 7px;">
          <div style="font-weight:700;font-size:11.5px;line-height:1.25;">${s.supplier}</div>
          <div class="muted" style="font-size:10.3px;">${s.materialGroup} · ${s.dqr}</div>
        </td>
        <td style="width:118px;padding:4.5px 7px;">
          <div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:2px;">
            <strong>${s.sharePct}%</strong>
            <span class="muted">${s.tons.toLocaleString()} t</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill ${s.efTCO2e > 1.9 ? 'amber' : ''}" style="width:${s.sharePct}%"></div>
          </div>
        </td>
        <td class="text-right num" style="padding:4.5px 7px;font-size:11.5px;">${fmtNTD(s.unitCostNTD)}</td>
        <td class="text-right num" style="padding:4.5px 7px;font-size:11.5px;font-weight:700;color:${s.efTCO2e < 1.9 ? '#047857' : '#b45309'};">${s.efTCO2e.toFixed(2)}</td>
        <td class="text-center" style="padding:4.5px 7px;"><span class="badge ${s.tag.includes('高碳') ? 'rose' : s.tag.includes('傳統') ? 'slate' : 'emerald'}">${s.tag}</span></td>
      </tr>
    `
    )
    .join('');

  const skuPreviewRows = m.skuPreview
    .map(
      (sk) => `
      <tr>
        <td style="padding:4px 7px;font-size:11.2px;white-space:nowrap;"><strong>${sk.sku}</strong> <span class="muted">${sk.cnCode}</span></td>
        <td class="text-right num" style="padding:4px 7px;font-size:11.2px;">${sk.euAnnualTons.toLocaleString()}t</td>
        <td class="text-right num muted" style="padding:4px 7px;font-size:11.2px;">${sk.defaultPcf.toFixed(2)}</td>
        <td class="text-right num" style="padding:4px 7px;font-size:11.2px;color:#047857;font-weight:800;">${sk.optimizedPcf.toFixed(2)}</td>
        <td class="text-right num" style="padding:4px 7px;font-size:11.2px;">${sk.annualEmissions.toLocaleString()}</td>
        <td class="text-right num" style="padding:4px 7px;font-size:11.2px;font-weight:700;white-space:nowrap;">${fmtWan(sk.cbamNTD)}</td>
      </tr>
    `
    )
    .join('');

  const csvUrl = `/api/mrp/export-cbam?format=csv&carbonWeight=${p.carbonWeight}&etsPrice=${p.etsPrice}&greenPowerPct=${p.greenPowerPct}&fxRate=${p.fxRate}`;
  const jsonUrl = `/api/mrp/export-cbam?format=json&carbonWeight=${p.carbonWeight}&etsPrice=${p.etsPrice}&greenPowerPct=${p.greenPowerPct}&fxRate=${p.fxRate}`;

  container.innerHTML = `
    <details class="card upload-panel"><summary>採購試算係數與適用狀態</summary>
      <p>${m.modelDisclosure.description} ${m.modelDisclosure.assumptions.join('、')}</p>
      ${m.modelDisclosure.factorSources.map(f => `<p>${f.version} · ${f.value} ${f.unit} · ${f.reviewStatus}</p>`).join('')}
    </details>
    <div class="card" style="margin-bottom:10px;padding:10px 14px;">
      <div class="card-header" style="margin-bottom:8px;">
        <div>
          <h2 class="card-title">多目標決策參數控制台 (Real-Time Multi-Objective Green-MRP Solver)</h2>
          <div class="card-sub">年度 PCF × ETS 全額情境試算，僅供採購比較，無法直接申報。</div>
        </div>
        <div style="display:flex;gap:7px;">
          <a class="btn btn-primary btn-sm" href="${csvUrl}" download="SharpEdge_EU_CBAM_2026_Report.csv">↓ 匯出 EU CBAM CSV</a>
          <a class="btn btn-secondary btn-sm" href="${jsonUrl}" download="SharpEdge_EU_CBAM_2026_Report.json">↓ 匯出 CBAM JSON</a>
          <button class="btn btn-blue btn-sm" id="btnSwitchTwFee">台灣碳費三級試算 →</button>
        </div>
      </div>

      <div class="slider-panel">
        <div class="slider-box" style="padding:7px 11px;">
          <div class="slider-head" style="margin-bottom:3px;">
            <span class="form-label">減碳目標權重 (vs. 純採購成本)</span>
            <span class="slider-val" id="valCarbonWeight">${p.carbonWeight}%</span>
          </div>
          <input type="range" id="slCarbonWeight" min="0" max="100" step="5" value="${p.carbonWeight}"/>
          <div class="slider-ticks"><span>0% 純成本優先</span><span>50% 均衡</span><span>100% 極致減碳</span></div>
        </div>

        <div class="slider-box" style="padding:7px 11px;">
          <div class="slider-head" style="margin-bottom:3px;">
            <span class="form-label">歐盟 EU ETS 碳價情境</span>
            <span class="slider-val" id="valEtsPrice">€${p.etsPrice} / t</span>
          </div>
          <input type="range" id="slEtsPrice" min="60" max="150" step="5" value="${p.etsPrice}"/>
          <div class="slider-ticks"><span>€60 (低谷)</span><span>€85 (2026基準)</span><span>€150 (2030壓力)</span></div>
        </div>

        <div class="slider-box" style="padding:7px 11px;">
          <div class="slider-head" style="margin-bottom:3px;">
            <span class="form-label">廠區綠電滲透率 (T-REC)</span>
            <span class="slider-val" id="valGreenPower">${p.greenPowerPct}%</span>
          </div>
          <input type="range" id="slGreenPower" min="0" max="60" step="5" value="${p.greenPowerPct}"/>
          <div class="slider-ticks"><span>0% 市電</span><span>30% 中期</span><span>60% RE 標竿</span></div>
        </div>
      </div>
    </div>

    <div class="kpi-grid" style="margin-bottom:10px;">
      <div class="kpi-card" style="padding:10px 13px;">
        <div class="kpi-top"><span class="kpi-label">最佳化 EU 出口總隱含排放</span><span class="badge emerald">2,604 噸</span></div>
        <div class="kpi-value" style="font-size:21px;">${m.optimized.totalEmissions.toLocaleString()}<span class="kpi-unit">tCO2e</span></div>
        <div class="kpi-foot"><span>較 EU 預設 (10,663t) 減排</span><strong style="color:#047857;">-${m.savings.vsDefaultTCO2e.toLocaleString()} t</strong></div>
      </div>
      <div class="kpi-card blue" style="padding:10px 13px;">
        <div class="kpi-top"><span class="kpi-label">較 EU 預設值節省 CBAM 成本</span><span class="badge blue">ETS €${p.etsPrice}</span></div>
        <div class="kpi-value" style="font-size:21px;">${fmtWan(m.savings.cbamSavingVsDefaultNTD)}<span class="kpi-unit">/年</span></div>
        <div class="kpi-foot"><span>預設稅負 ${fmtWan(m.baseline.euDefaultCbamNTD)}</span><span>優化後 ${fmtWan(m.optimized.cbamCostNTD)}</span></div>
      </div>
      <div class="kpi-card indigo" style="padding:10px 13px;">
        <div class="kpi-top"><span class="kpi-label">含 CBAM 淨省落地成本</span><span class="badge emerald">採購+綠電+碳稅</span></div>
        <div class="kpi-value" style="font-size:21px;color:${m.savings.netLandedSavingVsActualNTD >= 0 ? '#047857' : '#b91c1c'};">${fmtWan(m.savings.netLandedSavingVsActualNTD)}<span class="kpi-unit">/年</span></div>
        <div class="kpi-foot"><span>低碳料綠電溢價 ${fmtWan(m.savings.materialPremiumNTD)}</span><span>${m.savings.netLandedSavingVsActualNTD >= 0 ? '足以抵銷溢價' : '溢價高於節省金額'}</span></div>
      </div>
      <div class="kpi-card amber" style="padding:10px 13px;">
        <div class="kpi-top"><span class="kpi-label">總採購與碳稅落地金額</span><span class="badge amber">決策目標函數</span></div>
        <div class="kpi-value" style="font-size:21px;">${(m.optimized.totalLandedCostNTD / 1e6).toFixed(1)}<span class="kpi-unit">百萬 TWD</span></div>
        <div class="kpi-foot"><span>單噸碳成本 ${fmtNTD(p.carbonUnitNTD)}</span><span>匯率 ${p.fxRate.toFixed(1)}</span></div>
      </div>
    </div>

    <div class="grid-2 equal" style="margin-bottom:0;">
      <div class="card" style="padding:10px 13px;">
        <div class="card-header" style="margin-bottom:6px;">
          <div>
            <h2 class="card-title">最佳化供應商採購配額與低碳料切換方案</h2>
            <div class="card-sub">中鋼高爐料 (BF-BOF) vs. 豐興電爐再生鋼 (EAF) 與再生鋁錠最佳配比</div>
          </div>
          <span class="badge emerald">離散方案比較</span>
        </div>
        <div class="table-wrap" style="margin-bottom:8px;">
          <table>
            <thead>
              <tr>
                <th>供應商與製程路徑</th>
                <th>建議配比 / 噸數</th>
                <th class="text-right">單價/噸</th>
                <th class="text-right">係數</th>
                <th class="text-center">定位</th>
              </tr>
            </thead>
            <tbody>${supRows}</tbody>
          </table>
        </div>
        <div style="font-size:11.5px;font-weight:800;margin-bottom:4px;color:#0f172a;">年度情境預覽（依產品基準減量比例分攤）</div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>SKU / CN Code</th>
                <th class="text-right">出口量</th>
                <th class="text-right">預設</th>
                <th class="text-right">優化</th>
                <th class="text-right">隱含排放</th>
                <th class="text-right">CBAM 估算</th>
              </tr>
            </thead>
            <tbody>${skuPreviewRows}</tbody>
          </table>
        </div>
      </div>

      <div class="card" style="padding:10px 13px;">
        <div class="card-header" style="margin-bottom:6px;">
          <div>
            <h2 class="card-title">多目標帕累托前緣 (Pareto Frontier: 成本 vs. 碳排)</h2>
            <div class="card-sub">固定碳價下比較 ${m.candidateCount} 組方案，藍線保留 ${m.paretoFrontier.length} 組非支配方案。</div>
          </div>
          <span class="badge blue">非支配權衡</span>
        </div>
        <div class="chart-box">
          ${renderParetoChart(m.paretoFrontier, m.optimized)}
        </div>
        <div style="margin-top:8px;background:#f8faf9;border:1px solid var(--border);border-radius:9px;padding:8px 11px;font-size:11.5px;color:#334155;line-height:1.45;">
          <strong style="color:#065f46;">此碳價下的最低落地成本</strong>
          減碳權重 ${m.lowestCost.weight}%、綠電 ${m.lowestCost.greenPowerPct}%，
          排放 ${m.lowestCost.totalEmissions.toLocaleString()} tCO2e，年成本 ${fmtWan(m.lowestCost.totalLandedCostNTD)}。
          <button class="btn btn-secondary btn-sm" id="applyLowestCost" ${m.lowestCost.totalLandedCostNTD === m.optimized.totalLandedCostNTD ? 'disabled' : ''}>
            ${m.lowestCost.totalLandedCostNTD === m.optimized.totalLandedCostNTD ? '已是最低成本' : `套用方案 · 年省 ${fmtWan(m.optimized.totalLandedCostNTD - m.lowestCost.totalLandedCostNTD)}`}
          </button>
        </div>
      </div>
    </div>
  `;

  let debounceTimer;
  const triggerMrpUpdate = () => {
    const cw = Number(document.getElementById('slCarbonWeight').value);
    const ets = Number(document.getElementById('slEtsPrice').value);
    const gp = Number(document.getElementById('slGreenPower').value);
    document.getElementById('valCarbonWeight').textContent = cw + '%';
    document.getElementById('valEtsPrice').textContent = `€${ets} / t`;
    document.getElementById('valGreenPower').textContent = gp + '%';
    state.mrpParams = { carbonWeight: cw, etsPrice: ets, greenPowerPct: gp };
    const params = state.mrpParams;
    container.querySelectorAll('a[download]').forEach(a => a.removeAttribute('href'));
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(async () => {
      try {
        const result = await api('/api/mrp/optimize', { method: 'POST', body: JSON.stringify(params) });
        if (params !== state.mrpParams) return;
        state.mrpResult = result;
        renderMrp();
      } catch (error) {
        if (params !== state.mrpParams) return;
        renderMrp();
        showToast(error.message);
      }
    }, 80);
  };
  document.getElementById('applyLowestCost').addEventListener('click', () => {
    document.getElementById('slCarbonWeight').value = m.lowestCost.weight;
    document.getElementById('slGreenPower').value = m.lowestCost.greenPowerPct;
    triggerMrpUpdate();
  });

  document.getElementById('slCarbonWeight')?.addEventListener('input', triggerMrpUpdate);
  document.getElementById('slEtsPrice')?.addEventListener('input', triggerMrpUpdate);
  document.getElementById('slGreenPower')?.addEventListener('input', triggerMrpUpdate);
  document.getElementById('btnSwitchTwFee')?.addEventListener('click', () => switchView('taiwan-fee'));
}

// =========================================================================
// VIEW 6: TAIWAN CARBON FEE 3-TIER COMPLIANCE MODULE
// =========================================================================
function renderTaiwanFee() {
  const f = state.twFeeResult;
  if (!f) return;
  const container = document.getElementById('view-taiwan-fee');
  const p = state.twFeeParams;

  const tierClasses = ['tier-general', 'tier-b', 'tier-a'];
  const tierColors = ['#dc2626', '#2563eb', '#059669'];
  const tierBadges = ['rose', 'blue', 'emerald'];

  const tierCardsHtml = f.tiers
    .map((t, idx) => {
      const saveVsGen = f.tiers[0].annualFeeNTD - t.annualFeeNTD;
      const savePct = f.tiers[0].annualFeeNTD > 0 ? ((saveVsGen / f.tiers[0].annualFeeNTD) * 100).toFixed(1) : '0.0';
      return `
        <div class="tier-card ${tierClasses[idx]}">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <strong style="font-size:14.5px;">${t.name}</strong>
            <span class="badge ${tierBadges[idx]}">${t.badge}</span>
          </div>
          <div class="muted" style="font-size:11.5px;margin-top:2px;">${t.code}</div>
          <div class="tier-rate" style="color:${tierColors[idx]};">NT$${t.rateNTD}<span style="font-size:12px;font-weight:600;color:#64748b;"> / tCO2e</span></div>
          <div style="border-top:1px solid #e2e8f0;margin:8px 0;padding-top:8px;">
            <div style="font-size:11px;color:#64748b;">法定應繳年度碳費（應計費 ${f.chargeableBase.toLocaleString()} t）</div>
            <div class="tier-fee">${fmtNTD(t.annualFeeNTD)} <span style="font-size:12px;font-weight:700;color:${tierColors[idx]};">(${(t.annualFeeNTD / 10000).toFixed(1)} 萬)</span></div>
            <div style="font-size:11px;color:#475569;">
              ${idx === 0 ? '無自主減量優惠折扣基準' : `較一般費率年省 <strong style="color:#047857;">${fmtWan(saveVsGen)} (-${savePct}%)</strong>`}
            </div>
          </div>
          <div style="font-size:11px;color:#64748b;line-height:1.4;">${t.requirement}</div>
        </div>
      `;
    })
    .join('');

  container.innerHTML = `
    <div class="card" style="margin-bottom:12px;padding:12px 15px;">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:10px;">
          <span style="font-weight:800;font-size:12.5px;">法規情境切換：</span>
          <div class="segmented" id="twFeeModeToggle">
            <button class="seg-btn ${p.mode === 'single' ? 'active' : ''}" data-mode="single">單廠基線 (銳鋒 6,100 t · 未達門檻)</button>
            <button class="seg-btn ${p.mode === 'group' ? 'active' : ''}" data-mode="group">集團擴張情境 (32,000 t · 達 2.5 萬噸門檻)</button>
          </div>
        </div>

        <div style="display:flex;align-items:center;gap:16px;">
          <div style="display:flex;align-items:center;gap:8px;${p.mode === 'single' ? 'opacity:0.45;pointer-events:none;' : ''}">
            <span class="form-label">集團 S1+S2 排放：</span>
            <input type="range" id="slGroupEmissions" min="25000" max="80000" step="1000" value="${p.emissionsTCO2e}" style="width:140px;"/>
            <strong class="num" id="valGroupEmissions" style="color:#047857;min-width:85px;">${Number(p.emissionsTCO2e).toLocaleString()} t</strong>
          </div>
          <label style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;cursor:pointer;">
            <input type="checkbox" id="chkHighLeakage" ${p.highCarbonLeakage ? 'checked' : ''}/>
            <span>高碳洩漏風險係數 (0.2 倍)</span>
          </label>
        </div>
      </div>
    </div>

    <div class="formula-banner">
      <div>
        <span class="badge emerald" style="margin-right:8px;">台灣《碳費收費辦法》試算公式</span>
        <span>${f.formulaText}</span>
      </div>
      <div style="white-space:nowrap;">
        起徵門檻：<strong>25,000 tCO2e</strong> ｜ 目前應計費基數：<strong>${f.chargeableBase.toLocaleString()} tCO2e</strong>
      </div>
    </div>

    <div class="kpi-grid cols-3" style="margin-bottom:13px;">
      ${tierCardsHtml}
    </div>

    <div class="grid-2" style="grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);">
      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">台灣碳費三級費率年度成本視覺化比較</h2>
            <div class="card-sub">提出自主減量計畫升級至優惠費率 A，最高可降低 83.3% 台灣碳費支出</div>
          </div>
          <span class="badge emerald">5 年累計最高省 ${fmtWan(f.savingGeneralToA * 5)}</span>
        </div>
        <div class="chart-box">
          ${renderTaiwanFeeChart(f.tiers)}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h2 class="card-title">台歐雙軌合規策略：台灣碳費 × EU CBAM 抵減矩陣</h2>
            <div class="card-sub">已繳納之台灣碳費可於 EU CBAM 申報時依法主張「境外已付碳價抵減」</div>
          </div>
        </div>
        <div class="table-wrap" style="margin-bottom:10px;">
          <table>
            <thead>
              <tr>
                <th>法規維度</th>
                <th>單廠基線 (6,100 t)</th>
                <th>集團情境 (${f.totalEmissions.toLocaleString()} t)</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>台灣碳費 (S1+S2)</strong></td>
                <td><span class="badge emerald">免繳 (&lt; 25,000 t)</span></td>
                <td>優惠 B: <strong>${fmtWan(f.tiers[1].annualFeeNTD)}</strong> / A: <strong>${fmtWan(f.tiers[2].annualFeeNTD)}</strong></td>
              </tr>
              <tr>
                <td><strong>EU CBAM (42% 歐盟出口)</strong></td>
                <td>直接納管，滿額等效省 <strong>NT$1,545.5 萬/年</strong></td>
                <td>台灣已繳碳費依出口比例可抵減 CBAM</td>
              </tr>
              <tr>
                <td><strong>估計可抵減 EU CBAM 額度</strong></td>
                <td class="muted">無台灣碳費可抵 (全額依 ETS 計價)</td>
                <td style="color:#047857;font-weight:700;">優惠 B 抵減 ${fmtNTD(f.cbamOffsetNote.deductibleCreditB)} / 年</td>
              </tr>
              <tr>
                <td><strong>CarbonLedger 系統對策</strong></td>
                <td>BOM 實測 PCF + Green-MRP 降本</td>
                <td>一鍵匯出自主減量計畫追蹤與查證佐證</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div style="background:#eff6ff;border:1px solid #bfdbfe;border-radius:9px;padding:9px 12px;font-size:11.5px;color:#1e3a8a;line-height:1.45;">
          <strong>法規精算洞見（環部氣字第 1139109435 號）：</strong>交叉臨界點 E − 25,000 = 0.2E 為 <strong>31,250 tCO2e</strong>；集團達 <strong>32,000 tCO2e</strong> 時，若屬高碳洩漏風險事業並核定自主減量計畫（K=0, 係數 0.2 → 6,400 t），優惠 B 僅 <strong>NT$64 萬</strong>、優惠 A 僅 <strong>NT$32 萬</strong>，更優於標準扣除 K 值（7,000 t → 70 萬 / 35 萬）！
        </div>
      </div>
    </div>
  `;

  container.querySelectorAll('#twFeeModeToggle .seg-btn').forEach((btn) => {
    btn.addEventListener('click', async () => {
      state.twFeeParams.mode = btn.dataset.mode;
      await refreshTaiwanFee();
      renderTaiwanFee();
    });
  });

  document.getElementById('slGroupEmissions')?.addEventListener('input', async (ev) => {
    state.twFeeParams.emissionsTCO2e = Number(ev.target.value);
    document.getElementById('valGroupEmissions').textContent = state.twFeeParams.emissionsTCO2e.toLocaleString() + ' t';
    await refreshTaiwanFee();
    renderTaiwanFee();
  });

  document.getElementById('chkHighLeakage')?.addEventListener('change', async (ev) => {
    state.twFeeParams.highCarbonLeakage = ev.target.checked;
    await refreshTaiwanFee();
    renderTaiwanFee();
  });
}

// =========================================================================
// NAVIGATION & BOOTSTRAP
// =========================================================================
function switchView(viewId) {
  state.activeView = viewId;
  document.querySelectorAll('.nav-item[data-view]').forEach((b) => {
    b.classList.toggle('active', b.dataset.view === viewId);
  });
  document.querySelectorAll('.view').forEach((v) => {
    v.classList.toggle('active', v.id === `view-${viewId}`);
  });
  const meta = VIEW_META[viewId];
  if (meta) {
    document.getElementById('pageTitle').textContent = meta.title;
    document.getElementById('pageSubtitle').textContent = meta.subtitle;
  }

  if (viewId === 'dashboard') renderDashboard();
  if (viewId === 'ledger') renderLedger();
  if (viewId === 'bom') renderBom();
  if (viewId === 'copilot') renderCopilot();
  if (viewId === 'mrp') renderMrp();
  if (viewId === 'taiwan-fee') renderTaiwanFee();
}

async function refreshLedgerAndDashboard() {
  const [dash, led, audit] = await Promise.all([api('/api/dashboard'), api('/api/ledger'), api('/api/audit')]);
  state.audit = audit;
  state.dashboard = dash;
  state.ledger = led;
  updateTopbarFromState();
}

async function refreshTaiwanFee() {
  state.twFeeResult = await api('/api/taiwan-fee/calculate', {
    method: 'POST',
    body: JSON.stringify(state.twFeeParams)
  });
}

async function init() {
  document.querySelectorAll('.nav-item[data-view]').forEach((btn) => {
    btn.addEventListener('click', () => switchView(btn.dataset.view));
  });

  const [audit, refs, dash, led, bom, samplesRes, copilotRes, mrpRes, twFeeRes] = await Promise.all([
    api('/api/audit'), api('/api/reference-data'),
    api('/api/dashboard'),
    api('/api/ledger'),
    api('/api/bom'),
    api('/api/copilot/samples'),
    api('/api/copilot/analyze', {
      method: 'POST',
      body: JSON.stringify({ sampleId: 'DOC-TPC-202612' })
    }),
    api('/api/mrp/optimize', {
      method: 'POST',
      body: JSON.stringify(state.mrpParams)
    }),
    api('/api/taiwan-fee/calculate', {
      method: 'POST',
      body: JSON.stringify(state.twFeeParams)
    })
  ]);

  state.dashboard = dash;
  state.ledger = led;
  state.audit = audit;
  state.refs = refs;
  state.bom = bom;
  state.copilotSamples = samplesRes.samples;
  state.copilotResult = copilotRes;
  state.mrpResult = mrpRes;
  state.twFeeResult = twFeeRes;

  updateTopbarFromState();
  switchView(location.hash === '#ledger' ? 'ledger' : 'dashboard');
}

window.addEventListener('pageshow', event => {
  if (event.persisted) location.reload();
});

init().catch((err) => {
  console.error('Initialization error:', err);
  showToast('系統初始化發生錯誤：' + err.message);
});
