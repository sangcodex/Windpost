"""Railway signs and the passenger's keepsake. Vertical axes are Blender Z."""
from math import cos, sin, tau, pi

from geo import (X, Y, UP, FRONT, V, ring, rod, turned, box, pipe, beam, ball,
                 block, place, outline, bezier, pivot, locator, path_xz)
from palette import BRASS, GOLD, BRONZE, DARK_GOLD, GLOW, CEDAR
from ornaments import (TEAL, JUNIPER, DEEP, CREAM, CARMINE, RUBBER, CUIR, TAR, CLEAN, COPPER, FIRE,
                       TAIL, MINT, rounded, cap, stud, star, wings, letter, bell, lens)


def gate_columns():
    with block('Tapered tower legs'):
        for s in (-1,1):
            p = X*1.475*s
            turned(p,[(-.14,.094),(.214,.094),(.234,.083),(.255,.067),(.477,.068),
                      (.53,.052),(2.48,.049),(2.536,.068),(2.901,.068),
                      (3.0,.075),(3.164,.072),(3.193,.057)],JUNIPER,12)
            for z,r in ((.075,.093),(.476,.078),(.532,.065),(2.491,.065),
                        (2.557,.078),(2.88,.089),(3.165,.089)):
                turned(p,[(z-.032,r*.83),(z-.018,r),(z+.017,r),(z+.031,r*.83)],BRASS,10)
            for t in (-1,1):
                q = p+Y*.048*t
                rod(q+UP*.526,q+UP*2.501,.009,COPPER,6)
                for i in range(4):
                    box(q+UP*(1.335+i*.102),(.039,.021,.048),FIRE if i==3 else BRASS,(0,pi*.25,0))
                for z in (.328,2.715):
                    stud(q+Y*.022*t+UP*z,Y*t,.025,GOLD)
            turned(p,[(3.179,.055),(3.239,.074),(3.344,.079),(3.384,.027)],GLOW,8,smooth=False)
            for j in range(4):
                a = tau*j/4
                q = p + (X*cos(a)+Y*sin(a))*.072
                rod(q+UP*3.211,q+UP*3.357,.009,BRONZE,5)
            turned(p,[(3.33,.081),(3.354,.091),(3.37,.09),(3.423,.039),
                      (3.471,.026),(3.523,.006)],DEEP,10)
            ring(p+UP*3.359,.086,.007,BRASS,UP,10,4)


def lintel():
    with block('Bowed girder and gilt fillet'):
        for s in (-1,1):
            a = bezier((s*1.475,0,2.898),(s*1.082,0,3.351),
                       (s*.78,0,3.556),(0,0,3.556),15)
            b = bezier((s*1.475,0,3.127),(s*1.111,0,3.702),
                       (s*.512,0,3.813),(0,0,3.813),15)
            path_xz(a,.097,.123,JUNIPER)
            path_xz(b,.074,.093,TEAL)
            pipe([p+UP*.031 for p in b],.016,DARK_GOLD)
            for t in (-1,1):
                pipe([p + Y*t*.062 for p in a],.014,BRASS,6)
            for i in range(5):
                j = i*2
                rod(a[j],b[j+1],.018,BRONZE,6)
                rod(b[j+1],a[j+2],.017,DARK_GOLD,6)
                for t in (-1,1):
                    stud(a[j]+t*Y*.066,t*Y,.027,CLEAN)
            for z in (3.001,3.105):
                pipe(bezier((s*1.446,0,z),(s*1.219,0,z-.171),
                     (s*1.134,0,z+.03),(s*1.274,0,z+.062),9),.016,BRONZE,6)
            pipe(bezier((s*1.47,0,2.948),(s*1.089,0,2.953),
                 (s*.964,0,3.207),(s*.881,0,3.312),12),.016,BRASS,6)
            stud((s*1.254,-.013,3.036),FRONT,.031,GOLD)
            stud((s*1.254,.013,3.036),Y,.031,GOLD)
            for i in range(4):
                with place((s*(.901-.118*i),0,3.116+.056*i)):
                    rod((0,0,.204),(0,0,-.027),.008,BRASS,6)
                    turned((0,0,0),[(.094,.011),(.14,.022),(.175,.019),(.197,.009)],BRONZE,7)
                    ball((0,0,.009),.016,GOLD,7,3)
                    turned((0,0,0),[(-.162,.003),(-.039,.043),(.009,.005)],
                           GLOW if i==0 else MINT,6,smooth=False)
                    ring((0,0,-.04),.041,.005,DARK_GOLD,UP,6,4)


