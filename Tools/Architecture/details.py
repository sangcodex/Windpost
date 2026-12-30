"""Garden, metalwork, postal fittings and working clutter."""
import geo
from geo import *
from palette import *


def leaf(stem, direction, radius, color, heart=False, normal=FRONT):
    p = V(stem)
    d = V(direction)
    n = V(normal)
    a = n.cross(d).normalized()*radius
    b = p+d*.47+n*radius*.31
    end = p+d-n*radius*.21
    if geo.far:
        face([p,p+d*.42-a,end,p+d*.42+a],color)
        return
    if heart:
        rim = [p+d*.26-a*.96,p-a*.56,p,p+a*.56,p+d*.26+a*.96,p+d*.56+a*.68,end,p+d*.56-a*.68]
    else:
        rim = [p,p+d*.42+a,end,p+d*.42-a]
    start = geo.buf.points([b]+rim)
    for i in range(len(rim)):
        geo.buf.face((start,start+(i+1)%len(rim)+1,start+i+1),color)


def ivy(center, length, spread, count):
    x,y,z = center
    with block('Ivy tendrils'):
        for i in range(count):
            height = length*U(.50,1.05)
            reach = spread*U(-.56,.56)
            turns = U(4.,8.)
            freq = U(.16,.29)
            rows = max(4,round(height/.092))
            pts = [V((x+t*reach+sin(turns*t+i)*freq,y+.05*cos(7*t+i),z-height*t)) for t in (j/rows for j in range(rows+1))]
            pipe(pts,.009,'Stem_54572b',4,caps=False)
            for k,p in enumerate(pts):
                sign = 1 if k%2 else -1
                size = U(.065,.096)*(1.-.41*k/rows)
                for side in ([sign,-sign] if k%3==0 else [sign]):
                    direction = V((U(.81,1.68)*side,U(-.95,.24),-U(1.22,1.78)))*size
                    leaf(p,direction,size,pick(HERBS),True,(U(-.53,.53),-1,U(-.17,.72)))


def bloom(p, normal, radius, color, core='Flower_e5a535', count=5):
    p = V(p)
    a,b,d = frame(normal)
    initial = U(0,tau)
    if geo.far:
        c = []
        for j in range(count):
            alpha = initial+j*tau/count
            pos = p+(a*cos(alpha)+b*sin(alpha))*radius+d*radius*U(.25,.61)
            if j<4:
                c.append(pos)
        face(c,color)
        return
    i0 = geo.buf.points([p+d*radius*.18])
    for i in range(count):
        angle = initial+i*tau/count
        side = (-a*sin(angle)+b*cos(angle))*radius*.4
        end = p+(a*cos(angle)+b*sin(angle))*radius+d*radius*U(.25,.61)
        mid = end.lerp(p,.28)
        n = geo.buf.points([mid-side,end,mid+side])
        geo.buf.face((i0,n,n+1,n+2),color)
    rim = [p+(a*cos(ang)+b*sin(ang))*radius*.31+d*radius*.37 for ang in (i*tau/5 for i in range(5))]
    face(rim,core)


def bouquet(root, radius, palette, count, drift=.14):
    p = V(root)
    for i in range(count):
        a = i*2.39996
        h = i/count
        distance = radius*(1-h*h)**.5
        pos = p+V((cos(a)*distance,sin(a)*distance,h*radius*.8))+UP*U(-.026,.031)
        leaf(pos-UP*.055,(U(-.067,.067),U(-.11,.06),U(.074,.13)),U(.026,.052),pick(HERBS),normal=(0,-1,.6))
        if i%3 != 2:
            bud = pos+UP*U(.04,drift)
            if i%3==0:
                rod(pos-UP*.044,bud,.0055,'Stem_607839',4,caps=False)
            bloom(bud,(cos(a)*.65,sin(a)*.65,U(.25,.99)),U(.041,.073),pick(palette))


