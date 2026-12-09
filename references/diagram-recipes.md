# 图型绘制配方

各图型的节点/边搭配约定。所有图型共用 SKILL.md 中的 spec JSON 格式，这里只写"怎么搭"。

## 流程图（flowchart）

- 开始/结束：`pill` + `success`/`danger`；普通步骤：`rounded`；判断：`diamond` + `warning`
- 判断分支边必须有 `label`（"是"/"否"），并用 `exit`/`entry` 区分两侧：左分支 `exit:"left"`，右分支 `exit:"right"`
- 数据库/外部系统：`database`/`cylinder` + `info`
- 异常/失败路径边用 `"color":"danger"`，回退/补偿用 `"dash":true`

## 泳道图（swimlane）

- 每个角色一个 `"shape":"container"` 节点（label=角色名），显式给 `x,y,w,h`
- TB 流向：泳道纵向并排（x 递增），子节点 y 从 60 起按步骤递增
- 子节点一律 `"container":"<泳道id>"`，坐标相对泳道内部（注意容器标题占顶部 32px）
- 跨泳道边正常写 from/to（挂载节点的边仍写在顶层 edges）

## 时序图（sequence）

- 参与者：`actor` 或 `pill`，显式 `x,y` 顶部一字排开（GAP≈160）
- 生命线：从每个参与者向下的虚线边（`"dash":true`，通向底部一个隐形小节点）
- 消息：参与者之间的横向边 + `label`；同步消息实线，返回消息 `"dash":true`
- 显式坐标为主，自动布局不适合时序图

## 状态机（state machine）

- 状态：`rounded` + `neutral`；初始态：实心 `ellipse`（小，`color:"primary"`）；终态：双圈用 `ellipse` + `accent`
- 转移边 `label` 写触发事件；自环转移写两条边（from=to）draw.io 会自动渲染回环

## ER 图

- 实体：`rect`，实体名放 `label`、属性放 `subtitle`（逗号分隔）
- 关系：`diamond` 放中间；边 `label` 写基数（1:1 / 1:N / N:M）
- 主外键可在 subtitle 前缀 `PK:` `FK:` 标注

## 思维导图（mindmap）

- `direction:"LR"`；中心主题：`ellipse` + `primary`
- 分支层级依次：`rounded`（一级，各色 role 区分分支）→ `pill`（二级叶子）
- 同分支的子节点 `color` 保持一致以形成色块分组；叶子边可用 `"curved":true`

## 组织架构图（org chart）

- `direction:"TB"`；顶层 `rounded`+`primary`；同级用不同 role 区分部门
- 人名节点 `actor` 放在所属部门下方，或直接用 rounded 节点 `subtitle` 写职位

## 网络拓扑 / 部署架构

- 网段/集群边界：`container`（虚线边界可在生成后于 draw.io 中微调）
- 设备：路由器/交换机 `hexagon`、服务器 `rect`、云/外网 `cloud`、数据库 `database`
- 主链路边 `solid`，备用链路 `"dash":true` + `label:"备用"`

## 时间线（timeline）

- `direction:"LR"` 或 TB；里程碑 `pill`，事件节点 `rounded` + `subtitle` 写日期
- 相位分组用 `container`

## 鱼骨图（fishbone / 因果图）

- 鱼头：`rect` + `danger`（问题）在最右；主骨：长横向边
- 大骨（原因类别）：`parallelogram` 显式坐标斜向排列；小骨边 `"dash":true`
- 鱼骨图必须全部显式 `x,y`，不要用自动布局

## 漏斗 / 金字塔 / 韦恩图

- 漏斗：`parallelogram` 逐层变窄（显式 w 递减，居中对齐）
- 金字塔：`parallelogram` 逐层变窄堆叠，`direction:"TB"` 显式坐标
- 韦恩图：两个 `ellipse` 半透明叠放——需在 draw.io 中手动调 opacity，或用 `styleOverride` 设 `"fillOpacity": 40`

## 通用原则

1. 图复杂（>15 节点或时序/鱼骨/韦恩）→ 关键节点给显式坐标
2. 色彩语义保持全图一致：同一 role 不要混用两种含义
3. `caption` 一句话总结图的"看点"（参考图风格的重要组成部分，别省略）
4. 副标题 `subtitle` 是默认风格的灵魂：主标签写"是什么"，副标题写"补充说明/状态/职责"
