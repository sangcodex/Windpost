"""Run the actual field study simulation from a plain terminal."""
import json
import os
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
project = Path(os.getenv("WP_PROJECT", root))
version = next(
    (line.split(":", 1)[1].strip() for line in (project / "ProjectSettings/ProjectVersion.txt").read_text().splitlines()
     if line.startswith("m_EditorVersion:")),
    "6000.7.1f1",
)
sdk = Path(os.getenv("DOTNET_ROOT", f"/Applications/Unity/Hub/Editor/{version}/Unity.app/Contents/Resources/Scripting/DotNetSdk"))
dotnet = sdk / "dotnet"
runtime = next((sdk / "shared/Microsoft.NETCore.App").glob("*"))
compiler = next((sdk / "sdk").glob("*/Roslyn/bincore/csc.dll"))
path = root / ".local/Studies"
path.mkdir(exist_ok=True, parents=True)
sources = [project / "Assets/Windpost/Adventure/Studies/FieldStudies.cs", root / "Tools/Studies/Explore.cs"]
app = path / "Explore.dll"
if not app.exists() or any(s.stat().st_mtime > app.stat().st_mtime for s in sources):
    refs = [f"-r:{f}" for f in runtime.glob("*.dll")]
    subprocess.run([dotnet,compiler,"-nologo","-langversion:9","-target:exe",f"-out:{app}",*refs,*sources],check=True)
    app.with_suffix(".runtimeconfig.json").write_text(json.dumps({"runtimeOptions":{"tfm":"net"+runtime.name.rsplit(".",1)[0],"framework":{"name":"Microsoft.NETCore.App","version":runtime.name}}}))
os.execv(dotnet,[str(dotnet),str(app),*sys.argv[1:]])
