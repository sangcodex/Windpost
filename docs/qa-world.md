# Unity 世界通路审查

用空地画一条贯穿水岸的溪流，再新建并拆除桥梁。每个阶段同时读取河床、物理射线、可走网格与居民路线。通行测试调用游戏本身的玩家控制器，固定步长为 1/60 秒，角色在两岸之间只靠移动指令前进。重建后用独立预设小镇验证落点。命令使用临时场景与内存世界，从不调用存档接口。

```mermaid
flowchart LR
  B[画笔] --> W[世界]
  W --> C[地面和桥面碰撞]
  W --> N[行走网格和寻路]
  C --> P[角色物理步进]
  N --> V[邮差与居民]
  V --> A[断言和日志]
  P --> A
```

```mermaid
sequenceDiagram
  participant T as 测试
  participant W as 游戏画笔与世界
  participant P as 物理
  participant R as 寻路
  T->>W: 画河、修路、移除桥面、撤销和重做
  W->>P: 更新碰撞体
  W->>R: 重新计算通行网格
  T->>P: 从西侧真实移动到东侧
  T->>R: 验证跨岸可达性
  T->>W: 逐一进入四类房屋并退出
```

## 依据

参考 [CharacterController.Move](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/CharacterController.Move.html)、[Physics.SyncTransforms](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Physics.SyncTransforms.html)、[PhysicsScene.Simulate](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/PhysicsScene.Simulate.html)。同时核对本机 Unity 6000.7.1f1 的离线手册。编辑器中物理步进不会替代游戏脚本，故测试显式调用角色 Tick，并读取控制器本身的接地状态与足下射线结果。

## 运行

确保没有其他 Unity 实例在同一目录执行构建或导入。在项目根目录运行以下两个命令中的任意一个。后者通过 Python 包装前者，不要并行执行。

```sh
Tools/unity.sh WorldAudit
python3 tests/test_world.py
```

Unity CLI 参数为 -batchmode、-nographics 和 -executeMethod Windpost.Editor.Forge.WorldAudit。测试异常使进程返回非零状态。日志位于 .local/WorldAudit.log。命令不进入播放模式，不验证画面、UI、键位或磁盘存档，这些由实际运行测试另行覆盖。

## 2026 年 12 月 26 日实测

Unity 6000.7.1f1 批处理完成，记录来自本轮 WorldAudit.log。测试页汇总本次运行，后续重跑以当次输出为准。

| 阶段 | 足下射线命中高度 | 两岸路线节点数 | 玩家结果 |
| --- | ---: | ---: | --- |
| 弯河贯通 | −0.840 米 | 0 | 河床不可步行 |
| 首次建桥 | 1.986 米 | 43 | 从西岸走到 x = 8.049，河心接地 19 帧，桥面触发 7 次脚步 |
| Shift 局部拆桥 | −0.840 米 | 0 | 两端路段仍在，角色停在 x = −2.034，桥面脚步为 0 |
| 撤销 | 1.986 米 | 43 | 再次走到 x = 8.049，河心接地 19 帧，桥面触发 6 次脚步 |
| 重做 | −0.840 米 | 0 | 旧碰撞和旧导航均已清除 |

- 空地图通过笔刷生成四类房屋，扩建得到玻璃花房、工坊和紫藤架。重叠预览与提交均被拒绝。木篱旋转 90 度并移动至 (−8, −2.5) 后，原址和新址的碰撞与通行性一致。拖动连续种下两棵树。长椅可坐下、起身，夜间灯光开启。
- 邮差跨桥行走 31.34 米，完成送信，回信后目标房屋出现花灯。四类住宅都检查了进门落地、走过中央过道、壁炉阻挡、关闭房间并回到原地。小屋和庭院对应相同的书房陈设，四个进出场景共用三种家具组。
- 重新绘制弯路后恢复可达性。抬高地面时测试点从 2.887 米升至 3.746 米，挖低又回到初始高度。池塘和撤销同时影响地面碰撞与通行网格。
- 预置小镇加载后有两座桥。默认落脚位置为 (3.38, 1.22, 1.88)，附近有可互动的猫，亲近度变为 1。
