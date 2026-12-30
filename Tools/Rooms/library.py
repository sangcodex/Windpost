"""A miniature library, vellum bindings and a writing table."""
from decor import *

JACKETS=colors("Leather","8c3327 aa5538 443635 365866 477575 465743 20534b 744135 ad783c 63504f 854634 30374d 8a572d")
PAGES=colors("Fabric","e3c69a dbc08e e2c7ac f8e1b8 cfae7c")
PAPER='Fabric_ffe7bd'
INK='Paint_372d32'
BINDINGS=colors("Fabric","c69951 f9dd92 dcaf7f d1b891 563021 e1462f")


def book(x,y,z,w=.088,d=.224,h=.306,cover=None,tipped=0,detail=True):
    with place((x,y,z),rot=(0,tipped,0)):
        c=cover or pick(JACKETS)
        box((0,.004,h*.5),(w-.011,d-.021,h-.018),pick(PAGES))
        for s in [-1,1]:
            box((s*(w*.5-.004),.0,h*.5),(.008,d,h),c)
        # A convex linen spine wraps a shallow cylinder around the page block.
        steps=6
        arc=[(w*.5*cos(t),-d*.5-.013*sin(t)) for t in [j*pi/steps for j in range(steps+1)]]
        prism([(a,b,.002) for a,b in arc],(0,0,h-.004),c)
        if not detail:
            return
        shade=pick(BINDINGS)
        for u in [.115,.805,.881]:
            box((0,-d*.5-.0138,h*u),(w*.84,.004,.0064),shade)
        if U(0,1)<.52:
            box((0,-d*.5-.014,h*.593),(w*.747,.005,h*.196),pick(PAGES))
            for j in range(2):
                box((0,-d*.5-.018,h*(.587+.038*j)),(w*U(.29,.56),.002,.004),INK)
        else:
            xsize=w*.318
            outline([(-xsize,h*.5),(0,h*.639),(xsize,h*.5),(0,h*.352)],
                    -d*.5-.014,.005,shade)
            box((0,-d*.5-.017,h*.5),(.024,.005,.021),c)


def books(start,end,y,z,depth=.23,height=.322):
    active=start
    with block("Oak library - gilt leather spines and vellum"):
        while active<end-.066:
            w=U(.067,.108)
            h=height*U(.769,1)
            d=depth*U(.85,1.05)
            if active+w>end:
                w=end-active
            if .112<end-active<.182:
                angle=-(end-active-.069)/h
                book(end-.04,y,z+.013,.065,d,h,tipped=angle)
                break
            book(active+w*.5,y+U(-.02,.02),z,w,d,h)
            active+=w+.002


def stack(p,count,width=.269,depth=.191,spin=.0):
    with place(p,spin):
        with block("Collected volumes"):
            loc=0
            for j in range(count):
                thick=U(.037,.065)
                with place((U(-.014,.012),U(-.017,.016),loc+thick*.5),U(-.12,.15)):
                    with place(rot=(0,pi*.5,0)):
                        book(.0,0,-width*.5,thick,depth,width)
                loc+=thick
            return loc


def open_book(x,y,z,scale=1.,angle=.0):
    with place((x,y,z),angle,scale):
        with block("Guest ledger - leather boards",.004):
            for s in [-1,1]:
                box((.124*s,0,.023),(.247,.343,.023),BARK,(0,-.043*s,0))
            box((0,0,.017),(.041,.347,.026),CEDAR)
        with block("Guest ledger - sewn paper leaves"):
            for s in [-1,1]:
                def leaf(u,v):
                    rise=.031*sin(pi*u*.954)-.009*sin(u*tau*.95)
                    return (.232*s*u,v,.058+rise+.004*sin(v*16))
                for i in range(12):
                    a=i/12.
                    b=(i+1)/12.
                    prism([leaf(a,-.159),leaf(b,-.159),leaf(b,.158),leaf(a,.158)],(0,0,-.036),PAPER)
                    for k in range(4):
                        p1,p2=V(leaf(a,-.16)),V(leaf(b,-.16))
                        rod(p1-UP*k*.008,p2-UP*k*.008,.0011,'Fabric_cf9e64',4)
                # Imperfect, interrupted strokes suggest hand-entered notes.
                for j in range(10):
                    v=.113-.024*j
                    for k in range(2):
                        a=.123+k*.355
                        b=a+U(.09,.307)
                        pts=[V(leaf(t,v))+UP*.002 for t in [a,(a+b)*.5,b]]
                        pipe(pts,.00127,INK,4)
                box((.109*s,.13,.089),(.049,.014,.004),ENAMEL)
            pipe([(0,.159,.064),(.009,.0,.066),(-.005,-.157,.061),(-.014,-.189,.016),
                  (-.018,-.225,.006)],.0062,RED,5)


