"""A cedar hall with a ribbed vault, translucent leaded casements and patterned carpets."""
from math import exp
from decor import *


def floor():
    with block("Underfloor"):
        box((0,0,-.074),(8.24,7.42,.086),ESPRESSO)
    knots=[]
    with block("Hand planed floorboards",.0035):
        for row in range(33):
            y=(row-16)*.22
            x=-4.061
            while x<4.:
                w=min(4.061-x,U(.54,1.48) if x< -4 else U(1.37,2.38))
                if 4.061-x-w<.42:
                    w=4.061-x
                if U(0,1)<.42:
                    knots.append((x+w*U(.24,.8),y+U(-.047,.047),w))
                box((x+w*.5,y,-.019+U(-.00085,.0009)),(w-.004,.217,.037),pick(MAPLE))
                x+=w
    with block("Wood knots and checks"):
        for x,y,w in knots:
            for r in [.013,.019]:
                rim=[(x+cos(a)*r*2.3,y+sin(a)*r*(1+.126*cos(a*3)),.00017)
                     for a in [tau*j/13 for j in range(13)]]
                pipe(rim,.00126,pick(WALNUT),4,closed=True)
            a=V((x-.024,y+.017,.0003))
            b=a+V((w*.19,.013,0))
            pipe(bezier(a,a+X*.077-Y*.006,b-X*.105+Y*.007,b,8),.00091,WALNUT[3],4)


def floor_cloth():
    with place((0,-.16,.002)):
        scarlet='Fabric_932D2A'
        burgundy='Fabric_572636'
        teal='Fabric_265061'
        gold='Fabric_EBB665'
        sand='Fabric_F5D3A2'
        sea='Fabric_43807A'
        with block("Dyer's rug",.008):
            box((0,0,.006),(3.36,4.16,.018),burgundy)
        with block("Weaver - border and stepped braids"):
            def boundary(w,d,z,r):
                return [(w-r,-d,z),(w,-d+r,z),(w,d-r,z),(w-r,d,z),
                        (-w+r,d,z),(-w,d-r,z),(-w,-d+r,z),(-w+r,-d,z)]
            for j,(tone,k) in enumerate([(gold,.023),(scarlet,.041),(sand,.085),(teal,.113),
                                          (sand,.265),(gold,.283),(burgundy,.315),
                                          (sea,.327),(scarlet,.353)]):
                face(boundary(1.68-k,2.08-k,.016+j*.00086,.09 if j<2 else .175),tone)
            for side in [-1.,1.]:
                for j in range(84):
                    x=(j-41.5)*.0395
                    dy=side*U(.057,.101)
                    q=V((x,side*2.072,.011))
                    turn=V((U(-.011,.011),dy*.55,0))
                    pipe([q,q+turn,q+turn+Y*dy*.47],[.008,.006,.0035],
                         sand if j%5 else gold,4)
                for k in range(2):
                    with place(rot=k*pi*.5):
                        n=14 if k==0 else 18
                        for j in range(n):
                            c=V(((j-(n-1)*.5)*.195,side*(1.893 if k==0 else 1.496),.021))
                            for radius,level,col in [(.065,0,gold),(.037,.001,burgundy),(.015,.002,sea)]:
                                p=c+UP*level
                                face([p+X*radius*1.19,p+Y*radius,p-X*radius*1.19,p-Y*radius],col)
            # An eight-point wind rose in the center.
            rod((0,0,.024),(0,0,.025),.884,burgundy,48)
            rod((0,0,.025),(0,0,.026),.834,sand,48)
            rod((0,0,.026),(0,0,.027),.814,teal,48)
            for j in range(16):
                with place(rot=tau*j/16.):
                    h=.922 if j%4==0 else (.754 if j%2==0 else .625)
                    face([(-.134,.184,.028),(.136,.181,.028),(0,h,.028)],gold)
                    face([(0,.216,.029),(.136,.181,.029),(0,h,.029)],sand)
                    face([(-.048,.25,.03),(.048,.25,.03),(0,h*.83,.03)],scarlet if j%2 else sea)
            for j in range(8):
                with place(rot=tau*j/8.):
                    for s in [-1.,1.]:
                        v=V((s*.187,.877,.026))
                        d=V((-.096*s,.195,0))
                        m=v+d*.5
                        face([v,m+X*.068*s,v+d,m-X*.068*s],sand if s>0 else gold)
            for j,col in enumerate([gold,burgundy,sand,scarlet]):
                rod((0,0,.029+j*.001),(0,0,.03+j*.001),.29-.062*j,col,24)
            for sign in [-1,1]:
                for j in [-1,0,1]:
                    p=V((j*.942,sign*1.337,.024))
                    for k in range(8):
                        a=k*tau/8
                        q=X*cos(a)+Y*sin(a)
                        n=q.cross(UP)
                        face([p,p+q*.137+n*.09,p+q*.245,p+q*.137-n*.09],gold if k%2 else teal)
                    face([p+UP*.002+.087*(X*cos(a)+Y*sin(a)) for a in [tau*i/9 for i in range(9)]],sand)


