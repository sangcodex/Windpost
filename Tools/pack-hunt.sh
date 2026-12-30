#!/bin/bash
# Package the local Apple Silicon build with player manuals and third-party notices.
set -euo pipefail
cd "$(dirname "$0")/.."
app=${WP_APP:-build/Windpost.app}
test -x "$app/Contents/MacOS/Windpost"
codesign --verify --deep "$app"
name=Windpost-Tidebound
mkdir -p build
staging=$(mktemp -d "$PWD/build/.bundle-XXXXXXXX")
folder="$staging/$name"
mkdir -p "$folder/docs" "$folder/Assets/Resources/Fonts"
ditto "$app" "$folder/Windpost.app"
cp README.md README.zh.md THIRD_PARTY_NOTICES.md "$folder/"
cp docs/PLAY-HUNT.zh.md "docs/旅人手册.md" docs/legacy.md "$folder/docs/"
cp Assets/Resources/Fonts/*OFL.txt "$folder/Assets/Resources/Fonts/"
cp docs/PLAY-HUNT.zh.md "$folder/开始游戏.md"
python3 - "$folder" <<'PY'
from pathlib import Path
import json
import shutil
import sys

dest = Path(sys.argv[1]) / 'ThirdParty'
lock = json.loads(Path('Packages/packages-lock.json').read_text())['dependencies']
cache = Path('Library/PackageCache')
for name, record in lock.items():
    for package in [cache / name, *cache.glob(name + '@*')]:
        if not (package / 'package.json').is_file():
            continue
        data = json.loads((package / 'package.json').read_text())
        if data['name'] != name or data['version'] != record['version']:
            continue
        for source in package.iterdir():
            if source.name.lower() in {'license.md', 'third party notices.md', 'license.txt', 'third party notices.txt'}:
                (dest / name).mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, dest / name)
        break
    else:
        raise SystemExit('No matching cache entry for ' + name)
    if record['source'] == 'registry' and not (dest / name).is_dir():
        raise SystemExit('Missing license for ' + name)
print('PACK_NOTICES', sum(f.is_file() for f in dest.rglob('*')))
PY
zip="$name-macOS.zip"
ditto -c -k --sequesterRsrc --keepParent "$folder" "$staging/$zip"
unzip -tq "$staging/$zip"
if [ -e "build/$name" ]; then
    mv "build/$name" "$staging/previous"
fi
mv "$folder" "build/$name"
mv "$staging/$zip" "build/$zip"
if [ -d "$staging/previous" ]; then
    echo "Previous local package retained in $staging/previous"
else
    rmdir "$staging"
fi
(cd build && shasum -a 256 "$zip" | tee "$zip.sha256")
