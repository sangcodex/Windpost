"""Luminous underground ecology, worn field instruments and a warning block."""
from rigging import *
from library import open_book, inkwell, paper_roll
from mechanisms import prism_spire, COPPER

AZURE=colors('Ceramic','224863 1f719b 1b9cb3 4bc5c5')+['Eye_9effff']
INDIGO=colors('Ceramic','363563 23587c 587ac5 637ee2')+['Eye_b1d7f6']
HONEY_ORE=colors('Ceramic','98682d 9b4827 b77d3e e09039')+['Eye_ffcf62']
JADEVEIN=colors('Ceramic','1f5556 258075 49ada1 7bb9ae')+['Eye_c2f7e4']


def ironstone(p,size,z,vein=False):
    x,y,h=p
    count=8
    rim=[]
    for i in range(count):
        a=tau*(i+U(-.12,.12))/count
        rim.append(V((cos(a)*size*U(.8,1.14),sin(a)*size*U(.694,1.02),U(-.06,.06)*z)))
    top=V((x+U(-.12,.18)*size,y+U(-.09,.16)*size,h+z))
    centers=[V((x,y,h)),V((x,y,h+.28*z)),top-UP*z*.213,top]
    loops=[]
    for j,(c,f) in enumerate(zip(centers,[.83,1.,.793,.51])):
        loops.append([c+v*f for v in rim])
    for a,b in zip(loops,loops[1:]):
        for j in range(count):
            face([a[j-1],a[j],b[j],b[j-1]],pick(WET))
    face(loops[-1],pick(WET))
    if vein:
        col=pick([MIST,COPPER,MICA])
        q=loops[2]
        for j in range(4):
            pipe([q[j-1]+UP*.01,q[j]-.021*UP,q[j].lerp(q[j+1],.46)+UP*.013],
                 [.005,.016,.006],col,4)


def quartz():
    with block("Azurite vein - slate and malachite host"):
        ironstone((0,0,-.044),.689,.391,True)
        for i in range(12):
            a=i*2.4
            p=V((cos(a)*.638,sin(a)*.483,-.022))
            ironstone(p,U(.155,.323),U(.158,.487),i%3==0)
        for i in range(42):
            a=i*2.4
            d=V((cos(a),sin(a),0))
            c=V((d.x*.552,d.y*.407,U(.181,.38)))
            rad=U(.046,.115)
            ball(c,(rad,rad*.796),pick([BRONZE,VERDIGRIS,OLD[0],WET[2]]),6,3)
    with block("Azurite vein - secondary fractures"):
        for j in range(34):
            a=j*2.399
            d=V((cos(a),sin(a),0))
            p=V((d.x*.507,d.y*.349,.214))
            u=U(.096,.297)
            q=V((d.x*u,d.y*u,U(.193,.718)))
            prism_spire(p,q,U(.043,.11),pick([AZURE,INDIGO,JADEVEIN,HONEY_ORE]),6)
        for j in range(19):
            a=tau*j/19.
            d=V((cos(a),sin(a),.17))
            p=V((d.x*.69,d.y*.538,.113))
            prism_spire(p,d*U(.121,.263)+UP*U(.129,.392),U(.037,.092),AZURE,5)
    with pivot("Seam",(0,0,.319)):
        with block("Azurite vein - prismatic heart"):
            for j in range(8):
                a=tau*j/8.
                d=V((cos(a),sin(a),U(.137,.381)))
                p=V((d.x*.246,d.y*.132,.266))
                q=d*U(.328,.536)+UP*U(.66,1.27)
                prism_spire(p,q,U(.143,.192),pick([AZURE,INDIGO,AZURE]),6)
            prism_spire((0.,.052,.267),(-.18,.106,1.878),.253,AZURE,7)
            prism_spire((.172,-.074,.26),(.058,-.056,1.546),.136,JADEVEIN,6)
            prism_spire((-.117,-.101,.239),(-.132,-.095,1.226),.141,HONEY_ORE,7)
    locator("Light",(0,-.421,.975))