def casement(index):
    with block("Casement - oiled frames",.012):
        box((0,-.036,1.831),(1.601,.059,1.493),ESPRESSO)
        outline(arch(0,2.58,.803,.236),-.036,.061,ESPRESSO)
        for s in [-1,1]:
            box((s*.793,-.087,1.811),(.105,.128,1.527),OAK)
            box((s*.862,-.074,1.811),(.051,.115,1.501),SEA)
        moulding(0,-.074,2.551,.858,.347,.097,.131,SEA,18)
        moulding(0,-.083,2.534,.784,.277,.058,.113,PINE,18)
        box((0,-.078,2.518),(1.533,.101,.083),CEDAR)
        box((0,-.125,1.096),(1.91,.348,.088),OAK)
        box((0,-.127,1.055),(1.781,.263,.052),SEA)
        for s in [-1,1]:
            beam((s*.63,-.04,.869),(s*.63,-.197,1.06),.092,CEDAR)
    with block("Casement - daylight glass and stained fan"):
        panes=colors('Glass','adbfc4 b1c7c8 e7b983 edc99c 99bbbc 9fbec1')
        for i in range(4):
            x=(i-1.5)*.375
            for j in range(3):
                tone=panes[(i+index)%2+(2 if j==0 else (4 if j==1 else 0))]
                box((x,-.074,1.361+j*.454),(.369,.019,.449),tone)
        # Came tracery and the little golden setting sun.
        outline(arch(0,2.549,.75,.233),-.078,.019,'Glass_bfd1ca')
        outline(arch(0,2.549,.273,.184),-.092,.013,'Glass_ffba62')
        for j in range(-3,4):
            x=j*.188
            z=2.55+.234*sqrt(1-(x/.75)**2)
            beam((x*.34,-.097,2.552),(x,-.097,z),.019,BRASS)
        for j in range(3):
            box((.374*(j-1),-.119,1.817),(.058 if j==1 else .029,.052,1.398),CEDAR if j==1 else OAK)
        for j in [0,1]:
            box((0,-.109,1.588+.452*j),(1.522,.046,.032),OAK)
        knob((0,-.139,1.71),.024)
        for i in [-1.,1.]:
            box((i*.073,-.138,1.713),(.067,.009,.041),BRASS)
        rod((-.997,-.239,2.782),(.997,-.239,2.782),.025,BRONZE,11)
        for s in [-1.,1.]:
            turned((s*.956,-.239,2.782),[(0,.032),(.052,.055),(.087,.042),(.123,.008)],BRASS,9,s*X)
            rod((.89*s,-.22,2.782),(.89*s,0,2.782),.021,IRON,9)
    for s in [-1.,1.]:
        with block("Drapery - gathered muslin and cord"):
            rows=[]
            for j in range(20):
                t=j/19.
                knot=exp(-((t-.305)/.156)**2)
                width=.298+.223*t-.194*knot
                row=[]
                for i in range(35):
                    u=i/34.
                    center=.749-.105*t+.075*knot
                    x=s*(center+(u-.5)*width)
                    y=-.229-.045*cos(u*tau*4+.45*t)*(1.-.61*knot)-.063*sin(pi*t)
                    z=1.159+1.592*t+.044*sin(u*4*pi)*(1-t)*.56
                    row.append((x,y,z))
                rows.append(row)
            for j in range(len(rows)-1):
                for i in range(34):
                    shade='Fabric_eddab7' if j>0 else 'Fabric_508078'
                    if i in [0,1,31,32]:
                        shade='Fabric_36696e'
                    if i in [2,30]:
                        shade='Fabric_dba861'
                    values=[rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i]]
                    face(values if s>0 else values[::-1],shade,True)
            for i in [0,34]:
                pipe([q[i] for q in rows],.009,'Fabric_bd8b4a',5)
            for i in range(0,35,5):
                v=V(rows[-1][i])
                ring((v.x,-.24,2.769),.043,.006,BRASS,X,11,4)
            c=V((.793*s,-.327,1.636))
            pipe([(.945*s,-.015,1.763),(.886*s,-.298,1.668),c,(.673*s,-.31,1.69),
                  (.678*s,-.167,1.695)],.014,'Fabric_c98f3f',6)
            turned(c-UP*.122,[(0,.037),(.065,.012),(.092,.025),(.112,.018),(.125,.01)],GOLD,10)
    if index in (0,3):
        footed_vase(.39,-.189,1.141,.51,SEA,pal=PINK)


