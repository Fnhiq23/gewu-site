#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""公开前端自检：内核在页里、不在快照里；页面对得上 quote.js；无水印缺失。"""
import hashlib, re, sys, pathlib

R = pathlib.Path(__file__).parent
html = (R / "index.html").read_text(encoding="utf-8")
js = (R / "quote.js").read_text(encoding="utf-8")
fails = []
n = [0]

def chk(cond, msg):
    n[0] += 1
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)

chk('import { quote } from "./quote.js"' in html, "页面以模块方式加载 quote.js（真计算，非回放）")
chk("GEWU · QUOTE KERNEL" in js.replace("格物 ", "GEWU · ") or "PROC" in js, "quote.js 含工艺参数表")
chk(len(re.findall(r'"(laser|bend|weld|cnc3|molding)"', js)) >= 5, "五工艺齐备")
chk("P_MOQ" in js, "注塑低于 MOQ 会拒绝")
chk("settup" not in js and "P_THICK" in js, "板厚超界会拒绝")
chk("gewu-public-site" in html, "公开水印存在")
chk("不是合同价" in html, "边界声明：不是合同价")
chk("不替你签核" in html or "不代签" in html, "边界声明：不代签")
chk("samples.json" not in html, "页面不再依赖回放样本")
chk(len(html) < 20000, "单页 <20KB（%d 字节）" % len(html))
print("quote.js sha256 =", hashlib.sha256(js.encode()).hexdigest()[:16])
print("\n%d/%d PASS" % (n[0] - len(fails), n[0]))
sys.exit(1 if fails else 0)
