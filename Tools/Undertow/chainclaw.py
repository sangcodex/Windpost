"""An intertidal scavenger wearing a snapped yardarm and its tangled stays."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import V, X, Y, Z, pivot
from workshop import (BONE, BRONZE, CARAPACE, CORD, F, FLAX, GILT, GOLD, INK, NAVY, OXIDE, PATENT,
                      PATINA, RED, RUBY, SEAL, SHADOW, SIDES, STEEL, TAR, TEAK, TIDE, TURQUOISE, WAX,
                      WHITE, WRECK, Enamel)

NAME = "Chainclaw"
BODY = V((0,0,.208))
LOCK = V((0,-.118,.447))
CORE = V((0,-.053,.343))


def _face(far):
    b = Enamel("Warm belly and gill plates","Body",far=far)
    b.loft([(.096,.097,.093,0,-.022),(.122,.171,.154),(.179,.225,.204),
            (.245,.221,.209),(.291,.19,.179),(.328,.116,.129),(.342,.066,.089)],
           lambda i,j:(BONE,WAX,RUBY,CARAPACE,RED,RUBY)[j],10 if far else 26,power=.906)
    for side,s in SIDES:
        eye = V((.092*s,-.197,.334))
        d = V((s*.179,-.977,.101)).normalized()
        b.line([(.077*s,-.117,.227),(.087*s,-.159,.269),eye],
               [.044,.029,.034],RUBY,sides=10)
        b.egg(eye,(.058,.052,.061),WAX,n=14)
        b.egg(eye+d*.027,(.05,.036,.052),INK,n=14)
        b.egg(eye+d*.055-X*.005*s,(.029,.011,.034),TIDE,n=12)
        b.egg(eye+d*.062-X*.006*s,(.017,.009,.025),INK,n=10)
        b.egg(eye+d*.069+V((.002,0,.017)),(.009,.005,.011),WHITE,n=8)
        b.line([eye+X*(s*.064)-Z*.009,eye+X*(s*.047)+Z*.041,
                eye+Z*.062,eye-X*(s*.044)+Z*.037],[.006,.015,.017,.004],CARAPACE,
               steps=2,sides=7)
        b.egg((s*.061,-.198,.197),(.077,.037,.034),WAX,tilt=(0,.273*s,0),n=10)
        b.line([(.061*s,-.181,.236),(.056*s,-.223,.227),(.035*s,-.236,.183),
                (.013*s,-.225,.198)],[.018,.025,.014,.004],CARAPACE)
        b.line([(.022*s,-.193,.259),(.031*s,-.24,.268),(.107*s,-.281,.256),
                (.176*s,-.317,.29),(.188*s,-.317,.354)],[.009,.008,.006,.004,.002],WAX)
        if not far:
            b.egg((.188*s,-.317,.354),(.006,.007,.011),WHITE,n=6)
            for j in range(4):
                b.scute(V((.155*s,.075-j*.043,.275)),
                        V((.47*s,0,.882)).normalized(),.045,.027,.012,
                        RUBY if not j%2 else CARAPACE,Y)
    b.egg((0,-.209,.181),(.034,.015,.021),SHADOW,n=8)
    pivot("Core",CORE,"Body")
    heart = Enamel("Soft chartreuse hinge","Core",far=far)
    heart.heart(CORE,V((0,-.307,.952)).normalized(),.081)
    for j in range(7):
        a = tau*j/7
        c = CORE+V((.111*sin(a),.109*cos(a),-.039+.024*cos(a)))
        heart.egg(c,(.023,.018,.021),TIDE if j%2 else TURQUOISE,n=8)


def _armor(far):
    pivot("Carapace",LOCK,"Body")
    p = Enamel("Salvaged keel cap","Carapace",far=far)
    p.loft([(.28,.226,.181,0,.029),(.309,.239,.192,0,.025),
            (.362,.208,.173,0,.023),(.413,.144,.133,0,.017),(.443,.092,.097),
            (.457,.037,.059)],lambda i,j:(BRONZE,STEEL,NAVY,STEEL,TAR)[j],10 if far else 24)
    for side,s in SIDES:
        for j in range(4):
            angle = .785-j*.419
            point = V((s*.219*cos(angle),.023+.189*sin(angle),.348))
            normal = V((s*.674*cos(angle),.639*sin(angle),.697)).normalized()
            p.scute(point,normal,.089,.072,.026,PATINA if j%2 else GILT,V((s*.667,.311,-.797)))
            if not far:
                p.pin(point+normal*.029,normal,.009,GOLD,.011)
        p.link([(.029*s,-.094,.433),(.108*s,-.107,.438),(.179*s,-.118,.391),
                (.222*s,-.093,.351),(.245*s,-.024,.307),(.244*s,.073,.326),
                (.194*s,.156,.376),(.128*s,.161,.434),(.047*s,.113,.463)],.011,guide=Z)
        p.shield(V((.238*s,.019,.292)),X*s,.041,BRONZE,.024)
        p.pin((.253*s,.019,.292),X*s,.018,GOLD,.01)
        if not far:
            p.line([(.061*s,.151,.38),(.11*s,.186,.339),(.161*s,.149,.319)],.011,GILT)
            p.line([(.022*s,.169,.374),(.065*s,.199,.328),(.063*s,.211,.294)],.009,STEEL)
    normal = V((0,-.703,.711)).normalized()
    p.shutter(LOCK,normal,.072)
    p.line([LOCK-normal*.017, V((0,-.052,.369))],.046,BRONZE)
    q = Enamel("Broken mast and signal rag","Carapace",far=far)
    a,b = V((.038,.076,.333)),V((-.074,.124,.667))
    q.line([a,b],[.054,.036],TEAK,smooth=False,sides=9,steps=1)
    for v in (.32,.39,.46,.789):
        q.casing(a.lerp(b,v),a.lerp(b,v+.059),.055 if v<.67 else .045,
                 CORD if v<.5 else OXIDE,count=8)
    if not far:
        for j in range(5):
            c = b+V((cos(tau*j/5)*.028,sin(tau*j/5)*.029,-.015))
            q.line([c,c-X*.019+Z*(.026+.013*(j%3))],[.012,.001],FLAX,sides=5,steps=1)
    else:
        q.line([b,b-X*.015+Z*.035],[.024,.003],FLAX,sides=5,steps=1)
    pole = a.lerp(b,.867)
    q.line([pole-X*.053,pole+X*.162+Y*.032],.013,WRECK,sides=5,steps=1)
    q.line([pole,pole+V((.092,.021,.003)),pole+V((.204,.033,-.037)),
            pole+V((.266,.094,-.051))],[(.041,.008),(.052,.006),(.044,.004),(.012,.003)],
           SEAL,Z,power=.388)
    q.line([pole+V((.034,-.006,-.013)),pole+V((.119,.023,-.061)),
            pole+V((.205,.076,-.106))],[(.019,.006),(.029,.007),(.004,.003)],PATENT,Z)
    if not far:
        q.lozenge(pole+V((.082,.007,0)),F,.027,.023,.006,BONE)
        q.line([(-.09,.123,.631),(-.196,.164,.515),(-.194,.169,.434),
                (-.141,.157,.346)],.006,CORD,sides=5)


def _legs(far):
    for side,s in SIDES:
        key = "Leg"+side
        pivot(key,(.153*s,0,.198),"Body")
        p = Enamel("Hooked rock feet "+side,key,far=far)
        for j in range(3):
            y = -.089+j*.092
            u = V((.162*s,y,.213))
            h = V((s*(.319+.029*(1-abs(j-1))),y*1.784,.227+.014*(1-abs(j-1))))
            k = V((s*(.363+.028*(1-abs(j-1))),y*2.274,.091))
            t = V((s*(.387+.039*(1-abs(j-1))),y*2.639,.004))
            p.line([u,h],[(.032,.025),(.027,.024)],RUBY,steps=1)
            p.egg(h,(.039,.036,.037),WAX,n=10)
            p.line([h,h.lerp(k,.511)+X*(.013*s),k],[.022,.033,.016],CARAPACE)
            p.line([k+Z*.01,k.lerp(t,.581),t],[.021,.016,.003],RUBY)
            if not far:
                p.line([u.lerp(h,.378),u.lerp(h,.654)],[.031,.029],CARAPACE,sides=7,steps=1)
        pivot("Fin"+side,(.134*s,.136,.199),"Body")
        p = Enamel("Swimming paddle "+side,"Fin"+side,far=far)
        p.line([(.134*s,.134,.19),(.237*s,.219,.194),(.247*s,.264,.161)],
               [.039,.031,.021],RUBY)
        p.blade([(.247*s,.25,.158,.022,.021),(.261*s,.307,.132,.061,.018),
                 (.262*s,.354,.136,.056,.014),(.259*s,.39,.163,.004,.004)],TIDE,guide=X)
        if not far:
            p.line([(.231*s,.253,.158),(.256*s,.298,.149),(.26*s,.378,.162)],
                   [.012,.007,.003],WAX)

    pivot("Tail",(0,.149,.172),"Body")
    p = Enamel("Segmented fan","Tail",far=far)
    for j in range(3):
        p.egg((0,.171+.051*j,.15+.004*j),(.113-.012*j,.069,.053),
              CARAPACE if j!=2 else WAX,power=.856,n=10)
    for j in (-1,0,1):
        p.blade([(j*.039,.307,.151,.025,.019),(j*.073,.353,.136,.053,.02),
                 (j*.097,.389,.154,.056,.017),(j*.116,.426,.173,.003,.003)],
                RUBY if j else CARAPACE,guide=X)


def _claws(far):
    for tag,s in SIDES:
        root = V((s*.156,-.104,.207))
        elbow = V((s*.329,-.178,.169))
        palm = V((s*.297,-.278,.209))
        hinge = V((s*.301,-.346,.24))
        tip = V((s*.235,-.492,.225))
        key = "Claw"+tag
        pivot(key,root,"Body")
        pivot("Tip"+tag,tip,key)
        pivot("Pincer"+tag,hinge,key)
        arm = Enamel("Shield pincer "+tag,key,far=far)
        arm.casing(root,elbow,(.041,.048),RUBY)
        arm.egg(elbow,(.061,.054,.061),WAX,n=10)
        arm.casing(elbow,palm,.067,RUBY)
        arm.egg(palm,(.124,.126,.113),CARAPACE,n=18)
        arm.line([palm+Z*.025,palm+V((s*.024,-.083,-.018)),(s*.289,-.411,.161),
                  (s*.261,-.465,.182),tip],[.087,.074,.052,.029,.004],
                 lambda i,j:CARAPACE if j<(2 if far else 7) else WAX,sides=12)
        arm.shield(palm+X*(s*.113),s*X,.056,RUBY,.028)
        arm.lozenge(palm+X*(s*.134),s*X,.037,.024,.009,WAX)
        finger = Enamel("Sickle jaw "+tag,"Pincer"+tag,far=far)
        finger.line([hinge,(.304*s,-.374,.285),(.283*s,-.43,.295),(.253*s,-.466,.276),
                     (.234*s,-.473,.246)],[.056,.049,.033,.017,.003],
                    lambda i,j:RUBY if j<(2 if far else 6) else WAX,sides=12)
        if not far:
            arm.line([(.388*s,-.303,.279),(.327*s,-.309,.315),(.269*s,-.296,.319)],
                     [.006,.012,.004],WAX)
            for j in range(3):
                u = .879+j*.318
                arm.egg((s*(.297+.12*cos(u)),-.261,.209+.112*sin(u)),(.01,.012,.008),WAX,n=8)


def sculpt(far):
    pivot("Body",BODY)
    _face(far)
    _legs(far)
    _claws(far)
    _armor(far)
