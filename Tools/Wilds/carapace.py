"""The old miner of the copper galleries and the lantern-weaving spider."""
from forms import *

HIDE="Leather_Coal_23353F"
LOW="Ceramic_BlueDepth_163D4B"
JADE="Ceramic_Chrysocolla_217E83"
EDGE="Ceramic_Celadon_49B8AF"
RUST="Ceramic_OldLacquer_99412E"
RED="Ceramic_Tide_Claw_CD5231"
ORA="Ceramic_Coral_EE8050"
AQUA=("Ceramic_Azurite_173978","Ceramic_Azurite_1866A3","Ceramic_Verdigris_18B4B9",
      "Eye_BrightOre_7BF7E8")
LILAC=("Ceramic_Plum_4B305C","Ceramic_Hyacinth_7D59A8","Ceramic_Lilac_9F83E0","Eye_Lavender_EAC9FE")
TOPAZ=("Ceramic_Amber_9E5322","Ceramic_Autumn_C2883C","Ceramic_Honey_FCB146","Eye_Pear_FFF9BA")


def gate(k,c,d,r,axes=(0,0,1)):
    center=V(c)
    raised(k,center,d,r,STORM,.041,GOLD,15)
    raised(k,center+d*.032,d,r*.53,COAL,.026,LIGHT,14)
    ring(k,center+d*.027,d,r*.788,.007,BRONZE,21,5)
    a,b=frame(d,axes)
    for j in range(6):
        v=a*cos(j*tau/6)+b*sin(j*tau/6)
        k.oval(center+v*r*.774+d*.027,(.013,)*3,LIGHT,7,3)