def flowerbox(x, y, z, width=1.29, seed=0):
    with place((x,y,z)):
        with block('Planter staves',.009):
            for j in range(2):
                box((0,-.219,j*.106),(width,.041,.102),pick(HONEY))
            box((0,-.108,.211),(width-.028,.226,.047),ESPRESSO)
            for sign in (-1,1):
                box((sign*width*.491,-.11,.071),(.036,.259,.254),pick(GRAIN))
                xp = sign*(width*.5-.094)
                box((xp,-.249,.077),(.058,.028,.256),OXIDE)
                box((xp,-.124,-.062),(.079,.32,.071),CEDAR)
                beam((xp,.031,-.245),(xp,-.226,-.068),.078,CEDAR)
        with block('Window garden'):
            for sign in (-1,1):
                xp = sign*(width*.5-.094)
                for j in [0,.16]:
                    rod((xp,-.256,j),(xp,-.278,j),.016,BRASS,6)
            n = max(3,round(width/.295))
            for j in range(n):
                pos = ((j-(n-1)/2)*width/n,-.113,.215)
                bouquet(pos,.158,[PINK,CREAM,BLUEBELL,CREAM][(j+seed)%4],18)
            for j in range(n*4):
                pos = V((U(-.46,.46)*width,-.227,.21))
                leaf(pos,(U(-.115,.115),U(-.095,-.045),U(-.18,-.055)),U(.041,.064),pick(HERBS))


def hydrangea(x,y,z,pal=BLUEBELL,scale=1.):
    with place((x,y,z),scale=scale):
        with block('Ceramic urn'):
            clay = 'Ceramic_c1794d'
            turned((0,0,0),[(0,.185),(.045,.203),(.069,.181),(.30,.269),(.353,.294),(.428,.258),
                             (.435,.306),(.496,.317),(.503,.26)],clay,16)
            turned((0,0,0),[(.301,.274),(.312,.284),(.329,.288)],'Ceramic_e6b580',16)
            rod((0,0,.481),(0,0,.495),.267,ESPRESSO,13)
            for i in range(22):
                a=i*2.4
                p=V((cos(a)*.112,sin(a)*.112,.497+U(.0,.11)))
                v=V((cos(a),sin(a),U(.01,.71)))
                leaf(p,v*U(.172,.30),U(.048,.102),pick(HERBS),False,(-cos(a)*.46,-sin(a)*.46,1))
            for i in range(7):
                a=i*2.4
                p=V((cos(a)*.22,sin(a)*.22,U(.591,.775))) if i else V((0,0,.84))
                rod((0,0,.37),p,.015,'Stem_495723',5,caps=False)
                ball(p,(.16,.13),pick(pal),8,4)
                for j in range(35):
                    a=j*2.4
                    n=V((cos(a),sin(a),j/20-.36)).normalized()
                    bloom(p+n*.159,n,U(.042,.069),pick(pal),'Flower_ffefba',4)


def lantern(x,y,z,scale=1.):
    with place((x,y,z),scale=scale):
        with block('Porch light'):
            rod((0,.02,.21),(0,-.075,.21),.094,IRON,9)
            turned((0,-.037,.03),[(0,.025),(.057,.035),(.18,.042),(.27,.023),(.3,.01)],BRASS,7)
            pipe(bezier((0,-.055,.20),(0,-.185,.193),(0,-.17,.585),(0,-.355,.428),8),.016,IRON,6)
            pipe(bezier((0,-.342,.439),(0,-.455,.406),(0,-.379,.294),(0,-.357,.367),7),.015,IRON,6)
            pipe(bezier((0,-.042,.177),(0,-.228,.117),(0,-.196,.288),(0,-.214,.389),6),.012,BRONZE,6)
            ring((0,-.365,.284),.059,.012,IRON,X,12,6)
            p = V((0,-.365,0))
            turned(p,[(-.273,.013),(-.221,.046),(-.188,.036),(-.14,.105),(-.112,.117),(-.098,.096)],IRON,8,smooth=False)
            turned(p,[(-.114,.103),(-.076,.109),(.102,.139),(.134,.139)],GLOW,6,smooth=False,phase=pi*.5)
            for i in range(6):
                a = i*tau/6+pi*.5
                d = V((cos(a),sin(a),0))
                rod(p+d*.103-UP*.109,p+d*.147+UP*.141,.011,BRONZE,5)
            turned(p,[(.115,.155),(.146,.183),(.161,.177),(.212,.07),(.233,.042),(.257,.032)],IRON,6,smooth=False,phase=pi*.5)
            turned(p,[(.123,.163),(.143,.189),(.15,.188)],BRASS,6,smooth=False,phase=pi*.5)
            ball(p+UP*.247,.039,DARK_GOLD,6,3)


