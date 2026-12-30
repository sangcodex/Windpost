"""The clerk matches six copper counters a day. A green seventh stays inside his wallet."""

from __future__ import annotations

from math import cos, pi, sin
from pathlib import Path

import atelier
import bpy
import clothes
import distant
import studio
from atelier import Part, V, X, Y, Z, clamp, ellipse
from craft import BONE, COPPER, SAIL, plaque
from nib import ACROSS, GRIP, OUT, UP, blender
from portrait import FACE, GOLD, LIGHT
from residents import Worker
from sleeves import replace_cuffs
from tailoring import ROLES, SHOE, TAN, THREAD, WALNUT, buckle, button

NAME = "TollTaker"
FACE[NAME] = ["BD7A54", "A24931", "252038", "493B4F", "BE9E8C", "208179"]
ROLES[NAME] = ["22395A", "1D7974", "1C293D", "B34335", "80262D", "F3AE49", "313142"]
BLUE = "Fabric_Channel_203754"
COAT = "Fabric_Doublet_196A6A"
SHADOW = "Fabric_Binding_163D4E"
PLUM = "Fabric_Aubergine_702C47"
SILK = "Fabric_Cinnabar_D75F38"
RIM = "Brass_Paillons_FFCC79"
ENAMEL = "Eye_Emerald_52CFB4"
SILVER = "Hair_Salt_CCC2B4"
SLEEVE = "Leather_Green_194C5A"


class TollTaker(Worker):
    cheeks, jaw, eyelids, brow, nose = 1.011, 1.113, 0.849, 0.163, 0.013

    def portrait(self) -> None:
        super().portrait()
        # The off-side brow lifts when the books fail to balance.
        brow = atelier.PARTS[-1]
        brow.verts = [
            (x, y, z + 0.012 * clamp((z - 1.25) / 0.032) if x > 0 else z) for x, y, z in brow.verts
        ]

    def haircut(self) -> None:
        hair = self._cap(0.159, 1.172)
        self._tuck(hair, 1.247)
        for s in (-1, 1):
            for i in range(4):
                x = 0.204 * cos(0.29 + i * 0.37)
                y = 0.217 * sin(0.29 + i * 0.37)
                hair.oval((s * x, y, 1.203 + 0.011 * sin(i)), (0.047, 0.046, 0.051), self.hair, 10, 6)
            for i in range(3):
                start = V((s * (0.125 + 0.028 * i), -0.162 + 0.027 * i, 1.365))
                hook = [
                    start,
                    (s * (0.194 + 0.018 * i), -0.142 + 0.019 * i, 1.315),
                    (s * (0.224 + 0.01 * i), -0.115 + 0.024 * i, 1.256),
                    (s * (0.211 + 0.01 * i), -0.095 + 0.015 * i, 1.19 + 0.006 * i),
                    (s * (0.191 + 0.008 * i), -0.125 + 0.016 * i, 1.175 + 0.004 * i),
                ]
                hair.sweep(
                    hook, [0.028, 0.041, 0.033, 0.027, 0.004], self.hair if i != 1 else self.shade, 9, 3, Z
                )
                hair.sweep(
                    [V(v) - Y * r for v, r in zip(hook, (0.028, 0.042, 0.033, 0.028, 0.006), strict=True)],
                    [0.001, 0.005, 0.009, 0.006, 0.001],
                    SILVER if i == 1 else self.glint,
                    6,
                    3,
                    X,
                )
            roll = [
                self.point(0, 1.153, 0.012),
                self.point(s * 0.029, 1.151, 0.015),
                self.point(s * 0.069, 1.141, 0.017),
                self.point(s * 0.094, 1.14, 0.017),
                self.point(s * 0.116, 1.155, 0.016),
                self.point(s * 0.107, 1.162, 0.018),
            ]
            hair.sweep(
                roll,
                [0.006, (0.021, 0.017), (0.018, 0.013), (0.015, 0.011), (0.009, 0.007), 0.001],
                self.hair,
                10,
                4,
                Z,
            )
            for i in (-1, 1):
                hair.sweep(
                    [
                        V(v) - d * Y + i * 0.005 * Z
                        for v, d in zip(roll, (0.006, 0.015, 0.012, 0.011, 0.006, 0.001), strict=True)
                    ],
                    [0.0008, 0.0023, 0.002, 0.0037, 0.002, 0.0005],
                    self.glint if i < 0 else self.shade,
                    5,
                    2,
                    X,
                )
            for k in range(2):
                corner = [
                    self.point(s * (x + 0.008 * k), z - 0.012 * k, 0.002)
                    for x, z in ((0.121, 1.199), (0.138, 1.195), (0.153, 1.197))
                ]
                hair.sweep(corner, [0.0004, 0.002, 0.0005], self.rose, 5, 2, Z)
        # One curl sits ahead of the band. The sweep of the cap leaves it exposed.
        for j in range(2):
            self._lock(
                hair,
                [
                    (-0.14, -0.123, 1.431),
                    (-0.106, -0.204, 1.38),
                    (-0.015, -0.222, 1.332 - 0.022 * j),
                    (0.088, -0.205, 1.316 + 0.014 * j),
                ],
                0.049,
                1,
            )
        self._reader()
        _bonnet()

    def _reader(self) -> None:
        eye = Part("Portrait - chained half moon lens", "Head")
        c = V((-0.09, -0.216, 1.214))
        side = (X - 0.369 * Y).normalized()
        normal = side.cross(Z)
        circ = ellipse(c, (0.071, 0.057), 30, side, Z, power=0.867)
        eye.rim(circ, 0.0057, RIM, 7)
        eye.sweep([circ[j] + normal * 0.002 for j in range(2, 14)], 0.0064, COPPER, 7, 1)
        for j in (2, 3, 4, 5):
            eye.sweep([circ[j] + normal * 0.007, circ[j + 1] + normal * 0.007], 0.0019, LIGHT, 5, 1)
        for i in (0, 15):
            eye.disk(circ[i], normal, 0.009, 0.009, GOLD, 10)
        eye.sweep(
            [circ[0], (-0.006, -0.249, 1.224), (0.016, -0.242, 1.209), (0.017, -0.24, 1.198)],
            [0.005, 0.004, 0.004, 0.006],
            RIM,
            6,
            3,
            Z,
        )
        eye.sweep(
            [circ[15], (-0.215, -0.129, 1.209), (-0.245, -0.042, 1.202), (-0.243, 0.008, 1.175)],
            [0.005, 0.005, 0.008, 0.005],
            SHOE,
            7,
            3,
            X,
        )
        chain = [
            circ[16],
            (-0.197, -0.198, 1.14),
            (-0.235, -0.146, 1.092),
            (-0.267, -0.057, 1.102),
            (-0.242, -0.031, 1.179),
        ]
        eye.sweep(chain, 0.0029, GOLD, 6, 3)
        eye.oval((-0.235, -0.146, 1.092), (0.011, 0.009, 0.018), ENAMEL, 9, 6)
        eye.disk((0.243, -0.044, 1.155), -Y, 0.013, 0.014, GOLD, 12)


