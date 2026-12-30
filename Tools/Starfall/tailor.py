"""The star chart, last oath and storm rose collections."""

from __future__ import annotations

from math import cos, pi, sin, tau

from anatomy import SKIN
from tailor_cut import V, X, Y, Z, bind, cut, disk, dye, rim, surface


class Wardrobe:
    """One locked dye lot for a single skin. Example: Wardrobe('Evelyn', True)."""

    def __init__(self, hero: str, premium: bool) -> None:
        if hero not in {"Evelyn", "Kael", "Lyssia"} or (hero == "Lyssia" and premium):
            raise ValueError(f"No pattern for {hero} premium={premium}")
        self.skin = dye(hero+"Gusset",SKIN[hero],.61)
        self.knight = hero == "Kael"
        self.astral = hero == "Lyssia"
        self.rose = hero == "Evelyn" and premium
        self.ash = self.knight and premium
        self.tide = hero == "Evelyn" and not premium
        self.dark = dye("Welt", "171829", .63)
        self.leather = dye("Cordovan", "493032", .49) if self.knight else dye("Sealskin", "282639", .43)
        self.lining = dye("SilkInk", "17132B", .41)
        self.trim = dye("Ivory", "FBE5C0", .39, .26)
        self.gold = dye("ChasedGold", "EDB65D", .32, .63)
        self.gilt = self.gold
        self.steel = dye("BlueSteel", "405269", .38, .59)
        self.rivet = dye("Pin", "D79B52", .35, .67)
        if self.knight:
            self.cloth = dye("Flame", "B6331D", .52) if self.ash else dye("Oath", "932237", .7)
            self.edge = dye("Scarlet", "D4452D", .47) if self.ash else dye("Pennon", "C93932", .63)
            self.plate = dye("Obsidian", "252636", .29, .55) if self.ash else dye("Gunmetal", "52677B", .38, .64)
            self.high = dye("Basalt", "4C4351", .27, .46) if self.ash else dye("Sword", "95AFBF", .31, .64)
            self.spark = dye("Magma", "FF6521", .31, .12, 1.6) if self.ash else dye("Vow", "FF9556", .33, .3, .54)
        elif self.rose:
            self.cloth = dye("Cardinal", "8A163C", .44)
            self.edge = dye("Rosette", "D63656", .39)
            self.plate = dye("Jet", "29213B", .38, .31)
            self.high = dye("Mulberry", "591935", .28, .21)
            self.spark = dye("Ruby", "FF4C66", .24, .13, .48)
        elif self.astral:
            self.cloth = dye("Midnight", "382267", .46)
            self.edge = dye("Iris", "9763D9", .35)
            self.plate = dye("Nebula", "302247", .33, .34)
            self.high = dye("Cobalt", "3451A4", .32, .25)
            self.spark = dye("Starlight", "8BEBFF", .24, .1, .78)
        else:
            self.cloth = dye("Indigo", "16426B", .52)
            self.edge = dye("Lagoon", "0A9DA7", .42)
            self.plate = dye("Lamellar", "2D6176", .37, .49)
            self.high = dye("Sea", "78ACBC", .31, .56)
            self.spark = dye("Opal", "47F2D6", .24, .1, .47)
            self.gilt = dye("Argent", "D4EBF2", .31, .66)


def _compass(w: Wardrobe, p: V, normal: V, r: float, part: str, detailed: bool = True) -> None:
    normal.normalize()
    north = (Z - normal*normal.z).normalized()
    east = north.cross(normal)
    disk("Case", w.gold, part, p, normal, r, r*.36, 20)
    disk("Chart", w.dark, part, p+normal*r*.18, normal, r*.87, r*.07, 20)
    for j in range(8 if detailed else 4):
        theta = j*pi/(4 if detailed else 2)
        axis = north*cos(theta) + east*sin(theta)
        side = east*cos(theta) - north*sin(theta)
        c = p+normal*r*.23
        length = .54 if detailed and j%2 else .87
        bind("Wind rose", w.trim if j else w.spark, part,
             [c, c+axis*r*.26, c+axis*r*length], [(r*.09,1), (r*.135,r*.074), (.4,.4)],
             4, axis=side)
    disk("Pivot", w.rivet, part, p+normal*r*.32, normal, r*.126, r*.18, 8)
    if detailed:
        loop = [p+r*(north*(1.10+.22*cos(j*pi/6)) + east*.22*sin(j*pi/6)) for j in range(12)]
        rim("Bail", w.gold, part, loop, 2.4)
        for j in range(16):
            a = j*pi/8
            disk("Index", w.rivet, part, p+r*(.19*normal+.932*(north*cos(a)+east*sin(a))),
                 normal, 1.3, 1.5, 5)


def _flower(w: Wardrobe, p: V, part: str, radius: float) -> None:
    for ring, dye_lot in enumerate((w.cloth, w.edge, w.high)):
        r = radius*(1-ring*.28)
        for j in range(5-ring):
            a = j*tau/(5-ring)+ring*2.
            axis = X*cos(a)+Z*sin(a)
            side = X*sin(a)-Z*cos(a)
            c = p-ring*radius*.22*Y
            rows = []
            for t in (.075,.42,.84,1):
                row = []
                for i in range(-2,3):
                    k = i*.5
                    row.append(c+r*((.08+t*(1-.26*k*k))*axis +
                        (k*t*.75+.32*t*t)*side - (.6*t-.25*t**3+.28*k*k*t)*Y))
                rows.append(row)
            surface("Silk petal", dye_lot, part, rows, hem=1)
    disk("Dewdrop", w.spark, part, p-radius*.79*Y, -Y, radius*.16, radius*.2, 7, True)


def _star(w: Wardrobe, p: V, part: str, r: float, back: bool = False) -> None:
    side = Y if back else -Y
    for j in range(4):
        a = j*pi/2
        axis, across = Z*cos(a)+X*sin(a), Z*sin(a)-X*cos(a)
        bind("Pole star", w.gilt, part, [p, p+r*.27*axis, p+r*(1 if j%2 else 1.56)*axis],
             [(r*.12,2), (r*.18,4), (.45,.45)], 4, axis=across)
    disk("Cabochon", w.spark, part, p+side*3, side, .23*r, .23*r, 7, True)


