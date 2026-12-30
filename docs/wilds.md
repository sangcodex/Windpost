# 回声猎旅 · 生物原件与关节约定

原件在 `ArtSource/Wilds`，生成器在 `Tools/Wilds`。下表为 Unity 局部米制坐标，脚底中心为原点，Y 朝上，+Z 向前。Blender 工作室以 -Y 为前方，导出器将 (x,y,z) 映射至 (-x,z,-y)。L 位于 Unity x<0，R 位于 x>0。所有枢轴初始轴向与世界平齐，运行时名称不含 Blender 的 WP_ 前缀。活动零件为分组刚体，靠衣褶、甲片或毛束遮住活动接缝。

## 运行接口

| 资源名 | 初始规格 | 主要层级与可操作部件 |
| --- | --- | --- |
| CrystalCrab | 宽约 4 米，高约 2.2 米 | Body → Head → Jaw；Body → ArmL/R → ClawL/R → PincerL/R；Body → Leg1L/R … Leg3L/R → Knee1L/R … Knee3L/R；Body → Armor → PlateL/R、BackPlate；Body → Core、Lantern |
| SilkSpider | 含步足宽约 1.45 米 | Body → Head → Jaw，Body → Leg1L/R … Leg4L/R → Knee1L/R … Knee4L/R，Body → Spinner |
| Boar | 身长约 1.8 米 | 四足骨架，头部獠牙，Body → Tail |
| FrostWolf | 身长约 1.65 米 | 四足骨架，耳朵与尾梢 |
| GaleWing | 鹿狮鹰，翼展约 6 米 | 四足骨架，Body → Seat，Body → WingL/R → WingTipL/R，Body → Tail → Tip |
| Pony | 小型骑乘马 | 四足骨架与 Seat，尾梢和双耳 |
| TideTortoise | 壳顶甲板宽 4.3 米，深 4.7 米，y=2.55 | 四足骨架，Body → Armor → PlateL/R、BackPlate；Body → Core，Body → Platform → House |
| Hen、Owl | 双足家禽与夜行鸟 | Body → Head，Body → WingL/R，Body → LegL/R，Body → Tail |
| Sheep、Cow、Fox、Hound | 牧场与伙伴 | 四足骨架，耳朵与尾梢 |
| Slime | 水滴状软体 | Body → Blink，Body → Core |
| HelperBot | 黄铜小助手 | Body → Head → Blink，Body → ArmL/R → HandL/R，Body → Rotor |

四足骨架以 Body 为根，Head 下面有 Jaw 和 Blink，前足 ForeL/R → WristL/R，后足 HindL/R → HockL/R，Tail 为 Body 子节点。步足序号从前至后。坐骑 Seat 代表鞍面中心，人的髋高应从这里减去。矿蟹弱点在前胸 (0,1.03,0.91)；古龟可登甲板中心在 (0,2.55,0)，宅院位于后半侧。破甲操作隐藏 Armor 或其下独立甲片，不会连带隐藏 Core 和平台。

## 工艺与验证

```mermaid
flowchart TD
 A[生物尺度与动作枢轴] --> B[牙、鳞、毛束和羽片剖面]
 B --> C[Blender 线性材质与顶点色]
 D[破坏甲片与乘坐坐标] --> C
 C --> E[独立模型校验]
 E --> F[WPM 游戏模型]
```

```mermaid
sequenceDiagram
 participant M as 原生模型
 participant T as 校验
 participant G as 游戏运行时
 M->>T: 网格、材质、层级与动作范围
 T->>G: 局部枢轴和模型分组
 G->>G: 将步态、机翼和护甲状态应用到相应分组
```

角、螯尖及装饰的位置超出实心碰撞体。测试以支承足落地、主甲可分离、鞍具接触与甲板净空为重点。先验收模型和枢轴，再由主工程检查动画状态、挂点和交互。

## 挂点与动作

矿蟹以左右 Arm 的 -X 为抬臂，Pincer 的 +X 为闭合。Armor 下为两侧 PlateL/R、背甲 BackPlate 和胸口护板，Core 独立。矿蟹的 Lantern 位于 Unity (.912,1.832,.739)。蛛的 Spinner 是后腹 (.0,.291,-.34) 的出丝点。

| 模型 | Seat | StirrupL/R | GripL/R |
| --- | --- | --- | --- |
| Pony | (0,1.23,-.022) | (±.303,.725,.062) | (±.131,1.395,.304) |
| GaleWing | (0,1.56,-.08) | (±.33,1.018,.024) | (±.134,1.723,.261) |

GaleWing 的展翼静止跨度 5.905 米。收翼时令 R 侧 s=1、L 侧 s=-1，Wing 的局部角为 (0,58s,3s)，缩放 (.642,.861,.443)。WingTip 的局部角为 (0,34s,-32s)，缩放 (.743,1,1)。此时两侧宽度合计为 1.766 米。完全展开前需将两组缩放和转角还原。飞行中绕 Z 轴给左右翼相反的摆幅。

古龟锁扣 ForeLockL/R 在 (±2.04,.72,1.47)，HindLockL/R 在 (±2.07,.68,-1.34)，分别隶属于对应近端肢体。Core=(0,1.98,2.37)，背平台中央 y=2.55。宅院位于 (0,2.55,-1.11)，宽 2.48、深 1.75，旗杆 Banner 在 House 下。梯子中心为 x=±1.36，z≈2.48。平台的独立木板缝下铺有暗色承托板。25 点朝下射线测到的上表面 y 范围为 2.543 至 2.565，包含中央罗盘凸纹。

## 复建与检查

从项目根目录分别执行，每条命令只启用后台 Blender 的 2 个线程。分镜审查使用离线临时灯光，和 Unity 游戏画面有差异。

```sh
Tools/Wilds/build.sh all
Tools/Wilds/build.sh CrystalCrab preview render
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Wilds/poses.py -- GaleWing fold
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Wilds/board.py -- Hen Cow Sheep Owl Slime HelperBot
python3 tests/test_wilds.py
```

`verify.py` 逐件重新读入 15 份文件，检查地面零点、材质节点和分组件，对首领护甲与核心进行遮挡射线测试，对两个鞍座做垂直接触测量，并复算羽翼的折叠跨度。结果仅描述模型本身。实际交互、伤害、寻路与碰撞由 Unity 运行时代码决定。

| 原件 | 三角面 | 宽 x | 进深 z | 高 y |
| --- | ---: | ---: | ---: | ---: |
| CrystalCrab | 47,860 | 4.182 | 3.372 | 2.184 |
| SilkSpider | 19,666 | 1.496 | 0.94 | 0.683 |
| Boar | 20,886 | 0.769 | 1.866 | 1.118 |
| FrostWolf | 20,146 | 0.47 | 1.761 | 0.987 |
| GaleWing | 65,594 | 5.905 | 3.271 | 2.287 |
| Pony | 36,588 | 0.799 | 2.466 | 1.739 |
| TideTortoise | 124,306 | 5.975 | 7.039 | 6.357 |
| Hen | 8,838 | 0.461 | 0.802 | 0.594 |
| Sheep | 23,646 | 0.718 | 1.381 | 0.874 |
| Cow | 13,886 | 0.793 | 2.071 | 1.407 |
| Fox | 18,588 | 0.372 | 1.332 | 0.749 |
| Owl | 9,878 | 0.466 | 0.644 | 0.685 |
| Hound | 20,028 | 0.498 | 1.185 | 0.669 |
| Slime | 7,232 | 0.706 | 0.706 | 0.723 |
| HelperBot | 12,684 | 0.721 | 0.538 | 0.88 |
