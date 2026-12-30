"""Garments fitted to the hinged coat, arm and bag pivots of the common character rig."""
from __future__ import annotations

from math import cos, exp, pi, sin, tau

import atelier
import tailoring
from atelier import Part, V, X, Y, Z, clamp, ellipse
from portrait import GOLD, LIGHT
from tailoring import SHOE, TAN, THREAD, buckle, button

from craft import BLACK, BONE, CLAY, COPPER, MINT, OAK, OIL, PATINA, RED, ROSE
from craft import SAIL, SALT, SEA, TAR, plaque, seal
from residents import DENIM, INDIGO, IRIS, IVORY, SAGE, wheat

tailoring.ROLES.update({
    "Galley": "287081 379792 20495E C13127 6D2922 EE9D55 352B3A".split(),
    "Smith": "383339 8D623D 39293B 753A27 3D2433 C9823A 2B2933".split(),
    "Runner": "F6DCA0 8E4A2E 4A272D 188888 144E5D FCD565 4B3439".split(),
    "Ferrant": "392F61 85696E 291F41 C7673A 722950 F6C960 313551".split(),
    "Scribe": "364737 73816B 45242B 81434F 552338 B89246 2E2930".split(),
})


def _bib(tone: str, trim: str, bottom: float, thick: bool = False) -> Part:
    atelier.PARTS[:] = [part for part in atelier.PARTS if not part.name.startswith("Waist - hand")]
    vest = Part("Work bib - riveted neck straps", "Spine")
    rows = vest.loft([(.658, .19, .148), (.688, .191, .15), (.734, .182, .142),
                      (.83, .194, .145), (.91, .199, .147)], tone, 36, 4, power=.848)
    for j in (1, 16):
        vest.rim(rows[j], .0052, trim, 6)
    for sign, side in [(-1, "L"), (1, "R")]:
        vest.sweep([(.111*sign, .119, .834), (.126*sign, .088, .955), (.118*sign, -.019, .983),
                    (.093*sign, -.122, .943), (.087*sign, -.151, .892)],
                   [(.022, .011)]*5, trim, 9, 4, X)
        button(vest, (.087*sign, -.161, .89), -Y, .012)
        drape = Part("Hinged apron panel "+side, "Coat"+side)
        pleats = []
        for j, z in enumerate([bottom, bottom+.014, bottom+.037, .56, .632, .687]):
            edge = .155-.041*j/5
            row = []
            for i in range(14):
                u = i/13
                x = (edge*u-.002)*sign
                y = -.205+.061*clamp((z-.491)/.196)+.029*u*u+(.002 if sign > 0 else 0)
                y += (.003 if thick else .005)*cos(9*u+j*.196)
                row.append(V((x, y, z+.006*sin(4*u))))
            pleats.append(row if sign > 0 else row[::-1])
        drape.skin(pleats, tone, closed=False, cap=False)
        inside = [[p+Y*.007 for p in row] for row in pleats]
        drape.skin(inside[::-1], trim, closed=False, cap=False)
        for arr, index in [(pleats, 0), (inside, -1)]:
            drape.sweep(arr[index], .006, trim, 5, 1, Z)
        for edge in [0, -1]:
            drape.sweep([r[edge] for r in pleats], .004, trim, 6, 2, Y)
        drape.stitch(pleats[2], THREAD, .015, .0016)
    return vest


def _spoon(k: Part, p: V, sign: int, tone: str) -> None:
    d = V((sign*.027, 0, .226))
    k.sweep([p, p+d*.164, p+d], [.012, .009, .011], tone, 9, 2)
    k.oval(p+d+Z*.028, (.033, .015, .047), tone, 11, 8)
    k.oval(p+d+Z*.029+Y*.006, (.024, .011, .038), ROSE if tone == OAK else BLACK, 11, 7)


