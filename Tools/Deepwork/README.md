# 空弦矿井 · 采掘构件

核对第一轮矿井实机图后，着重填补近景支架、照明、机关与被困矿工留下的生活痕迹。战斗中心留空，晶体与菌群避开矿轨和救援行动范围。以矿工救援状态与原工程 [建筑模型标准](../../docs/architecture.md) 为依据。复用建筑几何库与金属件色板。Blender 局部 -Y 转 Unity +Z，尺寸为米制。

```mermaid
flowchart LR
 A[煤层黑铁与老木] --> B[矿棚和吊笼]
 A --> C[控制桩与勘探台]
 D[晶体矿脉和菌盖] --> E[发光层次]
 B --> F[采掘构件校验]
 C --> F
 E --> F
```

```mermaid
sequenceDiagram
 participant W as 建模工作室
 participant R as 网格回读
 participant G as 矿井场景
 W->>R: 生成模型、动作枢轴与灯芯锚点
 R->>R: 尺寸、矿道净空和救援平台测量
 R->>G: 建议避让区和交互点
```

Gantry 的双柱跨入口，没有背板。RescueCage 的笼门和挂钩可动，Signal 的扳柄可绕局部 X 轴压下。Quartz、Glowcap 允许旋转和成组铺设，Survey 是座靠墙的临时测绘台。场景端仍需分别设置碰撞与互动。

## 模型表

尺寸为含装饰的米制包围盒。底部略埋入地表的石头与支腿也计入总高。挂点列表使用 Unity 坐标，名称去除 `WP_` 前缀。

| 名称 | 三角面 | 宽 × 深 × 高 | 用途 |
| --- | ---: | --- | --- |
| Gantry | 26,854 | 6.239 × 1.337 × 5.207 | 矿区拱架，木榫与黑铁抱箍、吊灯、滑轮 |
| RescueCage | 15,054 | 1.665 × 1.542 × 4.449 | 吊笼，四点斜吊链、旋转挂钩、半高活动笼门 |
| Quartz | 6,125 | 1.814 × 1.472 × 2.198 | 青蓝与靛紫的矿脉，石基与可移除主晶簇分离 |
| Glowcap | 9,854 | 1.089 × .816 × .868 | 伞形菌落，实体鳃片、夜光斑和孢子锚点 |
| Signal | 5,308 | .847 × .663 × 1.702 | 采矿控制桩、压力针、扳杆与红色警示牌 |
| Survey | 11,890 | 1.489 × .739 × 1.669 | 勘测台、断线地图、便笺、旧头盔、墙钩与烛灯 |

- Gantry 双柱沿 X，中心 x=±2.784。CogL/R 位于 (±1.645,4.776,.382)，LampL/R 位于 (±2.282,3.344,.298)。不要给横梁以下创建整块墙体碰撞。中心宽 3.6 米内实测 333 条垂直射线最小净高为 4.4135 米。布置在轨道旁时注意矿车的侧向余量。
- RescueCage 以 Cage 为根，地板面在 y=.185。Gate=(.664,.212,.671) 沿局部 Y 正向打开约 90°，Hook=(0,3.36,0)。移动整个 Cage 可带动门和挂钩。LampL/R=(±.738,2.079,.663)。地板中央留空，旧盔与备用缆绳在后角。
- Quartz 的 Seam=(0,.319,0)、Light=(0,.975,.421)；Glowcap 的 Spores=(0,.683,0)。
- Signal 的 Lever=(0,.73,.285)，沿局部 X 正角可向外扳下。Needle=(0,.732,.283) 绕 Z 转动。Core=(-.151,1.544,-.024) 是警示灯芯。
- Survey 的 Lamp=(-.544,1.341,-.183)。石基与菌群适宜在隧道外侧分散布置，避免遮挡近战反应窗口。

## 重新生成与验证

```sh
Tools/Deepwork/build.sh all
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Deepwork/verify.py
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Deepwork/gallery.py
```

生成器依赖项目内的建筑、室内和摊位工具，输出到 `ArtSource/Deepwork`。测试独立载入实际 Blender 文件，检查表面色与材质参数、坐标、命名、开口净空和笼门姿态。陈列图表示临时工作室构图，实际游戏光照由 Unity 负责。
