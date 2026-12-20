const { chromium } = require('playwright');

const EXEC = process.env.CHROMIUM_PATH || '/usr/local/bin/chromium';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8147/gewu.html';
const OUT_KEY = 'gewu_rfq_draft_output_v1';
const IN_KEY = 'gewu_rfq_inputs_v1';

async function freshContext(browser, width = 390) {
  const context = await browser.newContext({
    viewport: { width, height: 844 },
    isMobile: width < 500,
    hasTouch: width < 500,
  });
  await context.addInitScript(() => {
    localStorage.setItem('gw_lang', 'en');
    window.__restored = [];
    window.addEventListener('gewu:rfq_draft_restored', (e) => window.__restored.push(e.detail));
  });
  const page = await context.newPage();
  const errors = [];
  const requests = [];
  page.on('pageerror', (error) => errors.push(`pageerror: ${error.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });
  page.on('request', (req) => {
    if (/^https?:/.test(req.url())) requests.push(req.url());
  });
  const url = new URL(BASE);
  url.hash = 'submit';
  await page.goto(url.toString(), { waitUntil: 'networkidle', timeout: 45000 });
  return { context, page, errors, requests };
}

async function fillMinimum(page) {
  await page.fill('#rfqName', 'Restore Buyer');
  await page.fill('#rfqEmail', 'restore@example.com');
  await page.fill('#rfqMessage', 'Need DFM review for a 304 bracket rev C, 100 pcs.');
  await page.check('#rfqConsent');
  await page.waitForTimeout(120);
}

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EXEC });
  const result = { steps: [] };

  // Scenario 1: generated draft survives reload and can be cleared.
  const a = await freshContext(browser, 390);
  await fillMinimum(a.page);
  await a.page.locator('#rfqDraftBtn').click();
  await a.page.waitForSelector('#rfqDraft.ready', { state: 'visible', timeout: 5000 });
  const draftBefore = await a.page.locator('#rfqDraft').inputValue();
  const hrefBefore = await a.page.locator('#rfqDraftMailLink').getAttribute('href');
  const storedBefore = await a.page.evaluate((k) => localStorage.getItem(k), OUT_KEY);
  if (!storedBefore) throw new Error('generated draft was not persisted');
  result.steps.push('generated-and-persisted');

  await a.page.reload({ waitUntil: 'networkidle', timeout: 45000 });
  await a.page.waitForSelector('#rfqDraft', { state: 'visible', timeout: 5000 });
  const draftAfter = await a.page.locator('#rfqDraft').inputValue();
  const hrefAfter = await a.page.locator('#rfqDraftMailLink').getAttribute('href');
  const restoredEvents = await a.page.evaluate(() => window.__restored);
  if (draftAfter !== draftBefore) throw new Error('draft text changed after reload');
  if (hrefAfter !== hrefBefore) throw new Error('mailto link changed after reload');
  const ev0 = restoredEvents[0] || {};
  const effectiveOk = ev0.effective_rfq === false || ev0.effective_rfq === 'false';
  if (!restoredEvents.length || !effectiveOk || ev0.quote_id !== '') {
    throw new Error(`bad restored event: ${JSON.stringify(restoredEvents)}`);
  }
  result.steps.push('reload-restored');
  result.restoredLength = draftAfter.length;

  a.page.once('dialog', (d) => d.accept());
  await a.page.locator('#rfqClearDraftBtn').click();
  await a.page.waitForSelector('#rfqDraft', { state: 'hidden', timeout: 5000 });
  const keysAfterClear = await a.page.evaluate(([k1, k2]) => [localStorage.getItem(k1), localStorage.getItem(k2)], [IN_KEY, OUT_KEY]);
  const mailCount = await a.page.locator('#rfqDraftMailLink').count();
  if (keysAfterClear[0] !== null || keysAfterClear[1] !== null) throw new Error('clear did not remove local keys');
  if (mailCount !== 0) throw new Error('generated mailto link was not removed on clear');
  result.steps.push('cleared');
  if (a.errors.length) throw new Error(a.errors.join('\n'));
  const external = a.requests.filter((u) => {
    try { const h = new URL(u).hostname; return h !== '127.0.0.1' && h !== 'localhost'; } catch { return true; }
  });
  if (external.length) throw new Error(`unexpected external requests: ${external.join(', ')}`);
  await a.context.close();

  // Scenario 2: a stale/tampered draft signature is discarded, not restored.
  const b = await freshContext(browser, 390);
  await fillMinimum(b.page);
  await b.page.locator('#rfqDraftBtn').click();
  await b.page.waitForSelector('#rfqDraft.ready', { state: 'visible', timeout: 5000 });
  await b.page.evaluate((k) => {
    const raw = JSON.parse(localStorage.getItem(k));
    raw.sig = 'deadbeef';
    localStorage.setItem(k, JSON.stringify(raw));
  }, OUT_KEY);
  await b.page.reload({ waitUntil: 'networkidle', timeout: 45000 });
  await b.page.waitForTimeout(300);
  const staleVisible = await b.page.locator('#rfqDraft').isVisible();
  const staleKey = await b.page.evaluate((k) => localStorage.getItem(k), OUT_KEY);
  const nameKept = await b.page.inputValue('#rfqName');
  if (staleVisible) throw new Error('tampered draft was shown');
  if (staleKey !== null) throw new Error('tampered draft key was not removed');
  if (nameKept !== 'Restore Buyer') throw new Error('input autosave should still restore fields');
  result.steps.push('stale-signature-discarded');
  if (b.errors.length) throw new Error(b.errors.join('\n'));
  await b.context.close();

  // 320px no horizontal overflow.
  const m = await freshContext(browser, 320);
  const overflow = await m.page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    bodyScrollWidth: document.body.scrollWidth,
  }));
  if (overflow.scrollWidth > 321 || overflow.bodyScrollWidth > 321) {
    throw new Error(`320px overflow: ${JSON.stringify(overflow)}`);
  }
  if (m.errors.length) throw new Error(m.errors.join('\n'));
  result.mobile320 = overflow;
  await m.context.close();

  console.log(JSON.stringify(result, null, 2));
  console.log('RFQ_DRAFT_RESTORE_E2E_PASS');
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
