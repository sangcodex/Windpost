"""Street food, the dockside catch and the flower-and-produce arcade."""
from frame import *
from bakery import loaf, croissant, plate, CREAMWARE
from library import stack, paper_roll


def stein(p,a=0.,full=True):
    with place(p,a):
        turned((0,0,0),[(0,.054),(.018,.061),(.032,.065),(.111,.062),
                         (.132,.055),(.15,.057),(.151,.052),(.135,.052)],pick([BUTTER,SEA,JADE]),13)
        for h in [.021,.136]:
            ring((0,0,h),.061,.0051,BRASS,UP,14,4)
        ring((.063,0,.081),.043,.011,OAK,Y,13,5)
        if full:
            turned((0,0,.141),[(0,.049),(.006,.053)],"Ceramic_bd5e27",16)
            for i in range(9):
                d=X*cos(i*2.399)+Y*sin(i*2.399)
                ball(d*.031+UP*U(.145,.17),U(.013,.031),CREAMWARE,7,4)
            ball((-.015,-.054,.143),(.015,.031),CREAMWARE,8,5)


def tap(x,y,z):
    with place((x,y,z)):
        turned((0,0,0),[(0,.081),(.021,.085),(.036,.056),(.067,.037),(.241,.032),
                         (.267,.054),(.298,.071),(.334,.043),(.36,.016)],BRASS,13)
        for h in [.069,.22,.241]:
            ring((0,0,h),.036,.005,BRONZE,UP,13,4)
        pipe(bezier((0,0,.283),(0,-.146,.296),(0,-.176,.262),(0,-.177,.184),10),.017,BRASS,7)
        ring((0,-.177,.188),.017,.004,IRON,UP,9,4)
        rod((0,.013,.321),(0,.064,.412),.009,DARK,7)
        ball((0,.064,.427),(.024,.046),ENAMEL,8,6,(0,.4,1))


def inn():
    posts(2.465,OXBLOOD)
    awning(2.465,[WINE,WINE,CREAM],12)
    counter(.958,1.886,.762,OXBLOOD,True)
    with block("Taproom - brass footrest and medallion"):
        rod((-.909,-.456,.177),(.909,-.456,.177),.021,BRASS,9)
        for s in [-1.,1.]:
            for x in [.394,.819]:
                rod((s*x,-.303,.143),(s*x,-.456,.177),.016,BRONZE,7)
            scroll(.244*s,-.328,.371,.398,.25,s,BRASS,.012)
            scroll(.588*s,-.331,.422,.232,-.095,s,GOLD,.008)
        p=V((0,-.351,.472))
        turned(p,[(0,.208),(.036,.213),(.056,.191)],CEDAR,22,FRONT)
        ring(p+FRONT*.053,.197,.012,GOLD,FRONT,22)
        turned(p+FRONT*.056,[(0,.16),(.018,.162)],JADE,20,FRONT)
        for i in range(8):
            d=X*cos(i*pi/4)+UP*sin(i*pi/4)
            ball(p+d*.177+FRONT*.059,.012,BRASS,7,4)
        for s in [-1.,1.]:
            root=p+FRONT*.078
            pipe([root-UP*.093,root+X*.063*s,root+X*.084*s+UP*.099],.0058,GOLD,6)
            for j in range(4):
                q=root+X*s*(j*.012+.027)+UP*(j*.033-.039)
                rod(q,q+X*s*.039+UP*.012,.009,CREAM,5,.001)
        rose(p+FRONT*.077+UP*.034,.061)
    with block("Taproom - back rack",.006):
        for z in [1.228,1.572]:
            box((0,.362,z),(1.839,.232,.044),CEDAR)
            box((0,.254,z+.043),(1.853,.022,.051),OAK)
            for x in [-.704,.704]:
                beam((x,.449,z-.174),(x,.328,z-.035),.034,OAK)
    with block("Taproom - ale casks, taps and bottles"):
        for i in range(11):
            x=-.771+.154*i
            flask((x,.368,1.251),U(.213,.298),pick(["Ceramic_286353","Ceramic_586640","Ceramic_72362d"]))
        for i in range(7):
            x=-.761+.163*i
            stein((x,.361,1.594),U(-.5,.74),False)
        for i in [0,1]:
            tap(.344+.219*i,.103,.959)
        for p,a in [((.147,-.239,.958),.161),((.339,-.206,.958),.84),((.546,-.237,.958),-.21)]:
            stein(p,a)
        with place((-.395,-.055,.986),-.215):
            plate((0,0,0),CREAMWARE,.213)
            loaf((-.051,-.024,.034),.74,-.43)
            croissant((.13,.034,.049),.457,.864)
    with block("Taproom - folded bar linen"):
        rows=[]
        for j,(y,z) in enumerate([(.237,.974),(.0,.977),(-.348,.978),(-.397,.954),(-.411,.846),(-.397,.704)]):
            rows.append([V((-.793+.017*i,y+.009*cos(i*.947+j),z+.006*sin(i*.74))) for i in range(12)])
        for i in range(11):
            for j in range(len(rows)-1):
                face([rows[j][i],rows[j+1][i],rows[j+1][i+1],rows[j][i+1]],CREAM if i not in [1,9] else VELVET)
        for q in rows[-1]:
            rod(q,q-UP*.039,.004,CREAM,5)
        rope((-.902,.217,2.19),(.905,.217,2.19),.21,.007,BRONZE)
        for j in range(8):
            p=V((j*.183-.676,.216,2.14-.124*sin(j*.42)))
            ring(p,.038,.005,GOLD,FRONT,12)
            turned(p-UP*.184,[(0,.055),(.011,.057),(.033,.021),(.118,.065),
                               (.171,.065),(.172,.057)],BRONZE,11)
    lantern((-.908,-.291,1.99),1.082)
    lantern((.906,-.291,1.99),1.082)
    footed_vase(.765,.047,.959,.791,"Ceramic_347570",PINK)
    cask(-.946,.022,.0,.592)


