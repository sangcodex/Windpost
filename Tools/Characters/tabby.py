"""A marmalade tabby with a continuous coat field and independently posed paws."""
from atelier import *
from tailoring import button, buckle, GOLD, LIGHT, THREAD

CREAM="Fur_Socks_FFFAEB"
WHITE="Fur_Silver_FFFFF9"
WARM="Fur_Wheat_F9DCA6"
GINGER="Fur_Marmalade_E98934"
TAN="Fur_Gold_F7A348"
COPPER="Fur_Copper_B64B23"
SABLE="Fur_Sable_762D1D"
BLACK="Eye_SoftInk_241421"
PINK="Skin_Rose_EF937A"
CORAL="Skin_Pad_D57065"
LIGHTROSE="Skin_Peach_FFBE9B"
VELVET="Leather_Crimson_B21C36"
BROWN="Leather_Wine_6A212A"
BASE="Fur_Tabby_FFFFFF"

def blend(c,d,r):
    r=clamp(r)
    return tuple(a+(b-a)*r for a,b in zip(c,d))


def oranges(shade, stripe=0, white=0):
    gold=blend(rgb("FFB552"),rgb("D76321"),shade)
    marbled=blend(gold,rgb("923318"),stripe)
    return blend(marbled,rgb("FFF8E6"), white)


def line(d,width):
    return exp(-(d/width)**2)


def tuft(k,p,n,d,length,width,color,lift=.004):
    n,d=V(n).normalized(),V(d).normalized()
    side=d.cross(n).normalized()
    rows=[]
    for dist,w,h in ((0.,.83,-.004),(.38,1.,lift*.6),(.72,.61,lift), (1.,.03,lift*.94)):
        q=V(p)+d*length*dist+n*h
        rows.append([q-side*w*width-n*.0019,q+n*.0014*w,q+side*w*width-n*.0019])
    k.skin(rows,color,closed=False,cap=False)


def torso_color(p,i=0,j=0):
    x,y,z=p
    t=clamp((.376-z)/.215)
    mantle=clamp(1-t+.062*sin(t*8-y*31.)+.032*sin(y*86.+x*31.))
    q=y-.008*sin(t*7)-.011*sin(y*21.+t*6.)-.022*t
    stripes=0.
    for m,h in enumerate([-.195,-.154,-.115,-.076,-.008,.049,.107,.17,.226,.272]):
        taper=clamp(1.1-t*(.77+.21*cos(m*3.9)))
        width=(.009+.005*cos(m*1.8))*taper+.003
        center=h+.043*t*t*cos(m*2.)
        stripes=max(stripes,taper*line(q-center,width))
    stripes=max(stripes,.63*line(x,.016)*clamp((z-.28)*24))
    bib=clamp((.166-z-.025*sin(y*19.)-y*.04)/.023)
    bib=max(bib,clamp((-y-.195+.035*sin(z*7.))/.029))
    return oranges(mantle,.82*stripes,bib)


def torso():
    base=Part("Marmalade - shoulders, flank and haunch","Body")
    # Y sections from brisket to rump. X cross -Z points in +Y.
    sections=[(-.259,.296,.029,.03),(-.243,.286,.057,.059),(-.207,.26,.084,.107),
              (-.156,.242,.097,.128),(-.103,.241,.096,.119),(-.041,.239,.087,.112),
              (.016,.245,.084,.103),(.073,.25,.081,.096),(.119,.266,.087,.099),
              (.165,.252,.099,.124),(.204,.248,.107,.124),(.246,.248,.096,.119),
              (.287,.251,.074,.089),(.305,.254,.048,.056),(.316,.25,.009,.012)]
    rows=[]
    for y,z,rx,rz in interpolate(sections,6):
        verts=ellipse((0,y,z),(rx,rz),68,X,-Z)
        for i,v in enumerate(verts):
            v.z += .0018*exp(-((v.z-.36)/.019)**2)*sin(1.67*i+13*y)
        rows.append(verts)
    base.skin(rows,BASE,tint=torso_color)
    neck=Part("Winter chest - plastron and ruff","Body")
    neck.loft([(.119,.025,.035,0,-.181),(.144,.056,.065,0,-.172),
               (.18,.08,.078,0,-.166),(.239,.087,.094,0,-.183),
               (.288,.079,.068,0,-.197),(.316,.069,.061,0,-.206),
               (.35,.068,.068,0,-.212),(.385,.078,.065,0,-.219)],CREAM,n=21,steps=2)
    for j in range(21):
        u=pi*(j/20.-.5)
        d=V((sin(u),-cos(u),0))
        start=V((0,-.183,.269+.007*sin(j*3.7)))+d*.076
        tuft(neck,start,d,-Z+d*.24,.057+.013*sin(j*3.2),.016,CREAM if j%4 else WHITE,.009)
        if 2<j<18:
            tuft(neck,start-Z*.029-d*.008,d,-Z+d*.153,.069+.017*sin(j*3.4),.015,CREAM if j%3 else WHITE,.007)


