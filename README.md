# 格物 GEWU · 公开前端

一个能真算的页面：填尺寸，浏览器内跑报价内核，出单价/批价/交期；超出能力边界就拒绝。

- `index.html`　单页，模块加载 `bands.js`
- `bands.js`　　结果区间表（4,860 格死数，六维：材质/板厚/面积/批量/孔数/折弯数）。反推不出费率，这是设计
- `verify_site.py`　发布前自检（10 项）

公开层只含报价内核与契约，不含客户图纸、供方价、内核参数文件。

## 线上运行时（可直接调用，无需密钥）

- 英文一页纸：<https://api.gewu-quote.workers.dev/en>
- 对话 / 报价 / 一页纸 / 体检单：`/chat` `/v1/ask` `/card` `/check`
- 接口仓库与 MCP 配置：<https://github.com/Fnhiq23/gewu-quote>
- 本页线上地址：<https://fnhiq23.github.io/gewu-site/>
价格是成本模型区间（L0 ±15%），不是供方锁价，也不是合同价；签核永远留给人。

MIT 只覆盖代码；「格物 / GEWU」名称、水印、内核结构与真实数据不在授权范围。
