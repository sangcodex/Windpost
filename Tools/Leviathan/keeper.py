"""A long, quiet cetacean whose feelers form the crests of a breaking wave."""
from __future__ import annotations

from math import cos, sin, tau
from random import Random

from atelier import V, X, Z, ellipse, frame, interpolate, rgb, spower
from tidework import (AMBER, AQUA, BLUE, BONE, INK, MIDNIGHT, MINT, PEARL,
                      SALT, SHADOW, SIDES, TIDE, WAVE, Piece, blend, section)

# Fore-to-aft profiles. The head closes on a separate, hinged lower lip.
HEAD = ((-4.07,.015,.52,.47,.42), (-4.02,.41,.681,.42,.256), (-3.91,.745,.9,.362,.094),
        (-3.65,1.09,1.203,.315,-.184), (-3.28,1.323,1.408,.321,-.38),
        (-2.83,1.45,1.534,.372,-.52), (-2.39,1.474,1.515,.44,-.637),
        (-1.96,1.401,1.38,.307,-.585), (-1.53,1.18,1.135,.196,-.516),
        (-1.27,.801,.827,.15,-.298))
BODY = ((-2.23,.895,.98,-.485), (-1.93,1.283,1.287,-.64), (-1.38,1.391,1.418,-.818),
        (-.61,1.414,1.516,-.905), (.16,1.379,1.58,-.971), (.99,1.227,1.39,-.861),
        (1.64,.996,1.022,-.66), (1.99,.803,.797,-.53), (2.287,.58,.59,-.347))
TAIL = ((1.54,.743,.835,-.506), (1.94,.802,.789,-.548), (2.418,.61,.61,-.403),
        (2.95,.468,.421,-.214), (3.427,.367,.324,-.11),
        (3.773,.315,.332,-.065), (4.13,.27,.352,.027))
LIGHT = (1., 1., 1.)
SEA = (0.24, .57, .67)
DEEP = (.209, .182, .357)


def face_point(y, angle, sign, jaw=False):
    _, width, top, lip, bottom = section(HEAD, y)
    h = spower(sin(angle), .97)
    x = sign * width * spower(cos(angle), .91)
    if jaw:
        z = lip - .046 + (lip - bottom if h < 0 else .127) * h
    else:
        z = lip + (top - lip if h > 0 else .158) * h
    return V((x, y, z))


def _face_surface(part, jaw):
    count = 16 if part.far else 48
    profile = HEAD if part.far else interpolate(HEAD, 3)
    loops = []
    for y, w, high, lip, low in profile:
        loop = []
        for i in range(count):
            a = -tau*i/count
            h = spower(sin(a), .97)
            x = w * spower(cos(a), .91)
            # The mouth closes at a point. A full tongue depth here would push
            # the two concealed caps through the tip of the rostrum.
            closure = min(1., w * 1.79)
            if jaw:
                z = lip - .046 + h * (lip - low if h < 0 else .127*closure)
            else:
                z = lip + h * (high - lip if h > 0 else .158*closure)
            loop.append(V((x, y, z)))
        loops.append(loop)

    def tint(p, i, _j):
        if jaw:
            return blend((.37, .69, .776), LIGHT, p.z + .76)
        f = .95 - (p.z - .23) * .64
        return blend(DEEP, LIGHT, f)

    part.skin(loops, SALT if jaw else WAVE, tint=tint)


def _eye(side, sign, head, p, n):
    eye = Piece("Keeper - tidepool iris " + side, "Eye" + side, far=head.far)
    u, v = frame(n, Z)
    v *= sign
    eye.lens(p, n, (.235, .273, .127), SHADOW, count=22)
    eye.lens(p+n*.042, n, (.204, .241, .102), BONE, count=22)
    iris = p + n * .083 + v * .032
    eye.lens(iris, n, (.189, .186, .097), INK, count=22)
    eye.lens(iris+n*.03-u*.013, n, (.156, .152, .074), AMBER, count=20)
    pupil = iris+n*.055+u*.017+v*.01
    eye.lens(pupil, n, (.128, .122, .064), INK, count=22)
    eye.lens(pupil+n*.05+v*.045+u*.054, n, (.041, .045, .018), PEARL, count=12)
    if eye.far:
        return
    eye.lens(pupil+n*.049-v*.077-u*.035, n, (.018, .019, .012), PEARL, count=8)
    for j in range(9):
        a = (j-4)*.188
        d = -u*cos(a) + v*sin(a)
        eye.line([iris+n*.087+d*.105, iris+n*.064+d*.138], [.004, .001], BONE, v, sides=4, steps=1)
    lid = [p + u * (.204 * cos(i*.345)) + v * (.277*sin(i*.345)) + n*.065
           for i in range(-5, 6)]
    head.line(lid, [.012,.036,.044,.051,.053,.051,.052,.049,.043,.024,.003], MIDNIGHT, n, steps=2)