def _glove(w: Wardrobe, s: int, side: str) -> None:
    hand = "Hand"+side
    arm = "arm"+side
    center = V((s*(384 if w.knight else 349), -76, 787))
    def local(x, y, z):
        return center+V((s*x, y, z))
    k = 1.1 if w.knight else 1
    rows = [(z+787, k*dx, k*dy, center.x+s*x, y-76) for z,dx,dy,x,y in (
        (-28, 7, 32, 23, 0), (-19, 12, 43, 26, 0), (-6, 14, 45, 29, 0), (14, 16, 44, 26, 2),
        (32, 21, 43, 16, 4), (48, 26, 39, 4, 9), (64, 29, 35, -6, 18),
        (81, 31, 36, -9, 24), (98, 30, 32, -12, 27))]
    cut("Glove palm", w.dark, arm, rows, 14, power=.78)
    scale = [(z+787, dx, k*dy, center.x+s*x, y-76) for z,dx,dy,x,y in (
        (-15, 4, 29, 39, 0), (-5, 7, 44, 41, 0), (10, 8, 45, 41, 3),
        (39, 6, 38, 33, 7), (55, 2, 19, 28, 16))]
    cut("Dorsal guard", w.plate, hand, scale, 10)
    disk("Hand seal", w.gilt, hand, local(47, 3, 16), s*X, 13, 4, 8)
    disk("Hand seal inset", w.spark, hand, local(49, 3, 16), s*X, 7, 5, 6, True)
    for i in range(4):
        finger, tip = f"Finger{side}{i}", f"Tip{side}{i}"
        y = (i-1.5)*21
        little = int(i == 3)
        path = [local(x, y, z) for x,z in ((30,-8),(28,-20),(20,-27),(6,-31),(-6,-31),(-18,-25),(-22,-21))]
        widths = [r-little for r in (10,12,11,10,10,10,7)]
        bind("Finger base", w.dark, finger, path, widths, 8, axis=Y)
        bind("Finger cap", w.dark, tip,
             [local(x, y, z) for x,z in ((-12,-28),(-18,-25),(-25,-16),(-28,-5),(-28,5-little*3),(-26,9-little*4))],
             [9,10,10,9,8,4], 8, axis=Y)
        bind("Finger spline", w.high if w.knight else w.leather, finger,
             [local(x,y,z) for x,z in ((37,-11),(35,-26),(21,-36),(3,-40),(-6,-39))],
             [(7,2),(9,4),(9,3),(8,3),(5,1)], 6, axis=Y)
        disk("Knuckle", w.rivet, finger, local(37,y,-25), s*X-Z, 3, 2, 6)
    thumb = "Thumb"+side
    bind("Thenar", w.dark, thumb,
         [local(x,y,z) for x,y,z in ((16,-19,40),(9,-34,32),(-6,-40,29),(-25,-37,24),
                                      (-35,-23,14),(-35,-12,10),(-34,-8,9))],
         [14,16,15,13,12,9,5], 9)
    bind("Thumb welt", w.plate, thumb, [local(5,-49,37),local(-13,-51,31),local(-29,-45,24)],
         [2.5,4,2], 5)


def _sleeves(w: Wardrobe, s: int, side: str) -> None:
    k = 1.26 if w.knight else 1.
    arm = "arm"+side
    def sleeve(z, x, y, r):
        return z, r*k, (r+2)*k, s*(x+35*w.knight), y
    rows = [sleeve(*data) for data in ((840,344,-59,30),(858,341,-53,34),(903,331,-41,37),
        (988,312,-18,46),(1047,299,-2,50),(1093,289,10,43),(1115,283,12,44),
        (1148,272,11,44),(1202,253,8,50),(1243,237,8,46),(1268,230,8,46))]
    if w.tide:
        rows.pop()
    elif w.knight:
        rows += [sleeve(1320,211,4,61),sleeve(1386,188,1,63),sleeve(1435,183,1,46)]
    else:
        rows.append(sleeve(1282,226,8,45))
    tube = cut("Sleeve", w.dark if w.knight else w.plate if w.tide else w.lining, arm, rows, 16)
    if not w.knight:
        # Between the armhole and the shaped deltoid the torso mask can expose the back of a polygon.
        # This concealed underarm volume follows the same skin weighting as the deltoid.
        cut("Deltoid lining",w.skin,"skin",[(z,xr,yr,s*x,y) for z,xr,yr,x,y in (
            (1263,22,23,233,9), (1290,34,35,223,9), (1313,36,36,210,10),
            (1343,42,39,202,11), (1376,43,41,193,11), (1401,35,36,189,11),
            (1423,25,27,184,10))],16)
        rim("Sleeve binding", w.gilt, arm, tube[-1], 4)
        rim("Sleeve lining", w.edge, arm, [p-Z*9+X*s*3 for p in tube[-1]], 3)
        disk("Sleeve stud", w.gilt, arm, tube[-1][0]-Y*2, -Y, 10, 7, 8)
        disk("Sleeve gem", w.spark, arm, tube[-1][0]-Y*6, -Y, 5, 4, 6, True)
    if w.astral:
        _bell_sleeve(w,s,side)
        return
    for z, x, y, r in ((875,337,-49,42),(1054,297,0,54)):
        cuff = cut("Cuff", w.leather, arm, [sleeve(z+dz,x-dz*.21,y+dz*.22,r+dr)
            for dz,dr in ((-12,-6),(-9,0),(8,1),(12,-3))], 16)
        rim("Cuff edge", w.gilt, arm, cuff[1], 2.6)
    def gauntlet(p, a, i):
        return p + Z*(s*sin(a)*(12 if i < 2 else 28))
    rows = cut("Vambrace", w.plate if w.knight else w.cloth, arm,
        [sleeve(*row) for row in ((881,335,-48,39),(896,333,-43,44),(951,322,-29,47),
            (1025,303,-7,55),(1041,300,-4,57),(1057,296,1,53))], 16, gauntlet, power=.90)
    rim("Vambrace lip", w.gilt, arm, rows[4], 3.5)
    for j in (0, 4*s, 8):
        bind("Vambrace flute", w.high if j else w.gilt, arm, [r[j] for r in rows], [1,4,6,9,4,1], 5)
    disk("Vambrace seal", w.gilt, arm, rows[3][0], -Y, 15, 6, 6)
    disk("Vambrace stone", w.spark, arm, rows[3][0]-4*Y, -Y, 9, 6, 6, True)
    if w.knight:
        for j in range(2):
            shell = cut("Elbow fan", w.high if j else w.plate, arm, [sleeve(1090+j*32+dz,
                288-j*11-dz*.22,12,48+dr) for dz,dr in ((-25,1),(0,10),(22,3))], 14)
            rim("Elbow welt", w.steel, arm, shell[1], 3)


