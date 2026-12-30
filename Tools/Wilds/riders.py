"""Saddled highland pony and the six-metre antlered gale gryphon."""
from forms import *
from canopy import animal_rig, SNOUT, TONGUE, BLACKFUR

BROWN="Fur_Bay_B46838"
HOOF="Leather_Horn_35232B"
DAPPLE="Fur_Socks_F7DFC4"
MANE="Hair_Mahogany_482A2C"
CREASE="Hair_Burnt_783822"
IVORYMANE="Hair_Sunwash_FFE8A2"
PENNANT="Fabric_Pool_167577"
GILDED="Fabric_Ochre_F4B858"
RUSSET="Fabric_Wine_911E35"
BLUE="Matte_Dawn_486990"
HAZE="Matte_Fog_A2CAD7"
MIDNIGHT="Matte_Deepsea_233258"
MIST="Matte_Morning_E9F4EF"
CLAY="Ceramic_Persimmon_B04A2F"
HIDE="Fur_Snow_F4E9CA"
FUR="Fur_Amber_D1964C"
BLUEFUR="Fur_Sky_526D90"
HORN="Matte_Ivory_F1CE88"
BUCKLE="Brass_OldCoin_E4AC5B"


def tack(air):
    height=1.56 if air else 1.23
    z=height-.223
    center=.08 if air else .022
    reach=.33 if air else .303
    depth=.323 if air else .286
    foot_y=-.024 if air else -.062
    foot_z=1.018 if air else .725
    grip_y=-.261 if air else -.304
    grip_z=1.723 if air else 1.395
    dye=PENNANT if air else RUSSET
    candy=GILDED if air else LIGHT
    pivot("Seat",(0,center,height),"Body")
    pad=P("Quilted saddlecloth","Body")
    seat=P("Cantle, pommel and saddle seat","Body")
    # A quilted saddlecloth drapes over the sides of the spine.
    quilt=[]
    for i in range(20):
        t=i/19.
        row=[]
        for j in range(29):
            u=j/14-1
            a=u*1.334
            x=reach*1.015*sin(a)
            y=center+(2*t-1)*depth*(1-.092*abs(u)**3)
            zz=z-.415+.486*cos(a)+.009*cos(u*7.+.435)*(1.-abs(u))+.011*sin(t*pi)
            if j in (0,28):
                zz+=.021*sin(5*pi*t)
            row.append(V((x,y,zz)))
        quilt.append(row)
    pad.skin(quilt,dye,closed=False,cap=False)
    for j in [0,1,27,28]:
        wire(pad,[row[j] for row in quilt],.009 if j in [0,28] else .0045,candy,6,1,X)
    for row in [quilt[0],quilt[-1]]:
        wire(pad,row,.013,candy,6,1,Y)
    for side,s in SIDES:
        for j in range(6):
            p=quilt[2+j*3][-1 if s>0 else 0]
            q=p+X*s*.011-Z*.046
            wire(pad,[p,q,q-Z*.038],[.006,.008,.003],GOLD,6,1,X)
            pad.oval(q,(.014,.014,.018),LIGHT,8,4)
        # Leather flaps are sculpted, exposing a contrasting edge welt.
        pts=[V((s*reach*.974,center+u,z+v)) for u,v in
             [(-.147,.119),(.162,.095),(.132,-.167),(.05,-.25),(-.036,-.252),(-.126,-.158)]]
        plate(pad,pts,X*s*.025,LEATHER,.101)
        pad.rim([p+X*s*.023 for p in pts],.007,COCOA,6)
        pad.stitch([q.lerp(V((s*reach,center,z)),.13)+X*s*.026 for q in pts],IVORY,.028,.002)
    # Seat specifies the player's contact patch, not the tallest rim.
    seat.loft([(height-.176,.186,.286,0,center),
               (height-.121,.229,.292,0,center),
               (height-.096,.223,.294,0,center),
               (height-.036,.192,.243,0,center),
               (height-.014,.167,.192,0,center),
               (height,.128,.113,0,center)],LEATHER,24,steps=2,power=.83)
    for front in [-1,1]:
        y=center+front*(.221 if front<0 else .226)
        z0=height+(.051 if front<0 else .101)
        rows=[]
        for i in range(14):
            a=(i/13.-.5)*pi*.84
            rows.append((.208*sin(a),y-.141*front*abs(sin(a))**2,z0-.122*sin(a)**2))
        wire(seat,rows,[(.044,.044)]*len(rows),COCOA,9,1,Y)
        wire(seat,[V(p)+Z*.037 for p in rows],.0092,candy,6,1,Y)
        for i in [1,5,8,12]:
            raised(seat,V(rows[i])+Y*front*.043,Y*front,.016,GOLD,.01,LIGHT,9)
    wire(seat,[(0,center-.233,height-.031),(0,center-.246,height+.076),(0,center-.231,height+.123)],
         [.056,.028,.047],BRIDLE,11,2,X)
    seat.oval((0,center-.232,height+.13),(.061,.049,.023),BUCKLE,12,6)
    for side,s in SIDES:
        pivot("Stirrup"+side,(reach*s,foot_y,foot_z),"Body")
        pivot("Grip"+side,(.134*s if air else .131*s,grip_y,grip_z),"Body")
        metal=P("Stirrup and stirrup leather "+side,"Stirrup"+side)
        bridge=V((s*reach,foot_y,foot_z))
        for j in [-1,1]:
            a=V((.171*s,center+.033+j*.027,height-.043))
            b=V((s*reach*1.101,center+.013+j*.021,z-.041))
            c=bridge+Z*.163+X*s*.006+Y*j*.009
            wire(pad,[a,b,c],[(.016,.009),(.018,.007),(.013,.007)],COCOA,7,3,Y)
        offset=X*.058*s
        hoop=[bridge+offset+Y*u+Z*v for u,v in [(-.083,.009),(-.079,.097),(-.038,.15),
               (0,.162),(.037,.148),(.071,.106),(.082,.014)]]
        wire(metal,hoop,.0134,GOLD,7,2,X)
        wire(metal,[bridge+Z*.163,bridge+Z*.163+offset],.013,GOLD,8,1,Z)
        wire(metal,[bridge+offset-Y*.087,bridge+offset+Y*.087],.012,GOLD,8,1,Z)
        panel(metal,bridge-Z*.007,.096,.193,.017,BUCKLE,.52)
        panel(metal,bridge+Z*.001,.082,.159,.009,COCOA,.358)
        raised(pad,(s*reach*1.117,center+.017,z-.043),X*s,.028,GOLD,.011,LIGHT,11)
        # Two reins terminate at the named hand grips.
        rein=P("Plaited reins "+side,"Body")
        top=PIVOTS["Grip"+side][1]
        start=V((s*.223,-1.006,1.421)) if air else V((s*.169,-.999,1.188))
        controls=[start,start+V((s*.047,.229,-.008)),top+V((s*.062,-.109,-.054)),top]
        wire(rein,controls,[(.011,.018),(.012,.016),(.013,.013),(.011,.014)],LEATHER,8,4,X)
        wire(rein,[p+Z*.013 for p in controls],.003,GOLD,5,4,X)
        ring(rein,start,Y,.043,.0081,GOLD,16)
        wire(rein,[top-Y*.056,top,top+Y*.046],[.015,.017,.02],BRIDLE,8,2,X)
        ring(rein,top-Y*.048,Y,.018,.0047,LIGHT,10)
        pack=P("Trail supplies "+side,"Body")
        p=V((reach*s*.972,center+.268,z-.036))
        panel(pack,p,.151,.231,.221,COCOA,.28)
        panel(pack,p+Z*.063,.165,.243,.125,LEATHER,.231)
        band=p+V((s*.089,0,.036))
        panel(pack,band,.012,.054,.164,BRIDLE,.414)
        raised(pack,band+X*s*.009-Z*.035,X*s,.022,GOLD,.009,LIGHT)
        for j in [-1.,1.]:
            pack.stitch([p+V((s*.078,j*.089,-.091)),p+V((s*.078,j*.089,.094))],
                        IVORY,.017,.0019)
    roll=P("Campaign bedroll","Body")
    p=V((0,center+.362,height-.106))
    wire(roll,[p-X*.337,p-X*.306,p+X*.306,p+X*.337],[.076,.089,.089,.076],dye,15,1,Y)
    for s in [-1.,1.]:
        for j in [1.,.6,.29]:
            ring(roll,p+X*.337*s,X,.072*j,.005,candy,17)
        wire(roll,[p+X*s*.189,p+X*s*.231],.093,LEATHER,15,1,Y)
        raised(roll,p+X*.21*s+Y*.096,Y,.017,GOLD,.012,LIGHT)


