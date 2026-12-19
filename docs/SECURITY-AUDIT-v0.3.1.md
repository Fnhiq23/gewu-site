# 格物站代码发布安全审计报告 v0.3.1

- 审计时间：2026-12-19 19:36–19:55（Asia/Shanghai）
- 审计基线：GitHub `Fnhiq23/gewu-site` `main=5c7b719`（PR #1 合并提交）
- 线上核验：`https://fnhiq23.github.io/gewu-site/gewu.html`
- 线上原文件 SHA256：`baab201adae1cabf898d2fc259d3975546e3770de0e9a48c25e0bba622ae85e6`
- 修复后 SHA256：`d2414fb0664bf74e9ede6ba67fd0dd0db079ba96564b166364d872023edba7ed`
- 入口页 SHA256：`cb2a713bfcbec02a5864554a9e9df11745f0f2229f8aad704cbf292af49a5ab1`

## 结论

审计时线上版本与群内交付的 v0.3 文件一致，未发现真实密钥、外部数据上报、`eval`、`new Function`、SQL/服务端注入面或第三方脚本依赖；完整 Git 历史的规则扫描未发现 GitHub token、AWS key、PEM 私钥、JWT、Basic Auth URL 等特征。

但原发布门禁不能充分阻止错误发布，且页面包含两项不应在主体未核验时公开的能力：未核验的 PayPal.Me 直链、无后端的密码输入与本地“签名”试用状态。已在 `v0.3.1` 修复并补齐统一门禁。当前补丁在本地提交，尚未由本 agent 推送或合并；GitHub 分支保护仍需管理员启用。

## 已确认问题与修复

### 1. 高风险发布项：未核验收款链接公开

- 位置：`gewu.html` 原第 342 行，`https://paypal.me/fnhiq23`。
- 证据：17:30 战报和既有收款核查均说明 `paypal.me/fnhiq23` 的收款人、账号状态、费率、交易匹配仍需小韦在 PayPal 后台核验；`.em` 域名混淆不能作为收款通道。
- 影响：访客可能向未完成主体核验的链接付款，且付款无法自动匹配 `quote_id`、订单和履约状态。
- 修复：移除可点击 `href`，改为禁用态说明；页面明确“官方报价/发票与收款匹配前不展示直接付款入口”。`release_gate.py` 会扫描 HTML 的 `href/src/action`，禁止再次加入未核验 PayPal.Me 链接。

### 2. 中风险：静态页收集密码并制造本地账号/授权错觉

- 位置：原账号弹窗 `#ap type="password"`、`sigOf()`、`gw_acct` 和 `gateOk()`。
- 问题：页面没有注册/登录后端，密码只做长度校验且不落库；本地 FNV 签名和时间戳可由浏览器用户自行修改，不能承担身份认证、订阅权益或收款授权。
- 修复：删除密码输入和密码长度校验，明确该弹窗只保存浏览器本地邮箱资料；注释标明本地计时不是认证、合同或付费权益。真实 users/entitlements/subscriptions、支付 Webhook 和服务端权益状态机仍按门 1 冻结。

### 2.1 中风险：案例文本通过 `innerHTML`/`<textarea>` 拼接

- 位置：`makeCase()` 的 `#caseOut` 渲染；`sf` 表面处理文本和生成的 `body` 曾直接拼进 `<textarea>...</textarea>`。
- 触发边界：当前没有 URL 参数或后端把该字段自动预填给受害者，因此不是已证实的远程存储型 XSS；但用户粘贴含 `</textarea><img ...>` 的规格时会在本机解析 HTML，违反“不可信数据进入 HTML 前必须转义”的发布门禁。
- 修复：新增 `gwEscapeHtml()`，对案例 ID、mailto 链接、textarea 正文、报价/几何检查和 RFQ 检查项等动态拼接值做 HTML 转义；`release_gate.py` 增加转义函数和原始 body 拼接回归断言。
- 浏览器验证：向 `#sf` 注入 `</textarea><img src=x onerror=...>` 后，原始字符串只出现在 textarea 值中，`#caseOut` 不生成攻击者 img，`window.__xssFired` 未触发。

### 3. 中风险：密钥扫描存在整行白名单绕过

