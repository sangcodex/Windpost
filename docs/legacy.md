# 旧版信匣的离线迁移

转换器把《风栖邮湾》Godot 4.8 版的单个原生存档读成 Unity 版可以导入的副本。源文件只读。工具只接受明确给定的输入和新输出，不搜索用户目录，不写正式槽，不自动覆盖同名文件。

## 转换一份存档

需要 Python 3 和 Godot 4.8。Unity 游戏本身无需安装 Godot。以下示例在 Unity 工程根目录运行，把旧版第一个信匣转到桌面。正式槽已经存在时，请选择另一个空槽编号。工具只负责转换，不会自动安装副本。

```sh
python3 Tools/Legacy/convert.py \
  "$HOME/Library/Application Support/Godot/app_userdata/Windpost/bay1.bin" \
  "$HOME/Desktop/Imported-1.json"
```

- 可以用 `bay1.bin.bak` 作为输入来转换上一个版本。找不到 Godot 时，末尾添加 `--godot /Applications/Godot.app/Contents/MacOS/Godot`。
- 确认目标 Unity 信匣为空，关闭游戏，将新文件放入 Unity 桌面程序的 `Application.persistentDataPath` 目录，本机实测为 `~/Library/Application Support/Windpost Studio/Windpost/`。文件名为 `Imported-1.json` 至 `Imported-4.json`，其中数字是目标信匣编号。不要覆盖已经存在的文件。
- 重新启动后进入「我的海湾」并读取该信匣。正常保存一次，Unity 会写入本机格式的槽位。原生槽及其有效备份优先于同号导入副本。请保留 Godot 原件。
- 仅支持桌面版文件。浏览器运行时使用单独存储，无法通过本地 JSON 直接导入。

## 会带过来的内容

| 旧版记录 | Unity 版结果 |
| --- | --- |
| 物件、朝向、尺寸、ID、出生日期 | 保留对应建筑和庭院物件，朝向镜像，建筑与围栏按比例放大。长椅与树木使用新版布置尺度，码头以岸端坐标对齐 |
| 房屋颜色、植物类型 | 用新调色板和模型对应旧配色。春樱、冷杉、垂柳及三组花卉有明确对应关系 |
| 建筑、路径、河流、池塘、地形笔触 | 高程基底由旧种子还原，路径根据新采样步长细分。桥梁和导航在加载时重新计算 |
| 日期、时刻、季节与镜头 | 视角保留俯仰与方位，镜头距离和坐标随比例转换 |
| 猫与三位居民 | 亲密度、可用位置、朝向、路径和长椅编号。位置变得不可达时依照新版导航调整 |
| 过桥印记、里程及读信状态 | 保留旧信件的投递历史及房屋关联，信上旧里程不因地图放大而重算 |

若新码头仍有足够的通航水面，旧版来客可以从靠岸、登岸、游览、返程、登船、离岸六个阶段中的相应阶段继续。船型与航道长度改变，位置可能小幅调整。旧版未记录的新功能采用新版默认值，随机数内部状态、撤销历史、设备偏好不会带入。建筑、室内陈设与灯光使用新模型，手工绘制的极小房屋与密集物件可能需要重新摆放。

## 设计与依据

旧版字段来自原工程的 `scripts/filing.gd`、`world.gd`、`neighbors.gd`、`post.gd`、`lens.gd`。新版字段依照 `Assets/Windpost/World/State.cs`、`Field.cs`、`Library.cs`。使用 [FileAccess](https://docs.godotengine.org/en/stable/classes/class_fileaccess.html) 以禁止对象实例化的方式读取 Variant，利用 [FastNoiseLite](https://docs.godotengine.org/en/stable/classes/class_fastnoiselite.html) 还原原始岛面，按 [JsonUtility](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/JsonUtility.FromJson.html) 所需字段组织数据。

```mermaid
flowchart LR
  A[明确选取的旧信匣] --> B[临时只读输入副本]
  B --> C[独立 Godot 无界面解码]
  C --> D[高程重建与字段映射]
  D --> E[新建 Imported 文件]
  E --> F[Unity 空槽读取]
```

```mermaid
sequenceDiagram
  participant P as Python 入口
  participant G as 临时 Godot 工程
  participant U as Unity
  P->>P: 检查输入长度与目标不重名
  P->>G: 在隔离目录打开旧文件副本
  G->>G: 读取原生字典、重建地形
  G->>P: 返回数值、数组与向量
  P->>P: 变换坐标、校验 ID，只新建一个文件
  U->>U: 优先正式槽与备份，空槽才读导入文件
```

坐标向左镜像并按 1.16 放大，角度取反并从弧度转为度。原始地形先按旧版 161×161 高度计算，再插值到 Unity 的 225×225 网格。只迁移高程基底，抬高、挖低、河床、道路和房基依原始记录由新版重建，避免将同一编辑叠加两次。旧版抬高和挖低每笔 0.95 米，新版为 0.86 米，投递路径、岸线、坡面、桥头和模型外缘可能略有偏移。故障测试重点包括截断文件、错误版本、物件冲突、重复导入与编号越界。


## 验证

执行 `python3 tests/test_legacy.py -v`。测试会在临时目录写一份合成的 Godot 4.8 存档，包含三维相机中心、朝向、居民路径、来信、弯曲笔触与池塘。随后运行转换器核对映射、错误版本、截断数据、重复 ID、保留槽名和重复输出。测试不会读取或改写玩家存档。

另用原工程两个 QA 存档的只读副本复核。分别转换出 40 件物件与 3 笔、95 件物件与 4 笔。复制旧版地形实现到临时目录后，在旧范围内逐一核对每个样本的 38,809 个目标网格点。两张图的基底绝对误差最大值分别为 0.00005402 米和 0.00005287 米。这只衡量重建的未编辑地形，不含新版的河床、建筑整平与造桥结果。