def pony():
    animal_rig((0,.012,.837),(0,-.643,1.251),(0,-.85,1.243),(0,-.935,1.369),
               (0,.589,.942),((.139,-.349,.812),(.15,-.391,.385)),
               ((.154,.346,.787),(.156,.523,.343)),(.123,.886,.633),
               (.105,-.763,1.523))
    body=P("Fell pony - withers and croup","Body")
    def roan(p,i,j):
        x,y,z=p
        shading=clamp((z-.706)*1.61+.066*sin(j+i*.36))
        stipple=.07*(.5+.5*cos(15*z+24*y))**3
        return blend(rgb("8B4026"),rgb("D38443"),shading+stipple)
    profile=[(-.593,.828,.101,.163),(-.498,.81,.209,.271),(-.349,.798,.24,.341),
             (-.189,.783,.243,.301),(.003,.754,.256,.239),(.181,.761,.237,.227),
             (.322,.804,.262,.297),(.469,.809,.265,.294),(.592,.788,.198,.233),
             (.657,.801,.096,.112)]
    body_loft(body,profile,"Fur_Bay_FFFFFF",30,4,tint=roan)
    wire(body,[(0,-.335,.872),(0,-.46,1.025),(0,-.556,1.239),(0,-.717,1.414)],
         [(.246,.219),(.224,.247),(.183,.214),(.142,.114)],BROWN,23,4,X)
    # Tapered fetlocks and broad, load-bearing hooves.
    for side,s in SIDES:
        for front in [True,False]:
            thigh=("Fore" if front else "Hind")+side
            shin=("Wrist" if front else "Hock")+side
            k=P("Pony - "+thigh,thigh)
            q=P("Pony - "+shin,shin)
            shoulder=PIVOTS[thigh][1]
            knee=PIVOTS[shin][1]
            hock=V((s*.158,-.303 if front else .315,.556))
            wire(k,[shoulder+Z*.174,shoulder,hock,knee+Z*.083,knee-Z*.031],
                 [(.078,.131),(.104,.166 if front else .196),(.073,.103 if front else .139),(.05,.059),(.039,.049)],
                 BROWN,14,3,X)
            p=V((s*.156,-.376 if front else .413,.079))
            ankle=p+V((0,.059,.072))
            wire(q,[knee+Z*.056,knee,ankle+Z*.09,ankle,p],[.032,.056,.042,.059,.071],
                 lambda i,j:BLACKFUR if j<6 else DAPPLE,14,2,X)
            for j in range(9):
                a=tau*j/9
                v=V((cos(a),sin(a),0))
                base=ankle+v*.047
                tuft(q,base,p+v*.079-Z*.003,.017,.009,DAPPLE,v,.133)
            rows=q.loft([(.0005,.081,.111,p.x,p.y-.017),(.022,.083,.108,p.x,p.y-.017),
                         (.052,.075,.09,p.x,p.y+.003),(.099,.061,.071,p.x,p.y+.03)],HOOF,15,1,power=.857)
            q.rim(rows[1],.006,BRONZE)
            for j in range(5):
                a=pi*(j+1)/6
                tip=p+V((cos(a)*.073,-.106*sin(a)-.014,-.047))
                q.oval(tip,(.006,.007,.007),GOLD,7,4)
        # Layered mane sweeps to one side.
        for i in range(9):
            v=i/8
            q=V((s*.028,-.683+.434*v,1.409-.344*v))
            p=q+V((s*(.106+.149*v),-.071,-.198+.073*v))
            tuft(body,q,p,.049,.048,MANE if i%3 else CREASE,X*s,.248,9)
        strap=[(.016*s,-.609,.731),(.179*s,-.557,.807),
               (.245*s,-.439,.96),(.196*s,-.251,1.099)]
        wire(body,strap,[(.023,.061),(.023,.04),(.018,.037),(.015,.029)],COCOA,8,3,Z)
        wire(body,[V(p)+Z*.027 for p in strap],.005,BRIDLE,6,3,Y)
        raised(body,(s*.251,-.435,.963),X*s,.038,GOLD,.017,CARMINE)
    raised(body,(0,-.628,.732),-Y,.078,GOLD,.024,TEAL,17)
    tail=P("Pony - knotted tail","Tail")
    wire(tail,[(0,.569,.94),(.034,.716,.929),(.094,.841,.795),(.122,.884,.629)],
         [.068,.121,.123,.087],MANE,15,3,X)
    ring(tail,(.066,.786,.891),(.1,1,-.97),.125,.017,RUSSET,21)
    tip=P("Pony - tail tassels","Tip")
    for i in range(13):
        p=V((.118+cos(i*2.4)*.076,.876+sin(i*2.4)*.064,.717))
        q=p+V((.053*sin(i*3.),.188+.047*sin(i*3.09),-.428+.083*cos(i*4.19)))
        tuft(tip,p,q,.041,.036,MANE if i%3 else CREASE,Y,.21,8)
    pony_head()
    tack(False)


