"""Occupational clothing, vessel lights, salvage and the tide keeper's tally."""
from __future__ import annotations

from math import copysign, cos, pi, sin, sqrt, tau

import atelier
import bpy
import dress
import tailoring
from atelier import Part, V, X, Y, Z, ellipse
from portrait import GOLD, LIGHT
from tailoring import PIPING, SHOE, TAN, THREAD, WALNUT, buckle, button

from craft import BLACK, BLUE, BONE, CLAY, COPPER, DARK, DEPTH, JADE, LEAF, OAK, OIL, PATINA
from craft import RED, ROSE, SAIL, SALT, SEA, SUN, TAR, TEAL, plaque, seal

tailoring.ROLES.update({
    "Chixi": "123B50 137882 132939 D96735 A33D22 FFC665 393754".split(),
    "MengYan": "354C4C 59392F 2A3138 C28231 8C4924 FFE19E 322732".split(),
    "Xiaohe": "E99C3B F4B848 92382D 418461 224C42 BAEBA7 434551".split(),
    "Sentry": "193653 1B485E 101F31 8F2633 591C2C DA8037 182D47".split(),
})


def foundation(name: str) -> None:
    tailoring.outfit(name)
    exclude = ("Underlap", "Wool - twin windblown", "Rain cape")
    if name in ("Xiaohe", "Galley", "Smith", "Ferrant", "Runner"):
        exclude += ("Coat - piping",)
    atelier.PARTS[:] = [part for part in atelier.PARTS
                        if not part.name.startswith(exclude)]
    neck = Part("Collar - lining", "Spine")
    neck.oval((0, 0, 1.001), (.087, .081, .069), "Skin_Neck_"+tailoring.FACE[name][0], 14, 8)
    if name in ("Sentry", "Smith"):
        for part in atelier.PARTS:
            if part.name.startswith("Wool - gauntlet"):
                part.verts = [(.813*x+copysign(.235*.187, x), -.076+(y+.076)*.85, z)
                              for x, y, z in part.verts]
    _, edge, trim, wrap, shadow, accent, _ = tailoring.palette(name)
    silk = Part("Scarf - short mooring tails", "Scarf")
    for j in range(2):
        p = [(.121, .12, 1.031), (.169+j*.016, .181, 1.029),
             (.163+j*.056, .217, .963), (.218+j*.036, .265, .926+j*.033)]
        strips = silk.sweep(p, [(.014, .006), (.026, .007), (.032, .006), (.028, .006)],
                            wrap if j else shadow, 10, 4, X, power=.56)
        for k in [-4, -2]:
            silk.rim(strips[k], .0023, accent, 5)
    belt = Part("Waist - hand tooled calfskin", "Spine",
                (lambda p: V((p.x*1.09, p.y*1.128, p.z))) if name == "Xiaohe" else None)
    rows = belt.loft([(.673, .179, .133), (.682, .182, .138), (.713, .173, .132),
                      (.729, .168, .128)], SHOE, 26, 2, power=.85)
    belt.rim(rows[1], .003, PIPING, 5)
    belt.rim(rows[-1], .003, TAN, 5)
    belt.stitch(rows[3], THREAD, .015, .0014)
    buckle(belt, (0, -.145, .704), .038, .024)
    for side, s in [("L", -1), ("R", 1)]:
        spats = Part("Boot - button gaiter "+side, "Knee"+side)
        rows = spats.loft([(.161, .07, .07, s*.118), (.206, .075, .074, s*.117, -.003),
                           (.267, .079, .072, s*.112, -.009), (.278, .074, .068, s*.112, -.01)],
                          trim, 16, 2)
        spats.rim(rows[1], .004, edge)
        spats.rim(rows[4], .003, accent)
        for j in range(3):
            button(spats, (s*.168, -.058, .201+j*.023), (s*.69, -.79, 0), .008, GOLD, False)