def core_shell():
    pivot("Armor",(0,-.15,1.02),"Body")
    pivot("Core",(0,-.91,1.03),"Body")
    pivot("BackPlate",(0,.42,1.24),"Armor")
    for side,s in SIDES:
        pivot("Plate"+side,(s*.697,.056,1.21),"Armor")
    weak=P("Resonator - the lost miner's lamp","Core")
    c=V((0,-.89,1.03))
    raised(weak,c,-Y,.271,BRONZE,.088,LIGHT,28)
    ring(weak,c-Y*.061,-Y,.193,.019,COAL,24)
    for j in range(8):
        a=j*tau/8
        b=X*cos(a)+Z*sin(a)
        weak.oval(c+b*.216-Y*.054,(.019,.023,.019),GOLD,8,4)
    weak.oval(c-Y*.052,(.171,.105,.17),EMBERS,13,8,power=.81)
    jewel=P("Quartz aperture - overlapping faceplate","Armor")
    shield=[(-.287,-1.037,1.171),(-.139,-1.031,1.276),(.139,-1.031,1.276),
            (.287,-1.037,1.171),(.294,-1.036,1.019),(.197,-1.014,.873),
            (.0,-1.005,.788),(-.197,-1.014,.873),(-.294,-1.036,1.019)]
    plate(jewel,shield,(0,-.082,0),JADE,.127)
    jewel.rim([V(p)-Y*.071 for p in shield],.0173,GOLD,7)
    ring(jewel,(0,-1.123,1.026),-Y,.163,.018,LOW,19)
    ring(jewel,(0,-1.13,1.026),-Y,.148,.009,LIGHT,19)
    # A glowing split rune aligned to the exposed resonator.
    for s in [-1.,1.]:
        wire(jewel,[(0,-1.126,1.149),(.075*s,-1.127,1.057),(.036*s,-1.133,.995),
                    (.062*s,-1.137,.962),(0,-1.135,.887)],.011,EMBERS,6,1)
    for side,s in SIDES:
        shellpart=P("Armour - fluted side "+side,"Plate"+side)
        center=V((s*.724,.037,1.254))
        shellpart.oval(center,(.528,.752,.371),JADE,22,12,(.02,s*.28,s*.057),.81,
                       tint=lambda p,i,j:(.61+.39*j/12,.59+.41*j/12,.68+.32*j/12))
        rim=ellipse((.723*s,.031,1.175),(.526,.724),32)
        shellpart.rim([V((v.x,v.y,v.z-(v.x*s-.724)*.256)) for v in rim],.0251,EDGE,7)
        for j in range(7):
            y=-.522+j*.18
            u=(y-.034)/.724
            x=.729+.492*sqrt(1-u*u)
            p=V((x*s,y,1.196-.062*u*u))
            point=p+V((.177*s,.051+.095*u,.113+.163*j/6))
            crystal(shellpart,p-X*s*.091,point,.084 if j%2 else .11,AQUA,6)
            shellpart.oval(p+Z*.033,(.048,.052,.068),PATINA,8,4)
        for j in range(5):
            t=j/4.
            path=[(s*(.444+.139*i),-.47+t*.959+.043*sin(i*.86),1.584-.082*cos(t*pi*2)-.28*(i*.24)**2) for i in range(5)]
            wire(shellpart,path,[.009,.021,.027,.022,.007],pick([PATINA,GOLD,EDGE]),6,2)
        for j in range(27):
            a=j*2.368
            r=.77*sqrt((j+.68)/27.)
            p=center+V((s*.536*r*cos(a),.725*r*sin(a),.332*sqrt(1.-r*r)-.118*r*cos(a)))
            crystal(shellpart,p-Z*.058,p+V((s*rand(-.103,.153),rand(-.105,.121),rand(.046,.289))),rand(.042,.12),
                    AQUA if j%7 else TOPAZ,5 if j%3 else 6)
        # Brass eyelet plates support the old miner's pack.
        for j in range(4):
            p=V((s*(.54+.129*j),-.724+.029*j,1.328-.025*j))
            shellpart.oval(p,(.036,.032,.036),GOLD,9,5)
            shellpart.disk(p-Y*.028,-Y,.018,.009,LIGHT,7)
    crest=P("Armour - blue copper geode","BackPlate")
    crest.oval((0,.238,1.303),(.772,.634,.359),LOW,23,11,power=.86)
    for j in range(31):
        angle=j*2.39
        factor=sqrt((j+.14)/31)
        r=V((cos(angle),sin(angle),0))
        p=V((r.x*.659*factor,.219+r.y*.599*factor,1.551-.12*factor))
        h=(.687-.302*factor)*rand(.73,1.17)
        q=p+r*factor*rand(.092,.325)+Z*h
        crystal(crest,p-Z*.072,q,rand(.107,.207),AQUA if j%8 else TOPAZ,6)
    for s in [-1.,1.]:
        wire(crest,[(s*.616,-.454,1.4),(s*.393,-.282,1.646),(s*.287,0,1.784),
                    (s*.452,.566,1.571),(s*.468,.774,1.258)],.029,BRONZE,7)
    cargo=P("Miners' tools - strapped hammer and specimen case","BackPlate")
    cargo.oval((0,.822,1.283),(.473,.121,.279),COCOA,20,8,power=.57)
    panel(cargo,(0,.917,1.298),.834,.182,.433,LEATHER,.24)
    for j in range(4):
        panel(cargo,(0,1.016,1.12+j*.112),.829,.052,.102,pick([OAK,HONEY,DARKWOOD]),.22)
    for s in [-1.,1.]:
        x=.274*s
        panel(cargo,(x,1.041,1.294),.093,.042,.505,BRONZE)
        for z in [1.084,1.484]:
            raised(cargo,(x,1.068,z),Y,.037,COAL,.013,LIGHT,8)
    panel(cargo,(0,1.055,1.344),.135,.057,.178,GOLD)
    cargo.disk((0,1.092,1.376),Y,.034,.017,COAL,8)
    wire(cargo,[(-.697,.975,1.056),(-.188,1.073,1.425),(.637,1.022,1.923)],.044,OAK,10)
    wire(cargo,[(.244,1.004,2.088),(.427,1.036,2.031),(.648,1.042,1.91),
                (.778,1.012,1.705),(.841,.974,1.49)],[.017,.056,.089,.059,.012],STORM,9,3,Y)
    cargo.oval((.618,1.045,1.913),(.081,.104,.11),BRONZE,11,6)
    wire(cargo,[(-.427,.99,1.398),(-.446,1.113,1.312),(-.377,1.136,1.168)],.026,BRIDLE)
    wire(cargo,[(.126,1.02,1.698),(.221,1.134,1.586),(.276,1.057,1.496)],.029,BRIDLE)