def galley() -> None:
    apron = _bib(IVORY, DENIM, .447)
    apron.sweep([(-.155, -.107, .671), (0, -.169, .669), (.155, -.107, .671)],
                [(.018, .009)]*3, DENIM, 9, 6, Z)
    pocket = V((0, -.15, .761))
    plaque(apron, pocket, (.202, .029, .093), DENIM)
    apron.sweep([pocket-X*.101+Z*.039-Y*.013, pocket+X*.101+Z*.039-Y*.013], .005, BONE, 7, 1)
    for j in range(3):
        p = pocket+X*(j-1)*.031-Y*.019-Z*.015
        wheat(apron, p, .047, .381*(j-1))
    for sign in (-1, 1):
        button(apron, pocket+X*.085*sign-Y*.017+Z*.023, -Y, .008, COPPER, False)
    bag = Part("Bag - spoon sleeve and bundled towel", "Bag")
    plaque(bag, (.011, .155, .745), (.287, .078, .205), SHOE)
    for s in (-1, 1):
        _spoon(bag, V((-.069+.042*s, .201, .66)), s, OAK if s > 0 else SALT)
    plaque(bag, (-.069, .206, .719), (.171, .035, .151), TAN)
    plaque(bag, (-.069, .225, .779), (.174, .017, .031), RED)
    for i in range(4):
        p = V((.038+.032*i, .21, .588+.016*sin(i)))
        bag.sweep([p, p+Z*.193+Y*.009, p+Z*.22-Y*.011, p+Z*.191-Y*.042],
                  [(.026, .008)]*4, SAIL if i%2 else IVORY, 9, 4, X)
        bag.sweep([p-X*.019+Y*.011+Z*.026, p+X*.019+Y*.011+Z*.026], .004, RED, 6, 1)


def smith() -> None:
    leather = "Leather_Oiled_563131"
    iron = "Metal_BlackIron_434358"
    apron = _bib(leather, TAN, .411, True)
    for piece in atelier.PARTS:
        if piece.name.startswith(("Scarf -", "Wool - wrapped")):
            piece.slots = {key.replace("Fabric_", "Leather_"): idx for key, idx in piece.slots.items()}
    for i, (x, y, z) in enumerate(apron.verts):
        if y > -.1:
            continue
        fade = exp(-((x+.038)/.072)**2-((z-.801-.013*sin(107*x))/.049)**2)
        apron.colors[i] = (1-.78*fade, 1-.51*fade, 1-.29*fade)
    for j in range(4):
        p = V((-.073+.024*j, -.145+.002*cos(j), .808+.018*sin(j)))
        apron.sweep([p-X*.007, p-Y*.002+Z*.008, p+X*.009+Z*.013],
                     [.0006, .0015, .001], "Leather_Scorched_39242B", 5, 2)
    plaque(apron, (0, -.152, .704), (.25, .027, .059), TAR)
    buckle(apron, (0, -.175, .708), .041, .026, COPPER)
    for s, side in [(-1, "L"), (1, "R")]:
        cuff = Part("Sleeve - forge hide "+side, "Elbow"+side)
        rows = cuff.loft([(.579, .065, .07, s*.234, -.072), (.607, .081, .08, s*.235, -.065),
                          (.662, .078, .078, s*.238, -.044), (.729, .075, .078, s*.236, -.01),
                          (.746, .071, .073, s*.235, -.008)], leather, 16, 2, power=.807)
        for i in (1, 6):
            cuff.rim(rows[i], .006, COPPER, 6)
        if s < 0:
            for j in range(3):
                p = V((-.236, -.147+.019*j, .621+.047*j))
                cuff.oval(p, (.078, .028, .047), iron, 13, 7, power=.573)
                for x in [-.051, .051]:
                    cuff.disk(p+X*x-Y*.023, -Y, .007, .009, COPPER, 9)
            cuff = Part("Sleeve - hammer scale", "ArmL")
            for h in [.81, .866, .921]:
                c = V((-.22, 0, h))
                cuff.oval(c, (.088, .102, .055), iron, 15, 7, power=.73)
                cuff.rim(ellipse(c-Z*.012, (.089, .104), 18), .006, COPPER, 6)
            cuff.disk((-.311, 0, .91), -X, .042, .015, COPPER, 13)
    bag = Part("Bag - shoeing hammer and tongs", "Bag")
    plaque(bag, (0, .163, .761), (.318, .104, .251), TAR)
    bag.sweep([(-.127, .231, .562), (-.077, .223, .923)], .015, OAK, 9, 1)
    plaque(bag, (-.077, .219, .92), (.149, .077, .062), iron)
    for s in [-1, 1]:
        bag.sweep([(.076+.047*s, .225, .576), (.076, .225, .791),
                   (.076+.031*s, .225, .854), (.076+.019*s, .225, .92)], .011, SALT, 9, 2)
    bag.disk((.076, .238, .791), Y, .022, .014, COPPER)
    plaque(bag, (0, .246, .702), (.338, .033, .064), TAN)
    for x in [-.142, 0, .142]:
        bag.disk((x, .266, .705), Y, .012, .01, COPPER, 11)