def ferrier() -> None:
    # Matching sleeve caps stay on the animated arms when they lift above the cape.
    for part in atelier.PARTS:
        if not part.name.startswith("Wool - gathered"):
            continue
        slot = part.slots.setdefault(TEAL, len(part.slots))
        for i, face in enumerate(part.faces):
            if min(part.verts[v][2] for v in face) > .845:
                part.assign[i] = slot
    shawl = Part("Tidal cape - pleats and salt foam", "Spine")
    def fold(p: V, angle: float) -> V:
        rear = max(0, sin(angle))**2
        hem = max(0, 1.017-p.z)
        return p+Z*((.068*cos(10*angle)-.747*rear)*hem)+Y*(.02*rear)
    rows = shawl.loft([(.836, .297, .162), (.844, .305, .17), (.89, .298, .169),
                       (.933, .276, .157), (.984, .184, .129), (1.018, .09, .084)],
                      TEAL, 56, 2, warp=fold)
    for i, tone in [(0, SEA), (1, GOLD), (3, JADE)]:
        shawl.rim(rows[i], .0045, tone, 6)
    for s in [-1, 1]:
        chain = [(.119*s, -.116, .983), (.141*s, -.141, .917),
                 (.113*s, -.171, .847), (.092*s, -.178, .797)]
        shawl.sweep(chain, .004, GOLD, 6)
        for j in range(8):
            x = .061+.021*j
            p = V((s*x, -.17*sqrt(1-(x/.303)**2), .878+.012*cos(j*.628)))
            shawl.oval(p, (.005, .005, .007), BONE, 7, 4)
        _signal(s, OIL if s > 0 else DARK)
    shawl.sweep([(-.037, -.159, .915), (.064, -.161, .934)], .004, LIGHT, 7, 1)
    seal(shawl, (0, -.166, .925), .046)
    bag = Part("Bag - rope, oiled satchel and fid", "Bag")
    bag.oval((-.036, .205, .748), (.141, .063, .127), WALNUT, 18, 10, power=.53)
    for i in range(4):
        bag.rim(ellipse((-.04, .265+i*.003, .75), (.094-.012*i, .11-.011*i),
                        23, X, Z), .009, SAIL if i%2 else PIPING, 6)
    for sign in [-1, 1]:
        plaque(bag, (-.04, .282, .749+sign*.085), (.044, .038, .083), TAN)
        bag.disk((-.04, .305, .752+sign*.081), Y, .011, .007, GOLD)
    bag.sweep([(.053, .253, .666), (.108, .217, .591), (.148, .183, .583),
               (.161, .208, .624), (.111, .236, .734)], .008, SAIL, 6)
    bag.sweep([(.094, .237, .63), (.102, .234, .827), (.131, .223, .899)],
              [.005, .012, .016], OAK, 8)


def _signal(sign: int, tone: str) -> None:
    p = V((sign*.093, -.177, .741))
    k = Part("Paired lamps - oil and memory", "Spine")
    k.rim(ellipse(p+Z*.061, (.016, .019), 12, X, Z), .003, LIGHT)
    for s in [-1, 1]:
        k.disk(p+Z*s*.034, Z, .034, .009, GOLD, 10)
    k.loft([(.702, .014, .014, p.x, p.y), (.71, .031, .031, p.x, p.y),
            (.771, .031, .031, p.x, p.y), (.779, .014, .014, p.x, p.y)], tone, 6, soft=False)
    for i in range(6):
        d = V((cos(i*tau/6), sin(i*tau/6), 0))
        k.sweep([p+d*.031-Z*.032, p+d*.031+Z*.032], .0028, COPPER, 5, 1)
    k.oval(p+Z*.044, (.029, .029, .012), PATINA)
    k.oval(p-Z*.049, (.009, .009, .015), GOLD)


def _year(k: Part, p: V, value: int) -> None:
    strokes = [(0, 1), (1, 2), (2, 3), (4, 3), (5, 4), (0, 5), (5, 2)]
    nums = ["012345", "12", "01643", "01623", "5612", "05623", "056234", "012", "0123456", "012356"]
    for index, digit in enumerate(f"{value:02d}"):
        c = p-X*.019*index
        knots = [c-X*x*.011-Z*z*.011 for x, z in [(0, 0), (1, 0), (1, 1), (1, 2), (0, 2), (0, 1)]]
        for code in nums[int(digit)]:
            a, b = strokes[int(code)]
            k.sweep([knots[a], knots[b]], .00155, TAR, 4, 1)


