const { chromium } = require('playwright');

const EXEC = process.env.CHROMIUM_PATH || '/usr/local/bin/chromium';
const BASE = process.env.BASE_URL || 'http://127.0.0.1:8153/gewu.html';
const OUT_KEY = 'gewu_rfq_draft_output_v1';
const IN_KEY = 'gewu_rfq_inputs_v1';

async function freshContext(browser, width = 390) {
  const context = await browser.newContext({
    viewport: { width, height: 844 },
    isMobile: width < 500,
    hasTouch: width < 500,
  });
  await context.grantPermissions(['clipboard-read', 'clipboard-write']);
  await context.addInitScript(() => localStorage.setItem('gw_lang', 'zh'));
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
  await page.fill('#rfqName', '可读预览买家');
  await page.fill('#rfqEmail', 'preview@example.com');
  await page.fill('#rfqMessage', '需要 304 支架 REV C 的 DFM 复核，100 件。\n第二行说明公差和交期。');
  await page.check('#rfqConsent');
  await page.waitForTimeout(120);
}

function externalRequests(requests) {
  return requests.filter((u) => {
    try {
      const host = new URL(u).hostname;
      return host !== '127.0.0.1' && host !== 'localhost';
    } catch {
      return true;
    }
  });
}

(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: EXEC });
  const result = { steps: [] };

  const a = await freshContext(browser, 390);

  const footerCode = await a.page.evaluate(() => {
    const email = document.querySelector('[data-html="rfq2_foot_email_html"]');
    const mapping = document.querySelector('[data-html="rfq2_foot_mapping_html"]');
    return {
      emailCodeCount: email ? email.querySelectorAll('code').length : -1,
      mappingCodeCount: mapping ? mapping.querySelectorAll('code').length : -1,
      emailText: email ? email.textContent : '',
      mappingText: mapping ? mapping.textContent : '',
      attributedCodeEscaped: window.gwSafeHtml('<code onclick="alert(1)">x</code>'),
    };
  });
  if (footerCode.emailCodeCount !== 1 || footerCode.mappingCodeCount < 3) {
    throw new Error(`footer code elements were not rendered: ${JSON.stringify(footerCode)}`);
  }
  if (footerCode.emailText.includes('<code>') || footerCode.mappingText.includes('<code>')) {
    throw new Error('literal <code> tags are visible in data-html footers');
  }
  if (!footerCode.attributedCodeEscaped.includes('&lt;code onclick=')) {
    throw new Error('code attributes must remain escaped');
  }

  await fillMinimum(a.page);
  await a.page.locator('#rfqDraftBtn').click();
  await a.page.waitForSelector('#rfqDraft.ready', { state: 'visible', timeout: 5000 });
  await a.page.waitForSelector('#rfqReadablePreview:not([hidden])', { state: 'visible', timeout: 5000 });

  const title = await a.page.locator('#rfqPreviewTitle').innerText();
  const previewText = await a.page.locator('#rfqPreviewBody').innerText();
  const draftBefore = await a.page.locator('#rfqDraft').inputValue();
  if (!title.includes('中文可读预览')) throw new Error(`unexpected preview title: ${title}`);
  for (const token of ['回复邮箱', '需求描述', 'preview@example.com', '第二行说明公差和交期', '联系同意', '已同意']) {
    if (!previewText.includes(token)) throw new Error(`preview missing ${token}:\n${previewText}`);
  }
  if (previewText.includes('GEWU_ATTRIBUTION_V1')) {
    throw new Error('human preview leaked machine attribution block');
  }
  for (const token of ['contact_email=preview@example.com', 'message=', '--- GEWU_ATTRIBUTION_V1 ---', 'effective_rfq=false']) {
    if (!draftBefore.includes(token)) throw new Error(`machine draft missing ${token}`);
  }
  result.steps.push('zh-preview-and-english-machine-draft');

  await a.page.locator('#rfqCopyBtn').click();
  await a.page.waitForTimeout(200);
  const copied = await a.page.evaluate(() => navigator.clipboard.readText());
  if (copied !== draftBefore) {
    throw new Error(`clipboard must remain exact English draft. copied length=${copied.length}, draft length=${draftBefore.length}`);
  }
  result.steps.push('copy-remains-machine-original');

  await a.page.reload({ waitUntil: 'networkidle', timeout: 45000 });
  await a.page.waitForSelector('#rfqDraft', { state: 'visible', timeout: 5000 });
  await a.page.waitForSelector('#rfqReadablePreview:not([hidden])', { state: 'visible', timeout: 5000 });
  const draftAfter = await a.page.locator('#rfqDraft').inputValue();
  const previewAfter = await a.page.locator('#rfqPreviewBody').innerText();
  if (draftAfter !== draftBefore) throw new Error('machine draft changed after reload');
  if (!previewAfter.includes('preview@example.com') || !previewAfter.includes('第二行说明公差和交期')) {
    throw new Error('readable preview did not restore multiline content');
  }
  result.steps.push('preview-restored-after-reload');

  a.page.once('dialog', (dialog) => dialog.accept());
  await a.page.locator('#rfqClearDraftBtn').click();
  await a.page.waitForSelector('#rfqReadablePreview', { state: 'hidden', timeout: 5000 });
  const keys = await a.page.evaluate(([k1, k2]) => [localStorage.getItem(k1), localStorage.getItem(k2)], [IN_KEY, OUT_KEY]);
  if (keys[0] !== null || keys[1] !== null) throw new Error('clear did not remove saved draft keys');
  result.steps.push('preview-cleared');

  const external = externalRequests(a.requests);
  if (external.length) throw new Error(`unexpected external requests: ${external.join(', ')}`);
  if (a.errors.length) throw new Error(a.errors.join('\n'));
  await a.context.close();

  const m = await freshContext(browser, 320);
  await fillMinimum(m.page);
  await m.page.locator('#rfqDraftBtn').click();
  await m.page.waitForSelector('#rfqReadablePreview:not([hidden])', { state: 'visible', timeout: 5000 });
  const overflow = await m.page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    bodyScrollWidth: document.body.scrollWidth,
  }));
  if (overflow.scrollWidth > 321 || overflow.bodyScrollWidth > 321) {
    throw new Error(`320px overflow with preview: ${JSON.stringify(overflow)}`);
  }
  if (m.errors.length) throw new Error(m.errors.join('\n'));
  result.mobile320 = overflow;
  await m.page.screenshot({ path: process.env.SHOT_PATH || 'readable-preview-320.png', fullPage: false });
  await m.context.close();

  console.log(JSON.stringify(result, null, 2));
  console.log('RFQ_READABLE_PREVIEW_E2E_PASS');
  await browser.close();
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
