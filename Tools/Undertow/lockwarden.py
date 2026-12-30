"""A retired gate inspector still stamping the names of arriving boats."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import V, X, Y, Z, pivot
from workshop import (BONE, BRONZE, EMBER, F, FLAX, GILT, GOLD, GREEN, GULF, INK, LAMP, NAVY, OXIDE,
                      PATENT, PATINA, PEARL, PITCH, RED, RUST, SHADOW, SIDES, SILVER, STEEL, TAR,
                      TURQUOISE, WHITE, WRECK, Enamel)

NAME = "Lockwarden"
CENTRE = V((0,0,.723))
HEART = V((.098,-.248,1.088))
SHIELD = V((.221,-.478,1.037))
SWIVEL = V((-.527,-.293,.759))
BLADE = V((-.511,-.769,.319))


def _head(far):
    pivot("Head",(0,-.008,1.373),"Body")
    face = Enamel("Black tide face and inspection slit","Head",far=far)
    face.egg((0,-.012,1.496),(.228,.212,.19),TAR,power=.719,n=22)
    face.egg((0,-.214,1.497),(.17,.034,.066),SHADOW,power=.653)
    for tag,s in SIDES:
        eye = V((.068*s,-.25,1.493))
        face.egg(eye,(.041,.017,.044),EMBER,power=.654,tilt=(0,.192*s,0),n=12)
        face.egg(eye+V((-.007*s,-.013,.004)),(.021,.01,.031),WHITE,n=8)
        if not far:
            face.egg(eye+V((-.023,-.021,.022)),(.005,.004,.006),PEARL,n=6)
            face.line([(.117*s,-.241,1.532),(.087*s,-.252,1.549),(.034*s,-.252,1.537)],
                      [.008,.012,.006],RUST)
    shell = Enamel("Salt brass diving helm","Head",far=far)
    profile = [(1.54,.244,.243,0,-.033),(1.563,.272,.258,0,-.031),
               (1.59,.267,.252,0,-.029),(1.607,.232,.221,0,-.027),
               (1.673,.221,.208,0,-.018),(1.717,.172,.174,0,-.012),
               (1.739,.084,.109,0,-.004),(1.743,.066,.072)]
    bands = (RUST,GOLD,GILT,GREEN,TURQUOISE,PATINA,GILT)
    rows = shell.loft(profile,lambda i,j:bands[j],12 if far else 28,power=.938)
    if not far:
        shell.rim(rows[3],.009,BRONZE,6)
        for j in range(8):
            t = tau*j/8
            n = X*sin(t)+F*cos(t)
            shell.line([n*r+Y*y+Z*z for z,r,y in
                        ((1.607,.226,-.023),(1.673,.213,-.017),(1.717,.171,-.013),(1.739,.083,-.008))],
                       .008,GILT,steps=2,sides=5)
    shell.ring((0,0,1.772),F,(.071,.049),.017,GILT,guide=X,count=16)
    shell.casing((0,0,1.716),(0,0,1.763),.091,BRONZE)
    shell.shutter(V((0,-.252,1.634)),F,.072)
    shell.loft([(1.325,.132,.153,0,-.012),(1.38,.195,.216,0,-.023),
                (1.42,.208,.235,0,-.029),(1.448,.217,.232,0,-.024)],
               lambda i,j:(OXIDE,GREEN,BRONZE)[j],10 if far else 22)
    for tag,s in SIDES:
        side = s*X
        shell.shield(side*.225+Z*1.493,side,.088,BRONZE,.05)
        shell.shield(side*.257+Z*1.493,side,.066,GILT,.024)
        shell.shield(side*.274+Z*1.493,side,.039,OXIDE,.013)
        shell.line([side*.221+Z*1.494,side*.236+Z*1.53,side*.242+Z*1.583],
                   .022,PATINA,guide=Y)
        if not far:
            # Punched air slots; a hinged air hose turns back from each cheek.
            for j in range(3):
                front = V((s*(.061+.031*j),-.255+.013*j,1.404))
                shell.line([front-Z*.023,front+Z*.021],.009,TAR,sides=6)
            shell.line([(s*.177,-.142,1.433),(s*.235,-.174,1.392),
                        (s*.251,-.093,1.371),(s*.197,.081,1.382)],.021,OXIDE)


def _heart_and_plating(far):
    p = Enamel("Boiler and chased copper scales","Body",far=far)
    courses = [(.659,.207,.142),(.752,.246,.171),(.868,.202,.168),(.974,.275,.218),
               (1.122,.321,.23),(1.261,.343,.221),(1.314,.284,.193),(1.36,.178,.158)]
    p.loft(courses,lambda i,j:(TAR,STEEL,OXIDE,GULF,GULF,GREEN,TAR)[j],10 if far else 22,power=.89)
    for z,a,b,mat in ((.693,.235,.177,GREEN),(.778,.253,.185,BRONZE),(.828,.239,.186,GILT),
                      (1.314,.273,.211,BRONZE),(1.348,.217,.189,GOLD)):
        p.ring((0,0,z),Z,(a,b),.028,mat,count=18,sides=6)
    for j in range(3):
        for i in range(12):
            a = tau*(i+.5*(j%2))/12
            if far and i%2:
                continue
            n = X*sin(a)+F*cos(a)
            if abs(sin(a))<.57 and cos(a)>0 and j<2:
                continue
            c = V((sin(a)*(.255+.037*j),-cos(a)*(.197+.014*j),.946+.118*j))
            colour = (RUST,GILT,BRONZE,GILT,GREEN)[(j+2*i)%5]
            p.scute(c,n,.105,.103 if not far else .164,.035,colour,-Z)
            if not far:
                p.pin(c+n*.033+Z*.017,n,.011,GOLD,.016)
    p.shield(V((0,-.164,.788)),F,.081,OXIDE,.042)
    p.lozenge(V((0,-.193,.791)),F,.061,.05,.018,GOLD)
    pivot("Core",HEART,"Body")
    e = Enamel("Exposed furnace with a glass sight","Core",far=far)
    e.heart(HEART,F,.111)
    casing = Enamel("Sternum and heat pipes","Body",far=far)
    for side,s in SIDES:
        casing.line([HEART+X*(s*.093)-Z*.037, (.181*s,-.211,.979),(.211*s,-.151,.931),
                     (.201*s,-.081,.829)],.021,OXIDE)
        casing.line([(.203*s,-.091,1.302),(.138*s,-.18,1.262),(.057*s,-.242,1.24)],
                    [.041,.034,.021],GILT)
        if not far:
            casing.line([(.192*s,-.119,1.313),(.139*s,-.192,1.282),(.074*s,-.235,1.26)],
                        .008,GOLD,steps=2,sides=5)


def _register(far):
    b = Enamel("Salt-seized ledger and ticket rollers","Body",far=far)
    b.egg((0,.212,1.093),(.253,.116,.227),WRECK,power=.34)
    b.casing((-.237,.331,1.249),(.237,.331,1.249),.063,STEEL)
    b.casing((-.182,.331,1.249),(.182,.331,1.249),.068,FLAX)
    for s in (-1,1):
        b.casing((s*.183,.334,.897),(s*.183,.334,1.238),.039,GILT)
        cap = V((.219*s,.331,1.249))
        b.shield(cap,s*X,.085,BRONZE,.028)
        b.pin(cap+s*X*.015,s*X,.043,GOLD,.025)
        b.line([(.143*s,.236,1.22),(.199*s,.253,1.354),
                (.171*s,.23,1.41),(.142*s,.146,1.411)],.029,OXIDE)
    b.line([(-.169,.348,1.104),(.169,.348,1.104)],.028,TURQUOISE,Z)
    if not far:
        # Seven holes are torn into the margin of its last, unpaid mooring slip.
        for i in range(7):
            b.pin(((i-3)*.042,.397,1.261),Y,.011,INK,.009)
        b.line([(-.069,.368,1.231),(-.069,.413,1.097),(-.052,.417,.987),
                (.025,.468,.863),(.042,.48,.788)],[(.063,.007),(.072,.007),(.071,.007),
                (.066,.007),(.052,.005)],BONE,X,power=.253)
        for i in range(4):
            p = V((-.054+.007*i,.426+.005*i,1.056-.034*i))
            b.beam(p-X*.046,p+X*.031,.009,.009,RED if i==0 else PITCH)
    for i in range(2):
        x = .069+i*.031
        b.line([(x,.343,1.11),(x+.05,.401,1.05),(x+.137,.438,.935),
                (x+.132,.569,.873),(x+.205,.651,.909)],[(.028,.009),(.031,.007),
                (.026,.009),(.024,.006),(.006,.005)],RED if i==0 else PATENT,X,power=.542)


def _legs(far):
    for tag,s in SIDES:
        key = "Leg"+tag
        hip = V((s*.143,.012,.69))
        knee = V((s*.192,-.039,.405))
        pivot(key,hip)
        pivot("Shin"+tag,knee,key)
        thigh = Enamel("Leg ram "+tag,key,far=far)
        thigh.casing(hip,knee,.091,STEEL)
        thigh.casing(hip.lerp(knee,.183),hip.lerp(knee,.676),(.124,.119),GILT)
        thigh.casing(hip.lerp(knee,.403),hip.lerp(knee,.557),.128,PATINA)
        shin = Enamel("Patrol boot "+tag,"Shin"+tag,far=far)
        shin.egg(knee,(.12,.114,.113),TAR)
        shin.shield(knee+X*(.101*s),s*X,.083,BRONZE,.046)
        shin.shield(knee+X*(.13*s),s*X,.049,GILT,.021)
        x = s*.213
        shin.loft([(.117,.101,.13,x,.001),(.17,.137,.152,x,.012),(.259,.121,.123,x,.013),
                   (.367,.139,.122,x,-.012),(.433,.111,.101,s*.195,-.014)],
                  lambda i,j:(RUST,GULF,TURQUOISE,GILT)[j],8 if far else 14,power=.751)
        shin.scute(V((x,-.142,.351)),F,.141,.103,.038,GILT,-Z)
        shin.pin((x,-.184,.373),F,.024,STEEL,.013)
        shin.loft([(0,.137,.181,x,-.042),(.021,.143,.197,x,-.042),(.065,.146,.197,x,-.042),
                   (.122,.143,.193,x,-.034),(.175,.108,.131,x,-.014)],
                  lambda i,j:(TAR,OXIDE,BRONZE,GILT)[j],8 if far else 16,power=.517,soft=False)
        if not far:
            shin.ring((x,.014,.238),Z,(.126,.133),.013,GOLD,count=14)
            for i in range(-1,2):
                shin.pin((x+i*.061,-.232,.092),F,.013,GOLD,.016)


def _shield(far):
    pivot("Shield",SHIELD,"ForeL")
    b = Enamel("Detachable tide escutcheon","Shield",far=far)
    outline = [(0,.349),(.205,.304),(.282,.209),(.31,.067),(.282,-.119),
               (.176,-.236),(0,-.343),(-.176,-.236),(-.282,-.119),(-.31,.067),
               (-.282,.209),(-.205,.304)]
    profile = [(.813,-.063),(.946,-.043),(1,-.028),(1,.017),(.941,.036),
               (.894,.037),(.892,.019),(.644,.053),(.412,.072),(.1,.085)]
    rows = [[SHIELD+V((x*u,-z,h*u)) for x,h in reversed(outline)] for u,z in profile]
    mats = (OXIDE,BRONZE,GILT,GOLD,GILT,RUST,NAVY,GULF,GULF)
    b.skin(rows,lambda i,j:mats[j],soft=False)
    b.shutter(SHIELD+F*.088,F,.117)
    b.line([SHIELD+Y*.062,SHIELD+Y*.141+X*.053],.065,BRONZE)
    if not far:
        b.rim(rows[1],.011,PATINA,6)
        for i,p in enumerate(rows[4]):
            b.pin(p,F,.017,OXIDE if i%3 else GILT,.021)
        for i in range(7):
            c = SHIELD+V(((i-3)*.056,-.051,.178+.04*cos((i-3)*.611)))
            b.lozenge(c,F,.041 if i==3 else .032,.018,.011,LAMP if i==3 else GOLD)
    for s in (-1,1):
        b.line([SHIELD+V((x*s,-depth,z)) for x,depth,z in
                ((.228,.053,.076),(.203,.052,-.068),(.129,.056,-.155),(.022,.062,-.222))],
               [.009,.021,.016,.005],GILT,F)
        b.line([SHIELD+V((x*s,-depth,z)) for x,depth,z in
                ((.189,.048,-.022),(.122,.071,-.097),(.047,.071,-.132))],
               [.006,.012,.004],TURQUOISE,F)


def _anchor(far):
    pivot("Anchor",SWIVEL,"ForeR")
    pivot("HookTip",BLADE,"Anchor")
    p = Enamel("Anchor spindle and horn","Anchor",far=far)
    p.egg(SWIVEL,(.119,.119,.119),TAR)
    p.shield(SWIVEL-X*.092,-X,.074,BRONZE,.058)
    p.shield(SWIVEL-X*.126,-X,.048,GILT,.018)
    p.pin(SWIVEL-X*.136,-X,.024,STEEL,.013)
    end = V((-.523,-.489,.285))
    p.casing(SWIVEL,end,(.079,.069),OXIDE)
    for f,r,mat in ((.274,.091,GILT),(.657,.083,PATINA),(.838,.086,GILT)):
        p.casing(SWIVEL.lerp(end,f-.05),SWIVEL.lerp(end,f+.05),r,mat)
    axle = V((-.52,-.332,.612))
    p.casing(axle-X*.183,axle+X*.183,.037,STEEL)
    for s in (-1,1):
        p.egg(axle+X*(s*.177),(.05,.047,.051),GILT,n=10)
    p.line([(-.516,-.232,.412),(-.516,-.293,.268),(-.516,-.441,.222),
            (-.516,-.627,.217),(-.516,-.72,.279),BLADE],
           [(.024,.011),(.060,.05),(.078,.082),(.061,.081),(.034,.058),(.007,.008)],
           lambda i,j:SILVER if j>=(3 if far else 10) else OXIDE,X,
           power=.575,smooth=False,sides=10)
    for s in (-1,1):
        a = X*s
        p.blade([(-.523,-.46,.263,.077,.083),(-.523+.114*s,-.492,.22,.086,.073),
                 (-.523+.179*s,-.535,.289,.059,.042),(-.523+.199*s,-.553,.318,.089,.071),
                 (-.523+.226*s,-.579,.378,.072,.067),(-.523+.257*s,-.604,.497,.006,.007)],
                lambda i,j:SILVER if j>=(3 if far else 9) else STEEL,guide=Y)
        if not far:
            p.line([(-.523+.042*s,-.539,.226),(-.523+.149*s,-.574,.249),
                    (-.523+.212*s,-.586,.343)],.011,GILT,sides=6)
    p.shield(V((-.516,-.518,.377)),F,.078,GILT,.148)
    p.shield(V((-.516,-.597,.377)),F,.057,OXIDE,.024)
    p.lozenge(V((-.516,-.613,.377)),F,.049,.028,.012,EMBER)


def _arms(far):
    for side,s in SIDES:
        shoulder = V((s*.378,0,1.237))
        elbow = V((s*.464,-.067,.936))
        wrist = SWIVEL if s<0 else V((.356,-.32,.998))
        key = "Arm"+side
        pivot(key,shoulder,"Body")
        pivot("Fore"+side,elbow,key)
        p = Enamel("Overlapping storm scales "+side,key,far=far)
        p.casing(shoulder,elbow,.099,STEEL)
        p.casing(shoulder.lerp(elbow,.489),shoulder.lerp(elbow,.782),.116,BRONZE)
        p.egg(shoulder,(.175,.177,.157),NAVY,power=.819)
        p.egg(shoulder+Z*.072,(.183,.181,.129),PATINA,power=.827)
        for i in range(6):
            a = pi*(i/5-.5)
            n = V((s*cos(a),sin(a),0))
            c = shoulder+n*.17+Z*.044
            p.scute(c,n,.14,.071,.037,RUST if i%2 else GILT,-Z)
            if not far:
                p.pin(c+n*.039,n,.014,GOLD,.019)
        p.ring(shoulder+Z*.142,Z,.149,.019,GILT,count=16)
        p.shield(shoulder+Z*.182,Z,.072,BRONZE,.043)
        n = X*s
        b = Enamel("Joint and counterweight "+side,"Fore"+side,far=far)
        b.egg(elbow,(.108,.107,.112),OXIDE)
        b.shield(elbow+n*.094,n,.082,GILT,.062)
        b.shield(elbow+n*.125,n,.047,NAVY,.014)
        b.pin(elbow+n*.136,n,.021,GOLD,.012)
        b.casing(elbow,wrist,(.084,.104),GULF)
        for f,mat in ((.31,GILT),(.64,BRONZE),(.844,GOLD)):
            b.casing(elbow.lerp(wrist,f-.076),elbow.lerp(wrist,f+.094),.113,mat)
        if s>0:
            b.egg(wrist,(.106,.11,.117),OXIDE,power=.718)
        if not far:
            b.line([elbow+n*.022+Z*.066,elbow+n*.083+Z*.092+F*.077,
                    wrist+n*.081+Z*.066,wrist+n*.057],.021,BRONZE)
    _anchor(far)
    _shield(far)


def sculpt(far):
    pivot("Body",CENTRE)
    _heart_and_plating(far)
    _register(far)
    _head(far)
    _legs(far)
    _arms(far)
