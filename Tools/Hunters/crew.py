"""Harbor-scale companions, packed by the original Windpost WPM3 exporter.

blender --background --factory-startup --threads 3 --python-exit-code 1 \
    --python Tools/Hunters/crew.py -- --review Drift Strand
Omit names to rebuild the seven outfits. All dimensions are metres.
"""

from __future__ import annotations

import argparse
import gzip
import io
import struct
import sys
from math import cos, sin, tau
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Characters"), str(HERE.parent)]

import atelier
import bake
import crew_crowns
import distant
import dress
import kit
import portrait
import studio
import tailoring
from atelier import Part, V, X, Y, Z, ellipse
from crew_faces import CrewFace
from crew_shapes import AMBER, AZURE, JADE, SCARLET, SILK, anchor, curl, rimmed
from dress import AQUA, EMBER, INK, IVORY
from portrait import GOLD, LIGHT
from tailoring import SHOE, button, palette

# Repeated identities use one skin, hair and iris palette across every outfit.
EVE = "FFD5AA D77C65 7391AC B9D0DE F9FFFF 107B8E"
KAI = "EBA874 B75A42 371D28 703C31 B46136 704528"
LYS = "FFCFAD D47470 3B265F 6A448E C58DDD 734BB1"
# Profile, gaiter and shoulder construction, then coat, facing, lapel, wrap, lining, piping and trousers.
STYLES = {
    "Drift": (EVE, "Kestrel", "1A5779 FCF2CF 152F56 22AEBA 12607C D4F6E7 273853"),
    "Strand": (KAI, "Kestrel", "F7E3AE 254169 172744 C33831 7D1E2A F6A441 253955"),
    "Evelyn": (EVE, "Reef", "17466B 31889C 142547 17B9BA 105375 B2FFF6 16294A"),
    "Kael": (KAI, "Aegis", "1A3559 7B97A7 182437 C22E35 751F34 FF9950 21314D"),
    "Lyssia": (LYS, "Solstice", "372568 83509B 1B2153 7035A3 391F69 FFCA70 30204F"),
    "Rose": (EVE, "Solstice", "901A38 C53854 291932 B03052 58112F FF997C 341A35"),
    "Meteor": (KAI, "Aegis", "282C40 714136 151D2B DE562B 812526 FFB337 26223B"),
}
ROOT = atelier.PROJECT / "ArtSource" / "Hunters" / "Crew"
PACKED = atelier.PROJECT / "Assets" / "Resources" / "Models"
REVIEW = ROOT / "Review"


def summer_hat(face, girl):
    _, edge, trim, wrap, shade, accent, _ = palette("Courier")
    p = Part("Pilot - folded cap" if girl else "Deckhand - knotted kerchief", "Head")

    def incline(pos, a):
        return pos + Z * ((0.11 if girl else -0.08) * pos.x - 0.038 * pos.y + 0.005 * sin(3 * a))

    if girl:
        for s in (-1, 1):
            curl(face, s)
        cap = p.loft(
            [
                (1.333, 0.24, 0.223),
                (1.356, 0.249, 0.23),
                (1.411, 0.256, 0.241),
                (1.449, 0.313, 0.289),
                (1.49, 0.303, 0.277),
                (1.52, 0.258, 0.238),
                (1.548, 0.177, 0.165),
                (1.567, 0.06, 0.06),
                (1.567, 0.005, 0.005),
            ],
            lambda i, j: trim if j < 5 else SILK,
            40,
            steps=2,
            warp=incline,
        )
        p.rim(cap[2], 0.0042, LIGHT)
        p.rim(cap[6], 0.0076, AZURE)
        p.rim(cap[8], 0.0042, wrap)
        for j in range(0, 40, 5):
            p.sweep([r[j] for r in cap[8:15]], 0.0019, IVORY, 5, 1)
        p.disk((0, 0, 1.57), Z, 0.038, 0.012, AZURE, 14)
        p.disk((0, 0, 1.58), Z, 0.017, 0.011, GOLD, 12)
        p.disk((0, -0.246, 1.417), -Y, 0.066, 0.029, GOLD, 28)
        p.disk((0, -0.264, 1.417), -Y, 0.057, 0.012, trim, 28)
        anchor(p, (0, -0.276, 1.418), 0.049, LIGHT)
        for s in (-1, 1):
            button(p, (s * 0.168, -0.175, 1.391 + s * 0.018), (0.6 * s, -0.8, 0), 0.02, AQUA)
            for j in range(2):
                p.sweep(
                    [
                        (s * 0.128, 0.173, 1.418),
                        (s * 0.219, 0.18, 1.353),
                        (s * (0.281 + j * 0.016), 0.205, 1.22),
                        (s * (0.34 + j * 0.02), 0.161, 1.169 + 0.071 * j),
                    ],
                    [(0.021, 0.011), (0.032, 0.01), (0.029, 0.011), (0.021, 0.005)],
                    wrap if j else trim,
                    8,
                    3,
                    Y,
                )
    else:
        cap = p.loft(
            [
                (1.348, 0.235, 0.214),
                (1.364, 0.249, 0.227),
                (1.389, 0.249, 0.224),
                (1.425, 0.235, 0.21),
                (1.48, 0.205, 0.184),
                (1.519, 0.132, 0.134),
                (1.542, 0.062, 0.057),
                (1.545, 0.008, 0.008),
            ],
            lambda i, j: shade if j == 2 else wrap,
            40,
            steps=3,
            warp=incline,
        )
        for j in (2, 4, 8):
            p.rim(cap[j], 0.0034, accent if j != 4 else IVORY)
        for j in range(0, 40, 4):
            t = cap[11][j]
            p.oval(t, (0.009, 0.009, 0.01), IVORY, 8, 4)
        p.oval((0.228, 0.062, 1.336), (0.073, 0.078, 0.07), wrap, 16, 9)
        for j in range(2):
            r = p.sweep(
                [
                    (0.212, 0.044, 1.351),
                    (0.274, 0.06, 1.326),
                    (0.318, 0.087, 1.285 + 0.086 * j),
                    (0.378, 0.102, 1.251 + 0.114 * j),
                    (0.406, 0.123, 1.27 + 0.133 * j),
                ],
                [(0.021, 0.032), (0.033, 0.042), (0.023, 0.047), (0.011, 0.023), (0.001, 0.001)],
                wrap if j else shade,
                9,
                3,
                Y,
            )
            p.sweep([row[2] for row in r], 0.0034, accent, 5, 1)
        rimmed(p, (-0.114, -0.211, 1.411), 0.047, AMBER)
        p.sweep(
            [(-0.156, -0.184, 1.407), (-0.2, -0.157, 1.415), (-0.252, -0.11, 1.454)], [0.016, 0.014, 0.001], LIGHT, 8, 3
        )
        # A split fringe and a brass hoop mark the sailor even without the pack.
        for j in range(4):
            x = j * 0.059 - 0.098
            p.sweep(
                [(x, -0.162, 1.359), (x - 0.015, -0.203, 1.338), (x - 0.061, -0.192, 1.287 + 0.019 * j)],
                [(0.028, 0.021), (0.037, 0.018), (0.001, 0.001)],
                face.hair if j % 2 else face.shade,
                9,
                3,
            )
        p.rim(ellipse((-0.231, -0.043, 1.123), (0.024, 0.038), 22, X, Z), 0.0051, GOLD, 7)


