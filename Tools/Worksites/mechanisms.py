"""Working forge, the pilgrim clockpost, and a dusk mirror that directs sunlight."""
from frame import *
from belfry import dial

COPPER="Metal_ac5d3e"
COAL="Stone_36262c"
OLDIRON="Metal_362e2d"
FIRE="Glow_f56623"
BLUE="Eye_6ee3e7"
AMBER="Eye_ffba42"


def brazier():
    with place((-.409,.014,0)):
        with block("Smithy - furnace pier",.009):
            box((0,.02,.337),(1.068,.855,.669),pick(RUBBLE))
            for level in range(5):
                for j in range(4):
                    width=.273
                    box(((j-1.5)*width,-.403,.087+.132*level),
                        (width-.007,.103,.126),pick(BRICK))
                for side in [-1,1]:
                    for j in range(3):
                        box((.516*side,.146+.236*(j-1),.075+level*.132),
                            (.112,.23,.126),pick(BRICK))
            for h,w,d,t,c in [(.05,1.18,.97,.099,pick(RUBBLE)),(.672,1.194,1.058,.095,OLDIRON),
                              (.729,1.159,.991,.041,COPPER),(.759,1.087,.941,.035,COAL)]:
                box((0,-.009,h),(w,d,t),c)
            for side in [-1,1]:
                for j in range(5):
                    box((.466*side,.041,.851+.139*j),(.185,.814,.132),pick(BRICK))
                box((.466*side,-.372,1.166),(.196,.041,.795),OLDIRON)
                box((.459*side,-.393,1.168),(.157,.024,.732),pick(SLATE))
                for i in [0,1]:
                    box((side*.453,-.408,.924+i*.491),(.204,.054,.063),IRON)
            for i in range(4):
                box((0,.396,.854+.181*i),(.803,.091,.174),pick(SLATE))
            outline([(-.355,.072),(.355,.072)]+[(.355*cos(j*pi/14),.363+.183*sin(j*pi/14)) for j in range(15)],
                    -.461,.046,COAL)
        with block("Smithy - hood and flue"):
            for side in [-1,1]:
                for j in range(4):
                    rivet((side*.455,-.438,.863+.16*j),r=.022)
            for j in range(9):
                x=(j-4)*.071
                beam((x,-.491,.141),(x,-.491,.361+.17*sqrt(1-(x/.346)**2)),.022,IRON)
            for h in [.193,.351]:
                box((0,-.5,h),(.665,.022,.032),IRON)
            sections=[(1.44,.581,.494),(1.507,.606,.51),(1.552,.587,.489),
                      (1.647,.514,.402),(1.971,.233,.213),(2.018,.191,.161)]
            roof=[]
            for h,w,d in sections:
                roof.append([(-w,.003-d,h),(w,.003-d,h),(w,.003+d,h),(-w,.003+d,h)])
            sweep(roof,VERDIGRIS,smooth=False)
            for z,w,d in [(1.494,1.228,1.032),(1.568,1.169,.996),(2.011,.482,.391)]:
                box((0,0,z),(w,d,.044),COPPER)
            for dx in [-1.,-.51,0,.51,1.]:
                beam((dx*.547,-.468,1.597),(dx*.206,-.191,1.996),.037,BRONZE)
                rivet((dx*.523,-.519,1.504),r=.022)
            turned((0,0,1.971),[(0,.164),(.042,.168),(.09,.14),(.423,.14),(.449,.156),
                                  (.486,.156),(.492,.122)],OLDIRON,16)
            rod((0,0,2.412),(0,0,2.481),.121,COAL,15)
            for j in range(4):
                a=j*pi/2
                p=X*.124*cos(a)+Y*.124*sin(a)
                rod(p+UP*2.431,p+UP*2.627,.011,COPPER,6)
            turned((0,0,2.549),[(0,.202),(.035,.202),(.118,.029)],VERDIGRIS,15)
            for h in [2.167,2.31,2.45]:
                ring((0,0,h),.148,.009,BRASS,UP,18,5)
            # Paired forge hammers inside the brass escutcheon.
            with place((0,-.388,1.754),rot=(-.608,0,0)):
                turned((0,0,0),[(0,.143),(.011,.155),(.031,.15)],BRASS,19,FRONT)
                rod((0,-.031,0),(0,-.038,0),.136,OXBLOOD,19)
                for s in [-1,1]:
                    with place((0,-.054,0),rot=(0,.644*s,0)):
                        rod((0,0,-.106),(0,0,.072),.013,HONEY[0],7)
                        box((0,0,.086),(.107,.021,.045),GOLD)
        with block("Smithy - coal and hot stock"):
            for j in range(96):
                x=U(-.338,.338)
                y=U(-.312,.239)
                z=.782+U(-.011,.073)+.073*(1-(x/.339)**2)
                ball((x,y,z),(U(.033,.067),.042),pick([COAL,COAL,"Glow_f56016",FIRE]),6,3)
            for j in range(4):
                rod((-.299+.117*j,-.541,.851),(-.233+.074*j,-.073,.876),.014,DARK,7)
                rod((-.233+.074*j,-.073,.876),(-.182+.076*j,.056,.903),.014,FIRE,7)
        with pivot("Fire",(0,-.076,.854)):
            with block("Smithy - live flame"):
                for j in range(15):
                    x=U(-.217,.217)
                    y=U(-.192,.124)
                    h=U(.163,.43)
                    w=U(.031,.074)
                    rings=[]
                    for t,r in [(0,.45),(.16,1.),(.39,.74),(.806,.31),(1.,.01)]:
                        c=V((x+.043*sin(5*t+j),y,.834+h*t))
                        rings.append([c+X*w*r*cos(a)+Y*w*r*sin(a) for a in [k*tau/7 for k in range(7)]])
                    sweep(rings,pick([FIRE,"Glow_ff9a23","Glow_ffbd47"]))


