"""Lakeside street furniture. Dimensional joints and hand-fitted details."""
from math import atan2, sqrt
import geo
from geo import *
from palette import *
from details import seal, bloom, leaf, hydrangea, bouquet, cask, parcel, ivy
import roof

IRON_BLUE = 'Metal_1d3742'
IRON_LIGHT = 'Metal_3b5e62'
RUSSET = 'Paint_b73929'
SHADOW = 'Paint_702a23'
GREEN = 'Paint_325856'
BONE = 'Paint_eee3c3'
CLOTH = 'Fabric_a24231'
ROPE = 'Fabric_c19961'


def bolt(p,axis,r=.022,tint=BRASS):
    turned(p,[(0,r),(.008,r*1.08),(.013,r*1.01),(.017,r*.73)],tint,8,axis,False)
    a,_,d=frame(axis)
    v=V(p)+d*.017
    rod(v-a*r*.57,v+a*r*.57,.0018,BRONZE,4)


def scroll(p,axis,span,radius,tint,steps=24):
    a,b,_=frame(axis)
    def site(t):
        q=(1.-.86*t)*span
        return V(p)+a*(q*cos(t*8.45))+b*(q*sin(t*8.45))
    pipe([site(i/steps) for i in range(steps+1)],radius,tint,7)
    ball(site(1),radius*1.43,BRASS,7,4)


def battens(o,h,r,side,flutes=10):
    for i in range(flutes):
        v=Vector((cos(tau*i/flutes),sin(tau*i/flutes),0))
        a=V(o)+v*r
        turned(a,[(0,.003),(h*.06,.012),(h*.83,.01),(h,.003)],side,6)


def lamp_head(radius=.23):
    with place(scale=radius/.23):
        with block('Dovetailed brass lantern frame'):
            turned((0,0,0),[(-.45,.04),(-.42,.065),(-.366,.062),(-.304,.169),(-.295,.19),(-.258,.194)],IRON_BLUE,8,smooth=False)
            ring((0,0,-.275),.175,.012,BRASS,UP,16)
            turned((0,0,0),[(-.272,.161),(-.249,.162),(.154,.232),(.186,.226)],'Glow_ffe6a1',8,smooth=False)
            for i in range(8):
                a=tau*i/8
                u=Vector((cos(a),sin(a),0))
                rod(u*.169-UP*.27,u*.246+UP*.178,.015,IRON_BLUE,8)
                c1=u*.169-UP*.29
                c2=u*.245+UP*.177
                ball(c1,.022,BRASS,8,5)
                ball(c2,.028,BRASS,8,4)
                v=Vector((cos(a+pi/4),sin(a+pi/4),0))
                pipe([c1,u*.18-UP*.21,u*.215+UP*.12,c2],.0067,BRONZE,5)
                pipe([u*.232+UP*.16,(u+v)*.115+UP*.062,v*.234+UP*.16],.008,IRON_BLUE,6)
            turned((0,0,0),[(.157,.242),(.174,.297),(.204,.297),(.224,.244),(.253,.233),(.31,.149),(.39,.085),(.438,.074)],IRON_BLUE,8,smooth=False)
            turned((0,0,0),[(.168,.295),(.18,.305),(.19,.297)],DARK_GOLD,8,smooth=False)
            turned((0,0,0),[(.215,.265),(.25,.224),(.33,.148),(.4,.086)],OXIDE,8,smooth=False)
            for i in range(8):
                a=tau*i/8
                pipe([(cos(a)*r,sin(a)*r,h) for h,r in [(.203,.3),(.22,.273),(.255,.228),(.325,.158),(.41,.085)]],.009,BRONZE,5)
            turned((0,0,0),[(.373,.096),(.395,.1),(.417,.098),(.434,.08),(.449,.087),(.46,.047),(.489,.025)],IRON_BLUE,16)
            ring((0,0,.447),.076,.011,BRASS,UP)
            ball((0,0,.505),(.052,.074),BRASS,12,7)
            turned((0,0,0),[(.553,.035),(.581,.028),(.659,.004)],GOLD,10)