def _boot(w: Wardrobe, s: int, side: str) -> None:
    k = 1.16 if w.knight else 1.
    leg = "leg"+side
    def section(z,x,y,width,depth):
        return z, width*k, depth*k, s*(x+18*w.knight), y
    def shoe(p, a, i):
        # Crooked last: toe box slightly inboard, heel narrower than metatarsals.
        p.x += s*(7*p.y/190+sin(a)*6*cos(a))
        return p
    sole = cut("Layered sole", w.dark, leg, [section(z,125,y,r,d) for z,y,r,d in (
        (0,-65,46,126),(6,-65,50,131),(21,-65,51,132),(29,-65,48,130))], 20, shoe, .74)
    rim("Heel piping", w.gilt if w.knight else w.high, leg, sole[2], 2.6)
    rows = [section(*row) for row in (
        (23,125,-65,49,130),(44,125,-64,49,129),(60,125,-60,46,118),(74,125,-38,44,93),
        (87,125,-16,43,70),(107,125,0,43,52),(140,124,0,42,48),
        (177,123,0,41,49),(234,120,-2,46,53),(332,115,3,62,71),
        (384,113,4,68,75),(437,111,-4,66,72),(471,110,-16,60,68),(498,109,-22,60,67))]
    boot = cut("Storm boot", w.leather if w.knight else w.dark, leg, rows, 20, shoe, .85)
    for j in (-5, 5):
        bind("Gore", w.plate, leg, [r[j] for r in boot[4:]], 3)
    cap = cut("Sabaton", w.plate, leg, [section(z,125,y,r,d) for z,y,r,d in (
        (24,-135,48,65),(36,-136,51,65),(54,-133,50,63),(68,-118,42,53),(78,-96,30,39))],
        16, shoe, .76)
    rim("Sabaton rim", w.high, leg, cap[1], 3)
    bind("Toe point", w.gilt, leg, [r[0] for r in cap], [1,4,5,5,1])
    for z,x,y,r,d in ((132,124,0,46,55),(409,111,0,72,80),(470,110,-15,65,74)):
        strap = cut("Greave belt", w.leather, leg, [section(z+dz,x,y,r+dr,d+dr)
            for dz,dr in ((-13,-3),(-9,1),(10,1),(14,-2))], 16)
        rim("Greave lip", w.high if z == 409 else w.gilt, leg, strap[2], 2.7)
        disk("Strap pin", w.rivet, leg, strap[2][s*3], s*X-Y, 7, 5, 8)
    pattern = []
    for z,x,y,r,d in ((128,124,0,52,65),(176,123,0,51,60),(235,120,-1,56,66),
            (340,115,4,74,89),(419,111,-4,83,94),(462,110,-14,78,88)):
        row = []
        for a in range(-5,6):
            t = a*.3
            point = section(z,x,y,r,d)
            row.append(V((point[3]+point[1]*sin(t),y-point[2]*cos(t)-6*max(0.,cos(2*t)),
                          z+((z-270)/195)*(1.-abs(a)/5)*21)))
        pattern.append(row)
    surface("Greave", w.plate if w.knight else w.high if w.tide else w.cloth, leg, pattern, hem=-5)
    bind("Shin ridge", w.high if w.knight else w.gilt, leg, [r[5] for r in pattern],
         [(2,2),(6,3),(5,3),(6,3),(11,4),(2,2)], 5, axis=X)
    bind("Knee reveal", w.gilt, leg, pattern[-1], 4)
    for j in (-1,1):
        path = [pattern[k][5+j*idx] - Y*3 for k,idx in ((4,0),(4,1),(4,2),(5,3),(5,4))]
        path[0].z -= 52
        path[1].z -= 27
        path[0].y -= 3
        bind("Engraved chevron",w.gilt,leg,path,[1,4,5,5,1],6)
    crest=pattern[3][5]-Y*5
    disk("Boot medallion",w.gilt,leg,crest,-Y,14,6,8)
    disk("Boot medallion inset",w.spark,leg,crest-Y*5,-Y,9,5,6,True)
    bind("Ankle roll",w.rivet,leg,pattern[0],2.5)
    for i in (1,9):
        bind("Greave carving", w.high if w.knight else w.plate, leg,
            [r[i] for r in pattern], [1,4,6,5,7,1])
    for i in (0,10):
        bind("Greave edge",w.rivet if w.knight else w.gilt,leg,[r[i] for r in pattern],2.8)
    if w.knight:
        collar = cut("Poleyn", w.plate, leg, [section(*a) for a in (
            (470,110,-29,49,64),(499,109,-38,66,78),(535,108,-43,75,87),
            (565,107,-37,67,80),(584,106,-26,53,70))], 12,
            lambda p,a,i: p+Z*max(0,cos(a))**4*(i-2)*10, .86)
        rim("Poleyn crown", w.gilt, leg, collar[3], 4)
        bind("Poleyn ridge", w.high, leg, [r[0] for r in collar], [2,9,15,9,2])
        disk("Knee axle", w.rivet, leg, collar[2][s*3], s*X, 16, 9, 10)
        disk("Knee rivet", w.dark, leg, collar[2][s*3]+4*X*s, s*X, 7, 6, 6)
        if w.ash:
            bind("Fault", w.spark, leg, [pattern[i][j]-Y*4 for i,j in ((1,6),(2,5),(3,7),(3,6),(5,7))],
                [1,3.5,2,3.5,1])
    else:
        def flare(p,a,i):
            return p+Z*(12+i*5)*max(0.,cos(a))**2
        high = 1 if w.rose else 0
        gaiter = cut("Folded cuissard", w.plate if w.tide else w.lining, leg,
            [section(*a) for a in ((403,111,0,75,83),(461,111,-15,71,81),(488,110,-21,68,76),
              (523,108,-24,62,69),(576,106,-21,66,74),(621+high*33,103,-17,76+4*high,84+4*high),
              (645+high*35,102,-15,79+4*high,86+4*high))], 20, flare)
        rim("Boot crown", w.gilt, leg, gaiter[-1], 4)
        knee = cut("Knee binding",w.plate if w.tide else w.high,leg,[section(z,x,y,r,d) for z,x,y,r,d in (
            (451,110,-12,74,84),(466,109,-15,76,86),(484,109,-20,71,82),(492,109,-21,67,78))],18)
        rim("Knee binding edge",w.gilt,leg,knee[-2],3)
        rim("Folded lining", w.edge, leg, gaiter[-2], 4)
        bind("Cuissard point", w.high, leg, [r[0] for r in gaiter[1:]], [1,5,7,8,10,1])
        disk("Clasp", w.gilt, leg, gaiter[-2][s*4], s*X-Y*.32, 13, 5, 8)
        disk("Clasp inset", w.spark, leg, gaiter[-2][s*4]+s*X*4, s*X-Y*.32, 8, 5, 8, True)