def runner() -> None:
    vest = Part("Ordered meals - short vest", "Spine")
    rows = vest.loft([(.721, .176, .139), (.738, .18, .139), (.865, .197, .149),
                      (.934, .192, .146), (.97, .147, .118)], "Fabric_Madder_AF422B", 28, 2)
    vest.rim(rows[1], .006, LIGHT)
    for sign, side in [(-1, "L"), (1, "R")]:
        vest.sweep([(.116*sign, -.104, .96), (.065*sign, -.144, .903), (0, -.156, .835)],
                   [(.022, .009), (.019, .01), (.012, .008)], SAIL, 8, 3, X)
        sleeve = Part("Sleeve - seven name stitches "+side, "Arm"+side)
        bands = sleeve.loft([(.771, .068, .069, .233*sign), (.785, .071, .075, .229*sign),
                             (.837, .078, .077, .213*sign), (.848, .074, .077, .207*sign)], SEA, 15, 2)
        for row in [bands[1], bands[4]]:
            sleeve.rim(row, .004, GOLD, 6)
        for i in range(7):
            a = -1.806+.281*i
            p = V(((.221+.079*cos(a))*sign, .079*sin(a), .81))
            d = V((-.003*sign, .004, .012))
            sleeve.sweep([p-d, p+d], .0027, BONE, 6, 1)
    for j in range(3):
        button(vest, (0, -.155, .755+j*.032), -Y, .01)
    bag = Part("Bag - slate tab and folded tickets", "Bag")
    plaque(bag, (0, .156, .734), (.204, .056, .187), TAN)
    for j in range(3):
        plaque(bag, (-.042+.038*j, .186+.005*j, .799-.019*j), (.089, .007, .139), IVORY if j%2 else SAIL)
    plaque(bag, (0, .194, .689), (.213, .039, .112), SHOE)
    seal(bag, (0, .216, .689), .044, 1)


def _compass(k: Part, p: V) -> None:
    for r, dy, tone in [(.074, 0, COPPER), (.065, .012, LIGHT), (.06, .017, SEA)]:
        k.disk(p-Y*dy, -Y, r, .019, tone, 18)
    for i in range(12):
        a = tau*i/12
        d = X*cos(a)+Z*sin(a)
        k.sweep([p-Y*.027+d*.044, p-Y*.027+d*.057], .002, BONE, 5, 1)
    for s in [-1, 1]:
        d = V((.022*s, 0, .038*s))
        q = p-Y*.03
        k.sweep([q, q+d*.285, q+d], [.009, .012, .001], CLAY if s > 0 else MINT, 6, 1, X)
    k.disk(p-Y*.036, -Y, .009, .01, GOLD, 10)


