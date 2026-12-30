# 回声猎旅 · 临街工作摊

按冒险接口、[室内制作标准](../Rooms/README.md)与工艺原型设定。使用原有建筑曲面、色板、木纹投射方向、黄铜构件和钟面。原件米制，Blender 正面 -Y 对应 Unity +Z。占地从基底中心向两边展开，不另加地面和围挡。天蓬或路牌允许悬挑，避免把上方轮廓当作整面墙。

```mermaid
flowchart LR
 A[建筑细部和室内色板] --> B[雕梁、金工和织锦]
 B --> C[酒馆、锻炉、鱼摊和花市]
 B --> D[驿站钟楼和暮光祭台]
 C --> E[尺寸和锚点检查]
 D --> E
 E --> F[统一模型导入]
```

```mermaid
sequenceDiagram
 participant S as 工作室
 participant M as 模型文件
 participant T as 验收
 S->>M: 按职业写入独立 Blender 原件
 T->>M: 重新载入并应用几何修改器
 M->>T: 量测轮廓、落地和可动区域
```

Inn 以酒红色条纹斜帆、外吧台与酵母面包为主。Forge 用炉膛和分层皮风箱，刻意保留原锻造系统的独立砧座。Fish 的主角是摊开晾晒的渔网与冰槽，Market 以彩布、菜筐和花束区分。Station 的行旅路牌以图形指引，不依赖字体。Altar 让夕照穿过铜制观测环，中央水晶可独立显隐。初始模型允许靠建筑边摆放，运行时庭院与街道碰撞由主工程负责。

## 运行时挂点与建议碰撞

| 文件 | 三角面 | 外形（宽 × 深 × 高，米） | 结构 |
| --- | ---: | --- | --- |
| Inn | 38,402 | 2.24 × 1.09 × 2.54 | 红帆酒馆外吧、酒桶、啤酒花牌、龙头、酒具和面包 |
| Fish | 40,248 | 2.22 × 1.04 × 2.16 | 蓝帆鱼架、分格冰槽、银鱼、篓、网、浮子和船桨 |
| Market | 30,599 | 2.20 × 1.09 × 2.53 | 双色行商棚架、花布卷、折叠毛毯、花束和四种蔬果 |
| Forge | 16,972 | 2.15 × 1.06 × 2.67 | 炭炉、红砖、铜罩、皮风箱、铁钳及靠架 |
| Station | 14,868 | 2.19 × 0.84 × 3.37 | 四块路牌、柱钟、铃锤、铜瓦和旅途包裹 |
| Altar | 22,375 | 2.01 × 0.94 × 2.71 | 三层石基、晶簇、调节盘、分光镜、月弧和采光核心 |

Blender 文件中空物体以 `WP_` 开头。下列名称与位置是经坐标转换后的 Unity 值。

- Forge 的 Fire 炉焰中心在 (.409,.854,.062)，可以缩放 Y。Bellows 风箱枢轴在 (-.338,.739,.103)，Y 缩放范围建议 .65 至 1.05。Smoke 锚点在 (.409,2.54,-.014)。
- Station 的 Hour 和 Minute 沿局部 Z 转动。Hammer 以 (0,2.679,0) 为轴心，绕局部 Z 在正负 23° 内摆动。路牌横向伸出，1.855 米以下的通行占宽仅约 .7 米。柱体碰撞建议宽 .72 米，深 .84 米，往前偏 .09 米。
- Altar 的 Lens 以 (0,1.872,0) 为轴心，绕局部 Y 扫动。Dial 在 (0,.719,.419)，绕 Z 调角。Core 在 (0,1.04,.058) 可单独显隐。近墙放置时，给镜面完整转动预留半径 .56 米。

## 复建与核对

```sh
Tools/Worksites/build.sh all
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Worksites/verify.py
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Worksites/gallery.py -- Inn Fish Market
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Worksites/gallery.py -- Forge Station Altar
```

以项目原有建筑、室内几何和颜色库为依赖，构件在本目录生成。校验脚本重新载入完成修改器求值后的模型，检查边界、落地面、活动分组、镜面与指针半径、钟楼净空。三种帆布各向下发射 754 条射线，检查内侧跨梁有没有穿过篷顶。测试图在 `.local/Wilds/Worksites`，仅作几何和配色检查。最终光照、碰撞和各个活动件的运动由 Unity 场景控制。
