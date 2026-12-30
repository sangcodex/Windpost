"""Character-specific features, hair, headgear and trade emblems."""
from workshop import *


class Citizen(Portrait):
    def section(self,z):
        x,y,dy=super().section(z)
        if self.role in ("Smith","Miner","Angler"):
            x*=1.035+.067*clamp((1.22-z)*6.)
        elif self.role=="Child":
            x*=1.027
        return x,y,dy

    def sculpt(self,x,z):
        offset=super().sculpt(x,z)
        if self.role in ("Smith","Angler","Herbalist"):
            offset-=.007*exp(-((z-1.176)/.029)**2-(x/.036)**2)
        if self.role=="Child":
            offset*=.73
        return offset

    def haircut(self):
        who=self.role
        hair=P("Portrait - shaped hairline","Head")
        shade,body,shine=self.shade,self.hair,self.glint
        if who=="Smith":
            short_crop(self)
            return
        bun=who in ("Host","Herbalist")
        # A swept dome encloses the back, with shorter cut sections near the ears.
        def rise(p):
            return V((p.x,max(p.y,-.14+.629*max(0,1.375-p.z)),p.z))
        hair.oval((0,.04,1.308),(.227,.192,.211 if bun else .164),shade,
                  31,16,warp=rise)
        for i in range(17):
            a=(i+.5)*pi/17
            c=V((cos(a),sin(a),0))
            t=V((-sin(a),cos(a),0))
            high=c*.179+Z*1.394
            mid=c*.218+Y*.018+Z*1.262
            bottom=c*.203+Y*.014+Z*(1.176+.021*sin(i*1.632))
            if who=="Host":
                bottom.z-=.057
            points=[high,mid+t*.029,bottom+t*.034,bottom-t*.029+Z*.013]
            wire(hair,points,[(.028,.035),(.033,.045),(.036,.031),(.006,.005)],
                 shade if i%3 else body,9,3,c)
            wire(hair,[high+c*.018,mid+t*.029+c*.034,bottom+t*.034+c*.027,bottom-t*.021+Z*.017],
                 [.0005,.0033,.002,.0004],shine,4,3,c)
        if bun:
            self.rolled_bun(hair)
            return
        for sign in [-1.,1.]:
            for i in range(3):
                a=V((sign*.159,-.083,1.391))
                b=V((sign*(.201+.009*i),-.116+.031*i,1.288))
                q=V((sign*.209,-.086+.024*i,1.214+.022*i))
                wire(hair,[a,b,q],[(.023,.021),(.044,.017),(.002,.003)],
                     body if i==1 else shade,8,3,Y)
        for j in range(7):
            x=.052*(j-3)
            q=V((x,-.199+2.39*x*x,1.312+.024*cos(j*1.834)))
            if who=="Angler":
                q.z+=.021
            p=V((x+.042,-.093,1.414))
            tuft(hair,p,q,.056,.028,body if j%3 else shade,-Y,.251)
        self.tuck(hair)

    def tuck(self,hair):
        trimmed=[]
        for x,y,z in hair.verts:
            w=clamp((z-1.279)/.032)
            scale=min(1.,1./max(.0001,sqrt((x/.224)**2+(y/.192)**2)))
            factor=1.+w*(scale-1.)
            trimmed.append((x*factor,y*factor,z))
        hair.verts=trimmed

    def rolled_bun(self,k):
        grey=self.role=="Herbalist"
        band=V((-.033 if grey else .07,.159,1.489))
        k.oval(band,(.181,.165,.162),self.shade,17,11)
        for i in range(9):
            a=i*tau/9
            n=V((cos(a),sin(a),0))
            tangent=n.cross(Z)
            pts=[band+n*.097+Z*.123,band+n*.134+Z*.042+tangent*.068,
                 band+n*.159-Z*.031,band+n*.105-Z*.103-tangent*.05]
            wire(k,pts,[.032,.055,.049,.011],self.hair if i%3 else self.glint,10,3,n)
            wire(k,[v+n*d for v,d in zip(pts,[.017,.054,.041,.02])],
                 [.0005,.004,.003,.0009],self.glint,5,3,n)
        k.oval(band+Z*.152,(.095,.096,.042),self.hair,14,8)
        for s in [-1.,1.]:
            for j in range(5):
                crown=V((s*.028,-.177+j*.021,1.36+.034*j))
                temple=V((s*.171,-.168+j*.016,1.336+.026*j))
                behind=V((s*.212,-.027+j*.039,1.233+.031*j))
                end=band+X*.071*s-Z*.031
                path=[crown,temple,behind,end]
                wire(k,path,[(.019,.028),(.046,.042),(.038,.023),(.016,.022)],
                     self.hair if j%3 else self.shade,10,4,Z)
                wire(k,[crown-Y*.018,temple-Y*.039,behind+X*.032*s,end],
                     [.0004,.003,.0024,.0004],self.glint,5,3,Z)
            strand=[(.168*s,-.162,1.328),(.211*s,-.134,1.252),(.205*s,-.107,1.166),
                    (.171*s,-.142,1.137),(.16*s,-.136,1.163)]
            wire(k,strand,[.026,.031,.019,.01,.001],self.hair,9,3,Y)
            ring(k,(s*.224,-.052,1.138),Y,.018,.0036,GOLD,13)
            k.oval((s*.225,-.053,1.109),(.011,.011,.016),LIGHT if grey else PEARL,9,5)
        if grey:
            for s in [-1.,1.]:
                p=band+V((.218*s,-.079,.152))
                wire(k,[band-X*.131*s-Z*.123,p],.009,LEATHER,7,1)
                k.oval(p,(.021,)*3,GEM,9,5)
            rose(k,(-.197,-.121,1.437),.059,VIOLET,LINEN)
        else:
            rose(k,(.16,-.098,1.47),.093,WINE,SCARLET)
            for j in range(7):
                p=V((.171,-.104,1.456))
                tip=p+V((.089*cos(j*1.19),.04,.105*sin(j*1.19)))
                wire(k,[p,tip],.003,GOLD,5,1)
                k.oval(tip,(.009,)*3,PEARL,8,4)