def collar():
    band=Part("Velvet collar - bell and brass tag","Body")
    rows=band.loft([(.271,.085,.075,0,-.197),(.273,.088,.078,0,-.197),
                    (.297,.084,.074,0,-.205),(.302,.082,.073,0,-.206)],
                   VELVET,24,power=.97,warp=lambda p,t:p+Z*.008*sin(t))
    for row in (rows[1],rows[2]):
        band.rim(row,.0015,BROWN,5)
    for j in range(0,24,3):
        p=(rows[1][j]+rows[2][j])*.5
        button(band,p,(cos(j*tau/24),sin(j*tau/24),0),.0039,inset=False)
    buckle(band,(.086,-.195,.285),.013,.016,GOLD,Y,Z,.0025)
    band.rim(ellipse((0,-.279,.26),(.009,.013),18,X,Z),.0019,GOLD,6)
    bell=Part("Bell - spherical slit chime","Bell")
    bell.oval((0,-.283,.237),(.021,.019,.021),GOLD,16,9)
    bell.rim(ellipse((0,-.283,.238),(.022,.021),24),.0021,LIGHT,6)
    bell.oval((0,-.301,.231),(.004,.0035,.0045),SABLE,9,5)
    bell.sweep([(0,-.303,.231),(0,-.301,.226),(0,-.294,.22),(0,-.286,.216)],.0013,SABLE,5,1)


def legs():
    for side,s in [("L",-1),("R",1)]:
        for front in (True,False):
            upper="Fore" if front else "Hind"
            lower="Wrist" if front else "Hock"
            k=Part(("Foreleg " if front else "Haunch ")+side,upper+side)
            shin=Part("White sock - "+lower+side,lower+side)
            if front:
                sections=[(.114,.019,.027,s*.054,-.149),(.136,.03,.039,s*.057,-.142),
                          (.174,.035,.051,s*.059,-.142),(.209,.038,.055,s*.06,-.143),
                          (.257,.041,.058,s*.059,-.154),(.293,.034,.046,s*.056,-.161),
                          (.32,.016,.024,s*.05,-.154)]
                leg=[(.034,.026,.028,s*.057,-.17),(.055,.028,.033,s*.055,-.164),
                     (.078,.027,.029,s*.055,-.158),(.115,.031,.037,s*.054,-.149),
                     (.142,.03,.041,s*.057,-.141),(.167,.022,.025,s*.057,-.148)]
                offset=0 if s>0 else .033
            else:
                sections=[(.094,.017,.018,s*.067,.222),(.109,.028,.03,s*.068,.219),
                          (.135,.034,.052,s*.071,.189),(.172,.045,.084,s*.076,.16),
                          (.216,.049,.093,s*.068,.177),(.255,.052,.086,s*.06,.19),
                          (.298,.04,.071,s*.054,.199),(.328,.027,.057,s*.045,.202)]
                leg=[(.031,.025,.026,s*.062,.16),(.052,.026,.034,s*.063,.173),
                     (.084,.027,.032,s*.068,.212),(.105,.03,.034,s*.068,.22),
                     (.121,.032,.036,s*.067,.207),(.144,.017,.011,s*.068,.189)]
                offset=.008 if s>0 else .005
            def shade(p,i,j):
                x,y,z=p
                sock=clamp((.103+offset+.006*sin(i*.77)-z)/.012)
                if not front:
                    sock=clamp((.075+offset+.005*sin(i*.72)-z)/.01)
                stripe=(.5+.5*cos(z*157.+12.*y-.36*sin(y*63.)))**5
                c=oranges(.32,.66*stripe,sock)
                return blend(c,torso_color(p),clamp((z-.174)*12.5))
            k.loft(sections,BASE,20,steps=6,tint=shade)
            shin.loft(leg,BASE,17,steps=4,tint=shade)
            base=V((s*.057,-.183,.025)) if front else V((s*.062,.151,.024))
            shin.oval(base,(.035,.046,.024),CREAM,16,8,power=.86)
            shin.oval(base+V((0,.012,-.015)),(.023,.025,.007),CORAL,11,5)
            for t in range(4):
                u=t-1.5
                toe=base+V((.0158*u,-.031+.009*abs(u),-.007))
                shin.oval(toe,(.0115,.022,.0166),WHITE,10,6,(0,0,u*.15))
                shin.oval(toe-Z*.0105,(.0081,.0099,.004),PINK,9,4)


