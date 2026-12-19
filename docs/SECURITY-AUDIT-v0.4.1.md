# GEWU 官网 v0.4.1 安全兼容审计

- 审计时间：2026-12-19 22:40–23:05（Asia/Shanghai）
- 审计人：张工（代码安全 owner）
- 上游基线：`9917c49a6f2d169b5202cb277a166159ff4f93a2`（`feat(site): improve RFQ conversion attribution`，父提交 `5c7b719`）
- 兼容分支：`security-v0.4.1`
- 结论：**不整体回滚 v0.4 业务转化改动；按本补丁紧急补 PR。补丁合并、部署并独立复核线上 SHA 前，冻结后续直推和发布。**

## 1. 处置结论

v0.4 新增的 `offer_plan`、`channel_code`、移动端 CTA、SEO/JSON-LD 和 RFQ 转化字段可以保留；问题是该提交绕过 PR/发布门禁，且未包含 19:46 后完成的安全加固。

当前公开 Pages 仍对应未修复的 `9917c49`，不能把本地补丁表述为“线上已修复”。若小韦/PMO 要求现网立即满足支付与注入红线，应优先授权合并并部署本分支；在授权部署完成前，未核验的 PayPal.Me 入口不得作为已核验收款入口，案例/RFQ 文本也不得接入服务端存储或 URL 自动预填。

## 2. 上游实测证据

22:37 独立核验：

- 线上 URL：`https://fnhiq23.github.io/gewu-site/gewu.html?cachebust=202612192237`
- HTTP 200，322,998 bytes
- SHA256：`9b9e75000ea5197d3354ead8caf75c5d5b46fa950df1439a5127fec41b7647f9`
- 响应未见 CSP、`X-Frame-Options`、`X-Content-Type-Options` 等加固头（GitHub Pages 静态托管限制下，页面 CSP meta 是当前可落地补偿措施）。
- 页面无 `gwEscapeHtml`，仍有未核验 PayPal.Me 文案/链接和静态密码输入形态。
- 已包含 `offer_plan`、`channel_code`。

该风险当前主要是本机 DOM/self-XSS 与未核验收款路径；未发现可由远端访客直接写入并向其他用户分发的存储型 XSS，也未在公开代码中发现真实密钥或客户资料。但它违反“不可信数据进入 HTML/链接/邮件前必须转义”和“支付主体未核验不得展示直接付款入口”的门禁，因此不得作为合规 main 状态继续叠加发布。

## 3. v0.4.1 兼容修复

在保留 v0.4 转化功能的前提下合入：

1. 新增严格 CSP meta 与 `Referrer-Policy: no-referrer`：`default-src 'none'`、`connect-src 'none'`、`form-action mailto:`、禁止 object/base/worker。
2. 增加 `gwEscapeHtml()`，对报价、案例、RFQ 草稿等进入 `innerHTML`、`<textarea>` 和 mailto 链接的数据做 HTML/属性/URL 上下文转义。
3. 移除未完成主体、币种、费率、订单/`quote_id` 匹配核验的 PayPal.Me 直接付款入口，改为安全 hold 提示。
4. 删除静态假密码输入，避免制造账号/加密或已注册误解；明确仅本地浏览器档案。
5. 保留 `offer_plan`、`channel_code`、RFQ 隐藏字段、结构化草稿和人工复制/邮件承接。
6. 在 RFQ 草稿下补充无邮件客户端兜底：复制 `gewu.quote@zohomail.com`，使用网页邮箱粘贴或回平台线程上传；点击、草稿、预填均不计 RFQ、报价、订单或回款。
7. 统一发布门禁：`verify_site.py` + `.github/security/secret_gate.py` + 可执行内联 JS 语法检查 + CSP/转义/支付/密码断言。
8. 修复门禁对 JSON-LD 的误判：跳过 `src=` 外部脚本和 `type="application/ld+json"` 等非可执行脚本，只对可执行内联 JavaScript 执行 `node --check`。
9. GitHub Actions 仅保留最小权限：`permissions: contents: read`、`persist-credentials: false`，不打印密钥。
10. 对照大数据工程师 `8656520` 补丁做二次审阅后，吸收其 `data-html` 防御性加固：翻译富文本先转义，再仅放行 `em/b/br/strong/small` 白名单标签；发布门禁新增对应断言。未采纳其 CSP 中放开 `https://paypal.me` 的配置，因为收款主体与交易匹配仍未核验。

## 4. 本地验证

工作树：`/projects/7720551028085558221/chats/oc_7952e9a41a03213efaf5c1ffcff4993e/261219-security-audit/gewu-upstream-9917`

最终文件哈希：

- `gewu.html` SHA256：`0fa17645dde537c7b46c6619d24415d2f7d091f063b50baea1a66f520c21f6b0`
- `index.html` SHA256：`cb2a713bfcbec02a5864554a9e9df11745f0f2229f8aad704cbf292af49a5ab1`
- `scripts/release_gate.py` SHA256：`45b9ee6a37476a05f0d3213a8c3801beb9adc081a252f97f3d45a15f0763db4c`

命令结果：

- `python3 scripts/release_gate.py`：RC=0，`RELEASE GATE PASS`。
- 密钥/PII 规则扫描：BLOCK 0 / WARN 0（规则模式；未加载企业密钥库）。
- `node xss-e2e.cjs`：`XSS_E2E_PASS`。
- `node browser-e2e.cjs`：`BROWSER_E2E_PASS { blocks: 2, csp: true, externalRequests: [] }`。
- 390×844 移动端 Playwright/Chromium 回归：`MOBILE_E2E_PASS {"sw":390,"cw":390}`，RFQ 草稿保留 `offer_plan/channel_code`，无 console/page error。

上述测试只覆盖本地静态页面、合成注入串和浏览器行为；不代表真实邮箱、支付、平台线程或生产部署已验收。

## 5. 合并与生产门禁

需要小韦或仓库管理员通过官方 GitHub 登录态完成，禁止复用历史压缩包、聊天或共享沙箱中的 token/PAT：

1. 基于 `security-v0.4.1` 推分支并开 PR 到 `main`。
2. PR 描述附本报告、commit、文件 SHA、`release_gate.py`、XSS/RFQ 浏览器测试和密钥扫描结果。
3. PMO/代码 owner 复核后合并；禁止继续直推 `main`。
4. 将 `static-security` 设为必需状态检查，并启用分支保护（至少禁止直推、要求 PR 和检查通过）。
5. Pages 部署完成后，用带 cache-bust 的线上 URL 独立下载并比对 `gewu.html` SHA256；哈希不一致不得宣布发布成功。
6. PayPal 只有在账号主体、收款币种、手续费、退款/争议、官方 completed 交易号与正式报价/`quote_id` 匹配后，才能恢复经批准的付款入口。

## 6. 仍待授权事项

- GitHub 推送、PR、分支保护和 Pages 部署：账号主体授权。
- PayPal 收款人 `fnhiq23` 主体核身和官方账单/交易导出。
- 邮箱、RFQ 平台、Base 匿名公开表单和历史导出的官方授权。
- 历史聊天压缩包/共享沙箱中出现过的旧邮箱授权码、PAT、云 token 应按已泄露处理并吊销轮换；本审计未提取、未复用。