def _leggings(w: Wardrobe, s: int, side: str) -> None:
    leg = "leg"+side
    k = 1.16 if w.knight else 1.
    rows = [(z,dx*k,dy*k,s*(x+18*w.knight),y) for z,x,y,dx,dy in (
        (418,111,-4,55,65),(468,109,-16,56,63),(508,108,-23,55,61),
        (529,108,-24,56,62),(558,107,-22,58,66),(603,105,-19,64,74),
        (658,103,-15,72,83),(735,100,-10,85,91),(787,97,-7,91,96),
        (842,94,-4,93,104),(886,92,0,93,107),(930,91,0,90,105),(966,90,0,78,92))]
    tube = cut("Riding breeches", w.dark if w.knight else w.leather if w.tide else w.lining,
               leg, rows, 20)
    bind("Breeches welt", w.high if w.tide else w.cloth, leg, [r[s*5] for r in tube[4:]], 3)
    if w.knight or (w.tide and s < 0):
        for z,r,d in ((663,76,88),(705,84,94)):
            band = cut("Sword belt", w.leather if w.knight else w.dark, leg, [
                (z+dz,(r+dr)*k,(d+dr)*k,s*(102+18*w.knight),-14)
                for dz,dr in ((-10,-3),(-8,1),(9,2),(11,-1))], 16)
            disk("Keeper", w.gilt, leg, band[1][s*2], s*X-Y, 8, 5, 6)


def _belt(w: Wardrobe) -> None:
    def angle(p,a,i):
        p.z += 15*sin(a) - 13*cos(a*2)
        return p
    x = 1.22 if w.knight else 1
    y = 1.19 if w.knight else 1
    rows = [(z,x*dx,y*dy) for z,dx,dy in (
        (967,181,131),(975,185,139),(1001,176,132),(1020,165,126),(1025,159,120))]
    belt = cut("Waist belt", w.leather if not w.astral else w.high, "torso", rows, 32, angle, .92)
    for j in (1,3):
        rim("Belt binding", w.gilt, "torso", belt[j], 3)
    for j in (-13,-10,-7,-5,-2,2,5,7,10,13):
        p = belt[2][j]
        n = V((p.x,p.y*1.4,0)).normalized()
        disk("Rose headed tack", w.rivet, "torso", p, n, 5, 5, 8)
        if abs(j) in (5, 10):
            bind("Belt keeper", w.dark, "torso", [r[j] for r in belt],
                 [(9,5),(10,7),(10,8),(10,7),(9,5)], 6, axis=Z.cross(n))
    p = belt[2][0]-Y*10
    if w.knight:
        disk("Oath buckle", w.gold, "torso", p, -Y, 45, 14, 8)
        disk("Crest", w.dark, "torso", p-7*Y, -Y, 37, 8, 8)
        _star(w, p-13*Y, "torso", 25)
        _pouch(w)
    elif w.rose:
        _flower(w, p, "torso", 42)
    else:
        _star(w,p,"torso",34)
    if not w.knight:
        for s in (-1,1):
            loop = []
            for j in range(12):
                a = j/11
                t = a*(1.58 if w.astral else 1.15)
                loop.append(V((s*(176+55*sin(a*pi))*sin(t),-(159+58*sin(a*pi))*cos(t),
                    983-107*sin(a*pi)+15*a)))
            train = "skirtL" if s>0 else "skirtR"
            bind("Festoon", w.gold, train, loop, 2.4)
            for j in (3,5,7):
                disk("Pearl", w.spark if j == 5 else w.trim, train, loop[j],
                    V((s*.45,-1,0)), 4, 6, 7, True)
        if not w.astral:
            _compass(w, V((-146,-185,899)), V((-.58,-1,0)), 40, "pendantR")
            bind("Lanyard", w.leather, "lanyardR", [(-143,-95,975),(-150,-128,970),(-151,-162,958),(-146,-185,943)], 4)


def _pouch(w: Wardrobe) -> None:
    pouch = cut("Tool case", w.leather, "torso", [
        (z,dx,dy, -178,86) for z,dx,dy in ((865,41,31),(874,56,40),(933,57,42),(980,51,39))], 12, power=.46)
    rim("Case gusset", w.dark, "torso", pouch[1], 3)
    lid = cut("Case lid", w.dark, "torso", [
        (z,dx,dy,-178,86) for z,dx,dy in ((934,57,44),(946,59,46),(983,58,43),(992,47,36))], 12, power=.46)
    rim("Case piping", w.rivet, "torso", lid[0], 2.4)
    disk("Snap", w.gold, "torso", (-236,88,945), -X, 10, 7, 8)


def _sigil(w: Wardrobe, p: V, axis: V, span: float, part: str) -> None:
    """The vanished order used a broken wing and a vertical sword."""
    forward = axis.normalized()
    across = Z.cross(forward)
    def point(u,v,d):
        return p+span*(u*across+v*Z+d*forward)
    disk("Order enamel", w.dark, part, p, forward, span*.8, span*.2, 12)
    ring = [point(.78*cos(i*pi/9),.78*sin(i*pi/9),.075) for i in range(18)]
    rim("Order seal", w.gold, part, ring, span*.052)
    for s in (-1,1):
        for i in range(3):
            if s<0 and i == 1:
                continue
            f = .28-.16*i
            bind("Pinion", w.gilt, part, [point(s*x,y,.106) for x,y in (
                 (.06,f-.21),(.26,f-.12),(.42-i*.03,f-.05),(.59-i*.05,f+.09))],
                 [1,span*.073,span*.084,.5], 5, axis=Z)
    bind("Votive blade", w.trim, part, [point(0,v,.12) for v in (-.68,-.25,.17,.32,.54)],
         [1,span*.084,span*.072,span*.04,span*.05], 5)
    disk("Pommel", w.spark, part, point(0,.51,.126), forward, span*.106, 4, 7, True)