def tail():
    a=Part("Plume - striped base","Tail")
    b=Part("Plume - silver brush","Tip")
    raw=[(0,.24,.298,.038),(.027,.292,.302,.043),(.055,.36,.342,.047),
         (.083,.413,.393,.05),(.092,.429,.449,.049),(.1,.421,.51,.052),
         (.091,.386,.558,.047),(.062,.346,.573,.037),(.039,.311,.56,.012),
         (.032,.296,.546,.001)]
    rings=interpolate(raw,7)
    rows=[]
    points=[V(v[:3]) for v in rings]
    for i,p in enumerate(points):
        d=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        x,y=frame(d,X)
        row=ellipse(p,(max(.0001,rings[i][3]),max(.0001,rings[i][3]*.97)),43,x,y)
        rows.append([v+(v-p)*(.048*sin(j*2.12+i*.25)+.021*cos(j*2.845+i*.47)) for j,v in enumerate(row)])
    def stripe(p,i,j):
        q=(.5+.5*cos(j*.74-.4*sin(i*.88)))**3
        return oranges(.36,.96*q,clamp((j-43+.98*sin(i*.77))/5.))
    a.skin(rows[:31],BASE,tint=stripe)
    b.skin(rows[28:],BASE,tint=lambda p,i,j:stripe(p,i,j+28))
    for i in range(9,56,3):
        p=points[i]
        d=(points[i+2]-points[i-1]).normalized()
        for j in range(21):
            h=(i*17+j*2)%43
            lengths=[i,i+1,i+2,i+3]
            q=rows[i][h]
            n=(q-p).normalized()
            across=d.cross(n).normalized()
            leaf=[]
            for m,k in enumerate(lengths):
                width=[.0009,.0018,.0013,.00016][m]
                center=rows[k][h]+n*[-.002,.0008,.0023,.004+.0025*abs(sin(j*1.64+i))][m]
                leaf.append([center-across*width,center+across*width])
            (a if i<29 else b).skin(leaf,BASE,closed=False,cap=False,
                tint=lambda pos,u,w:stripe(pos,h,lengths[w]))


CENTER=V((0,-.22,.389))


