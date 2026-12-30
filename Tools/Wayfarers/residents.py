"""Innkeeper, apprentice, village volunteer and herbalist. Accents are physical forms."""
from workshop import *
from trades import harness


def pond_hat():
    k=P("Child - pond sprite hood","Head")
    leaf="Fabric_Reed_4D9978"
    sunny="Fabric_Pistachio_9DC469"
    band=k.loft([(1.31,.226,.204),(1.331,.255,.221),(1.381,.246,.224),
                 (1.427,.24,.216),(1.526,.194,.181),(1.569,.096,.105),
                 (1.576,.016,.013)],leaf,27,2,
                 warp=lambda p,a:p+Z*(.016*sin(a*3.)-.112*p.y))
    k.rim(band[2],.011,sunny,6)
    k.rim(band[4],.0031,LINEN,5)
    k.stitch(band[3],STITCH,.017,.0023)
    for side,s in SIDES:
        p=V((.147*s,-.112,1.516))
        k.oval(p,(.067,.069,.077),leaf,13,7)
        k.oval(p-Y*.053,(.049,.025,.05),LINEN,13,6)
        k.oval(p-Y*.069+Z*.006,(.031,.016,.036),INK,13,7)
        k.oval(p-Y*.085+Z*.017-X*.008,(.009,)*3,PEARL,7,4)
        k.oval((s*.193,-.141,1.415),(.022,.013,.014),SCARLET,9,5)
        wire(k,[(.228*s,.009,1.351),(.248*s,.034,1.213),
                (.229*s,.023,1.122),(.212*s,-.001,1.084)],
             [(.065,.031),(.069,.033),(.037,.019),(.007,.002)],leaf,11,2,Y)
        ring(k,(s*.212,-.005,1.108),Y,.021,.003,STITCH,14)
    wire(k,[(-.063,-.205,1.438),(0,-.213,1.413),(.062,-.205,1.438)],
         [.001,.004,.001],INK,6,3,Z)


def toy():
    k=P("Child - embroidered clouds and toggle cords","Spine")
    for s in [-1,1]:
        base=V((s*.073,-.139,.842))
        for j in range(3):
            k.oval(base+X*.017*(j-1)+Z*.009*(j%2),(.022,.014,.021),CREAM,8,4)
        for j in range(3):
            p=base-Z*.041-X*s*.021+X*j*.019
            wire(k,[p,p-Y*.006-Z*.017],.0034,GEM,5,1,X)
        wire(k,[(s*.053,-.149,.984),(s*.044,-.154,.949),(s*.054,-.151,.891)],
             .0048,LINEN,5,3,X)
        k.oval((s*.054,-.151,.891),(.011,.011,.019),GOLD,8,5)
    harness(k,OILSKIN,CLOVER)
    bag=hand_bag((0.,.189,.764),CLOVER,MIST)
    p=V((0,.29,.756))
    raised(bag,p,Y,.061,WINE,.019,LIGHT,11)
    wire(bag,[(.1,.179,.752),(.206,.178,1.056),(.359,.157,1.38)],.011,HONEY,7,2)
    c=V((.352,.154,1.342))
    for j in range(4):
        a=tau*j/4+.31
        d=X*cos(a)+Z*sin(a)
        n=d.cross(Y)
        b=c+d*.157
        plate(bag,[c,b-n*.039,b+d*.019+n*.061,c+n*.013],Y*.012,
              [SCARLET,GOLD,TEAL,LINEN][j])
        wire(bag,[b+d*.019+n*.061,c+d*.077+n*.079,c],.009,
             [GOLD,TEAL,LINEN,SCARLET][j],6,2,n)
    bag.oval(c+Y*.029,(.034,)*3,GOLD,10,5)


def lantern():
    k=P("Innkeeper - lantern and glass canopy","HandL")
    path=[(-.236,-.113,.539),(-.306,-.132,.534),(-.394,-.164,.453),(-.417,-.172,.353)]
    wire(k,path,.0078,GOLD,7,3,Z)
    p=V((-.399,-.149,.25))
    wire(k,[path[-1],p+V((.084,.012,.097)),(-.293,-.118,.44),path[1]],.0066,BRONZE)
    wire(k,[p-Z*.077,p-Z*.092,p-Z*.107,p-Z*.111],[.052,.078,.074,.052],COAL,13,1)
    wire(k,[p-Z*.081,p+Z*.055],[(.059,.058),(.078,.077)],EMBERS,8,1,power=.77)
    wire(k,[p+Z*.054,p+Z*.072,p+Z*.098,p+Z*.116],[.091,.087,.044,.024],BRONZE,14,1)
    for j in range(6):
        d=X*cos(j*pi/3)+Y*sin(j*pi/3)
        wire(k,[p-Z*.083+d*.066,p+Z*.062+d*.081],.0053,GOLD,6,1)
    k.oval(p-Z*.137,(.017,.017,.027),LIGHT,9,5)
    ring(k,p+Z*.119,Y,.027,.006,GOLD,13)


