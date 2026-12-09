---
name: drawio-diagrams
description: 基于 draw.io (mxGraph XML) 的图表绘制技能，用于制作流程图、架构图、时序图、泳道图、状态机、ER 图、思维导图、组织架构图等各类图表。产出可在 draw.io / diagrams.net 中继续编辑的 .drawio 文件，并附带 HTML 实时预览。默认使用「奶油纸感」柔和粉彩风格（奶油底色 + 粉彩圆角节点 + 节点内小字副标题 + 灰调连线 + 底部斜体说明条），另内置 31 种可一句话切换的风格预设（暗色、蓝图、手绘、赛博朋克、极简黑白、Ant Design、Dracula、Nord 等）。当用户要求画流程图 / 架构图 / 拓扑图 / 结构图 / 示意图 / draw.io 图 / 需要可二次编辑的图表文件时使用。
agent_created: true
---

# drawio-diagrams — draw.io 图表绘制技能

## 目标

把用户的描述编译成高质量、可直接在 draw.io / diagrams.net 打开继续编辑的 `.drawio` 文件，默认呈现「奶油纸感」粉彩风格；用户指定其他风格或图表类型时按风格库与图型配方执行。

## 产出物（每次绘图都要有）

1. `<名称>.drawio` — 主交付物，mxGraph XML，可在 draw.io / diagrams.net / VS Code 插件中打开编辑
2. `<名称>.svg` — 静态矢量预览（由内置渲染器生成，零依赖、离线可看、可直接插图）
3. `<名称>.preview.html` — 轻量预览页（内嵌 SVG，无需网络）
4. （可选）PNG/PDF 导出 — 仅当用户明确要位图，且本机装有 draw.io 桌面版时用 `scripts/export_drawio.py`

## 工作流

### 第 0 步：输入解析（文字 → 图表结构）

用户输入可能是**一段文字、一篇文章、要点清单、会议纪要、Markdown 或现成 JSON**——不必要求 JSON，先从文字中提取结构：

1. **步骤/阶段**：按时间顺序词切分（首先/然后/接着/最后/完成后/提交给…），每个动词短语 → 一个节点；产出物名词（报告/文档/审批单）→ `document` 形状
2. **分支**：条件词（如果/是否/通过？/紧急？）→ 菱形判定节点，各分支出口用 `label` 标注条件（如"通过/不通过"）
3. **汇流**：多分支汇入同一下一步 → 正常连线，必要时一条用 `dash` 区分主次
4. **角色/泳道**：出现多个主体（客服/开发/客户）且各自有连续动作 → 考虑 container 泳道
5. **风格/布局**：用户没说就用默认 `paper-pastel`；节点 9 个以内用自动布局，更多或含分支汇流时给显式坐标（主干居中一列、分支左右展开，参照 assets/example-paper-pastel.json）
6. 提取后结构有歧义（分支条件不明、主体职责不清）→ 一句话向用户确认，不要自行编造

提取完成后按下面常规流程继续（第 1 步起）。

### 第 1 步：确认结构与风格

从用户输入中提取：节点清单、连接关系、分组/泳道、层级方向（上下 TB / 左右 LR）。

- 用户未指定风格 → **默认 `paper-pastel`**（奶油纸感），不必询问。**风格基准图见 `assets/reference-paper-pastel.png`**，完整示例规格见 `assets/example-paper-pastel.json`；构图约定：主线纵向居中一条线、判定菱形 + 左侧共用返工通道、间距 ≥44px、节点宽 170–200
- 用户说了风格关键词（如"暗色""手绘""商务""赛博朋克"）→ 从 `scripts/styles.json` 中匹配最接近的风格名；完整清单见 `references/styles.md`
- 用户描述了一种全新风格 → 在 spec JSON 内联自定义（见下"自定义风格"），不要改 styles.json
- 结构有重大歧义（如节点归属、流向不明）→ 先用一句话确认，再动手

### 第 2 步：写规格 JSON

把图表写成 spec JSON 文件（放到工作目录，如 `<图表名>.json`），格式：

```json
{
  "style": "paper-pastel",
  "title": "顶部大标题（可省略）",
  "caption": "底部斜体说明条（可省略）",
  "direction": "TB",
  "nodes": [
    { "id": "a", "label": "主文字", "subtitle": "节点内小字副标题", "shape": "rounded", "color": "primary" },
    { "id": "decide", "label": "是否通过?", "shape": "diamond", "color": "warning" },
    { "id": "event", "label": "tool_start", "shape": "pill", "color": "accent" },
    { "id": "db", "label": "MySQL", "shape": "database", "color": "info" }
  ],
  "edges": [
    { "from": "a", "to": "b", "label": "边文字" },
    { "from": "a", "to": "c", "dash": true, "label": "注释引用" },
    { "from": "a", "to": "d", "color": "danger", "exit": "bottom", "entry": "top" },
    { "from": "a", "to": "e", "curved": true }
  ]
}
```

