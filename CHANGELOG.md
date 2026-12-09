# Changelog

## 1.0.4 (2026-12-09)

- 新增 `scripts/make_gallery.py`：一份 spec 全风格渲染 + 对比画廊 HTML
- 默认风格登记基准图 `assets/reference-paper-pastel.png` + 示例规格
- 渲染器精修：方位感知路由（连线末段匹配入口方位）、拐角圆弧化、节点柔和投影、箭头加大
- 新增 GitHub 标准仓库形态（README / LICENSE / CHANGELOG / examples）

## 1.0.3 (2026-12-09)

- 预览方案重构：废弃 diagrams.net CDN viewer（依赖在线、视口裁剪不可靠），改为内置 SVG 渲染器
- 产出物变为三件套：`.drawio` + `.svg` + `.preview.html`，完全离线可用
- 修复多容器默认堆叠在原点的 bug

## 1.0.2 (2026-12-09)

- 修复 draw.io 打开报 `Unescaped '<'`：节点 HTML 副标题双重转义

## 1.0.1 (2026-12-09)

- 修复 preview.html 打不开：JSON 注入改为 `<script type="application/json">` 块

## 1.0.0 (2026-12-09)

- 首个版本：spec JSON → .drawio/.preview.html，31 种风格，分层自动布局