def pony_head():
    head=P("Pony - blaze and muzzle","Head")
    eyes=P("Pony - amber gaze","Blink")
    chin=P("Pony - soft chin","Jaw")
    body_loft(head,[(-1.184,1.224,.114,.084),(-1.101,1.24,.159,.128),(-.987,1.31,.14,.151),
                   (-.877,1.365,.192,.199),(-.784,1.371,.204,.211),(-.647,1.379,.129,.136)],
                  BROWN,n=23,steps=3,power=.92)
    head.oval((0,-1.142,1.206),(.163,.114,.117),"Skin_Auburn_A66B52",19,11,power=.831)
    chin.oval((0,-1.042,1.103),(.132,.137,.064),"Fur_Sorrel_994B31",17,10)
    wire(head,[(0,-1.178,1.294),(.013,-1.087,1.362),(-.021,-.992,1.457),
               (.015,-.929,1.512),(0,-.862,1.55)],
         [(.068,.036),(.043,.03),(.039,.024),(.066,.031),(.043,.018)],DAPPLE,12,3,X)
    for side,s in SIDES:
        c=V((s*.141,-.922,1.37))
        n=V((s*.771,-.709,.062)).normalized()
        head.oval(c,(.042,.051,.059),MANE,15,7)
        eye(eyes,c+n*.032,n,.045,"Eye_Saddle_7F502D",1.075)
        u=Z.cross(n).normalized()
        for j in [-1,1]:
            rim=[c+n*.047+u*.057*cos(t*pi/10.)+Z*(j*.051*sin(t*pi/10.)) for t in range(11)]
            wire(head,rim,[.001+.006*abs(sin(i*pi/10)) for i in range(11)],BROWN if j<0 else MANE,6,1,Z)
        wire(head,[(s*.094,-.993,1.444),(s*.153,-.932,1.469),(.19*s,-.856,1.43)],
             [.009,.018,.004],CREASE,7,2,Z)
        head.oval((s*.091,-1.244,1.227),(.026,.013,.032),SNOUT,12,7,(.0,s*.37,.12*s))
        wire(chin,[(s*.119,-1.16,1.121),(s*.088,-1.176,1.105),(0,-1.183,1.099)],
             [.001,.0036,.004],COCOA,6,2,Z)
        ear=P("Pony - alert ear "+side,"Ear"+side)
        wire(ear,[(s*.106,-.746,1.491),(s*.139,-.74,1.58),(.161*s,-.766,1.684),
                  (.172*s,-.811,1.737)],[(.063,.044),(.073,.051),(.042,.026),(.003,.003)],
             lambda i,j:BROWN if j<6 else MANE,13,3,X)
        wire(ear,[(s*.109,-.793,1.548),(s*.15,-.791,1.63),(.172*s,-.801,1.702)],
             [(.031,.011),(.041,.013),(.003,.001)],"Skin_Ear_D9896B",9,3,X)
        for j in range(4):
            p=V((s*.051,-.778+.045*j,1.51-.03*j))
            q=p+V((s*.171,.162,-.206))
            tuft(head,p,q,.064,.024,MANE if j%2 else CREASE,X*s,.29)
        wire(head,[(s*.158,-1.019,1.199),(.198*s,-.863,1.279),(.201*s,-.768,1.423),
                   (.163*s,-.719,1.501)],[(.016,.026)]*4,COCOA,8,3,Z)
        ring(head,(s*.161,-1.032,1.213),X,.049,.009,GOLD,15)
        raised(head,(s*.212,-.792,1.354),X*s,.047,BRONZE,.016,LIGHT,14)
    for j in range(4):
        x=(j-1.56)*.047
        wire(head,[(x,-.717,1.499),(x,-.811,1.573),(x+.023,-.929,1.532),
                   (x-.038,-.991,1.443+.027*sin(j*2.42))],
             [(.059,.047),(.061,.048),(.039,.032),(.001,.002)],MANE if j%2 else CREASE,11,3,X)
    n=V((0,-1,.5)).normalized()
    ring(head,(0,-1.079,1.252),n,(.176,.149),.0188,LEATHER,24,7)
    ring(head,(0,-1.092,1.261),n,(.181,.156),.005,GOLD,24)