def engineer() -> None:
    vest = Part("Winch coat - buffalo leather", "Spine")
    panels = vest.loft([(.73, .17, .144), (.75, .182, .145), (.844, .194, .144),
                        (.929, .204, .15), (.953, .181, .137), (.98, .132, .12)], WALNUT, 28, 2)
    vest.rim(panels[1], .005, TAN)
    for s in [-1, 1]:
        plaque(vest, (.087*s, -.139, .805), (.107, .025, .102), TAN)
        plaque(vest, (.087*s, -.154, .838), (.108, .016, .036), SHOE)
        button(vest, (.087*s, -.167, .828), -Y, .01)
        vest.sweep([(.146*s, .129, .746), (.139*s, .14, .909), (.134*s, -.004, .995),
                    (.127*s, -.141, .913), (.106*s, -.154, .855)],
                   [(.019, .012)]*5, PIPING, 8, 4, X)
    dial = V((.076, -.17, .924))
    vest.disk(dial, -Y, .051, .027, COPPER, 18)
    vest.disk(dial-Y*.015, -Y, .045, .01, BONE, 20)
    for j in range(9):
        ang = j*pi/6-2*pi/3
        d = X*sin(ang)+Z*cos(ang)
        vest.sweep([dial+d*.032-Y*.021, dial+d*.041-Y*.021], .0019, TAR, 4, 1)
    vest.sweep([dial-Y*.023, dial-Y*.023+V((-.016, 0, .03))], [.004, .001], RED, 7, 1)
    bag = Part("Bag - flood rule and dated levels", "Bag")
    plaque(bag, (0, .197, .741), (.351, .135, .289), TAR)
    for sign in (-1, 1):
        plaque(bag, (sign*.136, .26, .756), (.046, .034, .292), TAN)
        buckle(bag, (sign*.136, .285, .796), .025, .022)
    plaque(bag, (0, .272, .748), (.195, .032, .119), SEA)
    seal(bag, (-.054, .297, .751), .052, 1)
    plaque(bag, (.06, .302, .749), (.094, .024, .429), OAK)
    plaque(bag, (.06, .317, .749), (.083, .008, .423), GOLD)
    for j in range(25):
        v = V((.021, .322, .557+.016*j))
        bag.sweep([v, v+X*(.032 if j%2 == 0 else .016)], .0016, BLACK, 5, 1)
    for year, z in [(12, .63), (17, .716), (23, .83), (34, .917)]:
        anchor = V((.095, .324, z))
        _year(bag, anchor, year)
        bag.disk(anchor-X*.069-Z*.008, Y, .006, .006, RED, 6)
    for s in [-1, 1]:
        plaque(bag, (.061, .304, .752+.208*s), (.105, .041, .023), PATINA)
    for j in range(2):
        x = -.185+j*.055
        bag.sweep([(x, .201, .58), (x, .204, .908)], .013, OAK, 9, 1)
        bag.sweep([(x-.023, .204, .928), (x, .204, .921), (x+.024, .204, .917)],
                  [.022, .027, .012], SALT, 8, 2)
        bag.disk((x, .195, .68), Z, .021, .098, TAN)


def _patch(k: Part, pos: V, w: float, h: float, tone: str) -> None:
    plaque(k, pos, (w, .014, h), tone)
    ring = ellipse(V(pos)-Y*.009, (w*.47, h*.47), 20, X, Z, .45)
    k.stitch(ring+[ring[0]], SAIL, .017, .0017, .63)
    for j in range(3):
        p = V(pos)+V((.014*j-.013, -.01, .009-.008*j))
        k.sweep([p+V((-.007, 0, -.008)), p+V((.007, 0, .008))], .002, BONE, 4, 1)


def _address(k: Part, pos: V, sign: int, color: str) -> None:
    plaque(k, pos, (.078, .019, .114), color)
    n = sign*Y
    c = pos+.011*n
    k.rim(ellipse(c, (.034, .052), 16, X, Z, .36), .002, GOLD)
    for x in [-.026, .026]:
        k.disk(c+X*x+Z*.041, n, .005, .005, LIGHT, 7)
    across = X*(-sign)
    k.sweep([c-across*.026, c+across*.025+Z*.009], .003, BONE, 6, 1)
    k.sweep([c+Z*.031, c-Z*.019, c+across*.016-Z*.031, c+across*.024-Z*.022], .0032, BONE, 6, 3)


def apprentice() -> None:
    apron = Part("Work smock - pockets and hand repairs", "Spine")
    panels = apron.loft([(.664, .186, .143), (.683, .187, .144), (.775, .177, .135),
                         (.887, .198, .154)], LEAF, 34, 2)
    apron.rim(panels[-1], .006, SAIL)
    for s in [-1, 1]:
        apron.sweep([(.101*s, .134, .796), (.119*s, .099, .96), (.12*s, .003, .99),
                     (.112*s, -.125, .933), (.084*s, -.154, .868)],
                    [(.021, .008)]*5, LEAF, 9, 3, X)
        button(apron, (.084*s, -.163, .87), -Y, .012)
    patch = Part("Smock - stitch marks", "Spine",
                 lambda p: p+Y*(.14*(1-sqrt(1-(p.x/.187)**2))-.154*(p.z-.789)))
    _patch(patch, V((-.059, -.143, .79)), .104, .077, CLAY)
    plaque(apron, (.074, -.129, .783), (.09, .056, .116), SHOE)
    _address(apron, V((.074, -.161, .787)), -1, SEA)
    for s, side in [(-1, "L"), (1, "R")]:
        hem = Part("Patchwork - split skirt "+side, "Coat"+side,
                   lambda p: p+Y*(.139*(1-sqrt(1-(p.x/.221)**2))+.22*(p.z-.538)))
        _patch(hem, V((s*.099, -.155, .538)), .107, .081, TEAL if s > 0 else LEAF)
    bag = Part("Bag - address book and old plaques", "Bag")
    plaque(bag, (0, .197, .765), (.324, .133, .316), TAN)
    plaque(bag, (0, .268, .77), (.338, .026, .408), ROSE)
    for j in range(3):
        plaque(bag, (0, .284+j*.006, .752+j*.007), (.302, .006, .344), SAIL if j < 2 else BONE)
    plaque(bag, (0, .308, .931), (.149, .032, .053), GOLD)
    plaque(bag, (0, .326, .934), (.098, .013, .029), PATINA)
    for i in [-1, 1]:
        bag.disk((.056*i, .327, .926), Y, .009, .007, COPPER)
    for j in range(5):
        p = V((.094, .302, .873-.024*j))
        bag.sweep([p, p-X*(.184-.047*cos(j))], .0023, OAK, 5, 1)
    for j, tone in enumerate((SEA, RED, LEAF)):
        _address(bag, V((.094*(j-1), .311, .682)), 1, tone)
    bag.sweep([(-.172, .237, .638), (-.169, .237, .945)], .009, SUN, 8, 1)
    bag.sweep([(-.169, .237, .945), (-.169, .237, .989)], [.009, .001], BONE, 7, 1)
    for j in range(3):
        bag.disk((-.179, .182, .693+j*.057), Z, .035, .053, [CLAY, SAIL, LEAF][j], 11)


