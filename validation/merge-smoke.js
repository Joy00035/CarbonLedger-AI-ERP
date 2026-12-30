// Optional end-to-end check. Never connect to an existing server or persistent ledger.
process.env.CARBON_DB = ':memory:';
const server = require('../app/server');
const { chromium } = require('playwright');
const assert = require('node:assert/strict');

server.listen(0, '127.0.0.1', async () => {
  let browser;
  const errors = [];
  try {
    browser = await chromium.launch({ channel: 'msedge', headless: true });
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
    page.setDefaultTimeout(15000);
    page.on('pageerror', error => errors.push(error.message));
    page.on('response', res => {
      if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`);
    });
    await page.goto('http://127.0.0.1:' + server.address().port);
    await page.waitForSelector('#view-dashboard .card');
    for (const view of ['mrp', 'copilot', 'bom', 'taiwan-fee', 'ledger']) {
      await page.click(`[data-view="${view}"]`);
    }
    await page.fill('#fDocNo', 'PW-MAIN');
    await page.click('#btnPostLedger');
    await page.getByText('PW-MAIN', { exact: true }).first().waitFor();
    await page.click('a[href="/lab/"]');
    await page.waitForSelector('#products table', { state: 'attached' });
    await page.click('#buy');
    await page.click('#milp');
    await page.waitForFunction(() => document.querySelector('#solution').innerText.includes('驗算'),
      undefined, { timeout: 30000 });
    await page.click('#ai');
    await page.click('#read');
    await page.waitForSelector('#sign', { timeout: 90000 });
    await page.fill('#who', 'QA');
    await page.click('#postAI');
    await page.waitForSelector('#journal table');
    await page.click('#shared a');
    await page.click('#auditPanel summary');
    await page.locator('#auditPanel > p').filter({ hasText: 'TX-123' }).first().waitFor();
    await page.click('#auditPanel summary');
    page.once('dialog', dialog => dialog.accept('驗證沖銷'));
    const row = page.locator('tr').filter({ hasText: 'TX-123' });
    await row.locator('[data-reverse]').click();
    await row.filter({ hasText: '已沖銷' }).first().waitFor();
    await page.click('a[href="/lab/"]');
    await page.waitForSelector('#products table', { state: 'attached' });
    assert.match(await page.textContent('#journal'), /尚無/);
    assert.deepEqual(errors, []);
    console.log('PASS Edge, MILP, OCR + Qwen, approval, audit, reversal and annual BOM');
  } catch (error) {
    console.error(error, errors);
    process.exitCode = 1;
  } finally {
    await browser?.close();
    server.close();
  }
});