def broadclaw(side,s):
    pivot("Arm"+side,(.814*s,-.392,.867),"Body")
    pivot("Claw"+side,(1.375*s,-1.013,.804),"Arm"+side)
    pivot("Pincer"+side,(1.501*s,-1.357,1.057),"Claw"+side)
    k=P("Merus - armored forearm "+side,"Arm"+side)
    p=V((s*.822,-.451,.87))
    elbow=V((s*1.312,-.647,.743))
    finger=V((s*1.375,-1.013,.804))
    wire(k,[p,p.lerp(elbow,.3),elbow,finger],[.186,.254,.216,.151],RUST,12,2,Z)
    for j in range(3):
        q=p.lerp(elbow,.29+j*.25)
        n=(elbow-p).normalized()
        ring(k,q,n,.229-.022*j,.037,ORA if j<2 else BRONZE,13)
    gate(k,elbow+X*s*.182,X*s,.143)
    palm=P("Crusher - palm and opposing beak "+side,"Claw"+side)
    palm.oval((1.449*s,-1.269,.89),(.415,.441,.353),RED,23,12,(.162*s,.013,.035*s),.818,
              tint=lambda p,i,j:(.51+.49*j/12,.44+.56*j/12,.37+.63*j/12))
    wire(palm,[(1.327*s,-1.017,.817),(1.492*s,-1.376,.734),(1.37*s,-1.656,.693),
               (1.21*s,-1.845,.746),(1.03*s,-1.983,.884)],
         [(.22,.205),(.363,.231),(.232,.142),(.138,.093),(.009,.014)],
         lambda i,j: LOW if j>=7 else (GOLD if j==6 else ORA),15,3,X)
    for j in range(5):
        t=j/4
        p=V((s*(1.428-.252*t),-1.596-.263*t,.765))
        wire(palm,[p,p+Z*.087,p+Z*(.102+.052*sin(t*2.6))],[.061,.042,.007],IVORY,7,1,X)
    for j in range(7):
        p=V((1.61*s,-1.11-.051*j,1.121))
        point=p+V((s*(.19-.084*j/6),-.089,.235-.117*j/6))
        crystal(palm,p-Z*.106,point,.064,TOPAZ if j%2 else AQUA,5)
    ring(palm,(1.407*s,-1.131,.863),(.16*s,-1.,.04),(.411,.344),.026,BRONZE,24)
    gate(palm,V((1.832*s,-1.271,.894)),X*s,.195)
    for j in range(8):
        t=j/7
        q=V(((1.762-.322*t)*s,-1.456-.198*t,.885+.039*sin(j*2.)))
        palm.oval(q,(.029,.049,.029),pick([ORA,IVORY,RUST]),8,4)
    jaw=P("Crusher - moving nipping claw "+side,"Pincer"+side)
    points=[(1.5*s,-1.36,1.05),(1.464*s,-1.532,1.159),(1.348*s,-1.771,1.244),
            (1.186*s,-1.931,1.18),(1.039*s,-2.01,1.031)]
    wire(jaw,points,[(.239,.166),(.245,.171),(.172,.109),(.088,.067),(.007,.007)],
         lambda i,j: LOW if j>=7 else (GOLD if j==6 else RED),16,3,X)
    wire(jaw,[(1.5*s,-1.376,1.179),(1.423*s,-1.547,1.316),(1.342*s,-1.764,1.348),
              (1.179*s,-1.939,1.219)],[.039,.047,.033,.003],ORA,8,3,X)
    for j in range(4):
        t=j/3.
        p=V((s*(1.434-.222*t),-1.616-.261*t,1.143))
        wire(jaw,[p,p-Z*.069,p-Z*(.122+.036*t)],[.05,.037,.004],IVORY,7,1,X)


