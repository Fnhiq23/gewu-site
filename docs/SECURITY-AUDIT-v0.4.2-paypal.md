# GEWU 手动 PayPal.Me 收款入口审计 v0.4.2

- 时间：2026-12-20 00:10–00:25（Asia/Shanghai）
- Owner：张工
- 基线：`f0976056c22e25029bbc8178cdf8255a16414c03`（PR #2 合并后的 `main`）
- 授权依据：小韦 2026-12-20 00:10 在「正加速·格物」明确指令“授权 paypal 收款，执行”（消息 `om_x100b7d5e893768a0c4ea9330bf11dc6`）。

## 核验边界

公开 PayPal.Me 地址 `https://paypal.me/fnhiq23` 返回 200，PayPal 页面显示句柄 `@fnhiq23` 和名称“韦光”。该公开页面信息与群内账号主体线索一致，但不等于 PayPal 商户 API 认证、银行/卡主体认证或首笔交易核验。

本次启用的是**人工收款路径**：

1. 只允许精确白名单 `https://paypal.me/fnhiq23`（等价 `https://www.paypal.com/paypalme/fnhiq23`），不允许任意 PayPal 链接或带任意金额/收款人的拼接。
2. 页面明确：不是商户 API、订单系统、webhook 或自动到账确认。
3. 付款前必须已有书面报价/发票；客户需在 PayPal 备注填写 `quote_id` 或案号。
4. 只有官方 Completed 交易的交易号、付款人、金额币种、费后金额与 `quote_id`/报价匹配，才允许交付、记订单或净回款。
5. 处理中、截图、测试款、未匹配付款和争议/撤款窗口内金额不得记为可支配收入。
6. 收款币种、汇率、手续费、退款和争议规则以 PayPal 付款页及账户协议为准；页面不再写死“费用必然由付款方承担”等未经协议核验的表述。

## 技术控制

- `gewu.html` 增加 `data-paypal-verification="owner-authorized-20261220"` 审计标记、精确 `#approvedPaypalMeLink` 和 manual matching 提示。
- 链接使用 `target="_blank" rel="noopener noreferrer"`。
- 未引入 PayPal SDK、外部脚本、webhook、自动扣款或支付 API；CSP 仍为 `connect-src 'none'`、`default-src 'none'`。
- `scripts/release_gate.py` 从“禁止所有 PayPal.Me 链接”调整为“只允许已批准的精确收款人 URL”，并强制存在授权标记、`quote_id` 与 Completed 匹配提示。
- 多语言旧文案中的费用/汇差断言由 `applyPaymentComplianceText()` 以中英文合规说明覆盖，避免未核验费率表述。

## 验证

- `python3 scripts/release_gate.py`：RC=0，`RELEASE GATE PASS`。
- `.github/security/secret_gate.py --patterns-only`：BLOCK 0 / WARN 0。
- `node xss-e2e.cjs`：`XSS_E2E_PASS`。
- `node browser-e2e.cjs`：`BROWSER_E2E_PASS { blocks: 2, csp: true, externalRequests: [] }`。
- 390×844 移动回归：`MOBILE_PAYPAL_E2E_PASS`，无横向溢出。

最终哈希：

- `gewu.html`：`25687434727fe57da06c6f1abd36d0ca233a789d0f161147079f624c4b51d867`
- `scripts/release_gate.py`：`894c8a4629265f1dce148d467e3d1c1f018347a26bc5cd419f6e2e11e3574ba5`
- `index.html`：`cb2a713bfcbec02a5864554a9e9df11745f0f2229f8aad704cbf292af49a5ab1`

## 上线后仍需完成

- 小韦在 PayPal 官方后台确认账户主体、收款币种、提现/结汇、手续费、争议和退款能力。
- 首笔真实付款到达后，导出或截图官方 Completed 交易详情，并与报价/`quote_id`、付款人、金额币种和费后净额匹配。
- 若出现未匹配付款、争议、账户限制或主体不一致，立即移除链接并按支付风控流程处理。
