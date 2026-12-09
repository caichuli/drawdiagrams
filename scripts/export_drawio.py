#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_drawio.py — 用本机安装的 draw.io 桌面版 CLI 把 .drawio 导出为 PNG/SVG/PDF。
若未安装 draw.io，会打印提示并退出（此时直接交付 .drawio + preview.html 即可）。

用法:
    python export_drawio.py in.drawio -f png -o out.png [--scale 2]
"""
import subprocess, sys, os, argparse

CANDIDATES = [
    r"C:\Program Files\draw.io\draw.io.exe",
    r"C:\Program Files (x86)\draw.io\draw.io.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\draw.io\draw.io.exe"),
    "/Applications/draw.io.app/Contents/MacOS/draw.io",
    "/usr/bin/drawio",
]

def find_exe():
    for p in CANDIDATES:
        if os.path.exists(p): return p
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("-f", "--format", default="png", choices=["png", "svg", "pdf"])
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--crop", action="store_true", default=True)
    a = ap.parse_args()
    out = a.out or os.path.splitext(a.input)[0] + "." + a.format
    exe = find_exe()
    if not exe:
        print("[fail] 未找到 draw.io 桌面版。可选方案：")
        print("  1) 安装 draw.io desktop: https://github.com/jgraph/drawio-desktop/releases")
        print("  2) 直接交付 .drawio + .preview.html（无需导出位图）")
        sys.exit(1)
    cmd = [exe, "-x", "-f", a.format, "-o", out, "--crop"]
    if a.format == "png": cmd += ["-s", str(a.scale)]
    cmd.append(a.input)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0 and os.path.exists(out):
        print(f"[ok] 已导出 {out}")
    else:
        print(f"[fail] 导出失败: {r.stderr or r.stdout}")

if __name__ == "__main__":
    main()
