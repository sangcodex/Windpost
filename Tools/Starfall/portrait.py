"""Three adult portraits with independent jaw profiles and animated eyelid rims."""
from __future__ import annotations

from bisect import bisect_right
from functools import lru_cache
from math import cos, exp, sin, sqrt, tau

from portrait_mesh import FRONT, Z, Surface, Vec, clamp, color, mix, shader, smooth

# Chin to dome: height, half-width, anterior depth, occipital extent.
_EVE = [
    (0,4,101,-94),(3,16,111,-75),(9,29,115,-45),(18,43,116,-14),
    (29,55,113,14),(42,66,112,44),(58,74,111,64),(76,82,112,77),
    (96,90,115,89),(116,93,118,95),(137,92,121,98),(154,93,122,97),
    (176,96,120,94),(194,95,117,89),(216,90,108,80),
    (238,76,91,65),(255,50,64,42),(262,26,39,16),(264,4,16,-8)]
_KAEL = [
    (0,7,105,-95),(3,23,116,-69),(10,39,122,-26),(20,55,123,7),
    (29,68,120,33),(42,78,117,50),(56,81,116,65),(74,86,117,78),
    (94,93,119,87),(114,99,121,94),(133,100,124,96),(151,101,125,97),
    (173,103,121,94),(194,102,116,89),(218,93,106,76),
    (239,80,88,60),(255,54,59,39),(262,28,36,17),(264,5,15,-7)]
_LYS = [
    (0,3,103,-95),(3,14,110,-75),(9,26,114,-44),(18,39,114,-11),
    (29,53,112,16),(41,64,111,43),(56,72,110,66),(74,80,112,78),
    (98,91,116,89),(114,94,118,95),(132,92,120,98),(155,92,122,96),
    (175,95,121,94),(196,93,116,88),(218,87,106,79),
    (240,71,87,62),(255,45,59,38),(262,23,36,16),(264,4,16,-8)]

def bump(x,z,cx,cz,rx,rz):
    return exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)