def sail_bag(girl):
    kit.strap()
    bag = Part("Deck - signal satchel" if girl else "Deck - rescue ring", "Bag")
    p = V((0, 0.225, 0.738))
    bag.oval(p, (0.149, 0.063, 0.146), AZURE if girl else INK, 20, 11, power=0.48)
    for a in (-1, 1):
        bag.rim(ellipse(p + Y * a * 0.052, (0.145, 0.14), 32, X, Z, 0.49), 0.007, SHOE)
    if girl:
        bag.oval(p + Z * 0.057 + Y * 0.044, (0.148, 0.034, 0.077), SILK, 22, 10, power=0.55)
        bag.rim(ellipse(p + Y * 0.071 + Z * 0.066, (0.13, 0.059), 28, X, Z, 0.48), 0.0045, AZURE)
        for s in (-1, 1):
            bag.oval(p + X * (0.106 * s) + Y * 0.065, (0.018, 0.011, 0.079), SHOE, 10, 6, power=0.48)
            button(bag, p + X * (0.106 * s) + Y * 0.078 - Z * 0.036, Y, 0.013)
        rimmed(bag, p + Y * 0.084 + Z * 0.035, 0.042, AQUA, True)
        q = V((-0.013, 0.247, 0.56))
        bag.sweep([q - X * 0.171, q + X * 0.171], 0.041, IVORY, 18, 1)
        for side in (-1, 1):
            bag.disk(q + X * side * 0.11, X, 0.046, 0.02, SHOE)
            bag.disk(q + X * side * 0.169, X, 0.043, 0.011, GOLD)
    else:
        c = p + Y * 0.068
        bag.sweep(
            ellipse(c, (0.121, 0.121), 48, X, Z),
            0.035,
            lambda i, j: SCARLET if (j + 3) % 12 < 6 else SILK,
            12,
            1,
            Y,
            loop=True,
        )
        rope = [c + (0.17 + 0.012 * cos(a * 4)) * (X * cos(a) + Z * sin(a)) for a in (t * tau / 64 for t in range(64))]
        bag.rim(rope, 0.006, IVORY, 6)
        for sign in (-1, 1):
            for t in (-1, 1):
                v = (sign * X + t * Z).normalized()
                bag.sweep([c + v * 0.115, c + v * 0.162], 0.0085, GOLD, 7, 1, Y)
        anchor(bag, c, 0.067, LIGHT, True)
    brooch = Part("Summer - lapels and regatta pin", "Spine")
    for s in (-1, 1):
        for j in (0, 1):
            brooch.sweep(
                [
                    (0.17 * s, -0.094, 0.948 - 0.02 * j),
                    (0.112 * s, -0.139, 0.913 - 0.021 * j),
                    (0.048 * s, -0.151, 0.886 - 0.021 * j),
                    (0.008 * s, -0.155, 0.856 - 0.02 * j),
                ],
                [0.004, 0.006, 0.006, 0.004],
                AZURE if girl else IVORY,
                6,
                2,
            )
    rimmed(brooch, (0, -0.154, 0.884), 0.039, JADE if girl else EMBER)


