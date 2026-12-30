"""A miller's kitchen with scored loaves, a masonry oven and brass utensils."""
from library import *
from details import apple_basket, cask

CRUST=colors("Matte","ca7832 d98b3a cb7231 b45324 ab5025 e5a145")
CRUMB='Matte_ffd77e'
FLOUR='Matte_ffefcf'
TIN='Metal_6f6d61'
COBALT='Ceramic_375b67'
CREAMWARE='Ceramic_f6dba4'
COPPER='Metal_b06845'


def loaf(p,s=1.,rot=.0,baguette=False):
    with place(p,rot,scale=s):
        if baguette:
            with place((0,0,.063),scale=(2.34,.698,.62)):
                ball((0,0,0),(.139,.103),pick(CRUST),17,9)
            for j in range(6):
                x=(j-2.5)*.077
                def scoring(u,side):
                    qx=x+.035*u+side*.021*(1.-u*u)**.68
                    qy=.064*u
                    h=.0628+.064*sqrt(max(0.,1-(qx/.323)**2-(qy/.096)**2))
                    return V((qx,qy,h+.0022))
                for k in range(8):
                    u=k*.244-.978
                    v=u+.244
                    face([scoring(u,-1),scoring(u,1),scoring(v,1),scoring(v,-1)],CRUMB,True)
                pipe([scoring(k*.244-.978,1) for k in range(9)],.0018,FLOUR,5)

        else:
            with place((0,0,.083),scale=(1.34,1.,1.)):
                ball((0,0,0),(.135,.097),pick(CRUST),15,9)
            for x in [-.082,0,.082]:
                z=.083+.096*sqrt(1-(x/.181)**2)
                pipe([(x-.024,-.086,z-.028),(x,-.033,z-.002),
                      (x+.011,.035,z-.001),(x+.015,.091,z-.029)],
                     [.003,.014,.012,.004],CRUMB,6)
            for j in range(18):
                x=U(-.126,.127)
                y=U(-.101,.097)
                z=.083+.097*sqrt(max(0.,1-(x/.18)**2-(y/.134)**2))
                if z>.093:
                    ball((x,y,z),(.004,.0022),FLOUR,6,3)


def croissant(p,s=1.,rot=.0):
    with place(p,rot,scale=s):
        shade=pick(CRUST)
        for i in range(9):
            a=(i-4)*.329
            c=V((sin(a)*.106,cos(a)*.088,.056-.0024*abs(i-4)))
            d=V((cos(a),-sin(a),0))
            r=.024+.036*cos(a)
            turned(c,[(-.026,r*.54),(-.017,r*.89),(.0,r),(.019,r*.77),(.026,r*.65)],shade,11,d)
            ring(c-d*.016,r*.854,.0038,CRUMB,d,12,4)
        for side in [-1.,1.]:
            pipe([(side*.103,.021,.047),(side*.115,-.008,.041),(side*.092,-.057,.028)],
                 [.035,.025,.005],shade,8)


def tart(p,s=1.):
    with place(p,scale=s):
        turned((0,0,0),[(0,.133),(.012,.143),(.043,.167),(.047,.172),(.058,.171),(.061,.144)],COPPER,23)
        turned((0,0,.043),[(0,.155),(.016,.144),(.033,.112),(.039,.081)],'Matte_9f3125',19)
        ring((0,0,.062),.143,.014,"Matte_e2984c",UP,28)
        for i in range(19):
            p=V((.138*cos(i*tau/19),.138*sin(i*tau/19),.064))
            ball(p,(.019,.016),CRUMB,7,4)
        for i in range(-3,4):
            x=i*.037
            h=sqrt(.139**2-x*x)
            for j in [0,1]:
                with place(rot=j*pi/2):
                    pipe([(x,-h,.066),(x,-h*.42,.081),(x,0,.084),(x,h*.42,.08),(x,h,.066)],
                         .0079,CRUMB,6)


def plate(p,tone=CREAMWARE,r=.136):
    with place(p,scale=r):
        turned((0,0,0),[(0,.54),(.047,.58),(.119,.82),(.154,.967),(.176,1.),
                         (.204,.978),(.174,.874),(.096,.57)],tone,24)
        ring((0,0,.192),.973,.017,COBALT,UP,21,5)


