# 格物站发布安全宪法门禁 v0.3.1

小韦 2026-12-19 19:36 在「正加速·格物」要求：全量审计代码发布安全问题、按宪法修正，并把门禁列入宪法。本文件是仓库内执行规则；飞书《格物项目落地执行表》同步登记。

## 强制规则

1. `main` 的 PR 和推送必须通过 `python3 scripts/release_gate.py`：站点功能自检、密钥特征扫描、内联 JS 语法、CSP/Referrer、HTML 转义、密码输入、未核验支付链接和新窗口安全属性。不可信文本进入 HTML、链接、mailto 或邮件正文前必须按上下文转义/编码。
2. 密钥、验证码、私钥和官方 OAuth 凭据不得进入群消息、文档、代码、日志、压缩包或长期明文脚本；历史暴露凭据以轮换为先，不提取、不复用。
3. GitHub 写权限、Pages/DNS/自定义域名、邮箱域名认证、PayPal 收款核身是不同授权闸门。群消息只表达业务授权，不能替代官方登录、账号主体核身或支付验签。
4. 纯浏览器中的邮箱登记、24 小时本地计时和 `localStorage` 只是草稿/演示状态，不是注册、合同、订阅权益、支付或收入。真实用户表、服务端权益状态机、支付 Webhook 和自动续费仍维持门 1 冻结。
5. PayPal.Me、银行账户、交易号、金额币种、付款人和 `quote_id` 未经官方后台匹配前，不得写成已验证收款方式、订单或回款；草稿、复制、mailto、点击、测试款和合成演练不计真实业绩。
6. 合并 `main` 可能触发 GitHub Pages。合并前必须审阅 diff；发布后下载线上文件核对 SHA256、自检和 CSP。自定义域名、DNS、MX/SPF/DKIM/DMARC、生产支付和退款条款变更需账号主体单次明确批准。
7. 代码中的 CI 不等于 GitHub 必需检查。仓库管理员还需在 `Settings → Branches` 对 `main` 启用分支保护，并把 `static-security` 设为必需状态检查；若 Actions 无运行记录或检查未成为 required，发布门禁仍属于未生效。

## v0.3.1 修复

- 收紧密钥扫描：不再因一行包含 `example.com`、私钥标记等白名单文本而跳过整行；新增完整 PEM 私钥块和 `github_pat_` 细粒度令牌识别。
- 用统一 release gate 替代只跑单一密钥规则的旧工作流，补齐 `verify_site.py`、JS 语法和静态安全断言；Workflow 仅授予 `contents: read`，关闭 checkout 凭据持久化。
- 增加 CSP、`Referrer-Policy: no-referrer`、`rel=noopener` 检查。
- 增加 `innerHTML`/textarea 动态文本 HTML 转义，案例规格等不可信输入不得直接拼成标签。
- 移除未完成收款主体核验的 PayPal.Me 直链；在官方报价/发票和收款匹配前，页面不展示直接付款入口。
- 移除无后端静态页的密码输入，明确本地资料不构成注册、认证或订阅权益。

## 仍需管理员/账号主体处理

- 启用 `main` 分支保护和必需检查。
- 核验 GitHub Actions 是否对新 PR 实际运行；匿名 API 在本次审计时未返回 workflow run。
- 若需要点击劫持响应头（如 `X-Frame-Options` / `frame-ancestors`），GitHub Pages 静态 meta 不能完整替代响应头，需通过自定义域名/CDN/代理配置。
- PayPal 主体、费率、交易号和提现记录由小韦在官方后台核验。
