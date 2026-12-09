<div align="center">

# drawio-diagrams

**一句话生成 draw.io 流程图 · 31 种内置风格 · 零依赖离线预览**

JSON 规格进，`.drawio` + `.svg` + `.preview.html` 三件套出。
默认风格复刻手账纸感（奶油底 × 柔和粉彩 × 圆角连线），支持全风格画廊对比挑选。

![styles](https://img.shields.io/badge/styles-31-8A63D2) ![license](https://img.shields.io/badge/license-MIT-green) ![format](https://img.shields.io/badge/output-drawio%20%7C%20svg%20%7C%20html-ECEAE0)

</div>

---

## ✨ 特性

- **`.drawio` 可继续编辑** — 输出标准 mxGraph XML，draw.io / diagrams.net / VS Code 插件直接打开
- **零依赖离线预览** — 内置 SVG 渲染器，`.preview.html` 无需网络、无 CDN、无视口裁剪
- **31 种风格** — 暗色 / 商务 / 清新 / 质感四大类，一键切换或内联 `styleOverride` 自定义
- **智能布局** — 最长路径分层 + 重心排序自动布局；复杂图支持显式坐标精调
- **方位感知路由** — 连线末段方向匹配入口方位、拐角圆弧化、杜绝歪斜与贴边
- **全风格画廊** — 一条命令把同一张图跑遍所有风格，拼成对比画廊页
- **12 类图型配方** — 流程图 / 泳道 / 时序 / 状态机 / ER / 鱼骨等约定文档

## 🖼️ 默认风格参考

`paper-pastel`（奶油纸感）—— 主线纵向居中、判定菱形 + 左侧共用返工通道、
奶油底 `#ECEAE0`、粉彩节点、节点内小字副标题、柔和投影：

![paper-pastel 基准图](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/assets/reference-paper-pastel.png)

> 基准图规格：[assets/example-paper-pastel.json](assets/example-paper-pastel.json)

## 🎨 风格画廊

同一张「立项至验收」流程图 × 31 种风格，按类预览（图均为脚本自动导出）：

**暗色系（9 种）**

![暗色系风格](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/assets/gallery/dark.png)

**商务 / 工程系（8 种）**

![商务工程系风格](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/assets/gallery/business.png)

**清新 / 暖色系（8 种）**

![清新暖色系风格](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/assets/gallery/fresh.png)

**质感系（6 种）**

![质感系风格](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/assets/gallery/texture.png)

交互版画廊（可缩放）见 **[assets/example-styles-gallery.html](assets/example-styles-gallery.html)**，或用自己的图一键生成：

```bash
python scripts/make_gallery.py examples/project-lifecycle.json
# → project-lifecycle-gallery.html + project-lifecycle-gallery/ 下 31 套产物
```

<details>
<summary><b>风格清单（31 种）</b></summary>

**暗色系**

| 风格名 | 说明 |
|---|---|
| `midnight` | 深色模式（午夜蓝灰） |
| `dracula` | Dracula 配色 |
| `cyberpunk-neon` | 赛博朋克霓虹（黑底霓光） |
| `nord` | Nord 冷色北欧 |
| `ocean-deep` | 深海青蓝 |
| `retro-80s` | 复古80年代（蒸汽波） |
| `chalkboard` | 黑板粉笔 |
| `wong-kar-wai` | 墨绿霓虹王家卫（暗调复古港风） |
| `blueprint` | 工程蓝图（深蓝底白线） |

**商务 / 工程系**

| 风格名 | 说明 |
|---|---|
| `classic-blue` | draw.io 官方经典蓝 |
| `corporate-navy` | 商务藏青 |
| `ant-design` | Ant Design 组件风 |
| `github-light` | GitHub Light 文档风 |
| `steel-industry` | 钢铁工业灰蓝 |
| `brutalist` | 粗野主义（超粗边框高对比） |
| `minimal-mono` | 黑白极简 |
| `solarized-light` | Solarized Light |

**清新 / 暖色系**

| 风格名 | 说明 |
|---|---|
| `sakura` | 樱花粉（浅粉纸感） |
| `mint-fresh` | 薄荷清新 |
| `forest` | 森林绿（浅底） |
| `sunset-warm` | 落日暖橙 |
| `terracotta` | 陶土大地色 |
| `coffee-mocha` | 咖啡摩卡 |
| `grape` | 葡萄紫（轻奢紫罗兰） |
| `candy-pastel` | 糖果粉彩（高饱和马卡龙） |

**质感系**

| 风格名 | 说明 |
|---|---|
| `paper-pastel` | 奶油纸感（**默认**，柔和粉彩手账风） |
| `sketch-hand` | 手绘涂鸦（sketchy 抖动线） |
| `lego` | 积木乐高（粗描边亮色块） |
| `glassmorphism` | 磨砂玻璃（渐变浅底半透明） |
| `gradient-modern` | 现代渐变圆角（产品发布会风） |
| `newsprint` | 报纸印刷（衬线+网点灰） |

完整机器可读色板：[scripts/styles.json](scripts/styles.json) · 选型速查：[references/styles.md](references/styles.md)

</details>

## 🚀 快速开始

### 输入形式：文字 / 文章 / JSON 都行

**最常用的方式：直接给一段文字**——按时间顺序描述一个过程、一篇流程说明、一份会议纪要、一篇操作手册都可以：

> 用户反馈的问题先由客服收集整理，形成缺陷报告后提交给开发团队。开发定位问题：如果是紧急缺陷，立即修复并走热修复发布通道；否则进入正常版本迭代排期。修复完成后必须经过测试验证，验证通过才能发布上线。上线后由客服跟进回访，确认用户满意后关闭工单。

自动提取为流程图（识别顺序词、分支条件、参与角色、产出物）：

![从文字生成的缺陷处理流程](https://cdn.jsdelivr.net/gh/caichuli/drawdiagrams@main/examples/from-text/defect-flow.svg)

完整对照（原文 → 提取的 spec → 生成结果）见 [examples/from-text/](examples/from-text/)。

也可以直接写结构化 spec JSON（见 [规格说明](#-规格说明)），或介于两者之间——只给要点清单，由 Agent 补全布局细节。

### 1. 写规格 JSON

```json
{
  "style": "paper-pastel",
  "title": "软件项目立项至验收流程",
  "direction": "TB",
  "nodes": [
    { "id": "start", "label": "立项申请", "shape": "pill", "color": "accent",
      "w": 130, "x": 465, "y": 30 },
    { "id": "d4", "label": "测试通过？", "shape": "diamond", "color": "warning",
      "w": 170, "h": 90, "x": 445, "y": 450 }
  ],
  "edges": [
    { "from": "start", "to": "d4" },
    { "from": "d4", "to": "rework", "label": "不通过",
      "exit": "left", "entry": "right", "color": "danger" }
  ]
}
```

完整可运行示例：[examples/project-lifecycle.json](examples/project-lifecycle.json)（产出见同目录三件套）

### 2. 生成

```bash
python scripts/build_drawio.py spec.json -o my-diagram.drawio
# 可选: --style <风格名>  --title "标题"
```

一次产出三个文件：

| 文件 | 用途 |
|---|---|
| `my-diagram.drawio` | 主交付物，draw.io / diagrams.net 可打开继续编辑 |
| `my-diagram.svg` | 静态矢量预览，零依赖可直接嵌入文档/网页 |
| `my-diagram.preview.html` | 内嵌 SVG 的轻量预览页，离线可看 |

### 3. 挑风格 / 对比

```bash
python scripts/make_gallery.py spec.json                  # 全部 31 种
python scripts/make_gallery.py spec.json --styles midnight,blueprint   # 子集
```

### 4. 导出位图（可选）

```bash
python scripts/export_drawio.py my-diagram.drawio -f png -o my-diagram.png
```

> 需要本机装有 draw.io 桌面版；未安装时用 [app.diagrams.net](https://app.diagrams.net) 打开后手动导出。

## 📖 规格说明

| 字段 | 说明 |
|---|---|
| `style` | 风格名，缺省 `paper-pastel`；可用 `styleOverride` 内联自定义 |
| `title` / `caption` | 顶部大标题 / 底部斜体说明条（均可省略） |
| `direction` | 布局方向 `TB`（上下，默认）/ `LR`（左右） |
| `nodes[].shape` | `rounded` `pill` `diamond` `ellipse` `hexagon` `parallelogram` `document` `note` `cylinder` `actor` `container` |
| `nodes[].color` | 角色：`primary` `info` `success` `warning` `danger` `neutral` `accent` |
| `nodes[].subtitle` | 节点内小字副标题（双行效果） |
| `nodes[].x,y,w,h` | 显式坐标/尺寸；复杂图（含回环边、返工通道）建议显式指定 |
| `edges[].label` | 边标签（带底色光晕，自动避让） |
| `edges[].exit` / `entry` | 连接点 `top` `bottom` `left` `right` |
| `edges[].dash` | 虚线（用于返工/注释/引用） |

更多约定（泳道容器、时序图、ER 图等 12 类配方）：[references/diagram-recipes.md](references/diagram-recipes.md)

Agent 技能入口（供 WorkBuddy 等 Agent 加载）：[SKILL.md](SKILL.md)

## 📁 目录结构

```
drawio-diagrams/
├── README.md                          ← 本文件
├── SKILL.md                           ← Agent 技能入口文档
├── LICENSE
├── scripts/
│   ├── build_drawio.py                # 核心：spec JSON → .drawio/.svg/.preview.html
│   ├── make_gallery.py                # 全风格对比画廊生成器
│   ├── export_drawio.py               # PNG/PDF 位图导出（需 draw.io 桌面版）
│   └── styles.json                    # 31 种风格机器可读色板
├── assets/
│   ├── reference-paper-pastel.png     # 默认风格基准图
│   ├── example-paper-pastel.json      # 基准图规格示例
│   ├── example-styles-gallery.html    # 31 风格画廊样例
│   └── preview-template.html          # 预览页模板
├── references/
│   ├── styles.md                      # 风格选型速查
│   └── diagram-recipes.md             # 12 类图型配方
└── examples/
    ├── project-lifecycle.*            # 完整示例（spec + 三件套）
    ├── from-text/                     # 文字输入 → 流程图 演示
    └── bufferqueue/                   # Android BufferQueue 四图（架构/步骤/状态机/内部流程）
```

## ❓ FAQ

**Q: draw.io 打开报 `Unescaped '<'`？**
v1.0.2 已修复（HTML 副标题双重转义）。请使用最新版脚本重新生成。

**Q: preview.html 打不开 / 空白？**
v1.0.3 起预览改为内置 SVG 渲染，无外部依赖。旧版依赖 diagrams.net CDN viewer 的方案已废弃。

**Q: 回环边（返工/循环）布局乱了？**
自动布局对环不可靠。建议参照示例：返工走独立节点 + 显式 `exit`/`entry` 锚点，或给整条链显式坐标。

**Q: 想要自己的风格？**
在 spec 里内联 `styleOverride`（与 styles.json 条目同构，浅合并），不要直接改 styles.json。

## 📄 License

[MIT](LICENSE)