def crab_legs(side,s):
    for j,(start,end,extent) in enumerate([(-.332,-.693,2.047),(.082,.426,1.986),(.48,1.235,1.566)]):
        v=V((s*.704,start,.756))
        knuckle=V((s*(1.42-.11*j),end*.834,.904+.119*j))
        toe=V((extent*s,end,.023))
        ankle=knuckle.lerp(toe,.66)+V((s*.145,.049*j,.121))
        lbl=str(j+1)+side
        pivot("Leg"+lbl,v,"Body")
        pivot("Knee"+lbl,knuckle,"Leg"+lbl)
        upper=P("Crab - proximal swimmer "+lbl,"Leg"+lbl)
        wire(upper,[v,v.lerp(knuckle,.22),v.lerp(knuckle,.63),knuckle],
             [.123,(.172,.142),(.123,.112),.09],RUST,11,2,Z)
        ring(upper,v.lerp(knuckle,.42),knuckle-v,.155,.018,ORA,13)
        upper.oval(knuckle,(.136,.13,.141),LOW,12,6)
        lower=P("Crab - articulated carpus "+lbl,"Knee"+lbl)
        wire(lower,[knuckle,knuckle.lerp(ankle,.26),ankle,ankle.lerp(toe,.39),toe],
             [.125,.143,.078,.058,.007],RED,11,3,Y)
        ring(lower,ankle,ankle-knuckle,.078,.016,BRONZE,14)
        tip=V((toe.x*.969,toe.y,.011))
        wire(lower,[ankle.lerp(toe,.31),toe+Z*.035,tip],[.071,.046,.01],LOW,10,2,Y)
        for i in [1,2]:
            q=knuckle.lerp(ankle,.14*i)
            crystal(lower,q-X*s*.051,q+X*s*.123+Z*.174,.072,TOPAZ if j==0 else AQUA)
        raised(lower,knuckle-Y*.113,-Y,.062,BRONZE,.034,LIGHT,10)