def _bonnet() -> None:
    hat = Part("Portrait - harbor comptroller cap", "Head")

    def offset(q: V, angle: float) -> V:
        dip = clamp((1.58 - q.z) / 0.19)
        return q - Z * dip * (0.128 * q.x + 0.04 * max(sin(angle), 0))

    band = hat.loft(
        [
            (1.333, 0.239, 0.214),
            (1.343, 0.254, 0.226),
            (1.372, 0.264, 0.246),
            (1.41, 0.27, 0.243),
            (1.427, 0.253, 0.227),
        ],
        SHADOW,
        38,
        2,
        warp=offset,
    )
    for j in (1, 6):
        hat.rim(band[j], 0.006, GOLD)
    hat.stitch(band[3], THREAD, 0.024, 0.002)
    peak = hat.loft(
        [
            (1.417, 0.245, 0.224),
            (1.431, 0.287, 0.26, -0.011, 0.018),
            (1.46, 0.291, 0.26, -0.03, 0.034),
            (1.488, 0.277, 0.251, -0.041, 0.049),
            (1.516, 0.235, 0.21, -0.068, 0.054),
            (1.551, 0.142, 0.141, -0.091, 0.081),
            (1.553, 0.083, 0.083, -0.105, 0.087),
        ],
        BLUE,
        42,
        2,
        warp=offset,
    )
    for j in range(0, 42, 7):
        hat.sweep([row[j] for row in peak[2:]], 0.0034, COAT, 6, 1)
    for j in (3, 6):
        hat.rim(peak[j], 0.0044, PLUM if j == 3 else RIM)
    hat.disk((-0.105, 0.087, 1.555), Z, 0.041, 0.017, COPPER, 14)
    hat.oval((-0.105, 0.087, 1.564), (0.024, 0.021, 0.014), ENAMEL, 10, 6)
    # A red seal and balanced pans. The two ribbons are mismatched on purpose.
    c = V((0.117, -0.217, 1.406))
    for s in (-1, 1):
        points = [
            c,
            (0.159 + 0.027 * s, -0.211 + 0.013 * s, 1.46),
            (0.177 + 0.038 * s, -0.207 + 0.016 * s, 1.504 + 0.015 * s),
            (0.191 + 0.046 * s, -0.198 + 0.024 * s, 1.555 + 0.049 * s),
        ]
        hat.sweep(
            points,
            [(0.013, 0.007), (0.024, 0.008), (0.023, 0.006), (0.001, 0.002)],
            SILK if s == 1 else COAT,
            8,
            4,
            X,
        )
        hat.sweep([V(p) - 0.006 * Y for p in points], [0.003, 0.004, 0.002, 0.0008], SAIL, 5, 3, X)
    hat.disk(c, -Y, 0.068, 0.027, RIM, 16)
    hat.disk(c - 0.015 * Y, -Y, 0.059, 0.023, PLUM, 16)
    c -= 0.032 * Y
    hat.sweep([c - 0.043 * X + 0.016 * Z, c + 0.043 * X + 0.016 * Z], 0.0046, GOLD, 7, 1, Y)
    hat.sweep([c - 0.029 * Z, c + 0.031 * Z], 0.0054, GOLD, 7, 1, X)
    for s in (-1, 1):
        q = c + 0.029 * s * X
        hat.sweep(
            [q - 0.017 * X - 0.011 * Z, q + 0.015 * Z, q + 0.017 * X - 0.011 * Z], 0.0026, RIM, 5, 1, Y
        )
        hat.oval(q - 0.013 * Z, (0.019, 0.006, 0.007), LIGHT, 8, 5)
    hat.disk(c - 0.028 * Z, -Y, 0.009, 0.009, ENAMEL, 9)