def seal(p,size,wing=True):
    with place(p,scale=size):
        with block('Stamped envelope',.018):
            box((0,0,0),(.74,.097,.48),DARK_GOLD)
            box((0,-.06,0),(.696,.038,.439),SIGN)
        with block('Wax seal'):
            pipe([(-.346,-.084,.2),(0,-.084,-.035),(.346,-.084,.2)],.015,BRONZE,6)
            for j in [-1,1]:
                rod((.342*j,-.083,-.198),(.09*j,-.086,.009),.01,BRONZE,5)
            turned((0,-.08,-.042),[(0,.069),(.014,.079),(.039,.067),(.044,.045)],ENAMEL,10,FRONT)
            ring((0,-.124,-.042),.051,.005,OXBLOOD,FRONT,10,4)
        if wing:
            with block('Carved swallow wings',.009):
                for j in [-1,1]:
                    for i in range(3):
                        u = .78-i*.085
                        z = .345-i*.147
                        strip = [(.305,.166-.119*i),(.48,.166-.107*i),(u-.046,z),(u,z+.022),
                                 (u-.036,z-.109),(.49,.035-.11*i),(.325,.033-.112*i)]
                        outline([(x*j,y) for x,y in strip],-.008,.071,BRASS)
                    ball((.358*j,-.066,.135),.046,GOLD,7,3)


def sign(x,y,z):
    with place((x,y,z)):
        with block('Forged sign hanger'):
            box((-.028,.156,-.209),(.088,.343,.448),CEDAR)
            box((-.028,-.025,-.208),(.117,.038,.512),IRON)
            beam((-.04,0,0),(1.31,0,0),.061,IRON,.062)
            pipe(bezier((1.29,0,0),(1.71,0,-.093),(1.524,0,.274),(1.424,0,.069),11),.025,BRONZE)
            pipe(bezier((0,0,-.42),(.57,0,-.40),(.14,0,.03),(.517,0,-.004),11),.021,IRON)
            pipe(bezier((.832,0,0),(1.016,0,-.3),(1.22,0,.135),(1.025,0,.107),9),.016,IRON)
            for p in [(.086,.0,0),(.753,.0,0),(1.29,.0,0)]:
                ball(p,.059,DARK_GOLD,8,3)
            for u in [.41,1.113]:
                for i in range(3):
                    ring((u,0,-.064-i*.076),.052,.013,DARK_GOLD,FRONT if i%2==0 else X,10,5)
                rod((u,0,-.226),(u,0,-.348),.013,BRONZE,6)
        seal((.76,0,-.562),.952)
        with place((.76,.04,-.562),rot=pi):
            seal((0,0,0),.948)


def mailbox(x,y,z):
    with place((x,y,z)):
        with block('Wall postbox',.025,2):
            box((0,-.134,0),(.556,.278,.725),OXBLOOD)
            box((0,-.271,.026),(.524,.113,.686),ENAMEL)
            box((0,-.277,-.337),(.562,.133,.049),OXBLOOD)
            box((0,-.324,-.036),(.445,.033,.474),OXBLOOD)
            box((0,-.348,-.036),(.397,.039,.424),ENAMEL)
        with block('Post flap'):
            arc = [(.314*cos(pi*j/16),.36+.141*sin(pi*j/16)) for j in range(17)]
            outline(arc,-.179,.362,ENAMEL)
            for sign_ in [-1,1]:
                rod((.226*sign_,-.26,-.353),(.226*sign_,-.26,-.414),.022,BRONZE,6)
            box((0,-.329,.26),(.404,.018,.086),BRASS)
            box((0,-.344,.251),(.366,.019,.045),ESPRESSO)
            box((0,-.37,.307),(.442,.116,.021),OXBLOOD,(-.19,0,0))
            box((0,-.371,-.189),(.15,.018,.052),BRASS)
            for j in [-1,1]:
                for k in [-1,1]:
                    rod((j*.169,-.36,k*.179-.036),(j*.169,-.383,k*.179-.036),.013,BRASS,7)
        seal((0,-.372,.017),.256)


