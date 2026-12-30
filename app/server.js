// CarbonLedger AI-ERP — Node.js 22.13+
// Launch: node app/server.js  (http://localhost:3721)

const { createHash, randomUUID } = require('node:crypto');
const http = require('http');
const fs = require('fs');
const path = require('path');
const {
  COMPANY,
  BASELINE_2026,
  MONTHLY_TRAJECTORY,
  ALERTS,
  SKUS,
  CARBON_ACCOUNTS,
  FINANCIAL_ACCOUNTS,
  INITIAL_LEDGER_ENTRIES,
  COPILOT_SAMPLES
} = require('./data/seed');

const { EMISSION_FACTORS, REGULATORY_REFERENCES } = require('./data/reference-data');
const { openAudit, digest } = require('./audit');
const PORT = Number(process.env.PORT) || 3721;
const PUBLIC_DIR = path.join(__dirname, 'public');

const { DatabaseSync } = require('node:sqlite');
const { execFile } = require('node:child_process');
const dbPath = process.env.CARBON_DB || path.join(__dirname, 'runtime', 'carbonledger-v2.sqlite');
if (dbPath !== ':memory:') fs.mkdirSync(path.dirname(dbPath), { recursive: true });
const db = new DatabaseSync(dbPath);
db.exec(`CREATE TABLE IF NOT EXISTS posted_entries (
  seq INTEGER PRIMARY KEY, doc_no TEXT UNIQUE NOT NULL, payload TEXT NOT NULL
)`);
let audit;
db.exec('BEGIN IMMEDIATE');
try {
  audit = openAudit(db);
  db.exec('COMMIT');
} catch (error) {
  db.exec('ROLLBACK');
  db.close();
  throw error;
}
const insertEntry = db.prepare('INSERT INTO posted_entries VALUES (?, ?, ?)');
const ledgerEntries = db.prepare('SELECT payload FROM posted_entries ORDER BY seq DESC').all()
  .map(row => JSON.parse(row.payload)).concat(INITIAL_LEDGER_ENTRIES);
const drafts = new Map();
const imports = new Map();
let entrySeq = db.prepare('SELECT COALESCE(MAX(seq), 1207) + 1 AS next FROM posted_entries').get().next;

class RequestError extends Error {
  constructor(message, status = 400) {
    super(message);
    this.status = status;
  }
}

function positive(value, label) {
  if (typeof value !== 'number' || !Number.isFinite(value) || value <= 0 || value > Number.MAX_SAFE_INTEGER / 100) {
    throw new RequestError(`${label}必須是有效正數`);
  }
  return value;
}

function field(value, fallback, limit = 100) {
  if (value === undefined) return fallback;
  if (typeof value !== 'string' || !value.trim() || value.length > limit) throw new RequestError(`文字欄位請填寫 1 至 ${limit} 字`);
  return value.trim();
}

function trace(entry) {
  return entry.traceability || { sku: entry.sku, facility: '未指定', batchId: entry.erpDocNo };
}

function validateEntries(entries) {
  const seen = new Set(ledgerEntries.map(e => e.erpDocNo));
  for (const entry of entries) {
    if (seen.has(entry.erpDocNo)) throw new RequestError(`單號 ${entry.erpDocNo} 重複，未寫入任何資料。`, 409);
    seen.add(entry.erpDocNo);
    positive(entry.carbonEntry.tCO2e, '排放量（四捨五入至小數第二位）');
    positive(entry.financialEntry.amountNTD, '金額');
  }
}

function commitEntries(entries) {
  validateEntries(entries);
  const postedAt = new Date().toISOString();
  const posted = entries.map((e, i) => ({ ...e, origin: 'local', traceability: trace(e), id: `CL-2026-${entrySeq + i}`, postedAt }));
  db.exec('BEGIN IMMEDIATE');
  try {
    posted.forEach((entry, i) => {
      const row = { seq: entrySeq + i, doc_no: entry.erpDocNo, payload: JSON.stringify(entry) };
      insertEntry.run(row.seq, row.doc_no, row.payload);
      audit.append(row);
    });
    db.exec('COMMIT');
  } catch (err) {
    db.exec('ROLLBACK');
    throw new RequestError('資料庫寫入失敗，請確認僅啟動一個帳本服務。', 409);
  }
  entrySeq += posted.length;
  ledgerEntries.unshift(...posted.slice().reverse());
  return posted;
}

function postEntry(res, entry) {
  const [posted] = commitEntries([entry]);
  return sendJson(res, 201, { entry: posted, trialBalance: computeTrialBalance() });
}

function postOnce(res, route, body, build) {
  const key = field(body.idempotencyKey, randomUUID(), 128);
  if (key.length < 8) throw new RequestError('請求鍵至少 8 字元');
  const fingerprint = digest(JSON.stringify([route, Object.keys(body).sort().map(k => [k, body[k]])]));
  const previous = ledgerEntries.find(e => e.requestKey === key);
  if (previous) {
    if (previous.fingerprint !== fingerprint) throw new RequestError('請求鍵已用於其他操作', 409);
    return sendJson(res, 200, { entry: previous, duplicate: true, trialBalance: computeTrialBalance() });
  }
  return postEntry(res, { ...build(), requestKey: key, fingerprint });
}

function reverseEntry(id, body) {
  const original = ledgerEntries.find(e => e.id === id);
  if (!original) throw new RequestError('找不到原分錄', 404);
  if (original.reversalOf || ledgerEntries.some(e => e.reversalOf === id)) {
    throw new RequestError('沖銷分錄或已沖銷交易無法再次沖銷', 409);
  }
  const reason = field(body.reason, null, 240);
  if (!reason) throw new RequestError('請填寫沖銷原因');
  const swap = e => ({ ...e, debitAcc: e.creditAcc, creditAcc: e.debitAcc });
  return {
    ...original, erpDocNo: `REV-${id}`, docTypeLabel: `沖銷 ${original.docTypeLabel}`,
    summary: `沖銷 ${original.erpDocNo}：${reason}`, reversalOf: id, reversalReason: reason,
    baselineReversal: !original.postedAt, source: '沖銷', traceability: trace(original),
    financialEntry: swap(original.financialEntry), carbonEntry: swap(original.carbonEntry)
  };
}

async function readUpload(req, limit) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > limit) throw new RequestError('上傳檔案過大', 413);
    chunks.push(chunk);
  }
  if (!size) throw new RequestError('檔案是空的');
  return Buffer.concat(chunks);
}

function runLocal(executable, args, input, failure) {
  return new Promise((resolve, reject) => {
    const child = execFile(executable, args, { windowsHide: true, timeout: 20000, maxBuffer: 2 ** 20 },
      (error, output) => error ? reject(new RequestError(failure, 422)) : resolve(output));
    child.stdin.on('error', () => reject(new RequestError(failure, 422)));
    child.stdin.end(input);
  });
}