def lamp():
    with block('Basalt curb',.018,2):
        turned((0,0,0),[(-.22,.253),(.072,.236),(.139,.212)],pick(SLATE),8,smooth=False,phase=pi/8)
    with block('Blue steel standard'):
        turned((0,0,0),[(.136,.188),(.154,.197),(.181,.196),(.195,.181),(.212,.179),(.232,.143),
                          (.29,.129),(.515,.108),(.579,.11),(.618,.091),(.65,.107),(.684,.083),(.705,.075),
                          (1.996,.045),(2.025,.069),(2.067,.062),(2.107,.083),(2.165,.071)],IRON_BLUE,20)
        battens((0,0,.223),.37,.116,IRON_LIGHT,12)
        for h,r in [(.189,.19),(.292,.131),(.562,.112),(.612,.101),(.686,.083),(1.91,.054),(2.011,.066),(2.068,.066)]:
            ring((0,0,h),r,.009,BRASS,UP,24,6)
        for i in range(4):
            a=i*tau/4+pi/4
            bolt((.17*cos(a),.17*sin(a),.19),UP,.019)
        for side in [-1,1]:
            with place((0,0,1.75),rot=pi if side==-1 else 0):
                pipe(bezier((.047,0,-.12),(.143,0,.14),(.342,0,.15),(.243,0,.291),12),.018,IRON_BLUE,8)
                pipe(bezier((.24,0,.286),(.196,0,.342),(.142,0,.23),(.202,0,.211),8),.014,IRON_BLUE)
                ball((.202,0,.211),.021,BRASS,8,5)
                pipe(bezier((.039,0,.22),(.1,0,.089),(.201,0,.354),(.15,0,.426),8),.018,BRONZE,8)
    with place((0,0,2.48)):
        lamp_head()
    locator('Lens',(0,0,2.47))


def bench():
    with block('Waxed oak seat',.016,3):
        for j in range(5):
            a=j/4.
            y=-.278+.124*j
            z=.476+.025*(1-a)**2+.014*a*a
            box((0,y,z),(1.994,.113,.061),HONEY[j%5],(.04*(j-2),0,0))
        for j in range(4):
            box((0,.292+j*.023,.624+j*.135),(2.018,.052,.118),GRAIN[(j+3)%len(GRAIN)],(-.158,0,0))
        box((0,.382,1.124),(2.071,.087,.064),OAK,(-.157,0,0))
    with block('Wrought side supports'):
        for s in [-1,1]:
            x=.807*s
            for k in [-1,1]:
                p=V((x,.229*k,0))
                turned(p,[(-.056,.058),(.016,.071),(.033,.073),(.052,.057),(.06,.05)],IRON_BLUE,12)
                ring(p+UP*.046,.059,.009,BRONZE,UP,12)
                pipe(bezier(p+UP*.042,(x,.152*k,.305),(x,-.064*k,.32),(x,.253*k,.437),16),.036,IRON_BLUE,10)
            pipe([(x,-.326,.432),(x,-.232,.427),(x,.18,.43),(x,.288,.487),(x,.399,1.082)],.036,IRON_BLUE,8)
            rod((x,.394,1.084),(x,.405,1.142),.041,DARK_GOLD,10)
            for j in range(5):
                a=j/4
                bolt((x,-.278+.124*j,.496+.025*(1-a)**2+.014*a*a),UP,.016,BRONZE)
            for j in range(4):
                bolt((x,.257+j*.023,.626+j*.135),-Y,.019)
            p1=(x,.34,.754)
            p2=(x,-.301,.663)
            pipe(bezier(p1,(x,.094,.742),(x,-.454,.832),p2,12),.033,IRON_BLUE,9)
            pipe(bezier(p2,(x,-.234,.604),(x,-.164,.754),(x,-.251,.746),9),.019,BRONZE)
            pipe(bezier((x,-.052,.45),(x,-.291,.705),(x,.159,.645),(x,.172,.767),11),.021,IRON_LIGHT)
            ring((x,-.076,.62),.069,.012,DARK_GOLD,X,20,6)
            ring((x,-.076,.62),.045,.009,IRON_BLUE,X,16,6)
            beam((x,.173,.313),(x,.26,.925),.035,IRON_LIGHT)
        pipe([(-.814,.099,.346),(-.59,.099,.25),(0,.099,.241),(.59,.099,.25),(.814,.099,.346)],.024,IRON_BLUE,9)
    with block('Arm rests',.018,2):
        for x in [-.807,.807]:
            box((x,-.013,.774),(.106,.43,.058),OAK,(-.061,0,0))
    with block('Dedication plate',.007,2):
        box((0,.305,.894),(.447,.022,.094),DARK_GOLD,(-.158,0,0))
        box((0,.29,.894),(.4,.017,.063),BRASS,(-.158,0,0))
    with block('Scroll engraving'):
        for x in [-.176,.176]:
            bolt((x,.276,.894),-Y,.01,IRON)
        for i in range(3):
            box((0,.278,.894+i*.013-.013),(.254-.067*i,.005,.0038),BRONZE)