def fish_body(p,s=1.,rot=(0,0,0),mode=0):
    with place(p,rot,scale=s):
        base=["Metal_40817d","Metal_427385","Metal_828362"][mode%3]
        shade=["Ceramic_c98d62","Ceramic_cea968","Ceramic_9fb9b1"][mode%3]
        rows=[]
        for x,w,h in [(-.168,.019,.019),(-.151,.037,.037),(-.096,.051,.062),
                      (-.021,.053,.067),(.046,.044,.057),(.094,.024,.03),(.126,.013,.018)]:
            rows.append([V((x,w*cos(a),h*sin(a))) for a in [j*tau/14 for j in range(14)]])
        sweep(rows,base)
        for side in [-1.,1.]:
            rib=[V((-.154,side*.024,-.017)),(-.098,side*.05,-.026),
                 (.006,side*.046,-.029),(.087,side*.022,-.011)]
            pipe(rib,.0063,shade,5)
            q=V((-.121,side*.044,.015))
            rod(q,q+Y*.007*side,.014,GOLD,9)
            rod(q+Y*.007*side,q+Y*.011*side,.009,INK,8)
            ball(q+Y*.012*side+UP*.004-X*.003,.0039,LACE,6,3)
            for j in range(5):
                u=j*.032-.074
                ball((u,(.053-.018*j/5)*side,.027),.0048,shade,6,3)
            outline([(-.068,.019),(-.012,-.017),(-.012,-.046),(-.081,-.01)],side*.052,.007,shade)
            outline([(.089,.0),(.171,.067*side),(.158,.018*side),(.135,.0)],0,.014,shade)
        outline([(-.072,.051),(-.017,.106),(.059,.046)],0,.014,base)
        pipe([(-.169,-.019,-.011),(-.14,-.041,-.013),(-.119,-.039,-.021)],.004,INK,5)


def basket(p,s=1.,color=OAK):
    with place(p,scale=s):
        turned((0,0,0),[(0,.194),(.225,.237),(.284,.258),(.282,.239),(.104,.197)],color,18)
        for j in range(7):
            ring((0,0,.034+j*.039),.208+.009*j,.012,pick(HONEY),UP,17,4)
        for j in range(13):
            d=X*cos(j*tau/13)+Y*sin(j*tau/13)
            rod(d*.196,d*.263+UP*.274,.009,BRONZE,6)
        ring((0,0,.276),.261,.013,CORD,UP,18,5)
        pipe(bezier((-.258,0,.259),(-.289,.051,.614),(.286,.037,.639),(.264,0,.259),14),.015,BRONZE,6)