// Initial examples illustrate the baseline. Only new external emissions add to it.
function liveInventory() {
  const monthlyTrajectory = MONTHLY_TRAJECTORY.map(row => ({ ...row }));
  const totals = { scope1: BASELINE_2026.scope1, scope2: BASELINE_2026.scope2, scope3: BASELINE_2026.scope3 };
  for (const entry of ledgerEntries) {
    if (!entry.postedAt || entry.baselineReversal || entry.scope === 'CBAM 結轉') continue;
    const key = { 'Scope 1': 'scope1', 'Scope 2': 'scope2', 'Scope 3': 'scope3' }[entry.scope];
    if (!key) continue;
    const month = monthlyTrajectory[Number(entry.date.slice(5, 7)) - 1];
    const value = (entry.reversalOf ? -1 : 1) * entry.carbonEntry.tCO2e;
    month[key] += value;
    month.total += value;
    totals[key] += value;
  }
  for (const month of monthlyTrajectory) {
    for (const key of [...Object.keys(totals), 'total']) month[key] = round2(month[key]);
  }
  for (const key of Object.keys(totals)) totals[key] = round2(totals[key]);
  const liveTotal = round2(totals.scope1 + totals.scope2 + totals.scope3);
  return { monthlyTrajectory, totals, liveTotal };
}

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.csv': 'text/csv; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon'
};

function round2(n) {
  return Math.round((Number(n) + Number.EPSILON) * 100) / 100;
}

function sendJson(res, status, data) {
  const body = JSON.stringify(data);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });
  res.end(body);
}

async function parseBody(req) {
  const raw = await readUpload(req, 1024 * 1024);
  let data;
  try {
    data = JSON.parse(raw.toString('utf8'));
  } catch {
    throw new RequestError('請提供有效的 JSON');
  }
  if (!data || typeof data !== 'object' || Array.isArray(data)) throw new RequestError('請提供 JSON 物件');
  return data;
}

function computeTrialBalance() {
  function summarize(catalog, field, amount) {
    const accounts = new Map(catalog.map(a => [a.code, { ...a, debit: 0, credit: 0 }]));
    for (const entry of ledgerEntries) {
      const pair = entry[field];
      for (const side of ['debit', 'credit']) {
        const name = pair[side + 'Acc'];
        const code = name.split(' ')[0];
        if (!accounts.has(code)) accounts.set(code, { code, name, debit: 0, credit: 0 });
        accounts.get(code)[side] += pair[amount];
      }
    }
    const rows = [...accounts.values()].filter(a => a.debit || a.credit);
    const total = side => round2(rows.reduce((sum, a) => sum + a[side], 0));
    return {
      debit: total('debit'), credit: total('credit'),
      rows: rows.map(a => ({ ...a, debit: round2(a.debit), credit: round2(a.credit), netBalance: round2(a.debit - a.credit) }))
    };
  }
  const carbon = summarize(CARBON_ACCOUNTS, 'carbonEntry', 'tCO2e');
  const financial = summarize(FINANCIAL_ACCOUNTS, 'financialEntry', 'amountNTD');
  const traceability = {};
  for (const [key, group] of Object.entries({ bySku: 'sku', byFacility: 'facility', byBatch: 'batchId', byScope: 'scope' })) {
    const totals = new Map();
    for (const e of ledgerEntries) {
      const label = group === 'scope' ? e.scope : trace(e)[group];
      totals.set(label, (totals.get(label) || 0) + (e.reversalOf ? -1 : 1) * e.carbonEntry.tCO2e);
    }
    traceability[key] = Object.fromEntries([...totals].map(([k, v]) => [k, round2(v)]));
  }
  return {
    totalCarbonDr: carbon.debit, totalCarbonCr: carbon.credit, carbonDiff: round2(carbon.debit - carbon.credit),
    totalFinDr: financial.debit, totalFinCr: financial.credit, financialDiff: round2(financial.debit - financial.credit),
    balanced: carbon.debit === carbon.credit && financial.debit === financial.credit,
    entryCount: ledgerEntries.length, accounts: carbon.rows, financialAccounts: financial.rows, traceability
  };
}

function buildBomAnalysis(etsPrice = COMPANY.etsPriceEUR, fxRate = COMPANY.fxRateEURtoTWD) {
  const carbonPriceNTD = etsPrice * fxRate; // e.g., 85 * 35 = 2,975 NT$/tCO2e
  const items = SKUS.map((s) => {
    const calcScenario = (pcfVal, extraCost = 0) => {
      const mfgCost = s.baseMfgCostNTD + extraCost;
      const tradGrossProfit = s.unitPriceNTD - mfgCost;
      const tradMarginPct = round2((tradGrossProfit / s.unitPriceNTD) * 100);
      const cbamCostPerTon = Math.round(pcfVal * carbonPriceNTD);
      const adjGrossProfit = tradGrossProfit - cbamCostPerTon;
      const adjMarginPct = round2((adjGrossProfit / s.unitPriceNTD) * 100);
      const annualEmissions = round2(pcfVal * s.euAnnualTons);
      const annualCbamNTD = Math.round(annualEmissions * carbonPriceNTD);
      return {
        pcf: pcfVal,
        mfgCostNTD: mfgCost,
        tradMarginPct,
        cbamCostPerTonNTD: cbamCostPerTon,
        adjMarginPct,
        marginDropPct: round2(tradMarginPct - adjMarginPct),
        annualEmissions,
        annualCbamNTD
      };
    };

    return {
      ...s,
      scenarios: {
        default: calcScenario(s.pcf.default, 0),
        actual: calcScenario(s.pcf.actual, 0),
        optimized: calcScenario(s.pcf.optimized, s.greenOptCostDeltaNTD)
      }
    };
  });

  const totals = {
    euTons: items.reduce((acc, s) => acc + s.euAnnualTons, 0),
    defaultEmissions: round2(items.reduce((acc, s) => acc + s.scenarios.default.annualEmissions, 0)),
    actualEmissions: round2(items.reduce((acc, s) => acc + s.scenarios.actual.annualEmissions, 0)),
    optimizedEmissions: round2(items.reduce((acc, s) => acc + s.scenarios.optimized.annualEmissions, 0)),
    defaultCbamNTD: items.reduce((acc, s) => acc + s.scenarios.default.annualCbamNTD, 0),
    actualCbamNTD: items.reduce((acc, s) => acc + s.scenarios.actual.annualCbamNTD, 0),
    optimizedCbamNTD: items.reduce((acc, s) => acc + s.scenarios.optimized.annualCbamNTD, 0)
  };
  totals.savingActualVsDefaultTCO2e = round2(totals.defaultEmissions - totals.actualEmissions);
  totals.savingOptVsDefaultTCO2e = round2(totals.defaultEmissions - totals.optimizedEmissions);
  totals.savingOptVsDefaultNTD = totals.defaultCbamNTD - totals.optimizedCbamNTD;

  return { etsPrice, fxRate, carbonPriceNTD, items, totals };
}