def _pauldron(w: Wardrobe, s: int, side: str) -> None:
    arm = "arm"+side
    k = 1. if w.knight else .77
    x, y, z = ((229,0,1405) if w.knight else (196,5,1417))
    if w.ash:
        k *= 1.18
    for layer in range(3 if w.knight else 2):
        f = layer*.07+.87
        base = (layer-(2 if w.knight else 1))*45
        def scoop(p,a,i,base=base,layer=layer):
            tip = s*sin(a)
            p.z += k*(-22*tip + base + 38*max(0.,-tip)**2 +
                       (15*abs(cos(a))**6 if i < 2 else 0))
            p.x += s*k*(21-8*layer -base*.31)
            if w.ash:
                p.z += 24*tip*tip
            return p
        plate = cut("Shoulder lame", w.plate if layer != 1 else w.high, arm,
            [(z+k*dz,k*f*dx,k*f*dy,s*x,y) for dz,dx,dy in (
                (-63,100,119),(-53,116,127),(-33,112,123),(12,98,113),
                (43,84,96),(69,56,76),(82,21,39))], 16 if w.ash else 20, scoop, .81)
        rim("Shoulder roll", w.gilt if layer != 1 else w.steel, arm, plate[1], 4.5)
        if layer == 0 and w.knight:
            for j in (-3,0,3):
                disk("Shoulder rivet", w.rivet, arm, plate[2][j], V((.3*j,-1,0)), 5, 4, 7)
    index = len(plate[0])//4*s
    if w.knight:
        _sigil(w, plate[2][0]-Y*5, -Y, 46, arm)
        _sigil(w, plate[2][index]+s*X*5, X*s, 48, arm)
    else:
        _star(w, plate[2][0]-Y*4, arm, 25)
        disk("Shoulder opal", w.spark, arm, plate[2][index], X*s, 13, 9, 8, True)
    for j in (s*2, s*7):
        bind("Fluted lame", w.high, arm, [r[j] for r in plate], [1,5,7,9,7,3,1], 5)
    if w.ash:
        for j in (s*2,s*4,s*6):
            a = plate[4][j]
            axis = (s*X*.8+Z+.018*Y*a.y).normalized()
            bind("Ejected shard", w.plate, arm, [a-axis*15,a+axis*21,a+axis*(116 if j == s*4 else 85)],
                 [39,35,1], 5)
            bind("Cooling vein", w.spark, arm, [a-axis*2-Z*10, a+axis*30-Z*24,a+axis*75-Z*8],
                 [5,3,1], 4)
        for j in (1,6):
            bind("Glowing fissure", w.spark, arm,
                [plate[i][s*idx]+X*s*3-Y*4 for i,idx in ((1,j),(2,j+1),(4,j),(4,j+1),(6,j))],
                [1,3,4,2,1], 4)


def _gambeson(w: Wardrobe) -> None:
    base = [(836,175,117),(865,203,131),(909,218,144),(951,208,144),
            (994,202,143),(1050,173,128),(1100,153,118),(1163,158,126),
            (1218,179,134),(1280,203,142),(1320,218,150),(1368,224,139),
            (1410,223,126),(1435,205,115),(1458,169,107),(1479,114,97),(1493,87,88)]
    cut("Quilted gambeson", w.dark, "torso", base, 32, power=.92)
    for i in range(4):
        z = 1032+i*57
        dx = (187, 177, 180, 191)[i]
        dy = (141, 136, 144, 151)[i]
        def fluting(p,a,j):
            p.z += 9*sin(a)**2-33*max(0.,cos(a))**7
            return p
        plate = cut("Overlapping fauld", w.plate if i%2 else w.steel if not w.ash else w.high, "torso", [
            (z+dz,dx+dr,dy+dr) for dz,dr in ((-19,-3),(-10,5),(11,3),(62,-11))],
            24, fluting, .84)
        rim("Fauld rim", w.rivet if not i%2 else w.high, "torso", plate[1], 3)
        for j in (-4,4):
            disk("Fauld stud", w.rivet, "torso", plate[2][j], V((j*.3,-1,0)), 7, 5, 7)
    def keel(p,a,i):
        front = max(0.,cos(a))
        p.y -= 19*front**10 + 3*front
        p.z += (-56 if i<3 else -14)*front**6
        return p
    shape = [(1219,190,144),(1234,202,156),(1261,211,160),(1308,228,164),
             (1340,234,165),(1380,239,151),(1413,224,138),(1449,187,131),(1470,119,111)]
    shell = cut("Cuirass", w.plate, "torso", shape, 32, keel, .82)
    rim("Cuirass return", w.gold, "torso", shell[1], 5)
    for s in (-1,1):
        # Gilded anatomical ridges follow the lower ribs towards the shoulders.
        for i in (1,2):
            path = [shell[k][j*s]-Y*4 for k,j in ((i,0),(i+1,1),(i+1,2),(i+2,3),(i+2,4),(i+3,5))]
            path.insert(1, (path[0]+path[1])*.5-Y*3)
            bind("Reeded chest", w.gilt if i == 1 else w.high, "torso", path,
                 [(2,2),(6,5),(10,6),(12,6),(14,8),(10,6),(1,1)], 6, axis=Z)
        path = [shell[k][s*j]-Y*5 for k,j in ((8,2),(7,3),(6,4),(5,5),(4,6),(3,7))]
        bind("Armhole roll", w.high, "torso", path, [2,8,11,14,8,2], 6)
        for idx in (1,2,3):
            disk("Harness pin", w.gold, "torso", path[idx]-Y*8, -Y, 5.5, 5, 7)
    _sigil(w, V((0,-190,1311)), -Y, 67, "torso")
    if w.ash:
        for s in (-1,1):
            for j in (2,5):
                path = [shell[k][s*(j+d)]+V((s*3,-5,0)) for k,d in ((1,0),(3,1),(3,0),(4,0),(5,1),(6,0),(7,1))]
                bind("Cooled crack", w.dark, "torso", path, [2,7,8,10,8,6,1], 5)
                bind("Forge seam", w.spark, "torso", [p-Y*6 for p in path], [1,4,4,6,4,2,1], 5)
    scarf = cut("Wool gorget", w.cloth, "torso", [
        (z,x,y,0,7) for z,x,y in ((1394,170,127),(1411,185,148),(1440,184,156),
            (1452,193,152),(1473,169,151),(1485,151,126),(1498,148,119),(1508,116,105))],
        32, lambda p,a,i: p+Z*(11*sin(a+i*.42)-17*cos(a)**6), .9)
    cut("Collar roll", w.cloth, "torso", [(1438,166,140),(1469,169,119),(1488,155,104),
        (1500,123,101),(1513,105,97),(1518,92,94)], 32,
        lambda p,a,i:p+Z*6*sin(3*a+i*.46)+Y*11)
    rim("Gorget piping", w.rivet, "torso", scarf[-2], 3)
    for i in (1,3,5):
        rim("Gorget welt", w.edge, "torso", scarf[i], 4)
    for s in (-1,1):
        p = scarf[2][s*5]-Y*6
        disk("Fermail", w.gold, "torso", p, s*X*.54-Y, 27, 12)
        disk("Fermail inlay", w.spark, "torso", p+V((s*5,-7,0)), s*X*.54-Y, 17, 8, 7, True)