def ferrant() -> None:
    vest = Part("Wayfinder - silk and brass", "Spine")
    rows = vest.loft([(.768, .182, .15), (.786, .191, .155), (.87, .217, .163),
                      (.947, .2, .156), (.985, .134, .125)], IRIS, 30, 2)
    vest.rim(rows[1], .006, LIGHT, 7)
    for sign, side in [(-1, "L"), (1, "R")]:
        vest.sweep([(.131*sign, .136, .797), (.147*sign, .077, .965), (.111*sign, -.065, .98),
                    (.095*sign, -.151, .898), (.056*sign, -.167, .791)],
                   [(.022, .01)]*5, TAN, 10, 3)
        buckle(vest, (.086*sign, -.166, .851), .025, .024)
        ring = Part("Hand - signet "+side, "Hand"+side)
        p = V((.244*sign, -.085, .503))
        ring.rim(ellipse(p, (.021, .017), 14), .004, GOLD, 6)
        ring.disk(p+X*.021*sign, X*sign, .012, .008, MINT if sign < 0 else RED, 7)
    _compass(vest, V((0, -.171, .817)))
    bag = Part("Bag - cabinet of borrowed things", "Bag")
    plaque(bag, (0, .243, .757), (.389, .207, .411), ROSE)
    for j in range(3):
        for i in range(3):
            c = V(((i-1)*.12, .348, .755+(j-1)*.121))
            if i == 1 and j == 1:
                plaque(bag, c, (.11, .032, .109), OIL)
                for sign in [-1, 1]:
                    bag.oval(c+X*.025*sign+Y*.019, (.022, .004, .037), INDIGO, 10, 6,
                             (0, sign*.38, 0))
                bag.disk(c+Y*.029, Y, .011, .014, GOLD)
                continue
            plaque(bag, c, (.111, .025, .106), [OAK, SEA, TAN, PATINA][(i+j*3)%4])
            bag.disk(c+Y*.015, Y, .018, .015, GOLD, 10)
            bag.rim(ellipse(c+Y*.028-Z*.019, (.019, .024), 14, X, Z), .0032, COPPER)
    for sign in [-1, 1]:
        plaque(bag, (sign*.18, .248, .756), (.041, .238, .43), SHOE)
        bag.sweep([(.18*sign, .349, .534), (.18*sign, .349, .975)], .009, GOLD, 8, 1)
        for height in [.59, .915]:
            p = V((sign*.202, .249, height))
            plaque(bag, p, (.009, .199, .027), TAN)
            for side in [-1, 1]:
                bag.disk(p+Y*.082*side, X*sign, .009, .013, GOLD, 8)
        p = V((sign*.204, .246, .768))
        bag.disk(p, X*sign, .069, .017, COPPER)
        bag.disk(p+X*.008*sign, X*sign, .058, .012, INDIGO)
        bag.disk(p+X*.014*sign, X*sign, .043, .01, SAIL)
        bag.disk(p+X*.021*sign+Y*.011+Z*.007, X*sign, .036, .006, INDIGO)
    bag.disk((0, .259, .99), X, .068, .349, SAIL, 14)
    for x in [-.139, .139]:
        bag.disk((x, .259, .99), X, .072, .036, SHOE, 12)


def scribe() -> None:
    for part in atelier.PARTS:
        if part.name.startswith("Coat - split"):
            def hem(x: float, y: float, z: float) -> tuple[float, float, float]:
                height = z
                if .034 < abs(x) < .062:
                    for seam in [.517, .601]:
                        if abs(z-seam) < .014:
                            height = seam
                return x*1.045, y*1.063, z-.14*clamp((.634-height)/.17)
            part.verts = [hem(*v) for v in part.verts]
    vest = Part("Library - cypress collar", "Spine")
    for sign in [-1, 1]:
        vest.sweep([(.114*sign, .173, .768), (.128*sign, .141, .922), (.131*sign, .023, .974),
                    (.105*sign, -.083, .957)], [(.018, .009)]*4, SHOE, 9, 4, X)
        paths = [(.117*sign, -.096, .986), (.134*sign, -.122, .919),
                 (.067*sign, -.133, .847), (.019*sign, -.132, .773)]
        vest.sweep(paths, [(.027, .014), (.042, .012), (.031, .012), (.016, .008)], SAGE, 10, 3)
        vest.sweep([V(p)-Y*.012 for p in paths], .004, GOLD, 6)
    seal(vest, (0, -.149, .917), .051)
    p = V((-.098, -.163, .777))
    plaque(vest, p, (.081, .031, .104), SHOE)
    vest.disk(p+Z*.063, Z, .027, .014, GOLD)
    vest.sweep([p+Z*.067, p+Z*.091, p+Z*.133], [.02, .012, .027], ROSE, 10, 3)
    vest.disk(p-Y*.02, -Y, .024, .013, RED, 7)
    bag = Part("Bag - archive case and pen", "Bag")
    for j in range(2):
        plaque(bag, (0, .162+.074*j, .75), (.329, .079, .336), SHOE if j else SAGE)
        plaque(bag, (0, .162+.074*j, .75), (.297, .085, .304), IVORY)
    plaque(bag, (0, .287, .75), (.327, .024, .321), SAGE)
    bag.rim(ellipse((0, .302, .749), (.146, .143), 27, X, Z, .213), .0045, GOLD)
    seal(bag, (0, .302, .749), .079, 1)
    start = V((-.057, .315, .643))
    bag.sweep([start, start+V((-.146, 0, .402))], [.005, .003], LIGHT, 6)
    for j in range(10):
        p = start+V((-.069-.007*j, 0, .194+.019*j))
        for s in [-1, 1]:
            d = V((.042*s-.013, 0, .051+.017*s))*sin(pi*(j+1)/11)**.62
            bag.sweep([p, p+d*.5, p+d], [.005, .011, .001], IVORY if s < 0 else SAIL, 6, 3, X)
    plaque(bag, (-.096, .318, .726), (.061, .034, .041), TAN)