// Multi-Objective Green-MRP Optimizer (Calibrated to Exact 3-SKU Benchmark: Default 10,663.30 -> Actual 7,922.68 -> Optimal 5,468.32 tCO2e)
function solveGreenMrp({ carbonWeight = 65, etsPrice = 85, greenPowerPct = 40, fxRate = 35.0 } = {}) {
  if ([carbonWeight, etsPrice, greenPowerPct, fxRate].some(v =>
      typeof v !== 'number' && (typeof v !== 'string' || !v.trim()))) throw new RequestError('請提供數值參數');
  const cw = Number(carbonWeight);
  const ets = Number(etsPrice);
  const gp = Number(greenPowerPct);
  const fx = Number(fxRate);
  if (![cw, ets, gp, fx].every(Number.isFinite) || cw < 0 || cw > 100 || ets < 60 || ets > 150 ||
      gp < 0 || gp > 60 || fx <= 0 || fx > 1000) throw new RequestError('請確認權重、碳價、綠電與匯率範圍');
  const carbonUnitNTD = ets * fx;
  const mixForWeight = weight => {
    const fraction = Math.min(1, Math.max(0, weight / 100 + (ets - 85) / 160));
    return { eaf: Math.round(15 + fraction * 77), recycled: Math.round(10 + fraction * 84.6) };
  };
  const { eaf: eafSteelShare, recycled: recycledAlShare } = mixForWeight(cw);
  const bfSteelShare = 100 - eafSteelShare;
  const primaryAlShare = 100 - recycledAlShare;

  const steelTotalTons = 2148;
  const alTotalTons = 713;

  const suppliers = [
    {
      materialGroup: '碳鋼/不鏽鋼盤元',
      supplier: '中鋼高爐料 (BF-BOF 傳統路徑)',
      sharePct: bfSteelShare,
      tons: Math.round((steelTotalTons * bfSteelShare) / 100),
      unitCostNTD: 34200,
      efTCO2e: 1.98,
      dqr: 'DQR 1.4',
      tag: '傳統低價基準'
    },
    {
      materialGroup: '碳鋼/不鏽鋼盤元',
      supplier: '豐興電爐再生鋼 (EAF 低碳路徑)',
      sharePct: eafSteelShare,
      tons: steelTotalTons - Math.round((steelTotalTons * bfSteelShare) / 100),
      unitCostNTD: 35100,
      efTCO2e: 0.72,
      dqr: 'DQR 1.3',
      tag: '低碳優選'
    },
    {
      materialGroup: '6061 鋁合金擠型材',
      supplier: '進口初生鋁錠 (標準電力冶煉)',
      sharePct: primaryAlShare,
      tons: Math.round((alTotalTons * primaryAlShare) / 100),
      unitCostNTD: 81500,
      efTCO2e: 4.55,
      dqr: 'DQR 1.8',
      tag: '高碳曝險'
    },
    {
      materialGroup: '6061 鋁合金擠型材',
      supplier: '歐規再生鋁錠 (65%+ 再生閉環)',
      sharePct: recycledAlShare,
      tons: alTotalTons - Math.round((alTotalTons * primaryAlShare) / 100),
      unitCostNTD: 84200,
      efTCO2e: 1.45,
      dqr: 'DQR 1.5',
      tag: '核心減碳槓桿'
    }
  ];

  // Calibrated exact mix formula matching BOM totals:
  // Baseline Actual (eaf=15%, recAl=10%, gp=0%) => 7,922.68 tCO2e
  // Optimal Green-MRP (eaf=65%, recAl=65%, gp=40%) => 5,468.32 tCO2e
  const calcMix = (eafPct, recAlPct, greenPwrPct) => {
    const bfT = (steelTotalTons * (100 - eafPct)) / 100;
    const eafT = (steelTotalTons * eafPct) / 100;
    const priAlT = (alTotalTons * (100 - recAlPct)) / 100;
    const recAlT = (alTotalTons * recAlPct) / 100;

    const materialCost = bfT * 34200 + eafT * 35100 + priAlT * 81500 + recAlT * 84200;
    const euKwh = 2175000;
    const greenPowerExtraNTD = euKwh * (greenPwrPct / 100) * 1.15;

    // Convex marginal abatement scarcity surcharge when pushing recycled/green share beyond optimal supply ceiling (65% EAF / 65% Rec-Al / 40% T-REC)
    // Produces a realistic non-dominated convex Pareto tradeoff curve (avoiding strict dominance at max-green extreme)
    const steelScarcity = Math.pow(Math.max(0, eafPct - 65), 2) * 5200;
    const alScarcity = Math.pow(Math.max(0, recAlPct - 65), 2) * 8500;
    const greenPowerScarcity = Math.pow(Math.max(0, greenPwrPct - 40), 2) * 7500;
    const scarcityPremiumNTD = Math.round(steelScarcity + alScarcity + greenPowerScarcity);

    // Raw calibrated material + power emissions
    const rawMat = bfT * 1.98 + eafT * 0.72 + priAlT * 4.55 + recAlT * 1.45;
    const rawPwr = (euKwh * (1 - greenPwrPct / 100) * COMPANY.electricityFactor) / 1000;
    // Exact linear anchor so (15,10,0)->7922.68 and (65,65,40)->5468.32
    const baseRaw = (steelTotalTons * 0.85 * 1.98 + steelTotalTons * 0.15 * 0.72) + (alTotalTons * 0.90 * 4.55 + alTotalTons * 0.10 * 1.45) + (euKwh * COMPANY.electricityFactor) / 1000;
    const optRaw = (steelTotalTons * 0.35 * 1.98 + steelTotalTons * 0.65 * 0.72) + (alTotalTons * 0.35 * 4.55 + alTotalTons * 0.65 * 1.45) + (euKwh * 0.60 * COMPANY.electricityFactor) / 1000;
    const t = (baseRaw - (rawMat + rawPwr)) / (baseRaw - optRaw);
    const totalEmissions = round2(7922.68 - t * (7922.68 - 5468.32));

    const cbamCostNTD = Math.round(totalEmissions * carbonUnitNTD);
    const totalProcurementNTD = Math.round(materialCost + greenPowerExtraNTD + scarcityPremiumNTD);
    const totalLandedCostNTD = Math.round(totalProcurementNTD + cbamCostNTD);

    return {
      materialCostNTD: totalProcurementNTD,
      totalEmissions,
      cbamCostNTD,
      totalLandedCostNTD
    };
  };

  // Baseline: EU Default Benchmark (10,663.30 tCO2e) vs Actual Pre-Opt (7,922.68 tCO2e)
  const actualBaseline = calcMix(15, 10, 0);
  const optimized = calcMix(eafSteelShare, recycledAlShare, gp);
  const euDefaultEmissions = 10663.30;
  const euDefaultCbamNTD = Math.round(euDefaultEmissions * carbonUnitNTD);

  // Enumerate all slider positions at this ETS price. Keep only non-dominated
  // alternatives, comparing exact dollars before rounding for the chart.
  const candidates = [];
  for (let weight = 0; weight <= 100; weight += 5) {
    const { eaf, recycled } = mixForWeight(weight);
    for (let power = 0; power <= 60; power += 5) {
      candidates.push({ weight, greenPowerPct: power, ...calcMix(eaf, recycled, power) });
    }
  }
  candidates.sort((a, b) => a.totalEmissions - b.totalEmissions || a.totalLandedCostNTD - b.totalLandedCostNTD);
  const frontier = [];
  for (const point of candidates) {
    if (!frontier.length || point.totalLandedCostNTD < frontier.at(-1).totalLandedCostNTD) frontier.push(point);
  }
  const lowestCost = frontier.at(-1);
  const paretoFrontier = frontier.map(point => ({
    ...point, emissions: point.totalEmissions,
    totalLandedCostM: point.totalLandedCostNTD / 1e6
  }));

  // Allocate the modelled reduction across products using their benchmark
  // savings. Round running totals so the exported rows reconcile to the centiton and dollar.
  const progress = (actualBaseline.totalEmissions - optimized.totalEmissions) / (actualBaseline.totalEmissions - 5468.32);
  let cumulative = 0;
  let allocated = 0;
  let allocatedNTD = 0;
  const skuPreview = SKUS.map(s => {
    const intensity = s.pcf.actual - progress * (s.pcf.actual - s.pcf.optimized);
    cumulative += intensity * s.euAnnualTons;
    const next = round2(cumulative);
    const nextNTD = Math.round(next * carbonUnitNTD);
    const annualEmissions = round2(next - allocated);
    const cbamNTD = nextNTD - allocatedNTD;
    allocated = next;
    allocatedNTD = nextNTD;
    return {
      sku: s.sku, name: s.name, cnCode: s.cnCode, euAnnualTons: s.euAnnualTons,
      defaultPcf: s.pcf.default, optimizedPcf: Number((annualEmissions / s.euAnnualTons).toFixed(6)),
      annualEmissions, cbamNTD
    };
  });

  const factorVersions = {
    steel: 'DEMO-BF-v1', recycledSteel: 'DEMO-EAF-v1', primaryAluminum: 'DEMO-AL-v1',
    recycledAluminum: 'DEMO-REC-AL-v1', electricity: 'TW-EF-2024-v1'
  };
  return {
    modelDisclosure: {
      type: 'calibrated_demo', title: '展示用校準情境模型',
      description: '排放量依指定基準校準，僅供情境展示與採購比較。',
      assumptions: ['鋼材 2,148 噸、鋁材 713 噸', '供應商係數與成本為固定假設', '碳價、綠電比例與匯率為情境參數'],
      factorVersions, factorSources: EMISSION_FACTORS.filter(f => Object.values(factorVersions).includes(f.version))
    },
    params: { carbonWeight: cw, etsPrice: ets, greenPowerPct: gp, fxRate: fx, carbonUnitNTD },
    suppliers,
    baseline: {
      euDefaultEmissions,
      euDefaultCbamNTD,
      ...actualBaseline
    },
    optimized,
    savings: {
      vsActualTCO2e: round2(actualBaseline.totalEmissions - optimized.totalEmissions),
      vsDefaultTCO2e: round2(euDefaultEmissions - optimized.totalEmissions),
      cbamSavingVsDefaultNTD: euDefaultCbamNTD - optimized.cbamCostNTD,
      netLandedSavingVsActualNTD: actualBaseline.totalLandedCostNTD - optimized.totalLandedCostNTD,
      materialPremiumNTD: optimized.materialCostNTD - actualBaseline.materialCostNTD
    },
    lowestCost, candidateCount: candidates.length, paretoFrontier,
    skuPreview
  };
}

