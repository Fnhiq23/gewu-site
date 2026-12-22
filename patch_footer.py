# -*- coding: utf-8 -*-
"""线上 gewu.html：补 18 语页脚边界声明 + 修 footer 英文回退。

做两件事，都用原地插入，不重排 I18N（一重排就是 266 行假 diff，评审看不见真改动）：
1. 每语加 f_legal（只出区间 / 不代签 / 版权 · 商标 · MIT）。宪法要求写在用户看得见的地方。
2. 只有 zh/en 有 f_right_v2，其余 16 语 footer 靠 T() 回退英文——
   西语页面底部冒英文，这就是「中英混排」的来源。缺的用本语 f_right 补齐。
"""
import re
import sys

sys.path.insert(0, ".")
from patch_legal_data import LEGAL  # noqa: E402

HTML = "gewu.html"
src = open(HTML, encoding="utf-8").read()

m = re.search(r"var I18N=\{(.*?)\};var LANGS=", src, re.S)
if not m:
    sys.exit("找不到 I18N 对象")
head, blob, tail = src[:m.start(1)], m.group(1), src[m.end(1):]

# 切出每个语言块
marks = [(mo.group(1), mo.start()) for mo in re.finditer(r'"([a-z]{2})": \{', blob)]
if len(marks) != 18:
    sys.exit("语言块数量异常: %d" % len(marks))

blocks = []
for i, (code, pos) in enumerate(marks):
    end = marks[i + 1][1] if i + 1 < len(marks) else len(blob)
    blocks.append([code, blob[pos:end]])


def after_key(seg, key, insert):
    """在 seg 里 key 这一项的字符串结束引号后插入 insert。"""
    j = seg.find('"%s"' % key)
    if j < 0:
        return seg, False
    k = seg.index(":", j) + 1
    while seg[k] in " \n":
        k += 1
    if seg[k] != '"':
        return seg, False
    k += 1
    while True:
        k = seg.index('"', k)
        if seg[k - 1] != "\\":
            break
        k += 1
    return seg[:k + 1] + insert + seg[k + 1:], True


added = fixed = 0
for item in blocks:
    code, seg = item
    # 先补 f_right_v2（复制 f_right 原值，保持本语）
    if '"f_right_v2"' not in seg and '"f_right"' in seg:
        j = seg.find('"f_right"')
        k = seg.index(":", j) + 1
        while seg[k] in " \n":
            k += 1
        s0 = k
        k += 1
        while True:
            k = seg.index('"', k)
            if seg[k - 1] != "\\":
                break
            k += 1
        raw = seg[s0:k + 1]
        seg = seg[:k + 1] + ',\n"f_right_v2": ' + raw + seg[k + 1:]
        fixed += 1
    # 再补 f_legal（挂在 f_right_v2 后面）
    if code in LEGAL and '"f_legal"' not in seg:
        seg, ok = after_key(seg, "f_right_v2", ',\n"f_legal": "%s"' % LEGAL[code])
        if ok:
            added += 1
        else:
            print("WARN 插不进 f_legal:", code)
    item[1] = seg

new_blob = "".join(b for _, b in blocks)
src = head + new_blob + tail

if 'data-t="f_legal"' not in src:
    src = re.sub(r"<footer>(.*?)</footer>",
                 lambda mo: '<footer>%s<span style="display:block;margin-top:7px;'
                            'opacity:.72;line-height:1.65" data-t="f_legal"></span></footer>'
                            % mo.group(1),
                 src, count=1)

open(HTML, "w", encoding="utf-8").write(src)
print("f_right_v2 补齐 %d · f_legal 写入 %d · %d bytes" % (fixed, added, len(src.encode())))