def cap(root,r,h,palette):
    x,y,z=root
    leaning=U(-.174,.166)
    tx=U(-.22,.23)
    p=V((x,y,z))
    hat=p+UP*h+X*leaning*h+Y*tx*h
    tiny=r<.113
    count=10 if tiny else 19
    segments=5 if tiny else 9
    stem=bezier(p,p+UP*h*.46,hat-UP*h*.43+X*r*.29,hat,segments)
    pipe(stem,[r*(.201+.104*cos(j*.523)) for j in range(len(stem))],'Ceramic_a7b5a3',6 if tiny else 9)
    skirt=stem[segments-2]
    turned(skirt,[(0,r*.148),(.146*r,r*.337),(.191*r,r*.224)],"Eye_87cdcf",7 if tiny else 12)
    radius=[]
    for j in range(count):
        a=j*tau/count
        radius.append(V((cos(a)*r*(1+.079*cos(a*7)),sin(a)*r,(.116*cos(a*3)-.157*sin(a))*r)))
    rows=[]
    for t,w in [(-.018,.919),(.01,1.),(.086,1.026),(.256,.972),
                (.542,.747),(.714,.442),(.774,.281),(.79,.064)]:
        rows.append([hat+UP*(t*r)+d*w for d in radius])
    for i in range(len(rows)-1):
        for j in range(count):
            a,b=rows[i],rows[i+1]
            face([a[j-1],a[j],b[j],b[j-1]],palette[i],True)
    face(rows[-1],palette[-1])
    pipe(rows[1],r*.031,palette[1],5,closed=True)
    for j in range(count):
        a=rows[0][j-1]
        b=rows[0][j]
        tip=hat-UP*r*.157
        face([tip,b,a],palette[0])
        rod(a,tip,r*.013,'Eye_b7f6ea',4)
    if tiny:
        return
    for j in range(12):
        phase=j*2.4
        u=.287+.298*sin(phase)
        w=.994-.704*u*u
        radial=V((cos(phase),sin(phase),0))
        q=hat+UP*(r*u)+radial*r*w+UP*(.088*cos(phase*3)-.149*sin(phase))*r
        ball(q,(r*U(.032,.092),r*.029),MICA if j%3 else TORCH,6,3,radial+UP*u)
    for j in range(3):
        ball(stem[4+j],r*.046,palette[-2],7,4)


def glowcap():
    cap_paint=[
        ["Eye_a7dcca","Eye_b2fdf6","Ceramic_68c9c8","Ceramic_319b9d","Ceramic_296b8e","Ceramic_254a67","Ceramic_346480"],
        ["Eye_d0e5fa","Eye_b7d8f7","Ceramic_968ce2","Ceramic_7667b2","Ceramic_514b85","Ceramic_443762","Ceramic_615684"],
    ]
    with block("Moonfolds - broken slate bed"):
        ironstone((.0,.0,-.027),.354,.174)
        for i in range(11):
            a=tau*i/11
            q=V((cos(a)*.39,sin(a)*.272,-.019))
            ironstone(q,U(.106,.187),U(.083,.164))
            for j in range(6):
                p=q+UP*.076
                d=X*cos(j*2.4)+Y*sin(j*2.4)
                leaf(p,d*.128+UP*U(.091,.264),.036,pick(['Matte_48776a','Matte_5f933f','Matte_37524a']),
                     normal=(d.x,d.y,1))
    with block("Moonfolds - luminous gills and caps"):
        cap((.06,.03,.117),.254,.506,cap_paint[0])
        cap((-.27,.083,.079),.199,.324,cap_paint[1])
        cap((.236,-.139,.086),.163,.281,cap_paint[0])
        for i in range(8):
            a=2.4*i
            q=V((cos(a)*.391,sin(a)*.263,.073))
            cap(q,U(.041,.082),U(.081,.169),cap_paint[i%2])
    locator("Spores",(0,.0,.683))


