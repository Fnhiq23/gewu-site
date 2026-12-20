const { chromium } = require('playwright');

const EXEC = process.env.CHROMIUM_PATH || '/usr/local/bin/chromium';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8137/gewu.html';

async function freshPage(browser, width = 390) {
  const context = await browser.newContext({
    viewport: { width, height: 844 },
    isMobile: width < 500,
    hasTouch: width < 500,
  });
  await context.addInitScript(() => localStorage.setItem('gw_lang', 'en'));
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

async function firstJumpTarget(page) {
  return page.locator('#rfqChecklist button.check-jump').first().getAttribute('data-check-target');
}

async function clickFirstJumpAndExpect(page, expectedId) {
  const target = await firstJumpTarget(page);
  if (target !== expectedId) {
    throw new Error(`expected first jump ${expectedId}, got ${target}`);
  }
  await page.locator('#rfqChecklist button.check-jump').first().dispatchEvent('click');
  const activeId = await page.evaluate(() => document.activeElement && document.activeElement.id);
  if (activeId !== expectedId) {
    throw new Error(`click jump focused ${activeId}, expected ${expectedId}`);
  }
}

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EXEC });
  const result = { steps: [] };
  const { context, page, errors, requests } = await freshPage(browser, 390);

  await page.evaluate(() => {
    window.__jumpEvents = [];
    window.__readyEvents = [];
    window.addEventListener('gewu:rfq_check_jump', (event) => {
      window.__jumpEvents.push(event.detail.target);
    });
    window.addEventListener('gewu:rfq_draft_ready', (event) => {
      window.__readyEvents.push(event.detail.target);
    });
  });

  await clickFirstJumpAndExpect(page, 'rfqName');
  await page.fill('#rfqName', 'Test Buyer');
  await page.waitForTimeout(80);
  result.steps.push('name');

  await clickFirstJumpAndExpect(page, 'rfqEmail');
  await page.fill('#rfqEmail', 'buyer@example.com');
  await page.waitForTimeout(80);
  result.steps.push('email');

  await clickFirstJumpAndExpect(page, 'rfqConsent');
  await page.check('#rfqConsent');
  await page.waitForTimeout(80);
  result.steps.push('consent');

  await clickFirstJumpAndExpect(page, 'rfqMessage');
  await page.fill('#rfqMessage', 'Need DFM review for a 304 stainless bracket, revision C, 100 pcs.');
  await page.waitForTimeout(80);
  result.steps.push('description');

  await clickFirstJumpAndExpect(page, 'rfqMaterial');
  await page.fill('#rfqMaterial', '304 SS');
  await page.fill('#rfqQty', '100');
  await page.waitForTimeout(80);
  result.steps.push('material-qty');

  await clickFirstJumpAndExpect(page, 'rfqCurrentPrice');
  await page.fill('#rfqCurrentPrice', '4.80');
  await page.fill('#rfqIncoterms', 'FOB Shanghai');
  await page.fill('#rfqIncludedScope', 'tooling, finish, freight, tax');
  await page.waitForTimeout(120);
  result.steps.push('paid-audit');

  const jumpCount = await page.locator('#rfqChecklist button.check-jump').count();
  if (jumpCount !== 0) {
    const labels = await page.locator('#rfqChecklist button.check-jump').allInnerTexts();
    throw new Error(`expected all checklist items complete, remaining: ${labels.join(' | ')}`);
  }
  const okCount = await page.locator('#rfqChecklist .item.ok').count();
  if (okCount !== 7) throw new Error(`expected 7 ok items, got ${okCount}`);

  const events = await page.evaluate(() => window.__jumpEvents);
  if (events.length !== 6) throw new Error(`expected 6 jump events, got ${events.length}: ${events.join(',')}`);

  await page.locator('#rfqDraftBtn').click();
  await page.waitForSelector('#rfqDraft.ready', { state: 'visible', timeout: 5000 });
  await page.waitForTimeout(80);
  const draftActiveId = await page.evaluate(() => document.activeElement && document.activeElement.id);
  if (draftActiveId !== 'rfqDraft') {
    throw new Error(`expected generated draft to be focused, got ${draftActiveId}`);
  }
  const readyEvents = await page.evaluate(() => window.__readyEvents);
  if (readyEvents.length !== 1 || readyEvents[0] !== 'rfqDraft') {
    throw new Error(`expected one rfqDraft ready event, got ${JSON.stringify(readyEvents)}`);
  }
  const draftLength = await page.locator('#rfqDraft').inputValue().then((v) => v.length);
  if (draftLength < 100) throw new Error(`generated draft too short: ${draftLength}`);
  result.draftReady = { activeId: draftActiveId, events: readyEvents, length: draftLength };

  const external = requests.filter((u) => {
    try {
      const host = new URL(u).hostname;
      return host !== '127.0.0.1' && host !== 'localhost';
    } catch { return true; }
  });
  if (external.length) throw new Error(`unexpected external requests: ${external.join(', ')}`);
  if (errors.length) throw new Error(errors.join('\n'));
  result.events = events;
  result.requestCount = requests.length;
  await page.screenshot({ path: process.env.SHOT_PATH || 'rfq-check-jump-390.png', fullPage: false });
  await context.close();

  const mobile = await freshPage(browser, 320);
  const overflow = await mobile.page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    bodyScrollWidth: document.body.scrollWidth,
  }));
  if (overflow.scrollWidth > 321 || overflow.bodyScrollWidth > 321) {
    throw new Error(`320px horizontal overflow: ${JSON.stringify(overflow)}`);
  }
  if (mobile.errors.length) throw new Error(mobile.errors.join('\n'));
  result.mobile320 = overflow;
  await mobile.context.close();

  console.log(JSON.stringify(result, null, 2));
  console.log('RFQ_CHECK_JUMP_E2E_PASS');
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