def head(napping=False):
    skull=Part("Portrait - feline mask and blaze","Head")
    def section(z):
        t=clamp((z-CENTER.z)/.113,-.9999,.9999)
        return .136*sqrt(1-t*t)*(1+.07*line(t+.25,.26)),.112*sqrt(1-t*t),CENTER.y-.018*line(t+.35,.42)
    def extra(x,z):
        snout=.043*line(z-.36,.03)*line(x,.034)
        pads=.021*line(z-.344,.024)*line(abs(x)-.04,.032)
        sockets=.01*line(z-.395,.035)*line(abs(x)-.061,.036)
        return -snout-pads+sockets
    def front(x,z,offset=0.):
        rx,ry,y=section(z)
        return V((x,y-ry*sqrt(max(0,1-(x/rx)**2))+extra(x,z)-offset,z))
    rows=[]
    for j in range(63):
        z=CENTER.z+.113*sin((pi-.032)*(j/62.-.5))
        rx,ry,y=section(z)
        loop=ellipse((0,y,z),(rx,ry),120)
        rows.append([v+Y*extra(v.x,z)*clamp((y-v.y)*51) for v in loop])
    def markings(p,i,j):
        x,y,z=p
        t=(z-.405)*22.
        mline=line(abs(x)-.034+.012*line(z-.445,.028),.0081)
        center=line(x,.0083)
        upper=clamp((z-.411)/.029)
        mask=clamp((-y-.218)/.04)
        stripe=clamp(upper*(mline*.99+center*.74)+.94*line(abs(x)-.076+.039*t,.006)*upper)
        side=.9*line(z-.369-.37*(abs(x)-.09)-.51*(y+.289),.008)
        side+=.72*line(z-.345-.33*(abs(x)-.08)-.48*(y+.289),.007)
        side+=.62*line(z-.399-.12*(abs(x)-.08)-.39*(y+.289),.0066)
        stripe=max(stripe,side*clamp((abs(x)-.07)/.03))
        ring=sqrt(((abs(x)-.06)/.033)**2+((z-.396)/.033)**2)
        stripe=max(stripe,.67*line(ring-.86,.32)*mask)
        bib=clamp((.366-z-.15*abs(x)+.045*line(x,.018))/.017)*mask
        bib=max(bib,clamp((.352-z+.013*line(abs(x)-.029,.026))/.016)*mask)
        bib=max(bib,clamp((.312-z)/.013))
        return oranges(.24+.39*clamp((z-.393)/.053),stripe,bib)
    skull.skin(rows,BASE,tint=markings)
    for side,s in [("L",-1),("R",1)]:
        ear(side,s)
        for j in range(12):
            v=V(((.118+.009*sin(j*.34))*s,-.242-j*.004,.412-j*.0065))
            tuft(skull,v,(s,-.38,-.05),(s*.57,.53,-.58),.033+.011*sin(j*2.),.011,
                 CREAM if j>=9 else (GINGER if j%2==0 else TAN),.0041)
        for j in range(7):
            v=V((s*(.046+.011*j),-.316+.006*j,.348+.003*j))
            tuft(skull,v,(s*.31,-1.,-.02),(s*.85,.37,-.57),.043+.008*sin(j*2.3),.011,
                 CREAM if j%2==0 else WHITE,.003)
    for i in range(5):
        tuft(skull,(.014-.004*i,-.202-.008*i,.496),Z,-X+Y*.14,.034+.006*cos(i*3.6),.012,
             TAN if i%3 else GINGER,.009+.003*sin(i))
    if napping:
        lids=Part("Sleeping - closed lids","Blink")
        for side in [-1,1]:
            arc=[front(side*(.029+i*.007),.395-.009*sin(i*pi/9),.0016) for i in range(10)]
            lids.sweep(arc,[.0003,.0018,.0022,.0026,.0027,.0027,.0024,.0023,.0018,.0003],
                       BLACK,7,2,Z)
    else:
        eyes(front)
    muzzle(front)


def ear(side,s):
    k=Part("Ear - tufted shell "+side,"Ear"+side)
    outer=[(.404,.034,.022,.086*s,-.208),(.427,.052,.035,.091*s,-.212),
           (.452,.049,.035,.095*s,-.216),(.481,.039,.029,.109*s,-.213),
           (.526,.021,.015,.128*s,-.205),(.542,.009,.008,.132*s,-.2),
           (.55,.002,.003,.132*s,-.2)]
    def curl(p,a):
        x,y,z=p
        return V((x,y+.011*line(x*s-.109,.026)*line(z-.485,.04)*clamp((-.21-y)*68.),z))
    k.loft(outer,GINGER,19,3,warp=curl,tint=lambda p,i,j:(1.-.1*j/18,1.-.32*j/18,1.-.28*j/18))
    k.loft([(.432,.019,.007,.103*s,-.236),(.45,.035,.011,.105*s,-.24),
            (.475,.032,.011,.112*s,-.237),(.511,.016,.009,.123*s,-.225),
            (.532,.002,.004,.13*s,-.214)],PINK,n=17,steps=3,warp=curl,
           tint=lambda p,i,j:(1.-.13*line(p.z-.476,.021),1.-.47*line(p.z-.47,.022),1.-.39*line(p.z-.47,.022)))
    k.sweep([(.06*s,-.241,.445),(.083*s,-.246,.472),(.116*s,-.224,.519),(.13*s,-.209,.54)],
            [.005,.006,.003,.0005],WARM,7,3,Y)
    for j in range(8):
        start=V(((.083+j*.006)*s,-.241,.448))
        tuft(k,start,(-.21*s,-1,.07),(s*(.49-.131*j),-.12,1.),.029+.009*sin(j*2.),.007,CREAM,.009)