def expedition(face, name):
    if name in ("Evelyn", "Rose"):
        crew_crowns.tide_crown(face, name == "Rose")
    elif name in ("Kael", "Meteor"):
        crew_crowns.knight(face, name == "Meteor")
    else:
        crew_crowns.stargazer(face)


def rig_nodes(path: Path) -> dict[str, tuple[str, tuple[float, ...], bool]]:
    stream = io.BytesIO(gzip.decompress(path.read_bytes()))

    def value(fmt):
        return struct.unpack(fmt, stream.read(struct.calcsize(fmt)))

    def label():
        return stream.read(value("<H")[0]).decode()

    assert stream.read(4) == b"WPM3", path
    nodes = {}
    for _ in range(value("<I")[0]):
        key, parent = label(), label()
        pos = value("<fff")
        nv, ni = value("<II")
        assert ni % 3 == 0 and key not in nodes
        nodes[key] = (parent, pos, nv > 0)
        stream.seek(nv * bake.VERT.itemsize, 1)
        if ni:
            assert max(value(f"<{ni}I")) < nv
    assert stream.tell() == len(stream.getbuffer()), path
    return nodes


def export(name: str) -> None:
    for suffix in ("", "_Far"):
        bake.bake(ROOT / (name + suffix + ".blend"), 0 if suffix else 10)
        file = PACKED / "Hunters" / "Crew" / (name + suffix + ".wpm")
        nodes = rig_nodes(file)
        for old in ("Aegis", "Kestrel"):
            expected = rig_nodes(file.parent.parent / (old + suffix + ".wpm"))
            assert nodes == expected, (name, old, set(nodes.items()) ^ set(expected.items()))
        print(f"CREW_RIG_OK name={name + suffix} nodes={len(nodes)}", flush=True)


def review(name: str) -> None:
    bpy.ops.wm.open_mainfile(filepath=str(ROOT / (name + ".blend")), load_ui=False, use_scripts=False)
    studio.studio()
    scene = bpy.context.scene
    scene.cycles.samples = 10
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    # Keep the silhouette and scarf inside a square tile. Studio-only geometry stays out of source files.
    studio.photograph(name + "-bust", -0.145, 1.262, 0.865, 0.038, size=512, ratio=1.0)
    scene.render.film_transparent = False
    scene.cycles.samples = 4
    studio.photograph(name, -0.39, 0.86, 1.922, 0.104, size=680)
    studio.photograph(name + "-turn", 2.72, 0.86, 1.922, 0.142, size=590)


def _assemble(name: str) -> None:
    face_key, profile, wool = STYLES[name]
    atelier.reset()
    studio.person_rig()
    portrait.FACE["Courier"] = tuple(face_key.split())
    tailoring.ROLES["Courier"] = tuple(wool.split())
    face = CrewFace("knight" if face_key == KAI else "mage" if face_key == LYS else "hunter")
    nape = Part("Locks - hair under the brim", "Head")
    nape.oval((0, 0.112, 1.29), (0.177, 0.094, 0.13), face.shade, 23, 12)
    tailoring.outfit("Courier")
    remove = ("Glove - ", "Underlap - ") if profile == "Aegis" else ("Glove - ",)
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith(remove)]
    dress.gloves()
    dress.uniform(profile)
    if name in ("Drift", "Strand"):
        summer_hat(face, name == "Drift")
        sail_bag(name == "Drift")
    else:
        expedition(face, name)
    crew_crowns.silhouette(name)


def build(name: str) -> None:
    _assemble(name)
    atelier.finish(name, True)
    distant.build(name)
    export(name)


def main() -> None:
    atelier.SOURCE = distant.ROOT = ROOT
    studio.CHECKS = REVIEW
    distant.PEOPLE = tuple(STYLES)
    bake.OUTPUT = PACKED
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--review-only", action="store_true")
    parser.add_argument(
        "--verify", action="store_true", help="Check assembled mesh and both packed rigs without writing assets."
    )
    parser.add_argument("roles", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
    names = args.roles or STYLES.keys()
    for name in names:
        if name not in STYLES:
            raise ValueError(name)
        if args.verify:
            _assemble(name)
            atelier.finish(name, False)
            for suffix in ("", "_Far"):
                shipped = rig_nodes(PACKED / "Hunters" / "Crew" / (name + suffix + ".wpm"))
                for baseline in ("Aegis", "Kestrel"):
                    assert shipped == rig_nodes(PACKED / "Hunters" / (baseline + suffix + ".wpm"))
                assert set(shipped) == set(atelier.PIVOTS) | {""}
            print(f"CREW_VERIFIED {name} nodes={len(shipped)}")
        elif not args.review_only:
            build(name)
    if args.verify:
        return
    if args.review or args.review_only:
        for name in names:
            review(name)


if __name__ == "__main__":
    main()
