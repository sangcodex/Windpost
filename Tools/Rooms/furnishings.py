"""A velvet settlement and alternate occupational furniture plans."""
from library import *


def rounded(v,k):
    return (-1 if v<0 else 1)*abs(v)**k


def cushion(center,w,d,h,shade,piping,turned_z=0):
    with place(center,turned_z):
        rows=[]
        for j in range(11):
            angle=pi*((j+.095)/10.19-.5)
            xfactor=rounded(cos(angle),.38)
            z=rounded(sin(angle),.49)
            row=[]
            for i in range(26):
                a=tau*i/26.
                x=rounded(cos(a),.38)
                y=rounded(sin(a),.41)
                creases=.031*sin(5*a+.48*j)**5*((1-x*x)+.21)
                row.append((x*w*.5*xfactor,y*d*.5*(xfactor+creases),h*.5*z))
            rows.append(row)
        sweep(rows,shade)
        pipe(rows[6],.0065,piping,5,closed=True)


def sofa(style):
    x,y=3.17,.24
    muted,deep,tone,accent,border=[
        ("Fabric_486d61","Fabric_315c58","Fabric_557f6c","Fabric_bb5640","Fabric_d7b165"),
        ("Fabric_a84932","Fabric_6e3229","Fabric_c8583c","Fabric_345569","Fabric_efbc6d"),
        ("Fabric_356076","Fabric_2c4d63","Fabric_38778b","Fabric_c28741","Fabric_fce6b8")
    ][style]
    with place((x,y,0),-pi*.5):
        locator("Seat",(0,-.14,.49))
        with block("Settee - plinth, fluted legs and arms"):
            for s in [-1.,1.]:
                for h in [-1.,1.]:
                    lathe_post((.963*s,.342*h,.0),.225,.069,BARK)
                lathe_post((1.012*s,-.385,.226),.497,.067,OAK)
                lathe_post((1.017*s,.335,.215),.696,.067,CEDAR)
                turned((1.012*s,-.385,.678),[(0,.062),(.016,.078),(.044,.063)],BRASS,12)
                ball((1.012*s,-.385,.717),.053,PINE,12,6)
                side=bezier((1.01*s,-.407,.665),(.976*s,-.179,.646),
                            (1.01*s,.146,.74),(1.011*s,.349,.928),13)
                pipe(side,.065,CEDAR,11)
                pipe([p+UP*.022-X*.057*s for p in side],.008,BRASS,6)
                rod((1.005*s,-.322,.299),(1.005*s,-.322,.626),.014,BRONZE)
                rose((1.001*s,-.43,.409),.066,6,GOLD)
        with block("Settee - undercarriage",.018,2):
            box((0,0,.218),(2.137,.874,.11),CEDAR)
            box((0,-.006,.284),(2.077,.866,.051),OAK)
            for s in [-1,1]:
                box((s*.989,-.064,.43),(.109,.738,.307),BARK)
        with block("Settee - upholstery, bolsters and buttons"):
            for i in range(3):
                cushion(((i-1)*.598,-.071,.393),.606,.786,.179,
                        tone if i==1 else muted,border)
            for s in [-1,1]:
                cushion((.965*s,-.039,.514),.164,.719,.294,deep,border)
                with place((s*.666,.094,.64),rot=(.05,s*.308,.217*s)):
                    cushion((0,0,0),.401,.212,.428,accent,ECRU)
                    for j in range(4):
                        a=j*pi*.5+.25*pi
                        ball((.078*cos(a),-.118,.078*sin(a)),.0125,border,8,4)
                    rose((.0,-.116,.0),.076,8,border)
            with place((0,.339,.654),rot=(-.152,0,0)):
                cushion((0,.0,0),1.988,.325,.744,deep,border)
                for row in range(2):
                    for j in range(7-row):
                        q=V((-.771+j*.257+row*.128,-.162,-.012+.167*row))
                        ball(q,.018,border,8,4)
                        for s in [-1,1]:
                            rod(q,q+V((.128*s,.016,.083)),.003,muted,5,.001)
            for s in [-1,1]:
                scroll(.14*s,-.441,.211,.512,.073,s,GILT,.006)
            # Twin braided piping strips beneath the seat.
            for h in [.201,.235]:
                rod((-1.04,-.445,h),(1.04,-.445,h),.005,BRASS,6)
        with block("Settee - hanging fringed blanket"):
            trail=[(-.533,.49),(-.362,.492),(.019,.493),(.117,.558),(.189,.68),(.238,.839),
                   (.303,.993),(.419,1.021),(.472,.911),(.496,.708)]
            rows=[]
            for j,(yp,zp) in enumerate(trail):
                rows.append([V((-.802+i*.028,yp+.015*sin(i*.63),zp+.014*cos(i*.88))) for i in range(11)])
            for j in range(len(rows)-1):
                for i in range(10):
                    face([rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]],
                         border if i in (1,8) else accent,True)
            for p in rows[0]:
                rod(p,p-UP*U(.109,.15)+X*.01,.005,ECRU,5)