def _tassets(w: Wardrobe, s: int, side: str) -> None:
    part = "leg"+side
    for layer in range(3):
        rows = []
        for j,dz in enumerate((0,18,88,116)):
            row = []
            for i in range(13):
                a = i*.18-.44
                t = i/12
                z = 673+layer*81+dz-24*sin(pi*t)
                b = 9*layer-j*4
                row.append(V((s*(119+(120+b)*sin(a)), -(131+b)*cos(a)-8, z)))
            rows.append(row)
        surface("Tasset", w.plate if layer != 1 else w.high, part, rows, hem=-6*s)
        bind("Tasset edge", w.gilt if layer != 1 else w.dark, part, rows[0], 4)
        for j in (1,11):
            disk("Tasset stud", w.rivet, part, rows[1][j], V((s*j*.2,-1,0)), 7, 5, 7)
    bind("Tasset crown", w.high, part, rows[-1], 4)
    for i in (2,8):
        p = rows[-1][i]
        n = V((s*i*.11,-1.,0)).normalized()
        path = [p-Z*36+5*n,p+5*n,p+Z*32-9*n,p+Z*55-31*n]
        bind("Tasset hanger",w.leather,part,path,[(12,3),(15,5),(14,4),(13,5)],6,axis=Z.cross(n))
        disk("Tasset hanger pin",w.rivet,part,path[0]+n*4,n,7,5,7)
    rows = []
    for i in range(11):
        t = i/10
        row = []
        for j in range(7):
            u = j/6
            row.append(V((s*(5+39*t+u*(76+18*t)), -162-35*t-7*sin(pi*u*2)+32*max(0,1-t*10),
                          991-t*(419+62*sin(pi*u)))))
        rows.append(row)
    surface("Split tabard", w.cloth, part, rows, hem=3*s)
    for i in (2,4,6):
        disk("Pennon lozenge",w.rivet,part,rows[i][3]-Y*5,-Y,6 if i<6 else 10,4,4)
    bind("Tabard edge", w.gold, part, rows[-1], 3)
    for j in (0,6):
        bind("Tabard border", w.rivet, part, [row[j] for row in rows], 3)
    _star(w, rows[8][3]-Y*9, part, 28)


def _mantle(w: Wardrobe) -> None:
    k = 1 if w.knight else .88
    length = 814 if w.ash else 995 if w.knight else 476
    count = 32
    rows = []
    for j in range(16):
        row = []
        t = j/15
        for i in range(count+1):
            u = i*2/count-1
            depth = 78*min(1,t*12.5) if w.knight else 36*min(1,t*5)
            furrow = sin(u*pi*4+.6*t)*(.34 + .55*t) + .32*cos(u*pi*8-.34*t)
            wear = 0.
            if w.knight:
                wear = ((i*67+i*i*3)%23 - 47*(i%7 == 1))*t**12
                if w.ash:
                    wear += 93*sin(3*pi*u)**2*t**5
            point = V((k*((177+142*t)*u+36*t*sin(4*t+1)),
                (128 if w.knight else 101)+depth+(26+39*t)*t-54*abs(u)**2+furrow*21,
                1460-18*abs(u)-length*t+wear+106*t**2*u*u))
            if w.tide:
                point.z += t*(u*90+26*cos(u*pi*3))
            row.append(point)
        rows.append(row)
    surface("Windward mantle", w.cloth, "cape", rows, hem=-4)
    bind("Frayed edge", w.high if w.ash else w.gold, "cape", rows[-1], 3)
    bind("Mantle lining", w.edge, "cape", rows[-2], 5)
    for i in (0,count):
        bind("Mantle tape", w.rivet if w.knight else w.gilt, "cape", [row[i] for row in rows], 4)
    for i in (2,count-2):
        bind("Mantle braid", w.edge, "cape", [row[i] for row in rows], 5)
    if w.knight:
        for i in (1,2):
            edge = [rows[i][j]+Y*(8 if i==1 else 4) for j in range(1,32)]
            bind("Shoulder gathering",w.edge if i == 1 else w.gold,"cape",edge,6 if i==1 else 3)
        # A single tall crest follows the pleats rather than hovering over them.
        def ridge(i,j):
            fraction = j-int(j)
            return rows[int(j)][i+16].lerp(rows[int(j)+1][i+16],fraction)+Y*6
        bind("Order standard", w.gold, "cape", [ridge(0,j) for j in range(5,14)],
             [(1,1),(4,3),(12,4),(8,3),(11,3),(13,3),(9,3),(5,3),(1,1)], 6, axis=X)
        for s in (-1,1):
            for j in range(3):
                if s<0 and j == 1:
                    continue
                bind("Standard wing", w.gold if j != 1 else w.edge, "cape",
                     [ridge(s*i,8+j-i*.17-(i*.107)**3) for i in range(10-j)],
                     [2,10,14,17,18,20,15,10,6][:9-j]+[1], 6, axis=Z)
    else:
        _star(w, rows[11][17]+Y*9,"cape",35,True)