def crab():
    pivot("Body",(0,0,.876))
    pivot("Head",(0,-.533,1.063),"Body")
    pivot("Jaw",(0,-.709,.697),"Head")
    pivot("Blink",(0,-.818,1.417),"Head")
    pivot("Lantern",(-.912,-.739,1.832),"Body")
    k=P("Old gallery crab - shell and folded belly","Body")
    k.loft([(.369,.336,.391),(.391,.526,.473),(.468,.756,.641),
            (.557,.912,.733),(.721,1.043,.846),(.884,1.09,.869),
            (.986,1.131,.86),(1.13,1.109,.814),(1.282,.936,.753),
            (1.452,.627,.536),(1.502,.251,.336),(1.52,.091,.114)],
           LOW,n=32,steps=2,power=.87)
    for j in range(5):
        h=.482+j*.082
        w=.57+.077*j
        r=.634+.057*j
        k.rim(ellipse((0,-.024,h),(w,r),32),.044,pick([RUST,RED,ORA]),7)
    k.rim(ellipse((0,.0,.993),(1.128,.872),38,power=.87),.047,EDGE,8)
    for j in range(18):
        u=tau*j/18
        p=V((1.097*cos(u),.846*sin(u),.971))
        k.oval(p,(.034,.034,.034),GOLD,8,5)
    face=P("Prospector - eyestalks and cheek flanges","Head")
    eyes=P("Prospector - ringed amber eyes","Blink")
    jaw=P("Prospector - mandibles and mouthparts","Jaw")
    for side,s in SIDES:
        c=V((s*.423,-.82,1.403))
        n=V((s*.274,-1.,.102)).normalized()
        wire(face,[(s*.338,-.592,1.065),(s*.446,-.713,1.261),c],[.151,.121,.098],RUST,12)
        face.oval(c,(.184,.152,.178),LOW,16,9)
        ring(face,c+n*.124,n,.126,.022,GOLD,21)
        eye(eyes,c+n*.142,n,.116,"Eye_Saffron_FFA421",.94,True)
        wire(face,[(s*.266,-.922,1.46),(s*.376,-.942,1.533),
                   (s*.551,-.882,1.558),(s*.683,-.842,1.52)],
             [.022,.059,.066,.012],JADE,10,3,Z)
        for j in range(3):
            p=V((s*(.65+j*.093),-.762+j*.073,1.039))
            shell(face,[(p,.043),(p+V((s*.019,-.129,.064)),.068),
                        (p+V((s*.083,-.216,.083)),.005)],EDGE,8)
        wire(jaw,[(s*.396,-.713,.809),(s*.314,-.866,.721),
                  (s*.265,-.917,.568),(s*.161,-.986,.588)],
             [.141,.121,.064,.005],RUST,12,3,X)
        wire(jaw,[(s*.312,-.86,.713),(s*.251,-.962,.7),(s*.122,-1.01,.65)],
             [.083,.065,.005],IVORY,10,3,X)
        for j in range(4):
            p=V((s*(.124+j*.041),-.819+j*.005,.634))
            tip=V((s*(.209+j*.083),-1.05-.041*j,.477-.045*j))
            wire(jaw,[p,p.lerp(tip,.47)-Y*.054,tip],[.022,.014,.002],RED,6,3,Z)
        broadclaw(side,s)
        crab_legs(side,s)
    core_shell()
    hook=P("Miner's relic - hanger","Body")
    wire(hook,[(-.754,-.296,1.253),(-.812,-.411,1.803),(-.887,-.663,1.993),
               (-.912,-.743,1.87)],.023,BRONZE,8)
    offset=V((-.075,-.55,.106))
    lamp=P("Miner's relic - brass lamp and wire mesh","Lantern",lambda v:v+offset)
    c=V((-.837,-.189,1.726))
    ring(lamp,c,Y,.061,.009,GOLD,16)
    lamp.loft([(1.262,.097,.097,c.x,c.y),(1.299,.119,.119,c.x,c.y),
               (1.337,.13,.13,c.x,c.y),(1.364,.093,.093,c.x,c.y)],BRONZE,n=14)
    lamp.loft([(1.354,.091,.091,c.x,c.y),(1.438,.102,.102,c.x,c.y),
               (1.562,.092,.092,c.x,c.y)],EMBERS,n=14)
    lamp.loft([(1.548,.124,.124,c.x,c.y),(1.578,.129,.129,c.x,c.y),
               (1.619,.054,.054,c.x,c.y),(1.664,.029,.029,c.x,c.y)],GOLD,n=13)
    for i in range(8):
        p=c+V((.107*cos(i*pi/4),.107*sin(i*pi/4),-.368))
        wire(lamp,[p,p+Z*.211],.0073,COAL,5,1)
    for j in range(4):
        ring(lamp,c-Z*(.361-j*.067),Z,.108,.006,PATINA,14)


def generate(name):
    if name=="CrystalCrab":
        crab()
    else:
        spider()


