"""Three different families of coastal fish. Anatomy authored in fractions of body length."""
from __future__ import annotations

from math import cos, pi, sin, sqrt, tau

from animals import FISH as SIZES
from atelier import Part, V, X, Y, Z, clamp, interpolate, pivot

from pigment import AMBER, BRICK, FLAME, FOAM, GLIMMER, MOSS, NIGHT, PEARL, SLATE, SPARK
from pigment import SUN, TIDE, TINT, dye, fan, gaze, section

SILVER = "SilverDart"
COPPER = "Copperspot"
LAMP = "SeventhLight"
SHAPES = {
    SILVER: [(-.492, .002, .012, .012), (-.463, .009, .029, .035), (-.388, .011, .051, .067),
             (-.297, .009, .069, .092), (-.166, .003, .072, .103), (-.041, 0, .067, .098),
             (.083, -.004, .051, .074), (.19, -.006, .033, .047), (.294, 0, .02, .028),
             (.348, 0, .024, .031)],
    COPPER: [(-.492, -.013, .016, .016), (-.46, -.012, .042, .067), (-.389, .008, .084, .121),
             (-.287, .017, .114, .169), (-.157, .016, .128, .201), (-.027, .012, .122, .191),
             (.094, .013, .093, .154), (.187, .011, .068, .103), (.267, 0, .045, .064),
             (.321, 0, .037, .059)],
    LAMP: [(-.492, -.008, .014, .012), (-.459, -.007, .033, .048), (-.403, .004, .067, .084),
           (-.333, .015, .089, .126), (-.24, .023, .097, .148), (-.089, .018, .088, .134),
           (.051, .001, .065, .099), (.143, -.006, .042, .067), (.218, -.006, .028, .037),
           (.263, -.004, .024, .033)],
}
BASE = {SILVER: ("F8F5D8", "1B6B88"), COPPER: ("FFDF89", "942737"), LAMP: ("51AEAB", "16203F")}
EDGES = {SILVER: (SLATE, FOAM), COPPER: (BRICK, AMBER), LAMP: (MOSS, TIDE)}


