"""Exclude unused desktop-only foliage meshes from the disposable Web export tree."""
from pathlib import Path

root=Path(__file__).resolve().parents[2]/".local"/"WebWorkspace"
assets=root/"Assets"
assert (assets/"Scenes"/"Lake.unity").exists() and assets.parent.name=="WebWorkspace"
excluded=root/"DesktopOnly"
excluded.mkdir(exist_ok=True)
folder=assets/"Resources"/"Models"/"Botany"
total=0
for mid in folder.glob("*_Mid.wpm"):
    high=mid.with_name(mid.name.removesuffix("_Mid.wpm")+".wpm")
    if high.exists():
        total+=high.stat().st_size
        for source in [high,Path(str(high)+".meta")]:
            source.replace(excluded/source.name)
for file in ("Collection.unity", "Collection.unity.meta"):
    scene=assets/"Scenes"/file
    if scene.exists():
        scene.replace(excluded/file)
print("Desktop-only plant data kept in the source tree:",total)

def browser_dependencies(root):
    import json
    manifest = root/"Packages/manifest.json"
    config = json.loads(manifest.read_text())
    packages = config["dependencies"]
    removed = [name for name in ("com.unity.ai.assistant", "com.unity.ai.inference") if packages.pop(name,None)]
    if removed:
        manifest.write_text(json.dumps(config,indent=2)+"\n")
        print("Editor tooling kept in the main project:",", ".join(removed))
    settings = root/"ProjectSettings/EditorBuildSettings.asset"
    rows=settings.read_text().splitlines(keepends=True)
    text="".join(line for line in rows if not line.strip().startswith("com.unity.dt.app-ui:"))
    if text.rstrip().endswith("m_configObjects:"):
        text=text.rstrip()+" {}\n"
    settings.write_text(text)

browser_dependencies(root)