def pantry():
    cabinet("Mill pantry",(2.451,3.146,0),paint=MOSS)
    with place((2.451,3.146,0)):
        with block("Pantry - honey wood serving shelves",.008):
            for z in [1.041,1.47,1.964]:
                box((0,-.057,z),(1.813,.556,.041),OAK)
                box((0,-.334,z),(1.873,.039,.047),PINE)
            for x in [-.693,-.36,.026,.362,.69]:
                box((x,-.109,2.165),(.036,.093,.352),BARK)
        with block("Pantry - preserves and ceramic service"):
            for j in range(5):
                with place((-.693+.346*j,-.219,2.167),rot=(1.364,0,.0)):
                    plate((0,0,0),CREAMWARE,.186)
                    for k in range(10):
                        a=k*tau/10
                        p=V((.117*cos(a),.117*sin(a),.024))
                        bloom(p,UP,.023,COBALT,GILT)
            for x in [-.756,-.419]:
                for j in range(7):
                    plate((x,-.128,1.073+j*.023),CREAMWARE if j%2==0 else COBALT,.156)
            for j in range(3):
                loaf((.227+.264*j,-.106,1.078),.756,U(-.247,.194))
            for j in range(8):
                x=-.769+j*.217
                h=U(.193,.331)
                c=pick(POTTERY)
                with place((x,-.149,1.494),scale=(.84,.84,h/.26)):
                    turned((0,0,0),[(0,.071),(.015,.089),(.039,.096),(.171,.114),(.209,.084),(.231,.084)],c,15)
                    turned((0,0,.229),[(0,.091),(.021,.095),(.033,.062),(.049,.015)],PINE,15)
                    ball((0,0,.287),.023,GOLD,8,4)
                    box((0,-.109,.113),(.12,.012,.084),PAPER)
                    ball((0,-.117,.116),(.024,.008),pick([ENAMEL,SEA,YELLOW]),7,4,FRONT)
            for j in range(4):
                bag((-.654+j*.432,-.082,.663),.824,j*.14)
        for s in [-1,1]:
            with block("Pantry - thyme and rosemary bundles"):
                for j in range(8):
                    q=V((s*(.795+j*.014),-.366,2.293))
                    v=q-UP*U(.161,.312)+X*U(-.067,.067)
                    rod(q,v,.0031,"Stem_8c7046",5)
                    for k in range(8):
                        leaf(q.lerp(v,k/8),((-1 if k%2 else 1)*.054,-.012,-.039),.021,pick(HERBS))


def oven():
    with place((-2.45,3.123,0)):
        with block("Mill oven - slab and firebricks",.009):
            box((0,.058,1.164),(1.923,.419,1.825),pick(SLATE))
            box((0,.095,.394),(1.887,.487,.742),BARK)
            box((0,-.031,.065),(2.052,.721,.128),pick(TRIM))
            box((0,-.047,.849),(2.064,.731,.159),pick(TRIM))
            for s in [-1.,1.]:
                box((s*.833,-.127,.421),(.323,.419,.799),CEDAR)
                for i in range(7):
                    box((s*.827,-.221,.991+.121*i),(.349+U(-.026,.015),.287,.114),pick(BRICK))
            for j in range(16):
                a=j*pi/16+.005
                b=(j+1)*pi/16-.005
                rr=[(.604,a),(.828,a),(.828,b),(.604,b)]
                outline([(r*cos(t),1.21+r*sin(t)*.799) for r,t in rr],-.328,.167,pick(TRIM))
            for s in [-1.,1.]:
                for i in range(2):
                    box((s*.711,-.338,1.002+.132*i),(.212,.149,.128),pick(TRIM))
            box((0,-.046,1.911),(2.052,.732,.135),pick(SLATE))
            outline([(-.625,.936),(.625,.936)]+arch(0,1.203,.63,.51),-.183,.038,WICK)
        with block("Mill oven - coals, bread and stacked wood"):
            for i in range(23):
                p=V((U(-.517,.53),-.226,.936))
                ball(p,(.043,.073),pick(['Glow_fe6b1a','Glow_ff9a25',WICK]),7,4)
            for i in range(3):
                loaf(((i-1)*.357,-.289,.929),.871,U(-.154,.081))
            for j in range(4):
                for k in range(8-j):
                    p=V(((k-(7-j)*.5)*.143,-.317+U(-.041,.063),.185+j*.13))
                    r=U(.061,.078)
                    rod(p,p+Y*.346,r,pick(GRAIN),9)
                    rod(p,p-Y*.004,r*.843,pick(HONEY),9)
                    ring(p+FRONT*.006,r*.5,.0037,CEDAR,FRONT,10,4)
            for i in range(8):
                p=V((-.525+.15*i,-.403,1.85))
                rod(p,p+FRONT*.014,.014,BRONZE,8)
        with block("Mill oven - repousse copper flue"):
            rings=[]
            for z,w,d in [(1.943,1.024,.383),(1.999,1.036,.391),(2.039,1.023,.384),
                          (2.123,.881,.298),(2.441,.506,.169),(2.476,.438,.121),
                          (2.551,.397,.119)]:
                rings.append([(-w,-d,z),(w,-d,z),(w,.383,z),(-w,.383,z)])
            sweep(rings,COPPER,smooth=False)
            for dx in [-.88,-.441,0,.441,.88]:
                beam((dx,-.398,2.019),(dx*.475,-.158,2.468),.017,GILT)
            for j in range(9):
                rose(((j-4)*.189,-.399,1.998),.044,6)
        for h in [-1,1]:
            with block("Mill oven - hanging baker's peel"):
                p=V((h*.891,-.393,1.345))
                rod(p+UP*.341,p-UP*.287,.017,PINE,9)
                ring(p+UP*.343,.031,.0047,BRASS,Y,11,4)
                turned(p-UP*.271,[(0,.095),(.021,.105),(.03,.079)],OAK,14,FRONT)


