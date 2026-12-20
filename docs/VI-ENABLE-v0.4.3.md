# GEWU VI enablement v0.4.3-rc1

授权：小韦于 2026-12-20 17:37 在「正加速·格物」指示“@所有人 所有文件，启用VI”；VI 母版由运营负责人于 17:28 在同群发布。

## 范围

- 将站点头部替换为 VI 母版对应的双圆角九宫格、朱红中心块、分隔线与“格物 / GEWU”双层字标。
- 为 `gewu.html` 与 `index.html` 增加内联 SVG favicon 和 `theme-color`。
- 归档母版 PNG 与可编辑 SVG：`assets/gewu-vi-master.png`、`assets/gewu-mark.svg`、`assets/gewu-logo.svg`。
- 不改变报价、RFQ、表单、支付边界、CSP、数据口径或后端行为。

母版 PNG SHA256：`9a62225e292f1bb9cef2de539ba3aae9339163657175023ede767dfd5d1081af`

## 验证

- `python3 scripts/release_gate.py`：RC=0，secret/PII BLOCK 0 / WARN 0，3 段内联 JS 语法通过。
- `python3 verify_site.py`：RC=0。
- XSS E2E：`XSS_E2E_PASS`。
- Playwright/Chromium 桌面 1280×900 与移动 390×844：无横向溢出、无外部请求、无页面错误；截图见交付包。

## 文件哈希

- `gewu.html`：`6e2f5c4766e35506f3258801a102836a15d1e3033ba61209e1474a6c7fe0d2e7`
- `index.html`：`8a9d5bc2f9f560396326d581a48d22aa570f80967ff93bf7f24284fa945d94de`
- `assets/gewu-mark.svg`：`a49570caccdf8f74451f66127ffe5e5c3126d35f2e155ed815d78c4eb7c627d8`
- `assets/gewu-logo.svg`：`2c32e34fef50c7bb7e4c85ca0d187f91989e8e309c9646be26ded6f06d7b4ea3`

## 发布边界

本候选基于线上 `main=f0976056c22e25029bbc8178cdf8255a16414c03`，不包含 PR #3 的 PayPal 改动。合并、Pages 部署和线上 SHA 复核完成前，不称 VI 已上线。