def signal():
    with block("Foreman's control - anchor and warped rails",.009):
        for j in range(6):
            box(((j-2.5)*.142,.014,.041),(.137,.612,.081),pick(OLD))
        for s in [-1,1]:
            box((s*.283,.024,.548),(.101,.102,1.013),pick(PIT))
            box((s*.283,.024,.184),(.121,.126,.277),DARK)
            beam((s*.283,.021,.476),(s*.283,-.24,.086),.06,CEDAR)
            beam((s*.283,.028,.43),(s*.283,.23,.099),.056,IRON)
        box((0,.04,1.047),(.814,.163,.128),CEDAR)
        box((0,.0,.715),(.63,.312,.465),OXIDE)
        for s in [-1,1]:
            box((0,.0,.72+s*.212),(.661,.359,.062),DARK)
            box((s*.289,-.179,.72),(.043,.066,.418),BRONZE)
            for k in [-1,1]:
                stud((s*.281,-.211,.72+.155*k),r=.017)
        box((-.177,.042,1.354),(.102,.1,.683),CEDAR)
        box((.151,.033,1.29),(.091,.096,.374),IRON)
    with block("Foreman's control - arming ring"):
        turned((0,-.151,.73),[(0,.17),(.057,.184),(.091,.151),(.104,.126)],DARK,19,FRONT)
        ring((0,-.257,.73),.146,.012,BRASS,FRONT,21)
        rod((.0,-.252,.73),(0,-.263,.73),.121,CREAM,17)
        for j in range(19):
            d=UP*cos(j*pi/12-.75*pi)+X*sin(j*pi/12-.75*pi)
            p=V((0,-.266,.73))
            rod(p+d*.091,p+d*.111,.004,OXBLOOD if j>14 else IRON,5)
        for s in [-1.,1.]:
            y=-.145
            a=V((s*.242,y,.51))
            pipe([a,a-UP*.069,a-UP*.21-X*.069*s,a-UP*.27-Y*.041],.019,BRONZE,7)
        for i in range(3):
            strip=[(-.387+i*.108,.991),(-.331+i*.108,.991),(-.278+i*.108,1.104),(-.334+i*.108,1.104)]
            outline(strip,-.047,.014,SULFUR)
        turned((.151,.024,1.361),[(0,.077),(.073,.104),(.103,.085)],DARK,13)
        turned((.151,.024,1.618),[(0,.091),(.01,.119),(.04,.104),(.084,.041)],DARK,13)
        for j in range(7):
            d=X*cos(tau*j/7)+Y*sin(tau*j/7)
            p=V((.151,.024,1.45))+d*.086
            rod(p,p+UP*.177,.0064,BRONZE,5)
    sigil((-.176,-.056,1.423),.819,True)
    with pivot("Lever",(0,-.285,.73)):
        with block("Foreman's control - operating lever"):
            rod((-.204,-.259,.73),(.207,-.259,.73),.022,BRONZE,8)
            for s in [-1,1]:
                rod((s*.191,-.279,.73),(s*.191,-.301,1.169),.024,BRONZE,8)
                stud((s*.191,-.288,.731),r=.034)
            turned((-.237,-.303,1.159),[(0,.039),(.062,.037),(.089,.027),(.196,.039),(.354,.037),
                                         (.408,.031),(.426,.037),(.479,.041)],ENAMEL,13,X)
    with pivot("Core",(.151,.024,1.544)):
        with block("Foreman's control - glass signal"):
            turned((.151,.024,1.449),[(0,.067),(.056,.077),(.134,.077),(.169,.061)],TORCH,15)
    with pivot("Needle",(0,-.283,.732)):
        with block("Foreman's control - gauge needle"):
            beam((-.026,-.284,.702),(.059,-.284,.812),.008,ENAMEL)
            stud((0,-.294,.732),r=.012)


