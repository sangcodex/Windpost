"""Draw the title outlines, sextant dial and game textures. Run on macOS with Python 3."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ArtSource/Tidebound"
OUTPUT = ROOT / "Assets/Resources/Tidebound"
# Outlines share an 80-unit cap line. The forked serifs point towards the sea.
GLYPHS = {
    "R": (72, "M0 0H36C73 0 73 39 42 43L63 72L76 82L55 79L29 44H22V74L30 80H0L8 74V6Z M22 6V39H30C54 39 53 6 31 6Z"),
    "U": (76, "M0 0H30L22 6V51C22 80 60 80 60 51V7L52 0H76L68 7V51C68 92 8 92 8 51V6Z"),
    "N": (78, "M0 0H22L62 57V7L53 0H78L70 7V84L16 15V74L25 80H0L8 74V7Z"),
    "E": (63, "M0 0H58L61 17L49 6H22V36H43L51 28V50L43 42H22V74H50L63 61L59 80H0L8 74V6Z"),
    "H": (80, "M0 0H30L22 6V35H58V6L50 0H80L72 6V74L80 80H50L58 74V42H22V74L30 80H0L8 74V6Z"),
    "T": (70, "M3 0H67L70 19L57 7H42V73L52 80H18L28 73V7H13L0 19Z"),
    "S": (60, "M52 2L54 22L43 10C19 -3 1 20 25 30L42 38C76 54 54 95 5 78L3 56L15 71C40 84 58 60 34 50L16 40C-11 25 5 -9 52 2Z"),
}
METAL = '''<defs>
<linearGradient id="brass" x2="0%" y2="100%">
<stop stop-color="#fffce2"/><stop offset=".40" stop-color="#ffedba"/>
<stop offset=".55" stop-color="#dfb87b"/><stop offset=".84" stop-color="#f5d79e"/>
<stop offset="1" stop-color="#bb8748"/></linearGradient>
</defs>'''


def export(name: str, w: int, h: int, body: str, scale: int = 2, game: bool = True) -> None:
    directory = OUTPUT if game else SOURCE
    directory.mkdir(exist_ok=True, parents=True)
    path = SOURCE / f"{name}.svg"
    xml = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*scale}" height="{h*scale}" viewBox="0 0 {w} {h}">\n{body}\n</svg>\n'
    path.write_text(xml)
    subprocess.run(["sips", "-s", "format", "png", str(path), "--out", str(directory / f"{name}.png")], check=True, stdout=subprocess.DEVNULL)


def word(text: str, width: int, y: int, size: float, space: float) -> str:
    x = (width / size - sum(GLYPHS[c][0] for c in text) - space * (len(text) - 1)) / 2
    paths = []
    for c in text:
        span, path = GLYPHS[c]
        paths.append(f'<path fill-rule="evenodd" transform="translate({x:.2f} 0)" d="{path}"/>')
        x += span + space
    return f'<g transform="translate(0 {y}) scale({size})">' + "".join(paths) + "</g>"


def compass() -> str:
    rings = ['<g fill="none" stroke="#fff" stroke-width="1.8">']
    for radius in (83, 90, 102):
        rings.append(f'<circle cx="128" cy="128" r="{radius}"/>')
    for i in range(72):
        length = 23 if i % 9 == 0 else 12 if i % 3 == 0 else 6
        rings.append(f'<path transform="rotate({i*5} 128 128)" d="M128 26v{length}"/>')
    rings.append('</g>')
    # Six lights bracket a seventh hollow diamond on the sword.
    for angle in (-63, -42, -21, 21, 42, 63):
        rings.append(f'<path transform="rotate({angle} 128 128)" d="M128 7l4 8-4 7-4-7Z"/>')
    rings.append('''<path fill-rule="evenodd" d="M128 1L145 91L191 64L164 110L255 128L154 137L138 170L128 254L118 170L102 137L1 128L92 110L65 64L111 91Z M128 36L116 105L90 121L110 121L128 148L146 121L166 121L140 105Z M128 83L136 112L128 129L120 112Z"/>
    <path d="M21 155Q48 192 89 168L114 151Q89 197 51 183L60 197Q87 210 116 176Q112 215 73 215Q31 202 21 155Z M235 155Q208 192 167 168L142 151Q167 197 205 183L196 197Q169 210 140 176Q144 215 183 215Q225 202 235 155Z"/>''')
    return "".join(rings)


def main() -> None:
    lettering = word("RUNE", 720, 14, 2.08, 11) + word("HUNTERS", 720, 219, 1, 26)
    lettering += '<path d="M0 197H322L344 200L322 203Z M720 197H398L376 200L398 203Z M344 200L360 193L376 200L360 207Z"/>'
    dial = compass()
    export("Seal", 256, 256, f'<g fill="#fff">{dial}</g>', 4)
    export("Legend", 720, 320, f'{METAL}<g fill="url(#brass)">{lettering}</g>', 3)
    export("Ink", 720, 320, f'<g fill="#fff">{lettering}</g>', 2)
    for name, paint in (("RuneHunters", "url(#brass)"), ("Monochrome", "#ffffff")):
        export(name, 800, 620, f'{METAL}<g fill="{paint}"><g transform="translate(272 12)">{dial}</g><g transform="translate(40 280)">{lettering}</g></g>', 4, False)
    export("West", 512, 8, '''<defs><linearGradient id="v"><stop stop-color="#fff"/><stop offset=".35" stop-color="#fff" stop-opacity=".89"/><stop offset=".66" stop-color="#fff" stop-opacity=".42"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs><rect width="512" height="8" fill="url(#v)"/>''')
    export("Star", 64, 64, '<path fill="#fff" d="M32 1L38 26L63 32L38 38L32 63L26 38L1 32L26 26Z"/>')
    # Long elliptic route engraving for the paper menu.
    arcs = []
    for i in range(27):
        f = i * 5
        arcs.append(f'<path d="M-5 {135+f} Q118 {52-f} 271 {124+f} T550 {63-f}"/>')
    export("Soundings", 512, 280, '<g fill="none" stroke="#fff" stroke-width="1.5">' + "".join(arcs) + '</g>')


if __name__ == "__main__":
    main()