class Face:
    def __init__(self,hero,premium):
        self.hero, self.premium = hero,premium
        self.m = hero == "Kael"
        self.l = hero == "Lyssia"
        self.sections, tone, iris, light, brow, lip = {
            "Evelyn": (_EVE,"F4BD9D","38698B","8DE6F1","685457","BE5258"),
            "Kael": (_KAEL,"C88863","82572C","F1BA62","392127","893F37"),
            "Lyssia": (_LYS,"F4C5AF","B46824","FFE57C","4B2C49","9F354D")
        }[hero]
        self.tone, self.iris, self.light = color(tone), color(iris), color(light)
        self.brow, self.lip = color(brow),color(lip)
        self.skin = Surface("Malar and mandible",shader("Skin"))
        self.features = Surface("Lids and brows",shader("Pigment",rough=.57))
        self.lips = Surface("Vermilion",shader("Satin",rough=.43))
        self.corneas = Surface("Corneas",shader("Cornea",rough=.31))
        self.sparks = Surface("Reflections",shader("Catchlight",rough=.32,glow=.55))
        self.heights = [r[0] for r in self.sections]

    @lru_cache(24000)
    def section(self,z):
        i = max(0,min(len(self.sections)-2,bisect_right(self.heights,z)-1))
        a,b,c,d = [self.sections[max(0,min(j,len(self.sections)-1))] for j in (i-1,i,i+1,i+2)]
        h = c[0]-b[0]
        t = clamp((z-b[0])/h)
        out = []
        for k in (1,2,3):
            s = (c[k]-a[k])/(c[0]-a[0])
            e = (d[k]-b[k])/(d[0]-b[0])
            out.append(b[k]+(c[k]-b[k])*smooth(t)+h*t*(1-t)*((1-t)*s-t*e))
        return out

    def relief(self,x,z):
        x = abs(x)
        m,l = self.m,self.l
        # Lateral nasal cartilage, alar wings and the recessed subnasale.
        d = (17 if m else 13)*bump(x,z,0,105,14 if m else 11,36)
        d += (23 if m else 19)*bump(x,z,0,77 if m else 80,13 if m else 10,12)
        d += 10*bump(x,z,13 if m else 11,74 if m else 77,8,6.8)
        d -= 3*bump(x,z,10,70 if m else 73,4,3)
        d += 4*bump(x,z,0,70 if m else 74,4,7)
        d += (6 if m else 4)*bump(x,z,28,143 if m else 139,41,13)
        d -= (8 if m else 6)*bump(x,z,37,119,28,15)
        d += (7 if l else 6)*bump(x,z,56,102 if l else 94,28,19)
        d -= (4 if m else 2)*bump(x,z,54,60,21,22)
        d += 6*bump(x,z,0,48,38,18)
        d += 1.6*bump(x,z,4,60,3,9)
        d -= 2.4*bump(x,z,0,31,22,5)
        return d

    def point(self,x,z,off=0):
        w,front,back = self.section(z)
        f = sqrt(max(0,1-(x/w)**2))
        r = f*(1+.33*(1-f*f))
        return Vec((x,(back-front)*.5-(front+back)*.5*r-self.relief(x,z)*smooth(f*2)-off,z))

    def sculpt(self):
        mesh = self.skin
        rows = []
        for z in (0,1,3,6,10,15,20,25,29,33,37,41,45,49,53,57,61,65,68,70,72,74,76,78,
                  80,82,85,89,94,99,103,107,111,115,119,123,127,131,135,139,143,148,153,
                  160,168,178,188,198,208,217,226,235,242,248,253,257,260,262,264):
            w,front,back = self.section(z)
            row = []
            for i in range(-30,30):
                # Preserve extra edge loops on the nasal bridge and cupid's bow.
                a = tau*i/60-.64*sin(tau*i/60)
                x = w*sin(a)
                p = self.point(x,z) if cos(a)>0 else Vec((x,(back-front)*.5-(front+back)*.5*cos(a),z))
                h = abs(x)
                base = self.tone
                if cos(a)>0:
                    blush = bump(h,z,50,94,25,16)*(.16 if self.m else .34)
                    blush += .24*bump(h,z,0,79,17,10)
                    base = mix(base,color("F05F61"),blush)
                    shadow = .45*bump(h,z,39,125,30,13)+.23*bump(h,z,21,70,17,14)
                    base = mix(base,color("A03741" if not self.l else "772444"),shadow)
                    edge = .19*bump(h,z,9,71 if self.m else 74,9,4)
                    edge += .19*bump(h,z,0,32,25,5)
                    base = mix(base,color("3A1B24"),edge)
                    if self.m:
                        edge = 36+.005*h*h+.00000131*h**4
                        beard = smooth((edge-z)/24+.48)*.67+.31*bump(h,z,15,54,20,6)
                        beard += .53*smooth((h-84)/14)*smooth((158-z)/44)
                        base = mix(base,color("271E27"),clamp(beard))
                    elif self.l:
                        base = mix(base,color("A54353"),.18*bump(h,z,64,83,23,10))
                if self.m and cos(a)<=0:
                    base = mix(base,color("271E27"),.55*smooth((h-74)/16)*smooth((158-z)/49))
                base = mix(base,color("753842"),.34*smooth((33-z)/19)*smooth((p.y+115)/45))
                poses = {}
                jaw = smooth((47-z)/28)*smooth((65-h)/34)
                if jaw:
                    for key,amount in [("Open",9),("Speech",5),("Surprise",5),("Hurt",2)]:
                        poses[key] = p + Vec((0,2,-amount))*jaw
                row.append(mesh.put(p,base,poses))
            rows.append(row)
        mesh.patch(rows,True,True)
        for s in (-1,1):
            x,z = (10,71) if self.m else (8.5,74)
            self.features.sweep([self.point(s*(x+a),z+b,.98) for a,b in ((-4,-.8),(-2,.4),(0,1),(2,1),(4,-.4))],
                                [.1,1.1,1.35,1.,.12],color("773931"),steps=2)
            self.ear(s)

    def ear(self,s):
        x = 95 if self.m else 89
        self.skin.bead((s*x,-9,98),(14,14,24),mix(self.tone,color("DA6462"),.12),14,8)
        self.skin.bead((s*(x+5),-17,101),(8,6,15),mix(self.tone,color("912725"),.5),10,6)
        self.skin.sweep([(s*(x+a),b,c) for a,b,c in
                         ((-3,-24,104),(1,-23,116),(11,-19,123),(17,-16,117),(15,-17,104),(9,-19,90),(4,-19,81))],
                        [1,3,4,4.6,4,3,1],self.tone,steps=2,pole=FRONT)
        self.skin.sweep([(s*(x+a),-23,b) for a,b in ((1,87),(6,96),(3,104),(10,113))],
                        [1,2.6,2,1],self.tone,steps=2,pole=FRONT)

    def eye(self,s):
        m,l = self.m,self.l
        z0 = 121 if m else 119 if l else 117
        x0 = 39.5 if m else 38
        width = 19.8 if m else 22.4 if l else 21.6
        height = 6.25 if m else 8.3 if l else 9.45
        tilt = 2.1 if m else 4.1 if l else 2.6
        def mid(u):
            return z0 + tilt*u - .75*u*u
        def eyept(u,b,off=0):
            x = s*(x0+u*width)
            return self.point(x,mid(u)+height*b,1.1+off+4.9*max(0,1-u*u-.64*b*b))
        def morph(p,t=0):
            u = (p.x*s-x0)/width
            v = mid(u)-p.z
            d = Vec((0,.88,v-1.3-2.6*(1-u*u)))
            return {"BlinkL" if s>0 else "BlinkR":p+d*.986, "Focus":p+d*.18,
                    "Anger":p+d*.21+Z*1.7*u,"Hurt":p+d*.66-Z*2.3*u,
                    "Smile":p+d*.14+Z*2.4,"Surprise":p-d*.22}
        def rim(u,up):
            a = max(0,1-u*u)**.87
            return a*(1-u*.04) if up else -a*(.69 if m else .77)
        rows = []
        for j in range(9):
            row = []
            for i in range(25):
                u = .997*(i/12-1)
                b = rim(u,False)+(rim(u,True)-rim(u,False))*j/8
                c = mix(color("FFF7E9"),color("A0696E"),.55*abs(u)**3+.55*(j/8)**6)
                p = eyept(u,b)
                row.append(self.corneas.put(p,c,morph(p)))
            rows.append(row)
        self.corneas.patch(rows,flip=s<0)
        ink = color("261922" if not l else "1D1228")
        # The iris is a rounded lens on the cornea. The top disappears behind the upper lid.
        rx = 7.5 if m else 9.1 if l else 9.9
        def lens(dx,dz,depth):
            u = (dx-1.35)/width
            v = (dz+1.65)/height
            low,high = rim(u,False),rim(u,True)
            if v > high*.82:
                v = high*.82+min(.174*high,.17*(v-high*.82))
            if v < low*.82:
                v = low*.82+max(.174*low,.21*(v-low*.82))
            return eyept(u,v,depth)
        rows = []
        for scale in (.995,.85,.76,.48,.407,.025):
            row = []
            for i in range(28):
                a = tau*i/28
                p = lens(rx*scale*sin(a),-rx*scale*cos(a),.48+.32*(1-scale))
                col = mix(self.iris,self.light,clamp(.32+.47*cos(a)+.13*sin(i*5)))
                col = mix(col,color("181423"),.63*smooth((-cos(a)+.2)/1.1))
                if scale > .97 or scale<.43:
                    col = color("151421")
                row.append(self.corneas.put(p,col,morph(p)))
            rows.append(row)
        self.corneas.patch(rows,True,False,flip=s<0)
        for x,z,r in ((-s*.34,.29,.219),(s*.43,-.42,.111)):
            self.sparks.bead(lens(x*rx,z*rx,1.55),(rx*r,.72,rx*r),color("FFFCEE"),9,4,morph)
        for top in (True,False):
            lid = []
            thick = []
            for i in range(21):
                u = i/10-1
                lid.append(eyept(u,rim(u,top),.97))
                thick.append((.22+clamp(1-u*u)**.56*(1+u*.67))*(1.1 if m else 1.64) if top else .23+.52*(1+u)/2)
            if top and not m:
                lid += [eyept(1.09,.15,1.8),eyept(1.24 if l else 1.18,.47,1)]
                thick += [1.1,.07]
            def lined(p,t):
                poses = morph(p,t)
                edge = (p.x*s-x0)/width
                blink = "BlinkL" if s>0 else "BlinkR"
                dz = p.z-mid(edge)-height*rim(edge,top)
                poses[blink] += Vec((0,-1.68,.82*dz))
                return poses
            self.features.sweep(lid,thick,ink if top else color("713A3A"),deform=lined)
            bevel = []
            for k in range(3):
                row = []
                for i in range(21):
                    u = i/10-1
                    q = rim(u,top)
                    lidpos = eyept(u,q,.57)
                    span = (.35+k*.38)*(.12+abs(q))
                    p = self.point(lidpos.x,lidpos.z+(6.1 if top else -4.8)*span,
                                   .42+(.91 if k==1 else 0)*abs(q))
                    p = lidpos if k==0 else p
                    shade = .35 if top else .22
                    tint = mix(self.tone,color("6F353B"),(1-k/2)*shade)
                    poses = morph(p)
                    for key in poses:
                        poses[key] = p.lerp(poses[key],1-k*.5)
                    row.append(self.features.put(p,tint,poses))
                bevel.append(row)
            self.features.patch(bevel,flip=(s<0)==top)
            if top and not m:
                for i in (16,18,19):
                    p = lid[i]
                    self.features.sweep([p,p+Vec((3*s,-2,2)),p+Vec((6*s,-2,5))],[1.2,.85,.06],ink,deform=lined)
        crease = [self.point(s*(x0+u*width),mid(u)+rim(u,True)*height+5.6,1.1) for u in (i/8 for i in range(-6,9))]
        self.features.sweep(crease,[.09+.49*sin(tau*i/28) for i in range(15)],
                            color("9E5C53" if not m else "8C5745"),n=5)
        baseline = 133 if m else 137 if l else 136
        brow = [(14,-2),(20,0),(34,4),(49,9 if l else 7),(57,7 if l else 6),(66,3),(72,1)]
        def emote(p,t):
            k = 1-t
            return {name:p+Z*(a*k+b*t) for name,a,b in (
                ("Focus",-4,2),("Anger",-8,4),("Smile",2,1),("Surprise",14,5),("Hurt",7,-6),("Frown",4,-3))}
        self.features.sweep([self.point(s*x,baseline+z,.95) for x,z in brow],
                            [.3,3.7,4.9,4.3,3.8,2.3,.2] if m else [.15,2.2,2.8,2,1.8,1.2,.1],
                            self.brow,steps=3,aspect=.71,deform=emote)

    def mouth(self):
        m,l = self.m,self.l
        width = 29 if m else 26 if l else 25
        rows = []
        for j in range(8):
            row = []
            for i in range(29):
                u = i/14-1
                v = abs(u)
                shape = (1-u*u)*.96+.04
                crease = 44+(.7 if m else 2 if l else 2.8)*v*v+.68*cos(5*u)
                cup = 1.65*exp(-((v-.29)/.16)**2)
                top = (4.6 if m else 5.7)+cup-.6*exp(-(u/.15)**2)
                dz = (-6.2 if m else -7,-4,-1.1,-.82,.81,1.1,top*.68,top)[j]
                depth = (.35,3,3.6,3.3,3.3,4.1,3.5,.38)[j]
                p = self.point(width*u,crease+shape*dz,.74+depth*shape)
                lower = 1 if j<4 else -.18
                poses = {}
                for k,open_mm,smile,purse in (
                    ("Smile",1.7,6,-3),("Frown",0,-5,0),("Focus",-.65,-1,1),("Anger",1.1,-4,0),
                    ("Surprise",5.2,-1,5.2),("Open",9,0,0),("Speech",4.2,1,3.8),("Hurt",2.3,-3.5,1.2)):
                    poses[k] = p+Vec((-purse*u,-purse*.26,smile*v**1.7-open_mm*lower*shape))
                bright = mix(self.lip,color("F7A38E"),.46 if not m else .32)
                ink = mix(self.lip,color("3C1223"),.42)
                c = (mix(self.tone,self.lip,.36),bright,self.lip,color("481F2D"),color("481F2D"),ink,self.lip,
                     mix(self.tone,self.lip,.55))[j]
                row.append(self.lips.put(p,c,poses))
            rows.append(row)
        self.lips.patch(rows)

    def marks(self):
        if self.m:
            # A healed cut across the outer brow with a shallow ivory ridge.
            for x,col,w in ((0,"964B3D",1.7),(1.1,"F1AC7E",.52)):
                for points in (((-62,169),(-58,153),(-58,144),(-55,136)),
                               ((-50,107),(-47,99),(-44,93),(-42,84))):
                    self.features.sweep([self.point(a+x,b,1.2) for a,b in points],
                                        [.12,w,w*.8,.1],color(col),steps=3,pole=FRONT)
            for s in (-1,1):
                for j in range(48):
                    x = 12+67*(j*.381966%1)
                    z = 9+.0062*x*x+.00000062*x**4+(4+3*sin(j*4))+5*cos(j*5)
                    if x >= self.section(z)[0]-1:
                        continue
                    self.features.sweep([self.point(s*x,z,.51),self.point(s*(x-1.1),z-2.6,.42)],
                                        [.33,.061],color("663731"),n=4,pole=FRONT)
        elif self.l:
            self.features.bead(self.point(53,101,.94),(1.75,.64,1.61),color("622337"),8,4)
        else:
            for i in range(13):
                x = (46+(13*cos(i*3.7)))*(-1 if i%2 else 1)
                z = 94+5*sin(i*8)
                self.features.bead(self.point(x,z,.81),(.84,.35,.64),color("C77E65"),6,3)

    def finish(self):
        self.sculpt()
        self.eye(1)
        self.eye(-1)
        self.mouth()
        self.marks()
        for part in (self.skin,self.features,self.lips,self.corneas,self.sparks):
            part.finish()
        self.section.cache_clear()


def build(hero: str, premium: bool):
    """Create one portrait at the shared skeleton's head attachment."""
    from portrait_hair import Hair
    sculpt = Face(hero,premium)
    sculpt.finish()
    Hair(sculpt).finish()