def _hand() -> None:
    """Pinch a ten-millimetre shaft between the index and thumb, with the last digits tucked."""
    atelier.PARTS[:] = [p for p in atelier.PARTS if p.bone != "HandR"]
    skin = "Skin_Honey_" + FACE[NAME][0]
    hand = Part("Portrait - inky fingertips", "HandR", lambda q: V((0.234, -0.076, 0.587)) + blender(q))
    hand.sweep(
        [
            (0, 0.021, 0),
            (0, 0, 0),
            (-0.008, -0.021, 0.009),
            (-0.011, -0.042, 0.016),
            (-0.012, -0.056, 0.018),
        ],
        [(0.021, 0.029), (0.029, 0.037), (0.031, 0.043), (0.023, 0.041), (0.016, 0.039)],
        skin,
        12,
        3,
        X,
    )
    for j in range(4):
        c = GRIP + UP * (0.026 - 0.022 * j)
        curve = [V((-0.019, -0.037, c.z)), V((-0.02, -0.049, c.z))]
        r = (0.018, 0.0165, 0.016, 0.016)[j]
        for i in range(7):
            a = pi + i * (0.525 - 0.037 * abs(j - 1))
            curve.append(c + r * (cos(a) * ACROSS + sin(a) * OUT))
        hand.sweep(curve, [0.012, 0.013, 0.011, 0.011, 0.011, 0.011, 0.011, 0.009, 0.006], skin, 9, 2, UP)
        if j < 2:
            hand.oval(
                curve[-2] + ACROSS * 0.006,
                (0.003, 0.004, 0.007),
                "Skin_Ink_433442" if not j else "Skin_Nail_E2A074",
                7,
                5,
            )
    hand.sweep(
        [
            (0.018, -0.009, 0.026),
            (0.034, -0.029, 0.036),
            (0.038, -0.052, 0.042),
            (0.032, -0.076, 0.041),
            (0.022, -0.084, 0.039),
        ],
        [0.012, 0.016, 0.014, 0.013, 0.01],
        skin,
        9,
        3,
        Z,
    )
    hand.oval((0.033, -0.084, 0.044), (0.005, 0.006, 0.008), "Skin_Nail_E2A074", 8, 5)
    # Preserve the open shaft when the far mesh loses small knuckle loops.
    for i, (x, y, z) in enumerate(hand.verts):
        q = V((0.234 - x, z - 0.587, -0.076 - y))
        center = GRIP + UP * (q - GRIP).dot(UP)
        if (q - center).length < 0.0075:
            hand.verts[i] = V((0.234, -0.076, 0.587)) + blender(center + (q - center).normalized() * 0.0075)
    # Reverse the winding of the mirrored Unity-space hand before AO is evaluated.
    hand.faces = [f[::-1] for f in hand.faces]