- 位置：`.github/security/secret_gate.py` 的 `ALLOW_SUBSTRINGS` 与 `scan_text()`。
- 问题：旧逻辑只要一行包含 `example.com`、`BEGIN ... PRIVATE`、`abcdefghijklmnop` 等文本就跳过整行；类似 `ghp_... example.com` 或包含示例标记的混合行可能漏报。`github_pat_` 细粒度 token 也未单独覆盖。
- 修复：
  - 白名单只作用于匹配值中的明确占位符，不再跳过整行；
  - 增加完整 PEM 私钥块检测和 `github_pat_` 规则；
  - 扫描器自身规则定义不会误报；
  - 用 token、混合 `example.com`、长 PEM 块、占位符和 PEM 标题样例验证，拦截/豁免结果符合预期。

### 4. 中风险：CI 不是完整发布门禁，且权限未显式最小化

- 位置：原 `.github/workflows/secret-gate.yml`。
- 问题：CI 只运行密钥规则扫描，未运行 `verify_site.py`、JS 语法、CSP、密码输入和支付链接检查；workflow 未显式声明 `permissions: contents: read` 和 `persist-credentials: false`。匿名 GitHub API 未返回 workflow runs，无法证明该检查曾在 PR 上实际执行；main 分支保护也无法匿名核验。
- 修复：新增 `scripts/release_gate.py` 和 `.github/workflows/release-gate.yml`，在 PR/push 到 `main` 时执行统一检查；旧 secret-only workflow 删除，避免双标准。

### 5. 低风险：浏览器安全策略与引用来源加固不足

- 修复：`gewu.html` 和 `index.html` 增加 CSP meta：`default-src 'none'`、`connect-src 'none'`、`object-src 'none'`、`base-uri 'none'`、`form-action mailto:`、图片仅允许 `self/data:`；增加 `Referrer-Policy: no-referrer` 和空 favicon。现有唯一外部导航是已带 `noopener/noreferrer/nofollow` 的链接，移除 PayPal 后无第三方请求。
- 残余限制：GitHub Pages 不能仅靠 meta 完整设置 `X-Frame-Options` 或 CSP `frame-ancestors`；若要点击劫持响应头，需要自定义域名/CDN/代理。当前页面无登录态、Cookie 或服务端状态，风险受限。

## 验证记录

本地统一门禁通过：

```text
python3 scripts/release_gate.py
verify_site.py: PASS
secret_gate.py: BLOCK 0 / WARN 0
3 inline JavaScript blocks: node --check PASS
SHA256 gewu.html d2414fb0664bf74e9ede6ba67fd0dd0db079ba96564b166364d872023edba7ed
RELEASE GATE PASS
```

Chromium E2E 通过：

- 页面无 `pageerror` / console error；
- CSP 未阻止内联脚本；
- RFQ 必填项补齐后生成草稿，两个 `GEWU_ATTRIBUTION_V1` 块均存在；
- `scope_terms_version=R1-SOW-v0.1` 保留；
- 无密码输入、无 PayPal.Me 链接、无外部 HTTP 请求。
- 恶意 `#sf` 输入的 XSS 回归通过：标签被转义，事件处理函数未执行。

历史扫描：对 24 个可达提交的全部 blob 做规则扫描，未发现已知 token/JWT/私钥/Basic Auth 特征。该结果不能替代完整 gitleaks 或凭据轮换；已在聊天/旧压缩包暴露过的 token、SSH key、授权码仍应以作废和轮换为先。

## 上线前仍需管理员完成

1. 由有 GitHub 写权限的账号应用本补丁、推送分支并合并 PR；合并后下载线上文件核对上述 SHA256。
2. 在 `Settings → Branches` 为 `main` 启用分支保护，要求 `static-security` 检查通过；否则 CI 只是报告，不是强制门禁。
3. 确认 GitHub Actions 已启用且新 PR 确实产生运行记录。
4. PayPal 收款人、账户状态、费率、币种、交易号和 `quote_id` 由小韦在官方后台核验后，再通过单独 PR/文档恢复支付入口。
5. 自定义域名、DNS、MX/SPF/DKIM/DMARC、生产部署和邮箱发信身份仍需账号主体官方授权；不得使用历史群聊或压缩包中的凭据。