def generate(name):
    if name=="Pony":
        pony()
    else:
        gryphon()


def flight_feather(k,p,q,r,curl,base,tip):
    p,q=V(p),V(q)
    axis=(q-p).normalized()
    width=axis.cross(Z).normalized()
    rows=[]
    centers=[]
    for t,w in [(0,.468),(.213,.791),(.444,1.),(.69,.847),(.84,.692),(.947,.321),(1.,.013)]:
        center=p.lerp(q,t)+V(curl)*sin(t*pi)
        centers.append(center)
        row=[]
        for i in range(8):
            a=tau*i/8.
            v=cos(a)*w
            row.append(center+width*(v*r)+Z*(r*w*(.124*sin(a)-.178*v*v)))
        rows.append(row[::-1])
    k.skin(rows,lambda i,j:tip if j>=4 else base)
    wire(k,[v+Z*.017 for v in centers[:5]],[.011,.009,.007,.005,.002],
         MIST if base!=MIST else IVORY,4,1,X)


def wings(side,s):
    a=V((s*.304,-.367,1.241))
    b=V((s*1.436,-.673,1.473))
    c=V((s*2.426,-.338,1.586))
    pivot("Wing"+side,a,"Body")
    pivot("WingTip"+side,b,"Wing"+side)
    upper=P("Aerie - secondaries "+side,"Wing"+side)
    distal=P("Aerie - primaries "+side,"WingTip"+side)
    wire(upper,[a,a.lerp(b,.329)-Y*.083+Z*.185,a.lerp(b,.699)-Y*.04+Z*.128,b],
         [(.136,.132),(.197,.129),(.167,.112),(.119,.086)],MIDNIGHT,14,3,Y)
    wire(distal,[b,b.lerp(c,.373)-Y*.09+Z*.125,c],[(.129,.093),(.131,.083),(.05,.032)],MIDNIGHT,13,4,Y)
    for i in range(11):
        t=i/10.
        start=a.lerp(b,t)+Z*(.211*sin(t*pi))-Y*(.069*sin(t*pi))
        tip=start+V((s*(.491+.087*t),.901+.063*sin(t*pi),-.169+.161*t))
        flight_feather(upper,start,tip,.139,V((s*.059,.073,.066)),
                       [BLUE,BLUE,MIDNIGHT][i%3],TEAL if i%3 else MIST)
        flight_feather(upper,start+Z*.058,tip.lerp(start,.324)+Z*.069,.128,
                       V((s*.043,.045,.053)),HAZE if i%2 else MIST,BLUE)
        flight_feather(upper,start+Z*.075,tip.lerp(start,.603)+Z*.1,.101,
                       V((s*.032,.049,.091)),MIST,HAZE)
    for i in range(10):
        t=i/9.
        v=b.lerp(c,t)
        start=v+Z*(.12*sin(pi*t))-Y*(.083*sin(pi*t))
        tip=start+V((s*(.622+.301*sin(pi*t)-.1*t),.961-.911*t,-.058+.197*t))
        flight_feather(distal,start,tip,.155,V((s*.097,.013,.114)),
                       MIDNIGHT if i%3 else BLUE,TEAL if i%3 else GILDED)
        flight_feather(distal,start+Z*.039,tip.lerp(start,.336)+Z*.061,.147,
                       V((s*.083,.026,.089)),BLUE if i%3 else TEAL,HAZE)
        flight_feather(distal,start+Z*.08,tip.lerp(start,.588)+Z*.097,.114,
                       V((s*.061,.012,.071)),MIST if i%2 else HAZE,BLUE)
    for i in range(5):
        t=i/4.
        p=a.lerp(b,t*.474)+Z*(.223*sin(t*1.49))
        q=p+V((s*.27,.288,.074))
        tuft(upper,p,q,.141,.069,IVORYMANE if i%2 else MIST,Z,.086,9)
    ring(upper,a.lerp(b,.124)+Z*.092-Y*.036,b-a,(.22,.156),.027,GOLD,21)
    ring(upper,a.lerp(b,.191)+Z*.125-Y*.033,b-a,(.216,.143),.009,LIGHT,21)
    ring(distal,b.lerp(c,.103)+Z*.037-Y*.021,c-b,(.154,.128),.023,PATINA,18)
    raised(upper,a.lerp(b,.19)+Z*.106-Y*.241,-Y,.081,GOLD,.033,GEM,13)
    for i in range(8):
        p=b.lerp(c,.135+.09*i)
        p.z+=.139*sin(.381+.279*i)
        p.y-=.101+.072*sin(.323+.314*i)
        tuft(distal,p,p+V((s*.2,.049,.021)),.063,.044,MIST,-Y,.081,6)


