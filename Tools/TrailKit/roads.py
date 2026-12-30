"""Wheels, harnesses, travelling chest and flying gear."""
from furnishings import *
from math import exp
from geo import *

BOLD='Metal_233544'
LACQUER='Paint_4d7370'
GERANIUM='Paint_b3442a'
CORAL='Fabric_c84c29'
SEAFOAM='Fabric_296a6d'
PARCHMENT='Fabric_f6ce8a'
OXIDE='Metal_355463'
TURQ='Glass_8afad1'
ORE='Stone_4a505d'
INK='Metal_21212c'
TUSK='Wood_f4bc74'
CORD='Fabric_b38d65'

def wheel(center,key,rail=False):
    with pivot(key,center):
        with place(center,scale=.664 if rail else 1):
            with block("Axle star and bronze sockets"):
                turned((-.085,0,0),[(0,.115),(.03,.117),(.052,.101),(.148,.101),
                                  (.163,.111),(.188,.095),(.192,.068)],BARK,15,X)
                for s in [-1,1]:
                    rod((s*.089,0,0),(s*.116,0,0),.084,BRASS,13,.077)
                    rod((s*.117,0,0),(s*.129,0,0),.057,IRON,9)
                for i in range(12):
                    d=Y*cos(tau*i/12)+UP*sin(tau*i/12)
                    rod(d*.092,d*.384,.029,OXIDE if rail else OAK,7,.021)
                    for s in [-1,1]:
                        rod(d*.39+X*.045*s,d*.39+X*.056*s,.014,GILT,7)
                for r,width,depth,mat in [(.356,.072,.039,OXIDE if rail else CEDAR),(.40,.098,.049,IRON),(.42,.081,.009,BRASS if not rail else OXIDE)]:
                    turned((-.5*width,0,0),[(0,r-depth),(0,r),(.013,r+.01),(width-.013,r+.01),(width,r),(width,r-depth),(0,r-depth)],mat,33,X,caps=False)
                if rail:
                    turned((-.029,0,0),[(0,.384),(.014,.45),(.029,.45),(.035,.42),(.038,.389)],IRON,29,X,caps=False)

def barrel(p,scale=1):
    with place(p,scale=scale):
        with block("Seasoned barrel, charred stave marks"):
            profile=[(0,.189),(.091,.196),(.27,.225),(.422,.201),(.528,.188)]
            for i in range(15):
                a=i*tau/15
                b=(i+.96)*tau/15
                material=pick(MAPLE)
                for j in range(1,len(profile)):
                    lo,r=profile[j-1];hi,q=profile[j]
                    face([(cos(a)*r,sin(a)*r,lo),(cos(b)*r,sin(b)*r,lo),
                          (cos(b)*q,sin(b)*q,hi),(cos(a)*q,sin(a)*q,hi)],material)
            rod((0,0,.023),(0,0,.515),.187,CEDAR,15)
            for z,r in [(.038,.202),(.244,.229),(.474,.209),(.515,.196)]:
                turned((0,0,z),[(0,r-.01),(.004,r),(.026,r),(.036,r-.009)],pick([BRONZE,IRON]),19,caps=False)
            ring((0,0,.519),.166,.007,GOLD,UP,19)
            for i in range(9):
                p=V((.106*cos(i*2.39),.106*sin(i*2.39),.52))
                ball(p,(.064,.054),pick(['Fruit_a83524','Fruit_e26e32','Fruit_eaa637']),8,5)
                rod(p+UP*.039,p+UP*.079+X*.015,.006,BARK,5)
            ball((0,0,.59),.071,'Fruit_c44222',9,5)