def host():
    overalls("Host",LINEN,WINE,STITCH)
    k=P("Innkeeper - pearl strand and sash","Spine")
    for j in range(17):
        a=(j-8)*.132
        q=V((.153*sin(a),-.063-.124*cos(a),.927-.092*cos(a)))
        k.oval(q,(.0095,)*3,PEARL,8,4)
    raised(k,(0,-.188,.819),-Y,.025,GOLD,.014,WINE,13)
    for s in [-1.,1.]:
        p=V((s*.169,-.082,.675))
        wire(k,[p,s*X*.136+V((0,-.159,.658)),V((s*.051,-.185,.641))],
             [.019,.022,.023],WINE,9,3,Y)
    keys=P("Innkeeper - borrowed keys","CoatR")
    ring(keys,(.156,-.137,.609),Y,.044,.0058,GOLD,16)
    for j in range(3):
        q=V((.128+.028*j,-.151,.581))
        ring(keys,q,Y,.017,.0047,LIGHT,13,5)
        foot=q-Z*(.098+.021*j)-Y*.021
        wire(keys,[q-Z*.017,foot],.006,GOLD,7,1,X)
        for h in [0,.013]:
            wire(keys,[foot+h*Z,foot+h*Z+X*.016],.0055,LIGHT,6,1,Y)
    for side,s in SIDES:
        lace=P("Innkeeper - embroidered apron "+side,"Coat"+side)
        c=V((s*.092,-.217,.429))
        path=[c+V((.021*sin(j*1.3),-.002+j*.0055,.027*j)) for j in range(7)]
        wire(lace,path,.0034,CLOVER,5)
        for j,v in enumerate(path):
            tip=v+V((.027*(-1 if j%2 else 1),-.005,.024))
            tuft(lace,v,tip,.011,.004,CLOVER,-Y,.05)
            if j%3==0:
                rose(lace,v-Y*.003,.021,WINE,SCARLET)
        sleeve=P("Innkeeper - collar frills "+side,"Elbow"+side)
        for i in range(12):
            a=tau*i/12
            q=V((s*.235+.058*cos(a),-.076+.059*sin(a),.568-.021*sin(a)))
            sleeve.oval(q,(.018,.021,.026),LINEN,8,4)
    bow=P("Innkeeper - hand-tied bow","Bag")
    knot=V((.0,.158,.683))
    for s in [-1.,1.]:
        wire(bow,[knot,knot+V((s*.089,.03,.057)),knot+V((s*.133,.025,.027)),
                  knot+V((s*.09,.012,-.037)),knot],[(.014,.008),(.032,.016),(.034,.01),(.037,.023),(.016,.008)],
             WINE,8,2,Z)
        wire(bow,[knot,knot+V((s*.078,.032,-.096)),knot+V((s*.12,.053,-.217))],
             [(.024,.009),(.034,.008),(.039,.004)],WINE,9,3,X)
    bow.oval(knot,(.031,.035,.031),SCARLET)
    lantern()