def gryphon_head():
    k=P("Gale - noble brow and throat","Head")
    eyes=P("Gale - eyes of the west wind","Blink")
    jaw=P("Gale - lower beak","Jaw")
    k.oval((0,-.788,1.595),(.273,.268,.306),HIDE,24,13)
    k.oval((0,-.746,1.722),(.269,.304,.225),MIST,22,12)
    body_loft(k,[(-1.277,1.368,.007,.017),(-1.223,1.498,.083,.095),
                 (-1.152,1.529,.144,.101),(-1.075,1.55,.177,.102),
                 (-.962,1.58,.168,.113),(-.929,1.592,.109,.117)],GOLD,n=18,steps=3,power=.814,
              tint=lambda p,i,j:blend((.132,.09,.141),(1.,.97,.874),clamp((p.y+1.274)*10.18)))
    body_loft(jaw,[(-1.212,1.387,.069,.027),(-1.157,1.401,.103,.048),
                   (-1.053,1.424,.152,.063),(-.939,1.441,.164,.094)],BRONZE,16,3,.881)
    jaw.oval((0,-1.074,1.462),(.149,.137,.026),INK,18,7)
    for side,s in SIDES:
        p=V((s*.169,-.992,1.681))
        n=V((s*.634,-1,.02)).normalized()
        k.oval(p,(.111,.085,.112),MIDNIGHT,16,8,(.021,.14*s,.4*s),.769)
        eye(eyes,p+n*.06,n,.067,"Eye_LightSea_5ACED1",1.12)
        wire(k,[(.051*s,-1.064,1.721),(.122*s,-1.078,1.772),(.232*s,-1.02,1.821),(.324*s,-.878,1.882)],
             [(.012,.019),(.044,.055),(.037,.051),(.001,.002)],MIST,11,3,Z)
        k.oval((.124*s,-1.154,1.574),(.021,.033,.017),INK,11,6,(0,.43*s,.773*s))
        ear=P("Gale - feathered ear "+side,"Ear"+side)
        wire(ear,[(s*.196,-.701,1.744),(s*.298,-.66,1.818),(s*.416,-.551,1.91),
                  (s*.481,-.449,1.942)],[(.081,.054),(.084,.046),(.049,.027),(.002,.001)],
             BLUE,11,3,Z)
        wire(ear,[(s*.219,-.765,1.766),(s*.33,-.694,1.807),(s*.445,-.532,1.905)],
             [(.046,.013),(.057,.014),(.003,.002)],HIDE,9,3,Z)
        for j in range(9):
            t=j/8.
            base=V((s*(.204+.058*sin(t*pi)),-.849+.086*t,1.756-.341*t))
            tip=base+V((s*(.185-.085*t),.258+.037*t,-.156-.126*t))
            tuft(k,base,tip,.081,.042,[BLUE,HAZE,MIST][j%3],X*s,.163,8)
        # A single branched antler on each side, with a warm gilt tine.
        points=[(.137*s,-.751,1.876),(.175*s,-.689,1.996),(.233*s,-.555,2.083),
                (.251*s,-.427,2.153),(.237*s,-.327,2.286)]
        wire(k,points,[.056,.037,.031,.019,.002],
             lambda i,j:GOLD if j>8 else HORN,10,3,X)
        wire(k,[(s*.177,-.677,2.),(s*.246,-.697,2.126),(s*.263,-.664,2.205)],
             [.027,.016,.001],HORN,9,3,X)
        wire(k,[(s*.233,-.538,2.079),(s*.344,-.516,2.128),(s*.391,-.476,2.216)],
             [.025,.018,.001],HORN,9,3,X)
        ring(k,(s*.142,-.746,1.89),(.22*s,.4,1),.059,.014,GOLD,15)
        wire(k,[(s*.211,-1.014,1.431),(s*.258,-.788,1.56),(s*.271,-.673,1.694),
                (s*.191,-.68,1.863)],[(.023,.036)]*4,COCOA,9,3,Z)
        ring(k,(s*.211,-1.014,1.428),X,.051,.009,GOLD,15)
        raised(k,(s*.269,-.728,1.651),X*s,.083,BRONZE,.021,GOLD)
        k.disk((s*.288,-.728,1.651),s*X,.041,.014,GEM,12)
        wire(k,[(.258*s,-.769,1.738),(.181*s,-.963,1.825),(0,-1.042,1.795)],
             [(.029,.013),(.036,.009),(.019,.01)],GOLD,8,4,Z)
    raised(k,(0,-1.047,1.789),-Y,.074,GOLD,.031,BLUE,12)
    crystal(k,(0,-1.061,1.787),(0,-1.108,1.791),.046,
            ("Ceramic_Gale_28737A","Ceramic_Gale_36A590","Eye_Gale_72DAC5",GEM),6)


