// Annual lots use physical units (t, kWh or L). A per-tonne WO in the
// general journal must never replace the annual model's entire kWh layer.
const { products } = require('../annual-planning/app/model');
const { handler } = require('../annual-planning/app/server');

const skuMap = { M12: 'SKU-BOLT-M12', AL6061: 'SKU-FLANGE-AL6061', S45C: 'SKU-NUT-S45C' };
const accounts = {
  PO: ['採購收料', 'Scope 3', '1141 原物料存貨', '2141 應付帳款', 'C-1101 原料碳資產', 'C-2101 供應鏈碳負債'],
  WO: ['工單耗電', 'Scope 2', '5121 製造費用-水電費', '2171 應付費用', 'C-1201 在製碳資產', 'C-2201 電力碳負債'],
  FO: ['燃料耗用', 'Scope 1', '5125 製造費用-燃料與運費', '2141 應付帳款', 'C-1201 在製碳資產', 'C-2301 直接燃料碳負債'],
  SO: ['銷貨出貨', 'CBAM 結轉', '1121 應收帳款', '4111 銷貨收入', 'C-5101 銷貨碳成本', 'C-1301 成品碳資產']
};

function toEntry(record) {
  const { type, qty, factor, unit, evidence, reviewer, id } = record;
  const sku = skuMap[record.sku];
  const [docTypeLabel, scope, debitAcc, creditAcc, carbonDr, carbonCr] = accounts[type];
  const price = { PO: record.sku === 'AL6061' ? 81500 : 34200, WO: 3.9, FO: 28.5,
    SO: products.find(p => p.id === record.sku).price }[type];
  const factorSource = evidence?.citation || '年度批次輸入';
  const factorVersion = evidence?.hits[0]?.id || 'annual-v1';
  return {
    date: '2026-12-28', erpDocNo: id, docType: type, docTypeLabel, scope, sku,
    counterparty: `年度模擬批次 · 覆核 ${reviewer}`,
    summary: `${sku} · ${qty} ${unit} × ${factor} ${unit === 't' ? 't' : 'kg'}CO₂e/${unit} · 單價 NT$${price}（估值）`,
    traceability: { sku, batchId: id, facility: '年度示範廠' },
    factorSource, factorVersion, dqr: evidence ? `DQR ${evidence.dqr}` : '人工覆核',
    activity: { quantity: qty, unit, emissionFactor: factor, factorSource, factorVersion, reviewStatus: '模擬估值' },
    financialEntry: { debitAcc, creditAcc, amountNTD: qty * price },
    carbonEntry: { debitAcc: carbonDr, creditAcc: carbonCr, tCO2e: record.carbon },
    status: '已過帳', source: evidence ? '年度 AI 憑證' : '年度批次', annualRecord: record
  };
}

module.exports = function annualHandler(ledger, commit) {
  function activeLots() {
    const reversed = new Set(ledger.map(e => e.reversalOf));
    return ledger.filter(e => e.annualRecord && !e.reversalOf && !reversed.has(e.id))
      .reverse().map(e => ({ ...e.annualRecord, financialEntry: e.financialEntry }));
  }
  return handler(activeLots, records => commit(records.map(toEntry)));
};
