# 回声猎旅 · 行旅人物造型

沿用游戏人物的二十个关节与米制，独立建立居民的脸部、职业轮廓、毛发、工具和外套。只读取原先的 `Tools/Characters` 曲面工作室与关节构建函数。使用同一套 Blender 线性材质、`Tint` 属性与 Unity 的 WPM 导入。造型研究沿用 [工作室角色与关节表](../../docs/characters.md)。

```mermaid
flowchart LR
  P[共用关节和肖像曲面] --> M[职业体型、发式、服装与工具]
  M --> N[可编辑原件]
  N --> F[分件低面数副本]
  N --> T[层级与形状检查]
  F --> T
```

```mermaid
sequenceDiagram
  participant S as 工坊
  participant B as 近景与远景
  participant T as 校验
  S->>B: 写入新角色原件
  B->>T: 比对枢轴和双档轮廓
  T->>S: 复核近景细节和辨识度
```

主视觉规划为铁匠的焦边皮裙和护目镜、矿工的黄铜头灯与矿袋、渔贩的油布雨衣与浮漂、孩子的玩具和辫结、客栈掌柜的钥匙环与灯笼、乡民的工具背篓、药师的草药与玻璃瓶。职业道具布置避开运动肢体。孩子在模型内调整身材和头身比，关节仍与角色协议相同，不必复用成年人的额外缩放。

## 复建与验收

```sh
Tools/Wayfarers/build.sh all
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Wayfarers/verify.py
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Wayfarers/gallery.py -- Smith Miner Angler
```

每位居民拥有完整二十个动作枢轴，角色朝向、左右标识均与原始 Courier 一致。通过 `Wayfarers/名称` 取近景角色，远档使用同名 `_Far`。两个文件局部变换相同。七对原件已通过骨架层级、材质节点、脚底和包围盒一致性检查。

| 角色 | 身高（米） | 近景三角面 | 远景三角面 |
| --- | ---: | ---: | ---: |
| Smith | 1.759 | 77,514 | 15,843 |
| Miner | 1.656 | 69,246 | 15,854 |
| Angler | 1.661 | 71,072 | 15,844 |
| Child | 1.158 | 58,712 | 15,870 |
| Host | 1.716 | 74,414 | 15,831 |
| Folk | 1.629 | 66,728 | 15,860 |
| Herbalist | 1.625 | 70,912 | 15,824 |

掌柜的手灯在 HandL，药师的花束在 HandR。持物手适当减小摆幅。孩子已在模型内变更头身比，支持与其他角色相同的动作寻址，但需要更短的步幅。