// Taiwan Carbon Fee 3-Tier Compliance Calculator
function calculateTaiwanCarbonFee({
  mode = 'group', // 'single' (6,100) or 'group' (32,000+)
  emissionsTCO2e = 32000,
  highCarbonLeakage = false,
  leakageFactor = 0.2,
  etsPriceEUR = 85
} = {}) {
  if (!['group', 'single'].includes(mode) || typeof highCarbonLeakage !== 'boolean' ||
      ![emissionsTCO2e, leakageFactor, etsPriceEUR].every(Number.isFinite) ||
      emissionsTCO2e < 0 || emissionsTCO2e > 1e8 || leakageFactor < 0 || leakageFactor > 1 ||
      etsPriceEUR < 0 || etsPriceEUR > 100000) throw new RequestError('請確認模式、排放量、折數及碳價');
  const threshold = 25000;
  const totalE = mode === 'single' ? BASELINE_2026.scope12 : Math.max(6100, emissionsTCO2e);
  const isTaxable = totalE >= threshold;
  const deduction = isTaxable && !highCarbonLeakage ? threshold : 0;
  const chargeableBase = !isTaxable
    ? 0
    : highCarbonLeakage
      ? round2(totalE * leakageFactor)
      : Math.max(0, round2(totalE - threshold));

  const tiers = [
    {
      id: 'general',
      name: '一般費率',
      code: '未提自主減量計畫',
      rateNTD: 300,
      requirement: '依環境部公告基準起徵費率計收，無優惠折扣',
      annualFeeNTD: Math.round(chargeableBase * 300),
      fullScaleRefNTD: Math.round(totalE * 300),
      badge: '一般情境'
    },
    {
      id: 'preferentialB',
      name: '優惠費率 B',
      code: '技術標竿指定目標',
      rateNTD: 100,
      requirement: '提出自主減量計畫，達成環境部「技術標竿」2030 減量目標',
      annualFeeNTD: Math.round(chargeableBase * 100),
      fullScaleRefNTD: Math.round(totalE * 100),
      badge: '優惠情境 B'
    },
    {
      id: 'preferentialA',
      name: '優惠費率 A',
      code: '行業別指定削減率',
      rateNTD: 50,
      requirement: '假設經核定並達成行業別指定削減率',
      annualFeeNTD: Math.round(chargeableBase * 50),
      fullScaleRefNTD: Math.round(totalE * 50),
      badge: '優惠情境 A'
    }
  ];

  // Illustrative export allocation only. Retain legacy response keys for clients.
  const euExportShare = COMPANY.euExportRatio; // 42%
  const euCbamGrossNTD = Math.round(7922.68 * etsPriceEUR * COMPANY.fxRateEURtoTWD);
  const deductibleCreditB = Math.round(tiers[1].annualFeeNTD * euExportShare);
  const deductibleCreditA = Math.round(tiers[2].annualFeeNTD * euExportShare);

  return {
    mode,
    threshold,
    totalEmissions: totalE,
    isTaxable,
    highCarbonLeakage,
    leakageFactor,
    deduction,
    chargeableBase,
    formulaText: !isTaxable
      ? `單廠 Scope 1+2 = ${totalE.toLocaleString()} tCO2e < 25,000 tCO2e 起徵門檻 → 免繳台灣碳費（惟仍須因應 EU CBAM 與 OEM Scope 3 要求）`
      : highCarbonLeakage
        ? `適用高碳洩漏風險係數：${totalE.toLocaleString()} tCO2e × ${leakageFactor} = ${chargeableBase.toLocaleString()} tCO2e × 級距費率`
        : `標準免徵額扣除法：(${totalE.toLocaleString()} - 25,000) = ${chargeableBase.toLocaleString()} tCO2e × 級距費率`,
    tiers,
    savingGeneralToB: tiers[0].annualFeeNTD - tiers[1].annualFeeNTD,
    savingGeneralToA: tiers[0].annualFeeNTD - tiers[2].annualFeeNTD,
    cbamOffsetNote: {
      basis: '僅按出口量占比分攤費用，非申報抵減額',
      euExportSharePct: Math.round(euExportShare * 100),
      euCbamGrossNTD,
      deductibleCreditB,
      deductibleCreditA
    }
  };
}

