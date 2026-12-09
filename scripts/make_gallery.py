#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_gallery.py — 把一份 spec JSON 用全部风格各渲染一遍，拼成对比画廊 HTML。

用法:
  python make_gallery.py <spec.json> [-o gallery.html] [--styles a,b,c] [--dir OUTPUT_DIR]

- 默认渲染 styles.json 里全部风格；--styles 可指定子集
- 每种风格产出 <dir>/<style>.drawio / .svg / .preview.html（默认目录 <spec名>-gallery）
- 画廊 HTML 内嵌全部 SVG，自适应卡片宽度，深浅色风格混排可直接对比
"""
import argparse
import glob
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build_drawio.py")

PAGE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>drawio-diagrams 风格画廊 · __N__ 种</title>
<style>
  body { margin:0; background:#1a1a1e; font-family:"Microsoft YaHei",sans-serif; color:#eee; }
  header { padding:28px 32px 8px; }
  header h1 { font-size:22px; margin:0 0 4px; }
  header p { font-size:13px; color:#999; margin:0; }
  .grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(360px,1fr)); gap:20px; padding:20px 32px 40px; }
  .card { background:#26262b; border-radius:10px; overflow:hidden; box-shadow:0 4px 14px rgba(0,0,0,.35); }
  .svgbox { padding:10px; background:#1a1a1e; }
  .meta { padding:10px 14px; border-top:1px solid #333; display:flex; justify-content:space-between; align-items:baseline; }
  .meta b { font-size:14px; }
  .name { font-size:11px; color:#888; font-family:Consolas,monospace; }
</style>
</head>
<body>
<header><h1>drawio-diagrams 风格画廊</h1><p>__TITLE__ · __N__ 种风格 · 卡片下方为风格名，选定后用 --style 套用</p></header>
<div class="grid">
__CARDS__
</div>
</body>
</html>'''


def main():
    ap = argparse.ArgumentParser(description="全风格对比画廊生成器")
    ap.add_argument("spec", help="spec JSON 路径")
    ap.add_argument("-o", "--out", default=None, help="画廊 HTML 输出路径（默认 <spec名>-gallery.html）")
    ap.add_argument("--dir", default=None, help="各风格产物的输出目录（默认 <spec名>-gallery/）")
    ap.add_argument("--styles", default="", help="逗号分隔的风格名子集，空 = 全部")
    args = ap.parse_args()

    styles = json.load(open(os.path.join(HERE, "styles.json"), encoding="utf-8"))
    styles = styles.get("styles", styles)

    wanted = [s.strip() for s in args.styles.split(",") if s.strip()] or list(styles)
    for s in wanted:
        if s not in styles:
            sys.exit(f"[error] 未知风格 '{s}'，可用: {', '.join(styles)}")

    base = os.path.splitext(os.path.basename(args.spec))[0]
    out_dir = args.dir or base + "-gallery"
    os.makedirs(out_dir, exist_ok=True)

    # 逐风格渲染（调用 build_drawio.py，保持单一事实来源）
    for name in wanted:
        r = subprocess.run(
            [sys.executable, BUILD, args.spec, "-o", os.path.join(out_dir, name + ".drawio"), "--style", name],
            capture_output=True, text=True)
        if not os.path.exists(os.path.join(out_dir, name + ".svg")):
            sys.exit(f"[error] 风格 {name} 渲染失败:\n{r.stdout[-400:]}\n{r.stderr[-400:]}")
        print(f"[ok] {name}")

    # 组装画廊
    cards = []
    for name in wanted:
        meta = styles[name]
        svg = open(os.path.join(out_dir, name + ".svg"), encoding="utf-8").read()
        svg = re.sub(r'(<svg[^>]*?)\swidth="[^"]*"', r"\1", svg, count=1)
        svg = re.sub(r'(<svg[^>]*?)\sheight="[^"]*"', r"\1", svg, count=1)
        svg = re.sub(r"<svg ", '<svg style="width:100%;height:auto;display:block;border-radius:8px 8px 0 0" ', svg, count=1)
        cards.append(
            f'<div class="card" id="{html.escape(name)}">\n'
            f'  <div class="svgbox">{svg}</div>\n'
            f'  <div class="meta"><b>{html.escape(meta.get("label", ""))}</b>'
            f'<span class="name">{html.escape(name)}</span></div>\n'
            f"</div>")

    title = ""
    try:
        title = json.load(open(args.spec, encoding="utf-8")).get("title", "")
    except Exception:
        pass
    page = (PAGE.replace("__N__", str(len(wanted)))
                .replace("__TITLE__", html.escape(title or os.path.basename(args.spec)))
                .replace("__CARDS__", "\n".join(cards)))
    out = args.out or base + "-gallery.html"
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"[ok] 画廊 {out}（{len(wanted)} 种风格，产物目录 {out_dir}/）")


if __name__ == "__main__":
    main()
