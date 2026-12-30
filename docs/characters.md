# 人物与动物工作室

九份可编辑近景原件及其九份远景副本在 `ArtSource/Characters`。人物以米为单位，脚底为锚点，角色面向 Blender -Y。网格全部由工作室程序构建，手工设计截面、褶皱和材料分区。眼睛、帽徽、羽毛、邮袋、挂件与服装滚边都是实体网格。猫的虎纹沿躯干和尾巴的局部曲面计算，保存在 `Tint` 顶点色。Unity 导入时按线性色乘以材质颜色。

| 模型 | 主要特征 | 近景三角面 | 远景三角面 |
| --- | --- | ---: | ---: |
| Courier | 双排扣风衣，皮质邮袋，翼封帽徽，分羽白翎，骑装分片 | 104,462 | 15,807 |
| Florist | 草编檐帽，长辫，刺绣围裙，藤编花篮 | 118,254 | 15,818 |
| Baker | 褶边烘焙帽，麦穗胸针，工作围裙，面包篮 | 94,272 | 15,832 |
| Keeper | 船锚帽，白胡须，眼镜，绳索、钥匙及双筒望远镜 | 92,292 | 15,823 |
| Cat | 可动四足，琥珀眼圈、白袜、粉色脚垫和项圈铃铛 | 62,464 | 11,273 |
| CatSit | 专门的坐姿，前足承重，尾巴包住爪子 | 50,544 | 11,275 |
| CatNap | 趴卧蜷缩与闭眼，适合长椅 | 38,324 | 11,277 |
| Tern | 黑帽燕鸥，分离的初级、次级飞羽及叉尾 | 8,102 | 1,022 |
| Trout | 湖鳟，渐变侧线、背鳍和尾鳍 | 10,542 | 1,026 |

## 动画层级

空物体名称带 `WP_` 前缀，Unity 导入后去掉前缀。人物 Body、Spine、Head 分别控制重心、躯干和视线。Blink 缩放高度以眨眼。Arm、Elbow、Hand 与 Leg、Knee、Foot 均有 L/R 两侧。Coat 左右下摆跟随对应大腿约 82% 转角，肩带固定在 Spine，Bag 与 Scarf 可做次级运动。花篮挂在 HandR，面包篮挂在 HandL。

猫的 Fore、Wrist、Hind、Hock、Ear 有独立左右关节，Tail、Tip 负责弯尾，Bell 悬挂在颈侧。三种猫共享命名。燕鸥双翼绕纵轴，鳟鱼尾部绕竖轴。模型采用分件刚性枢轴，关节隐藏在厚衣和轮廓之下。设计摆幅外的大动作仍可能露出局部接缝。

## 重建与核对

在项目根目录用 Blender 5.3.1 执行。每个命令独立运行，避免多次同时渲染。

```sh
Tools/Characters/build.sh Courier,Florist,Baker,Keeper,Cat,CatSit,CatNap,Tern,Trout
Tools/Characters/build.sh Courier preview front face back pose
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Characters/distant.py
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Characters/board.py -- villagers
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Characters/board.py -- pets
python3 tests/test_characters.py
```

临时工作室灯光仅用于离线核对，不写入资产。预览输出在 `.local/Characters`，与 Unity 游戏内画面有照明和着色差异。重建后还要通过项目的统一烘焙工具更新运行时模型。

## 远景方案

屏幕中的人物缩小到数十像素时，在保留完整动作层级的前提下替换几何。以近景 .blend 的副本为输入，先去除体积微小、不会贡献外轮廓的缝线和散件，再按部件分配减面比例。保留脸部、帽檐、衣摆、尾巴的曲面，眼睛和职业标记单独分配预算。用投影对照判断近远两档能否在相同关节变换下切换。参考 [Unity 的 LOD 说明](https://docs.unity3d.com/6000.0/Documentation/Manual/LevelOfDetail.html)，依据本机 Blender 5.3.1 的 DecimateModifier 接口检查输出。

```mermaid
flowchart LR
 A[只读近景] --> B[按分件筛除微小细节]
 B --> C[按轮廓与色彩分配减面预算]
 C --> D[应用修饰器并保存远景]
 A --> E[比较关节、包围盒和可见轮廓]
 D --> E
```

```mermaid
sequenceDiagram
 participant S as 生成器
 participant N as 近景网格
 participant F as 远景网格
 participant T as 验收
 S->>N: 读取层级与分件
 S->>F: 重建减面结果
 T->>N: 记录位置、材质和轮廓
 T->>F: 检查切换误差和三角面数
```

### 实测结果

远景模型用原名加 `_Far.blend`，每件沿用近景关节名、父子关系和局部绑定矩阵。近景九件合计 579,256 三角面，远景九件合计 99,153 三角面，减少约 82.9%。统计合并了猫的三个互斥姿态，用于模型预算比较，场景内不会同时绘制同一只猫的三种姿态。该数字不能直接换算为帧率提升。

验收脚本分别加载 18 个原件，检查网格拓扑、材质、包围盒、着色属性以及远近档完整关节层级。再使用相同正交射线栅格从正面、斜侧和俯背三个角度比较可见轮廓，人物高度约 40 像素。实测轮廓交并比的最低值分别为人物 97.99%、猫 97.86%、燕鸥 94.23%、鳟鱼 90.32%。同一可见像素的近似底色平均绝对误差最大为 0.0342，按 0 至 1 范围的显示颜色计算。测量取面平均色，未模拟光照、抗锯齿或动作插值。

可运行以下命令生成几何投影对照图 `.local/Characters/lod-40.png`。每个角度上行为近景，下行为远景。这是模型诊断图，游戏实机效果以 Unity 为准。

```sh
blender --background --factory-startup --threads 2 --python-exit-code 1 --python Tools/Characters/verify.py -- --proof
```
