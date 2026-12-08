#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成公开前端：单文件、自包含、内嵌 9 条实测样本。不含任何实现与判据。"""
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
samples = json.load(open(os.path.join(ROOT, "samples.json"), encoding="utf-8"))
cases = samples["cases"]
payload = json.dumps(cases, ensure_ascii=False, separators=(",", ":"))

rows = []
for c in cases:
    o = c["output"] or {}
    p = c["input"]["process"]
    q = c["input"]["qty"]
    if o.get("ok"):
        detail = "单件 ¥%s · 批次 ¥%s · 交期 %s 天" % (o.get("unit_cny"), o.get("batch_cny"), o.get("lead_days"))
        cls = "ok"
    else:
        err = (o.get("errors") or [{}])[0]
        detail = "%s · %s" % (err.get("code", "FAIL"), err.get("detail", ""))
        cls = "no"
    rows.append('<button class="case %s" data-i="%d"><b>%s</b><span>%s 件</span><em>%s</em></button>'
                % (cls, cases.index(c), p, q, detail))
rows = "\n".join(rows)

HTML = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>格物 GEWU · 制造报价接口</title>
<meta name="description" content="九个路由、四个 MCP 工具、一张 A2A 名片。公开契约，不公开实现。">
<style>
:root{--bg:#070b10;--fg:#e8eef6;--dim:#8b9bad;--line:#1b2532;--acc:#38d9c0;--warn:#ffb020}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 600px at 70% -10%,#0f2430 0%,var(--bg) 60%);color:var(--fg);
font:16px/1.75 -apple-system,"PingFang SC","Microsoft Yahei",sans-serif}
.w{max-width:1000px;margin:0 auto;padding:64px 20px 80px}
.eyebrow{color:var(--acc);font-size:11.5px;letter-spacing:.22em;text-transform:uppercase}
h1{font-size:clamp(28px,4.6vw,46px);line-height:1.15;margin:14px 0 12px;letter-spacing:-.02em}
h1 i{font-style:normal;color:var(--acc)}
.lede{color:#a9b8c8;max-width:640px;font-size:17px}
.cta{margin:26px 0 0;display:flex;gap:12px;flex-wrap:wrap}
.btn{display:inline-block;padding:11px 18px;border-radius:999px;border:1px solid var(--line);
color:var(--fg);text-decoration:none;font-size:14px;background:#0d141c}
.btn.p{background:var(--acc);color:#04211c;border-color:var(--acc);font-weight:600}
h2{font-size:15px;letter-spacing:.12em;color:var(--dim);font-weight:500;margin:56px 0 14px;
padding-bottom:8px;border-bottom:1px solid var(--line)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px}
.case{text-align:left;background:#0c131b;border:1px solid var(--line);border-radius:12px;padding:12px 14px;
cursor:pointer;color:var(--fg);font:inherit;transition:.15s}
.case:hover{border-color:var(--acc);transform:translateY(-1px)}
.case b{display:block;font-size:14px;letter-spacing:.06em}
.case span{display:block;font-size:12px;color:var(--dim)}
.case em{display:block;font-size:12px;color:#9fb2c4;font-style:normal;margin-top:4px}
.case.no em{color:var(--warn)}
.panel{margin-top:16px;background:#0a1118;border:1px solid var(--line);border-radius:14px;padding:0;overflow:hidden}
.panel .hd{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;
border-bottom:1px solid var(--line);font-size:12px;color:var(--dim)}
.panel pre{margin:0;padding:14px;overflow:auto;font:12.5px/1.7 ui-monospace,SFMono-Regular,Menlo,monospace;
color:#c8f5ea;max-height:340px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media(max-width:720px){.two{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;font-size:13.5px}
th,td{border-bottom:1px solid var(--line);padding:8px 6px;text-align:left;vertical-align:top}
th{color:var(--dim);font-weight:500}
code{background:#0e1720;border:1px solid var(--line);border-radius:5px;padding:1px 5px;font-size:12.5px}
.edge{margin-top:44px;padding:18px;border:1px solid #3a2a10;border-radius:12px;background:#150f04}
.edge p{margin:6px 0;font-size:13.5px;color:#e6d3ad}
footer{margin-top:40px;padding-top:18px;border-top:1px solid var(--line);color:#71818f;font-size:12px;line-height:2}
a{color:var(--acc)}
</style></head><body><div class="w">
<div class="eyebrow">GEWU · 制造报价接口 v1</div>
<h1>把一个零件，问成<i>能不能做、多少钱、谁负责</i>。</h1>
<p class="lede">这里只放接口：九个 HTTP 路由、四个 MCP 工具、一张 A2A 名片。下面每一个数字都是引擎真实跑出来的样本，不是写的文案。</p>
<div class="cta">
<a class="btn p" href="https://fnhiq23.github.io/lattice-api/">读契约 →</a>
<a class="btn" href="#demo">试一次调用</a>
<a class="btn" href="https://github.com/Fnhiq23/lattice-api/releases/tag/v1.1.0">下载契约包 + 演示桩</a>
</div>

<h2>点一个样本，看真实返回</h2>
<div class="grid" id="grid">
__ROWS__
</div>
<div class="panel" id="demo">
<div class="hd"><span id="title">选上面任意一个样本</span><span>实测返回 · 原样回放</span></div>
<pre id="out">// 点击上方任一工艺样本，这里显示该次调用的真实请求与返回。</pre>
</div>

<h2>九个路由</h2>
<table>
<tr><th>方法</th><th>路径</th><th>用途</th></tr>
<tr><td>GET</td><td><code>/health</code></td><td>存活与版本</td></tr>
<tr><td>GET</td><td><code>/openapi.json</code></td><td>契约自身</td></tr>
<tr><td>GET</td><td><code>/v1/manifest</code></td><td>MCP 工具清单</td></tr>
<tr><td>GET</td><td><code>/v1/agent-card</code></td><td>A2A 名片</td></tr>
<tr><td>GET</td><td><code>/v1/registry</code></td><td>模型矩阵（仅本地服务）</td></tr>
<tr><td>POST</td><td><code>/v1/quote</code></td><td>五工艺报价</td></tr>
<tr><td>POST</td><td><code>/v1/route</code></td><td>按画像择模</td></tr>
<tr><td>POST</td><td><code>/v1/solve</code></td><td>四出口求解</td></tr>
<tr><td>POST</td><td><code>/v1/mcp</code></td><td>MCP JSON-RPC 2.0</td></tr>
</table>

<h2>10 秒接上（本机，零依赖）</h2>
<div class="two">
<div class="panel"><div class="hd"><span>MCP 客户端配置</span><span>stdio</span></div>
<pre>{
  "mcpServers": {
    "gewu": {
      "command": "python3",
      "args": ["/abs/path/stub/gewu_stub.py"]
    }
  }
}</pre></div>
<div class="panel"><div class="hd"><span>命令行握手</span><span>一次性验证</span></div>
<pre>printf '%s\\n' \\
 '{"jsonrpc":"2.0","id":1,"method":"initialize"}' \\
 '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \\
 | python3 stub/gewu_stub.py</pre></div>
</div>
<p style="font-size:13px;color:var(--dim);margin-top:10px">演示桩只回放上面 9 条样本；命中不了会明确回 <code>E_NOT_DEPLOYED</code>，不会编数字。</p>

<div class="edge">
<p><b>边界，先讲清楚</b></p>
<p>① 这不是引擎：样本是真实返回，但服务只在我们自己的机器上跑，公网没有计算端点。</p>
<p>② 不代签：对外出包、合同、付款类动作不提供接口，任何签名都必须由人完成。</p>
<p>③ 不承诺适航、不承诺可量产、报价样本不可当合同价。</p>
<p>④ 本页只做展示与调用验证；实现、判据、价基、供方数据均在私有仓，未随本页发布。</p>
</div>

<footer>
格物 GEWU · 制造报价接口 v1 · 2026-12-09 · 页面代码 MIT，文案与视觉版权保留，镜像站点须注明来源<br>
商标：格物 / GEWU。Lattice 仅为内部代号，与 Anduril Lattice 无关。<br>
本页无跟踪脚本、无第三方字体、无 Cookie；你点样本，只在本机算给你看。
</footer>
</div>
<script type="application/json" id="cases">__DATA__</script>
<script>
(function(){
  var cases = JSON.parse(document.getElementById('cases').textContent);
  var out = document.getElementById('out'), title = document.getElementById('title');
  document.getElementById('grid').addEventListener('click', function(e){
    var b = e.target.closest('.case'); if(!b) return;
    var c = cases[+b.dataset.i];
    title.textContent = c.input.process + ' · ' + c.input.qty + ' 件';
    out.textContent = '// 请求\n' + JSON.stringify({process:c.input.process, arguments:c.input}, null, 1)
      + '\n\n// 返回（HTTP 200）\n' + JSON.stringify(c.output, null, 1);
  });
})();
</script>
</body></html>"""

HTML = HTML.replace("__ROWS__", rows).replace("__DATA__", payload)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(HTML)
print("bytes", len(HTML), "cases", len(cases))