"""The central fireplace, fire basket, pendulum clock and front vestibule."""
from decor import *
from engraving import hour_mark
from details import lantern, woodpile

MASONRY=colors("Stone","ab8b67 b9916b aa8662 ceae7b bb9a71 b58c65")
SOOT=colors("Brick","50302a 3e2626 653e30 512e28 6b4433")


def chimney():
    with block("Chimney - tapered limewash"):
        rows=[]
        for z,w,d in [(1.27,1.005,.614),(1.55,1.005,.64),(2.56,.879,.54),
                      (2.85,.561,.439),(3.8,.497,.38),(4.035,.414,.35)]:
            rows.append([(-w,3.6-d,z),(w,3.6-d,z),(w,3.66,z),(-w,3.66,z)])
        sweep(rows,'Plaster_efd2a0',smooth=False)
    with block("Hearth - granite flags",.019,2):
        for j in range(4):
            box(((j-1.5)*.542,3.014,.083),(.537,1.122,.166),pick(MASONRY))
        for j in range(6):
            box(((j-2.5)*.36,2.479,.088),(.354,.119,.123),pick(TRIM))
        for s in [-1,1]:
            for j in range(6):
                x=s*.896
                box((x,3.148,.269+.174*j),(.346,.85+U(-.055,.043),.166),pick(MASONRY))
                box((x,2.713,.274+.174*j),(.334+U(-.029,.032),.175,.168),pick(TRIM))
            box((.889*s,2.744,.307),(.444,.338,.209),pick(MASONRY))
            for j in [-1,1]:
                box((.892*s,2.769,.908+j*.279),(.439,.316,.085),pick(TRIM))
        for j in range(5):
            box(((j-2)*.42,2.808,1.398),(.412,.252,.163),pick(MASONRY))
        for j in range(13):
            a=j*pi/13+.004
            b=(j+1)*pi/13-.004
            width=1.028 if j!=6 else 1.086
            outline([(.707*cos(a),.864+.328*sin(a)),(width*cos(a),.864+.525*sin(a)),
                     (width*cos(b),.864+.525*sin(b)),(.707*cos(b),.864+.328*sin(b))],
                    2.754,.262 if j!=6 else .347,pick(TRIM))
    with block("Hearth - crown and aged oak lintels",.012):
        for z,w,d,h,c in [(1.367,2.14,.763,.065,BARK),(1.421,2.206,.842,.092,CEDAR),
                          (1.497,2.269,.918,.057,OAK),(1.54,2.248,.951,.045,PINE)]:
            box((0,3.566-d*.5,z),(w,d,h),c)
        for s in [-1,1]:
            outline([(s*.748,1.415),(s*.808,1.174),(s*.921,1.048),(s*1.019,1.046),
                     (s*1.029,1.38)],2.619,.158,CEDAR)
            box((s*.905,2.592,1.284),(.137,.128,.212),OAK)
    with block("Hearth - inlaid mantel buttons"):
        for s in [-1,1]:
            rose((s*.902,2.521,1.281),.069,6)
            scroll(.264*s,2.721,1.408,.452,.082,s,BRASS,.0065)
        for j in range(15):
            ball((j*.137-.959,2.706,1.418),.012,BRASS,7,4)
    with block("Hearth - firebrick and sooting",.009):
        box((0,3.373,.745),(1.519,.231,1.148),WICK)
        for row in range(10):
            for i in range(5):
                box((i*.35-.711+.16*(row%2),3.207,.244+.117*row),(.341,.094,.114),pick(SOOT))
            for s in [-1,1]:
                for j in range(2):
                    box((.714*s,2.949+j*.166,.244+.117*row),(.098,.168,.115),pick(SOOT))
        box((0,2.981,1.214),(1.461,.61,.217),WICK)
    landscape(.0,2.862,2.181,1.543)
    with block("Hearth - polished elliptical crest"):
        for s in [-1,1]:
            scroll(.02*s,2.885,2.659,.431,.175,s,BRASS,.009)
        turned((0,2.889,2.703),[(0,.102),(.035,.095),(.047,.076)],SEA,17,FRONT)
        rose((0,2.839,2.701),.071,8)
    footed_vase(-.85,2.779,1.563,.92,'Ceramic_35666B',PINK)
    with block("Hearth - beeswax and pied candlesticks"):
        for j in range(3):
            candle((.773+.117*j,2.738+.057*(j%2),1.565),[.264,.388,.179][j],.039)
        candle((-.601,2.756,1.565),.126,.031)
    with block("Hearth - poker tools"):
        for s in [-1.,1.]:
            x=s*.941
            turned((x,2.485,.166),[(0,.072),(.029,.075),(.076,.025),
                                    (.588,.021),(.628,.047),(.661,.022)],IRON,9)
            ball((x,2.485,.843),(.044,.063),BRASS,9,6)
            rod((x-.074,2.485,.76),(x+.074,2.485,.76),.013,BRASS,8)
            for j in [-1,1]:
                p=V((x+j*.065,2.491,.693))
                ring(p,.038,.008,BRASS,Y,13,5)
                rod(p,p-UP*.416,.009,DARK,7)
                if j>0:
                    box(p-UP*.449,(.082,.017,.101),IRON,(.07,.14,.04))
                else:
                    rod(p-UP*.416,p-UP*.479-X*.036,.011,BRONZE,6)