def mailbox():
    with block('Hewn footing',.011,2):
        turned((0,0,0),[(-.175,.31),(.069,.317),(.127,.269)],SLATE[2],12,smooth=False)
    with block('Turned base'):
        turned((0,0,0),[(.11,.27),(.14,.272),(.17,.248),(.188,.215),(.276,.198),(.319,.147),(.611,.138),(.657,.204),(.721,.227)],SHADOW,18)
        battens((0,0,.27),.381,.132,RUSSET,12)
        for h,r in [(.18,.218),(.282,.191),(.58,.144),(.653,.196),(.709,.231)]:
            ring((0,0,h),r,.012,BRASS,UP)
    with block('Cast letterbox',.025,3):
        box((0,0,1.073),(.64,.487,.762),SHADOW)
        box((0,0,.721),(.734,.57,.091),RUSSET)
        box((0,0,1.424),(.726,.571,.083),RUSSET)
        box((0,-.241,1.067),(.592,.111,.639),RUSSET)
        box((0,-.289,1.031),(.496,.048,.441),SHADOW)
        box((0,-.305,1.031),(.453,.041,.402),ENAMEL)
        for x in [-.315,.315]:
            box((x,0,1.08),(.049,.386,.593),RUSSET)
    with block('Rolled enamel hood',.008,2):
        arc=[(.366*cos(pi*j/32),1.437+.199*sin(pi*j/32)) for j in range(33)]
        outline(arc,0,.597,RUSSET)
        for y in [-.299,.299]:
            pipe([(x,y,z) for x,z in arc],.008,BRASS,7)
        box((0,-.303,1.317),(.493,.056,.111),BRASS)
        box((0,-.338,1.309),(.451,.028,.072),ESPRESSO)
        box((0,-.341,1.383),(.582,.171,.025),ENAMEL,(.13,0,0))
        box((0,-.331,.915),(.26,.017,.073),GOLD)
        box((0,-.341,.915),(.228,.009,.047),LACE)
        for i in range(3):
            box((0,-.346,.903+.012*i),(.189-i*.039,.003,.004),BRONZE)
    with block('Flag and hinges'):
        for x in [-.272,.272]:
            for z in [.859,1.103]:
                rod((x,-.309,z),(x,-.309,z+.095),.015,BRASS,10)
                ball((x,-.309,z+.095),.016,BRONZE)
            for z in [.788,1.348]:
                bolt((x,-.291,z),FRONT,.013)
        ring((.163,-.354,1.024),.031,.008,BRONZE)
        bolt((.163,-.33,1.044),FRONT,.021)
        rod((0,0,1.579),(0,0,1.646),.058,BRASS,12)
        ball((0,0,1.673),(.056,.075),GOLD,12,7)
        for s in [-1,1]:
            a=V((s*.347,0,1.08))
            ring(a,.146,.011,BRASS,X,32)
            ring(a,.129,.006,BRASS,X)
            with place(a,rot=s*pi*.5):
                seal((0,0,0),.161)
    with pivot('Flag',(.347,0,1.156)):
        with block('Postal flag',.008):
            box((.372,0,1.316),(.031,.042,.389),BRASS)
            box((.373,-.071,1.486),(.041,.18,.097),ENAMEL)
            bolt((.368,0,1.156),X,.042,BRONZE)
    seal((0,-.345,1.115),.322)


def fence():
    with block('Weathered fence',.011,2):
        for i in range(10):
            x=(i-4.5)*.199
            h=.74+.182*(abs(x)/.902)**2+U(-.016,.016)
            with place((x,0,0),rot=(0,U(-.021,.021),U(-.024,.024))):
                outline([(-.074,-.09),(.074,-.09),(.074,h-.075),(.052,h-.046),(0,h),(-.052,h-.046),(-.074,h-.075)],0,.056,BONE)
        for z in [.167,.557]:
            box((0,.055,z),(2.,.093,.111),HONEY[3])
    with block('Fence nails'):
        for i in range(10):
            for z in [.167,.557]:
                rod(((i-4.5)*.199,-.028,z),((i-4.5)*.199,-.041,z),.011,BRONZE,8)
    ivy((-.603,-.046,.681),.508,.422,3)


def bridge_post():
    with block('Bridge newel',.012,2):
        box((0,0,.313),(.179,.187,1.249),GRAIN[2])
        box((0,0,.915),(.201,.213,.092),OAK)
        box((0,0,.188),(.216,.218,.153),CEDAR)
        prism([(-.121,-.125,.973),(.121,-.125,.973),(.121,.125,.973),(-.121,.125,.973)],(0,0,.025),BRASS)
    with block('Pyramidal cap',.005):
        rows=[[Vector((x*r,y*r,z)) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]] for r,z in [(.127,1.),(.127,1.021),(.105,1.042),(.061,1.083),(.043,1.092)]]
        sweep(rows,IRON_LIGHT,smooth=False)
        for z in [.293,.866]:
            box((0,0,z),(.19,.199,.047),IRON_BLUE)
        for j in range(4):
            with place(rot=j*pi/2):
                for z in [.304,.85]:
                    rod((0,-.094,z),(0,-.107,z),.024,IRON_BLUE,10)
                    rod((0,-.104,z),(0,-.12,z),.017,BRASS,7)
                for a in range(4):
                    v=V((sin(a*pi*.5)*.023,-.097,.524+.023*cos(a*pi*.5)))
                    ball(v,(.014,.004),DARK_GOLD,7,3,FRONT)