def _gauntlets() -> None:
    # Keep the sculpted closed glove but flatten the digit subtrees onto the NPC's wrist.
    atelier.PARTS[:] = [k for k in atelier.PARTS if not k.name.startswith("Fingers -")]
    shared = set(atelier.PIVOTS)
    dress.gloves()
    for k in atelier.PARTS:
        if k.bone in shared:
            continue
        side = k.bone[-2] if k.bone[-1].isdigit() else k.bone[-1]
        k.bone = "Hand"+side
    for key in reversed(list(atelier.PIVOTS)):
        if key not in shared:
            ob, _ = atelier.PIVOTS.pop(key)
            bpy.data.objects.remove(ob, do_unlink=True)


def sentry() -> None:
    _gauntlets()
    breast = Part("Ceremonial watch - cuirass", "Spine")
    rows = breast.loft([(.728, .181, .138), (.761, .186, .151), (.83, .206, .178),
                        (.906, .22, .174), (.956, .19, .152), (.987, .142, .129)],
                       BLUE, 30, 2)
    for k in (1, 2, 8):
        breast.rim(rows[k], .005, PATINA if k == 2 else GOLD)
    seal(Part("Portrait medallion - seven lights", "Spine"), (0, -.179, .864), .083)
    for s, side in [(-1, "L"), (1, "R")]:
        shoulder = Part("Storm scale - shoulder "+side, "Arm"+side)
        for j in range(3):
            h = .814+j*.041
            x = (.238-.01*j)*s
            scales = shoulder.loft([(h, .091, .094, x), (h+.016, .096, .097, x),
                                    (h+.078, .068, .081, x-.019*s), (h+.094, .037, .045, x-.035*s)],
                                   [DEPTH, PATINA, BLUE][j], 16, 2,
                                   warp=lambda p, a: p-Z*.014*s*cos(a))
            shoulder.rim(scales[1], .0041, LIGHT)
        shoulder.disk((.296*s, -.023, .938), X*s, .025, .014, GOLD)
        cuff = Part("Hammered copper arm guard "+side, "Elbow"+side)
        for j in range(2):
            z = .597+j*.065
            band = cuff.loft([(z, .069, .069, .233*s, -.07+.038*j),
                              (z+.048, .081, .081, .233*s, -.057+.038*j),
                              (z+.071, .077, .077, .233*s, -.046+.038*j)],
                             PATINA if j else BLUE, 16, 2)
            cuff.rim(band[1], .004, GOLD)
        shin = Part("Watch greaves "+side, "Knee"+side)
        shin.oval((.112*s, -.079, .274), (.068, .038, .087), BLUE, 13, 7, power=.744)
        shin.rim(ellipse((.112*s, -.105, .274), (.055, .07), 16, X, Z), .005, GOLD)
        shin.disk((.112*s, -.118, .275), -Y, .026, .007, PATINA, 7)
    back = Part("Bag - tower patrol shield", "Bag")
    plaque(back, (0, .189, .791), (.218, .103, .244), SHOE)
    back.disk((0, .234, .778), Y, .209, .053, DEPTH, 24)
    for r, tone in [(.199, GOLD), (.184, PATINA), (.12, COPPER)]:
        back.rim(ellipse((0, .258, .778), (r, r), 28, X, Z), .008, tone, 6)
    for j in range(12):
        a = j*tau/12
        back.disk((.161*cos(a), .263, .778+.161*sin(a)), Y, .009, .008, GOLD, 7)
    seal(back, (0, .267, .778), .103, 1)