def eyes(front):
    k=Part("Eyes - amber rims and lagoon irises","Blink")
    for s in [-1.,1.]:
        x0=.06*s
        z0=.396
        def eye(x,z,gap):
            return front(x0+.89*(x-x0),z0+.89*(z-z0),.0019+gap*.69+.006*clamp(1-((x-x0)/.032)**2-((z-z0)/.029)**2))
        def lens(w,h,offset,shade,shift=0):
            rings=[]
            for j in range(6):
                loop=[]
                for i in range(24):
                    a=tau*i/24.
                    t=(1-j/5.05)
                    dx=w*cos(a)*t
                    dz=h*sin(a)*t
                    loop.append(eye(x0+dx-s*shift,z0+dz+.08*s*dx,offset))
                rings.append(loop)
            k.skin(rings,shade,cap=False)
        lens(.032,.03,.000,BLACK)
        lens(.0285,.0264,.0017,"Eye_Emerald_69A079")
        lens(.022,.022,.0034,"Eye_Jade_31635A",.001*s)
        lens(.016,.024,.005,"Eye_Obsidian_12191F",.001)
        arc=[eye(x0+.024*sin(j*.18),z0-.021*cos(j*.18),.0038) for j in range(-6,7)]
        k.sweep(arc,[.001+.001*sin(i*pi/12) for i in range(13)],"Eye_Lime_D9EA9D",5,1,Y)
        k.oval(eye(x0-.008,z0+.012,.006),(.006,.003,.0065),"Eye_Glint_FFFFFF",10,6)
        k.oval(eye(x0+.008,z0-.009,.006),(.0029,.0024,.0029),"Eye_Glint_FFECD3",8,5)
        k.sweep([eye(x0-.027*s,z0+.014,.006),eye(x0-.007*s,z0+.029,.005),
                 eye(x0+.019*s,z0+.027,.006),eye(x0+.038*s,z0+.015,.005)],
                [.0005,.0034,.0037,.0003],COPPER,7,3,Y)
        k.sweep([eye(x0-.026*s,z0+.014,.001),eye(x0-.007*s,z0+.028,.002),
                 eye(x0+.019*s,z0+.027,.001),eye(x0+.037*s,z0+.014,0)],
                [.0007,.003,.003,.0003],BLACK,6,3,Y)


def muzzle(front):
    k=Part("Muzzle - milk, whiskers and lip","Head")
    k.oval((0,-.355,.327),(.035,.023,.017),CREAM,14,7)
    k.loft([(.346,.002,.003,0,-.387),(.35,.009,.006,0,-.388),
            (.357,.016,.008,0,-.389),(.363,.012,.006,0,-.387),(.365,.002,.002,0,-.387)],
           "Skin_Mauve_CA6257",15,2,.73)
    k.oval((-.004,-.397,.36),(.004,.0015,.0019),LIGHTROSE,9,4)
    k.sweep([(0,-.389,.349),(0,-.388,.339)],.0014,SABLE,6,1,X)
    for s in [-1,1]:
        k.oval((.025*s,-.357,.346),(.034,.03,.025),CREAM,16,8,tilt=(.0,0,.24*s))
        k.sweep([(0,-.388,.339),(.009*s,-.385,.334),(.021*s,-.379,.33),(.037*s,-.382,.34)],
                [.0016,.0016,.0015,.0005],SABLE,6,3,Z)
        for j in range(3):
            x=.031+.007*j
            z=.342+.006*j-.001*j*j
            p=V((s*x,-.384+j*.002,z))
            k.oval(p,(.0014,.0011,.0016),"Skin_Freckle_B17C5F",7,4)
            k.sweep([p,(s*.084,-.398,z+.012*j),(.137*s,-.375,z+j*.013-.003),
                     ((.182+.016*j)*s,-.328+.014*j,z-.03+.021*j)],
                    [.001,.0009,.00063,.00016],WHITE,5,3,Y)