def tea(x,y,z,scale=1.):
    with place((x,y,z),scale=scale):
        with block("Tea service - pot"):
            glaze=pick(POTTERY)
            turned((0,0,0),[(0,.061),(.012,.072),(.024,.081),(.055,.101),(.106,.106),
                             (.159,.078),(.17,.066),(.177,.071)],glaze,21)
            turned((0,0,.176),[(0,.067),(.008,.079),(.023,.071),(.031,.053),(.039,.017)],ECRU,19)
            ball((0,0,.224),(.017,.014),GOLD,10,5)
            ring((0,0,.184),.078,.004,GOLD,UP,17)
            pipe(bezier((.09,0,.073),(.151,-.027,.079),(.145,-.024,.146),(.196,-.037,.188),9),
                 [.05,.046,.041,.036,.032,.029,.027,.023,.02,.023],glaze,13)
            ring((.197,-.037,.188),.022,.003,GOLD,(.41,-.056,.24),14)
            pipe(bezier((-.064,0,.154),(-.201,0,.207),(-.15,.012,.055),(-.085,0,.056),15),
                 .0134,glaze,9)
            for i in range(7):
                a=tau*i/7
                d=X*cos(a)+Y*sin(a)
                bloom(d*.109+UP*.097,d,.026,'Paint_f4c681',GOLD)
        with block("Tea service - porcelain cups"):
            for j in [-1,1]:
                p=V((j*.119,-.171,0))
                turned(p,[(0,.042),(.006,.084),(.018,.09),(.022,.089),(.014,.046)],ECRU,18)
                turned(p,[(.014,.032),(.021,.035),(.034,.041),(.069,.054),
                          (.083,.058),(.085,.054),(.067,.05)],ECRU,17)
                rod(p+UP*.068,p+UP*.074,.052,'Ceramic_693423',19)
                ring(p+UP*.084,.057,.0021,GOLD,UP,21)
                ring(p+UP*.051+X*.056*j,.019,.004,ECRU,Y,13,5)
                ring(p+UP*.022,.086,.0022,JADE,UP,21)


def round_table(style):
    with place((3.148,-1.55,.0)):
        with block("Tea stand - tripod"):
            turned((0,0,.719),[(0,.288),(.015,.317),(.026,.353),
                               (.053,.36),(.062,.346)],OAK,32)
            ring((0,0,.749),.36,.006,BRASS,UP,33)
            ring((0,0,.783),.302,.0025,GOLD,UP,36)
            lathe_post((0,0,.092),.641,.086,CEDAR)
            for j in range(3):
                a=j*tau/3
                d=X*cos(a)+Y*sin(a)
                pipe(bezier(UP*.241,d*.186+UP*.207,d*.22+UP*.048,d*.302+UP*.055,12),
                     [.048,.047,.046,.045,.042,.04,.038,.036,.033,.031,.028,.026,.026],
                     BARK,9)
                ball(d*.306+UP*.043,(.036,.044),BRONZE,9,5)
        if style==1:
            stack((0,-.042,.781),3,.304,.199,.047)
            footed_vase(-.126,.148,.781,.62,SEA,CREAM)
        else:
            tea(.0,.027,.781,1.09)


def make(name):
    style={"Study":0,"Mailroom":1,"Bakery":2}[name]
    sofa(style)
    round_table(style)
    if style==0:
        shelves(-2.45,0)
        shelves(2.45,1)
        desk(-2.62,.25)
    if style==1:
        from mailroom import post_office
        post_office()
    if style==2:
        from bakery import bakery
        bakery()