// Live AI Document Analysis (supports sampleId OR custom pasted document text)
function runCopilotAnalysis({ sampleId, customText, verifiedAmount, viaOCR } = {}) {
  if (sampleId) {
    const found = COPILOT_SAMPLES.find((s) => s.id === sampleId);
    if (found) {
      return {
        id: found.id,
        title: found.title,
        badge: found.badge,
        filename: found.filename,
        vendor: found.vendor,
        docType: found.docType,
        docTypeLabel: found.docTypeLabel,
        erpDocNo: found.erpDocNo,
        sku: found.sku,
        rawText: found.rawText,
        ...found.analysis
      };
    }
  }

  if (sampleId !== undefined) throw new RequestError('查無指定的範例憑證');
  if (typeof customText !== 'string' || !customText.trim() || customText.length > 10000) {
    throw new RequestError('請貼上 1 至 10,000 字的憑證內容');
  }
  const text = customText.normalize('NFKC').trim();
  const matches = [...text.matchAll(/(?<![\d.,+\-−])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?\s*(k\s*W\s*h|度|公\s*噸|噸|(?:metric\s+)?tons?|公\s*升|L)(?![a-z])/gi)];
  if (matches.length !== 1 || /[-−]\s+\d/.test(text)) {
    throw new RequestError('請只保留一筆正值活動量，並註明 kWh、度、公噸或公升。');
  }
  const [, whole, decimal = '', unit] = matches[0];
  const val = positive(Number(whole.replace(/,/g, '') + decimal), '活動量');
  const rawUnit = unit.toLowerCase().replace(/\s/g, '');
  const fingerprint = createHash('sha256').update(text.replace(/\s+/g, '').toLowerCase()).digest('hex');

  let scope = 'Scope 2';
  let factor = COMPANY.electricityFactor;
  let factorUnit = 'kgCO2e/kWh';
  let activityUnit = 'kWh';
  let tCO2e = round2((val * factor) / 1000);
  let factorSource = '個案固定 113 年度電力基準 (0.474 kgCO2e/kWh)';
  let debitCarbonAcc = 'C-1201 在製碳資產';
  let creditCarbonAcc = 'C-2201 電力碳負債';
  let debitFinAcc = '5121 製造費用-水電費';
  let creditFinAcc = '2171 應付費用';
  let docType = 'WO';
  let docTypeLabel = '能源憑證';
  let amountNTD = Math.round(val * 3.9);

  if (rawUnit.includes('噸') || rawUnit.includes('ton')) {
    scope = 'Scope 3';
    factor = 1.48;
    factorUnit = 'tCO2e/公噸';
    activityUnit = '公噸';
    tCO2e = round2(val * factor);
    factorSource = '個案鋼材假設係數 (1.48 tCO2e/t)';
    debitCarbonAcc = 'C-1101 原料碳資產';
    creditCarbonAcc = 'C-2101 供應鏈碳負債';
    debitFinAcc = '1141 原物料存貨';
    creditFinAcc = '2141 應付帳款';
    docType = 'PO';
    docTypeLabel = '採購收料';
    amountNTD = Math.round(val * 36500);
  } else if (rawUnit.includes('公升') || rawUnit === 'l') {
    scope = 'Scope 1';
    factor = 2.606;
    factorUnit = 'kgCO2e/公升';
    activityUnit = '公升';
    tCO2e = round2((val * factor) / 1000);
    factorSource = '環境部係數管理表 6.0.4 版超級柴油 (2.606 kgCO2e/L)';
    debitCarbonAcc = 'C-1201 在製碳資產';
    creditCarbonAcc = 'C-2301 直接燃料碳負債';
    debitFinAcc = '5125 製造費用-燃料費';
    creditFinAcc = '2171 應付費用';
    docType = 'WO';
    docTypeLabel = '燃料耗用';
    amountNTD = Math.round(val * 28.5);
  }

  if (verifiedAmount !== undefined) {
    if (!Number.isSafeInteger(verifiedAmount)) throw new RequestError('憑證金額請填正整數');
    amountNTD = positive(verifiedAmount, '憑證金額');
  }
  const amountSource = verifiedAmount === undefined ? '示範單價估算' : '人工核對金額';
  return {
    amountSource,
    id: `CUSTOM-${fingerprint}`,
    title: viaOCR === true ? 'OCR 憑證' : '自訂貼上憑證',
    vendor: '自訂輸入憑證來源',
    docType, docTypeLabel,
    erpDocNo: `CUSTOM-${fingerprint.slice(0, 20).toUpperCase()}`,
    sku: 'SKU-BOLT-M12',
    rawText: customText,
    confidence: null,
    dqrScore: null,
    dqrGrade: '待覆核',
    activityValue: val,
    activityUnit,
    emissionFactor: factor,
    factorUnit,
    factorSource,
    calculatedTCO2e: tCO2e,
    amountNTD,
    scope,
    debitCarbonAcc,
    creditCarbonAcc,
    debitFinAcc,
    creditFinAcc,
    steps: [
      { agent: '活動量擷取', output: `${val.toLocaleString()} ${activityUnit}，歸類為 ${scope}。` },
      { agent: '係數試算', output: `${factorSource}，排放量 ${tCO2e} tCO2e。` },
      { agent: '人工覆核', output: `請核對活動量、物料與係數。噸數假設為鋼材，公升假設為柴油。金額來源為${amountSource}。` },
      { agent: '雙式分錄', output: `借 ${debitCarbonAcc}，貸 ${creditCarbonAcc}。` }
    ]
  };
}

