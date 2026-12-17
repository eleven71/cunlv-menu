# -*- coding: utf-8 -*-
"""把 index.html + data/recipes.js 打包成一个单文件 HTML（手机可直接打开，无需服务器）。

用法:
    python build_standalone.py                 # 输出 dist/cunlv-menu-standalone.html
    python build_standalone.py out.html        # 指定输出路径

说明: 只做一件事——把 <script src="data/recipes.js"> 换成内联脚本，
其余 HTML/CSS/JS 原样保留，因此功能和桌面版完全一致，不引入任何构建工具。
"""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(BASE, "index.html")
DATA = os.path.join(BASE, "data", "recipes.js")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "dist", "cunlv-menu-standalone.html")

TAG = '<script src="data/recipes.js"></script>'

html = open(HTML, encoding="utf-8").read()
if TAG not in html:
    raise SystemExit(f"[错误] index.html 中找不到预期标签: {TAG}")

js = open(DATA, encoding="utf-8").read()
count = js.count('"video_bvid"')  # 粗略校验数据确实被内联
out = html.replace(TAG, "<script>\n" + js + "\n</script>")

os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(out)

size_mb = os.path.getsize(OUT) / 1048576
print(f"数据条目: {count}")
print(f"输出: {OUT}")
print(f"体积: {size_mb:.2f} MB")
if 'src="data/' in out or "src='data/" in out:
    print("[警告] 仍存在外部资源引用，单文件可能无法离线使用")