def short_crop(person):
    k=P("Smith - coiled crop","Head")
    k.oval((0,.027,1.359),(.227,.192,.129),person.shade,26,13)
    for j in range(9):
        a=(j+.206)*pi/9
        c=V((.186*cos(a),.164*sin(a)+.043,1.255))
        k.oval(c,(.055,.047,.109),person.shade,10,6,(.17,.11*cos(j),0.))
    for level in range(3):
        for i in range(16):
            a=i*tau/16+level*.159
            r=.203-.054*level
            p=V((r*cos(a),.016+r*.893*sin(a),1.34+level*.075+.017*sin(i*4.13)))
            k.oval(p,(.061,.067,.073),person.hair if i%3 else person.shade,11,7)
            if i%3==0:
                wire(k,[p-Y*.062,p+X*.044-Y*.041+Z*.045,p+Z*.065],
                     [.001,.005,.001],person.glint,5,2,X)
    k.oval((0,.027,1.483),(.124,.133,.055),person.shade,15,8)
    for s in [-1,1]:
        wire(k,[(s*.188,-.089,1.351),(s*.223,-.046,1.246),(s*.208,-.071,1.171)],
             [.039,.042,.018],person.shade,11,3,Y)


def whiskers(person,full=True):
    k=P("Portrait - swept moustache and chin","Head")
    for s in [-1,1]:
        for j in range(3):
            z=1.153-.0087*j
            color=person.shade if j==1 else person.hair
            wire(k,[(0,-.214,z),(.037*s,-.217,z+.003),(.072*s,-.198,z),
                    (.107*s,-.183,z+.011),(.121*s,-.181,z+.03)],
                 [.005,.015,.012,.009,.001],color,8,3,Z)
        wire(k,[(.046*s,-.204,1.29),(.082*s,-.199,1.299),(.129*s,-.165,1.291)],
             [.006,.012,.004],person.shade,9,3,Z)
    if not full:
        return
    for i in range(17):
        t=(i-8)/8.
        x=.155*t
        z=1.105+.063*t*t
        y=-.151+.068*t*t
        p=V((x,y,z))
        wire(k,[p,p-Y*.032-Z*.044,p-Y*.023-Z*(.078+.033*(1.-abs(t))),
                p-X*.032*t-Z*(.077+.049*(1.-abs(t))+.008*cos(i*4.5))],
             [.022,.026,.014,.002],[person.shade,person.hair,person.glint,person.hair][i%4],
             9,3,X)


def spectacles(k,center,side,r):
    p=V(center)
    for s in [-1.,1.]:
        c=p+X*side*s
        ring(k,c,Y,r,.005,GOLD,26)
        wire(k,[c+X*r*s,(.205*s,-.109,p.z+.017),(.212*s,-.002,p.z+.006)],.004,TAN,6,2,Z)
        wire(k,[p+X*.033*s-Z*.031,p+X*.023*s-Z*.057],.009,GOLD,6,1,Z)
    wire(k,[p-X*(side-r),p+Z*.009,p+X*(side-r)],.005,GOLD,8,3,Z)