def gate():
    gate_columns()
    lintel()
    p = V((0,0,3.633))
    locator('Lens',p)
    with block('Gate lantern housing and suspension hook'):
        turned(p,[(-.133,.321),(-.108,.38),(-.068,.41),(.068,.41),
                  (.108,.38),(.133,.321)],DEEP,32,FRONT)
        turned(p,[(-.442,.066),(-.397,.079),(-.371,.059),(-.31,.037)],BRASS,10)
        rod(p-Y*.102-UP*.422,p+Y*.102-UP*.422,.019,BRONZE)
        turned(p,[(.39,.038),(.422,.061),(.441,.056),(.494,.025)],BRASS,10)
        ball(p+UP*.508,.064,GLOW,12,6)
        ring(p+UP*.508,.092,.012,GOLD,FRONT,18,6)
        for i in range(12):
            a = i*pi/6
            q = p+V((cos(a)*.386,0,sin(a)*.386))
            stud(q-Y*.107,FRONT,.017,GOLD)
            stud(q+Y*.107,Y,.017,GOLD)
    for rotation in (0,pi):
        with place(p,rot=rotation):
            with block('Milky transom glazing and four stamps'):
                rod((0,-.118,0),(0,-.144,0),.315,GLOW,32)
                ring((0,-.131,0),.322,.024,BRASS,FRONT,32,6)
                ring((0,-.095,0),.388,.009,COPPER,FRONT,32,5)
                outline(rounded(.468,.304,.021),-.149,.018,DEEP)
                outline(rounded(.457,.291,.017),-.158,.009,DARK_GOLD)
                for i in range(4):
                    with place(rot=(0,i*pi*.5+pi*.25,0)):
                        star(0,-.152,.252,.035,GOLD,.008)
                for s in (-1,1):
                    rod((s*.29,-.13,.025),(s*.835,-.037,.051),.021,BRONZE,6)
            wings((0,-.146,-.03),1.784,.614,.301,.026,3)
            letter((0,-.167,0),1.14)
    with pivot('Bell',(0,0,3.211)):
        bell((0,0,3.081),1.171)


def base():
    with block('Oak plinth and gearbox'):
        cap((0,0,.038),(.817,.696,.094),.044,CEDAR)
        cap((0,0,.104),(.781,.666,.062),.037,BRONZE)
        cap((0,0,.146),(.732,.618,.055),.034,JUNIPER)
        cap((0,0,.182),(.712,.603,.025),.033,DARK_GOLD)
        cap((0,0,.21),(.698,.593,.044),.033,TEAL)
        for s in (-1,1):
            for t in (-1,1):
                stud((s*.314,t*.258,.232),UP,.027,CLEAN)
                for i in range(3):
                    box((s*.271-i*s*.047,t*.312,.146),(.021,.016,.052),
                        CARMINE if i==1 else CREAM,(0,.38,0))
        for i in range(-2,3):
            box((.118,i*.065,.237),(.132,.033,.013),JUNIPER)
    with block('Gearbox axle and pull rods'):
        rod((-.292,0,.372),(.047,0,.372),.041,TAR,14)
        turned((.041,0,.372),[(0,.067),(.067,.053),(.147,.043)],COPPER,9,X)
        for s in (-1,1):
            pipe([(.25,.202*s,.216),(.25,.228*s,.246),(.204,.239*s,.273),
                  (.133,.237*s,.284),(.078,.201*s,.296),(.078,.044*s,.377)],.018,COPPER,8)
            p = X*(-.166+s*.095)
            turned(p,[(.218,.063),(.34,.031),(.395,.032)],JUNIPER,9)
            for y in (-.201,.201):
                beam(p+V((0,y,.219)),p+V((0,0,.371)),.051,DARK_GOLD,.051)
            turned(p+UP*.379,[(-.038,.069),(.018,.079),(.053,.069)],BRONZE,12,X)
            stud(p+UP*.379+X*.049,X,.041,CLEAN)
            with place(p+UP*.372,rot=pi*.5):
                pts = [V((.359*sin(a),0,.359*cos(a)))
                       for a in ((i/9.-1)*.801 for i in range(19))]
                path_xz(pts,.067,.033,TEAL)
                for i in (0,18):
                    low = V((.112*(i/9-1),0,-.091))
                    beam(low,pts[i],.042,BRONZE)
                    rod(low-Y*.035,low+Y*.035,.037,DARK_GOLD,9)
                    ball(pts[i],.044,BRASS,8,4)
                path_xz([(-.125,0,-.075),(0,0,-.051),(.125,0,-.075)],.035,.046,BRONZE)
                for j in (-1,1):
                    beam((0,0,.024),pts[9+5*j],.023,DARK_GOLD)
                for i,v in enumerate(pts):
                    n = v.normalized()
                    rod(v+n*.031,v+n*(.056 if i%3==0 else .043),
                        .011,CREAM if i!=9 else TAIL,5)
                for sign in (-1,1):
                    pipe([v+Y*.017*sign for v in pts],.007,BRASS,5)


