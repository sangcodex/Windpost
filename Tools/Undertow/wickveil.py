"""A small luminous hydrozoan that mirrors the missing street lamps."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import V, X, Y, Z, pivot
from workshop import (AQUA, F, INK, LAMP, LIGHTNING, MIDNIGHT, MINT, PEARL, SIDES, TIDE, VIOLET,
                      WHITE, Enamel)

NAME = "Wickveil"
BODY = V((0,0,.509))
CORE = V((0,-.141,.453))
CROWN = V((0,0,.598))
STING = V((.052,-.251,.027))
IRIS = "Ceramic_Lilac_987AD8"
RAY = "Eye_Lagoon_42BCD1"
AZURE = "Ceramic_Blueglass_4262BF"
AUBERGINE = "Ceramic_VioletInk_472D79"
FROST = "Glow_Moon_9AD7FF"
SEED = "Glow_Pollen_FCB54C"
TULIP = "Ceramic_Heather_BB569E"
PEACH = "Ceramic_Coral_F58794"
PALE = "Ceramic_Sky_ACE4EF"


def _point(t,r,z,w=0.):
    a = cos(t*7)
    return V(((r-.012*w*a)*sin(t),-(r-.012*w*a)*cos(t),z+w*(.027*a-.004*cos(t*14))))


def _umbrella(far):
    pivot("Bell",CROWN,"Body")
    p = Enamel("Hood with seven vaulted ribs","Bell",far=far)
    profile = ((.141,.575,.05),(.251,.594,.62),(.338,.567,.94),(.369,.549,1),
               (.388,.561,1),(.366,.593,.963),(.367,.611,.892),(.364,.627,.804),
               (.363,.651,.716),(.348,.713,.497),(.31,.766,.231),(.25,.817,.179),
               (.154,.866,.067),(.073,.889,.011),(.019,.9,0))
    mats = (VIOLET,TULIP,PEACH,WHITE,IRIS,AUBERGINE,MINT,AZURE,AZURE,
            AZURE,AZURE,RAY,TIDE,PALE)
    n = 21 if far else 56
    rows = [[_point(i*tau/n,*row) for i in range(n)] for row in profile]

    def tint(v,i,j):
        # Opaque pigment: a light pool gathers beneath each rib.
        k = .5+.5*cos(i*tau*7/n)
        high = .77+.23*k
        return (high*(.78 if j<10 else 1.),high,.87+.13*k)

    p.skin(rows,lambda i,j:mats[j],tint=tint)
    if not far:
        p.rim(rows[4],.005,LIGHTNING,5)
        p.rim(rows[6],.006,VIOLET,5)
        p.rim(rows[9],.003,RAY,4)
    for j in range(7):
        a = j*tau/7
        v = X*sin(a)+F*cos(a)
        path = [_point(a,r+.002,z+.003,w) for r,z,w in profile[8:]]
        p.line(path,[.007,.009,.008,.009,.007,.004,.002],RAY,guide=Z,sides=5,steps=2)
        n0 = (v+Z*.39).normalized()
        mid = _point(a,.353,.711,.497)
        p.lozenge(mid,n0,.071,.04,.013,AUBERGINE)
        p.lozenge(mid+n0*.015,n0,.054,.028,.009,SEED if not j else LIGHTNING)
        p.lens(_point(a,.374,.607,.92),v,(.021,.033,.013),LAMP,guide=Z,count=8)
        if not far:
            for s in (-1,1):
                sweep = [_point(a+s*k,r+.005,z,w) for k,r,z,w in
                         ((.014,.363,.651,.716),(.181,.334,.74,.387),(.31,.274,.802,.192),
                          (.307,.221,.839,.129),(.134,.17,.865,.087))]
                p.line(sweep,[.004,.006,.009,.007,.003],PALE,guide=Z,steps=2,sides=5)
                for k in range(3):
                    h = a+s*(.159+k*.086)
                    c = _point(h,.363-.007*k,.68+.018*k,.6)
                    p.egg(c,(.008,.008,.008),FROST,n=6)
    p.egg((0,0,.885),(.068,.068,.023),AQUA,n=16)
    p.egg((0,0,.903),(.035,.035,.017),SEED,n=12)


def _mantle(far):
    p = Enamel("Blue mantle and lamp bracket","Body",far=far)
    p.loft([(.367,.071,.071),(.396,.138,.133),(.469,.195,.157),(.532,.214,.186),
            (.583,.195,.18),(.643,.116,.128)],
           lambda i,j:(VIOLET,MIDNIGHT,AUBERGINE,VIOLET,IRIS)[j],10 if far else 26)
    for side,s in SIDES:
        n = V((.492*s,-.87,0))
        c = V((.099*s,-.143,.494))
        p.lens(c,n,(.039,.029,.018),INK,guide=Z,count=14)
        p.lens(c+n*.015,n,(.027,.019,.008),LIGHTNING,guide=Z,count=12)
        p.lens(c+n*.021+Z*.003,n,(.017,.011,.006),MIDNIGHT,guide=Z,count=8)
        p.lens(c+n*.029+Z*.013,n,(.007,.006,.004),PEARL,guide=Z,count=6)
        if not far:
            for j in range(3):
                a = .777+.136*j
                p.lens((.189*s*sin(a),-.158*cos(a),.467-.006*j),
                       V((s*sin(a),-cos(a),0)),(.007,.012,.004),PEACH,guide=Z,count=8)
    pivot("Core",CORE,"Body")
    h = Enamel("Amber discharge cell","Core",far=far)
    h.heart(CORE,V((0,-.921,-.388)).normalized(),.06)
    if not far:
        for j in range(7):
            a = tau*j/7
            v = X*sin(a)+F*cos(a)
            p.egg(v*.083+Z*.381,(.022,.021,.026),RAY,n=8)


def _tendrils(far):
    # The vane bends in the direction of travel while its trailing filament
    # carries the brightest charge. Only the narrow emitter reaches the water.
    for i,tag in enumerate(("F","R","B","L")):
        a = -pi*.5*i
        outward = X*sin(a)+F*cos(a)
        cross = X*cos(a)+Y*sin(a)
        anchor = outward*.038+Z*.38 if tag=="F" else outward*.149+Z*.504
        key = "Tendril"+tag
        pivot(key,anchor,"Body")
        p = Enamel("Folded ribbon "+tag,key,far=far)
        tip = (.025,.064,.043,.08)[i]
        curl = (-1 if i==1 else 1)
        profile = [(.507,.145,-.012,.041,.058),(.447,.164,.022,.052,.054),
                   (.346,.209,.044,.039,.047),(.265,.207,-.018,.032,.034),
                   (.169,.184,-.039,.029,.031),(.078+tip,.215,.013,.014,.016),
                   (tip,.251,.052,.004,.004)]
        if tag=="F":
            profile[:4] = [(.392,.031,-.011,.041,.039),(.311,.06,.024,.041,.032),
                           (.253,.114,.051,.037,.035),(.207,.169,-.002,.033,.029)]
        path = [outward*r+cross*(x*curl)+Z*z for z,r,x,w,h in profile]
        widths = [(w,h) for z,r,x,w,h in profile]
        # Paint the conductor on the ribbon itself so it follows the tight
        # bend above the stinger without lifting away or dipping under it.
        palette = (VIOLET,IRIS,AUBERGINE,IRIS,TULIP,PEACH)
        def stripes(k,j):
            if k==(1 if far else 3):
                return LIGHTNING
            return palette[j if far else j//3]
        p.sweep(path,widths,stripes,n=6 if far else 14,steps=1 if far else 3,guide=cross)
        p.egg(path[-1],(.018,.018,.021),SEED,n=10)
        if not far:
            for s in (-1,1):
                edge = [v+cross*s*w*.824 for v,(w,h) in zip(path,widths)]
                p.line(edge,[.008,.009,.008,.005,.003,.003,.001],PALE,outward,sides=5)
            narrow = [outward*r+cross*x+Z*z for r,x,z in
                      ((.077,.11,.414),(.095,.111,.338),(.151,.119,.293),
                       (.143,.093,.206),(.149,.137,.142),(.16,.153,.117))]
            p.line([anchor,*narrow],[.007,.009,.008,.008,.006,.005,.002],PALE,cross)
            p.egg(narrow[-1],(.009,.01,.021),LIGHTNING,n=8)
        if tag=="F":
            pivot("Sting",STING,key)


def sculpt(far):
    pivot("Body",BODY)
    _umbrella(far)
    _mantle(far)
    _tendrils(far)