function makeEntry(body) {
  const docType = body.docType;
  if (!['PO', 'WO', 'SO'].includes(docType)) throw new RequestError('請選擇單據類型');
  const sku = body.sku ?? 'SKU-BOLT-M12';
  if (!SKUS.some(s => s.sku === sku)) throw new RequestError('未知的 SKU');
  const qty = positive(body.quantity, '數量');
  const unitEmission = positive(body.unitEmission, '排放係數');
  const tCO2e = round2(qty * unitEmission);
  if (body.tCO2e !== undefined && body.tCO2e !== tCO2e) throw new RequestError('排放量與數量乘係數不符');
  const amountNTD = Math.round(positive(body.amountNTD ?? qty * 52000, '金額'));
  const date = body.date ?? '2026-12-28';
  if (typeof date !== 'string' || !/^2026-\d\d-\d\d$/.test(date) || !Number.isFinite(Date.parse(date))
      || new Date(date).toISOString().slice(0, 10) !== date) throw new RequestError('請提供有效的 2026 年日期');
  let erpDocNo = body.erpDocNo;
  if (erpDocNo === undefined) {
    let seq = entrySeq;
    do { erpDocNo = `${docType}-2026-${seq++}`; }
    while (ledgerEntries.some(e => e.erpDocNo === erpDocNo));
  }
  if (typeof erpDocNo !== 'string' || !/^[A-Za-z0-9_-]{1,60}$/.test(erpDocNo)) throw new RequestError('單號限英數、底線或連字號');
  if (body.counterparty !== undefined && (typeof body.counterparty !== 'string' || !body.counterparty.trim() || body.counterparty.length > 120)) {
    throw new RequestError('請填寫 120 字內的往來對象');
  }

  const templates = {
    PO: {
      docTypeLabel: '採購收料',
      scope: 'Scope 3',
      debitFinAcc: '1141 原物料存貨',
      creditFinAcc: '2141 應付帳款',
      debitCarbonAcc: 'C-1101 原料碳資產',
      creditCarbonAcc: 'C-2101 供應鏈碳負債'
    },
    WO: {
      docTypeLabel: '工單耗電',
      scope: 'Scope 2',
      debitFinAcc: '5121 製造費用-水電費',
      creditFinAcc: '2171 應付費用',
      debitCarbonAcc: 'C-1201 在製碳資產',
      creditCarbonAcc: 'C-2201 電力碳負債'
    },
    SO: {
      docTypeLabel: '銷貨出貨',
      scope: 'CBAM 結轉',
      debitFinAcc: '5111 銷貨成本',
      creditFinAcc: '1143 製成品存貨',
      debitCarbonAcc: 'C-5101 銷貨碳成本',
      creditCarbonAcc: 'C-1301 成品碳資產'
    }
  };
  const tpl = templates[docType];
  const factorSource = field(body.factorSource, '手動輸入係數', 240);
  const factorVersion = field(body.factorVersion, 'manual-v1', 80);
  return {
    date, erpDocNo: erpDocNo.toUpperCase(), docType, docTypeLabel: tpl.docTypeLabel,
    counterparty: body.counterparty?.trim() || '模擬交易',
    sku, summary: `${tpl.docTypeLabel} ${sku} · ${qty} 噸 × ${unitEmission} tCO2e/噸`,
    traceability: { sku, batchId: field(body.batchId, erpDocNo.toUpperCase()), facility: field(body.facility, '未指定') },
    factorSource, factorVersion,
    activity: { quantity: qty, unit: '公噸產品', emissionFactor: unitEmission, factorSource, factorVersion, reviewStatus: '待人工覆核' },
    scope: tpl.scope, dqr: '人工輸入',
    financialEntry: { debitAcc: tpl.debitFinAcc, creditAcc: tpl.creditFinAcc, amountNTD },
    carbonEntry: { debitAcc: tpl.debitCarbonAcc, creditAcc: tpl.creditCarbonAcc, tCO2e },
    status: '已過帳', source: '即時模擬單據'
  };
}