def fish():
    counter(.823,1.847,.741,SEA,False)
    with block("Quay - canted trays and canopy frame",.007):
        for s in [-1,1]:
            p=V((s*.802,.259,.0))
            box(p+UP*.909,(.083,.081,1.818),CEDAR)
            beam(p+UP*1.38,p-X*.29*s+UP*1.713,.062,OAK)
        box((0,.247,1.742),(1.973,.095,.071),SEA)
        with place((0,-.066,.91),rot=(.192,0,.0)):
            for j in range(3):
                x=(j-1)*.564
                box((x,0,.0),(.551,.541,.043),NAVY)
                for s in [-1.,1.]:
                    box((x+.264*s,0,.057),(.034,.529,.104),pick(GRAIN))
                    box((x,.257*s,.057),(.555,.032,.104),PINE)
        # The supports lie outboard of the display.
        for s in [-1,1]:
            beam((s*.813,.478,2.014),(s*.813,-.284,1.877),.051,OAK)
            box((s*.813,.274,1.881),(.057,.057,.237),BARK)
    with block("Quay - cold jars and laid catch"):
        with place((0,-.066,.91),rot=(.192,0,.0)):
            for i in range(3):
                x=(i-1)*.564
                for j in range(32):
                    q=V((x+U(-.214,.214),U(-.22,.22),.047))
                    ball(q,(U(.041,.066),U(.023,.037)),pick(["Ceramic_abcacf","Ceramic_e6f1dc","Ceramic_e6e7cc"]),6,3)
                for j in range(4):
                    fish_body((x+.014*cos(j),-.181+j*.121,.115),
                              U(.956,1.17),(1.214,0.,U(-.132,.132)+(pi if j%2 else 0)),i+j)
        for j in range(3):
            p=V((.342+j*.219,.236,1.721))
            ring(p,.024,.004,IRON,X,11,4)
            wire=[p,p-UP*(.123-.012*j)]
            pipe(wire,.0043,CORD,5)
            fish_body(wire[-1]-UP*.132,1.01,(.0,-pi*.476,.112*j),j)
        for s in [-1,1]:
            wrap((s*.807,.259,1.647),rows=5)
        basket((-.916,-.193,.0),.712)
        basket((.686,-.344,.0),.778,SEA)
        for j in range(13):
            q=V((.68+U(-.108,.117),-.345+U(-.071,.085),.182+U(-.032,.016)))
            ball(q,(.037,.063),pick([NAVY,SEA,INK]),9,5,(.23,U(.24,.94),1.))
        basket((.046,-.017,.278),.918)
        for i in range(3):
            fish_body((-.932+.056*i,-.219,.195),.623,(.0,-.87,.44*i),i)
        for j in range(4):
            ring((-.529,.0,.289+.032*j),.139,.019,CORD,UP,19,6)
    with block("Quay - fishing net, corks and floaters"):
        def point(u,v):
            return V((-.721+.746*u+.066*sin(v*pi),.137+.073*sin(pi*u)*v,
                      1.68-.096*sin(u*pi)-v*(.396+.049*cos(u*6.7))))
        for j in range(13):
            u=j/12
            pipe([point(u,k/10.) for k in range(11)],.0039,CORD,4)
            if not j%2:
                p=point(u,.019)
                ball(p,(.041,.061),LACE if j%4 else ENAMEL,8,5)
                ring(p,.041,.005,BRONZE,UP,9,4)
        for j in range(8):
            wire=[point(k/16.,j/7.) for k in range(17)]
            pipe(wire,.0039,CORD,4)
        with place((.919,.082,.024),rot=(.014,.078,.061)):
            rod((0,0,.045),(0,0,1.73),.024,HONEY[2],9)
            outline([(-.039,1.746),(-.089,1.219),(-.069,1.048),(.067,1.048),
                     (.089,1.219),(.039,1.746)],0,.036,SEA)
            box((0,-.024,1.223),(.159,.013,.057),BUTTER)
        rod((-.851,.314,2.005),(.848,.314,2.005),.027,SEA,8)
        for i in range(8):
            edges=[]
            for x in [-.94+.235*i,-.94+.235*(i+1)]:
                edges.append([(x,.454-.863*t,2.135-.218*t-.054*sin(pi*t)+.025*cos(x*9))
                              for t in [j/11 for j in range(12)]])
            for j in range(11):
                face([edges[0][j],edges[0][j+1],edges[1][j+1],edges[1][j]],
                     VELVET if i%2 else CREAM,True)
            pipe([edges[0][-1],edges[1][-1]],.013,SEA,6)
    lantern((-.817,-.251,1.79),.816)
    with place((.101,-.391,.699),rot=.0,scale=.625):
        with block("Quay - hammered copper fish plaque",.006):
            box((0,.0,.0),(.88,.067,.293),NAVY)
        with block("Quay - silver salmon emblem"):
            fish_body((.0,-.066,.0),1.621,(0,.02,0),0)