def _uniform() -> None:
    _hand()
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith("Coat - piping")]
    jacket = Part("Frock - brass buttons and ink cuffs", "Spine")
    edge = jacket.loft(
        [
            (0.718, 0.172, 0.135),
            (0.733, 0.186, 0.143),
            (0.818, 0.188, 0.145),
            (0.911, 0.187, 0.139),
            (0.946, 0.165, 0.126),
            (0.982, 0.118, 0.103),
        ],
        COAT,
        28,
        3,
        power=0.785,
    )
    jacket.rim(edge[1], 0.003, GOLD)
    for s, side in ((-1, "L"), (1, "R")):
        lapel = [
            V((0.117 * s, -0.098, 0.963)),
            V((0.116 * s, -0.124, 0.934)),
            V((0.063 * s, -0.146, 0.875)),
            V((0, -0.153, 0.842)),
        ]
        jacket.sweep(lapel, [(0.031, 0.009), (0.034, 0.01), (0.021, 0.01), (0.007, 0.005)], BLUE, 8, 4, X)
        jacket.sweep([v - Y * 0.009 for v in lapel], [0.0023, 0.0037, 0.003, 0.0012], RIM, 5, 4)
        for j in range(3):
            button(jacket, (s * 0.052, -0.152, 0.759 + 0.042 * j), -Y, 0.013, GOLD, False)
        cuff = Part("Sleeve - ink guard " + side, "Elbow" + side)
        rows = cuff.loft(
            [
                (0.604, 0.063, 0.065, s * 0.234, -0.064),
                (0.609, 0.067, 0.069, s * 0.234, -0.064),
                (0.632, 0.073, 0.07, s * 0.236, -0.052),
                (0.641, 0.068, 0.067, s * 0.237, -0.049),
            ],
            SLEEVE,
            16,
            2,
            warp=lambda q, a: q - Z * (0.031 * sin(a)),
        )
        for i in (1, 4):
            cuff.rim(rows[i], 0.0027, GOLD)
        button(cuff, (s * 0.309, -0.051, 0.622), X * s, 0.014, ENAMEL)
        arm = Part("Census tabs " + side, "Arm" + side)
        rows = arm.loft(
            [
                (0.798, 0.068, 0.069, s * 0.224, 0.002),
                (0.806, 0.076, 0.074, s * 0.221, 0.003),
                (0.865, 0.081, 0.082, s * 0.199, 0.006),
                (0.877, 0.075, 0.077, s * 0.195, 0.005),
            ],
            PLUM,
            18,
            1,
        )
        for j in (1, 2):
            arm.rim(rows[j], 0.0039, RIM)
        for j in range(3):
            arm.disk((s * (0.297 - 0.006 * j), -0.008, 0.819 + j * 0.016), X * s, 0.0069, 0.014, GOLD, 7)
    strap = [(0.121, -0.106, 0.949), (0.118, -0.135, 0.884), (0.096, -0.149, 0.779), (0.124, -0.133, 0.728)]
    jacket.sweep(strap, 0.0036, GOLD, 5, 4)
    c = V((0.094, -0.156, 0.791))
    jacket.disk(c, -Y, 0.037, 0.021, RIM, 16)
    jacket.disk(c - Y * 0.011, -Y, 0.029, 0.014, PLUM, 15)
    jacket.disk(c - Y * 0.021, -Y, 0.018, 0.007, SILK, 10)
    jacket.disk(c - Y * 0.027, -Y, 0.009, 0.008, LIGHT, 8)
    _billfold()