def _temple(head, side, s):
    p = V((1.198*s, -3.226, .807))
    n = V((s*.821, -.507, .21)).normalized()
    _eye(side, s, head, p, n)
    brow = [(.838*s,-3.741,.83), (1.003*s,-3.47,1.084), (1.135*s,-3.2,1.18),
            (1.38*s,-2.766,1.162), (1.542*s,-2.44,1.233), (1.766*s,-2.11,1.416)]
    head.line(brow, [.023, .092, .123, .133, .094, .004], TIDE, Z, sides=10)
    head.line([V(q)+Z*v for q,v in zip(brow,(.021,.079,.113,.119,.083,.004))],
              [.011,.037,.044,.049,.03,.001], MINT, Z)
    # A swept fan behind each cheek, high enough to read above the water.
    for j in range(3):
        h = 1.04 - j*.239
        fan = [(1.25*s,-2.948,h,.08,.04), (1.447*s,-2.68,h+.052,.153,.103),
               ((1.536+j*.035)*s,-2.33,h+.108,.19,.097),
               ((1.631+j*.066)*s,-2.028,h+.3-j*.076,.144,.061),
               ((1.775+j*.069)*s,-1.608+j*.119,h+.514-j*.108,.008,.003)]
        head.blade(fan, (BLUE, WAVE, TIDE)[j], guide=Z)
        edge = [V((x,y,z))+Z*(w*.85)+X*(s*t*.56) for x,y,z,w,t in fan]
        head.line(edge, [.013,.038,.045,.032,.003], (TIDE, MINT, SALT)[j], Z)
    for j in range(7):
        y = -3.136 + j*.158
        a = .165 + .1*sin(j*.5) + .103*j/6
        c = face_point(y, a, s)
        d = V((s, -.32+.11*j, .31)).normalized()
        r = (.036, .053, .043, .065, .034, .05, .029)[j]
        head.lens(c+d*.011, d, (r, r*.883, r*.38), BONE if j in (1,3) else MINT, count=9)
    if not head.far:
        rng = Random(115 + s)
        for _ in range(29):
            y = rng.uniform(-3.952, -3.568)
            a = rng.uniform(.074, .45)
            c = face_point(y,a,s)
            d = V((s*.53, -.94, .47)).normalized()
            r = rng.uniform(.008,.025)
            head.lens(c+d*.018, d, (r,r*.93,r*.85), rng.choice([MINT,SALT,TIDE]), count=6)


def _feelers(head, jaw, s):
    # The pale whiskers grow out from the lip and trail under the eye.
    if s == 1:
        lip = [V((x,y,z)) for y,x,_top,z,_low in HEAD[1:8]]
        lip = [V((-q.x,q.y,q.z)) for q in reversed(lip)] + [V((0,-4.067,.456))] + lip
        gold = [.037,.053,.055,.049,.048,.058,.005]
        dark = [.033,.038,.037,.037,.034,.036,.002]
        jaw.line([p-Z*.063 for p in lip],gold[::-1]+[.031]+gold,BONE,Z)
        head.line(lip,dark[::-1]+[.031]+dark,SHADOW,Z)
    jaw.line([(s*.825,-3.866,.294), (s*1.067,-3.825,.271), (s*1.368,-3.53,.136),
              (s*1.586,-3.11,.09), (s*1.727,-2.68,.158), (s*1.809,-2.495,.292)],
             [.079,.077,.061,.046,.035,.003], SALT, Z, sides=9)
    jaw.line([(s*1.048,-3.795,.247), (s*1.296,-3.534,.072), (s*1.424,-3.188,-.068),
              (s*1.551,-2.93,-.104), (s*1.679,-2.838,-.019)],
             [.047,.048,.033,.018,.001], TIDE, Z)
    if not head.far:
        for j in range(6):
            angle = -(.23+j*.232)
            rib = [face_point(y, angle-.016*i, s, True) for i, y in
                   enumerate((-3.946,-3.883,-3.65,-3.28,-2.83,-2.39,-1.96))]
            jaw.line(rib, [.002,.012,.024,.028,.025,.021,.003], WAVE, Z, sides=6)


def head(far):
    shell = Piece("Keeper - salt freckles and fins", "Head", far=far)
    jaw = Piece("Keeper - baleen folds", "Jaw", far=far)
    _face_surface(shell, False)
    _face_surface(jaw, True)
    for side, s in SIDES:
        _temple(shell, side, s)
        _feelers(shell, jaw, s)
        # Converging, swept light marks lead to a small natural star on the rostrum.
        for j in range(2):
            path = [face_point(y, a-j*.119, s) for y, a in
                    ((-3.826, 1.485), (-3.56, 1.242), (-3.28, 1.115),
                     (-3.072, 1.076), (-2.83, 1.004), (-2.56, .76))]
            shell.line(path, [.012,.047,.06,.05,.031,.003] if j==0 else
                       [.006,.019,.024,.018,.008,.002], MINT if j==0 else TIDE, Z)
    for j, (y,z,r) in enumerate(((-3.776,1.06,.089),(-3.54,1.28,.146),(-3.24,1.414,.12),(-2.957,1.524,.098))):
        n = V((0, -.72+j*.19, 1)).normalized()
        shell.scute(V((0,y,z)), n, r*1.63, r, .074, AQUA if j==1 else TIDE)