def flames():
    locator("Fire",(0,2.77,.486))
    with block("Hearth - cast iron logs and ash"):
        box((0,2.942,.187),(1.27,.516,.056),WICK)
        for i in range(74):
            x=U(-.529,.529)
            y=U(2.739,3.134)
            z=U(.184,.23)
            r=U(.012,.067)
            ball((x,y,z),(r,.63*r),pick([WICK,'Glow_ed4d20',BRONZE,WICK,'Glow_ff8545']),7,4)
        for i in range(6):
            h=.241+i*.026
            a=V((-.461+U(.0,.131),U(2.709,3.114),h))
            b=V((.482-U(.0,.147),U(2.819,3.129),h+U(-.037,.129)))
            rod(a,b,.064,pick(SOOT),9,.044)
            d,e,f=frame(b-a)
            for j in range(4):
                loc=d*cos(j*1.57)+e*sin(j*1.57)
                rod(a+loc*.064,b+loc*.044,.009,IRON if j%2==0 else "Glow_e95519",4,.004)
        rod((-.618,2.684,.25),(.618,2.684,.25),.024,IRON,9)
        for s in [-1,1]:
            p=V((s*.579,2.677,.158))
            turned(p,[(0,.051),(.037,.055),(.088,.019),(.206,.027),(.324,.017),
                      (.408,.048),(.429,.024)],IRON,9)
            ball(p+UP*.456,.041,BRASS,9,5)
            q=p+UP*.132
            pipe([q,q+Y*.189,q+Y*.35,q+Y*.446-UP*.131],.015,IRON,8)
        for i in range(9):
            x=(i-4)*.119
            pipe([(x,2.739,.301),(x,2.647,.251),(x,2.612,.371),(x,2.637,.458)],.0124,IRON,7)
            ball((x,2.637,.462),.0175,BRONZE,7,4)
        rod((-.571,2.624,.372),(.571,2.624,.372),.016,BRONZE,9)
    with pivot("Flames",(.0,2.94,.252)):
        with block("Hearth - twisting tongues of flame"):
            for j in range(19):
                p=V((U(-.42,.39),U(2.787,3.131),U(.216,.324)))
                lean=U(-.123,.131)
                tall=U(.246,.711)*(.9 if abs(p.x)>.23 else 1.)
                shade=pick(["Glow_e45218","Glow_ff9e25","Glow_ed5212","Glow_f78413"])
                r=U(.039,.088)
                rows=[]
                for f,k in [(0,.53),(.153,1),(.326,.92),(.65,.47),(.813,.24),(1.,.01)]:
                    q=p+UP*f*tall+X*(f*lean+.039*sin(7*f))
                    rows.append([q+X*r*k*cos(a)+Y*r*k*.77*sin(a) for a in [i*tau/8 for i in range(8)]])
                sweep(rows,shade)
                if j%2:
                    turned(p+FRONT*r*.6,[(0,r*.37),(tall*.15,r*.64),(tall*.34,r*.31),
                           (tall*.57,.002)],"Glow_ffe892",7,axis=(lean*1.51,0,1))


