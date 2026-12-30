// Capture the integrated UI and verify the figures used in the preliminary proposal.
process.env.CARBON_DB = ':memory:';
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const server = require('../app/server');
const root = path.resolve(__dirname, '..');
const shots = path.join(root, 'assets/screenshots');
const expected = [
  'TX-123 M12 PO 1450 t 1.2', 'TX-234 M12 WO 800000 kWh 0.474',
  'TX-345 S45C FO 500 L 2.606', 'TX-456 AL6061 PO 620 t 4.82'
];
const cents = n => Math.round(n * 100) / 100;

server.listen(0, '127.0.0.1', async () => {
  let browser;
  try {
    const url = 'http://127.0.0.1:' + server.address().port;
    const api = async (route, data) => {
      const r = await fetch(url + route, data && { method: 'POST',
        headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
      const result = await r.json();
      assert.ok(r.ok, result.error);
      return result;
    };
    const { kpis, monthlyTrajectory } = await api('/api/dashboard');
    const { items } = await api('/api/bom');
    const { baseline, optimized, savings, lowestCost, candidateCount } = await api('/api/mrp/optimize', {});
    for (const key of ['scope1', 'scope2', 'scope3', 'total']) {
      assert.equal(monthlyTrajectory.reduce((n, r) => n + r[key], 0), key === 'total' ? 20950 : kpis[key]);
    }
    const revenue = items.reduce((n, s) => n + s.euAnnualTons * s.unitPriceNTD, 0);
    const margins = [];
    for (const [key, tons] of [['default', 10663.30], ['actual', 7922.68], ['optimized', 5468.32]]) {
      assert.equal(cents(items.reduce((n, s) => n + s.euAnnualTons * s.pcf[key], 0)), tons);
      const profit = items.reduce((n, s) => n + s.euAnnualTons * (s.unitPriceNTD - s.baseMfgCostNTD -
        (key === 'optimized' ? s.greenOptCostDeltaNTD : 0) - Math.round(s.pcf[key] * 2975)), 0);
      margins.push(cents(profit * 100 / revenue));
    }
    assert.deepEqual([kpis.avgCarbonAdjMarginBefore, kpis.avgCarbonAdjMarginAfter], [margins[0], margins[2]]);
    assert.deepEqual([candidateCount, baseline.totalEmissions, optimized.totalEmissions, lowestCost.weight,
      lowestCost.totalLandedCostNTD, savings.materialPremiumNTD, savings.netLandedSavingVsActualNTD],
      [273, 7922.68, 5468.32, 70, 151239597, 3025905, 4275816]);
    assert.equal(revenue, 315984000);
    assert.deepEqual(margins, [14.54,17.12,18.49]);
    const annual = kpis.cbamInitialCashBenefitNTD / 10000 + kpis.laborSavingNTD / 10000;
    const tco = 240 + 3 * 48;
    const npv = rate => [1, 2, 3].reduce((sum, y) => sum + (annual - 48) / (1 + rate) ** y, -240);
    assert.deepEqual([annual, tco, cents(240 / (annual - 48) * 12), cents(npv(0.06))], [451,384,7.15,837.22]);
    assert.deepEqual([93, 186, annual].map(value => cents((value * 3 / tco - 1) * 100)), [-27.34,45.31,252.34]);
    assert.deepEqual([kpis.roi3YrPct,kpis.paybackMonths,kpis.npv6PctNTD,kpis.irrPct], [252.3,7.2,8372000,158.2]);
    assert.ok(npv(1.5815) > 0 && npv(1.5825) < 0);
    const fees = [];
    for (const highCarbonLeakage of [false, true]) {
      const f = await api('/api/taiwan-fee/calculate', { highCarbonLeakage, emissionsTCO2e: 32000 });
      fees.push(f.tiers.map(t => t.annualFeeNTD));
    }
    assert.deepEqual(fees, [[2100000,700000,350000], [1920000,640000,320000]]);
    const cases = require('../annual-planning/validation/milp.json');
    const solutions = [];
    for (const {price, cap, milp} of cases) {
      const solution = await api('/lab/milp', {price, cap, budget: milp.budget});
      assert.ok(solution.verified);
      assert.ok(Math.abs(solution.score - milp.score) < 0.001);
      solutions.push({price, cap, ...solution});
    }
    assert.equal(solutions.length, 7);
    const budget = solutions.find(x=>x.price === 2975 && x.cap === 40 && x.budget === 3000000);
    assert.deepEqual([budget.s,budget.a,budget.g,budget.cost,budget.emissions], [90,90,0,2989980,4103.038]);
    const lab = await api('/lab/state');
    assert.deepEqual([lab.plan.count,lab.plan.front.length], [2592,164]);
    browser = await chromium.launch({ channel: 'msedge', headless: true });
    const p = await browser.newPage({viewport:{width:1440,height:900},deviceScaleFactor:2});
    p.setDefaultTimeout(20000);
    const errors = [];
    p.on('pageerror', e => errors.push(e.message));
    async function snap(name, selector) {
      await p.evaluate(() => document.fonts.ready);
      const opt = {path: path.join(shots, name + '.png'), animations: 'disabled'};
      if (selector) await p.locator(selector).screenshot(opt);
      else await p.screenshot(opt);
    }
    const view = name => p.click('[data-view="' + name + '"]');
    await p.goto(url);
    await p.waitForSelector('#view-dashboard .card');
    await snap('ss01_dashboard');
    for (const [name, file] of [['bom','ss03_bom_pcf'],['copilot','ss04_ai_copilot'],['mrp','ss05_green_mrp'],['taiwan-fee','ss06_taiwan_carbon_fee']]) {
      await view(name);
      await snap(file);
    }
    await view('ledger');
    await p.click('#erpPanel > summary');
    await p.setInputFiles('#erpFile',path.join(root,'app/public/erp-template.csv'));
    await p.waitForSelector('#erpConfirm', {state:'visible'});
    await snap('ss07_import','#erpPanel');
    await p.click('a[href="/lab/"]');
    await p.waitForSelector('#products table',{state:'attached'});
    await p.click('#buy');
    await p.click('#milp');
    await p.waitForFunction(()=>document.querySelector('#solution').innerText.includes('驗算'));
    await snap('ss08_milp','#sourcing');
    await p.click('#ai');
    const outcomes = [];
    for (const [i, value] of ['123','234','345','456','567'].entries()) {
      await p.selectOption('#sample',value);
      await p.waitForFunction(()=>document.querySelector('#scan').naturalWidth>0);
      const response = p.waitForResponse(r=>r.url().endsWith('/agents'),{timeout:95000});
      await p.click('#read');
      const result = await (await response).json();
      if (i < 4) {
        assert.equal(result.raw,expected[i]);
        await p.waitForSelector('#sign');
      } else {
        assert.ok(result.blocked);
        await p.waitForFunction(()=>document.querySelector('#trace').innerText.includes('已攔截'));
        await snap('ss10_blocked','#lab');
      }
      outcomes.push(result.raw || result.blocked);
      if (i === 0) {
        await p.fill('#who','QA');
        await snap('ss09_ai','#lab');
        await p.click('#postAI');
        await p.waitForSelector('#journal table');
        await snap('ss11_annual','#ledger');
        await p.click('#home');
        await snap('ss12_margin','#overview');
        await p.click('#ai');
      }
    }
    const after = await api('/lab/state');
    const m12 = [lab, after].map(d=>[cents(d.bom[0].pcf),cents(d.bom[0].margin)]);
    assert.equal(cents(after.bom.reduce((n, p) => n + p.tons * p.pcf, 0)), 7371.68);
    assert.deepEqual(m12, [[2.14,17.48],[1.76,18.64]]);
    assert.equal((await api('/api/dashboard')).kpis.liveTotalEmissions,22690);
    await p.click('#shared a');
    await p.waitForSelector('[data-reverse]');
    await snap('ss02_carbon_ledger');
    p.once('dialog',d=>d.accept('年度批次退回覆核'));
    await p.locator('tr').filter({hasText:'TX-123'}).locator('[data-reverse]').click();
    await p.locator('tr').filter({hasText:'已沖銷'}).first().waitFor();
    await p.waitForSelector('#toast.hidden', {state:'attached'});
    await p.setViewportSize({width:1440,height:1440});
    await p.click('#auditPanel > summary');
    await p.locator('#auditPanel').evaluate(el => el.scrollIntoView({block:'center'}));
    await snap('ss13_audit','#auditPanel');
    assert.deepEqual((await api('/lab/state')).bom,lab.bom);
    assert.equal((await api('/api/dashboard')).kpis.liveTotalEmissions,20950);
    assert.deepEqual(errors,[]);
    const record = {revenue,margins,m12,baseline,optimized,savings,lowestCost,fees,outcomes,solutions};
    fs.writeFileSync(path.join(__dirname, 'proposal-results.json'),JSON.stringify(record,null,2)+'\n');
    console.log('PASS 13 screenshots, five OCR cases, seven MILP cases, ledger and reversal', revenue,margins,m12);
  } catch(error) {
    console.error(error);
    process.exitCode = 1;
  } finally {
    await browser?.close();
    server.close();
  }
});