def smith_head(person):
    whiskers(person)
    k=P("Smith - leather eye protection","Head")
    ring(k,(0,0,1.349),Z,(.244,.227),.019,LEATHER,29,7)
    ring(k,(0,0,1.352),Z,(.255,.242),.007,STORM,27,6)
    for s in [-1,1]:
        p=V((.088*s,-.196,1.383))
        axis=V((s*.18,-1.,.286)).normalized()
        raised(k,p,axis,.086,TAN,.068,COCOA,16)
        raised(k,p+axis*.051,axis,.077,BANDS,.029,GOLD,19)
        k.disk(p+axis*.071,axis,.061,.023,"Eye_Glass_1E4F54",21)
        ring(k,p+axis*.081,axis,.059,.005,GOLD,19)
        k.oval(p+axis*.085+Z*.026-X*.017,(.021,.003,.006),GEM,8,4)
        button(k,(s*.243,-.039,1.351),(s,-.2,.05),.015)
    wire(k,[(-.033,-.232,1.387),(0,-.241,1.393),(.033,-.232,1.387)],.011,BRONZE)
    ring(k,(.226,-.044,1.14),Y,.019,.0047,GOLD,13)


def miner_head(person):
    k=P("Miner - riveted dome","Head")
    seams=k.loft([(1.321,.237,.218),(1.33,.258,.237),
                   (1.354,.257,.24),(1.371,.253,.237),(1.424,.241,.224),
                   (1.486,.207,.199),(1.526,.164,.153),(1.557,.104,.106),(1.57,.047,.048),
                   (1.577,.014,.014)],"Paint_Yellow_EDA82D",32,2,power=.897)
    k.rim(seams[2],.0127,TARNISH,7)
    k.rim(seams[6],.0097,BRONZE,6)
    for j in range(0,32,4):
        wire(k,[row[j] for row in seams[5:-1]],.0094,GOLD,6,1,Z)
        button(k,seams[4][j],(cos(j*pi/16),sin(j*pi/16),0),.0098)
    for j in range(0,32,2):
        k.oval(seams[6][j],(.009,)*3,COAL,8,4)
    peak=[]
    for t in [0.,.18,.88,1.]:
        points=[]
        for j in range(20):
            a=(j/19.-.5)*2.64
            points.append(V((.252*sin(a),-(.24+.093*pow(cos(a),1.8)*t)*cos(a),
                             1.361+.01*cos(2*a)-.039*t)))
        peak.append(points)
    k.skin(peak[::-1],OILSKIN,cap=False,closed=False)
    wire(k,peak[-1],.007,GOLD,6,1,Z)
    p=V((0,-.218,1.452))
    k.disk(p,-Y,.093,.072,STORM,19)
    k.disk(p-Y*.042,-Y,.078,.04,GOLD,23)
    ring(k,p-Y*.066,Y,.064,.009,STORM,21)
    k.oval(p-Y*.076,(.061,.029,.061),EMBERS,17,8)
    for i in range(3):
        x=(i-1)*.033
        wire(k,[(x,-.307,1.412),(x,-.332,1.451),(x,-.307,1.49)],.0032,BRONZE,6,2,X)
    wire(k,[(.072,-.231,1.475),(.209,-.166,1.494),(.246,-.015,1.413),
            (.227,.091,1.362),(.165,.188,1.232)],.009,COAL,7,3,Z)
    for s in [-1.,1.]:
        p=person.point(s*.117,1.154,.002)
        for j in range(4):
            k.oval(p+V((s*.009*j,.004*j,.003*j)),(.006,.003,.004),BRONZE,8,4)


def angler_head(person):
    whiskers(person)
    k=P("Angler - oilskin sou'wester","Head")
    dye="Paint_Oilskin_DFA039"
    def ripple(p,a):
        x,y,z=p
        factor=clamp((1.35-z)*12.)
        return V((x,y,z-.058*y+.017*sin(a*3.)-.151*clamp(y*5.)*factor))
    strips=k.loft([(1.286,.332,.387),(1.304,.334,.392),(1.326,.294,.279),
                   (1.358,.24,.226),(1.438,.242,.23),(1.509,.192,.193),
                   (1.542,.12,.129),(1.557,.011,.013)],dye,38,2,.969,ripple)
    for j in [1,6,8]:
        k.rim(strips[j],.009 if j!=8 else .005,COCOA,6)
    k.rim(strips[7],.017,CLOVER,7)
    for s in [-1.,1.]:
        wire(k,[(.217*s,-.071,1.285),(.226*s,-.119,1.18),(.133*s,-.146,1.069),
                (0,-.139,1.023)],.0045,TAN,6,2,X)
    k.oval((0,-.139,1.023),(.029,.012,.021),CLOVER,9,5)
    p=V((-.209,-.147,1.412))
    ring(k,p,Y,.029,.004,GOLD,19)
    wire(k,[p,p+V((-.026,-.009,.034)),p+V((-.019,-.011,.07))],.006,BRONZE,7)
    for s in [-1,1]:
        tuft(k,p+Z*.024,p+V((s*.069,.043,.158)),.021,.006,
             SCARLET if s>0 else CLOVER,-Y)


def hairstyle(name):
    person=Citizen(name)
    if name=="Miner": miner_head(person)
    if name=="Smith": smith_head(person)
    if name=="Angler": angler_head(person)
    if name=="Herbalist":
        spectacles(P("Herbalist - brass glasses","Head"),(0,-.243,1.212),.092,.064)
    return person
