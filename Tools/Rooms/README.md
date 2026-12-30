# 风栖邮湾 · 室内建模

## 设计

将一间 8 × 7.2 米的斜顶厅按视线分为三个层次。正对入口是黄铜火炉、石砌炉口和风栖湖浮雕，客人抬头能看见桁架与雕花铜灯。窗帘、手账、花器、挂钟和可辨的职业工具承接近景。书房、邮局、磨坊分别更换左右家具与后墙柜，保留相同地面坐标。室内无相机、真实光源或投影地板混入资产。

```mermaid
flowchart LR
  Workshop[基础几何与建筑细部库] --> Shell[木构共用室内]
  Workshop --> Sets[三套活动陈设]
  Shell --> Import[项目统一网格导入]
  Sets --> Import
  Import --> Runtime[碰撞、交互和灯光]
```

```mermaid
sequenceDiagram
  actor Player as 玩家
  participant Scene as 房屋入口
  participant Room as 休憩厅
  participant Set as 家具层
  Player->>Scene: 进屋
  Scene->>Room: 激活墙体与公共坐标
  Room->>Set: 选择职业主题
  Set->>Room: 返回灯与座椅锚点
  Room->>Player: 显示室内第一视角
```

采用 Blender 米制，正面朝 -Y，地面 z=0，入口 (0,-3.6,0)。[Blender 的 Bevel](https://docs.blender.org/manual/en/latest/modeling/modifiers/generate/bevel.html) 用于门框、家具和书脊的实际边角。按 [Unity URP](https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/universal-render-pipeline/urp-reference/universalrp-asset) 控制局部光源数量。发光芯和不发光的彩釉部分独立标识。动态火舌、钟摆和灯具锚点通过 WP_ 标签传递。临时灯光仅用于离线检查，不写入交付资产。

## 碰撞和交互

以下坐标为 Blender 平面 (x,y)，顺序为中心、宽度、深度与高度，Unity 使用 (-x,z,-y)。

| 区域 | x | y | 宽 | 深 | 高 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 炉口 | 0 | 3.02 | 2.25 | 1.20 | 3.90 |
| 门厅架 | -2.55 | -3.21 | 1.91 | .68 | 2.32 |
| 落地钟 | 2.60 | -3.18 | .96 | .77 | 2.60 |
| 后墙柜 | ±2.45 | 3.13 | 2.16 | .83 | 2.60 |
| 工作台 | -2.62 | .25 | 1.04 | 2.58 | 1.05 |
| 座位 | 3.17 | .24 | 1.14 | 2.27 | 1.02 |
| 圆几 | 3.15 | -1.55 | .77 | .77 | .78 |

预制体公共锚点有 Fire、Lamp、LampLeft、LampRight、Flames、Pendulum。工作区保留从门口到壁炉前的完整走道，Seat=(3.03,.24,.49)，朝 Blender -X。墙体是实体，窗为透光效果彩绘面板。装饰物和柜门细部用于近看。

## 生成

在项目根目录执行 `blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Rooms/build.py -- all`。可用 Room、Study、Mailroom、Bakery 代替 all 单独生成。运行时不依赖 Blender。

## 检查

- `Tools/Rooms/build.sh Room Mailroom` 只重建点名的室内层。
- `Tools/Rooms/check.sh Mailroom left` 从侧前方检查邮局柜台。替换为 `Study front`、`Bakery desk`、`Mailroom rear` 查看书房、烘焙台与入口。
- `blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Rooms/verify.py` 重新载入四个文件，检查应用修饰器后的坐标、模型边界、枢轴与中央通道。走道检查覆盖地面以上 0.108 米至 2.21 米，宽 3.08 米，入口至炉台前。运行时还需使用主工程测试角色实际运动与接触。

| 模块 | 原始三角面 | 精细构件 |
| --- | ---: | --- |
| Room | 154,248 | 椽架、落地钟、吊灯、炉台、木地板、地毯、窗帘、室内花器、入口 |
| Study | 74,283 | 两座书柜、装订书涵、地球仪、手账、笔墨、天鹅绒沙发 |
| Mailroom | 78,738 | 三十六格信柜、铭牌、地图、秤与包裹、翼封柜台、服务铃 |
| Bakery | 84,323 | 面包炉、分层烤盘、擀面杖、原料罐、磨粉布袋、陶瓷碗碟 |

运行时只激活一份公共壳体与所选家具层。手工灯具和火焰使用可发光材料，真实照明由 Unity 端绑定。时针、分针、钟摆与火舌保留独立枢轴。素材使用前先在 Blender 工作室检查，再由主工程统一导入。这里的工具依赖项目自有 `Tools/Architecture` 基础几何和建筑细部库。
