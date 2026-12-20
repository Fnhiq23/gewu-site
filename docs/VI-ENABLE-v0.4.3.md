# GEWU VI enablement v0.4.3-rc1

授权：小韦于 2026-12-20 17:37 在「正加速·格物」指示“@所有人 所有文件，启用VI”；VI 母版由运营负责人于 17:28 在同群发布。

## 范围

- 对齐运营 17:40 发布的《GEWU VI 启用规范 v1.0》和官方资产包（ZIP SHA256 `eda34d3de5e6c6592f5d3aae35a3eacd0950d751fb028839ecea1ed332d23271`）。
- 将站点头部替换为官方 `gewu-logo-dark.svg` 内联矢量，更新 `index.html` 品牌入口、favicon 和 `theme-color`。
- 归档官方 SVG/CSS/邮件页眉/文档模板/预览与母版：`assets/vi-1.0/`；原始启用包保存在 `docs/vi-1.0/`。
- 不改变报价、RFQ、表单、支付边界、CSP、数据口径或后端行为；历史日志、SHA 证据和已发文件不回改。

## 验证

- `python3 scripts/release_gate.py`：RC=0，secret/PII BLOCK 0 / WARN 0，3 段内联 JS 语法通过。
- `python3 verify_site.py`：RC=0。
- XSS E2E：`XSS_E2E_PASS`。
- Playwright/Chromium 桌面 1280×900 与移动 390×844：无横向溢出、无外部请求、无页面错误；截图见交付包。

## 文件哈希

- `gewu.html`：`5b27e8847f0c45404d9f4e24de7f322db696f601feb58bb8550608e68cb534d1`
- `index.html`：`3e6e222a64885d48724f38b7d7284da5a675d8411c8e700b986cb560a1b1e8f2`
- `assets/vi-1.0/gewu-logo-dark.svg`：`f6db1397df7edc7c2cfa0ce4f9dfdc12f54a42b8004c42fc105eca630d2d825b`
- `assets/vi-1.0/gewu-favicon.svg`：`67f080aaec0e3ef76948ef7cb8b1d200b2f146d57ffe601260584d5ba95bde93`
- 官方启用包 ZIP：`eda34d3de5e6c6592f5d3aae35a3eacd0950d751fb028839ecea1ed332d23271`

## 发布边界

本候选基于线上 `main=f0976056c22e25029bbc8178cdf8255a16414c03`，不包含 PR #3 的 PayPal 改动。合并、Pages 部署和线上 SHA 复核完成前，不称 VI 已上线。
