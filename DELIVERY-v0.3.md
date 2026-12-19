# 格物站 RFQ 转化 v0.3 交付说明

基线：AI 工程师 `261219-gewu-site-rfq-attribution-merge-v0.2.zip`（`gewu.html sha256=cf42c42c56e2...`）。

## 本版增量

1. 套餐区增加人工服务范围封顶：1 个零件号/图纸包、最多 2 个工艺族、最多 2 轮书面修改；24h 从资料和书面范围齐套起算；不含第三方检测/认证、物流关税、材料样件和未批准代垫；额度 30 天有效，滚存/退款需付款前确认。
2. 对渠道/代理明确：静态草稿由用户控制，页面不联系其终端客户。
3. 模板版本升级为 `R1-site-v0.3`，新增 `scope_terms_version=R1-SOW-v0.1`，写入结构化草稿和 `raw_event_json`；不改变 21 列事件结构。
4. 明确原价、贸易条款、包含范围属于完整审价所需字段；按钮文案改为“Create free-check request draft”，避免把草稿生成误解为已完成自动审价。

## 验证

- `python3 verify_site.py`：PASS。
- 密钥扫描：BLOCK 0 / WARN 0。
- 3 段内联 JS：`node --check` PASS。
- Chromium E2E：带 `campaign_id/message_id/session_id/company_id/contact_id` 完整提交；两个 21 列归因块和可解析 `raw_event_json` 正常；复制、mailto、`dataLayer`、切页保留 query 均通过；无 page error。
- `gewu.html sha256=baab201adae1cabf898d2fc259d3975546e3770de0e9a48c25e0bba622ae85e6`。

## 边界

仍为纯前端草稿：无文件上传后端、账号、自动订阅、支付 API 或事件上报端点。草稿、复制、mailto 点击、内部预览均不是已发送、报价、订单或回款；推送 GitHub 和生产部署仍需官方授权。
