[简体中文](README.zh.md)

# Night Mail model workshop

Run from the WindpostUnity project root with Blender on PATH. The models were built and checked with Blender 5.3.1. The generator reuses the local Architecture mesh tools. No additional add-ons are required.

```sh
blender -b -t 2 --factory-startup --disable-autoexec --python-exit-code 1 -P Tools/NightMail/build.py
python3 -B tests/test_nightmail.py -v
```

The first command replaces the five editable files in `ArtSource/NightMail`. Append `-- Mailcar Halt` to regenerate only those files. The second command reads and checks the saved meshes. Neither command writes Unity assets. All five models expose standard `WP_*` pivots for Unity WPM3 import.