def folk():
    cap=P("Village volunteer - sun straw woven cap","Head")
    def weave(p,a):
        return p+Z*(.019*sin(a*4.)-.027*p.y)-Z*.071*clamp((p.x*p.x+p.y*p.y-.045)*20)
    hat=cap.loft([(1.335,.224,.213),(1.342,.364,.354),(1.349,.388,.367),
                  (1.361,.364,.334),(1.379,.241,.217),(1.413,.227,.209),
                  (1.525,.122,.113),(1.577,.026,.027),(1.591,.003,.003)],
                 "Fabric_Straw_D6A052",36,2,warp=weave)
    cap.rim(hat[4],.011,TAN,5)
    cap.rim(hat[9],.021,MIST,6)
    for j in [6,7,10,11,12,13]:
        cap.rim(hat[j],.0029,OAK,5)
    for i in range(0,36,2):
        wire(cap,[row[i] for row in hat[5:15]],.0019,GOLD,5,1,X)
    for s in [-1.,1.]:
        wire(cap,[(.222*s,-.008,1.322),(.232*s,-.054,1.214),(.113*s,-.137,1.049),
                  (.021*s,-.132,1.029)],.0044,LEATHER,6,2,X)
    rose(cap,(-.172,-.156,1.394),.05,SCARLET,LIGHT,axis=V((-.7,-1.,.18)).normalized())
    bib=P("Village volunteer - sprouting badge","Spine")
    harness(bib,BRIDLE,STITCH)
    for j in range(4):
        x=.066+.031*(j%2)
        p=V((x,-.151,.81+.034*j))
        tuft(bib,p,p+V((.04*(-1 if j%2 else 1),-.009,.037)),.018,.005,
             STITCH,-Y,.085)
    basket=P("Old ferry basket - fresh garden produce","Bag")
    p=V((0,.247,.744))
    rows=basket.loft([(.513,.129,.067,0,.214),(.544,.144,.068,0,.216),
                      (.869,.22,.129,0,.241),(.886,.216,.121,0,.244)],
                     OAK,19,2,.68)
    for j in range(12):
        t=j/11.
        loop=[x.lerp(y,t) for x,y in zip(rows[1],rows[-2])]
        basket.rim(loop,.008,TAN if j%2 else HONEY,5)
    for j in range(0,19,2):
        wire(basket,[row[j] for row in rows],.0052,LEATHER,6,1,Y)
    for j in range(14):
        a=j*2.4
        start=p+V((.149*cos(a),.081*sin(a),.126))
        end=start+V((.089*cos(a),.111*sin(a),.134+.11*cos(j*2.19)**2))
        tuft(basket,start,end,.04,.009,CLOVER if j%3 else "Fabric_YoungLeaf_859844",Y,.083)
        if j%3==0:
            basket.oval(start+Z*.041,(.053,.056,.06),SCARLET,10,6)
    wire(basket,[(.171,.272,.754),(.264,.274,1.078),(.413,.301,1.433)],.018,OAK,9,2,X)
    panel(basket,(.391,.302,1.397),.204,.043,.109,STORM,.161)
    ring(basket,(.398,.305,1.447),X,.038,.009,LIGHT,12)


def herbalist():
    k=P("Herbalist - embroidered shawl","Spine")
    def drape(p,t):
        return p+Z*(-.077*abs(cos(t))-.033*cos(t*2)+.014*sin(t*6))
    r=k.loft([(.85,.249,.167),(.859,.257,.177),(.902,.255,.161),
              (.945,.214,.151),(.991,.165,.129),(1.012,.113,.109)],
             VIOLET,n=33,steps=2,warp=drape)
    k.rim(r[1],.006,GOLD,6)
    k.rim(r[2],.004,LINEN)
    for j,v in enumerate(r[1]):
        wire(k,[v,v-Z*.051+X*.009],[.004,.0021],LINEN,5,1)
        k.oval(v-Z*.046+X*.009,(.005,.005,.011),pick([LINEN,GOLD,CLOVER]),7,4)
    raised(k,(0,-.176,.935),-Y,.034,GOLD,.013,GEM,15)
    k=P("Herbalist - ledger and tinctures","Bag")
    panel(k,(0,.194,.754),.342,.102,.337,CARBON,.23)
    panel(k,(0,.218,.761),.303,.096,.295,LINEN,.137)
    panel(k,(0,.26,.75),.332,.021,.348,CLOVER,.343)
    for s in [-1,1]:
        panel(k,(s*.112,.278,.75),.032,.019,.344,TAN,.5)
        buckle(k,(s*.112,.294,.763),.021,.024)
    for j in range(3):
        c=V((.13 if j==0 else .153,-.119+.087*j,.608))
        k.loft([(c.z-.052,.035,.034,c.x,c.y),(c.z+.021,.044,.045,c.x,c.y),
                (c.z+.048,.022,.022,c.x,c.y),(c.z+.073,.022,.022,c.x,c.y)],
               ["Ceramic_Tonic_2E9183","Ceramic_Cordial_CF8033","Ceramic_Jam_A64D74"][j],14)
        k.disk(c+Z*.079,Z,.023,.023,OAK,11)
        ring(k,c,Z,.044,.0086,LEATHER,14)
    herb=P("Herbalist - dried sage and lavender","HandR")
    for j in range(10):
        c=V((.242,-.116,.507))
        v=c+V((.109+.03*cos(j*2.36),-.062+.063*sin(j*1.34),.213+.083*sin(j*1.79)))
        wire(herb,[c-X*.082-Z*.11,c,v],.0047,CLOVER,5,2,Y)
        tuft(herb,c.lerp(v,.5),v+X*.066,.025,.005,CLOVER,Y,.06)
        for i in range(5):
            q=v+X*.013*cos(i*2.4)+Y*.017*sin(i*2.4)+Z*.014*i
            herb.oval(q,(.016,.014,.019),pick([VIOLET,"Fabric_Heather_BBA2D2"]),7,4)
    ring(herb,(.27,-.126,.572),(.29,-.21,.88),.032,.009,STITCH,13)


def clothes(name,face):
    if name=="Child":
        pond_hat()
        toy()
    elif name=="Host":
        host()
    elif name=="Folk":
        folk()
    elif name=="Herbalist":
        herbalist()