def bellows():
    with block("Bellows - bench and tool rack",.006):
        for x in [.367,.897]:
            for y in [-.238,.261]:
                box((x,y,.337),(.091,.091,.671),CEDAR)
                box((x,y,.033),(.117,.117,.064),OLDIRON)
        for h in [.147,.652]:
            box((.657,.0,h),(.741,.646,.071),OAK if h>.5 else CEDAR)
        for x in [.367,.929]:
            box((x,.369,1.09),(.068,.091,2.18),CEDAR)
        for h in [1.254,1.807,2.056]:
            box((.671,.346,h),(.826,.106,.089),pick(GRAIN))
        for j in range(4):
            box((.362+.161*j,.399,1.684),(.153,.036,.919),pick(GRAIN))
        box((.663,.317,2.191),(.922,.365,.061),OAK,(.146,.0,.0))
    with block("Bellows - shaft, tongs and horseshoes"):
        p=V((.139,-.108,.799))
        rod(p,p+X*.251,.036,BRONZE,10,.083)
        for j in range(4):
            ring(p+X*(.042+j*.058),.051+j*.012,.007,GOLD,X,11,5)
        for j in range(3):
            x=.408+j*.203
            q=V((x,.256,1.816))
            rod(q-Y*.039,q+Y*.069,.014,DARK,8)
            if j==1:
                for s in [-1.,1.]:
                    pipe([q+X*s*.031,q-UP*.246+X*s*.046,q-UP*.387-X*s*.013,
                          q-UP*.486-X*s*.041,q-UP*.552-X*s*.021],.011,IRON,7)
                rivet(q-UP*.363-Y*.018,r=.022)
            else:
                rod(q-UP*.508,q+UP*.077,.021,HONEY[1],10)
                turned(q-X*.074,[(0,.049),(.029,.053),(.067,.047),(.111,.046),(.181,.014)],DARK,8,X)
                ring(q-UP*.451,.022,.006,BRONZE,UP,10)
        for j in range(2):
            p=V((.52+j*.334,.209,1.942))
            hoop=[p+X*.078*cos(a)+UP*.087*sin(a) for a in [.62*pi+i*1.77*pi/15 for i in range(16)]]
            pipe(hoop,.014,IRON,7)
            rivet(p+UP*.052-Y*.016,r=.014)
        for j in range(6):
            p=V((.438+(j%3)*.158,-.026,.216+j//3*.067))
            box(p,(.139,.335,.056),BRONZE if j%3==0 else IRON)
        rod((.336,-.289,.571),(.984,-.289,.571),.017,IRON,9)
        for i in range(2):
            with place((.438+i*.367,-.338,.474)):
                ring((0,0,0),.086,.013,BRONZE,FRONT,14,5)
                rod((0,.061,.094),(0,-.027,.094),.019,BRASS,9)
                ring((0,.003,.089),.026,.006,GOLD,X,10,4)
                rod((-.068,0,.0),(.067,.0,.0),.009,COPPER,7)
                rod((0,0,.012),(0,.0,-.049),.011,BRONZE,7)

    with pivot("Bellows",(.338,-.103,.739)):
        with block("Bellows - concertina leather"):
            rows=[]
            for j in range(10):
                t=j/9
                rings=[]
                for i in range(23):
                    a=i*tau/23
                    w=.299+.016*(-1)**j
                    x=.644+cos(a)*w
                    y=-.079+sin(a)*(.163+.012*(-1)**j)*(.876+.282*cos(a))
                    z=.705+t*(.109+.33*(x-.342))
                    rings.append((x,y,z))
                rows.append(rings)
            sweep(rows,"Leather_863b22")
            for j in [0,2,4,6,8,9]:
                pipe(rows[j],.011 if j in [0,9] else .006,BRONZE if j%2 else BARK,6,closed=True)
            prism(rows[9],(0,0,.022),OAK)
            prism(rows[0],(0,0,-.017),CEDAR)
            rod((.746,-.082,.979),(1.117,-.08,1.083),.03,BARK,10)
            for j in range(11):
                q=V(rows[9][2*j])+UP*.021
                rivet(q,UP,.0087)


def forge():
    brazier()
    bellows()
    locator("Smoke",( -.409,.014,2.54))


def arrow(pos,sign,shade,motif):
    with place(pos,rot=(0,.021*sign,-.104*sign)):
        with block("Signpost - cut enamel trails",.009):
            outline([(sign*.097,-.116),(sign*.913,-.116),(sign*1.107,0),
                     (sign*.913,.116),(sign*.097,.116)],0,.076,shade)
            for k in [-1,1]:
                box((sign*.571,-.042,.094*k),(.711,.013,.009),BUTTER)
                beam((sign*.947,-.046,.086*k),(sign*1.054,-.046,0),.011,GOLD)
        with block("Signpost - destination icons"):
            for sx in [.242,.849]:
                rivet((sx*sign,-.046,.0),r=.018)
            with place((.54*sign,-.057,0.)):
                if motif==0:
                    for x,r in [(-.051,.101),(.071,.083)]:
                        outline([(x-r,-.057),(x,.082),(x+r,-.057)],0,.011,BUTTER)
                        outline([(x-r*.45,.018),(x,.08),(x+r*.484,.016),(x,.031)],-.009,.01,NAVY)
                if motif==1:
                    outline([(-.083,-.061),(-.083,.024),(0,.081),(.083,.024),(.083,-.061)],0,.013,BUTTER)
                    box((0,-.011,-.029),(.046,.011,.069),shade)
                    for k in [-1,1]:
                        beam((0,-.011,.077),(k*.119,-.011,.013),.019,GOLD)
                if motif==2:
                    rod((0,0,-.073),(0,0,.057),.008,BUTTER,7)
                    ring((0,0,.051),.022,.006,BUTTER,FRONT,15)
                    pipe([(x,0,.062*(x/.083)**2-.066) for x in [j*.012 for j in range(-7,8)]],.009,GOLD,7)
                    rod((-.046,0,.016),(.046,0,.016),.008,BUTTER,7)
                if motif==3:
                    for i in [-1,0,1]:
                        x=i*.087
                        z=.073-.022*abs(i)
                        outline([(x-.051,-.047),(x,z),(x+.051,-.047)],0,.013,BUTTER)
                        box((x,.0,-.05),(.021,.013,.046),BUTTER)


def station():
    with block("Waystation - stone plinth and clock case",.011):
        for z,w,d,h,c in [(.066,.694,.602,.133,pick(SLATE)),(.155,.568,.486,.057,TRIM[0]),
                          (.214,.45,.427,.076,OXIDE),(.317,.411,.392,.125,SEA),
                          (.775,.292,.273,.897,OAK),(1.282,.396,.347,.139,DARK),
                          (1.613,.544,.437,.587,SEA),(1.909,.609,.501,.068,OAK)]:
            box((0,0,z),(w,d,h),c)
        for s in [-1.,1.]:
            for t in [-1.,1.]:
                box((s*.147,t*.139,.802),(.057,.061,.876),CEDAR)
                box((s*.229,t*.196,1.637),(.068,.089,.573),OXIDE)
            box((s*.137,.071,2.082),(.154,.212,.43),CEDAR)
        outline([(-.277,1.859),(-.274,1.985),(.0,2.169),(.277,1.985),(.277,1.859)],0,.418,OXIDE)
    with place((0,-.246,1.607)):
        dial(.229,True)
    for side in [-1,1]:
        for j in [0,1]:
            arrow((0,-.071+.177*j,2.052+.266*j),side,
                  [[ENAMEL,SEA],[NAVY,OXBLOOD]][j][int(side>0)],j*2+int(side>0))
    with block("Waystation - pier detail"):
        for h in [.32,1.233,1.341,1.867]:
            box((0,0,h),(.433 if h<1.36 else .587,.382 if h<1.36 else .485,.026),BRASS)
        for z in [.511,.765,1.031]:
            rose((0,-.159,z),.079,8)
            for s in [-1.,1.]:
                scroll(.0,-.151,z+.018,.128,.12,s,BRASS,.006)
        for s in [-1.,1.]:
            lathe_post((s*.235,-.114,2.354),.533,.054,OXIDE)
            lathe_post((s*.235,.114,2.354),.533,.054,OXIDE)
            beam((.239*s,-.124,2.766),(.139*s,-.124,2.859),.039,GOLD)
        box((0,0,2.383),(.654,.458,.074),CEDAR)
        box((0,0,2.887),(.749,.551,.078),OXIDE)
        box((0,0,2.931),(.813,.593,.032),BRASS)
        for side in [-1.,1.]:
            for j in range(4):
                with place((side*(.054+.102*j),0,3.16-.046*j),rot=(0,side*.453,0)):
                    box((0,0,0),(.128,.63,.061),pick(PATINA))
                    for i in range(4):
                        box((0,-.274+i*.179,.04),(.131,.017,.019),BRONZE)
        outline([(-.393,2.933),(.393,2.933),(.0,3.162)],0,.497,OXIDE)
        for s in [-1.,1.]:
            beam((0,-.268,3.164),(.412*s,-.268,2.978),.051,CEDAR,.055,Y)
            beam((.137*s,-.261,3.092),(.137*s,-.261,2.938),.025,BRASS)
            ball((s*.295,-.281,3.022),.014,GOLD,8,4)
        rose((0,-.271,3.032),.062,8,GOLD)
        rod((0,-.338,3.217),(0,.338,3.217),.034,BRONZE,11)
        turned((0,0,3.212),[(0,.054),(.039,.043),(.093,.018),(.151,.003)],GOLD,12)
        ball((0,0,3.267),.037,BRASS,10,6)
        # The bell's inner negative space is open for the moving striker.
        turned((0,.0,2.497),[(0,.138),(.02,.165),(.034,.163),(.053,.138),(.08,.129),
               (.151,.101),(.204,.083),(.237,.064),(.248,.017)],BRASS,23,caps=False)
        rod((0,0,2.693),(0,0,2.869),.024,BRONZE,9)
        ring((0,0,2.532),.164,.007,GOLD,UP,24)
        ring((0,0,2.724),.061,.005,BRONZE,UP,15)
    with pivot("Hammer",(0,.0,2.679)):
        with block("Waystation - articulated bell clapper"):
            rod((0,0,2.437),(0,0,2.679),.0117,IRON,9)
            ball((0,0,2.456),(.032,.038),IRON,11,6)
            ring((0,0,2.456),.033,.005,BRASS,UP,14)
    with place((0,.0,.0)):
        parcel(.046,-.352,.0,.32,.268,.154,.132)


def prism_spire(base,slope,width,palette,n=6):
    start=V(base)
    d=V(slope)
    x,y,axis=frame(d)
    direction=[]
    for i in range(n):
        a=tau*i/n
        direction.append((cos(a)*x+sin(a)*y)*U(.89,1.11))
    points=[]
    for t,r in [(0,.793),(.14,1.),(.675,.941),(.815,.799),(.996,.036)]:
        center=start+t*d
        points.append([center+width*r*q for q in direction])
    for j in range(n):
        for i in range(4):
            a,b=points[i],points[i+1]
            face([a[j-1],a[j],b[j],b[j-1]],palette[(i+j%2)%len(palette)])
    face(points[-1],palette[-1])


def crystal_array(center):
    seawater=colors("Ceramic","1c3859 1e6484 199dab 49cbcb a6f4e8")
    dawn=colors("Ceramic","793a25 b06630 e5a342 edbe74 fff4bd")
    center=V(center)
    for i in range(9):
        d=X*cos(i*2.4)+Y*sin(i*2.4)
        a=center+d*(.141 if i else 0)
        v=d*U(.016,.079)+UP*(U(.128,.366) if i else .626)
        prism_spire(a,v,.055 if i else .099,seawater if i%4 else dawn,6)
        if i in [1,5]:
            ball(a+v*.976,.014,GLOW,7,4)


def altar():
    with block("Dusk observatory - basalt, jade and bronze",.008):
        for w,d,z,h,c in [(1.986,.895,.064,.128,SLATE[1]),(1.899,.88,.147,.049,OXIDE),
                          (1.832,.808,.214,.09,TRIM[3]),(1.759,.782,.284,.089,SEA),
                          (1.35,.66,.413,.19,SLATE[6]),(1.426,.707,.524,.077,BRONZE)]:
            box((0,.0,z),(w,d,h),c)
        for i in [-1.,1.]:
            box((.738*i,-.027,.384),(.387,.621,.169),SLATE[0])
            outline([(i*.447,.552),(i*.444,.841),(i*.294,1.112),(i*.178,1.327),
                     (i*.081,1.251),(i*.107,1.084),(i*.259,.742),(i*.167,.54)],
                    0,.317,VERDIGRIS)
            outline([(i*.391,.516),(i*.649,.554),(i*.72,.812),(i*.739,1.22),
                     (i*.909,1.607),(i*.978,1.658),(i*.839,1.181),(i*.812,.697),(i*.678,.483)],
                    .181,.149,MARBLE)
            box((i*.553,-.183,.711),(.178,.234,.394),OXIDE)
        for j in range(7):
            box(((j-3)*.257,-.449,.083),(.158,.026,.052),BARK)
            box(((j-3)*.257,-.469,.083),(.048,.014,.031),GOLD)
    with block("Dusk observatory - crescent cradle"):
        for s in [-1,1]:
            arc=bezier((s*.25,.043,.783),(s*.676,.031,.972),(s*.804,.016,1.578),
                       (s*.724,.017,2.286),22)
            pipe(arc,[.094-.067*i/22 for i in range(23)],VERDIGRIS,11)
            pipe([v+FRONT*.068 for v in arc],[.021-.011*i/22 for i in range(23)],BRASS,8)
            for j in [6,10,14,18,21]:
                v=arc[j]
                rivet(v+FRONT*.086,r=.022)
            crystal_array((s*.79,.071,.445))
            tip=V((s*.723,.009,2.289))
            turned(tip-UP*.088,[(0,.061),(.034,.078),(.056,.054),(.091,.041)],GOLD,13)
            prism_spire(tip,(-.08*s,.021,.236),.053,colors('Ceramic','395f84 467fa3 5fc1cf bbffef fff4dc'))
            for j in range(3):
                z=.841+.115*j
                p=V(((.726+.033*j)*s,.155,z))
                pipe(bezier(p-X*s*.164,p+UP*.116,p+X*.219*s+UP*.06,p+X*.162*s+UP*.146,10),
                     .017,COPPER,7)
                ball(p+X*.162*s+UP*.146,.023,GOLD,8,4)
                rod(p-X*.163*s,p-X*.163*s-Y*.091,.013,BRASS,7)
            beam((s*.572,.137,.637),(s*.723,.143,1.297),.063,VERDIGRIS,.056,Y)
            beam((s*.552,.0,1.344),(s*.537,.312,1.437),.043,BRONZE)
            beam((s*.649,.0,2.048),(s*.651,.332,2.08),.047,BRONZE)
            for h in [1.437,2.08]:
                ring((s*(.537 if h<1.5 else .651),.316,h),.048,.012,GOLD,Y,13)

            scroll(s*.164,-.392,.368,.456,.102,s,GOLD,.0117)
            rose((s*.775,-.379,.352),.091,8,BRASS)
        p=V((0,.0,1.266))
        turned(p,[(0,.096),(.071,.126),(.094,.094),(.107,.062)],DARK,16)
        rod(p-UP*.153,p+UP*.189,.034,GOLD,11)
        ring(p+UP*.097,.094,.009,BRASS,UP,15)
        # The static ring is behind the moving sight and remains clear at full azimuth.
        ring((0,.311,1.872),.684,.024,BRONZE,FRONT,42,7)
        for j in range(24):
            a=tau*j/24
            d=X*cos(a)+UP*sin(a)
            q=V((0,.311,1.872))+d*.687
            rod(q,q+d*(.077 if j%3 else .15),.016,BRASS,7,.005)
            if j%3==0:
                ball(q+d*.135,.021,BLUE,7,4)
    with pivot("Dial",(0,-.419,.719)):
        with place((0,-.419,.719)):
            with block("Dusk observatory - azimuth wheel"):
                turned((0,0,0),[(-.14,.187),(-.033,.224),(.021,.212),(.041,.193)],
                       OXIDE,31,FRONT)
                ring((0,-.049,0),.192,.011,GOLD,FRONT,31)
                ring((0,-.047,0),.14,.006,BRASS,FRONT,28)
                rose((0,-.052,0),.114,8)
                for j in range(12):
                    d=X*cos(j*pi/6)+UP*sin(j*pi/6)
                    rod(d*.149-Y*.063,d*.177-Y*.063,.006,CREAM,5)
                    rod(d*.217,d*.241,.018,BRONZE,8)
                outline([(-.022,.097),(0,.217),(.021,.097)],-.067,.009,ENAMEL)
    with pivot("Core",(0,-.058,1.04)):
        with block("Dusk observatory - keystone"):
            c=(0,-.093,.847)
            prism_spire(c,(.0,.015,.396),.138,
                         ["Ceramic_503867","Ceramic_7864a9","Eye_609acc","Eye_96d9d8","Glow_ffffbb"],7)
            ring((0,-.087,1.029),.142,.008,GOLD,UP,19)
            for i in range(6):
                d=X*cos(i*pi/3)+Y*sin(i*pi/3)
                ball(V((0,-.087,1.029))+.137*d,.018,GOLD if i%2 else GLOW,8,4)
    with pivot("Lens",(0,0,1.872)):
        with place((0,0,1.872)):
            with block("Dusk observatory - lens and shutter iris"):
                turned((0,0,0),[(-.068,.43),(-.026,.465),(.034,.463),(.071,.419)],BRASS,37,FRONT)
                turned((0,-.065,0),[(0,.4),(.039,.372),(.069,.298),(.093,.181),(.101,.062)],
                       "Eye_299ca1",37,FRONT)
                for s in [-1.,1.]:
                    ring((0,s*.063,0),.433,.0167,GOLD,FRONT,36,7)
                    ring((0,s*.064,0),.398,.021,OXIDE,FRONT,36,7)
                    for j in range(24):
                        a=j*pi/12
                        d=X*sin(a)+UP*cos(a)
                        point=d*.458+Y*.016*s
                        rod(point,point+d*(.038 if j%3 else .073),.017,BRONZE,7,.023)
                        if j%3==0:
                            ball(point+d*.076,.027,BLUE,8,5)
                for j in range(12):
                    a=j*pi/6
                    r=X*cos(a)+UP*sin(a)
                    v=V((-sin(a),0,cos(a)))
                    p=r*.091-Y*.171
                    q=r*.387-Y*.086
                    pipe(bezier(p,p+r*.126-v*.064,q-r*.062-v*.154,q,12),.0077,BRASS,6)
                    mid=r*.237-v*.068-Y*.149
                    ball(mid,.019,GOLD,7,4)
                    rod(r*.321-Y*.124,r*.336-Y*.114,.009,BLUE,5)
                for i in range(20):
                    a=tau*i/20
                    n=X*cos(a)+UP*sin(a)
                    rod(n*.344-Y*.128,n*.372-Y*.113,.0037,BLUE,5)
                for j in [0,1]:
                    r=.253+j*.024
                    arc=[(r*cos(a),-.145+.008*j,r*sin(a)) for a in [1.703+k*.061 for k in range(10-j*5)]]
                    pipe(arc,.0038,"Eye_9dfceb",5)
                ring((0,-.171,0),.104,.018,GOLD,FRONT,21)
                ball((0,-.183,0),(.081,.057),"Glow_ffe79a",18,8,FRONT)
                rose((0,.09,0),.303,8,SEA)
                ring((0,.093,0),.351,.009,GOLD,FRONT,37)
                raised=V((0,.125,.0))
                ball(raised,.085,GOLD,13,6)
