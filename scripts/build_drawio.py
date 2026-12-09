#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_drawio.py — 把一份 JSON 图表规格编译成 draw.io (.drawio) 文件 + HTML 预览。

用法:
    python build_drawio.py spec.json -o out.drawio [--style paper-pastel] [--title "标题"]

规格 (spec) 顶层字段:
    style     风格名，见同目录 styles.json（默认 paper-pastel）
    title     顶部大标题（可省略）
    caption   底部说明条文字（可省略）
    direction 布局方向: "TB"(上下) / "LR"(左右)，默认 TB
    nodes     节点数组
    edges     边数组
    lanes     泳道/容器数组（可选）

节点字段:
    id        必填，唯一
    label     主文字
    subtitle  副文字（节点内小字，可选）
    shape     rect|rounded|pill|diamond|ellipse|hexagon|parallelogram|
              document|note|cloud|cylinder|database|actor|container  默认 rounded
    color     色彩角色: primary|success|info|neutral|warning|danger|accent|none  默认 neutral
    w,h       显式尺寸（可选）
    x,y       显式坐标（可选；给出后该节点不参与自动布局，坐标为页面绝对坐标）
    container 挂载到哪个泳道/容器的 id（子节点坐标相对容器）
    fontSize  单独字号（可选）

边字段:
    from, to  必填（节点 id）
    label     边上文字（可选）
    dash      true=虚线（注释类）
    color     solid|primary|success|warning|danger|accent|dashed  默认 solid
    curved    true=平滑曲线（默认正交折线）
    entry/exit 连接点提示，如 "top"/"bottom"/"left"/"right"（可选）