def throw_lever():
    p = V((-.166,0,.372))
    with pivot('Lever',p), place(p):
        with block('Selector and locking dog'):
            rod(-X*.082,X*.082,.062,BRASS,10)
            turned((0,0,0),[(0,.045),(.084,.043),(.135,.027),(.53,.023),
                            (.572,.036)],CARMINE,12)
            turned((0,0,0),[(.068,.046),(.096,.049),(.132,.036)],BRASS,12)
            turned((0,0,0),[(.526,.041),(.54,.05),(.563,.05),(.566,.041)],BRASS,12)
            turned((0,0,0),[(.556,.045),(.578,.052),(.742,.047),(.776,.059),
                            (.805,.037)],RUBBER,12)
            turned((0,0,0),[(.756,.051),(.779,.061),(.807,.047),(.83,.026)],BRASS,12)
            for i in range(7):
                ring((0,0,.595+.021*i),.048,.004,CUIR,UP,12,4)
            for i in range(3):
                ring((0,0,.461-.052*i),.027,.009,CREAM,UP,12,5)
            rod((0,-.042,.163),(0,-.042,.501),.009,CLEAN,8)
            ring((0,0,.159),.037,.015,TAR,UP,12,6)
            pipe([(0,-.02,.509),(0,-.084,.509),(0,-.112,.534),(0,-.125,.629),
                  (0,-.109,.686)],.015,BRASS,8)
            rod((-.035,-.078,.521),(.035,-.078,.521),.019,BRONZE,9)
            stud((.039,-.078,.521),X,.012,CLEAN)


def pointer():
    origin = V((.191,0,.973))
    with block('Target shaft and escapement'):
        p = X*.191
        turned(p,[(.22,.122),(.281,.115),(.332,.084),(.434,.076),(.461,.047),
                  (1.124,.045),(1.211,.075),(1.247,.071)],JUNIPER,12)
        for z,r in ((.278,.121),(.452,.081),(.677,.062),(.743,.065),(1.209,.078)):
            turned(p,[(z-.021,r*.88),(z-.011,r),(z+.011,r),(z+.021,r*.88)],BRASS,12)
        turned(p,[(.483,.055),(.633,.055)],CARMINE,10)
        for i in range(3):
            ring(p+UP*(.513+i*.046),.055,.005,CREAM,UP,10,4)
    with pivot('Target',origin),place(origin):
        with block('Enamel split target',.006):
            path = [(-.194,-.106),(.042,-.106),(.042,-.169),(.216,0),(.042,.169),
                    (.042,.106),(-.194,.106),(-.148,0)]
            outline(path,0,.085,BRASS)
            for s in (-1,1):
                outline([(a*.928,b*.873) for a,b in path],s*.045,.018,
                        JUNIPER if s==1 else CARMINE)
        with block('Reflective arrow tips'):
            for s in (-1,1):
                outline([(-.083,-.023),(.061,-.023),(.061,-.097),(.161,0),(.061,.097),
                         (.061,.023),(-.083,.023)],s*.055,.009,MINT if s==1 else FIRE)
                stud((-.112,.057*s,0),Y*s,.017,BRASS)
    with place((.191,0,1.371)):
        locator('Lens',(0,0,0))
        with block('Turnout signal lantern'):
            turned((0,0,0),[(-.158,.064),(-.13,.123),(-.115,.136),(-.09,.123),
                            (.092,.123),(.116,.134),(.139,.128),(.16,.081)],DEEP,12)
            for i in (-1,1):
                ring((0,0,.111*i),.124,.012,BRASS,UP,12,5)
            turned((0,0,0),[(.145,.093),(.167,.13),(.184,.132),(.225,.04),
                             (.261,.028),(.274,.017)],TEAL,12)
            ring((0,0,.179),.127,.008,GOLD,UP,12,5)
            ring((0,0,.311),.057,.012,BRONZE,FRONT,12,6)
        for i in range(4):
            with place(rot=i*pi*.5):
                lens((0,-.149,0),.086,(MINT,FIRE,FIRE,MINT)[i],DARK_GOLD,14)


def switch():
    base()
    throw_lever()
    pointer()


def wing_pin():
    """The pin is worn at authored metre scale with the anchor on the cloth."""
    with block('Brooch backplate and raised enamel'):
        rod((0,0,0),(0,-.009,0),.038,BRONZE,28)
        turned((0,0,0),[(.007,.041),(.011,.044),(.013,.043),(.018,.039)],BRASS,32,FRONT)
        rod((0,-.016,0),(0,-.021,0),.038,JUNIPER,28)
        ring((0,-.02,0),.037,.0028,GOLD,FRONT,28,6)
        for s in (-1,1):
            star(0,-.016,s*.041,.015,GOLD,.005)
            star(0,-.019,s*.041,.01,CARMINE,.003)
            for t in (-1,1):
                stud((s*.024,-.0215,t*.023),FRONT,.0026,GOLD)
            outline([(s*.027,.009),(s*.047,.007),(s*.044,-.016),
                     (s*.042,-.02),(s*.031,-.022)],-.009,.005,DARK_GOLD)
        outline(rounded(.063,.041,.003),-.022,.0038,DARK_GOLD)
        for i in range(6):
            a = (i-2.5)*.301
            stud((.028*sin(a),-.021,.028*cos(a)),FRONT,.0018,CREAM)
    wings((0,-.011,0),.208,.074,.062,.0063)
    letter((0,-.0247,0),.157)
    with block('Wax bezel seat'):
        rod((0,-.024,-.004),(0,-.032,-.004),.0066,DARK_GOLD,12)
    with block('Raised wax and brass centre'):
        ring((0,-.031,-.004),.0066,.0012,GOLD,FRONT,14,6)
        ball((0,-.0325,-.004),(.0049,.0035),CARMINE,13,6,FRONT)