def _torso(piece, stations):
    loops = []
    for y, w, high, low in interpolate(stations, 1 if piece.far else 3):
        z = (high+low)*.5
        ring = ellipse((0,y,z), (w,high-z), 16 if piece.far else 36, X,-Z)
        loops.append(ring)

    def tint(p, _i, _j):
        if p.z < .072:
            return blend(rgb("C9DCBC"), rgb("33969C"), (p.z+.19)/.26)
        return blend(rgb("33969C"), rgb("172F5A"), (p.z-.072)/.88)
    piece.skin(loops,"Ceramic_Countershade_FFFFFF",tint=tint)


def _dorsal(part, profile, y, a, size, s, color):
    _, w, top, bottom = section(profile, y)
    c = V((s*w*cos(a),y,(top+bottom)*.5+(top-bottom)*.5*sin(a)))
    d = V((s*cos(a),.19 if y>.9 else -.02,sin(a))).normalized()
    part.scute(c+d*.021,d,size*1.43,size,size*.26,color)
    return c,d


def _scales(piece, stations, ys, factor, s):
    for j, y in enumerate(ys):
        size = (.214 - j*.005)*factor
        for i, a in enumerate((.036,.398,.749,1.08)):
            if piece.far and (i%2 or j%2):
                continue
            color = (WAVE, TIDE, BLUE, WAVE, MIDNIGHT)[(i+(j%2))%5]
            p, n = _dorsal(piece, stations, y+.132*(i%2), a, size, s, color)
            if not piece.far and (i+j)%3==0:
                piece.lens(p+n*(size*.339), n, (size*.112,size*.18,.019), MINT, count=7)


def _flipper(piece, path, s, count):
    piece.blade(path, BLUE)
    rim = [V((x,y-w*.96,z)) for x,y,z,w,_ in path]
    piece.line(rim,[max(.003, h*.54) for _,_,_,_,h in path], TIDE, Z, sides=8)
    for j in range(count):
        if piece.far and j%2:
            continue
        k = .23+j*(.64/count)
        ratio = [-.63, -.57+.44*k, -.41+.92*k, -.39+1.41*k, -.65+1.74*k, 0.]
        points = []
        for (x,y,z,w,h), t in zip(path,ratio):
            points.append((x+s*.01, y+t*w, z+h*(1-t*t)**.5))
        piece.line(points,[.005,.026,.028,.017,.011,.003],
                   MINT if j==0 else WAVE, Z, sides=5, steps=2)


def body(far):
    torso = Piece("Keeper - mantle", "Body", far=far)
    tail = Piece("Keeper - peduncle", "Tail", far=far)
    fluke = Piece("Keeper - split fluke", "Fluke", far=far)
    _torso(torso, BODY)
    _torso(tail, TAIL)
    _torso(fluke, ((3.55,.247,.318,-.024), (3.87,.37,.354,-.036),
                   (4.21,.396,.331,.029), (4.62,.346,.251,.129),(4.73,.086,.217,.177)))
    for side, s in SIDES:
        _scales(torso, BODY, [-1.68+j*.371 for j in range(10)], 1., s)
        _scales(tail, TAIL, [2.173+j*.304 for j in range(5)], .69, s)
        pec = Piece("Keeper - steering fin "+side, "Fin"+side,far=far)
        _flipper(pec, ((1.128*s,-1.336,.334,.304,.158), (1.407*s,-1.418,.297,.496,.184),
                       (1.77*s,-1.21,.186,.654,.173), (1.995*s,-.768,.141,.421,.119),
                       (2.17*s,-.29,.221,.261,.096), (2.31*s,.354,.373,.006,.004)),s,5)
        _flipper(fluke, ((.06*s,4.264,.2,.392,.126), (.429*s,4.178,.194,.547,.191),
                         (.881*s,4.182,.259,.647,.173), (1.314*s,4.419,.376,.592,.124),
                         (1.693*s,4.832,.563,.339,.079), (1.982*s,5.491,.78,.01,.004)),s,7)
    for j in range(4):
        y = 2.178+j*.364
        _, _, top, _ = section(TAIL,y)
        tail.blade([(0,y-.108,top-.07,.09,.14), (0,y+.094,top+.087,.077,.191),
                    (0,y+.344,top+.216,.043,.107), (0,y+.553,top+.257,.007,.008)],
                   TIDE if j%2 else WAVE, guide=X)