def produce_bin(p,shade,kind):
    with place(p):
        with block("Exchange - fruit slats",.004):
            box((0,.0,.015),(.391,.521,.031),CEDAR)
            for s in [-1.,1.]:
                for h in [.046,.12]:
                    box((s*.183,0,h),(.028,.513,.064),OAK)
                    box((0,s*.241,h),(.389,.029,.064),PINE)
            for s in [-1.,1.]:
                for d in [-1.,1.]:
                    box((s*.155,d*.215,.093),(.037,.032,.167),BARK)
        with block("Exchange - seasonal market produce"):
            for i in range(14):
                x=(i%3-1)*.104
                y=(i//3-1.5)*.105
                z=.125+U(.0,.031)
                if i>=12:
                    x=U(-.054,.054)
                    y=U(-.123,.132)
                    z=.191
                q=V((x,y,z))
                if kind==0:
                    ball(q,(.067,.063),pick(shade),8,5)
                    rod(q+UP*.039,q+UP*.086,.005,BARK,5)
                    leaf(q+UP*.063,(.033,-.02,.028),.021,pick(HERBS),normal=UP)
                elif kind==1:
                    d=V((.1*sin(i*5.6),.34,.756)).normalized()
                    turned(q-UP*.061,[(0,.009),(.121,.029),(.16,.032)],pick(shade),8,d)
                    for j in range(3):
                        v=d*.149-UP*.056
                        leaf(q+v,(.066*cos(j*2.4),.065*sin(j*2.4),U(.072,.122)),.017,pick(HERBS),normal=FRONT)
                elif kind==2:
                    turned(q-UP*.041,[(0,.03),(.022,.054),(.077,.051),(.113,.024),(.136,.016)],
                           pick(shade),10,(.141*cos(i*2.3),.019,1))
                    leaf(q+UP*.071,(-.06,.012,.031),.034,pick(HERBS),normal=UP)
                else:
                    ball(q,(.071,.061),pick(shade),9,5)
                    for j in range(5):
                        leaf(q-UP*.014,(.093*cos(j*2.4),.088*sin(j*2.4),.076),
                             .048,pick(shade),True,(.46*cos(j*2.4),.53*sin(j*2.4),1))
            for x in [-.122,.127]:
                rivet((x,-.261,.126),r=.009)


def market():
    posts(2.286,SEA)
    awning(2.286,[SEAFOAM,CREAM,APRICOT,CREAM],12,True)
    counter(.849,1.933,.819,JADE)
    colorset=[colors("Fruit","c13b31 db771e c44538 ec6130"),
              colors("Fruit","d26625 ef992a e88527"),
              colors("Fruit","703856 6d4269 4b3656"),HERBS]
    for i in range(4):
        produce_bin((-.638+i*.421,-.061,.85),colorset[i],i)
    with block("Exchange - striped yard goods"):
        for j in range(8):
            c=V((-.753+.202*j,.322,1.339+.047*(j%2)))
            d=V((.0,-1,.046))
            tone=[WINE,APRICOT,CREAM,SEAFOAM,VELVET,ENAMEL,LACE,NAVY][j]
            rod(c-Y*.082,c+Y*.156,.097,tone,13)
            for r in [.032,.057,.082]:
                ring(c-Y*.086,r,.0029,CREAM if j%2==0 else CORD,d,16,4)
            rod(c-Y*.086,c-Y*.101,.014,BARK,9)
        box((0,.329,1.216),(1.827,.321,.052),OAK)
        for i in range(5):
            c=V((-.157,.041,.302+.063*i))
            box(c,(.528,.371,.06),[JADE,CREAM,WINE,VELVET,APRICOT][i],(0,0,.012*i))
            for s in [-1,1]:
                box(c+X*.187*s-Y*.19,(.023,.012,.059),CREAM)
    apple_basket(.593,.021,.269,.637)
    footed_vase(-.789,-.349,.0,.897,SEA,PINK)
    with block("Exchange - flower crowns"):
        for j in range(5):
            p=V((-.751+.36*j,.295,1.526))
            wire=bezier(p+UP*.362,p+UP*.287+X*.126,p+UP*.174-X*.113,p,11)
            pipe(wire,.009,CORD,5)
            bouquet(p,.114,[PINK,BLUEBELL,BLUEBELL][j%3],13,.064)
        rope((-.972,-.455,1.923),(.972,-.455,1.923),.127,.009,BRONZE)
        for j in range(9):
            p=V((-.833+.207*j,-.458,1.919-.126*sin(pi*(j+1)/10)))
            outline([(p.x-.074,p.z),(p.x+.071,p.z),(p.x,p.z-.119)],p.y,.007,
                    [APRICOT,CREAM,WINE][j%3])
    lantern((.92,-.247,1.906),.75)
