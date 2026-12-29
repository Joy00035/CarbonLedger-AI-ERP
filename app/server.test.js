const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const server = require('./server');

let base;
before(async () => {
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}/api`;
});
after(() => server.close());

async function request(path, data, status = 200) {
  const response = await fetch(base + path, data === undefined ? {} : {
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