def bag(p,s=1.,rot=.0):
    with place(p,rot,scale=s):
        rows=[]
        for i,(z,r) in enumerate([(0,.088),(.019,.123),(.087,.143),(.218,.127),
                                  (.302,.088),(.338,.048),(.364,.067),(.414,.087)]):
            ring_points=[]
            for j in range(19):
                a=tau*j/19
                rr=r*(1.+.049*sin(8*a+i*.26)+.031*cos(6*a-i*.185))
                ring_points.append((rr*cos(a),rr*.923*sin(a),z+.008*sin(5*a)))
            rows.append(ring_points)
        sweep(rows,'Fabric_cda572')
        for h in [.326,.342]:
            ring((0,0,h),.061,.0057,BARK,UP,15,4)
        box((0,-.127,.156),(.151,.019,.139),ECRU)
        for j in range(5):
            p0=V((-.014+.008*j,-.139,.124+.012*j))
            for side in [-1,1]:
                rod(p0,p0+UP*.019+X*.018*side,.006,DARK_GOLD,6,.001)


def workbench():
    with place((-2.62,.25,0),pi*.5):
        with block("Mill table - trestle joints",.012):
            for y in [-.364,.364]:
                box((0,y,.859),(2.366,.108,.209),CEDAR)
                box((0,y,.213),(2.181,.084,.09),OAK)
                for s in [-1,1]:
                    box((s*1.074,y,.443),(.118,.146,.89),OAK)
            for i in range(5):
                box((0,-.393+.196*i,.971),(2.532,.192,.099),pick(HONEY))
            for j in range(9):
                box((.257*(j-4),.0,.246),(.243,.813,.033),OAK)
            for s in [-1,1]:
                box((s*1.074,.0,.879),(.112,.698,.131),CEDAR)
        with block("Mill table - serving boards",.005):
            for x,y,w,d,c in [(.658,.0,.948,.679,CEDAR),(-.615,.076,.561,.472,PINE)]:
                box((x,y,1.053),(w,d,.057),c)
                for j in [-1,1]:
                    box((x,y+j*(d*.5-.017),1.099),(w,.036,.057),OAK)
                    box((x+j*(w*.5-.017),y,1.097),(.033,d,.046),OAK)
            for h in [-1,1]:
                box((.061+h*.059,0,1.027),(.052,.951,.008),RED if h>0 else ECRU)
        with block("Mill table - pastry, dough and ramekins"):
            for j in range(3):
                croissant((.939-.287*j,-.218,1.092),.931,U(-.19,.174))
            for i in range(2):
                loaf((.624,.026+i*.182,1.085),1.066,.054,True)
            tart((-.587,.138,1.087),1.119)
            bag((-.98,.268,1.022),1.146,.052)
            plate((-.172,.321,1.019),COBALT,.139)
            for i in range(6):
                a=tau*i/6
                ball((-.174+.065*cos(a),.321+.066*sin(a),1.083),
                     (.031,.052),pick([FLOUR,CREAMWARE]),12,7,(cos(a),sin(a),1))
            for i in range(3):
                p=V((-.107,-.21+.134*i,1.021))
                turned(p,[(0,.045),(.016,.046),(.074,.059),(.091,.058),(.097,.049)],COBALT,12)
                rod(p+UP*.096,p+UP*.099,.048,[FLOUR,COPPER,CREAMWARE][i],12)
            a=V((-.996,-.327,1.08))
            turned(a,[(0,.014),(.078,.025),(.119,.028),(.14,.016),(.159,.058),(.217,.061),
                      (.563,.061),(.593,.056),(.611,.018),(.642,.024),(.721,.016)],PINE,16,(1,.063,0))
            for i in range(4):
                bag((.321*i-.533,-.024,.265),.925,U(-.317,.246))
        apple_basket(.752,.029,.265,.747)


def bakery():
    oven()
    pantry()
    workbench()
