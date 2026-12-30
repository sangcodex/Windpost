"""Shared head anatomy and profession-specific portraits."""
from atelier import *


FACE = {
    "Courier": ("FFD1A6", "DB7155", "48251E", "713924", "A05B32", "38636A"),
    "Baker": ("F1B488", "BD6047", "532825", "903D24", "BB6534", "966137"),
    "Florist": ("CE865F", "A0463F", "2E1921", "482331", "7E4038", "6E7C41"),
    "Keeper": ("F0B585", "B75F4B", "70514A", "AEA298", "EBD8BD", "437972"),
}
INK = "Matte_Lash_29141D"
LIP = "Skin_Smile_8F3F3B"
GOLD = "Brass_Honey_EBA74A"
LIGHT = "Brass_Rim_FFD891"
COTTON = "Fabric_Cream_FFE6B8"
INKBLUE = "Fabric_DeepNavy_132A38"


def gauss(x,z,u,v,rx,rz):
    return exp(-(((x-u)/rx)**2+((z-v)/rz)**2))


class Portrait:
    def __init__(self,role):
        self.role = role
        skin, blush, shade, base, hi, iris = FACE[role]
        self.skin = "Skin_Honey_"+skin
        self.rose = "Skin_Blush_"+blush
        self.shade = "Hair_Curls_"+shade
        self.hair = "Hair_Locks_"+base
        self.glint = "Hair_Tips_"+hi
        self.iris = "Eye_Iris_"+iris
        self.chin = 1.034
        self.cz = 1.246
        self.rz = self.cz-self.chin
        self.face()
        self.portrait()
        first=len(PARTS)
        self.haircut()
        if role=="Courier":
            for k in PARTS[first:]:
                revised=[]
                for x,y,z in k.verts:
                    limit=1.292-.113*x-.124*y
                    w=clamp((z-limit)/.042)
                    scale=min(1.,1./max(.0001,sqrt((x/.217)**2+(y/.185)**2)))
                    scale=1.+w*(scale-1.)
                    revised.append((x*scale,y*scale,z))
                k.verts=revised
        if role=="Keeper":
            self.beard()

    def section(self,z):
        h = clamp((z-self.cz)/self.rz,-.9999,.9999)
        w = sqrt(1-h*h)
        rx = .223*w*(1+.013*h+.023*exp(-((h+.39)/.36)**2))
        ry = .201*w*(1+.05*h)
        return rx,ry,-.014+.032*h

    def sculpt(self,x,z):
        # Bridge and tip of the nose, malar pads, sockets and a full lower lip.
        tip = .035*gauss(x,z,0,1.182,.031,.023)
        bridge = .015*gauss(x,z,0,1.209,.027,.042)
        cheek = .009*gauss(abs(x),z,.106,1.169,.053,.049)
        eye = .009*gauss(abs(x),z,.083,1.23,.055,.047)
        mouth = .008*gauss(x,z,0,1.119,.058,.033)
        return eye-tip-bridge-cheek-mouth

    def y(self,x,z):
        rx,ry,oy = self.section(z)
        return oy-ry*sqrt(max(0.,1-(x/rx)**2))+self.sculpt(x,z)

    def point(self,x,z,off=0.):
        return V((x,self.y(x,z)-off,z))

    def face(self):
        skin = Part("Portrait - cheek and nose sculpt","Head")
        rows=[]
        for j in range(55):
            z = self.cz+self.rz*sin((pi-.05)*(j/54-.5))
            rx,ry,y = self.section(z)
            ring = ellipse((0,y,z),(rx,ry),90)
            rows.append([V((p.x,p.y+self.sculpt(p.x,z)*clamp((y-p.y)*30),z)) for p in ring])
        def warm(p,i,j):
            blush = .68*gauss(abs(p.x),p.z,.113,1.166,.054,.028)
            blush += .9*gauss(p.x,p.z,0,1.18,.033,.025)
            blush += .49*gauss(abs(p.x),p.z,.085,1.231,.061,.057)
            blush += .30*gauss(p.x,p.z,0,1.123,.047,.022)
            blush *= clamp(-p.y*12)
            return (1.-.061*blush,1.-.69*blush,1.-.62*blush)
        skin.skin(rows,self.skin,tint=warm)
        for sign in (-1,1):
            s = float(sign)
            skin.oval((.212*s,-.008,1.192),(.045,.038,.061),self.skin,16,9,(.27,s*.09,0))
            skin.oval((.224*s,-.037,1.194),(.025,.011,.036),self.rose,12,7,(.14,s*.14,0))
            skin.sweep([(.216*s,-.048,1.169),(.232*s,-.051,1.174),(.241*s,-.047,1.201),
                        (.231*s,-.048,1.221),(.216*s,-.047,1.208),(.224*s,-.052,1.195)],
                       [.004,.006,.006,.005,.005,.002],self.skin,6)
            if self.role=="Florist":
                skin.oval((.223*s,-.04,1.151),(.009,.009,.018),GOLD)
        detail=Part("Portrait - freckles and expression","Head")
        for a,b,k in [(1.,1.,0.),(-1.,.9,.002)]:
            for x,z,r in [(.082,1.17,.0034),(.098,1.159,.0028),(.114,1.169,.0035),(.130,1.158,.0026)]:
                pos=self.point(x*a,z+k,.0009)
                detail.oval(pos,(r*b,.0018,r*b),self.rose,8,4)
            detail.sweep([self.point(x*a,z,.0016) for x,z in [(.010,1.167),(.014,1.167),(.019,1.17),(.021,1.174)]],
                         [.0003,.0012,.0014,.0003],"Skin_Dimple_DA8D73",5,1,Y)
        smile = [(-.043,1.137),(-.03,1.128),(-.011,1.124),(.01,1.124),(.029,1.13),(.046,1.141)]
        detail.sweep([self.point(x,z,.0022) for x,z in smile],
                     [.001,.0028,.0034,.0034,.0028,.001],LIP,6,3,Z)
        detail.sweep([self.point(x,z,.0018) for x,z in [(-.019,1.118),(0,1.115),(.02,1.12)]],
                     [.001,.0037,.001],"Skin_Lip_F3997D",6,3,Z)
        detail.sweep([self.point(.038,1.138,.001),self.point(.045,1.141,.002),self.point(.049,1.141,.001)],
                     [.001,.0019,.0008],self.rose,6,2,Z)

    def portrait(self):
        eye=Part("Eyes - enamel, iris and catchlight","Blink")
        lid=Part("Eyes - lashes and brows","Head")
        for s in (-1,1):
            x0 = .087*s
            z0 = 1.222
            def ridge(x):
                return z0+.003*(x-x0)*s/.045
            def surface(x,z,gap=0):
                q = ((x-x0)/.047)**2+((z-z0)/.038)**2
                return self.point(x,z,gap+.0035+.015*clamp(1-q))
            # Soft almond sclera, following the facial slope on both sides.
            rows=[]
            for j in range(13):
                v=j/6-1
                row=[]
                for i in range(25):
                    u=(i-12)/12*.997
                    x=x0+.047*u
                    z=ridge(x)+(.041 if v>=0 else .033)*v*sqrt(max(0.,1-u*u))**1.3
                    row.append(surface(x,z))
                rows.append(row)
            eye.skin(rows,"Eye_Pearl_FFF3DA",closed=False,cap=False)
            def lens(rx,rz,offset,shader,ox=0.,oz=0.):
                circles=[]
                for band in range(5):
                    w=.017+band*.245
                    loop=[]
                    for i in range(24):
                        a=tau*i/24.
                        x=x0-.003*s+ox+rx*w*cos(a)
                        z=z0+.003+oz+rz*w*sin(a)
                        loop.append(surface(x,z,offset))
                    circles.append(loop)
                eye.skin(circles[::-1],shader,cap=False)
            lens(.034,.036,.0016,INK)
            lens(.029,.031,.003,self.iris)
            lens(.020,.024,.0045,"Eye_Pupil_151728",0,.003)
            eye.oval(surface(x0-.010,z0+.017,.006),(.0094,.0057,.0108),"Eye_Light_FFFFFF",11,5)
            eye.oval(surface(x0+.012,z0-.009,.006),(.0034,.0028,.0036),"Eye_Spark_FFE9B3",8,4)
            eye.sweep([surface(x0+.023*sin(j*.17),z0-.024*cos(j*.17),.0044) for j in range(-4,5)],
                      [.0006,.0015,.0018,.002,.0023,.002,.0018,.0015,.0006],
                      "Eye_Fleck_EAB872",5,1,Y)
            for up in [-1,1]:
                line=[]
                for j in range(15):
                    t=-.999+j/7*.999
                    x=x0+s*.047*t
                    z=ridge(x)+(.040 if up>0 else -.033)*sqrt(max(0.,1-t*t))**1.3
                    line.append(surface(x,z,.0023))
                thickness=[.001+.0036*sin(pi*j/14)**.43 for j in range(15)]
                if up<0:
                    thickness=[r*.39 for r in thickness]
                else:
                    line[-1]=surface(x0+.046*s,z0+.008,.002)
                    line.append(surface(x0+.052*s,z0+.011,.002))
                    thickness.append(.0003)
                eye.sweep(line,thickness,INK if up>0 else "Skin_Waterline_7C3E34",7,1,Z)
            if self.role=="Florist":
                for j in range(2):
                    p=surface(x0+.042*s,z0+.019,.001)
                    eye.sweep([p,p+V((s*.012,-.002,.005+j*.005)),p+V((s*.017,-.004,.009+j*.007))],
                              [.003,.002,.0002],INK,5)
            lift=.004 if s<0 else 0
            brow=[(.046,1.279),(.067,1.291+lift),(.095,1.296+lift),(.122,1.291),(.141,1.281)]
            lid.sweep([self.point(x*s,z,.003) for x,z in brow],[.001,.006,.0075,.005,.0006],self.shade,9,3,Z)

    def haircut(self):
        group=Part("Hair - undercut and swept locks","Head")
        def brim(p):
            # Leave the porcelain portrait open from the front.
            x,y,z=p
            return (x,max(y,-.125+.65*max(0.,1.39-z)),z)
        group.oval((0,.041,1.31),(.229,.192,.197),self.shade,30,15,warp=brim)
        for side in (-1,1):
            for j in range(3):
                x=side*(.181+j*.009)
                z=1.367-j*.013
                group.sweep([(x*.67,-.128,1.401),(x*.97,-.119,z),
                             (x*1.08,-.096,1.288-j*.013),(x*1.07,-.072,1.243-j*.017),
                             (x*1.01,-.087,1.23-j*.013)],
                            [.023,.031,.032,.019,.001],self.hair if j==1 else self.shade,10,3,Y)
        rear=Part("Hair - nape curls","Head")
        for j in range(17):
            u=pi*(j+.21)/16.8+.033*sin(5*j)
            def p(a,r,z):
                return V((cos(a)*r,.012+sin(a)*r*.94,z))
            dz=.02*sin(j*2.3)-.022*sin(u)
            curls=.219*sin(j*1.12)
            path=[p(u+.12,.184,1.36),p(u,.209,1.285+dz*.25),
                  p(u-.074,.207,1.228+dz),p(u-.17+curls,.202,1.177+dz),
                  p(u-.26+curls*.89,.176,1.154+dz),p(u-.34+curls,.165,1.17+dz)]
            inner=V((cos(u),sin(u),0))
            tangent=V((-sin(u),cos(u),0))
            rear.sweep(path,[(.02,.041),(.037,.044),(.038,.034),(.024,.035),(.018,.015),(.0006,.0006)],
                       self.shade if j%4==1 else self.hair,10,3,inner)
            for offset in [-.012,.009]:
                rear.sweep([v+inner*w+tangent*offset for v,w in zip(path[1:],[.032,.034,.021,.013,.001])],
                           [.0004,.0029,.003,.0018,.0003],self.glint if offset<0 else self.shade,5,2,inner)
            if j%3==0:
                path2=[p(u-.16,.212,1.316),p(u-.26,.22,1.254),p(u-.094,.244,1.216+dz),
                       p(u+.05,.231,1.204+dz),p(u+.117,.215,1.215+dz)]
                rear.sweep(path2,[.009,.023,.017,.012,.001],self.hair,9,3,inner)
        for j,x1 in enumerate([-.177,-.134,-.079,-.026,.03,.126,.184]):
            w=.7+.3*sin(j*2.1)**2
            cover=-.06 if j>=5 else .086
            x0=x1+cover
            z1=1.318+.023*sin(j*1.82)-.022*float(j in (0,6))
            x0=min(x0,.155)
            path = [(x0,-.105,1.412),(x0-.011,-.173+x0*x0*1.6,1.373),
                    (x1+.35*cover,self.y(x1+.35*cover,1.346)-.018,1.346),
                    (x1-.09*cover,self.y(x1-.09*cover,z1)-.011,z1+.008),
                    (x1-.31*cover,self.y(x1-.31*cover,z1)-.001,z1)]
            group.sweep(path,[(.022,.024),(.054*w,.027),(.047*w,.023),(.023*w,.016),(.0003,.0003)],
                        self.hair if j not in (1,5) else self.shade,12,3,X)
            for offset in [.013,-.012]:
                group.sweep([V(v)-Y*o+X*offset*t for v,o,t in zip(path[1:],[.025,.025,.016,.002],[1.,1.,.55,0])],
                            [.0005,.0028,.0025,.0003],self.glint if offset<0 else self.shade,5,3,X)
        if self.role=="Florist":
            for side in [-1,1]:
                for j in range(9):
                    a=j*2.65
                    z=1.207-.041*j
                    x=side*(.191+.018*sin(a))
                    rear.oval((x,.081+.137*j/8,z),(.058-j*.002,.057,.048),
                              self.hair if j%2 else self.shade,12,6,(0,.36*side,.44*side))
                rear.oval((.215*side,.232,.856),(.047,.042,.021),"Fabric_Ribbon_CE4D41",14,6)
                rear.sweep([(.206*side,.221,.857),(.224*side,.225,.8),(.241*side,.241,.766)],
                           [.037,.031,.003],self.shade,9)

    def beard(self):
        k=Part("Keeper - beard and reading glasses","Head")
        for s in [-1,1]:
            for i in range(4):
                z=1.159-.009*i
                k.sweep([(0,-.213,z),(.038*s,-.211,z+.008),(.075*s,-.197,z),(.112*s,-.178,z+.014)],
                        [.013,.017,.013,.001],self.hair if i%2 else self.glint,8,3,Z)
            c=V((.091*s,-.236,1.22))
            k.rim(ellipse(c,(.067,.060),30,X,Z),.0045,GOLD,7)
            k.sweep([c+X*.067*s,(s*.181,-.173,1.228),(s*.222,-.062,1.237),(s*.219,.012,1.239)],
                    .0034,GOLD,6,2,Z)
        k.sweep([(-.029,-.235,1.217),(0,-.245,1.225),(.029,-.235,1.217)],.0042,GOLD)
        for i in range(-7,8):
            x=.019*i
            dz=.05*(x/.13)**2
            k.sweep([(x,-.124,1.123+dz),(x*.95,-.166,1.078+dz),
                     (x*.87,-.168,1.03+dz),(x*.67,-.155,.987+dz+.012*cos(i*5))],
                    [.018,.024,.02,.001],self.hair if i%3 else self.glint,9,3,X)
