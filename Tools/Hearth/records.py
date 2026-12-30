"""The pilots' chart, brass globe, register and midnight receipt machine."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CHERRY, CLOTH, CORD, CREAM, DARK, GOLD, HONEY, IRON, LEATHER,
    MINT, NAVY, PATINA, SEA, SIDES, STEEL, SUEDE, TAR, TEAL, TRIM, TURQUOISE,
    WOOD, drawer, hoop, mould, plank, rose, seven, spindle, strut, stud,
)

PAPER = "Fabric_Vellum_EAC68B"
INK = "Paint_OldInk_553631"
RED = "Paint_Seal_B32E28"


def _coast(p: Part, center, radius_x, radius_z, phase):
    x, z = center
    edge = []
    for j in range(22):
        t = j * tau / 22
        r = 1 + .147 * sin(5 * t + phase) + .18 * cos(3 * t - phase)
        edge.append(V((x + radius_x * r * cos(t), -.091, z + radius_z * r * sin(t))))
    c = p.vertex((x, -.091, z))
    ids = [p.vertex(v) for v in edge]
    for j, k in enumerate(ids):
        p.face([c, ids[j - 1], k], PATINA, False)
    p.rim(edge, .005, INK)


def chart_easel():
    p = Part("Navigator's trestle", "Frame")
    for s in SIDES:
        x = .624 * s
        plank(p, (x, 0, .062), (.169, .75, .124), DARK, .013, trim=HONEY)
        plank(p, (x, .047, .887), (.109, .106, 1.698), WOOD)
        for sign in SIDES:
            strut(p, (x, sign * .278, .091), (x, .041, .719), .066, .076, TEAL)
        p.disk((x, .052, 1.747), Z, .067, .062, GOLD)
        stud(p, (x, -.011, .371), .023, TRIM)
    plank(p, (0, .043, .38), (1.233, .091, .093), CHERRY)
    plank(p, (0, -.012, 1.224), (1.818, .094, 1.139), TEAL, .02)
    chart = Part("Chart of the broken shoals", "Frame")
    plank(chart, (0, -.074, 1.226), (1.697, .019, 1.062), PAPER, .005)
    for s in SIDES:
        for d, mat in ((.81, INK), (.797, CORD)):
            plank(chart, (s * d, -.085, 1.222), (.006, .004, .973), mat)
            plank(chart, (0, -.085, 1.222 + s * (d - .326)), (1.61, .004, .006), mat)
        z = 1.224 + s * .538
        roll = [(-.849, -.121, z), (.849, -.121, z)]
        chart.sweep(roll, .061, CREAM, 12, 1)
        for t in SIDES:
            chart.disk((t * .875, -.121, z), X, .082, .082, GOLD)
    for j, (x, z, r, h) in enumerate(((-.609, 1.386, .151, .266), (-.364, 1.488, .132, .083),
                                       (-.205, .943, .198, .165), (.17, .903, .087, .103),
                                       (.632, 1.292, .122, .135), (.261, 1.225, .083, .063),
                                       (.512, .913, .204, .102), (.5, 1.091, .044, .053))):
        _coast(chart, (x, z), r, h, j)
    rose(chart, (.468, -.103, 1.51), .173)
    stops = [(-.496, 1.422), (-.399, 1.219), (-.187, 1.057), (.013, 1.322),
             (.259, 1.223), (.367, 1.01), (.647, .935)]
    chart.stitch([(x, -.105, z) for x, z in stops], RED, .049, .006)
    for k, (x, z) in enumerate(stops):
        joint = "HiddenPier" if k == 6 else "Frame"
        if k == 6:
            pivot(joint, (x, -.114, z), "Frame")
        pin = Part("Mooring pin " + str(k + 1), joint)
        stud(pin, (x, -.11, z), .033, BRONZE)
        stud(pin, (x, -.124, z), .023, MINT if k == 6 else RED)
    for j in range(5):
        plank(chart, (-.606, -.091, .873 + j * .028), (.194 + .057 * sin(j), .01, .008), INK)
    plank(p, (0, -.113, .623), (1.871, .269, .065), WOOD, .014, trim=GOLD)


def _sphere(lon, lat, radius):
    return V((sin(lon) * cos(lat), -cos(lon) * cos(lat), sin(lat))) * radius + 1.061 * Z


def tide_globe():
    p = Part("Meridian stand and equatorial scale", "Frame")
    spindle(p, 0, 0, [(0, .344), (.046, .384), (.102, .372), (.164, .216), (.197, .144),
                       (.259, .129), (.383, .073), (.506, .117), (.545, .106)], WOOD, 18)
    for z, r in ((.096, .375), (.203, .179), (.274, .139), (.466, .134), (.534, .14)):
        p.disk(Z * z, Z, r, .03, GOLD, 16)
    c = Z * 1.061
    for i in range(4):
        d = X * sin(tau * i / 4) + Y * cos(tau * i / 4)
        p.sweep([d * .118 + Z * .166, d * .329 + Z * .329,
                 d * .503 + Z * .876, d * .531 + Z * 1.062],
                [.042, .051, .032, .045], TEAL, 9, 3)
        stud(p, d * .536 + Z * 1.057, .041, TRIM, d)
    hoop(p, c, .536, .034, CHERRY, 40, X, Y)
    hoop(p, c, .539, .018, GOLD, 40, X, Y)
    hoop(p, c, .492, .025, BRONZE, 42)
    for j in range(36):
        d = X * sin(j * tau / 36) - Y * cos(j * tau / 36)
        p.sweep([c + d * .513 + Z * .029, c + d * .559 + Z * .029],
                .009 if j % 3 == 0 else .005, TRIM, 5, 1)
    p.sweep([(0, 0, .529), (0, 0, 1.637)], .033, GOLD, 10, 1)
    p.oval((0, 0, 1.644), (.048, .048, .06), MINT, 9, 4)
    pivot("World", c, "Frame")
    sea = Part("Painted sea and silver parallels", "World")
    sea.oval(c, (.432,) * 3, SEA, 38, 22)
    for j in range(-2, 3):
        lat = j * .48
        hoop(sea, c + Z * sin(lat) * .431, .431 * cos(lat), .003, PATINA, 36, X, Y)
    for j in range(4):
        hoop(sea, c, .433, .003, PATINA, 36, X * cos(.7854 * j) + Y * sin(.7854 * j), Z)
    land = Part("Cut brass atlas inlay", "World")
    islands = [(-.559, .342, .535, .632), (.646, .416, .412, .354), (.488, -.477, .286, .553),
               (1.614, -.195, .428, .637), (2.831, .388, .491, .487), (3.462, -.56, .586, .391),
               (4.448, .217, .392, .683), (-.102, -.441, .108, .153), (.129, -.612, .094, .079)]
    for i, (lon, lat, dx, dy) in enumerate(islands):
        rim = []
        rows = []
        for ring in range(1, 5):
            row = []
            for j in range(22):
                a = j * tau / 22
                r = .25 * ring * (1 + .26 * cos(a * 3 + i) + .113 * sin(a * 7 - i))
                row.append(_sphere(lon + r * dx * cos(a), lat + r * dy * sin(a), .442))
            rows.append(row)
        land.skin(rows, TURQUOISE if i % 2 else HONEY, cap=False)
        center = land.vertex(_sphere(lon, lat, .442))
        rim = [land.vertex(v) for v in rows[0]]
        for j, k in enumerate(rim):
            land.face([center, rim[j - 1], k], TURQUOISE if i % 2 else HONEY)
        land.rim(rows[-1], .006, GOLD)
    for j in range(7):
        marker = _sphere(-.509 + j * .208, .216 + .276 * cos(.661 * j), .446)
        stud(land, marker, .024 if j == 6 else .016, MINT if j == 6 else CLOTH, marker - c)


def registry_shelf():
    p = Part("Archive cases and back boards", "Frame")
    for z in (.062, 2.071):
        mould(p, 0, 0, z, 1.694, .552)
    for s in SIDES:
        plank(p, (s * .781, 0, 1.104), (.095, .514, 1.948), WOOD)
        plank(p, (s * .781, -.272, 1.104), (.083, .063, 1.942), TEAL)
        for z in (.221, 1.991):
            stud(p, (s * .781, -.304, z), .025, TRIM)
    plank(p, (0, .236, 1.1), (1.503, .038, 1.913), TAR)
    for z in (.466, .862, 1.256, 1.662):
        plank(p, (0, 0, z), (1.503, .515, .056), CHERRY, .013)
    for s in SIDES:
        drawer("DrawerL" if s < 0 else "DrawerR", (s * .369, -.224, .306), .723, .433, .26, SEA)
    colors = (TEAL, CHERRY, SUEDE, NAVY, PATINA, LEATHER, SEA)
    for row in range(4):
        shelf = Part("Harbour register series " + str(row + 1), "Frame")
        for j in range(12):
            x = -.665 + .121 * j
            z = (.496, .892, 1.286, 1.692)[row]
            if row == 2 and j >= 8:
                if j == 10:
                    for k in range(3):
                        plank(shelf, (.491, -.019, z + .049 + k * .094), (.395, .36, .082), colors[k])
                        plank(shelf, (.491, -.198, z + .049 + k * .094), (.364, .024, .058), CREAM)
                continue
            h = .282 + .049 * cos(j * 34 + row * 2)
            y = -.041 + .022 * sin(j * 7 + row)
            if row == 1 and j == 6:
                pivot("Ledger", (x, y, z), "Frame")
                book = Part("Ledger without a spine number", "Ledger")
                y -= .072
            else:
                book = shelf
            mat = colors[(j * 2 + row) % len(colors)]
            plank(book, (x, y, z + h / 2), (.113, .327, h), mat, .012)
            plank(book, (x, y + .005, z + h - .004), (.085, .29, .01), CREAM)
            for f in (.174, .81):
                plank(book, (x, y - .161, z + h * f), (.111, .014, .014), GOLD)
            if j % 3:
                plank(book, (x, y - .16, z + h * .57), (.076, .018, .044), PAPER)
            if book != shelf:
                rose(book, (x, y - .181, z + h * .5), .049)
    seven(p, (0, -.315, 2.152), .084)


def receipt_desk():
    p = Part("Port authority writing desk", "Frame")
    for s in SIDES:
        for t in SIDES:
            x, y = s * .661, t * .288
            spindle(p, x, y, [(0, .062), (.032, .078), (.088, .054), (.54, .038), (.61, .071), (.732, .068)], WOOD, 9)
            p.disk((x, y, .091), Z, .062, .032, GOLD, 9)
        plank(p, (.661 * s, 0, .292), (.059, .584, .058), HONEY)
    plank(p, (0, .23, .337), (1.34, .048, .108), TEAL)
    plank(p, (0, 0, .774), (1.581, .805, .098), CHERRY, .019, trim=HONEY)
    plank(p, (0, .003, .829), (1.424, .703, .012), SEA)
    drawer("Drawer", (0, -.317, .627), 1.204, .554, .187)
    press = Part("Receipt press and mortise", "Frame")
    plank(press, (0, .039, .886), (.563, .461, .104), DARK, .02, trim=GOLD)
    for s in SIDES:
        x = .223 * s
        spindle(press, x, .091, [(.921, .06), (.979, .052), (1.023, .037),
                                  (1.249, .029), (1.319, .059)], BRONZE)
        for z in (1.031, 1.246):
            press.disk((x, .091, z), Z, .044, .032, GOLD, 10)
    plank(press, (0, .091, 1.313), (.594, .162, .081), TEAL, .014)
    seven(press, (0, .003, 1.309), .056)
    press.sweep([(0, .091, 1.14), (0, .091, 1.423)], .036, IRON, 12, 1)
    press.sweep([(-.185, .091, 1.408), (.185, .091, 1.408)], .024, GOLD, 10, 1)
    pivot("Roller", (0, .047, 1.063), "Frame")
    roller = Part("Copper receipt drum", "Roller")
    roller.sweep([(-.185, .047, 1.063), (.185, .047, 1.063)], .122, BRONZE, 16, 1)
    for j in range(-3, 4):
        roller.disk((.056 * j, .047, 1.063), X, .128, .011, GOLD, 16)
    pivot("Slip", (0, -.227, .957), "Frame")
    ticket = Part("The spare berth", "Slip")
    plank(ticket, (0, -.148, .949), (.259, .372, .012), CREAM)
    for j in range(4):
        plank(ticket, (0, -.16 - j * .031, .957), (.189 - j * .013, .009, .005), INK)
    ticket.disk((.063, -.299, .962), Z, .027, .011, RED, 9)
    pens = Part("Ink and heron quill", "Frame")
    spindle(pens, .502, .119, [(.835, .067), (.875, .096), (.941, .084), (.969, .047), (.993, .051)], STEEL)
    pens.disk((.502, .119, .987), Z, .054, .024, GOLD)
    pens.sweep([(.503, .119, .955), (.553, .126, 1.18), (.682, .126, 1.338)],
               [.009, .008, .004], CORD, 6, 3)
    pens.sweep([(.538, .133, 1.102), (.555, .135, 1.188), (.63, .132, 1.311), (.718, .132, 1.357)],
               [(.015, .004), (.056, .009), (.044, .008), (.002, .002)], CREAM, 7, 3)
    for k in range(3):
        plank(pens, (-.484 + .031 * cos(k * 4), -.076, .856 + .044 * k), (.293, .432, .043), PAPER if k != 1 else SUEDE, .008, (0, 0, -.183 + k * .07))