def well():
    with block('Well footing',.012,2):
        turned((0,0,0),[(-.26,1.042),(.059,1.076),(.155,.961)],SLATE[2],22,smooth=False)
    with block('Fieldstone courses',.012,2):
        for k in range(5):
            n=16 if k<4 else 18
            for i in range(n):
                a = tau*(i+k*.5)/n
                half = pi/n-.005
                v=[]
                for j in [-1,1]:
                    for r in ([.67,.893] if j<0 else [.893,.67]):
                        if k==4: r+=.069 if r>.75 else -.049
                        v.append(Vector((r*cos(a+half*j),r*sin(a+half*j),.125+.171*k+U(-.005,.005))))
                prism(v,(0,0,U(.156,.17)),pick(TRIM if k==4 else SLATE))
    with block('Well water'):
        turned((0,0,.526),[(0,.69),(.04,.69)],'Water_417d80',32)
        for i in range(3):
            ring((.04,.07,.566),.142+.127*i,.005,'Water_85b3b3',UP)
    with block('Pitch-pine well frame',.018,2):
        for sign_ in [-1,1]:
            x=.863*sign_
            box((x,0,1.246),(.18,.192,2.393),GRAIN[1])
            for s in [-1,1]:
                beam((x,0,1.669),(x,s*.65,2.206),.096,GRAIN[0])
            beam((x,-.774,2.104),(x,.774,2.104),.154,OAK)
            box((x,0,2.53),(.126,.134,.633),OAK)
        for z,y in [(2.68,0),(2.123,.66),(2.123,-.66)]:
            box((0,y,z),(2.215,.119,.116),CEDAR)
    roof.roof(2.424,1.926,2.104,.718,BLUE,.185,sag=.071,finials=False)
    with block('Drum, axle and crank'):
        rod((-1.06,0,1.665),(1.097,0,1.665),.086,CEDAR,18)
        rod((-.424,0,1.665),(.424,0,1.665),.124,HONEY[0],24)
        for s in [-1,1]:
            for x in [.468,.962]:
                turned((s*x,0,1.665),[(-.038,.152),(.03,.152),(.064,.115)],BRONZE,16,X*s)
            ring((s*1.017,0,1.665),.111,.008,GOLD,X,18)
            for z in [.94,1.951]:
                box((s*.863,0,z),(.201,.218,.078),OXIDE)
                bolt((s*.863,-.115,z),FRONT)
        rod((1.12,0,1.665),(1.12,-.108,1.306),.042,IRON_BLUE)
        rod((1.118,-.108,1.306),(1.456,-.108,1.306),.037,OAK,12)
        ball((1.469,-.108,1.306),.05,BRASS)
        points=[(-.422+i*.003,.138*cos(i*.54),1.665+.138*sin(i*.54)) for i in range(285)]
        pipe(points,.017,ROPE,6)
        rod((.134,-.135,.564),(.134,-.135,1.71),.015,ROPE)
    with place((-.315,-.701,.977),rot=.39):
        with block('Bucket staves'):
            for i in range(12):
                d=tau*i/12
                box((.127*cos(d),.127*sin(d),.141),(.031,.065,.279),pick(HONEY),(0,.076,d))
            for h in [.045,.234]:
                ring((0,0,h),.141,.013,IRON_BLUE,UP,24)
            pipe([(.146*cos(i*pi/19),0,.25+.212*sin(i*pi/19)) for i in range(20)],.012,IRON_LIGHT,6)
    ivy((-.735,-.74,.945),.79,.91,6)
    for s in [-1,1]:
        with block('Willowherb'):
            bouquet((s*.612,.794,.173),.225,PINK,24)


def pot():
    hydrangea(0,0,0,BLUEBELL,1.09)


def posy():
    hydrangea(0,0,0,PINK,.91)


def wreath():
    with block('Mail-swapped garland'):
        arc=[Vector((-1.42+2.84*i/30,0,.31*(2*i/30-1)**2)) for i in range(31)]
        pipe(arc,.014,IRON_BLUE,6)
        for i,p in enumerate(arc):
            leaf(p,(.145,0,.063+.088*cos(i*1.9)),.048,pick(HERBS))
            leaf(p,(-.124,-.012,-.111),.042,pick(HERBS))
            if i%3==0:
                rod(p,p-UP*.084,.009,BRONZE,6)
                turned(p,[(-.097,.056),(-.067,.056),(-.063,.013)],BRASS,10)
                ball(p-UP*.152,(.072,.094),pick(['Glow_ffb951','Glow_ffdd93','Glow_f69999']),10,6)
            else:
                bloom(p-Y*.046,FRONT,.071,pick(PINK+CREAM))
