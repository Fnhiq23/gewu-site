"""公开前端自检：公开面只有区间，没有费率、没有生成函数。"""
import hashlib, json, re
from pathlib import Path
R = Path(__file__).parent
html = (R / "index.html").read_text(encoding="utf-8")
js = (R / "bands.js").read_text(encoding="utf-8")
smp = (R / "samples.json").read_text(encoding="utf-8")
ok = True
def chk(c, m):
    global ok
    print(("PASS  " if c else "FAIL  ") + m); ok = ok and c
chk('"./bands.js"' in html and "import" in html, "页面加载 bands.js（区间查表，非公式）")
chk(not (R/"quote.js").exists(), "公开仓不含费率内核 quote.js")
chk("PROC" not in js and "mrr_mm3_min" not in js and "机时费率" not in js, "bands.js 不含工艺费率字样")
chk("tooling_cny" not in smp and "setup_cny" not in smp and "material_cny" not in smp, "samples 只有区间，无单件拆分")
n = len(json.loads(js.split("=",1)[1].rstrip().rstrip(";"))["rows"])
chk(n >= 4860, f"区间格数 {n} ≥ 4860")
chk("gen_families" not in html + js + smp, "无生成器名外露")
print("bands.js sha256 =", hashlib.sha256(js.encode()).hexdigest()[:16])
print("RESULT", "PASS" if ok else "FAIL")
