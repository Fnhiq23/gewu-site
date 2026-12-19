# 格物 GEWU · 公开前端

一个能真算的页面：填尺寸，浏览器内跑报价内核，出单价/批价/交期；超出能力边界就拒绝。

## 这个仓里有什么

| 文件 | 说明 |
|---|---|
| `gewu.html` | 唯一对外页面。四大门：**01 报价 / 02 造物 / 03 核价 / 04 凭什么**；03 内含 R1 人工审价 RFQ 草稿表单。单文件自包含，18 语，无第三方脚本、无水印、无广告 |
| `index.html` | 仅做跳转，指向 `gewu.html` |
| `samples.json` | 9 条实测样本（输入→区间），供第三方复算比对 |
| `verify_site.py` | 发布前自检；校验内联 BANDS、HTML、RFQ 草稿边界和私有费率字段 |
| `NOTICE.md` | 许可边界：只示范怎么调，不公开怎么算 |

## 公开层不包含

客户图纸、供方价、成本模型参数文件、内部文档、任何凭据。价格一律输出为区间（L0 ±15%）+ 动因 + 假设清单，不含费率。

## R1 RFQ 草稿边界

03 页的 RFQ 表单只在浏览器生成邮件/CRM 结构化草稿和 `mailto:` 链接，不上传图纸、不创建账号、不接自动订阅或支付 API。`queue_status=draft_ready` 不等于已发送；真实触达以邮件 `Message-ID`/发送日志为准，回款以交易号、金额、币种、完成状态和到账凭证为准。

`R1-site-v0.3` 增加测试套餐范围封顶（零件号/图纸族、工艺族、修改轮次、24h 起算条件、排除费用和额度有效期），并在草稿中记录 `scope_terms_version=R1-SOW-v0.1`；这些是人工服务测试边界，不是自动订阅合同。

## v0.3.1 归因

RFQ 草稿末尾输出 `lead_created` 与 `quote_request_submitted` 两个 `GEWU_ATTRIBUTION_V1` 块，字段集合与 `quote_events.csv` 的 21 列一致；联系人邮箱、客户类型、原价/贸易条款和缺失资料等放在 `raw_event_json`。页面同时保留 `dataLayer` 事件：`rfq_form_view→page_view`、`rfq_mailto_clicked→mailto_click`、`rfq_draft_copied→copy_text`、未知行为→`other`。当前没有事件上报端点，草稿未发送前不会进入 pipeline；正式跑数仍按 `import` 发信/回信 → `import-events` → `reconcile`。

## 自检

```bash
python3 verify_site.py
```