def survey():
    with block("Site office - ash trestle",.007):
        for x in [-.591,.591]:
            for s in [-1,1]:
                beam((x,s*.32,.0),(x,-s*.182,.811),.069,OAK)
            box((x,0,.743),(.074,.647,.119),IRON)
            stud((x,-.046,.43),r=.042)
        for j in range(6):
            box((0,(j-2.5)*.124,.824),(1.489,.119,.054),pick(OLD))
        box((0,.221,.433),(1.21,.063,.088),BARK)
        for x in [-.657,.648]:
            box((x,.282,1.219),(.057,.056,.801),CEDAR)
        for j in range(4):
            box((0,.288,1.123+j*.127),(1.401,.044,.121),pick(PIT))
        box((0,.301,1.616),(1.443,.067,.078),BRONZE)
        box((-.222,.264,1.316),(.781,.017,.417),"Fabric_d4bd87",(.03,-.033,0))
        for j in range(5):
            p=V((.361+U(-.032,.036),.238,1.122+.077*j))
            box(p,(.303,.019,.141),pick(["Fabric_f5d4a2","Fabric_ecba7a"]),(.0,U(-.16,.179),.0))
            ball(p-Y*.024+UP*.036,.014,ENAMEL)
            box(p-Y*.013-UP*.011,(.182,.009,.008),BARK)
    with block("Site office - a missing route"):
        for i in range(6):
            p=V((-.541+i*.112,.238,1.276+.102*sin(i*2.4)))
            for j in range(2):
                q=p-UP*(.046+j*.012)
                outline([(q.x-.029,q.z),(q.x,q.z+.053),(q.x+.036,q.z)],q.y,.012,pick([SEA,NAVY]))
            ball(p-Y*.031,.016,RED,9,5)
            if i:
                rope(last,p-Y*.03,.017,.004,RED,7)
            last=p-Y*.03
        plate_c=V((-.499,-.106,.851))
        turned(plate_c,[(0,.119),(.024,.128),(.036,.126)],BRASS,21)
        ring(plate_c+UP*.04,.099,.005,SEA,UP,19)
        for i in range(8):
            a=i*pi/4
            d=X*cos(a)+Y*sin(a)
            rod(plate_c+UP*.053,plate_c+UP*.056+d*.087,.006,ENAMEL if i==1 else CEDAR,6,.001)
        ball(plate_c+UP*.061,.0145,BRONZE)
        hook=V((.527,-.106,.852))
        turned(hook,[(0,.149),(.019,.157),(.03,.122),(.069,.114),(.129,.074),(.146,.031)],SULFUR,17)
        ring(hook+UP*.042,.13,.014,IRON,UP,14)
        turned(hook+UP*.082-Y*.114,[(0,.045),(.026,.048),(.039,.041)],BRONZE,11,FRONT)
        rod(hook+UP*.083-Y*.153,hook+UP*.082-Y*.158,.037,BUTTER,10)
        for j in range(3):
            ring((-.042,.008,.07+.031*j),.169,.018,CORD,UP,21,5)
    open_book(-.116,-.073,.851,.87,-.126)
    inkwell(.176,-.019,.854)
    paper_roll(-.524,.121,.852,.037,.318,.147)
    paper_roll(-.414,.141,.852,.043,.357,.174)
    parcel(.108,.069,.003,.512,.335,.243,-.041)
    mine_light((.544,.183,1.341),.652,"Lamp")
    with block("Site office - hanger and evidence bag"):
        rod((.545,.071,1.577),(.543,.321,1.577),.013,BRONZE)
        ring((.545,.173,1.539),.048,.009,BRASS,X,13)
        p=V((-.54,.274,.033))
        rod(p,p+UP*1.171,.019,OAK,8)
        a=p+UP*1.14
        pipe([a-X*.151-UP*.054,a,a+X*.153-UP*.044],[.01,.039,.008],IRON,8)