def spider():
    silk="Fabric_Pearl_E6C6A5"
    shellmat="Ceramic_Plumbago_39305D"
    plum="Fur_Leather_3B233F"
    band="Ceramic_Indigo_584384"
    hot="Eye_Silk_F8776F"
    pivot("Body",(0,.02,.313))
    pivot("Head",(0,-.181,.316),"Body")
    pivot("Jaw",(0,-.244,.262),"Head")
    pivot("Blink",(0,-.328,.349),"Head")
    pivot("Spinner",(0,.34,.291),"Body")
    k=P("Spinneret - silk abdomen","Body")
    center=V((0,.155,.37))
    k.oval(center,(.229,.288,.254),shellmat,26,14,
           tint=lambda p,i,j:(.51+.49*j/14,.42+.58*j/14,.5+.5*j/14))
    k.oval((0,-.084,.329),(.188,.181,.156),plum,20,10,power=.83)
    wire(k,[(0,-.204,.463),(0,-.159,.509),(0,-.024,.474)],[.037,.047,.026],band,10,2,X)
    # An eight-spoked marquetry pattern wraps the abdomen.
    def web(a,r,h=.002):
        return center+V((.229*r*cos(a),.288*r*sin(a),.254*sqrt(1-r*r)+h))
    for j in range(8):
        a=j*tau/8
        path=[web(a,r) for r in [.03,.21,.38,.57,.79,.86,.94,.987,.999]]
        wire(k,path,[.007,.009,.013,.011,.009,.007,.006,.004,.0017],GOLD,5,2,Z)
        for radius in [.43,.764,.91]:
            path=[web(a+u*pi*.25,radius-.049*sin(pi*u),.003) for u in [0,.25,.5,.75,1.]]
            wire(k,path,.004,silk,5,2,Z)
    ring(k,center+Z*.25,Z,.061,.012,LIGHT,15)
    crystal(k,center+Z*.23,center+Z*.318,.062,LILAC,8)
    head=P("Weaver - curved mask","Head")
    head.oval((0,-.203,.331),(.163,.153,.134),band,22,13,power=.78)
    eyes=P("Weaver - lamp eyes","Blink")
    mandibles=P("Weaver - folded fangs","Jaw")
    for side,s in SIDES:
        for j,(x,y,z,r) in enumerate([(.060,-.342,.349,.041),(.134,-.282,.37,.024),
                                       (.078,-.314,.408,.017),(.129,-.269,.418,.014)]):
            n=V((s*x*4.6,-1.,.1+j*.16)).normalized()
            p=V((s*x,y,z))
            head.oval(p,(r*1.22,r,r*1.13),COAL,10,6)
            eye(eyes,p+n*r*.77,n,r,hot if j==0 else EMBERS,.946)
        wire(head,[(s*.008,-.349,.389),(s*.062,-.334,.419),(s*.122,-.287,.444)],
             [.007,.017,.006],LIGHT,6,2,Z)
        wire(mandibles,[(s*.082,-.297,.284),(s*.065,-.362,.245),
                        (s*.057,-.361,.177),(s*.024,-.369,.157)],
             [.038,.036,.016,.0016],lambda i,j:plum if j<3 else IVORY,9,2,X)
        for j in range(3):
            p=V((s*(.109+j*.009),-.284+j*.006,.301))
            tuft(mandibles,p,p+V((s*.027,-.056,-.065-j*.023)),.014,.008,plum,-Y,.23)
        for j,(y,dx,dy,dz) in enumerate([(-.133,.503,-.419,.511),(-.092,.703,-.128,.503),
                (.016,.732,.198,.501),(.101,.512,.468,.531)]):
            key=str(j+1)+side
            p=V((s*.137,y,.302))
            knee=V((dx*.683*s,dy*.822,dz))
            tip=V((dx*s,dy,.006))
            pivot("Leg"+key,p,"Body")
            pivot("Knee"+key,knee,"Leg"+key)
            upper=P("Weaver - trochanter "+key,"Leg"+key)
            upper.oval(p,(.052,.049,.049),plum,10,5)
            wire(upper,[p,p.lerp(knee,.29)-Z*.037,knee],[.033,.044,.024],band,9,3,Y)
            ring(upper,p.lerp(knee,.67)-Z*.022,knee-p,.036,.007,GOLD,11)
            tilt=knee-p
            crystal(upper,knee-Z*.028,knee+.058*tilt.normalized()+Z*.059,.026,LILAC,5)
            lower=P("Weaver - hooked leg "+key,"Knee"+key)
            lower.oval(knee,(.048,.049,.047),GOLD,10,5)
            elbow=knee.lerp(tip,.45)+V((.047*s,.062*dy,.048))
            tars=knee.lerp(tip,.826)+X*.042*s
            wire(lower,[knee,elbow,tars,tip+Z*.015,tip],[.037,.028,.014,.008,.002],
                 lambda i,h:plum if h<5 else band,9,2,Y)
            ring(lower,elbow,tip-knee,.028,.005,hot,10)
            for k0 in range(2):
                q=knee.lerp(elbow,.29+.314*k0)
                tuft(lower,q,q+V((.047*s,.012,-.076)),.014,.011,plum,X*s)
    tail=P("Spinneret - silk gland","Spinner")
    for s in [-1.,1.]:
        wire(tail,[(s*.046,.366,.331),(s*.053,.442,.289),(s*.026,.494,.259)],
             [.037,.032,.016],lambda i,j:band if j<2 else silk,9,2,X)
        ring(tail,(s*.053,.442,.289),(.0,1,-.46),.031,.0074,GOLD,11)
    tail.oval((0,.421,.299),(.048,.064,.047),silk,12,6)