"""
import json, sys, argparse, html, os, math

HERE = os.path.dirname(os.path.abspath(__file__))

SHAPE_STYLE = {
    "rect":          "rounded=0;whiteSpace=wrap;html=1;",
    "rounded":       "rounded=1;whiteSpace=wrap;html=1;",
    "pill":          "rounded=1;arcSize=50;whiteSpace=wrap;html=1;",
    "diamond":       "rhombus;whiteSpace=wrap;html=1;",
    "ellipse":       "ellipse;whiteSpace=wrap;html=1;",
    "hexagon":       "shape=hexagon;perimeter=hexagonPerimeter2;whiteSpace=wrap;html=1;",
    "parallelogram": "shape=parallelogram;perimeter=parallelogramPerimeter;whiteSpace=wrap;html=1;",
    "document":      "shape=document;whiteSpace=wrap;html=1;boundedLbl=1;",
    "note":          "shape=note;whiteSpace=wrap;html=1;size=14;",
    "cloud":         "ellipse;shape=cloud;whiteSpace=wrap;html=1;",
    "cylinder":      "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;",
    "database":      "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=10;",
    "actor":         "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;outlineConnect=0;",
    "container":     "swimlane;html=1;childLayout=none;startSize=32;horizontal=1;fontStyle=1;",
}
DEFAULT_SIZE = {
    "rect": (160, 50), "rounded": (160, 56), "pill": (120, 40),
    "diamond": (140, 80), "ellipse": (150, 70), "hexagon": (150, 62),
    "parallelogram": (160, 52), "document": (160, 62), "note": (160, 62),
    "cloud": (170, 80), "cylinder": (150, 62), "database": (150, 62),
    "actor": (44, 62), "container": (420, 280),
}

def load_styles():
    with open(os.path.join(HERE, "styles.json"), encoding="utf-8") as f:
        return json.load(f)

def esc_attr(s):
    return html.escape(str(s), quote=True)

def node_value(n):
    """节点标签：主文字 + 可选副文字。

    mxGraph 规范：value 属性里存的 HTML 必须双重转义——
    先把用户文字做 HTML 转义、拼出 HTML 片段，再把整个片段作为
    XML 属性值转义一次（esc_attr）。这样 XML 解析后属性值即还原为 HTML。
    """
    label = str(n.get("label", ""))
    sub = n.get("subtitle")
    if sub:
        inner = (f"{html.escape(label)}"
                 f"<br><font style='font-size:9px' color='{SUB_COLOR}'>{html.escape(str(sub))}</font>")
    else:
        inner = html.escape(label)
    return esc_attr(inner)

def build_node_style(st, n):
    role = n.get("color", "neutral")
    shape = n.get("shape", "rounded")
    base = SHAPE_STYLE.get(shape, SHAPE_STYLE["rounded"])
    parts = [base]
    if shape == "container":
        parts.append(f"fillColor={st['roles']['neutral']['fill']};strokeColor={st['roles']['neutral']['stroke']};")
        parts.append(f"fontColor={st['titleColor']};fontSize={st['fontSize']};")
    else:
        r = st["roles"].get(role, st["roles"]["neutral"])
        font = r.get("font", st["textColor"])
        parts.append(f"fillColor={r['fill']};strokeColor={r['stroke']};fontColor={font};")
    if st.get("fillOpacity"):
        parts.append(f"fillOpacity={st['fillOpacity']};")
    if st.get("radius") is not None and shape in ("rounded", "pill", "rect"):
        if shape == "rounded" and st["radius"]:
            parts.append(f"arcSize={st['radius']};")
        if shape == "rect" and st.get("radius"):
            parts.append(f"rounded=1;arcSize={st['radius']};")
    parts.append(f"fontSize={n.get('fontSize', st['fontSize'])};")
    parts.append(f"fontFamily={st['fontFamily']};")
    parts.append(f"strokeWidth={st['strokeWidth']};")
    if st.get("sketch"):
        parts.append("sketch=1;curveFitting=1;jiggle=2;")
    return "".join(p.rstrip(';') + ';' for p in parts)

def build_edge_style(st, e):
    if e.get("curved"):
        parts = ["edgeStyle=none;curved=1;"]
    else:
        parts = ["edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;"]
    color = e.get("color", "solid")
    if e.get("dash") or color == "dashed":
        c = st["dashedColor"]
        parts.append(f"dashed=1;dashPattern=6 4;strokeColor={c};")
    else:
        r = st["roles"].get(color)
        c = r["stroke"] if r else st["edgeColor"]
        parts.append(f"strokeColor={c};")
    parts.append(f"strokeWidth={st['edgeWidth']};")
    parts.append("html=1;endArrow=block;endFill=1;endSize=7;")
    parts.append(f"fontColor={st['edgeLabelColor']};fontSize=10;fontFamily={st['fontFamily']};")
    anchor = {"top": "exitX=0.5;exitY=0;exitDx=0;exitDy=0;", "bottom": "exitX=0.5;exitY=1;exitDx=0;exitDy=0;",
              "left": "exitX=0;exitY=0.5;exitDx=0;exitDy=0;", "right": "exitX=1;exitY=0.5;exitDx=0;exitDy=0;"}
    if e.get("exit") in anchor: parts.append(anchor[e["exit"]])
    if e.get("entry") in anchor: parts.append(anchor[e["entry"].replace("exit", "entry")] if False else
        {"top": "entryX=0.5;entryY=0;entryDx=0;entryDy=0;", "bottom": "entryX=0.5;entryY=1;entryDx=0;entryDy=0;",
         "left": "entryX=0;entryY=0.5;entryDx=0;entryDy=0;", "right": "entryX=1;entryY=0.5;entryDx=0;entryDy=0;"}[e["entry"]])
    return "".join(parts)

def layout(spec, sizes):
    """分层自动布局：最长路径分层 + 重心排序减少交叉。显式 x,y 或挂载容器的节点跳过。"""
    nodes = [n for n in spec["nodes"] if n.get("shape") != "container" and "x" not in n and "container" not in n]
    direction = spec.get("direction", "TB").upper()
    idset = {n["id"] for n in nodes}
    edges = [e for e in spec.get("edges", []) if e["from"] in idset and e["to"] in idset]
    # 层级 = 最长路径
    incoming = {n["id"]: [] for n in nodes}
    for e in edges: incoming[e["to"]].append(e["from"])
    level = {}
    def compute(v, stack=()):
        if v in level: return level[v]
        if v in stack: return 0  # 环：截断
        preds = incoming[v]
        lv = 0 if not preds else max(compute(p, stack + (v,)) for p in preds) + 1
        level[v] = lv
        return lv
    order = {n["id"]: i for i, n in enumerate(nodes)}
    for n in nodes: compute(n["id"])
    by_level = {}
    for n in nodes: by_level.setdefault(level[n["id"]], []).append(n)
    # 重心排序（2 轮）
    for _ in range(2):
        for lv in sorted(by_level):
            row = by_level[lv]
            row.sort(key=lambda n: order[n["id"]])
        for lv in sorted(by_level):
            preds_avg = {}
            for n in by_level[lv]:
                ps = [order[p] for p in incoming[n["id"]]]
                preds_avg[n["id"]] = sum(ps) / len(ps) if ps else order[n["id"]]
            by_level[lv].sort(key=lambda n: (preds_avg[n["id"]], order[n["id"]]))
            for i, n in enumerate(by_level[lv]): order[n["id"]] = i
        # 重新编号
        idx = 0
        for lv in sorted(by_level):
            for n in by_level[lv]: order[n["id"]] = idx; idx += 1
    # 坐标
    GAP = 56 if direction == "TB" else 72
    SIDE = 48 if direction == "TB" else 64
    pos = {}
    if direction == "TB":
        cross = SIDE
        for lv in sorted(by_level):
            hmax = max(sizes[n["id"]][1] for n in by_level[lv])
            total = sum(sizes[n["id"]][0] for n in by_level[lv]) + GAP * (len(by_level[lv]) - 1)
            x = -total / 2
            for n in by_level[lv]:
                w, h = sizes[n["id"]]
                pos[n["id"]] = (x, cross); x += w + GAP
            cross += hmax + GAP
        return pos, cross - GAP + SIDE
    else:
        main = SIDE
        for lv in sorted(by_level):
            wmax = max(sizes[n["id"]][0] for n in by_level[lv])
            total = sum(sizes[n["id"]][1] for n in by_level[lv]) + GAP * (len(by_level[lv]) - 1)
            y = -total / 2
            for n in by_level[lv]:
                w, h = sizes[n["id"]]
                pos[n["id"]] = (main, y); y += h + GAP
            main += wmax + GAP
        return pos, main - GAP + SIDE

def svg_esc(s):
    return html.escape(str(s), quote=True).replace("'", "&#39;")


def ortho_path(pts, r=11):
    """正交折线 → 拐角带圆弧的 SVG path d。pts 为轴对齐折点序列。"""
    if len(pts) == 2:
        return f"M{pts[0][0]:.0f},{pts[0][1]:.0f} L{pts[1][0]:.0f},{pts[1][1]:.0f}"
    segs = [f"M{pts[0][0]:.0f},{pts[0][1]:.0f}"]
    for i in range(1, len(pts) - 1):
        p0, p1, p2 = pts[i - 1], pts[i], pts[i + 1]
        l1 = abs(p1[0] - p0[0]) + abs(p1[1] - p0[1])
        l2 = abs(p2[0] - p1[0]) + abs(p2[1] - p1[1])
        rr = min(r, l1 / 2, l2 / 2)
        ux = (p1[0] - p0[0]) / (l1 or 1); uy = (p1[1] - p0[1]) / (l1 or 1)
        wx = (p2[0] - p1[0]) / (l2 or 1); wy = (p2[1] - p1[1]) / (l2 or 1)
        a = (p1[0] - ux * rr, p1[1] - uy * rr)
        b = (p1[0] + wx * rr, p1[1] + wy * rr)
        segs.append(f"L{a[0]:.0f},{a[1]:.0f} Q{p1[0]:.0f},{p1[1]:.0f} {b[0]:.0f},{b[1]:.0f}")
    segs.append(f"L{pts[-1][0]:.0f},{pts[-1][1]:.0f}")
    return " ".join(segs)


def _seg_hits_rect(p, q, rect, m=6):
    """轴对齐线段是否与矩形（外扩 margin m）相交。"""
    (x1, y1), (x2, y2) = p, q
    rx, ry, rw, rh = rect
    if abs(y1 - y2) < 0.5:  # 水平段
        if not (ry - m < y1 < ry + rh + m): return False
        lo, hi = sorted((x1, x2))
        return lo < rx + rw + m and hi > rx - m
    if abs(x1 - x2) < 0.5:  # 垂直段
        if not (rx - m < x1 < rx + rw + m): return False
        lo, hi = sorted((y1, y2))
        return lo < ry + rh + m and hi > ry - m
    return False


def _first_hit(p, q, rects):
    for r in rects:
        if _seg_hits_rect(p, q, r): return r
    return None


def _pt_in_rect(pt, rect):
    x, y = pt; rx, ry, rw, rh = rect
    return rx <= x <= rx + rw and ry <= y <= ry + rh


def _avoid_segment(p, q, rects, is_last, prefer=None):
    """若线段 p→q 穿越某矩形，尝试侧移绕行。返回替换折点（含 p、q）或 None。
    prefer: 目标锚点坐标——平局或接近时优先选靠目标一侧的走廊。"""
    blocker = _first_hit(p, q, rects)
    if blocker is None: return None
    vertical = abs(q[1] - p[1]) >= abs(q[0] - p[0])
    bx, by, bw, bh = blocker
    M, CL = 14, 10  # 走廊间距 / 拐点离障碍间距
    if vertical:
        x, ya, yb = p[0], p[1], q[1]
        d = 1 if yb >= ya else -1
        near = by - CL if d > 0 else by + bh + CL
        far = by + bh + CL if d > 0 else by - CL
        for nx in sorted([bx - M, bx + bw + M], key=lambda c: (abs(c - x), abs(c - (prefer if prefer is not None else x)))):
            j1 = (ya + near) / 2 if (near - ya) * d > 0 else ya + d * 20
            j2 = (far + yb) / 2 if (yb - far) * d > 0 else yb - d * 20
            new = [(x, ya), (x, j1), (nx, j1), (nx, j2), (x, j2), (x, yb)] if is_last \
                else [(x, ya), (x, j1), (nx, j1), (nx, yb), (x, yb)]
            if all(_first_hit(new[i], new[i + 1], rects) is None for i in range(len(new) - 1)):
                return new
    else:
        y, xa, xb = p[1], p[0], q[0]
        d = 1 if xb >= xa else -1
        near = bx - CL if d > 0 else bx + bw + CL
        far = bx + bw + CL if d > 0 else bx - CL
        for ny in sorted([by - M, by + bh + M], key=lambda c: (abs(c - y), abs(c - (prefer if prefer is not None else y)))):
            j1 = (xa + near) / 2 if (near - xa) * d > 0 else xa + d * 20
            j2 = (far + xb) / 2 if (xb - far) * d > 0 else xb - d * 20
            new = [(xa, y), (j1, y), (j1, ny), (j2, ny), (j2, y), (xb, y)] if is_last \
                else [(xa, y), (j1, y), (j1, ny), (j2, y), (xb, y)]
            if all(_first_hit(new[i], new[i + 1], rects) is None for i in range(len(new) - 1)):
                return new
    return None


def _polyline_mid(pts):
    """折线累计长度中点坐标（用于放置边标签）。"""
    lens = []
    total = 0
    for i in range(len(pts) - 1):
        l = abs(pts[i+1][0] - pts[i][0]) + abs(pts[i+1][1] - pts[i][1])
        lens.append(l); total += l
    half = total / 2
    acc = 0
    for i, l in enumerate(lens):
        if acc + l >= half:
            t = (half - acc) / l if l else 0
            return (pts[i][0] + (pts[i+1][0] - pts[i][0]) * t,
                    pts[i][1] + (pts[i+1][1] - pts[i][1]) * t)
        acc += l
    return pts[-1]


def render_svg(spec, st, containers, sizes, placed, rel, offx, offy, pageW, pageH, title, caption, direction):
    """把布局结果渲染为静态 SVG 预览（零依赖、离线可看）。"""
    node_by_id = {n["id"]: n for n in spec["nodes"]}
    geo = {}
    for n in spec["nodes"]:
        nid = n["id"]
        if nid in rel:
            px, py = placed[n["container"]]
            x = px + offx + rel[nid][0]; y = py + offy + rel[nid][1]
        else:
            x, y = placed[nid][0] + offx, placed[nid][1] + offy
        if nid in containers:
            w, h = containers[nid].get("w", 420), containers[nid].get("h", 280)
        else:
            w, h = sizes[nid]
        geo[nid] = (int(x), int(y), int(w), int(h))

    S = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{pageW}" height="{pageH}" viewBox="0 0 {pageW} {pageH}" font-family="{st["fontFamily"]}" font-size="{st["fontSize"]}">']
    # 箭头 marker（按用到的边颜色）
    edge_cols = []
    for e in spec.get("edges", []):
        if e.get("dash") or e.get("color") == "dashed":
            c = st["dashedColor"]
        else:
            c = st["roles"].get(e.get("color", "solid"), {}).get("stroke") or st["edgeColor"]
        if c not in edge_cols: edge_cols.append(c)
    S.append("<defs>")
    for i, c in enumerate(edge_cols):
        S.append(f'<marker id="arr{i}" markerWidth="11" markerHeight="10" refX="9.4" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>')
    S.append('<filter id="ns" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="2" stdDeviation="2.2" flood-color="#000000" flood-opacity="0.15"/></filter>')
    S.append("</defs>")
    S.append(f'<rect width="{pageW}" height="{pageH}" fill="{st["bg"]}"/>')
    if title:
        S.append(f'<text x="{pageW/2:.0f}" y="38" text-anchor="middle" font-size="{st["titleSize"]}" font-weight="bold" fill="{st["titleColor"]}">{svg_esc(title)}</text>')

    def shape_svg(nid, n):
        x, y, w, h = geo[nid]
        cx, cy = x + w / 2, y + h / 2
        role = n.get("color", "neutral")
        r = st["roles"].get(role, st["roles"]["neutral"])
        fill, stroke = r["fill"], r["stroke"]
        font_c = r.get("font", st["textColor"])
        shape = n.get("shape", "rounded")
        sw = st["strokeWidth"]
        body = []
        common = f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"'
        if shape == "container":
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" fill-opacity="0.55" stroke="{stroke}" stroke-width="{sw}"/>')
            body.append(f'<text x="{x+12}" y="{y+21}" font-size="13" font-weight="bold" fill="{st["titleColor"]}">{svg_esc(n.get("label",""))}</text>')
            return "".join(body)
        if shape == "pill":
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2:.0f}" {common}/>')
        elif shape == "rect":
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(st["radius"],h/2)}" {common}/>')
        elif shape in ("rounded",):
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{st["radius"]}" {common}/>')
        elif shape == "diamond":
            body.append(f'<polygon points="{cx},{y} {x+w},{cy} {cx},{y+h} {x},{cy}" {common}/>')
        elif shape in ("ellipse", "cloud"):
            body.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{w/2}" ry="{h/2}" {common}/>')
        elif shape == "hexagon":
            k = 14
            body.append(f'<polygon points="{x+k},{y} {x+w-k},{y} {x+w},{cy} {x+w-k},{y+h} {x+k},{y+h} {x},{cy}" {common}/>')
        elif shape == "parallelogram":
            k = 14
            body.append(f'<polygon points="{x+k},{y} {x+w},{y} {x+w-k},{y+h} {x},{y+h}" {common}/>')
        elif shape == "document":
            k = 12
            body.append(f'<path d="M{x},{y} L{x+w},{y} L{x+w},{y+h-k} Q{cx},{y+h+8} {x},{y+h-k} Z" {common}/>')
        elif shape == "note":
            k = 16
            body.append(f'<path d="M{x},{y} L{x+w-k},{y} L{x+w},{y+k} L{x+w},{y+h} L{x},{y+h} Z" {common}/>')
            body.append(f'<path d="M{x+w-k},{y} L{x+w-k},{y+k} L{x+w},{y+k}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>')
        elif shape in ("cylinder", "database"):
            ry = 10
            body.append(f'<path d="M{x},{y+ry} L{x},{y+h-ry} A{w/2},{ry} 0 0 0 {x+w},{y+h-ry} L{x+w},{y+ry} A{w/2},{ry} 0 0 0 {x},{y+ry} Z" {common}/>')
            body.append(f'<ellipse cx="{cx}" cy="{y+ry}" rx="{w/2}" ry="{ry}" {common}/>')
        elif shape == "actor":
            u = min(w, h) / 3.2
            cc = f'fill="none" stroke="{stroke}" stroke-width="{sw}"'
            body.append(f'<circle cx="{cx}" cy="{y+u}" r="{u*0.62}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
            body.append(f'<line x1="{cx}" y1="{y+u*1.62}" x2="{cx}" y2="{y+u*2.9}" {cc}/>')
            body.append(f'<line x1="{cx-u}" y1="{y+u*2.1}" x2="{cx+u}" y2="{y+u*2.1}" {cc}/>')
            body.append(f'<line x1="{cx}" y1="{y+u*2.9}" x2="{cx-u*0.8}" y2="{y+h}" {cc}/>')
            body.append(f'<line x1="{cx}" y1="{y+u*2.9}" x2="{cx+u*0.8}" y2="{y+h}" {cc}/>')
        else:
            body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{st["radius"]}" {common}/>')
        # 文本
        sub = n.get("subtitle")
        fs = n.get("fontSize", st["fontSize"])
        sub_c = r.get("font") or st["mutedColor"]  # 角色配了 font 则副标题跟随（高饱和块可读性）
        if shape == "actor":
            ty0 = y + h + 14
            body.append(f'<text x="{cx}" y="{ty0}" text-anchor="middle" font-size="{fs}" fill="{font_c}">{svg_esc(n.get("label",""))}</text>')
            if sub:
                body.append(f'<text x="{cx}" y="{ty0+13}" text-anchor="middle" font-size="9" fill="{sub_c}">{svg_esc(sub)}</text>')
            return "".join(body)
        elif sub:
            body.append(f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" font-size="{fs}" fill="{font_c}">{svg_esc(n.get("label",""))}</text>')
            body.append(f'<text x="{cx}" y="{cy + 14}" text-anchor="middle" font-size="9" fill="{sub_c}">{svg_esc(sub)}</text>')
        else:
            body.append(f'<text x="{cx}" y="{cy + fs*0.36:.0f}" text-anchor="middle" font-size="{fs}" fill="{font_c}">{svg_esc(n.get("label",""))}</text>')
        # 非容器节点统一套柔和投影
        return '<g filter="url(#ns)">' + "".join(body) + "</g>"

    for cid, cn in containers.items():
        S.append(shape_svg(cid, cn))
    for n in spec["nodes"]:
        if n["id"] in containers: continue
        S.append(shape_svg(n["id"], n))

    def anchor(nid, side):
        x, y, w, h = geo[nid]
        return {"top": (x + w / 2, y), "bottom": (x + w / 2, y + h),
                "left": (x, y + h / 2), "right": (x + w, y + h / 2)}[side]

    OPP = {"top": "bottom", "bottom": "top", "left": "right", "right": "left"}
    all_rects = dict(geo)
    for e in spec.get("edges", []):
        if e["from"] not in geo or e["to"] not in geo: continue
        sx, sy, sw_, sh_ = geo[e["from"]]; tx, ty, tw, th = geo[e["to"]]
        dx = (tx + tw / 2) - (sx + sw_ / 2); dy = (ty + th / 2) - (sy + sh_ / 2)
        if e.get("exit"):
            exs = e["exit"]
        else:
            # 同行侧向判定：垂直区间重叠过半且水平分离明显 → 用相向左右锚点（避免连线横穿节点）
            v_ov = min(sy + sh_, ty + th) - max(sy, ty)
            if abs(dx) > 20 and v_ov > 0.5 * min(sh_, th):
                exs = "right" if dx >= 0 else "left"
            elif direction == "TB":
                exs = "bottom" if dy >= 0 else "top"
            else:
                exs = "right" if dx >= 0 else "left"
        ens = e.get("entry") or OPP[exs]
        (ex, ey) = anchor(e["from"], exs); (ix, iy) = anchor(e["to"], ens)
        if e.get("dash") or e.get("color") == "dashed":
            c = st["dashedColor"]; dash = ' stroke-dasharray="6 4"'
        else:
            c = st["roles"].get(e.get("color", "solid"), {}).get("stroke") or st["edgeColor"]; dash = ""
        mi = edge_cols.index(c)
        # 方位感知路由：末段方向必须匹配入口方位（入 left/right → 水平进；入 top/bottom → 垂直进）
        exv, ixv = exs in ("top", "bottom"), ens in ("top", "bottom")
        if exv and ixv:
            if abs(ex - ix) < 2:
                pts = [(ex, ey), (ix, iy)]
                lx, ly = ex, (ey + iy) / 2
            else:
                mid = (ey + iy) / 2
                pts = [(ex, ey), (ex, mid), (ix, mid), (ix, iy)]
                lx, ly = (ex + ix) / 2, mid
        elif not exv and not ixv:
            if abs(ey - iy) < 2:
                pts = [(ex, ey), (ix, iy)]
                lx, ly = (ex + ix) / 2, (ey + iy) / 2
            else:
                mid = (ex + ix) / 2
                pts = [(ex, ey), (mid, ey), (mid, iy), (ix, iy)]
                lx, ly = mid, (ey + iy) / 2
        elif exv:  # 纵出横入：L 型经 (ex, iy)，水平切入左/右锚点
            pts = [(ex, ey), (ex, iy), (ix, iy)]
            lx, ly = (ex + ix) / 2, iy
        else:  # 横出纵入：L 型经 (ix, ey)，垂直切入上/下锚点
            pts = [(ex, ey), (ix, ey), (ix, iy)]
            lx, ly = ix, (ey + iy) / 2
        ded = [pts[0]]
        for p in pts[1:]:
            if abs(p[0] - ded[-1][0]) > 1 or abs(p[1] - ded[-1][1]) > 1:
                ded.append(p)
        pts = ded
        # 避障：穿节点矩形 → 侧移绕行；横线穿容器标题条 → 平移让开（最多 3 轮）
        obs = []
        for nid, r in all_rects.items():
            if nid in (e["from"], e["to"]): continue
            if _pt_in_rect((ex, ey), r) or _pt_in_rect((ix, iy), r): continue  # 端点所在容器合法跨越
            obs.append(r)
        strips = [(all_rects[nid][0], all_rects[nid][1], all_rects[nid][2], 34)
                  for nid in all_rects if nid in containers]  # 容器标题条区（仅水平段避让）
        for _ in range(3):
            changed = False
            newpts = [pts[0]]
            for i in range(len(pts) - 1):
                p, q = pts[i], pts[i + 1]
                is_last = (i == len(pts) - 2)
                pool = list(obs)
                if abs(q[0] - p[0]) >= abs(q[1] - p[1]):  # 水平段额外避让标题条
                    pool += strips
                sub = _avoid_segment(p, q, pool, is_last, prefer=(ix if abs(q[1] - p[1]) >= abs(q[0] - p[0]) else iy))
                if sub:
                    newpts.extend(sub[1:]); changed = True
                else:
                    newpts.append(q)
            if not changed: break
            ded = [newpts[0]]
            for p in newpts[1:]:
                if abs(p[0] - ded[-1][0]) > 1 or abs(p[1] - ded[-1][1]) > 1:
                    ded.append(p)
            pts = ded
        lx, ly = _polyline_mid(pts)
        d = ortho_path(pts)
        S.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{st["edgeWidth"]}"{dash} marker-end="url(#arr{mi})"/>')
        lbl = e.get("label")
        if lbl:
            S.append(f'<text x="{lx:.0f}" y="{ly - 5:.0f}" text-anchor="middle" font-size="10" fill="{st["edgeLabelColor"]}" paint-order="stroke" stroke="{st["bg"]}" stroke-width="4">{svg_esc(lbl)}</text>')

    if caption:
        cap = st["caption"]
        S.append(f'<rect x="20" y="{pageH-46}" width="{pageW-40}" height="30" rx="4" fill="{cap["bg"]}" stroke="{cap["stroke"]}"/>')
        S.append(f'<text x="{pageW/2:.0f}" y="{pageH-26}" text-anchor="middle" font-size="11" font-style="italic" fill="{cap["color"]}">{svg_esc(caption)}</text>')
    S.append("</svg>")
    return "\n".join(S)

def build(spec_path, out_path, style_override=None, title_override=None):
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    styles = load_styles()
    style_name = style_override or spec.get("style", "paper-pastel")
    if style_name not in styles:
        print(f"[warn] 未知风格 '{style_name}'，回退到 paper-pastel"); style_name = "paper-pastel"
    global SUB_COLOR
    st = styles[style_name]; SUB_COLOR = st["mutedColor"]
    # 内联自定义风格：浅合并覆盖（roles 深合并）
    ov = spec.get("styleOverride")
    if isinstance(ov, dict):
        roles = dict(st["roles"])
        for k, v in ov.get("roles", {}).items():
            roles[k] = {**roles.get(k, {}), **v}
        st = {**st, **{k: v for k, v in ov.items() if k != "roles"}, "roles": roles}
    title = title_override or spec.get("title", "")
    caption = spec.get("caption", "")
    direction = spec.get("direction", "TB").upper()

    containers = {n["id"]: n for n in spec["nodes"] if n.get("shape") == "container"}
    sizes = {}
    for n in spec["nodes"]:
        if n["id"] in containers: continue
        w, h = DEFAULT_SIZE.get(n.get("shape", "rounded"), (160, 56))
        w, h = n.get("w", w), n.get("h", h + (12 if n.get("subtitle") and n.get("shape") not in ("actor",) else 0))
        sizes[n["id"]] = (w, h)

    pos, extent = layout(spec, sizes)
    # 容器内子节点坐标 = 相对容器；游离节点默认摆放
    free = [n for n in spec["nodes"] if n["id"] not in containers and "x" not in n and "container" not in n]
    assert all(n["id"] in pos for n in free), "布局遗漏节点"
    placed = {nid: (p[0], p[1]) for nid, p in pos.items()}
    for n in spec["nodes"]:
        if "x" in n and n["id"] not in containers:
            placed[n["id"]] = (n["x"], n["y"])
    # 容器：显式坐标或纵向排列在图下方（避免全部叠在原点）
    if containers:
        free_ids = [n["id"] for n in spec["nodes"] if n["id"] not in containers and n["id"] in placed]
        if free_ids:
            free_maxy = max(placed[nid][1] + sizes[nid][1] for nid in free_ids)
            free_minx = min(placed[nid][0] for nid in free_ids)
        else:
            free_maxy, free_minx = 0, 0
        cursor = free_maxy + 80
        for cid, cn in containers.items():
            if "x" in cn or "y" in cn:
                placed[cid] = (cn.get("x", free_minx), cn.get("y", cursor))
            else:
                placed[cid] = (free_minx, cursor)
            cursor += cn.get("h", DEFAULT_SIZE["container"][1]) + 40
    # 挂载子节点：绝对->相对
    rel = {}
    for n in spec["nodes"]:
        pid = n.get("container")
        if pid and pid in containers:
            inner_x = n.get("x", 24); inner_y = n.get("y", 60)
            rel[n["id"]] = (inner_x, inner_y)
    # 页面范围
    xs = [p[0] for p in placed.values()] or [0]
    ys = [p[1] for p in placed.values()] or [0]
    for nid, (x, y) in placed.items():
        if nid in containers:
            w, h = containers[nid].get("w", 420), containers[nid].get("h", 280)
        else:
            w, h = sizes[nid]
        xs += [x, x + w]; ys += [y, y + h]
    minx, maxx = min(xs), max(xs); miny, maxy = min(ys), max(ys)
    M = 60
    offx = M - minx; offy = M - miny + (56 if title else 0)
    pageW = int(maxx - minx + 2 * M)
    pageH = int(maxy - miny + 2 * M + (56 if title else 0) + (56 if caption else 0))

    out = []
    out.append('<mxfile host="app.diagrams.net" agent="drawio-diagrams-skill" version="24.7.7">')
    out.append(f'  <diagram id="d1" name="Page-1">')
    out.append(f'    <mxGraphModel dx="1000" dy="700" grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{pageW}" pageHeight="{pageH}" math="0" shadow="0" background="{st["bg"]}">')
    out.append('      <root>')
    out.append('        <mxCell id="0"/><mxCell id="1" parent="0"/>')
    # 标题
    nid = 2; ids = {}
    if title:
        ts = f'text;html=1;align=center;verticalAlign=middle;fontFamily={st["fontFamily"]};fontSize={st["titleSize"]};fontStyle=1;fontColor={st["titleColor"]};'
        out.append(f'        <mxCell id="title" value="{esc_attr(title)}" style="{ts}" vertex="1" parent="1"><mxGeometry x="20" y="14" width="{pageW-40}" height="36" as="geometry"/></mxCell>')
    # 容器在前
    for cid, cn in containers.items():
        x, y = placed[cid]; X, Y = int(x + offx), int(y + offy)
        w = cn.get("w", DEFAULT_SIZE["container"][0]); h = cn.get("h", DEFAULT_SIZE["container"][1])
        ids[cid] = nid
        v = html.escape(str(cn.get("label", "")))
        stl = build_node_style(st, cn)
        out.append(f'        <mxCell id="{nid}" value="{v}" style="{stl}" vertex="1" parent="1"><mxGeometry x="{X}" y="{Y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        nid += 1
    # 节点
    for n in spec["nodes"]:
        if n["id"] in containers: continue
        if n["id"] in rel:
            rx, ry = rel[n["id"]]
            X, Y = int(rx), int(ry + 0)
            parent = ids[n["container"]]
        else:
            x, y = placed[n["id"]]; X, Y = int(x + offx), int(y + offy)
            parent = "1"
        w, h = sizes[n["id"]]
        v = node_value(n)
        stl = build_node_style(st, n)
        out.append(f'        <mxCell id="{nid}" value="{v}" style="{stl}" vertex="1" parent="{parent}"><mxGeometry x="{X}" y="{Y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        ids[n["id"]] = nid; nid += 1
    # 边
    for e in spec.get("edges", []):
        if e["from"] not in ids or e["to"] not in ids: continue
        v = html.escape(str(e.get("label", "")))
        stl = build_edge_style(st, e)
        out.append(f'        <mxCell id="{nid}" value="{v}" style="{stl}" edge="1" parent="1" source="{ids[e["from"]]}" target="{ids[e["to"]]}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        nid += 1
    # 底部说明条
    if caption:
        cs = f'rounded=1;arcSize=4;whiteSpace=wrap;html=1;fillColor={st["caption"]["bg"]};strokeColor={st["caption"]["stroke"]};fontColor={st["caption"]["color"]};fontSize=11;fontFamily={st["fontFamily"]};fontStyle=2;'
        out.append(f'        <mxCell id="caption" value="{esc_attr(caption)}" style="{cs}" vertex="1" parent="1"><mxGeometry x="20" y="{pageH-46}" width="{pageW-40}" height="30" as="geometry"/></mxCell>')
    out.append('      </root>')
    out.append('    </mxGraphModel>')
    out.append('  </diagram>')
    out.append('</mxfile>')
    xml = "\n".join(out)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"[ok] 已生成 {out_path}  (风格: {style_name} · {styles[style_name]['label']})")

    # 静态 SVG 预览（零依赖，离线可看）
    svg_code = render_svg(spec, st, containers, sizes, placed, rel, offx, offy, pageW, pageH, title, caption, direction)
    svg_path = os.path.splitext(out_path)[0] + ".svg"
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_code)
    print(f"[ok] 已生成 {svg_path}")

    # 轻量预览页（内嵌 SVG，无需网络）
    tpl_path = os.path.join(HERE, "..", "assets", "preview-template.html")
    try:
        with open(tpl_path, encoding="utf-8") as f: tpl = f.read()
        assert "</script" not in svg_code.lower()
        fname = os.path.splitext(os.path.basename(out_path))[0] + ".drawio"
        html_out = (tpl.replace("__SVG_CODE__", svg_code)
                       .replace("__TITLE__", esc_attr(title or "Diagram Preview"))
                       .replace("__FILE__", fname))
        pv = os.path.splitext(out_path)[0] + ".preview.html"
        with open(pv, "w", encoding="utf-8") as f: f.write(html_out)
        print(f"[ok] 已生成预览 {pv}")
    except FileNotFoundError:
        print("[warn] 未找到预览模板，跳过预览生成")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("-o", "--out", default="diagram.drawio")
    ap.add_argument("--style")
    ap.add_argument("--title")
    a = ap.parse_args()
    build(a.spec, a.out, a.style, a.title)

if __name__ == "__main__":
    main()
