#!/bin/bash
set -eu
cd "$(dirname "$0")/../.."
out="${WP_EXPORT:-$PWD/build}"
for file in Web.loader.js Web.data.unityweb Web.wasm.unityweb Web.framework.js.unityweb; do
    test -s "$out/Web/Build/$file"
done
cp Tools/Web/{serve.py,Start-Web.command} "$out/"
cp Tools/Web/index.html "$out/Web/index.html"
cp "${WP_PROJECT:-$PWD}/Assets/Brand/Windpost.png" "$out/Web/post.png"
