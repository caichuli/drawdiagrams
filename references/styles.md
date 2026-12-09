# 风格预设清单（31 种）

机器可读色板唯一来源：`scripts/styles.json`。本表用于向用户介绍和按关键词选型。
所有风格都支持：`title`(大标题)、`caption`(底部说明条)、节点副标题小字、实/虚线、曲线/正交连线。

## 默认风格

| 名称 | 说明 |
|------|------|
| `paper-pastel` ★默认 | 奶油纸底 `#ECEAE0` + 柔和粉彩圆角节点 + 节点内 9px 小字副标题 + 灰调连线 + 橙色事件胶囊 + 蓝色虚线注释。手账/杂志感，适合讲解文、汇报配图 |

## 经典与办公

| 名称 | 适用场景 |
|------|----------|
| `classic-blue` | draw.io 官方经典配色，最通用 |
| `corporate-navy` | 商务汇报、董事会材料，藏青+金点缀 |
| `ant-design` | 互联网产品文档、技术方案评审 |
| `github-light` | 开源项目 README / 技术博客 |
| `steel-industry` | 工业风灰蓝，制造/基建方案 |
| `minimal-mono` | 黑白极简，印刷与论文 |
| `newsprint` | 报纸衬线印刷感，专栏配图 |
| `gradient-modern` | 产品发布会风，纯色块圆角无边框 |

## 深色系

| 名称 | 适用场景 |
|------|----------|
| `midnight` | 通用深色模式，夜览友好 |
| `cyberpunk-neon` | 黑底霓光，科技感拉满 |
| `dracula` | 经典 Dracula 编辑器配色，程序员向 |
| `nord` | 北欧冷色，优雅暗色 |
| `ocean-deep` | 深海青蓝，数据平台/监控大屏 |
| `retro-80s` | 蒸汽波复古霓虹 |
| `wong-kar-wai` | 墨绿+暖金暗调港风，有故事感 |
| `chalkboard` | 黑板粉笔（sketchy 手绘线），教学场景 |

## 工程与技术

| 名称 | 适用场景 |
|------|----------|
| `blueprint` | 深蓝底白线工程蓝图，架构/施工示意 |
| `lego` | 粗描边亮色积木块，活泼易懂的科普 |

## 浅色清新

| 名称 | 适用场景 |
|------|----------|
| `sakura` | 樱花粉纸感 |
| `candy-pastel` | 高饱和马卡龙糖果色 |
| `mint-fresh` | 薄荷绿清新 |
| `forest` | 森林绿，环保/自然主题 |
| `solarized-light` | Solarized 经典浅色 |
| `grape` | 轻奢紫罗兰 |
| `coffee-mocha` | 咖啡大地色，衬线字体 |
| `terracotta` | 陶土暖棕，人文/手作主题 |
| `sunset-warm` | 落日暖橙 |

## 特殊质感

| 名称 | 适用场景 |
|------|----------|
| `sketch-hand` | Comic Sans + sketchy 抖动线，涂鸦手绘 |
| `brutalist` | 超粗黑边框+高饱和撞色，海报感强 |
| `glassmorphism` | 半透明磨砂玻璃节点（iOS 风） |

## 风格选型关键词映射

用户说… → 用…：

- 「手绘 / 涂鸦 / 可爱」→ `sketch-hand` / `chalkboard` / `lego`
- 「暗色 / 深色 / 夜间」→ `midnight`（通用） / `dracula`（程序员） / `cyberpunk-neon`（炫酷）
- 「商务 / 正式 / 汇报」→ `corporate-navy` / `classic-blue` / `steel-industry`
- 「科技 / 极客 / 黑客」→ `cyberpunk-neon` / `dracula` / `nord`
- 「清新 / 温柔 / 女生」→ `sakura` / `mint-fresh` / `candy-pastel`
- 「复古 / 文艺 / 杂志」→ `newsprint` / `coffee-mocha` / `wong-kar-wai` / `terracotta`
- 「简单 / 极简 / 打印」→ `minimal-mono` / `github-light`
- 「炫 / 帅 / 演讲大屏」→ `gradient-modern` / `retro-80s` / `brutalist` / `glassmorphism`
- 「工程 / 蓝图 / 施工」→ `blueprint`
- 「论文 / 学术」→ `minimal-mono` / `solarized-light` / `classic-blue`
