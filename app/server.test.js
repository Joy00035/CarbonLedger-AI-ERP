const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
process.env.CARBON_DB = ':memory:'
const server = require('./server');

let base;
before(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}/api`;
});
after(() => server.close());

async function request(path, data, status = 200) {
  const response = await fetch(path.startsWith('/lab/') ? new URL(path, base) : base + path, data === undefined ? {} : {
    method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(data)
  });
  const result = await response.json();
  assert.equal(response.status, status, JSON.stringify(result));
  return result;
}

const transaction = { quantity: 25, unitEmission: 1.58, docType: 'PO', erpDocNo: 'PO-TEST' };
const analyze = (data, status) => request('/copilot/analyze', data, status);
const approve = (draft, status = 201) => request('/copilot/approve', draft, status);

test('PO and WO change their own scopes and posting month, SO is a transfer', async () => {
  const initial = await request('/dashboard');
  const post = await request('/ledger/entries', { ...transaction, date: '2026-02-14' }, 201);
  assert.equal(post.entry.carbonEntry.tCO2e, 39.5);
  assert.equal(post.trialBalance.carbonDiff, 0);
  await request('/ledger/entries', { ...transaction, erpDocNo: 'wo-test', docType: 'WO' }, 201);
  await request('/ledger/entries', { ...transaction, erpDocNo: 'so-test', docType: 'SO' }, 201);
  const d = await request('/dashboard');
  assert.equal(d.baseline.newPostedTCO2e - initial.baseline.newPostedTCO2e, 79);
  assert.equal(d.kpis.scope2 - initial.kpis.scope2, 39.5);
  assert.equal(d.kpis.scope3 - initial.kpis.scope3, 39.5);
  assert.equal(d.monthlyTrajectory[1].scope3 - initial.monthlyTrajectory[1].scope3, 39.5);
  assert.equal(d.monthlyTrajectory.reduce((sum, row) => sum + row.total, 0), d.kpis.liveTotalEmissions);
  assert.equal(d.baseline.total, 20950);
});

test('bad input and duplicate ERP numbers cannot mutate the ledger', async () => {
  const before = await request('/ledger');
  for (const changes of [{ quantity: -1 }, { quantity: null }, { quantity: 0 }, { unitEmission: 'NaN' },
    { tCO2e: 99 }, { docType: 'ABC' }, { date: '2026-02-29' }, { amountNTD: -1 }]) {
    await request('/ledger/entries', { ...transaction, ...changes }, 400);
  }
  await request('/ledger/entries', { ...transaction, erpDocNo: 'po-2026-0842' }, 409);
  assert.deepEqual(await request('/ledger'), before);
});

test('unknown, ambiguous, negative, malformed and blank vouchers do not get an invented quantity', async () => {
  for (const customText of ['', '錯誤憑證', '0 kWh', '-8 公噸', '1,23 kWh', '1280 度 40 公升', '2.3.4 噸']) {
    await analyze({ customText }, 400);
  }
  await analyze({ sampleId: 'invalid' }, 400);
  await approve({ calculatedTCO2e: 999 }, 409);
});

test('a server draft can be posted once and never trusts client-side amounts', async () => {
  const initial = await request('/dashboard');
  const data = { sampleId: 'DOC-CPC-202612' };
  const draft = await analyze(data);
  const posted = await approve({ ...draft, calculatedTCO2e: 80, amountNTD: 5, scope: 'Scope 2' });
  assert.equal(posted.entry.carbonEntry.tCO2e, 16.68);
  assert.equal(posted.entry.financialEntry.amountNTD, 182400);
  assert.equal(posted.entry.scope, 'Scope 1');
  await approve(draft, 409);
  await approve(await analyze(data), 409);
  const after = await request('/dashboard');
  assert.equal(after.kpis.scope1, initial.kpis.scope1 + 16.68);
  assert.equal(after.trialBalance.entryCount, initial.trialBalance.entryCount + 1);
});

test('custom voucher retains its source, unit math and duplicate key across reanalysis', async () => {
  const draft = await analyze({ customText: '用電量 128,000 kWh' });
  assert.equal(draft.calculatedTCO2e, 60.67);
  assert.equal(draft.confidence, null);
  const { entry } = await approve(draft);
  assert.equal(entry.factorSource, draft.factorSource);
  await approve(await analyze({ customText: '用電量 128,000kwh ' }), 409);
  assert.equal((await analyze({ customText: '鋼材 62.5 metric tons' })).calculatedTCO2e, 92.5);
  assert.equal((await analyze({ customText: '柴油 6,400 L' })).calculatedTCO2e, 16.68);
});

test('MRP keeps the benchmark, compares non-dominated alternatives and can apply the minimum', async () => {
  const result = await request('/mrp/optimize', {});
  assert.equal(result.optimized.totalEmissions, 5468.32);
  assert.equal(result.candidateCount, 273);
  assert.equal(result.lowestCost.totalLandedCostNTD, 151239597);
  const points = result.paretoFrontier;
  for (let i = 1; i < points.length; i++) {
    assert.ok(points[i].emissions > points[i - 1].emissions);
    assert.ok(points[i].totalLandedCostNTD < points[i - 1].totalLandedCostNTD);
  }
  const { weight, greenPowerPct } = result.lowestCost;
  const applied = await request('/mrp/optimize', { carbonWeight: weight, greenPowerPct });
  assert.equal(applied.optimized.totalLandedCostNTD, result.lowestCost.totalLandedCostNTD);
  await request('/mrp/optimize', { etsPrice: 'invalid' }, 400);
});

test('CSV and JSON match current settings including zero, extremes and fractional allocations', async () => {
  for (const params of [{}, { carbonWeight: 0, greenPowerPct: 0 }, { carbonWeight: 55, greenPowerPct: 35 },
    { carbonWeight: 100, greenPowerPct: 60, etsPrice: 150 }, { etsPrice: 60, fxRate: 32.7 }]) {
    const result = await request('/mrp/optimize', params);
    const path = '/mrp/export-cbam?' + new URLSearchParams(params);
    const json = await request(path + '&format=json');
    assert.deepEqual(json.products, result.skuPreview);
    assert.deepEqual(json.params, result.params);
    const csv = await fetch(base + path + '&format=csv').then(r => r.text());
    const rows = csv.trim().split('\r\n').slice(1).map(row => row.split(',').slice(-2).map(Number));
    assert.deepEqual(rows, json.products.map(p => [p.annualEmissions, p.cbamNTD]));
    assert.equal(Number(rows.reduce((sum, [tons]) => sum + tons, 0).toFixed(2)), result.optimized.totalEmissions);
    assert.equal(rows.reduce((sum, [, cost]) => sum + cost, 0), result.optimized.cbamCostNTD);
  }
});

test('ERP preview validates every row and confirm rechecks concurrent changes', async () => {
  const header = 'erpDocNo,date,docType,sku,quantity,unitEmission,amountNTD,counterparty\n';
  const a = 'T-001,2026-02-01,PO,SKU-BOLT-M12,2,1.58,10000,"Company, Ltd."\n';
  const b = 'T-002,2026-02-02,WO,SKU-BOLT-M12,2,0.19,2500,工廠\n';
  async function preview(csv, status) {
    const res = await fetch(base + '/erp/preview', { method: 'POST', body: header + csv });
    const json = await res.json();
    assert.equal(res.status, status, JSON.stringify(json));
    return json;
  }
  const before = await request('/ledger');
  await preview(a + b.replace('0.19', '-1'), 400);
  await preview(a + a, 409);
  const { importId, entries } = await preview(a + b, 200);
  assert.equal(entries[0].counterparty, 'Company, Ltd.');
  assert.deepEqual(await request('/ledger'), before);
  await request('/ledger/entries', { ...transaction, erpDocNo: 'T-002' }, 201);
  await request('/erp/confirm', { importId }, 409);
  assert.equal((await request('/ledger')).trialBalance.entryCount, before.trialBalance.entryCount + 1);
  const retry = await preview(a, 200);
  await request('/erp/confirm', { importId: retry.importId }, 201);
  await request('/erp/confirm', { importId: retry.importId }, 409);
});

test('reviewed amount is retained and images must use supported formats', async () => {
  const amount = 745;
  const result = await analyze({ customText: '用電 200 kWh', verifiedAmount: amount, viaOCR: true });
  assert.equal(result.amountNTD, amount);
  assert.equal((await approve(result)).entry.financialEntry.amountNTD, amount);
  await analyze({ customText: '用電 200 kWh', verifiedAmount: -1 }, 400);
  await request('/copilot/ocr', { invalid: true }, 400);
});

test('audit, reference versions and idempotent reversals cover both ledgers', async () => {
  const before = await request('/dashboard');
  const body = { ...transaction, erpDocNo: 'AUDIT-01', batchId: 'A-1', facility: '岡山',
    factorVersion: 'test-v1', factorSource: '測試', idempotencyKey: 'audit-key-01' };
  const { entry, trialBalance } = await request('/ledger/entries', body, 201);
  assert.equal(trialBalance.traceability.byFacility['岡山'], 39.5);
  assert.equal(entry.activity.factorVersion, 'test-v1');
  assert.equal((await request('/ledger/entries', body)).duplicate, true);
  await request('/ledger/entries', { ...body, quantity: 10 }, 409);
  const path = `/ledger/entries/${entry.id}/reverse`;
  const reason = { reason: '重複請購', idempotencyKey: 'reverse-key-01' };
  const result = await request(path, reason, 201);
  assert.equal(result.entry.financialEntry.creditAcc, entry.financialEntry.debitAcc);
  assert.equal(result.entry.carbonEntry.debitAcc, entry.carbonEntry.creditAcc);
  assert.equal(result.trialBalance.traceability.byBatch['A-1'], 0);
  assert.equal(result.trialBalance.financialDiff, 0);
  assert.equal((await request(path, reason)).duplicate, true);
  await request(path, { reason: 'again' }, 409);
  await request(`/ledger/entries/${result.entry.id}/reverse`, { reason: 'again' }, 409);
  assert.deepEqual((await request('/dashboard')).monthlyTrajectory, before.monthlyTrajectory);
  const audit = await request('/audit?limit=2');
  assert.equal(audit.entries[0].action, 'REVERSE');
  assert.equal(audit.entries[0].previousHash, audit.entries[1].hash);
  assert.ok((await request('/reference-data')).regulations.length);
});

test('annual lots share approvals, deduplication, reversal and audit with the main ledger', async () => {
  const before = await request('/dashboard');
  const initial = await request('/lab/state');
  const lot = { raw: 'PO-ANNUAL M12 PO 1450 t 1.2', confirm: true, reviewer: 'QA', id: 'PO-ANNUAL' };
  await request('/lab/approve', lot);
  await request('/ledger/entries', { ...transaction, erpDocNo: 'po-annual' }, 409);
  const next = await request('/lab/state');
  assert.equal(next.bom[0].pcf.toFixed(2), '1.76');
  assert.equal(next.entries[0].financialEntry.amountNTD, 34200 * 1450);
  const e = (await request('/ledger')).entries[0];
  assert.equal(e.erpDocNo, lot.id);
  assert.equal(e.traceability.sku, 'SKU-BOLT-M12');
  assert.equal((await request('/dashboard')).kpis.scope3, before.kpis.scope3 + 1740);
  await request(`/ledger/entries/${e.id}/reverse`, { reason: '年度批次退回' }, 201);
  const reversed = await request('/lab/state');
  assert.deepEqual(reversed.bom, initial.bom);
  assert.deepEqual(reversed.entries, initial.entries);
  assert.deepEqual((await request('/dashboard')).kpis, before.kpis);
  await request('/lab/approve', lot, 409);
  assert.equal((await request('/audit?limit=1')).entries[0].details.originalId, e.id);
});

test('annual batch rolls back on a shared duplicate, preserves physical units and excludes SO from inventory', async () => {
  const csv = 'id,sku,type,qty,unit,factor\nFO-A,S45C,FO,500,L,2.606\nWO-A,AL6061,WO,10000,kWh,0.474\nSO-A,M12,SO,5,t,1.5';
  const prior = await request('/dashboard');
  const batch = { csv, confirm: true, reviewer: 'QA' };
  await request('/lab/batch', { ...batch, csv: csv.replace('SO-A', 'PO-TEST') }, 409);
  assert.equal((await request('/ledger')).trialBalance.entryCount, prior.trialBalance.entryCount);
  assert.equal((await request('/lab/batch', batch)).count, 3);
  const { kpis } = await request('/dashboard');
  assert.equal(kpis.scope1, prior.kpis.scope1 + 1.30);
  assert.equal(kpis.scope2, prior.kpis.scope2 + 4.74);
  assert.equal(kpis.scope3, prior.kpis.scope3);
  const state = await request('/lab/export');
  assert.equal(state.plan.feasible.length, 2592);
  assert.equal(state.bom[2].layers[2], 1.303 / 534);
});

test('model exports include the factor versions and reject invalid fee settings', async () => {
  const result = await request('/mrp/export-cbam?format=json');
  assert.equal(result.modelDisclosure.factorSources.length, 5);
  assert.equal(result.declarationReady, false);
  await request('/taiwan-fee/calculate', { leakageFactor: 5 }, 400);
  await request('/taiwan-fee/calculate', { highCarbonLeakage: 'false' }, 400);
});

test('existing SQLite entries get a baseline and later changes fail audit verification', () => {
  const { DatabaseSync } = require('node:sqlite');
  const { openAudit } = require('./audit');
  const db = new DatabaseSync(':memory:');
  try {
    db.exec('CREATE TABLE posted_entries(seq INTEGER PRIMARY KEY, doc_no TEXT, payload TEXT)');
    db.prepare('INSERT INTO posted_entries VALUES (1208, ?, ?)').run('OLD', JSON.stringify({
      id: 'CL-2026-1208', erpDocNo: 'OLD', postedAt: new Date().toISOString()
    }));
    assert.equal(openAudit(db).history(10).entries[0].action, 'BASELINE');
    db.exec("UPDATE posted_entries SET payload = payload || ' '");
    assert.throws(() => openAudit(db), /稽核失敗/);
  } finally {
    db.close();
  }
});

test('a fresh server instance restores confirmed entries and rejects replays', async t => {
  const fs = require('node:fs');
  const path = require('node:path');
  const folder = fs.mkdtempSync(path.join(require('node:os').tmpdir(), 'carbonledger-test-'));
  const previous = process.env.CARBON_DB;
  process.env.CARBON_DB = path.join(folder, 'test.sqlite');
  t.after(() => {
    process.env.CARBON_DB = previous;
    for (const file of fs.readdirSync(folder)) fs.unlinkSync(path.join(folder, file));
    fs.rmdirSync(folder);
  });
  for (let iteration = 0; iteration < 2; iteration++) {
    delete require.cache[require.resolve('./server')];
    const fresh = require('./server');
    await new Promise(resolve => fresh.listen(0, '127.0.0.1', resolve));
    const url = `http://127.0.0.1:${fresh.address().port}/api`;
    try {
      const preview = await fetch(url + '/erp/preview', {
        method: 'POST', body: fs.readFileSync(path.join(__dirname, 'public', 'erp-template.csv'))
      });
      assert.equal(preview.status, iteration ? 409 : 200);
      if (!iteration) {
        const { importId } = await preview.json();
        const confirmed = await fetch(url + '/erp/confirm', { method: 'POST', body: JSON.stringify({ importId }) });
        assert.equal(confirmed.status, 201);
      }
      const dashboard = await fetch(url + '/dashboard').then(r => r.json());
      assert.equal(dashboard.baseline.newPostedTCO2e, 44.4);
      assert.equal(dashboard.trialBalance.entryCount, 10);
    } finally {
      await new Promise(resolve => fresh.close(resolve));
    }
  }
});