def caravan():
    with block("Coach box with turned corners",.012):
        for i in range(8):
            box(((i-3.5)*.157,0,.695),(.154,2.18,.075),pick(MAPLE))
        for i in range(5):
            for s in [-1,1]:
                box((s*.642,0,.769+i*.093),(.077,2.29,.09),LACQUER if i%2 else SEA)
                box((0,1.073*s,.777+i*.105),(1.211,.103,.1),pick(MAPLE) if i!=3 else OXBLOOD)
        for s in [-1,1]:
            for side in [-1,1]:
                box((s*.642,side*1.059,.954),(.099,.141,.702),CEDAR)
            box((s*.642,0,1.232),(.128,2.378,.064),OAK)
            box((s*.48,.0,.529),(.109,2.359,.172),BARK)
            box((0,1.106*s,.597),(1.43,.12,.116),OAK)
            beam((s*.31,-.71,.493),(s*.442,-2.979,.716),.061,BARK,.076)
    with block("Hub and bolster"):
        for s in [-1,1]:
            rod((-.797,s*.811,.425),(.797,s*.811,.425),.063,IRON)
            for side in [-1,1]:
                for i in range(5):
                    ball((s*.701,side*(i*.393-.041),.902),.012,BRASS)
                ring((s*.652,side*1.153,1.084),.068,.013,BRASS)
                rod((s*.444,-2.98,.717),(s*.444,-3.095,.727),.044,BRASS)
            lathe_post((s*.641,-1.057,1.143),.543,.046,CEDAR)
            lantern_shade((s*.641,-1.06,1.693),1)
    for s in [-1,1]:
        for side in [-1,1]:
            wheel((side*.755,s*.811,.435),('Back' if s>0 else 'Front')+('L' if side==1 else 'R'))
    with block("Painted canvas bows with embroidered trim"):
        def canopy(u,v):
            t=(u-.5)*pi
            ripple=.023*sin(v*6*pi)+.016*sin(15*u+v*9)
            return V(((.747+ripple)*sin(t),-1.187+2.374*v,1.235+(.981+ripple)*cos(t)))
        for i in range(24):
            for j in range(23):
                mat=SEAFOAM if (j//3)%2==0 else PARCHMENT
                if i in [1,22]:mat=CORAL
                face([canopy(i/24,j/23),canopy((i+1)/24,j/23),canopy((i+1)/24,(j+1)/23),canopy(i/24,(j+1)/23)],mat,True)
        for j in (0,6,12,17,23):
            pipe([canopy(k/24,j/23) for k in range(25)],.026,BRASS if j in [0,23] else BARK,8)
        for j in (-1,1):
            for k in range(9):
                v=(k+.55)/9
                u=0 if j<0 else 1
                p=canopy(u,v)
                face([canopy(u,v-.057),canopy(u,v+.05),p-UP*.204],CORAL if k%2 else ECRU)
                ball(p-UP*.205,.019,GILT)
    barrel((.374,.377,.731))
    barrel((-.253,.754,.733),.793)
    with block("Passenger's bench",.012):
        box((0,-.863,1.244),(1.1,.546,.079),OAK)
    with block("Velvet"):
        cushion((0,-.87,1.315),.966,.489,.121,RED,HONEY[1])
    with block("Pair of chimes"):
        for s in [-1,1]:
            p=V((s*.38,-1.17,1.724))
            rod(p+UP*.334,p,.007,BRASS,7)
            turned(p,[(0,.072),(.029,.052),(.073,.035),(.088,.012)],GOLD,16)
            ball(p-UP*.03,.021,BRASS)
    locator('Driver',(0,-.908,1.346))
    locator('Horse',(0,-2.68,0))

def minecart():
    with block("Twin bars with iron straps",.008):
        for s in [-1,1]:
            box((s*.385,0,.415),(.103,1.36,.122),IRON)
            box((0,s*.62,.446),(1.157,.106,.133),BARK)
            rod((-.506,s*.455,.284),(.506,s*.455,.284),.044,IRON,7)
        for j in range(5):
            y=.476+j*.113
            m=pick(MAPLE)
            for s in [-1,1]:
                box((0,s*(.61+.021*j),y),(1.07+j*.027,.07,.106),m)
                box((s*(.49+.014*j),0,y),(.074,1.19+.041*j,.11),m)
        for s in [-1,1]:
            box((s*.559,0,1.032),(.134,1.544,.084),OXIDE)
            box((0,s*.716,1.032),(1.19,.117,.084),OXIDE)
            for h in [-1,1]:
                beam((s*.481,h*.656,.405),(s*.53,h*.766,1.045),.1,IRON,.062)
    for s in [-1,1]:
        for side in [-1,1]:
            wheel((side*.502,s*.454,.301),('Back' if s>0 else 'Front')+('L' if side==1 else 'R'),True)
    with block("Pins and ore load"):
        for s in [-1,1]:
            ring((0,s*.75,.6),.093,.018,BRASS,FRONT)
            for side in [-1,1]:
                for i in range(4):
                    rod((side*.516,s*(.638+.032*i),.59+i*.12),(side*.526,s*(.749+.031*i),.59+i*.12),.016,GILT,7)
        for i in range(27):
            ball((U(-.364,.364),U(-.51,.51),U(.923,1.014)),(U(.12,.218),U(.117,.199),U(.072,.167)),pick([ORE,OXIDE,IRON,INK,'Stone_858e92']),6,4)
        for i in range(8):
            p=V((U(-.33,.33),U(-.39,.39),1.035))
            axis=V((U(-.6,.6),U(-.34,.34),1))
            turned(p,[(0,.056),(.18,.064),(.25,.006)],TURQ if i%2 else 'Glass_419eaf',5,axis,False)

def strongbox():
    for upper in (False,True):
        with pivot("Lid" if upper else "Hull",(0,.276,.444) if upper else (0,0,0)):
            with block("Curved plank trunk",.007):
                for j in range(5):
                    if not upper:
                        box((0,0,.075+.077*j),(.857,.54,.071),pick(MAPLE))
                        continue
                    t=j*pi/5
                    u=(j+1)*pi/5
                    a=V((0,-.27*cos(t),.433+.242*sin(t)))
                    b=V((0,-.27*cos(u),.433+.242*sin(u)))
                    beam(a,b,.86,pick(WALNUT),.042,X)
                if upper:
                    for s in [-1,1]:
                        pts=[(.398*s,-.262*cos(j*pi/11),.428+.231*sin(j*pi/11)) for j in range(12)]
                        prism(pts,(s*.026,0,0),CEDAR)
                for s in [-1,1]:
                    box((0,s*.279,.439 if upper else .387),(.916,.037,.041),BRASS)
                    if not upper:box((0,s*.273,.039),(.924,.061,.066),OXIDE)
            with block("Straps, rivets, chased hinges"):
                for s in [-1,1]:
                    x=s*.316
                    if upper:
                        pipe([(x,-.286*cos(i*pi/18),.439+.271*sin(i*pi/18)) for i in range(19)],.032,GILT,6)
                    else:
                        for y in [-.278,.278]:
                            box((x,y,.216),(.076,.046,.412),OXIDE)
                            for i in range(3):
                                ball((x,y*1.092,.116+.112*i),.014,GOLD)
                        rod((x-.065,.296,.433),(x+.065,.296,.433),.024,IRON,9)
                        ring((s*.448,0,.205),.085,.013,BRASS,X,17)
                if not upper:
                    outline([(-.117,.423),(.117,.423),(.117,.296),(0,.213),(-.117,.296)],-.304,.042,BRASS)
                    rod((0,-.333,.343),(0,-.311,.343),.038,IRON,17)
                    box((0,-.338,.304),(.022,.014,.068),INK)
                    for i in range(23):
                        p=V((U(-.319,.319),U(-.198,.198),.408))
                        rod(p,p+UP*.018,.055,pick([BRASS,GOLD,GILT]),9)
                    for i in range(6):
                        ball((U(-.291,.291),U(-.163,.163),.445),.04,TURQ,6,4)

def sail():
    with block("Stitched glider wings with bronze leading edges"):
        for sign in [-1,1]:
            def wing(u,v):
                c=1-u*.84
                y=-.469+u*1.062+v*c*1.198
                z=u*.214+.187*sin(pi*v)*c-.112*sin(pi*6*u)**2*v
                return V((sign*(.084+1.864*u),y,z))
            for i in range(24):
                for j in range(6):
                    mat=(SEAFOAM if (i//4)%2 else PARCHMENT) if j!=5 else CORAL
                    pts=[wing(i/24,j/6),wing(i/24,(j+1)/6),wing((i+1)/24,(j+1)/6),wing((i+1)/24,j/6)]
                    face(pts,mat,True)
                    face(pts[::-1],mat,True)
            for i in range(7):
                pipe([wing(i/6,j/8) for j in range(9)],.009,BARK,6)
            pipe([wing(i/24,0) for i in range(25)],.024,GILT,9)
            for j in range(1,7):
                k=wing(j/6,1)
                ball(k,.024,GOLD,7,4)
                rod(k,(sign*.251,-.21,-.67),.005,EP,5)
            rod(wing(0,0),wing(1,0),.024,BARK,8)
            rod((0,.691,0),wing(.749,.57),.018,OXIDE,8)
            rod((sign*.17,-.223,-.634),wing(0,.05),.021,BRASS,10)
            rod((sign*.17,-.223,-.634),(sign*.443,-.223,-.634),.024,OAK,8)
        beam((0,-.51,0),(0,.836,0),.169,OXIDE,.119)
        ring((0,-.51,0),.106,.017,GILT)
        ball((0,-.528,0),.079,TURQ,13,7)

EP='Fabric_6f5140'