**节点字段**：`id`(必填)、`label`、`subtitle`(节点内小字，默认风格的核心特征)、`shape`、`color`(色彩角色)、`w`/`h`(显式尺寸)、`x`/`y`(显式坐标，给了就不参与自动布局)、`container`(挂载到泳道 id)、`fontSize`

**shape 取值**：`rect` `rounded`(默认) `pill`(事件/标签胶囊) `diamond`(判断) `ellipse` `hexagon` `parallelogram`(输入/输出) `document` `note` `cloud` `cylinder` `database` `actor`(人形) `container`(泳道容器)

**color 角色**：`primary`(主色/核心模块) `success`(成功/正向) `info`(信息/数据) `neutral`(中性，默认) `warning`(警示/校准) `danger`(错误/风险) `accent`(强调/事件胶囊)——每个角色映射到当前风格的具体 fill/stroke/font，换风格自动换色

**边字段**：`from` `to`(必填)、`label`、`dash`(虚线，用于注释/引用)、`color`(`solid`|角色名|`dashed`)、`curved`(平滑曲线)、`exit`/`entry`(`top`/`bottom`/`left`/`right` 连接点提示)

**泳道（容器）**：节点 `"shape": "container"` 定义泳道（label 为标题），子节点用 `"container": "<泳道id>"` 挂载，坐标相对泳道左上角（可用 `x`,`y` 微调）。泳道需显式给 `x,y,w,h`。

自动布局为分层布局（最长路径分层 + 重心排序减交叉）；复杂图建议给关键节点显式 `x,y`。

### 第 3 步：生成与交付

```bash
python <skill目录>/scripts/build_drawio.py <spec>.json -o <图表名>.drawio
# 可选 --style <风格名> --title "标题"（命令行覆盖 spec 里的值）
```

脚本同时生成同名 `.svg`（静态矢量预览）和 `.preview.html`（内嵌 SVG 的轻量页面，无需网络）。用 present_files 一起交付：**先 .drawio，后 preview.html（或 .svg）**。

注意：SVG 预览是内置渲染器生成的近似效果（支持的 shape 与 .drawio 一致，细节渲染以 draw.io 打开为准）；不要用 diagrams.net 在线 viewer 内嵌 HTML 做预览——它依赖 CDN、对复杂图有视口裁剪问题，已废弃该方案。

用户要位图/矢量图时：

```bash
python <skill目录>/scripts/export_drawio.py <图表名>.drawio -f png -o <图表名>.png
```

未装 draw.io 桌面版会提示失败，此时交付 .drawio + preview.html 即可，并告知用户可在 https://app.diagrams.net 打开编辑后自行导出。

用户想挑风格 / 不确定用哪种风格时，一键生成全风格对比画廊：

```bash
python <skill目录>/scripts/make_gallery.py <spec>.json
# 可选: --styles a,b,c（子集）  -o <画廊.html>  --dir <产物目录>
```

产出 `<spec名>-gallery.html`（全部风格内嵌 SVG 的卡片画廊）+ `<spec名>-gallery/` 下各风格独立三件套。效果样例见 `assets/example-styles-gallery.html`。

**默认风格基准**：`assets/reference-paper-pastel.png`（paper-pastel 基准效果图）+ `assets/example-paper-pastel.json`（对应规格示例）。默认风格按此图构图：主线纵向居中、判定菱形 + 左侧共用返工通道、间距 ≥44px、节点宽 170–200。

### 自定义风格（用户描述全新风格时）

在 spec JSON 里内联 `"styleOverride"` 对象（与 `scripts/styles.json` 条目同构），脚本会用它整体替换所选风格：

```json
{ "style": "paper-pastel", "styleOverride": { "bg": "#101010", "edgeColor": "#00FF88", "roles": { "primary": { "fill": "#123456", "stroke": "#ABCDEF" } } } }
```

### 质量检查（交付前）

- 节点 id 无重复；edge 的 from/to 均存在
- 带副标题的节点默认自动加高 12px；文字过长给 `w` 或缩短文案
- 密集交叉边给 `exit`/`entry` 提示；判断分支用 diamond
- 深色风格检查文字对比度（styles.json 已配好，勿只改 fill 不改 font）

## 参考文件

- `scripts/styles.json` — 31 种风格的机器可读色板（脚本的唯一风格来源）
- `references/styles.md` — 风格清单速览（含适用场景），向用户介绍风格时用
- `references/diagram-recipes.md` — 各图型（时序/泳道/状态机/ER/思维导图/鱼骨图/网络拓扑等）的绘制配方与 shape 搭配建议