def cat():
    pivot("Body",(0,0,.247))
    pivot("Head",(0,-.202,.318),"Body")
    pivot("Blink",(0,-.311,.396),"Head")
    pivot("Bell",(0,-.278,.264),"Body")
    for side,s in [("L",-1),("R",1)]:
        pivot("Ear"+side,(.096*s,-.221,.441),"Head")
        pivot("Fore"+side,(.055*s,-.137,.244),"Body")
        pivot("Wrist"+side,(.055*s,-.144,.14),"Fore"+side)
        pivot("Hind"+side,(.064*s,.172,.245),"Body")
        pivot("Hock"+side,(.064*s,.221,.107),"Hind"+side)
    pivot("Tail",(0,.264,.297),"Body")
    pivot("Tip",(.092,.429,.449),"Tail")
    torso()
    legs()
    tail()
    collar()
    head()


def rest_tail(nap):
    if nap:
        sections=[(.139,.103,.116,.035),(.216,.111,.089,.041),(.265,.07,.062,.045),
                  (.277,-.016,.048,.045),(.251,-.125,.043,.043),(.162,-.209,.047,.045),
                  (.07,-.231,.04,.041),(.004,-.231,.031,.031),(-.034,-.218,.026,.008)]
    else:
        sections=[(.002,.143,.121,.027),(.048,.211,.073,.04),(.134,.201,.047,.045),
                  (.195,.123,.047,.044),(.194,-.016,.048,.045),(.15,-.131,.045,.041),
                  (.065,-.208,.044,.044),(-.024,-.21,.043,.045),(-.086,-.187,.04,.032),
                  (-.104,-.161,.038,.015),(-.108,-.153,.038,.002)]
    pivot("Tail",sections[0][:3],"Body")
    pivot("Tip",sections[-4][:3],"Tail")
    knots=interpolate(sections,5)
    pts=[V(q[:3]) for q in knots]
    meshes=[]
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        ax,ay=frame(tangent,Z)
        r=knots[i][3]
        ring=ellipse(p,(r,r),29,ax,ay)
        row=[]
        for j,q in enumerate(ring):
            v=q+(q-p)*(.035*sin(j*2.62+i*.21))
            v.z=max(.0005,v.z)
            row.append(v)
        meshes.append(row)
    def gradient(p,i,j):
        u=j/(len(meshes)-1)
        stripe=(.5+.5*cos(u*tau*7+.43*sin(i*.67)))**2
        return oranges(.32,.87*stripe,clamp((u-.71)/.12))
    split=(len(sections)-4)*5
    Part("Resting brush - wrapped around paws","Tail").skin(meshes[:split+1],BASE,tint=gradient)
    Part("Resting brush - cream plume","Tip").skin(meshes[split:],BASE,tint=lambda p,i,j:gradient(p,i,j+split))


def rest_face(nap):
    center=V((-.103,-.112,.169)) if nap else V((0,-.094,.491))
    pitch=.403 if nap else -.06
    tilt=-.245 if nap else -.075
    yaw=.268 if nap else .082
    rot=mathutils.Euler((pitch,tilt,yaw)).to_matrix()
    def shift(p):
        return center+rot@(V(p)-CENTER)
    pivot("Head",shift((0,-.202,.318)),"Body")
    pivot("Blink",shift((0,-.311,.396)),"Head")
    pivot("Bell",shift((0,-.278,.264)),"Body")
    for side,s in [("L",-1),("R",1)]:
        pivot("Ear"+side,shift((.096*s,-.221,.441)),"Head")
    first=len(PARTS)
    head(napping=nap)
    collar()
    for k in PARTS[first:]:
        k.verts=[tuple(shift(p)) for p in k.verts]