class Catch:
    def __init__(self, name: str, far: bool) -> None:
        self.name, self.far = name, far
        self.size = SIZES[name]
        self.line = interpolate(SHAPES[name], 5)
        self.back, self.bright = EDGES[name]
        self.hinge = self.line[-5][0]
        self.count = 8 if far else 36
        pivot("Body", (0, 0, 0))
        pivot("Tail", (0, self.hinge*self.size, 0), "Body")
        pivot("Hook", (0, -.497*self.size, self.size*(self.line[0][1]+.005)), "Body")
        self.body = Part(name+" - flank", "Body", self.scale)
        self.fins = Part(name+" - paired and dorsal fins", "Body", self.scale)
        self.tail = Part(name+" - steering fan", "Tail", self.scale)
        section(self.body, SHAPES[name] if far else self.line, self.count, TINT, self.color)
        self.head()
        self.paired()
        self.marks()
        if name == SILVER:
            self.silver()
        elif name == COPPER:
            self.copper()
        else:
            self.lamp()

    def scale(self, p: V) -> V:
        return p*self.size

    def color(self, p: V, i: int, j: int) -> tuple[float, float, float]:
        t = .5-.5*sin(tau*i/self.count)
        light, dark = BASE[self.name]
        shimmer = 1 if self.far else .948+.052*cos(4.75*j+3.11*i)
        return dye(light, dark, t**(1.57 if self.name == SILVER else .77), shimmer)

    def side(self, sign: int, y: float, height: float, lift: float = 0) -> V:
        for p, q in zip(self.line, self.line[1:]):
            if q[0] >= y:
                t = clamp((y-p[0])/(q[0]-p[0]))
                _, z, w, h = [a+(b-a)*t for a, b in zip(p, q)]
                return V((sign*(w*sqrt(1-height*height)+lift), y, z+height*h))
        raise ValueError("Fish marking falls outside the flank")

    def head(self) -> None:
        eye = {SILVER: .038, COPPER: .047, LAMP: .046}[self.name]
        y = -.394 if self.name != COPPER else -.379
        for s in (-1, 1):
            c = self.side(s, y, .24, .001)
            gaze(self.body, c, V((s, -.365, .131)), eye, SUN if self.name != LAMP else TIDE, self.far)
            if self.far:
                continue
            gill = [self.side(s, u, h, .001) for u, h in
                    [(-.312, .604), (-.273, .352), (-.261, .028), (-.267, -.391), (-.316, -.698)]]
            for off, tint in [(0, self.back), (-.013, self.bright)]:
                self.body.sweep([p+Y*off for p in gill], [.001, .006, .007, .006, .001], tint, 7, 3, X)
            lip = [self.side(s, u, h, .001) for u, h in
                   [(-.491, -.133), (-.469, -.179), (-.446, -.213), (-.425, -.123)]]
            self.body.sweep(lip, [.003, .005, .004, .001], NIGHT, 7, 2)
        z = self.line[0][1]
        self.body.oval((0, -.49, z), (.019, .01, .011), self.bright, 6 if self.far else 11, 3 if self.far else 6)
        if not self.far:
            self.body.sweep([(-.015, -.492, z), (0, -.501, z-.003), (.015, -.492, z)], .003, NIGHT, 6, 3, Z)

    def paired(self) -> None:
        span = {SILVER: .145, COPPER: .204, LAMP: .224}[self.name]
        drop = .137 if self.name == COPPER else .084
        for s in (-1, 1):
            root = self.side(s, -.212, -.373 if self.name == LAMP else -.211, -.016)
            end = V((span*s, -.025, -drop))
            edge = V((span*.803*s, -.094, -drop*1.384))
            loop = [root, root+Y*.065-Z*.004, end, end.lerp(edge, .59)+Y*.009-Z*.009, edge, root-Z*.036]
            fan(self.fins, loop, V((s*.661, -.207, -.72)).normalized(), .006, self.bright, self.far)
            if not self.far:
                for n in range(4):
                    a = root+Y*(.009*n)-Z*(.005*n)+X*s*.003
                    b = end.lerp(edge, n/3)
                    self.fins.sweep([a, a.lerp(b, .52)+X*s*.008, b], [.004, .0026, .001],
                                    self.back, 6, 2, Z)
                p = self.side(s, -.062, -.857)
                self.fins.sweep([p, p+V((s*.031, .069, -.034)), p+V((s*.05, .127, -.049))],
                                [(.012, .009), (.026, .007), (.002, .001)], self.bright, 9, 2, X)

    def marks(self) -> None:
        for s in (-1, 1):
            if self.name == LAMP:
                for j in range(7):
                    p = self.side(s, -.201+.065*j, .065+.043*cos(pi*j/6), .002)
                    r = .023 if j == 0 else .0138-.0008*j
                    if self.far:
                        self.body.oval(p, (r,)*3, SPARK if not j else GLIMMER, 4, 2)
                    else:
                        self.body.disk(p, s*X, r*1.44, .007, NIGHT, 14)
                        self.body.disk(p+X*s*.004, s*X, r*1.137, .006, SUN, 12)
                        self.body.oval(p+X*s*.007, (r*.544, r*.891, r), SPARK if not j else GLIMMER, 10, 6)
            elif self.name == COPPER:
                for j in range(13 if not self.far else 4):
                    h = .45+.184*sin(j*2.77) if j < 7 else -.432+.166*cos(j*4)
                    y = -.211+.067*(j%7) if not self.far else -.19+.112*j
                    r = .018+.009*cos(j*2.743)
                    c = self.side(s, y, h)
                    self.body.oval(c, (r*.455, r, r), BRICK, 4 if self.far else 9, 2 if self.far else 5)
                    if not self.far:
                        self.body.oval(c+X*s*.005, (r*.372, r*.611, r*.634), SUN, 8, 4)
            if self.far:
                continue
            line = [self.side(s, -.25+.021*j, (.346 if self.name == LAMP else .136)+.064*sin(j*.194), .0015)
                    for j in range(23)]
            width = .008 if self.name == SILVER else .004
            self.body.sweep(line, [(.002, width*(.094+sin(pi*i/22)**.39)) for i in range(23)],
                            PEARL if self.name != LAMP else MOSS, 8, 1, X)
            for j in range(22):
                h = (.635 if self.name == LAMP else .484)+.079*sin(j*2.31)
                y = -.251+.022*j
                p = self.side(s, y, h, .001)
                self.body.sweep([p-Y*.004-Z*.006, p+Y*.005, p-Y*.004+Z*.006], [.001, .002, .001],
                                self.bright, 5, 1, X)

    def blade(self, part: Part, outline: list[tuple], tone: str, edge: str, rays: int) -> None:
        loop = [V((0, y, z)) for y, z in outline]
        fan(part, loop, X, .006, tone, self.far)
        if self.far:
            return
        for s in [-1, 1]:
            start = loop[0]+s*X*.006
            for i in range(rays):
                q = (len(loop)-2)*i/(rays-1)
                m = min(len(loop)-3, int(q))
                end = loop[m+1].lerp(loop[m+2], q-m)+s*X*.006
                part.sweep([start, start.lerp(end, .61), end], [.002, .0023, .0015], edge, 5, 1, X)
        part.sweep(loop[1:], .004, edge, 7, 1, X)

    def silver(self) -> None:
        self.blade(self.fins, [(-.129, .091), (-.051, .162), (.065, .059), (.011, .044)], SLATE, FOAM, 6)
        for sign in [-1, 1]:
            self.blade(self.tail, [(.298, 0), (.352, sign*.037), (.49, sign*.134),
                                   (.465, sign*.074), (.408, 0)], MOSS, FOAM, 5)

    def copper(self) -> None:
        ridge = [(-.232, .153), (-.2, .244), (-.125, .273), (-.04, .254),
                 (.057, .215), (.135, .183), (.185, .108), (.091, .114)]
        self.blade(self.fins, ridge, BRICK, AMBER, 0)
        if not self.far:
            for j in range(8):
                y = -.201+.045*j
                z = .242+.036*sin(j*.64)-j*.006
                self.fins.sweep([(0, y-.03, z-.118), (0, y, z), (0, y+.012, z+.025)],
                                [.012, .006, .001], SUN, 7, 2, X)
        self.blade(self.tail, [(.264, 0), (.327, .074), (.437, .144), (.481, .105), (.495, .026),
                               (.488, -.076), (.452, -.121), (.321, -.058)], FLAME, BRICK, 12)

    def lamp(self) -> None:
        self.blade(self.fins, [(-.324, .101), (-.18, .251), (-.027, .218), (.096, .13),
                               (.163, .042), (.018, .041)], MOSS, TIDE, 11)
        for s in (-1, 1):
            self.blade(self.tail, [(.213, 0), (.329, .071*s), (.492, .13*s), (.362, .004*s)],
                       MOSS, TIDE, 5)
        self.blade(self.tail, [(.246, -.003), (.341, .021), (.44, -.003), (.341, -.027)],
                   NIGHT, GLIMMER, 4)
        for s in (-1, 1):
            path = [(.038*s, -.33, -.081), (.08*s, -.187, -.174), (.145*s, .036, -.196),
                    (.108*s, .261, -.131)]
            self.fins.sweep(path, [.009, .007, .004, .002], TIDE, 4 if self.far else 7, 1 if self.far else 5)
            if not self.far:
                self.fins.oval(path[-1], (.008, .013, .008), GLIMMER, 8, 5)
        if self.far:
            self.fins.sweep([(0, -.243, .141), (0, -.287, .251), (0, -.394, .269), (0, -.433, .214)],
                            .009, TIDE, 4, 1, X)
            self.fins.oval((0, -.434, .207), (.024, .024, .031), SPARK, 6, 3)
            return
        self.fins.sweep([(0, -.243, .141), (0, -.274, .251), (0, -.397, .274), (0, -.433, .214)],
                        [.012, .009, .006, .004], TIDE, 8, 5, X)
        self.fins.oval((0, -.434, .207), (.021, .02, .031), SPARK, 12, 7)
