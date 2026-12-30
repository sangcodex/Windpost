"""Rebuild in-game font subsets from the checked OFL sources."""
import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".local"
CACHE.mkdir(exist_ok=True)
SOURCES = {
    "noto": ("notosanssc/NotoSansSC%5Bwght%5D.ttf", "a3041811a78c361b1de50f953c805e0244951c21c5bd412f7232ef0d899af0da"),
    "xiaowei": ("zcoolxiaowei/ZCOOLXiaoWei-Regular.ttf", "a42b620140f493db42f741351dfbf343c0936d58588ee8004b8b2a218d997ff1"),
}
resources = Path(os.environ.get("WP_RESOURCES", ROOT / "Assets/Resources"))
books = [resources / "zh.txt", *sorted((resources / "Quest").glob("*.txt")), *sorted((resources / "Hunt").glob("*.txt"))]
text = "".join(book.read_text() for book in books) + "×·–—" + "".join(chr(i) for i in range(32, 127))
for name, output in [("noto", "sans"), ("xiaowei", "ink")]:
    source, digest = SOURCES[name]
    path = CACHE / f"{name}.ttf"
    if not path.exists():
        with urlopen("https://raw.githubusercontent.com/google/fonts/main/ofl/" + source, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise RuntimeError(f"Review changed upstream font {name} before updating the checksum.")
        path.write_bytes(data)
    font = TTFont(path)
    if "fvar" in font:
        font = instantiateVariableFont(font, {"wght": 530})
    sub = subset.Subsetter()
    sub.populate(text=text, unicodes=range(0x4E00, 0xA000) if name == "noto" else [])
    sub.subset(font)
    font.save(resources / "Fonts" / f"{output}.ttf")