def rest_body(nap):
    body=Part("Resting coat - folded barrel","Body")
    if nap:
        body.oval((.016,.041,.123),(.226,.178,.13),BASE,n=74,bands=44,power=.86,
                  warp=lambda p: V((p.x,p.y-.054*line(p.x-.129,.066),max(.0008,p.z+.016*p.x))),
                  tint=lambda p,i,j: oranges(.56,.78*(.5+.5*cos(11*tau*i/74-.52*sin(j*.24)))**4
                                              *clamp((p.z-.05)/.106),clamp((-p.z+.063)/.038)))
    else:
        body.loft([(.006,.091,.104,0,.069),(.021,.124,.131,0,.053),
                   (.069,.133,.156,0,.052),(.122,.124,.154,0,.051),
                   (.201,.106,.13,0,.038),(.249,.093,.116,0,.011),
                   (.308,.088,.113,0,-.019),(.357,.096,.108,0,-.033),
                   (.4,.087,.095,0,-.042),(.437,.075,.072,0,-.06),
                   (.476,.061,.06,0,-.073)],BASE,68,8,
                  tint=lambda p,i,j:oranges(.29+.53*clamp((p.y+.056)*8.),
                       .78*(.5+.5*cos(p.z*114-p.y*19+sin(i*.53)*.61))**3*clamp((abs(p.x)-.009)*10.),
                       clamp((-p.y-.04)/.026)))
        mane=Part("Resting coat - chest ruff","Body")
        for i in range(18):
            a=(i/17.-.5)*2.24
            d=V((sin(a),-cos(a),0))
            p=V((0,-.039,.363+.008*sin(i*1.7)))+d*.105
            tuft(mane,p,d,-Z,.045+.023*sin(i*1.23)**2,.012,CREAM if i%3 else WHITE,.006)


def rest_legs(nap):
    for side,s in [("L",-1),("R",1)]:
        x=s*.061
        fore=V((x-.053,-.163,.025)) if nap else V((x,-.118,.026))
        pivot("Fore"+side,(x,-.04,.143 if nap else .312),"Body")
        pivot("Wrist"+side,(x,fore.y+.024,.063),"Fore"+side)
        pivot("Hind"+side,(x,.071,.12),"Body")
        pivot("Hock"+side,(x,.024,.051),"Hind"+side)
        arm=Part("Resting coat - foreleg "+side,"Fore"+side)
        if nap:
            arm.sweep([(x,-.059,.118),(x,-.093,.072),fore+Y*.016],[(.049,.035),(.033,.035),(.022,.027)],
                      CREAM,13,3,X)
        else:
            arm.loft([(.041,.026,.032,x,-.097),(.105,.031,.034,x,-.081),
                      (.185,.036,.037,x,-.066),(.201,.041,.042,x,-.06),
                      (.278,.041,.055,x,-.056),(.334,.043,.058,x,-.051),
                      (.367,.026,.049,x,-.039)],BASE,18,5,
                      tint=lambda p,i,j:oranges(.36,.69*(.5+.5*cos(155*p.z+9*p.y))**4,
                                                clamp((.142-p.z)/.025)))
        paws=Part("Resting coat - forepaw "+side,"Wrist"+side)
        paws.oval(fore,(.036,.047,.025),CREAM,15,8,power=.92)
        for j in range(4):
            pos=fore+V(((j-1.5)*.0142,-.031+.006*abs(j-1.5),-.006))
            paws.oval(pos,(.011,.023,.017),WHITE,9,5)
        leg=Part("Resting coat - haunch "+side,"Hind"+side)
        foot=Part("Resting coat - heel "+side,"Hock"+side)
        if nap:
            p=V((.101*s+.029,.03,.081))
            leg.oval(p,(.085,.127,.075),BASE,26,20,tilt=(.01,.05,.34),
                     tint=lambda p,i,j:oranges(.52,.74*(.5+.5*cos(164*p.y+28*p.z))**3))
            foot.oval((p.x,-.078,.027),(.043,.067,.026),CREAM,13,8)
        else:
            leg.oval((s*.084,.018,.124),(.074,.105,.106),BASE,38,25,tilt=(-.53,0,.06*s),
                     tint=lambda p,i,j:oranges(.29,.73*(.5+.5*cos(112*p.z+22*p.y))**4,
                                               clamp((.056-p.z)/.012)))
            foot.oval((s*.108,-.024,.033),(.041,.085,.032),CREAM,15,8)
            for j in range(3):
                foot.oval((s*(.109+(j-1)*.019),-.098,.023),(.014,.023,.02),WHITE,10,5)


def rest(nap):
    pivot("Body",(0,0,.105 if nap else .12))
    rest_body(nap)
    rest_legs(nap)
    rest_tail(nap)
    rest_face(nap)
    if nap:
        for part in PARTS:
            part.verts=[(x,y,max(z,.0003)) for x,y,z in part.verts]
