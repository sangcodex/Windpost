"""Numbered sorting drawers, a route map and the lakeside postal counter."""
from library import *
from engraving import locker_mark


def envelope(x,y,z,width=.202,angle=0,tag=True):
    with place((x,y,z),rot=angle,scale=width):
        box((0,0,0),(1.,.045,.652),pick(PAGES))
        for s in [-1,1]:
            beam((s*.49,-.032,.309),(0,-.032,-.036),.014,OAK,.012,Y)
            beam((s*.488,-.032,-.308),(.108*s,-.032,.036),.009,OAK,.009,Y)
        turned((0,-.032,-.032),[(0,.087),(.013,.092),(.026,.086),(.029,.062)],OXBLOOD,9,FRONT)
        if tag:
            box((.372,-.036,.179),(.144,.013,.184),LACE)
            box((.372,-.049,.179),(.115,.014,.151),pick([SEA,ENAMEL,NAVY]))
            rod((.372,-.058,.179),(.372,-.067,.179),.038,GOLD,7)


def pigeonholes():
    cabinet("Sorting wall",(-2.45,3.146,0),paint=SEA)
    with place((-2.45,3.146,0)):
        with block("Sorting wall - partitions",.004):
            for j in range(5):
                z=.941+.294*j
                box((0,-.045,z),(1.852,.551,.031),CEDAR)
                box((0,-.316,z),(1.861,.029,.045),PINE)
            for j in range(5):
                box((.303*(j-2),-.041,1.546),(.026,.547,1.765),OAK)
            for i in range(6):
                x=(i-2.5)*.303
                for j in range(2):
                    y=-.318-U(-.025,.099)
                    z=.795+j*.294
                    with place((x,y,z)):
                        panel(.276,.248,.278,pick(GRAIN),SEA,.026,.009)
                    box((x,y-.016,z+.016),(.155,.018,.063),GILT)
                    box((x,y-.027,z+.016),(.129,.004,.044),PAPER)
                    locker_mark((x,y-.032,z+.016),j*6+i+1)
                    knob((x,y-.022,z-.061),.018)
        with block("Sorting wall - filled cubbies"):
            for i in range(6):
                x=(i-2.5)*.303
                for j in range(2,6):
                    z=.665+.294*j
                    if (i+3*j)%7==5:
                        continue
                    if (i+j)%3==0:
                        for k in range((i+j)%5+1):
                            box((x,-.151+U(-.04,.04),z+.021+k*.034),(.242,.233,.029),pick(PAGES),
                                (0,0,U(-.148,.148)))
                    else:
                        for k in range(3):
                            envelope(x+U(-.008,.008),-.084-.099*k,z+.085+U(.0,.011),U(.203,.242),
                                     (U(-.17,.205),U(-.127,.127),U(-.089,.112)),tag=True)
                    if i==2 or j==2:
                        box((x,-.326,z+.048),(.288,.018,.033),CEDAR)
                    box((x,-.335,z-.011),(.086,.009,.027),GILT)
                    box((x,-.341,z-.01),(.051,.006,.013),ESPRESSO)


def route_board():
    cabinet("Harbor wall",(2.45,3.146,0),paint=OXBLOOD)
    with place((2.45,3.13,0)):
        with block("Harbor wall - map surround",.008):
            box((0,-.261,1.809),(1.813,.096,1.169),OAK)
            box((0,-.314,1.813),(1.714,.025,1.079),'Fabric_caab7a')
            box((0,-.322,1.831),(1.268,.018,.937),'Fabric_8daba0')
            box((0,-.038,1.201),(1.841,.588,.049),OAK)
            box((0,-.097,1.177),(1.774,.538,.032),CEDAR)
            for j in range(2):
                box((.52*(j-.5),-.031,.921),(.061,.524,.524),BARK)
        with block("Harbor wall - raised islands and ferry itineraries"):
            ports=[]
            for i in range(7):
                a=tau*i/7
                px=.438*cos(a)
                pz=1.841+.269*sin(a)
                outline([(px+.143*cos(b)*U(.68,1.16),pz+.123*sin(b)*U(.47,1.21))
                         for b in [tau*j/19 for j in range(19)]],-.337,.004,pick(PAGES))
                for j in range(4):
                    x=px+U(-.046,.046)
                    z=pz+U(-.048,.048)
                    outline([(x-.027,z-.014),(x,z+.035),(x+.029,z-.014)],-.343,.004,SEA)
                ports.append(V((px,-.377,pz)))
            for i,p in enumerate(ports):
                ball(p,.014,OXBLOOD if i%3 else GOLD,8,5)
                rod(p,p+Y*.046,.003,BRONZE,5)
                q=ports[(i+3)%7]
                path=[p,p.lerp(q,.52)-UP*.044,q]
                pipe(path,.0031,ENAMEL,5)
            for i in range(5):
                x=(.705 if i%2 else -.708)
                z=1.417+.191*i
                box((x,-.354,z),(.211,.007,.276),pick(PAGES),(0,U(-.24,.24),0))
                for j in range(4):
                    box((x,-.366,z+.058-j*.042),(U(.059,.147),.006,.011),BRONZE)
                ball((x,-.373,z+.111),.016,OXBLOOD,8,4)
            envelope(.0,-.369,1.405,.282,(.0,.157,.0))
        parcel(-.61,-.13,.666,.431,.34,.26,-.037)
        parcel(-.63,-.1,.934,.368,.29,.178,.081)
        stack((.54,-.124,.671),5,.401,.325,.07)
        for i in range(3):
            paper_roll(-.157+i*.159,-.169,.661,.058,.395-.087*i)


