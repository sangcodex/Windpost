[English](README.md)

# 湖上夜邮模型工坊

在 WindpostUnity 项目根目录执行，需能从命令行找到 Blender。生成和检查使用 Blender 5.3.1，沿用项目内的 Architecture 几何工具，无需另装插件。

```sh
blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/NightMail/build.py
python3 -B tests/test_nightmail.py -v
```

第一条命令会重新生成并覆盖 `ArtSource/NightMail` 下的五个源件。可在末尾追加 `-- Mailcar Halt`，只生成邮车和站榭。第二条命令读取并验证已保存的源件。两条命令均不写入 Unity 资产。五个模型均按统一 `WP_*` 活动枢轴规范导出供 Unity WPM3 导入。
