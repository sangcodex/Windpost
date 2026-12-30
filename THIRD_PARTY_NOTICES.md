# Windpost · 第三方声明 (Third-Party Notices)

本仓库中的原创源代码、着色器、自制三维模型、动画、剧情、界面与原创音效由项目作者保留权利。独立的第三方字体、底模、纹理及引擎软件包继续适用其各自的原始许可证或公共领域声明。

Original source code, shaders, authored 3D models, animations, narrative, UI, and original audio in this repository remain copyright reserved by the project authors. Independent third-party fonts, base meshes, textures, and engine packages retain their respective licenses and public domain dedications as listed below.

## 字体 · Fonts

以下两款游戏运行时字体均由 `Tools/font.py` 子集化裁剪，字体及其修改版继续适用 [SIL Open Font License 1.1](https://openfontlicense.org/open-font-license-official-text/)。分发字体时须保留版权与许可证全文，遵守保留名称条款，不得单独售卖字体文件。

- [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) `2.004-H2`（固定字重 530，用于正文与输入框）— Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. 许可证全文见 [Noto-OFL.txt](Assets/Resources/Fonts/Noto-OFL.txt)。
- [ZCOOL XiaoWei](https://github.com/google/fonts/tree/main/ofl/zcoolxiaowei) `1.000`（用于标题与章节名）— Copyright 2018 The ZCOOL XiaoWei Project Authors (https://github.com/googlefonts/zcool-xiaowei/). 许可证全文见 [OFL.txt](Assets/Resources/Fonts/OFL.txt)。

## 角色底模 · Character Anatomy

- Blender Studio and contributors, [Human Base Meshes 1.4.1](https://www.blender.org/download/demo-files/), licensed under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The two realistic adult body meshes were extracted, refitted, and masked for the playable *Starfall* character rigs under `ArtSource/Characters/BaseMeshes/`.

## 表面纹理 · Surface Textures

下列 `Assets/Textures/` 中的 1K 漫反射贴图来自 [Poly Haven](https://polyhaven.com/license)，适用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。原图未作修改，由游戏材质在运行时采样混合（此处为自愿致谢）：

- [Rough Wood](https://polyhaven.com/a/rough_wood) · Rob Tuytel
- [Sakura Bark](https://polyhaven.com/a/sakura_bark) · Charlotte Baglioni
- [Rough Plaster 03](https://polyhaven.com/a/rough_plaster_03) · Rob Tuytel
- [Mossy Rock](https://polyhaven.com/a/mossy_rock) · Rob Tuytel
- [Gravelly Sand](https://polyhaven.com/a/gravelly_sand) · Dario Barresi
- [Grass Ground](https://polyhaven.com/a/grass_ground) · Charlotte Baglioni
- [Grass Path 2](https://polyhaven.com/a/grass_path_2) · Rob Tuytel
- [Dry River Pebbles](https://polyhaven.com/a/dry_river_pebbles) · Amal Kumar
- [Mossy Cobblestone](https://polyhaven.com/a/mossy_cobblestone) · Sơn Nguyễn

## 引擎与软件包 · Unity Engine & Packages

Unity `6000.7.1f1` 及其运行时组件按适用的 [Unity 软件条款](https://unity.com/legal/editor-terms-of-service/software) 使用。各 UPM 包遵循随包附带的原始许可协议，包括 [Unity Companion License](https://unity.com/legal/licenses/unity-companion-license)、Unity Companion Package License v1.0（Searcher）及 Unity Package Distribution License（Custom NUnit）。

在本地工程中可根据 `Packages/packages-lock.json` 从 `Library/PackageCache/<package name>@*/` 查阅同版本许可证及以下第三方组件声明原文：

| 包名 (Package) | 声明文件 (Notice File) | 涉及组件 (Components) |
| --- | --- | --- |
| `com.unity.ext.nunit` | `Third Party Notices.md` | NUnit 3.5 |
| `com.unity.nuget.mono-cecil` | `Third Party Notices.md` | Mono.Cecil |
| `com.unity.render-pipelines.core` | `THIRD PARTY NOTICES.md` | RadeonRays 4.1, Bullet Physics SDK, Sobol sampler |
| `com.unity.render-pipelines.universal` | `Third Party Notices.md` | NVIDIA `FXAA3_11.h` |
| `com.unity.test-framework.performance` | `Third Party Notices.md` | Perfolizer |