def parcel(x,y,z,w,d,h,rot=0):
    with place((x,y,z),rot=rot):
        with block('Kraft parcel',.022):
            box((0,0,h*.5),(w,d,h),pick(['Fabric_d4aa76','Fabric_b68254','Fabric_e6cda1']))
        with block('Twine and stamp'):
            for axis in range(2):
                with place(rot=axis*pi*.5):
                    b=(w if axis else d)*.5
                    path=[(0,-b+.018,.004),(0,-b-.003,.026),(0,-b-.003,h-.019),(0,-b+.018,h+.004),
                          (0,b-.018,h+.004),(0,b+.003,h-.016),(0,b+.003,.021),(0,b-.022,.004)]
                    pipe(path,.009,CEDAR,5,closed=True)
            box((w*.267,-d*.5-.004,h*.5),(.109,.011,.074),LACE)
            box((w*.289,-d*.5-.011,h*.537),(.031,.012,.031),ENAMEL)


def handcart(x,y,z,rot=0):
    with place((x,y,z),rot=rot):
        with block('Handcart ash rails',.008):
            for i in range(5):
                box((0,-.277+i*.14,.328),(.69,.135,.058),pick(HONEY))
            for side in [-1,1]:
                beam((side*.303,-.284,.269),(side*.303,.563,.958),.058,CEDAR,.064)
                beam((side*.303,-.254,.276),(side*.303,.557,.276),.068,OAK,.071)
                beam((side*.303,-.311,.046),(side*.303,-.25,.34),.061,OAK,.057)
            rod((-.36,.56,.954),(.36,.56,.954),.044,CEDAR)
        with block('Handcart brass hubs'):
            rod((-.486,.18,.25),(.486,.18,.25),.041,IRON)
            for sign_ in [-1,1]:
                p=V((.402*sign_,.18,.25))
                ring(p,.229,.031,CEDAR,X,24,6)
                ring(p,.247,.015,IRON,X,24,6)
                rod(p-X*.057,p+X*.057,.062,BRASS,9)
                for i in range(10):
                    d=V((0,sin(i*tau/10),cos(i*tau/10)))
                    beam(p,p+d*.216,.027,OAK,.023)
        parcel(0,-.072,.364,.521,.398,.338)
        parcel(-.058,-.024,.706,.398,.29,.209,.089)


def cask(x,y,z,s=1):
    with place((x,y,z),scale=s):
        with block('Split oak barrel'):
            for j in range(14):
                a,b = j*tau/14+.009,(j+1)*tau/14-.009
                profile=[(.0,.253),(.24,.312),(.531,.312),(.77,.257)]
                rings=[[(r*cos(a),r*sin(a),h),(r*cos(b),r*sin(b),h),((r-.036)*cos(b),(r-.036)*sin(b),h),
                        ((r-.036)*cos(a),(r-.036)*sin(a),h)] for h,r in profile]
                sweep(rings,pick(GRAIN),smooth=False)
            for h,r in [(.079,.279),(.34,.319),(.627,.30),(.747,.271)]:
                turned((0,0,h),[(-.018,r),(.018,r)],IRON,14,smooth=False,caps=False)
            rod((0,0,.721),(0,0,.745),.25,PINE,14)


def hollyhocks(x,y,z,scale=1.,pal=PINK):
    with place((x,y,z),scale=scale):
        with block('Hollyhock spikes'):
            for i in range(10):
                a=i*2.4
                h=U(.29,.86)
                r=U(.097,.291)
                end=V((r*cos(a),r*sin(a),h))
                bent=V((.1*cos(a),.12*sin(a),.33*h))
                stem=bezier((0,0,-.015),bent,end*.971,end,5)
                pipe(stem,.007,'Stem_688638',4,caps=False)
                for j,p in enumerate(stem[1:5]):
                    side=(a+j*2.44)
                    d=V((cos(side),sin(side),U(.19,1.21)))
                    leaf(p,d*(.164-.018*j),.056,pick(HERBS),True,(0,-.41,1))
                for j in range(5):
                    s=j*2.4+a
                    d=V((cos(s),sin(s),.41))
                    p=end-UP*(.045*j)+d*.031
                    bloom(p,d,.048+j*.005,pick(pal),count=6)