def cabinet(name,pos,width=2.116,h=2.57,depth=.69,paint=JADE):
    with place(pos):
        with block(name+" - raised frame",.009):
            box((0,depth*.44,h*.5),(width-.13,.055,h-.127),BARK)
            for z,w,d,t,c in [(.08,width,.731,.123,BARK),(.171,width-.058,.692,.066,OAK),
                             (.561,width-.109,.681,.061,paint),(.621,width-.022,.709,.079,OAK),
                             (h-.119,width-.063,.711,.084,CEDAR),(h-.06,width,.769,.052,OAK),
                             (h-.017,width+.047,.79,.041,PINE)]:
                box((0,.0,z),(w,d,t),c)
            for s in [-1,1]:
                x=(width*.5-.083)*s
                box((x,0,h*.514),(.116,depth,h-.21),CEDAR)
                box((x,-.341,h*.51),(.123,.076,h-.283),paint)
                for z,sz in [(.27,.121),(.672,.11),(h-.182,.156)]:
                    box((x,-.352,z),(.154,.103,sz),OAK)
            for j in range(3):
                dx=(j-1)*.59
                with place((dx,-.34,.368)):
                    panel(.587,.303,.171,paint,CEDAR,.033)
        with block(name+" - crown gilding"):
            for j in range(3):
                knob(((j-1)*.59,-.352,.373),.028)
            for s in [-1.,1.]:
                p=V((s*(width*.5-.083),-.395,.68))
                for dx in [-.022,.022]:
                    rod(p+X*dx,p+X*dx+UP*(h-.931),.007,BRASS,5)
                rose((p.x,p.y-.018,h-.176),.056,6,GILT)
            for j in range(19):
                box((.101*(j-9),-.364,h-.093),(.056,.027,.058),pick([OAK,CEDAR]))
        for s in [-1.,1.]:
            with place((s*.984,-.378,.83)):
                with block(name+" - side cabriole corbels",.003):
                    for i in [-1,1]:
                        y=i*.722
                        box((0,.031,y),(.085,.063,.036),CEDAR)


def paper_roll(x,y,z,r,h,angle=.0):
    with place((x,y,z),angle):
        with block("Bound map scroll"):
            rod((0,0,0),(0,0,h),r,pick(PAGES),13)
            for j in range(4):
                radius=r*(1-.196*j)
                ring((0,0,h+.0012),radius,.0016,PINE,UP,13,4)
            turned((0,0,h*.431),[(0,r*1.048),(.03,r*1.048)],RED,13)
            ring((0,-r,.445*h),.012,.003,BRASS,FRONT,11,4)


def globe(pos,scale=1.):
    with place(pos,scale=scale):
        with block("Navigator's terrestrial globe"):
            turned((0,0,0),[(0,.119),(.022,.136),(.037,.122),(.056,.071),
                            (.071,.044),(.102,.026),(.126,.035)],GILT,15)
            with place((0,0,.241),rot=(0,.265,.14)):
                ring((0,0,0),.164,.0082,GOLD,Y,27,6)
                ring((0,0,0),.167,.006,GILT,UP,29,6)
                rod((0,0,-.175),(0,0,.193),.008,BRASS,8)
                ball((0,0,.188),.018,GOLD)
                ball((0,0,0),.147,'Ceramic_357287',23,17)
                for j in [-1,0,1]:
                    ring((0,0,.064*j),sqrt(.148**2-(.064*j)**2),.0017,GOLD,UP,29,4)
                # Irregular raised coastlines on an atlas globe.
                for j in range(51):
                    a=j*2.4
                    t=sin(j*1.736)*1.198
                    if cos(a*3+t*4)+sin(t*7+a)<.15:
                        continue
                    p=V((cos(a)*cos(t),sin(a)*cos(t),sin(t)))
                    ball(p*.143,(U(.018,.044),.008),pick(["Paint_73A15D","Paint_9BBA71"]),7,4,p)


def inkwell(x,y,z):
    with place((x,y,z)):
        with block("Quill and inkwell"):
            turned((0,0,0),[(0,.054),(.009,.059),(.055,.056),(.069,.034),
                             (.08,.032),(.083,.039),(.091,.039)],"Ceramic_1a454f",14)
            ring((0,0,.086),.039,.0034,GOLD,UP,14)
            rod((0,0,.089),(0,0,.092),.031,INK,13)
            p=V((0,0,.074))
            d=V((.108,.016,.268))
            rod(p,p+d,.0044,GOLD,7,.001)
            for s in [-1,1]:
                for j in range(12):
                    q=p+d*(.32+j*.05)
                    tip=q+V((s*.038*sin((j+1)*pi/14.),0,.047))
                    pipe([q,q.lerp(tip,.45),tip],[.0037,.007,.001],ECRU if j%3 else PINE,5)