def _bodice(w: Wardrobe) -> None:
    # Cup curves roll inward towards the sternum; the bust stays fully covered.
    def profile(p, a, i):
        front = max(0., cos(a))
        cup = max(0., 1-((p.z-1300)/105)**2)
        p.y -= cup*(9*front + 33*sin(2*a)**2*front - 14*front**28)
        p.y += cup*12*max(0., -cos(a))
        if i > 13:
            p.z += ((i-13)/3)*(22*sin(2*a)**2 - 16*front**14 - 11*sin(a)**6)
        # Flare the binding over the armpit mask so the deltoid can rotate beneath it.
        side = abs(sin(a))
        flange = max(0., min(1., (i-10)/4))
        p.x *= 1 + (.054 if w.tide else .045)*side**4*flange
        p.y -= (139 if w.tide else 102)*side**7*front*flange
        return p
    top = 1386 if w.tide else 1367
    section = [(817,153,101),(835,177,118),(872,188,132),(911,186,131),
            (957,175,125),(996,160,119),(1045,135,102),(1104,120,96),(1166,132,102),
            (1208,144,110),(1242,157,115),(1264,166,124),(1288,172,130),
            (1316,177,128),(1339,178,116),(top-8,180,109),(top,178,106)]
    cut("Fitted leggings",w.dark,"torso",section[:7],40,power=.89)
    dress = cut("Sweetheart bodice", w.cloth, "torso", section[5:], 40,
        lambda p,a,i: profile(p,a,i+5), .83)
    rim("Neckline", w.gilt, "torso", dress[-1], 4)
    rim("Silk piping", w.edge, "torso", dress[-2], 5)
    for s in (-1,1):
        for inset in (0,1):
            path = [dress[i-5][s*j]-4*Y for i,j in (
                (10,0),(10+inset,1),(10+inset,2),(10+inset,3),(11+inset,4),(12+inset,5),
                (13+inset,6),(14+inset,7),(15+inset,8))]
            bind("Draped silk", w.gilt if not inset else w.edge, "torso", path,
                [(1,1),(5,4),(7,4),(8,5),(9,6),(8,5),(7,5),(4,3),(1,1)], 6, axis=Z)
        if w.tide:
            bind("Sailcloth brace", w.dark, "torso", [
                dress[-1][s*4], (s*116,-91,1410),(s*134,-67,1445),
                (s*148,-38,1462),(s*153,-14,1476),(s*149,16,1488),
                (s*140,55,1484),(s*130,88,1451),dress[-1][s*15]],
                [(12,5),(14,5),(13,5),(14,6),(17,5),(17,6),(16,6),(14,6),(16,4)], 8, axis=X)
            p = V((s*116,-94,1411))
            disk("Brace plate", w.gold,"torso",p,-Y,14,6,8)
            disk("Brace pin", w.spark,"torso",p-Y*4,-Y,7,6,7,True)
    p = dress[-1][0]-7*Y-Z*11
    if w.rose:
        _flower(w,p-Y*22,"torso",33)
    else:
        _star(w,p-Y*7,"torso",30)
    def whalebone(p, a, i):
        v = max(0., cos(a))
        peak = -11*cos(a*4)-13*v**5
        p.z += peak*(abs(i-3)/3)
        p.y -= 11*v**6*(i/6)**3
        return p
    girdle = cut("Corset", w.plate if w.astral else w.dark, "torso",
        [(994,166,124),(1022,153,118),(1066,139,111),(1105,130,107),
         (1155,141,115),(1195,153,125),(1226,164,133)], 32, whalebone, .86)
    rim("Corset upper", w.gilt, "torso", girdle[-1], 4)
    for j in (0, 2,-2,5,-5,9,-9,13,-13):
        bind("Stay", w.high if w.tide else w.plate if w.rose else w.gold, "torso",
             [r[j] for r in girdle], [2,4,4,5,7,8,4] if j else [2,7,10,11,14,14,4], 6)
    for j in (2,3,4,5):
        disk("Corset button", w.gold, "torso", girdle[j][0]-Y*(6+2*j),-Y,6,6,8)
    for j in range(1,5):
        for s in (-1,1):
            f = girdle[j][15*s]+3*Y
            t = girdle[j+1][-15*s]+3*Y
            bind("Cross lacing", w.edge, "torso", [f,(f+t)*.5+Y*4,t],2)
            disk("Eyelet",w.rivet,"torso",f,Y,4,3,7)
    if w.astral:
        _stole(w)
    _jewels(w)


def _jewels(w: Wardrobe) -> None:
    if w.tide:
        scarf = cut("Tide scarf", w.edge, "torso", [
            (z,x,y,0,9) for z,x,y in ((1418,106,109),(1443,121,114),
           (1463,133,107),(1482,116,104),(1498,117,99),(1514,86,89))],
            32, lambda p,a,i:p+Z*(8*sin(2*a+i*.54)-25*cos(a)**8))
        rim("Neck braid",w.gilt,"torso",scarf[2],3)
        rim("Neck fold",w.cloth,"torso",scarf[4],4)
        _compass(w,scarf[1][-3]-Y*4,V((-.45,-1,0)),26,"torso",False)
        return
    choker = cut("Velvet collar",w.lining,"torso",[(1484,75,73,0,6),(1494,78,72,0,6),
        (1505,74,69,0,6),(1512,72,69,0,6)],28)
    for i in (0,3):
        rim("Choker setting",w.gold,"torso",choker[i],2.4)
    if w.astral:
        for s in (-1,1):
            path = [choker[0][s*4],(s*72,-64,1458),(s*78,-84,1432),
                    (s*58,-96,1410),(s*34,-105,1400),(0,-111,1383)]
            bind("Chain",w.gilt,"torso",path,2.8)
            for point in path[1:4]:
                disk("Chain stone",w.spark,"torso",point,-Y,5,6,6,True)
        _star(w,V((0,-117,1385)),"torso",21)
    else:
        for s in (-1,1):
            bind("Rose gold chain", w.gold, "torso", [
                (s*65,-31,1494),(s*50,-69,1460),(s*39,-85,1444),(0,-99,1414)],2)
        disk("Pearl",w.trim,"torso",(0,-69,1495),-Y,10,8,9,True)
        disk("Drop",w.spark,"torso",(0,-101,1414),-Y,9,11,7,True)