def flecks(x,y,z,rows=2):
    with place((x,y,z)):
        with block('Exposed fieldstone',.006):
            for j in range(rows):
                for i in range(rows-j):
                    xj=(i+j*.5-rows*.5)*.223
                    box((xj,.016,.091*j),(U(.165,.219),.054,U(.071,.089)),pick(TRIM),tilt=(0,U(-.024,.024),0))


def crates(x,y,z,w=.939,h=.605,d=.632,rot=0.):
    with place((x,y,z),rot=rot):
        with block('Packing crate',.005):
            for i in range(6):
                box(((i-2.5)*w/6,0,h-.016),(w/6-.004,d,.034),pick(HONEY))
            for sign in [-1,1]:
                for i in range(4):
                    box((0,sign*d*.5,(i+.5)*h*.25),(w,.053,h*.25-.007),pick(HONEY))
                    box((sign*w*.5,0,(i+.5)*h*.25),(.049,d,h*.25-.007),pick(HONEY))
                for s in [-1,1]:
                    box((sign*(w*.5-.037),s*(d*.5+.016),h*.5),(.094,.079,h+.021),pick(GRAIN))
                beam((sign*(.5*w-.08),.5*d*sign+.05*sign,h-.068),
                     (-sign*(.5*w-.08),.5*d*sign+.05*sign,.068),.033,OAK,.081,Y)
        with block('Blackened nails'):
            for i in range(4):
                for s in [-1,1]:
                    rod((s*(w*.5-.037),-.5*d-.049,(i+.5)*h*.25),(s*(w*.5-.037),-.5*d-.062,(i+.5)*h*.25),.013,IRON,6)


def parcel_shelf(x,y,z):
    with place((x,y,z)):
        with block('Parcel shelves',.01):
            for j in [0,.78,1.39]:
                box((0,-.198,j+1.09),(.947,.517,.072),pick(GRAIN))
            for sign in [-1,1]:
                beam((.372*sign,-.054,.31),(.372*sign,-.054,2.698),.093,OAK)
                beam((.372*sign,-.06,1.489),(.372*sign,-.381,1.832),.081,OAK)
            box((0,-.053,2.751),(1.161,.936,.066),CEDAR,tilt=(.245,0,0))
            for i in range(6):
                box(((i-2.5)*.192,-.062,2.794),(.184,.937,.056),pick(HONEY),tilt=(.245,0,0))
        parcel(0,-.249,1.125,.607,.42,.372,.041)
        parcel(-.056,-.239,1.507,.456,.32,.298,-.076)
        parcel(-.21,-.218,1.902,.366,.331,.298,-.029)
        parcel(.207,-.253,1.903,.38,.355,.514,.067)


def rosette(x,y,z,r=.598):
    with place((x,y,z),scale=r):
        with block('Leaded rose light'):
            turned((0,0,0),[(.0,1.146),(.059,1.148),(.101,1.067),(.191,1.006)],CEDAR,36,FRONT)
            rod((0,-.162,0),(0,-.204,0),.917,'Glass_947450',32)
            ring((0,-.197,0),1.06,.081,OAK,FRONT,32,7)
            ring((0,-.216,0),.922,.036,DARK_GOLD,FRONT,32,6)
            ring((0,-.259,0),.264,.041,OAK,FRONT,24,6)
            rod((0,-.208,0),(0,-.232,0),.247,'Glass_e59d41',16)
            for j in range(8):
                with place(rot=(0,j*tau/8,0)):
                    shape=[(0,.284),(.145,.447),(.165,.63),(.108,.729),(0,.871),(-.108,.729),(-.165,.63),(-.145,.447)]
                    outline(shape,-.225,.031,'Glass_567875' if j%2 else 'Glass_db9850')
                    pipe([(xj,-.247,yj) for xj,yj in shape],.029,SEAM,5,closed=True)
                    rod((0,-.237,.835),(0,-.237,1.039),.038,BRASS,6)
                    ball((0,-.289,1.057),.048,GOLD,6,3)