def tall_clock():
    with place((2.604,-3.152,0),pi):
        with block("Clock - beveled cherrywood case",.011,2):
            for z,w,d,h,c in [(.061,.884,.636,.122,BARK),(.166,.797,.587,.173,OAK),
                               (.253,.836,.599,.066,CEDAR),(.927,.594,.481,1.31,BARK),
                               (1.585,.741,.537,.081,CEDAR),(1.641,.806,.609,.063,OAK),
                               (1.953,.749,.57,.632,CEDAR),(2.297,.847,.644,.073,OAK),
                               (2.351,.893,.697,.046,PINE)]:
                box((0,0,z),(w,d,h),c)
            for s in [-1,1]:
                box((s*.276,-.25,.912),(.089,.125,1.228),CEDAR)
                box((s*.219,-.259,.912),(.024,.051,1.185),OAK)
            box((0,-.243,.906),(.434,.021,1.181),'Paint_1E2830')
            moulding(0,-.002,2.332,.398,.217,.096,.527,BARK)
            outline(arch(0,2.332,.339,.167),-.001,.498,CEDAR)
        with block("Clock - marquetry"):
            for s in [-1.,1.]:
                for z in [.322,1.493]:
                    scroll(0,-.344,z,.244,.115 if z<1 else -.115,s,GOLD,.0085)
                turned((s*.355,-.178,2.354),[(0,.036),(.046,.045),(.062,.021),(.124,.011)],GILT,8)
                ball((s*.355,-.178,2.438),.032,GOLD)
                lathe_post((s*.317,-.311,1.671),.593,.04,OAK)
            turned((0,-.274,1.963),[(0,.309),(.033,.318),(.049,.297),(.069,.288)],BRASS,42,FRONT)
            rod((0,-.341,1.963),(0,-.352,1.963),.28,"Ceramic_fff1bd",44)
            ring((0,-.354,1.963),.257,.006,BARK,FRONT,45)
            for j in range(60):
                a=j*tau/60
                d=V((sin(a),0,cos(a)))
                p=V((0,-.358,1.963))
                r=.213 if j%5==0 else .239
                beam(p+d*r,p+d*.249,.013 if j%5==0 else .006,BARK,.005,Y)
                if j%5==0:
                    hour_mark((0,-.36,1.963),j//5)
            for j in [-1.,1.]:
                q=V((j*.126,-.296,1.421))
                rod(q,q-UP*(.407+.118*j),.004,GOLD,5)
                turned(q-UP*(.54+.118*j),[(0,.026),(.011,.032),(.124,.032),(.14,.023)],BRASS,10)
            rose((0,-.274,2.419),.066,7)
        with pivot("ClockHour",(0,-.372,1.963)):
            with block("Clock - hours"):
                with place((0,-.372,1.963)):
                    outline([(-.008,-.038),(-.014,.124),(-.026,.127),(0,.172),(.026,.127),
                             (.014,.124),(.008,-.038)],0,.008,IRON)
        with pivot("ClockMinute",(0,-.386,1.963)):
            with block("Clock - minutes"):
                with place((0,-.386,1.963)):
                    outline([(-.006,-.058),(-.008,.179),(-.016,.192),(0,.224),(.016,.192),
                             (.008,.179),(.006,-.058)],0,.007,IRON)
                turned((0,-.39,1.963),[(0,.021),(.009,.024),(.017,.016)],GOLD,9,FRONT)
        with pivot("Pendulum",(0,-.342,1.521)):
            with block("Clock - brass pendulum"):
                rod((0,-.342,1.52),(0,-.342,.488),.012,BRASS,8)
                turned((0,-.35,.622),[(-.023,.121),(0,.154),(.036,.133),(.048,.071)],BRASS,23,FRONT)
                ring((0,-.397,.622),.114,.006,GOLD,FRONT,22)
                rose((0,-.401,.622),.088,8)


def entry():
    with place((0,-3.586,0),pi):
        with block("Entry - scalloped pine doorway",.01):
            outline([(-.765,.006),(.765,.006)]+arch(.0,1.771,.765,.719),-.058,.109,BARK)
            outline([(-.682,.011),(.682,.011)]+arch(0,1.759,.682,.641),-.123,.055,SEA)
            for s in [-1,1]:
                box((.73*s,-.158,.868),(.112,.224,1.744),CEDAR)
                for z,h in [(.533,.764),(1.343,.655)]:
                    with place((s*.308,-.161,z)):
                        panel(.532,h,.051,JADE,NAVY,.052)
            box((0,-.171,1.784),(1.334,.057,.094),NAVY)
            box((0,-.176,.97),(1.338,.045,.06),NAVY)
            box((0,-.179,.839),(.061,.05,1.673),NAVY)
            moulding(0,-.139,1.749,.789,.789,.111,.183,CEDAR)
            outline(arch(0,1.792,.609,.568),-.159,.019,"Glass_9ec5c1")
            for j in range(1,6):
                a=j*pi/6
                beam((0,-.184,1.8),(.604*cos(a),-.184,1.8+.57*sin(a)),.034,NAVY)
        with block("Entry - hand-cast ironwork"):
            for j in range(3):
                z=.313+.616*j
                outline([(-.72,z-.026),(-.489,z-.012),(-.444,z),(-.489,z+.017),(-.72,z+.026)],-.197,.038,IRON)
                for x in [-.649,-.493]:
                    ball((x,-.229,z),.013,BRASS,7,4)
            turned((.507,-.198,1.049),[(0,.062),(.018,.068),(.029,.05),(.081,.022)],BRASS,15,FRONT)
            ball((.507,-.295,1.049),.052,GOLD,14,7)
            rose((.0,-.203,1.802),.112)
            for d in [0,1]:
                box((0,-.227,.963+.025*d),(.438,.045,.109-d*.055),BRASS if d==0 else ESPRESSO)
        for s in [-1.,1.]:
            lantern(1.186*s,-.091,1.705,.817)
        with block("Entry - gilded fan crest"):
            for s in [-1,1]:
                scroll(.1*s,-.092,2.672,.523,.168,s,GILT,.011)
            turned((0,-.045,2.741),[(0,.154),(.041,.148),(.072,.132)],SEA,18,FRONT)
            ring((0,-.119,2.741),.128,.008,BRASS,FRONT,21,6)
        seal((0,-.128,2.741),.257)



def mudroom():
    with place((-2.548,-3.254,0),pi):
        with block("Entry bench and pigeonholes",.011):
            for j in range(10):
                box(((j-4.5)*.182,.191,1.101),(.177,.061,2.127),pick(GRAIN))
            for z,w,d in [(.064,1.82,.51),(.389,1.81,.541),(.439,1.901,.584),
                          (1.638,1.81,.139),(2.077,1.929,.455),(2.129,1.843,.351)]:
                box((0,.018,z),(w,d,.065),OAK if z in [.439,2.129] else BARK)
            for s in [-1.,1.]:
                box((s*.871,.031,1.077),(.09,.314,2.038),CEDAR)
                box((s*.347,.011,.223),(.052,.483,.394),CEDAR)
                beam((s*.851,.0,1.729),(s*.85,-.186,2.045),.071,BRONZE)
        with block("Entry - hooks, boots and walking canes"):
            for j in range(6):
                p=V((.288*(j-2.5),-.079,1.627))
                turned(p,[(0,.042),(.019,.048),(.024,.034)],GILT,12,FRONT)
                pipe([p,p-Y*.104-UP*.03,p-Y*.146+UP*.018,p-Y*.142+UP*.051],.013,BRONZE,7)
                ball(p-Y*.142+UP*.051,.018,GOLD,8,4)
            for j in range(2):
                p=V((-.631+j*.211,-.064,.103))
                turned(p,[(0,.073),(.039,.087),(.128,.066),(.218,.083),(.239,.089),(.249,.06)],"Leather_552c22",14)
                with place(p,scale=(.97,1.46,.86)):
                    ball((0,-.048,.051),(.103,.072),"Leather_78412c",13,7)
                ring(p+UP*.183,.08,.009,BRASS,UP,11)
            for j,s in enumerate([1,-1]):
                x=.629+j*.119
                pipe([(x,.014,.464),(x+s*.027,-.048,1.419),(x+s*.029,-.049,1.584)],.018,BARK,7)
                pipe(bezier((x+s*.029,-.049,1.58),(x+s*.046,-.083,1.655),
                            (x+s*.155,-.151,1.619),(x+s*.119,-.157,1.547),9),.019,BRASS,8)
            # Hanging scarf with two woven end panels.
            for j in range(2):
                rows=[]
                for row in range(18):
                    t=row/17
                    rows.append([(-.449+i*.019+.053*sin(t*2)-.027*j,-.214-.024*sin(1.71*i+t*3)-.044*j,
                                 1.674-(.882-.212*j)*t+.018*sin(i*.46+t*2)) for i in range(9)])
                for row in range(17):
                    for i in range(8):
                        face([rows[row][i],rows[row+1][i],rows[row+1][i+1],rows[row][i+1]],
                             ECRU if row in [12,15] else RED,True)
                for p in rows[-1]:
                    rod(p,V(p)-UP*.069,.007,ECRU,5)
            hat=V((.143,-.123,1.557))
            turned(hat,[(0,.139),(.02,.169),(.038,.124),(.091,.107),(.116,.09),
                        (.14,.059)],'Fabric_356069',17,(0,-1,.23))
            for i in range(3):
                y=-.08+.01*i
                box((.667,y,.18+i*.069),(.309,.298,.065),pick([RED,ECRU,INDIGO]),(0,0,.07*i))
        with block("Entry - folded rain umbrella, rib and handle"):
            with place((-.727,-.187,.531),rot=(0,.059,-.042)):
                rod((0,0,.02),(0,0,1.134),.012,BRONZE,9)
                turned((0,0,0),[(0,.006),(.086,.013),(.112,.031)],BRASS,9)
                for i in range(11):
                    a=tau*i/11
                    b=tau*(i+1)/11
                    rib=X*cos(a)+Y*sin(a)
                    q=X*cos(b)+Y*sin(b)
                    m=(rib+q).normalized()
                    for start,end,rr,qq in [(.104,.386,.019,.048),(.386,.664,.048,.055),
                                            (.664,.795,.055,.049),(.795,.92,.049,.082)]:
                        for v,w in [(rib,m),(m,q)]:
                            def fold(d,u,r):
                                return d*r*(1.07 if d==m else .901)+UP*u
                            face([fold(v,start,rr),fold(w,start,rr),fold(w,end,qq),fold(v,end,qq)],
                                 RED if i%2 else 'Fabric_812838')
                    pipe([UP*.112+rib*.019,UP*.386+rib*.041,UP*.664+rib*.048,UP*.795+rib*.044,
                          UP*.92+rib*.075],.0021,BRONZE,4)
                    ball(UP*.92+rib*.075,.0043,GOLD,6,3)
                turned((0,0,.65),[(0,.061),(.029,.061)],'Leather_9d5532',11)
                pipe(bezier((0,0,1.119),(0,0,1.201),(.153,.0,1.203),(.137,0,1.094),12),.0174,CEDAR,8)
                ball((.137,0,1.093),.018,BRASS,6,4)
            for j in range(3):
                p=V((-.183+j*.027,-.212,1.576))
                ring(p,.034,.005,BRASS,Y,17,6)
                q=p-UP*(.108+j*.012)
                rod(p-UP*.03,q,.0056,BRASS,7)
                for h in [0,.016]:
                    rod(q+h*UP,q+h*UP+X*.021,.0058,BRASS,6)
        parcel(.164,-.031,.471,.469,.327,.232,-.09)
        parcel(.021,-.024,.705,.327,.262,.149,.113)