def post_scale(x,y,z):
    with place((x,y,z),-.063):
        with block("Counter scale - fluted housing"):
            box((0,0,.026),(.451,.319,.052),SEA)
            turned((0,0,.051),[(0,.134),(.032,.127),(.081,.079),(.164,.068),
                                (.241,.081),(.297,.061)],GILT,17)
            p=V((0,-.109,.231))
            turned(p,[(-.059,.141),(.007,.171),(.067,.162),(.082,.153),(.091,.148)],SEA,29,FRONT)
            turned(p,[(.089,.149),(.094,.139)],'Ceramic_f6e7b7',31,FRONT)
            ring(p+FRONT*.091,.148,.007,BRASS,FRONT,32)
            for i in range(39):
                a=(i/38-.5)*1.468*pi
                d=X*sin(a)+UP*cos(a)
                rod(p+d*.122+FRONT*.097,p+d*(.106 if i%4 else .094)+FRONT*.097,
                    .0018 if i%4 else .0031,IRON,4)
            beam(p+FRONT*.102,p+UP*.084+X*.073+FRONT*.102,.006,ENAMEL)
            rod(p+FRONT*.106,p+FRONT*.112,.016,BRASS,11)
            turned((0,0,.349),[(0,.028),(.064,.023),(.087,.052),(.096,.11),
                               (.122,.197),(.136,.217),(.146,.221),(.149,.212),
                               (.14,.202),(.116,.125)],GILT,29)
        parcel(.021,.024,.488,.282,.232,.124,-.187)


def desk_bell(p):
    with block("Service bell - oak foot and brass dome"):
        turned(p,[(0,.084),(.011,.092),(.027,.097),(.038,.073)],ESPRESSO,18)
        turned(p,[(.039,.078),(.043,.081),(.048,.081),(.056,.074),
                  (.086,.071),(.108,.062),(.121,.041),(.128,.021)],BRASS,19)
        turned(p,[(.13,.009),(.148,.009),(.153,.034),(.164,.031)],GOLD,14)
        ring(V(p)+UP*.056,.073,.003,BRONZE,UP,20)


def counter():
    with place((-2.62,.25,.0),rot=pi*.5):
        with block("Post office - case and heritage panels",.008):
            for h,w,d,t,c in [(.058,2.48,.97,.115,BARK),(.124,2.461,.967,.036,OAK),
                               (.521,2.393,.898,.774,SEA),(.907,2.486,.938,.065,CEDAR),
                               (.951,2.512,.974,.046,PINE),(1.009,2.557,1.009,.082,OAK)]:
                box((0,0,h),(w,d,t),c)
            for s in [-1.,1.]:
                with place((s*.802,-.446,.525)):
                    panel(.644,.644,.064,NAVY,JADE,.041)
                with place((s*1.192,.0,.514),s*pi*.5):
                    panel(.758,.638,.038,JADE,NAVY,.053)
                box((s*1.173,-.457,.514),(.077,.063,.711),OAK)
            with place((0,-.459,.52)):
                panel(.882,.639,.065,SEA,BARK,.04)
        with block("Post office - brass rails"):
            for s in [-1.,1.]:
                lathe_post((.45*s,-.496,.144),.748,.053,CEDAR)
                rose((.802*s,-.481,.524),.166,9,GOLD)
                for k in [-1,1]:
                    scroll(.794*s,-.485,.312,.209,.156,k,GILT,.006)
                    scroll(.794*s,-.485,.733,.209,-.156,k,GILT,.006)
                for x in [.464,1.117]:
                    rod((s*x,-.47,.115),(s*x,-.536,.169),.014,BRASS,8)
            rod((-1.197,-.538,.172),(1.197,-.538,.172),.023,BRASS,10)
            box((-.187,.0,1.052),(.964,.62,.011),"Leather_356a60")
        seal((0,-.491,.536),.479)
        post_scale(.788,.095,1.049)
        desk_bell((.313,-.309,1.056))
        open_book(-.192,-.083,1.056,1.044,.063)
        inkwell(.167,.152,1.058)
        bankers_lamp(-.941,.204,1.051,1)
        with block("Post office - date stamp and envelopes"):
            for i in range(6):
                envelope(-.898,-.216,1.062+i*.014,.282,(-pi*.5,0,U(-.16,.199)))
            for i in range(2):
                q=V((-.608,.181-.098*i,1.058))
                turned(q,[(0,.045),(.019,.045),(.033,.024),(.072,.011),
                         (.092,.026),(.126,.028),(.137,.018)],pick(GRAIN),10)
                ring(q+UP*.03,.029,.004,BRASS,UP,10)
            for j in range(3):
                box((.96+.061*j,-.271,1.053),(.051,.091,.006),PAPER)
                box((.96+.061*j,-.271,1.058),(.042,.08,.009),[SEA,ENAMEL,GILT][j])


def post_office():
    pigeonholes()
    route_board()
    counter()