def climbing_rose(x,y,z,h=2.4,w=.556):
    with place((x,y,z)):
        with block('Climbing rose trellis',.004):
            for j in range(4):
                box(((j-1.5)*w/3,0,h*.5),(.034,.038,h),pick(GRAIN))
            for j in range(8):
                box((0,-.024,h*(j+.5)/8),(w*1.157,.036,.033),OAK)
        with block('Wild rose arch'):
            for j in range(5):
                pts=[]
                for i in range(18):
                    t=i/17
                    p=V((sin(j*1.433+t*8.5)*w*(.18+.46*t),-.053-.062*sin(i*.855+j),h*t))
                    pts.append(p)
                    for side in [-1,1]:
                        leaf(p,(U(.082,.14)*side,U(-.11,-.073),U(-.081,.145)),U(.045,.089),pick(HERBS),True)
                    if i>3 and rng.random()<.266:
                        pos=p+FRONT*.083
                        d=V((U(-.69,.61),-1,U(-.122,.65))).normalized()
                        r=U(.073,.107)
                        bloom(pos,d,r,pick(PINK),'Flower_ec7656',7)
                        bloom(pos+d*.043,d,r*.696,pick(PINK),'Flower_ffba45',5)
                pipe(pts,.014,'Stem_46592c',5,caps=False)


def woodpile(x,y,z,width=1.14,count=4):
    with place((x,y,z)):
        with block('Seasoned firewood'):
            n=max(4,round(width/.165))
            r=width/n*.493
            for j in range(count):
                for i in range(n-j):
                    p=V(((i+.5+(j-n)*.5)*2.045*r,U(-.55,-.48),r*j*1.747+r+.083))
                    rod(p,p+Y*U(.414,.533),r,pick([BARK,ESPRESSO,CEDAR]),7)
                    rod(p,p+FRONT*.008,r*.85,pick(HONEY),7)
                    if rng.random()>.3:
                        ring(p+FRONT*.009,r*U(.31,.62),.004,CEDAR,FRONT,7,4)
        with block('Woodpile cradle',.008):
            for j in [-1,1]:
                box((j*width*.416,-.23,.049),(.14,.585,.094),OAK)
                box((j*width*.50,-.213,.291),(.067,.126,.55),CEDAR)


def apple_basket(x,y,z,s=1.):
    with place((x,y,z),scale=s):
        with block('Wicker hamper'):
            turned((0,0,0),[(0,.194),(.304,.291)],OAK,19)
            for i in range(11):
                ring((0,0,.026*i+.031),.206+i*.0086,.014,pick(HONEY),UP,19,4)
            for i in range(9):
                a=i*tau/9
                d=V((cos(a),sin(a),0))
                rod(d*.207,d*.313+UP*.30,.012,OAK,5)
            pipe(bezier((-.281,0,.284),(-.293,0,.804),(.287,0,.809),(.286,0,.284),14),.022,CEDAR)
            for i in range(14):
                z=.309+.143*(i/14)
                p=V((cos(i*2.4),sin(i*2.4),0))*(.238*(1.-(i/14)**2))
                p.z=z
                ball(p,.081,pick(['Fruit_cf4631','Fruit_df6131','Fruit_f2b23f','Fruit_98ac44']),7,4)
                rod(p,p+UP*.112,.006,BARK,4)
                leaf(p+UP*.093,(.073,-.037,.026),.027,pick(HERBS),normal=UP)


def dovecote(x,y,z):
    with place((x,y,z)):
        with block('Songbird loft',.009):
            box((0,0,0),(.351,.303,.397),pick(HONEY))
            outline([(-.179,.196),(.17,.196),(0,.348)],0,.301,pick(HONEY))
            box((0,-.043,-.223),(.464,.481,.043),OAK)
            for sign in [-1,1]:
                box((.117*sign,0,.282),(.333,.442,.047),pick(PATINA),tilt=(0,sign*.644,0))
        with block('Songbird perch'):
            rod((0,-.14,.041),(0,-.18,.041),.077,ESPRESSO,12)
            ring((0,-.172,.041),.074,.017,BRASS,FRONT,12,5)
            rod((0,-.147,-.079),(0,-.315,-.079),.019,CEDAR)