const annual = require('./annual')(ledgerEntries, commitEntries);
const server = http.createServer(async (req, res) => {
  try {
    const parsedUrl = new URL(req.url, `http://${req.headers.host || 'localhost'}`);
    const pathname = parsedUrl.pathname;
    if (!/^(localhost|127\.0\.0\.1)(:\d+)?$/i.test(req.headers.host || '')) throw new RequestError('僅接受本機連線', 403);

    if (req.method === 'POST' && req.headers.origin && req.headers.origin !== `http://${req.headers.host}`) {
      throw new RequestError('拒絕跨站請求', 403);
    }
    if (pathname === '/lab') {
      res.writeHead(302, { Location: '/lab/' });
      return res.end();
    }
    if (pathname.startsWith('/lab/')) {
      req.url = pathname.slice(4) + parsedUrl.search;
      return annual(req, res);
    }
    // Favicon clean 204
    if (pathname === '/favicon.ico') {
      res.writeHead(204);
      return res.end();
    }

    // API Routes
    if (pathname === '/api/health' && req.method === 'GET') {
      return sendJson(res, 200, {
        status: 'ok',
        service: 'CarbonLedger AI-ERP',
        pid: process.pid,
        persistent: dbPath !== ':memory:',
        version: '3.0.0-merge',
        company: COMPANY.name,
        ledgerBalanced: computeTrialBalance().balanced,
        timestamp: new Date().toISOString()
      });
    }

    if (pathname === '/api/dashboard' && req.method === 'GET') {
      const trialBalance = computeTrialBalance();
      const bom = buildBomAnalysis();
      const revenue = bom.items.reduce((sum, s) => sum + s.unitPriceNTD * s.euAnnualTons, 0);
      function exportMargin(scenario) {
        const cost = bom.items.reduce((sum, s) => {
          const plan = s.scenarios[scenario];
          return sum + (plan.mfgCostNTD + plan.cbamCostPerTonNTD) * s.euAnnualTons;
        }, 0);
        return round2((revenue - cost) * 100 / revenue);
      }
      const { monthlyTrajectory, totals, liveTotal } = liveInventory();
      const extraTCO2e = round2(liveTotal - BASELINE_2026.total);
      const cbamFullSavingNTD = Math.round(
        COMPANY.cbamAvoidedTonsPerYear * COMPANY.etsPriceEUR * COMPANY.fxRateEURtoTWD
      );
      return sendJson(res, 200, {
        company: COMPANY,
        baseline: {
          ...BASELINE_2026,
          liveTotal,
          newPostedTCO2e: extraTCO2e
        },
        kpis: {
          totalEmissions: BASELINE_2026.total,
          liveTotalEmissions: liveTotal,
          ...totals,
          cbamAvoidedTons: COMPANY.cbamAvoidedTonsPerYear,
          cbamAnnualSavingNTD: cbamFullSavingNTD,
          cbamInitialCashBenefitNTD: COMPANY.cbamInitialCashBenefitNTD,
          avgCarbonAdjMarginBefore: exportMargin('default'),
          avgCarbonAdjMarginAfter: exportMargin('optimized'),
          inventoryHoursBefore: COMPANY.inventoryHoursBefore,
          inventoryHoursAfter: COMPANY.inventoryHoursAfter,
          laborSavingNTD: COMPANY.laborSavingNTD,
          roi3YrPct: COMPANY.roi3YrPct,
          paybackMonths: COMPANY.paybackMonths,
          npv6PctNTD: COMPANY.npv6PctNTD,
          irrPct: COMPANY.irrPct
        },
        monthlyTrajectory,
        alerts: ALERTS,
        trialBalance,
        skuSummary: bom.items.map((s) => ({
          sku: s.sku,
          name: s.name,
          cnCode: s.cnCode,
          euAnnualTons: s.euAnnualTons,
          defaultPcf: s.pcf.default,
          actualPcf: s.pcf.actual,
          optimizedPcf: s.pcf.optimized,
          adjMarginDefault: s.scenarios.default.adjMarginPct,
          adjMarginOpt: s.scenarios.optimized.adjMarginPct
        }))
      });
    }

    if (pathname === '/api/ledger' && req.method === 'GET') {
      return sendJson(res, 200, {
        persistent: dbPath !== ':memory:',
        entries: ledgerEntries.map(e => ({ ...e, traceability: trace(e) })),
        financialAccounts: FINANCIAL_ACCOUNTS, revision: ledgerEntries.length - INITIAL_LEDGER_ENTRIES.length,
        trialBalance: computeTrialBalance(),
        accounts: CARBON_ACCOUNTS
      });
    }

    if (pathname === '/api/ledger/entries' && req.method === 'POST') {
      const body = await parseBody(req);
      return postOnce(res, pathname, body, () => makeEntry(body));
    }

    const reverse = pathname.match(/^\/api\/ledger\/entries\/([^/]+)\/reverse$/);
    if (reverse && req.method === 'POST') {
      const body = await parseBody(req);
      return postOnce(res, pathname, body, () => reverseEntry(reverse[1], body));
    }

    if (pathname === '/api/audit' && req.method === 'GET') {
      const limit = Number(parsedUrl.searchParams.get('limit') ?? 100);
      if (!Number.isInteger(limit) || limit < 1 || limit > 1000) throw new RequestError('請指定 1 至 1000 筆');
      return sendJson(res, 200, audit.history(limit));
    }

    if (pathname === '/api/reference-data' && req.method === 'GET') {
      return sendJson(res, 200, { dataStatus: 'prototype_reference_catalog', lastReviewedOn: null,
        factors: EMISSION_FACTORS, regulations: REGULATORY_REFERENCES });
    }

    if (pathname === '/api/erp/preview' && req.method === 'POST') {
      const input = await readUpload(req, 2 ** 20);
      const output = await runLocal(process.env.PYTHON || 'python', ['-I', path.join(__dirname, 'import_erp.py')],
        input, '無法讀取檔案，請確認 Python 3.10+ 和檔案格式。');
      const data = JSON.parse(output);
      if (data.error) throw new RequestError(data.error);
      const entries = data.rows.map(row => {
        try {
          for (const field of ['quantity', 'unitEmission', 'amountNTD']) {
            if (!/^\d+(?:\.\d+)?$/.test(row[field])) throw new RequestError(`${field} 須為數字`);
            row[field] = Number(row[field]);
          }
          if (!Number.isSafeInteger(row.amountNTD)) throw new RequestError('金額須為整數');
          return { ...makeEntry({ ...row, factorSource: 'ERP 匯入欄位 unitEmission', factorVersion: 'erp-v1' }), dqr: '匯入資料', source: 'ERP 批次匯入' };
        } catch (err) {
          throw new RequestError(`第 ${row.row} 列：${err.message}`);
        }
      });
      validateEntries(entries);
      const importId = randomUUID();
      if (imports.size >= 10) imports.delete(imports.keys().next().value);
      imports.set(importId, entries);
      return sendJson(res, 200, { importId, entries });
    }

    if (pathname === '/api/erp/confirm' && req.method === 'POST') {
      const { importId } = await parseBody(req);
      const entries = imports.get(importId);
      if (!entries) throw new RequestError('請重新預覽匯入資料。', 409);
      commitEntries(entries);
      imports.delete(importId);
      return sendJson(res, 201, { count: entries.length, trialBalance: computeTrialBalance() });
    }

    if (pathname === '/api/copilot/ocr' && req.method === 'POST') {
      const image = await readUpload(req, 5 * 1024 * 1024);
      if (image.subarray(0, 2).toString("hex") !== "ffd8" && image.subarray(0, 8).toString('hex') !== '89504e470d0a1a0a') {
        throw new RequestError('請選擇 PNG 或 JPEG');
      }
      const language = parsedUrl.searchParams.get('lang') === 'en' ? 'en-US' : 'zh-Hant-TW';
      const text = await runLocal('powershell.exe', ['-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'RemoteSigned',
        '-File', path.join(__dirname, 'ocr.ps1'), '-Language', language], image,
        '辨識失敗，請確認 Windows OCR 語言套件或改用文字貼上。');
      if (!text.trim() || text.length > 10000) throw new RequestError('未能擷取有效文字，請裁切後重試。', 422);
      return sendJson(res, 200, { text: text.trim().replace(/(\d)\s*([,.])\s*(?=\d)/g, '$1$2') });
    }

    if (pathname === '/api/bom' && req.method === 'GET') {
      const ets = Number(parsedUrl.searchParams.get('etsPrice')) || COMPANY.etsPriceEUR;
      const fx = Number(parsedUrl.searchParams.get('fxRate')) || COMPANY.fxRateEURtoTWD;
      return sendJson(res, 200, buildBomAnalysis(ets, fx));
    }

    if (pathname === '/api/copilot/samples' && req.method === 'GET') {
      return sendJson(res, 200, {
        samples: COPILOT_SAMPLES.map((s) => ({
          id: s.id,
          title: s.title,
          badge: s.badge,
          filename: s.filename,
          vendor: s.vendor,
          rawText: s.rawText
        }))
      });
    }

    if (pathname === '/api/copilot/analyze' && req.method === 'POST') {
      const body = await parseBody(req);
      const draft = runCopilotAnalysis(body);
      positive(draft.calculatedTCO2e, '排放量（四捨五入至小數第二位）');
      positive(draft.amountNTD, '金額');
      const draftId = randomUUID();
      if (drafts.size >= 100) drafts.delete(drafts.keys().next().value);
      const ref = EMISSION_FACTORS.find(f => f.value === draft.emissionFactor && f.unit === draft.factorUnit);
      Object.assign(draft, { analysisId: draftId, factorVersion: ref?.version || 'sample-v1',
        factorValidFrom: ref?.validFrom, factorValidTo: ref?.validTo, reviewStatus: ref?.reviewStatus,
        factorReviewStatus: ref?.reviewStatus, factorSourceUrl: ref?.sourceUrl, factorAnnouncedOn: ref?.announcedOn });
      drafts.set(draftId, { draft, expiresAt: Date.now() + 30 * 60 * 1000 });
      return sendJson(res, 200, { ...draft, draftId });
    }

    if (pathname === '/api/copilot/approve' && req.method === 'POST') {
      const { draftId, analysisId } = await parseBody(req);
      const record = drafts.get(draftId ?? analysisId);
      const d = record?.draft;
      if (!d || record.expiresAt < Date.now()) throw new RequestError('請先重新解析憑證，再核准過帳。', 409);
      drafts.delete(draftId ?? analysisId);
      return postEntry(res, {
        analysisId: d.analysisId, date: '2026-12-28', erpDocNo: d.erpDocNo, docType: d.docType, docTypeLabel: d.docTypeLabel,
        counterparty: d.vendor, sku: d.sku, scope: d.scope,
        summary: `${d.title} · ${d.activityValue} ${d.activityUnit} × ${d.emissionFactor} ${d.factorUnit}`,
        factorSource: d.factorSource, factorVersion: d.factorVersion,
        activity: { quantity: d.activityValue, unit: d.activityUnit, emissionFactor: d.emissionFactor,
          factorSource: d.factorSource, factorVersion: d.factorVersion, reviewStatus: d.reviewStatus },
        dqr: d.dqrScore ? `DQR ${d.dqrScore}` : '人工覆核',
        financialEntry: { debitAcc: d.debitFinAcc, creditAcc: d.creditFinAcc, amountNTD: d.amountNTD },
        carbonEntry: { debitAcc: d.debitCarbonAcc, creditAcc: d.creditCarbonAcc, tCO2e: d.calculatedTCO2e },
        status: '已過帳', source: d.amountSource || 'Copilot 核准'
      });
    }

    if (pathname === '/api/mrp/optimize' && req.method === 'POST') {
      const body = await parseBody(req);
      return sendJson(res, 200, solveGreenMrp(body));
    }

    if (pathname === '/api/mrp/export-cbam' && req.method === 'GET') {
      const format = (parsedUrl.searchParams.get('format') || 'csv').toLowerCase();
      if (!['csv', 'json'].includes(format)) throw new RequestError('請選擇 CSV 或 JSON');
      const options = {};
      for (const key of ['etsPrice', 'carbonWeight', 'greenPowerPct', 'fxRate']) {
        if (parsedUrl.searchParams.has(key)) options[key] = parsedUrl.searchParams.get(key);
      }
      const result = solveGreenMrp(options);
      const reportPayload = {
        purpose: 'Simulation only. Annual full-price PCF scenario, not a CBAM declaration.',
        params: result.params, modelDisclosure: result.modelDisclosure, declarationReady: false,
        reportingPeriod: '2026 Annual Summary',
        installationOperator: COMPANY.englishName,
        countryOfOrigin: 'TW',
        etsReferencePriceEUR: result.params.etsPrice,
        fxRateEURtoTWD: result.params.fxRate,
        totalEuExportTons: COMPANY.euExportTons,
        totalEmbeddedEmissionsTCO2e: result.optimized.totalEmissions,
        estimatedCbamLiabilityNTD: result.optimized.cbamCostNTD,
        products: result.skuPreview
      };

      if (format === 'json') {
        res.writeHead(200, {
          'Content-Type': 'application/json; charset=utf-8',
          'Content-Disposition': 'attachment; filename="SharpEdge_EU_CBAM_2026_Report.json"'
        });
        return res.end(JSON.stringify(reportPayload, null, 2));
      }

      const header = 'Scenario,Declaration_Ready,SKU,Product_Name,CN_Code,EU_Export_Tons,EU_Default_SEE_tCO2e_per_t,Simulated_PCF_tCO2e_per_t,Total_Embedded_tCO2e,Simulated_Full_Price_Cost_NTD';
      const rows = result.skuPreview.map(
        (p) => `calibrated_demo,false,${p.sku},"${p.name}","${p.cnCode}",${p.euAnnualTons},${p.defaultPcf},${p.optimizedPcf},${p.annualEmissions},${p.cbamNTD}`
      );
      const csv = '\uFEFF' + [header, ...rows].join('\r\n');
      res.writeHead(200, {
        'Content-Type': 'text/csv; charset=utf-8',
        'Content-Disposition': 'attachment; filename="SharpEdge_EU_CBAM_2026_Report.csv"'
      });
      return res.end(csv);
    }

    if (pathname === '/api/taiwan-fee/calculate' && req.method === 'POST') {
      const body = await parseBody(req);
      return sendJson(res, 200, calculateTaiwanCarbonFee(body));
    }

    // Static file serving
    const safePath = pathname === '/' ? '/index.html' : pathname;
    const filePath = path.normalize(path.join(PUBLIC_DIR, safePath));
    if (!filePath.startsWith(PUBLIC_DIR)) {
      res.writeHead(403);
      return res.end('Forbidden');
    }

    fs.readFile(filePath, (err, content) => {
      if (err) {
        res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
        return res.end('Not Found');
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
      res.end(content);
    });
  } catch (err) {
    sendJson(res, err.status || 500, { error: err.message || 'Internal Server Error' });
  }
});

server.on('close', () => db.close());
module.exports = server;
if (require.main === module) server.listen(PORT, '127.0.0.1', () => {
  console.log(`CarbonLedger AI-ERP listening at http://localhost:${PORT}`);
});