def bankers_lamp(x,y,z,style=0):
    with place((x,y,z),rot=.125):
        with block("Reading lamp - enamel shade and pull chain"):
            turned((0,0,0),[(0,.112),(.017,.126),(.032,.105),(.046,.073),
                             (.051,.046),(.07,.024),(.336,.013),(.367,.033),(.394,.021)],BRASS,17)
            for s in [-1.,1.]:
                p=V((s*.167,-.093,.422))
                pipe(bezier((0,0,.325),(s*.161,.023,.336),(s*.169,.0,.429),p,11),
                     .008,BRASS,7)
                ball(p,.021,GOLD,9,5)
            for j in range(15):
                a=pi*j/15
                b=pi*(j+1)/15
                def arc_p(t,s):
                    return (s*.157,-.091+.114*cos(t),.389+.119*sin(t))
                prism([arc_p(a,-1),arc_p(a,1),arc_p(b,1),arc_p(b,-1)],
                      (0,0,.004),"Ceramic_227469" if style==0 else "Ceramic_bd5843")
            rod((-.119,-.085,.391),(.119,-.085,.391),.033,FIRELIGHT,13)
            for s in [-1,1]:
                pipe([(s*.159,-.091+.114*cos(a),.389+.119*sin(a)) for a in
                      [j*pi/17 for j in range(18)]],.006,BRASS,6)
                rod((-.164,-.091+s*.114,.389),(.164,-.091+s*.114,.389),.004,BRASS,6)
            for j in range(13):
                ball((-.105,-.072,.344-.012*j),.004,GOLD,6,3)
            ball((-.105,-.072,.192),(.009,.015),BRASS,8,4)


def shelves(x,style):
    y=3.146
    cabinet("Library", (x,y,0),paint=JADE if style==0 else BARK)
    with place((x,y,0)):
        with block("Library shelves",.005):
            for j in range(4):
                box((0,-.024,1.001+.362*j),(1.881,.577,.04),CEDAR)
                box((0,-.321,1.001+.362*j),(1.877,.026,.041),OAK)
        for j in range(5):
            z=.659 if j==0 else 1.022+(j-1)*.362
            mode=(j+style*3)%6
            if mode in [0,4]:
                books(-.903,.902,-.122,z,height=.298 if j==0 else .314)
            elif mode==1:
                for i in range(4):
                    stack((-.62+.401*i,-.127,z),4-i%2,.307,.194,U(-.12,.117))
            elif mode==2:
                books(-.901,-.36,-.116,z)
                books(.39,.896,-.121,z)
                globe((0,-.127,z),.69)
            elif mode==3:
                for i in range(5):
                    paper_roll(-.787+.115*i,-.134,z,.041,U(.211,.313))
                books(-.109,.902,-.121,z)
            else:
                books(-.901,.061,-.127,z)
                landscape(.436,-.075,z+.176,.517,1)
                with block("Study shelf taper"):
                    candle((.734,-.211,z),.122)


def desk(x,y):
    with place((x,y,0),pi*.5):
        with block("Study - trestles, desk and fitted drawers",.008):
            for z,w,d,t,c in [(.813,2.412,.837,.142,CEDAR),(.891,2.479,.891,.071,OAK),
                             (.942,2.519,.975,.055,PINE)]:
                box((0,0,z),(w,d,t),c)
            for s in [-1,1]:
                q=s*.879
                box((q,0,.451),(.609,.781,.672),BARK)
                box((q,0,.119),(.652,.853,.075),CEDAR)
                for j in range(3):
                    with place((q,-.392,.267+.202*j)):
                        panel(.566,.194,.043,pick(GRAIN),OAK,.021,.011)
                box((s*1.11,.374,.097),(.115,.107,.177),BARK)
            with place((0,-.429,.806)):
                panel(1.153,.111,.077,OAK,BARK,.019,.009)
        with block("Study - drawer pulls"):
            for s in [-1.,1.]:
                for j in range(3):
                    knob((s*.875,-.414,.264+j*.202))
                knob((s*.334,-.44,.81),.019)
                for dx in [-.193,.193]:
                    lathe_post((s*.879+dx,-.32,.0),.122,.06)
            box((0,.0,.975),(1.13,.642,.012),"Leather_27504A")
            for s in [-1,1]:
                box((s*.549,0,.981),(.008,.614,.003),GOLD)
                box((0,s*.306,.981),(1.098,.008,.003),GOLD)
        open_book(-.092,-.084,.981,1.237,-.119)
        inkwell(.386,-.079,.981)
        bankers_lamp(-.896,.206,.971)
        stack((.86,.137,.971),4,.376,.273,-.06)
        with block("Stationery - tied papers, pen and a ruling stick",.001):
            for i in range(5):
                box((-.895+U(-.011,.011),-.147,.975+i*.0042),(.346,.227,.004),
                    pick(PAGES),(0,0,U(-.175,.079)))
            box((.354,.239,.991),(.312,.033,.018),PINE,(0,0,.067))
            rod((.277,-.243,1.002),(.531,-.155,1.001),.0083,OXBLOOD,9)
            rod((.268,-.246,1.002),(.303,-.236,1.002),.0071,GOLD,8)