def _drape(w: Wardrobe, s: int, side: str) -> None:
    # Side panels cut on the bias, split at the rear. An unbroken riding suit is fitted underneath.
    part = "skirt"+side
    if w.tide:
        length = 444 if s > 0 else 288
    else:
        length = 612 if w.rose else 842
    for layer in range(2):
        count = 24 if w.rose else 20
        n = 12 if w.astral else 9
        rows = []
        for j in range(n+1):
            t = j/n
            row = []
            for i in range(count+1):
                u = i/count
                a = u*pi + (1-u)*(.23+t*(.94 if w.astral else .56 if s<0 and w.tide else .21))
                flare = (39 if w.tide else 64 if w.rose else 96)*t*t
                ripples = 15*sin(u*tau*3+t*.56)+9*sin(u*tau*6+t*.64)
                width = 169+48*min(1,t*5)+flare+(t+.15)*ripples + layer*(5+16*t)
                depth = 122+42*min(1,t*5)+flare+(t+.17)*ripples + layer*(5+20*t)
                fall = (.63+.37*sin(u*1.84)) if w.tide else (
                    .45+.49*u if w.rose else .84+.16*u)
                if w.rose:
                    fall += .061*sin(4*pi*u)**2
                z = 982 - t*(length*fall*(1-layer*.29))
                if w.astral and layer:
                    z += t*(114*cos(pi*u*2)+59)
                row.append(V((s*(width*sin(a)+t*9), -depth*cos(a)+44*t*t, z)))
            rows.append(row)
        mat = w.cloth if layer else w.plate if w.tide else w.lining
        surface("Bias cut overskirt", mat, part, rows, hem=3.5*s)
        bind("Bias binding", w.gilt if layer else w.edge, part, rows[-1], 3)
        for i in (0,count):
            bind("Train welt", w.edge if layer else w.high, part, [row[i] for row in rows], 4)
        if not layer:
            continue
        bind("Skirt embroidery", w.high if w.tide else w.edge, part, rows[-2], 5)
        for i in range(2,count-1,6):
            vine = [rows[j][i+round(1.4*sin(j*1.1))] for j in range(n-4,n+1)]
            bind("Embroidery", w.gold if w.astral else w.gilt, part,vine,[1,2,4,2,1])
        if w.astral:
            for i in (3,10,17):
                p = rows[-2][i]
                disk("Skirt stardust",w.spark,part,p,V((p.x,p.y,0)),8,8,6,True)
        elif w.rose:
            if s > 0:
                _flower(w,rows[2][4]-Y*7,part,31)
        else:
            for i in (2,4,6):
                disk("Sail tack",w.gold,part,rows[2][i],V((s,-1,0)),6,5,6)
    if w.astral:
        _ribbon(w,s,side)


def _ribbon(w: Wardrobe,s: int,side: str) -> None:
    rows = []
    part = "skirt"+side
    for j in range(13):
        t = j/12
        row = []
        for i in range(7):
            u = i/6
            row.append(V((s*(2+24*t+u*(70+32*t)), -134-76*t-12*sin(pi*u*2)*t,
                          975-t*(589+97*(1-u)))))
        rows.append(row)
    surface("Orbital train",w.high,part,rows,hem=3*s)
    for j in (0,6):
        bind("Train trim",w.gilt,part,[row[j] for row in rows],2.6)
    for i in (2,4,6,8):
        center=rows[i][3]-Y*8
        _star(w,center,part,11+i*.9)
        if i<8:
            bind("Asterism",w.gilt,part,[center-Z*16,rows[i+2][3]-Y*8+Z*16],1.5)
    _star(w,rows[10][3]-Y*10,part,34)


def build(hero: str, premium: bool) -> None:
    """Append a complete outfit in the common rest position."""
    w = Wardrobe(hero,premium)
    if w.knight:
        _gambeson(w)
    else:
        _bodice(w)
    _belt(w)
    if w.knight or w.tide:
        _mantle(w)
    for s,side in ((1,"L"),(-1,"R")):
        _leggings(w,s,side)
        _boot(w,s,side)
        _glove(w,s,side)
        _sleeves(w,s,side)
        if w.knight or w.tide and s>0:
            _pauldron(w,s,side)
        if w.knight:
            _tassets(w,s,side)
        else:
            _drape(w,s,side)


def _stole(w: Wardrobe) -> None:
    for s,side in ((1,"L"),(-1,"R")):
        arm = "arm"+side
        # Pleated silk gathered at the upper arm and pinned to a separate collar.
        rows = []
        for i in range(13):
            u = i/12
            row = []
            for j in range(6):
                t = j/5
                row.append(V((s*(8+160*u),
                    -135+57*u**3-21*sin(u*pi)-11*t-4*sin(t*pi*3),
                    1339+43*u-58*t+17*u*t-22*sin(u*pi))))
            rows.append(row)
        surface("Silk stole",w.high,"torso",rows,hem=-s*3)
        for j,col in ((0,w.gold),(3,w.edge),(5,w.gold)):
            bind("Stole bias",col,"torso",[r[j] for r in rows],3.5)
        for k in range(3):
            band = cut("Shoulder stole",w.high if k!=1 else w.cloth,arm,[
                (1290+k*18+delta,r+8,r+10,s*(220-k*4),5) for delta,r in (
                (0,55),(8,62),(26,63),(37,56))],20,
                lambda p,a,j,s=s: p+Z*(s*-17*sin(a)+12*cos(a)))
            rim("Stole edge",w.gold if k!=1 else w.edge,arm,band[1],3)
        _star(w,band[1][0]-Y*6,arm,25)
    disk("Stole clutch",w.gilt,"torso",(0,-144,1318),-Y,28,7,8)
    _star(w,V((0,-152,1318)),"torso",28)


def _bell_sleeve(w: Wardrobe,s: int,side: str) -> None:
    part = "arm"+side
    rows = []
    for j in range(10):
        t = j/9
        row = []
        for i in range(17):
            u = i/16
            a = -.49+u*4.41
            ripple = t*(8*cos(u*pi*6)+4*sin(u*pi*10))
            width = 49+43*t*t+ripple
            depth = 52+56*t*t+ripple
            row.append(V((s*(290+45*t+width*sin(a)), 10-46*t-depth*cos(a)+31*t*t,
                          1094-t*(165+173*u+102*u*u))))
        rows.append(row)
    surface("Slashed bell sleeve",w.cloth,part,rows,hem=-s*3)
    for i in (0,16):
        bind("Bell opening",w.gilt,part,[r[i] for r in rows],3.5)
    for i,mat in ((9,w.gold),(8,w.edge),(2,w.high),(1,w.gold)):
        bind("Bell braid",mat,part,rows[i],3 if mat == w.gold else 5)
    for i in (3,7,11,15):
        chain = [rows[j][i]+V((s*4,-3 if i<8 else 3,0)) for j in range(5,10)]
        bind("Comet",w.gold,part,chain,[.5,1.5,2.5,3,1],5)
        disk("Sleeve stone",w.spark,part,chain[2],V((s,-1 if i<8 else 1,0)),7,8,7,True)
    cuff = cut("Magus cuff",w.high,part,[(z,dx,dx+5,s*x,y)
        for z,x,y,dx in ((849,343,-56,38),(859,341,-52,43),(871,338,-49,41),(901,331,-41,42))],18)
    for i in (1,3):
        rim("Cuff gold",w.gold,part,cuff[i],3)