def _billfold() -> None:
    bag = Part("Bag - tally slots and unclaimed chit", "Bag")
    for s in (-1, 1):
        bag.sweep(
            [(0.088 * s, 0.097, 0.804), (0.088 * s, 0.148, 0.73), (0.088 * s, 0.174, 0.648)],
            [(0.022, 0.008)] * 3,
            SHOE,
            7,
            3,
        )
        buckle(bag, (0.088 * s, 0.166, 0.737), 0.019, 0.019)
    plaque(bag, (0, 0.183, 0.622), (0.326, 0.091, 0.165), WALNUT)
    for i in range(3):
        x = (i - 1) * 0.097
        plaque(bag, (x, 0.234, 0.644), (0.083, 0.043, 0.116), TAN)
        plaque(bag, (x, 0.238, 0.699), (0.074, 0.027, 0.067 + 0.036 * (i == 2)), BONE)
        plaque(bag, (x, 0.257, 0.627), (0.078, 0.019, 0.105), SHOE)
        button(bag, (x, 0.269, 0.639), Y, 0.012)
        if i == 2:
            bag.disk((x, 0.251, 0.73), Y, 0.014, 0.006, ENAMEL, 9)
    for s in (-1, 1):
        bag.sweep(
            [(0.148 * s, 0.237, 0.694), (0.152 * s, 0.24, 0.63), (0.147 * s, 0.238, 0.549)],
            [(0.012, 0.005)] * 3,
            THREAD,
            8,
            3,
            X,
        )
    bag.sweep([(-0.144, 0.233, 0.565), (0.144, 0.233, 0.565)], 0.009, TAN, 7, 1)
    for i in range(7):
        bag.disk(((i - 3) * 0.032, 0.239, 0.563), Y, 0.008, 0.009, RIM if i < 6 else ENAMEL, 8)


def _distant_sleeves() -> None:
    """Single-colour bands avoid separated trim when seen across the harbor."""
    atelier.material.cache_clear()
    for side, s in (("L", -1), ("R", 1)):
        joint = "Arm" + side
        arm = bpy.data.objects["WP_" + joint]
        for obj in list(arm.children):
            if obj.type == "MESH":
                bpy.data.objects.remove(obj, do_unlink=True)
        for obj in list(bpy.data.objects["WP_Elbow" + side].children):
            if obj.name.startswith("Sleeve - ink guard"):
                bpy.data.objects.remove(obj, do_unlink=True)
        atelier.PIVOTS[joint] = arm, arm.matrix_world.translation.copy()
        sleeve = Part("Port authority wool " + side, joint)
        profile = [
            (0.735, 0.046, 0.236),
            (0.755, 0.064, 0.235),
            (0.792, 0.067, 0.229),
            (0.803, 0.074, 0.224),
            (0.812, 0.076, 0.22),
            (0.855, 0.081, 0.206),
            (0.867, 0.082, 0.202),
            (0.872, 0.076, 0.198),
            (0.904, 0.079, 0.186),
            (0.941, 0.062, 0.171),
            (0.96, 0.017, 0.162),
        ]
        dyes = [BLUE, BLUE, BLUE, RIM, PLUM, RIM, BLUE, BLUE, BLUE, BLUE]
        sleeve.loft(
            [(z, r, r, x * s, 0.002) for z, r, x in profile], lambda i, j, colors=dyes: colors[j], n=10
        )
        obj = sleeve.bake()
        layer = obj.data.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
        layer.data.foreach_set("color", [1.0] * (4 * len(obj.data.vertices)))
        for index, key in enumerate(sleeve.slots):
            obj.data.materials[index] = bpy.data.materials[key]
    atelier.material.cache_clear()


def build(root: Path) -> None:
    atelier.SOURCE = distant.ROOT = root
    distant.PEOPLE = (NAME,)
    atelier.reset()
    studio.person_rig()
    TollTaker(NAME)
    clothes.foundation(NAME)
    _uniform()
    if len(atelier.PIVOTS) != 20:
        raise ValueError("Resident joint count")
    atelier.finish(NAME)
    distant.build(NAME)
    path = root / (NAME + "_Far.blend")
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    bpy.context.preferences.filepaths.save_version = 0
    replace_cuffs(NAME)
    _distant_sleeves()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, check_existing=False)