def walls():
    for side in (-1,1):
        with place((0,3.6*side,0),rot=0 if side==1 else pi):
            with block("Gable plaster"):
                outline([(-4.113,-.05),(4.113,-.05),(4.113,3.121),(.0,4.179),(-4.113,3.121)],.087,.175,CHALK)
            dado(8)
        with place((4.*side,0,0),rot=-side*pi/2):
            with block("Long wall plaster"):
                box((0,.087,1.56),(7.31,.174,3.24),WALL)
            dado(7.2)
            for j,u in enumerate([-1.47,1.47]):
                with place((u,0,0)):
                    casement(j+(2 if side>0 else 0))
            locator("LampLeft" if side<0 else "LampRight",(-1.32*side,-.55,1.98))
    with block("Corner timbers",.017,2):
        for s in [-1,1]:
            for h in [-1.,1.]:
                box((s*3.91,h*3.52,1.496),(.216,.206,3.08),CEDAR)


def dado(width):
    with block("Wainscot - scalloped cherry",.0065):
        box((0,-.014,.486),(width,.065,.972),BARK)
        count=round(width/.354)
        for i in range(count):
            x=width*((i+.5)/count-.5)
            color=pick(GRAIN)
            box((x,-.052,.474),(width/count-.006,.027,.85),color)
            for s in [-1.,1.]:
                box((x+s*width/count*.37,-.069,.474),(.015,.021,.659),CEDAR)
        for z,d,h,c in [(.076,.11,.124,BARK),(.153,.098,.052,OAK),(.881,.085,.076,CEDAR),
                        (.935,.123,.06,OAK),(.981,.149,.042,PINE)]:
            box((0,-d*.5,z),(width,d,h),c)
        for s in [-1,1]:
            box((0,-.041,2.965+s*.027),(width,.084,.041),CEDAR)


def roof():
    with block("Ceiling - alternating planks",.005):
        for s in [-1,1]:
            for j in range(14):
                q=(j+.5)/14
                box((q*2.*s*2.015,0,4.13-1.046*q),(.295,7.36,.091),pick(MAPLE),
                    tilt=(0,.254*s,0))
        box((0,0,3.985),(.286,7.42,.287),BARK)
        for s in [-1,1]:
            for u in [1.61,3.005,3.896]:
                box((s*u,0,4.019-u*.26),(.141,7.361,.208),pick(WALNUT))
    for y in [-3.46,0,3.46]:
        with block("Hammer beam truss",.016,2):
            for s in [-1,1]:
                beam((0,y,3.987),(s*4,y,2.951),.226,CEDAR,.196,Y)
                box((s*3.894,y,1.547),(.209,.222,3.099),CEDAR)
                box((s*3.526,y,2.664),(.914,.216,.171),CEDAR)
                outline([(s*x,z) for x,z in [(3.822,1.992),(3.78,1.992),(3.72,2.233),(3.601,2.383),
                         (3.41,2.481),(3.202,2.551),(3.202,2.648),(3.842,2.648)]],y,.136,OAK)
                beam((s*3.217,y,2.7),(s*2.406,y,3.31),.153,BARK,.117,Y)
                box((s*3.172,y,2.942),(.112,.137,.41),OAK)
        with block("Truss - acanthus and treenails"):
            for s in [-1,1]:
                for direction in [-1.,1.]:
                    with place((s*3.73,y+direction*.111,2.456),pi if direction>0 else 0):
                        scroll(.0,0,.179,.396,-.252,s*direction,BRASS,.012)
                        for j in range(3):
                            rod((s*direction*.198*j,0,.203),(s*direction*.198*j,-.019,.203),
                                .023,BRONZE,8)


def chandelier():
    locator("Lamp",(0,0,2.72))
    with place((0,0,2.694)):
        with block("Chandelier - spindle"):
            turned((0,0,0),[(-.174,.006),(-.119,.049),(-.078,.061),(-.052,.041),
                              (-.014,.098),(.032,.086),(.046,.166),(.094,.166),
                              (.106,.085),(.144,.071),(.168,.116),(.213,.109),
                              (.306,.063),(.421,.031),(.449,.066),(.48,.018)],BRASS,19)
            for z,r in [(.09,.174),(.175,.113),(.433,.053)]:
                ring((0,0,z),r,.0093,GOLD,UP,19)
            rod((0,0,.46),(0,0,1.179),.013,IRON,10)
            for j in range(10):
                ring((0,0,.506+.063*j),.038,.0088,BRONZE,X if j%2 else Y,12,5)
            turned((0,0,1.058),[(0,.04),(.049,.066),(.095,.135),(.12,.155)],BRASS,15)
        with block("Chandelier - forged arms and opaline glass"):
            for j in range(6):
                with place(rot=j*tau/6.):
                    pipe(bezier((.058,0,.066),(.381,0,-.066),(.417,0,-.028),(.433,0,.132),13),
                         .019,BRONZE,7)
                    pipe(bezier((.109,0,.145),(.231,0,.217),(.355,0,.132),(.328,0,.078),9),
                         .009,GOLD,6)
                    ring((.328,0,.08),.033,.0083,BRASS,Y,12,5)
                    for h in [-1,1]:
                        leaf((.275,0,.018),(.081,h*.044,.073),.033,BRASS,True,normal=(.24,h*.5,.85))
                    lantern_shade((.435,0,.106),.9)