def gryphon():
    animal_rig((0,0,1.03),(0,-.647,1.472),(0,-.95,1.468),(0,-1.013,1.681),
               (0,.683,1.084),((.195,-.381,1.014),(.225,-.33,.456)),
               ((.188,.468,.927),(.222,.678,.394)),(.108,1.326,.779),
               (.23,-.68,1.77))
    body=P("Gale - lion's deep saddle body","Body")
    sections=[(-.734,1.189,.157,.196),(-.616,1.089,.237,.335),(-.4,1.018,.301,.385),
              (-.249,.987,.279,.374),(-.05,1.012,.278,.304),(.18,1.022,.264,.247),
              (.369,1.017,.24,.283),(.547,.983,.263,.32),(.716,.972,.214,.259),(.805,.972,.097,.145)]
    def hide(p,i,j):
        x,y,z=p
        dapples=.19*(.5+.5*sin(47*y+26*z))**4*(.5+.5*cos(32*z-y*28))**4
        return blend(rgb("FFF0BC"),rgb("B1682E"),clamp((z-.73)*1.435+dapples))
    body_loft(body,sections,"Fur_Lion_FFFFFF",30,4,tint=hide)
    wire(body,[(0,-.412,1.021),(0,-.593,1.186),(0,-.659,1.396),(0,-.764,1.582)],
         [(.293,.331),(.31,.341),(.267,.269),(.234,.185)],HIDE,24,3,X)
    for side,s in SIDES:
        for j in range(9):
            t=j/8
            p=V((s*(.044+.028*j),-.864+.018*j,1.314-.181*t))
            q=p+V((s*(.028+.057*t),.126,-.321+.119*t))
            tuft(body,p,q,.074,.041,MIST if j%3 else HIDE,V((.216*s,-1.,0)),.18,9)
            p=V((s*.219,-.578,1.509-j*.037))
            q=p+V((s*.099,.188,-.196))
            tuft(body,p,q,.07,.028,HAZE if j%2 else MIST,X*s,.135)
        wire(body,[(0,-.863,1.121),(.183*s,-.821,1.14),(.308*s,-.608,1.214),
                   (.291*s,-.403,1.319)],[(.071,.028)]*4,TEAL,10,4,Z,power=.66)
        wire(body,[(0,-.869,1.083),(.19*s,-.822,1.107),(.31*s,-.608,1.183),
                   (.291*s,-.411,1.295)],.012,GOLD,7,4,Z)
        for front in [True,False]:
            upper=("Fore" if front else "Hind")+side
            lower=("Wrist" if front else "Hock")+side
            k=P("Gale - "+upper,upper)
            shin=P("Gale - "+lower,lower)
            start=PIVOTS[upper][1]
            knee=PIVOTS[lower][1]
            bend=V((.221*s,-.289 if front else .412,.714))
            wire(k,[start+Z*.168,start,bend,knee+Z*.107,knee-Z*.083],
                 [(.108,.14),(.149,.218),(.124,.179 if front else .23),(.086,.116),(.047,.071)],
                 MIST if front else FUR,16,3,X)
            foot=V((.227*s,-.481 if front else .441,.085))
            ankle=foot+Y*.091+Z*.054
            wire(shin,[knee+Z*.087,knee,ankle+Z*.161,ankle,foot],
                 [.052,.096,.076,.093,.09],HIDE,14,3,X)
            q=knee.lerp(ankle,.31)
            d=ankle-knee
            wire(shin,[q-d*.18,q+d*.181],.104,TEAL,15,1,X)
            for h in [-.175,.168]:
                ring(shin,q+d*h,d,.103,.009,GOLD,15)
            raised(shin,q+X*s*.105,X*s,.048,GOLD,.014,GEM)
            shin.oval(foot,(.109,.171,.081),HIDE,14,8,power=.826,
                      warp=lambda p:ground_row(p,1.))
            for i in range(4):
                p=foot+V(((i-1.5)*.044,-.123+.027*abs(i-1.5),-.026))
                shin.oval(p,(.034,.084,.0585),MIST,10,6,(0,0,.197*(i-1.5)))
                wire(shin,[p-Y*.041,p-Y*.076-Z*.014,p-Y*.0989-Z*.043],[.019,.014,.001],HOOF,8,2,X)
        wings(side,s)
    raised(body,(0,-.894,1.106),-Y,.122,BRONZE,.032,GOLD,18)
    raised(body,(0,-.921,1.106),-Y,.073,BLUE,.021,GEM,14)
    tail=P("Gale - ribbon tail","Tail")
    wire(tail,[(0,.677,1.056),(.052,.885,1.001),(.097,1.166,.81),(.108,1.331,.762)],
         [.106,.084,.066,.059],FUR,14,4,X)
    ring(tail,(.096,1.219,.801),(.067,1,-.317),.068,.018,GOLD)
    tip=P("Gale - streamer feathers","Tip")
    for j in range(8):
        p=V((.108,1.263,.768))
        q=V((.108+.279*cos(j*.877),1.721+.273*cos(j*.712),.639+.122*sin(j*1.478)))
        flight_feather(tip,p,q,.091,V((0,.027,.221)),[MIST,BLUE,HAZE][j%3],GOLD)
    gryphon_head()
    tack(True)
