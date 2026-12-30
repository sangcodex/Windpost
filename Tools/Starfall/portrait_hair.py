"""Cut-to-length locks, crown, braided tiara, temple clips and ear drops."""
from __future__ import annotations

from math import cos, pi, sin, tau

from portrait_mesh import FRONT, Z, Surface, Vec, clamp, color, mix, shader, smooth, spline

_PALETTE = {
    "Evelyn": ("40506C","BECFDF","FFFFFF","183656","5CDCD8"),
    "Kael": ("211622","522F2B","9D613E","361E22","F09845"),
    "Lyssia": ("251732","463060","A368AE","281D51","8184FF")
}


class Hair:
    def __init__(self, face):
        self.face = face
        self.m,self.l = face.m,face.l
        self.premium = face.premium
        self.dark, self.mid, self.hi, self.tip, self.gem = [color(c) for c in _PALETTE[face.hero]]
        self.metal = color("F9C471" if self.m or self.l or self.premium else "C3E8FA")
        if self.premium:
            self.gem = color("FF662D" if self.m else "B51B45")
        self.roots = Surface("Hairline",shader("Hairline",rough=.57))
        self.locks = Surface("Locks",shader("Keratin",rough=.55))
        self.trim = Surface("Jewellery",shader("Silver",rough=.29,metal=.68))
        self.stones = Surface("Inlay",shader("Enamel",rough=.26,metal=.22,glow=.32))
        self.index = 0

    def cap(self):
        rows = []
        for j in range(13):
            row = []
            t = j/12
            for i in range(36):
                a = tau*i/36
                edge = 68+53*smooth((cos(a)+.6)/.9)+75*smooth((cos(a)-.33)/.58)
                if not self.m:
                    edge -= 9*cos(a*8)*max(0,cos(a))**6
                if self.m:
                    edge += 12*cos(a)-12*max(0,cos(a))**10
                if self.l:
                    edge -= 7 + 14*max(0,cos(a))**30
                z = edge+(264-edge)*sin(t*pi*.499)
                w,f,b = self.face.section(z)
                x = w*sin(a)
                if cos(a)>0:
                    y = self.face.point(x,z).y
                else:
                    y = (b-f)*.5-(b+f)*.5*cos(a)
                extra = (-2+14*smooth(t*6))*cos(t*1.48)
                p = (x+extra*sin(a),y-extra*cos(a),z+12*t)
                row.append(self.roots.put(p,mix(self.dark,self.mid,.18+.24*t+.06*cos(a*8+t))))
            rows.append(row)
        self.roots.patch(rows,True)
        self.roots.tris.append(rows[-1])

    def lock(self, path, widths, pole=FRONT, thick=.44, steps=2, n=10, twist=0, pale=.0):
        self.index += 1
        pts = spline(path,steps)
        rows = []
        tone = mix(self.dark,self.mid,clamp(.84+.12*sin(self.index*3.6)+pale))
        for j,p in enumerate(pts):
            t = j/(len(pts)-1)
            direction = (pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
            k = min(j//steps,len(path)-2)
            w = widths[k]+(widths[k+1]-widths[k])*(j/steps-k)
            if not j:
                u = direction.cross(pole)
            v = direction.cross(u)
            if v.length < .01:
                v = direction.orthogonal()
            v.normalize()
            u = v.cross(direction)
            row = []
            for i in range(n):
                a = tau*i/n+twist*t
                f = .98+.066*cos(a*4+2*t)
                offset = w*(u*cos(a)+v*(thick*f*sin(a)))
                da = abs(cos(a))
                strand = .53*cos(5*a+.7*t)*sin(a)**2+.35*sin(3*a+1.3*t)
                sheen = .31+.52*max(0,1-((t-.38)/.18)**2)
                tint = mix(tone,self.hi,clamp((strand+.41)*sheen+pale))
                tint = mix(tint,self.dark,.67*da**4+.26*(1-smooth(t*3)))
                if p.z<11:
                    depth = smooth((11-p.z)/(324 if p.y>55 else 165))
                    tint = mix(tint,self.tip,depth)
                row.append(self.locks.put(p+offset,tint))
            rows.append(row)
        self.locks.patch(rows,True,True)
        # A narrow raised ridge follows individual indexed edges, with a lighter
        # centre vein and a root-to-tip taper. No disconnected guide curves.
        if n >= 8:
            for sign in (-1,1) if self.m or path[0][1]<-55 else (1,):
                i = round(n*(.25 if sign>0 else .75))+(self.index%3-1)
                vein = []
                for j,row in enumerate(rows):
                    t = j/(len(rows)-1)
                    c = self.locks.verts[row[i%n]]
                    root = c-pts[j]
                    h = .027+.116*sin(pi*t)
                    if root.length<.001:
                        continue
                    offset = root.normalized()*min(.84,root.length*.147)
                    strand = self.locks.tint[row[i%n]]
                    bright = mix(strand,self.hi,(.43 if not self.m else .28)*sin(pi*t)**.65)
                    vein.append([
                        self.locks.put(c.lerp(self.locks.verts[row[(i-1)%n]],h)+offset*.21,strand),
                        self.locks.put(c+offset,bright),
                        self.locks.put(c.lerp(self.locks.verts[row[(i+1)%n]],h)+offset*.21,strand)])
                self.locks.patch(vein)

    def cascade(self):
        # Locks fan behind the shoulder mantle and ease into a shared two-joint falloff.
        for i in range(-4,5):
            t = i/4
            s = -.8 if self.l else .7
            z = (-317 if self.l else -284)+41*sin(2.25*i)+115*t*t
            y = 12*cos(1.6*i)
            tail = 37*sin(i*2.72)+21*s
            self.lock([(t*36,-18,248),(t*80,65,217),(t*109,113-49*t*t,143),
                       (t*108,133-43*t*t,85),(t*121,168-21*t*t,29),
                       (t*125+10*s,207+y,-39),(t*136+21*s,216+y,-107),
                       (t*132,231+y,z*.69),(t*142+tail*.65,228+y,z*.88),
                       (t*117+tail,257+y,z)],
                      [8,34,38,33,34,34,32,28,18,.5],pole=Z,thick=.56,twist=t*.5)
        for i in range(-3,4):
            t = i/3
            s = -1 if self.l else 1
            d = 22*sin(i*2.57)
            end = (-304 if self.l else -262)+39*cos(i*2.38)+43*t*t
            self.lock([(t*53,9,262),(t*95,87,226),(t*107,135-44*t*t,146),
                       (t*110-9,158-29*t*t,90),(t*114+d,192-21*t*t,31),
                       (t*114+d+14*s,238,-50),(t*127-14*s,258,-115),(t*141-d-17*s,258,end*.81),
                       (t*121-d*2+24*s,275,end)],
                      [9,18,20,22,19,21,15,10,.4],pole=Z,thick=.46,n=8,twist=.75*t,pale=.09)
        for side in (-1,1):
            self.lock([(side*65,-7,232),(side*98,4,175),(side*108,17,101),
                       (side*111,55,58),(side*125,114,17),(side*156,188,-27),
                       (side*154,202,-89),(side*123,199,-164)],
                      [9,24,27,25,22,17,10,.6],pole=Vec((1,0,0)),thick=.56,twist=.6)
            self.lock([(side*89,-42,195),(side*111,-23,137),(side*116,8,99),
                       (side*126,56,64),(side*156,116,22),(side*162,191,-49)],
                      [6,14,16,12,10,.4],pole=Vec((1,0,0)),thick=.48,n=8,pale=.12)

    def crown(self):
        for i in range(-4,5):
            t = i/4
            x = t*(108 if self.m else 101)
            d = 57*t*t
            y = 38*t*t
            u = 9*sin(2.8*i)
            if self.l:
                x += 5*(1-t*t)
            p = [(x*.62,-101+y,193),(x*.72,-71+y,257-d),
                 (x*.84,-22+y,275-d),(x*.97,34-y*.3,261-d),
                 (x,89-y,215-d),(x,112-y,154-d*.65)]
            if self.m:
                p += [(x*.80-5,98-y*.62,119-d*.59+u),(x*.68-15,78-y*.54,55+u+22*t*t)]
            else:
                p += [(x+u,153-y,87+u)]
            self.lock(p,[8,22,24,24,25,22,18,.3] if self.m else [8,22,24,24,25,23,.4],
                      Z,.57,n=8,twist=t*.55)
        for s in (-1,1):
            self.lock([(s*57,-57,214),(s*84,-72,205),(s*98,-63,173),
                       (s*98,-61,132),(s*93,-58,93 if self.m else 77)],
                      [16,24,23,14,.65],pole=Vec((1,0,0)),thick=.58)
            self.lock([(s*60,-85,201),(s*93,-66,193),(s*103,-41,165),
                       (s*99,-12,140),(s*101,12,112)],
                      [13,23,24,18,.4],pole=Vec((1,0,0)),thick=.56)

    def curtain(self):
        # A high part on the right breaks the silver side sweep over the near eye.
        self.lock([(-37,-74,225),(-19,-109,232),(17,-129,217),(48,-135,181),
                   (71,-118,155),(88,-93,122),(83,-85,89)],
                  [14,24,26,26,18,13,.4],thick=.53,twist=.26)
        self.lock([(-21,-117,217),(4,-134,202),(25,-141,172),(54,-131,153),
                   (66,-119,138)], [5,10,13,8,.4],thick=.43,pale=.15)
        self.lock([(-44,-87,208),(-57,-127,185),(-71,-114,153),(-72,-109,128),
                   (-82,-97,89),(-75,-82,64)], [14,20,19,14,10,.4],thick=.53,twist=.3)
        self.lock([(-42,-115,199),(-46,-135,178),(-63,-130,158),(-66,-113,134)],
                  [3,10,6,.4],pale=.1)
        self.lock([(-32,-88,228),(-56,-113,232),(-78,-99,202),(-92,-84,163),
                   (-91,-65,122),(-87,-74,84),(-94,-89,52),(-89,-102,19),
                   (-71,-104,-21)],
                  [12,23,26,22,18,14,12,8,.4],thick=.58,twist=-.64)
        self.lock([(-55,-114,228),(-79,-119,202),(-98,-101,172),(-103,-81,141),
                   (-95,-67,126)], [3,10,11,6,.4],thick=.58,pale=.17)
        self.lock([(-22,-83,253),(12,-106,250),(57,-103,227),(83,-101,189),
                   (94,-84,148),(94,-78,111),(90,-76,68),(103,-97,27),(95,-109,-9)],
                  [11,24,25,27,21,18,17,12,.45],thick=.46,twist=.51)
        self.lock([(29,-111,239),(73,-117,213),(94,-99,179),(98,-82,140),(104,-74,101),
                   (110,-77,77)], [6,13,12,8,6,.4],thick=.42,pale=.11)
        self.lock([(-13,-109,207),(-4,-131,190),(-7,-132,170),(-18,-128,155)],
                  [3,6,3,.15],n=7,pale=.14)

    def knight(self):
        # Back-combed copper-brown crest, off-centre cowlick and tapered nape.
        for s in (-1,1):
            for j in range(4):
                self.lock([(s*72,-81,189+9*j),(s*93,-82,175+12*j),(s*108,-45,154+14*j),
                           (s*(108-j),-2,142+13*j),(s*111,42,104+14*j),(s*(86+4*j),72,76+18*j)],
                          [9,18,17,16,14,.7],pole=Vec((1,0,0)),thick=.54,n=8,twist=s*.38)
            self.lock([(s*94,-16,171),(s*103,18,121),(s*104,35,81),(s*84,39,40)],
                      [12,18,19,.4],pole=Vec((1,0,0)),n=8)
        for j in range(-3,4):
            t = j/3
            x = 78*t
            z = 284-49*t*t+8*cos(j*3.23)
            self.lock([(x,-108+42*t*t,181+9*abs(t)+4*cos(9*t)),(x+3,-126+44*t*t,220-20*t*t),
                       (x+14,-114+38*t*t,z-26),(x+21,-75+28*t*t,z),(x+11,-16,z-4),
                       (x-6,43,z-14),(x-26,79,z-30)],
                      [3,20,26,24,17,12,.35],pole=FRONT,thick=.59,twist=.48)
        self.lock([(16,-108,212),(48,-129,219),(70,-126,188),(75,-106,157),(65,-112,132)],
                  [9,20,17,9,.38],thick=.57)
        self.lock([(63,-83,235),(42,-132,222),(21,-131,195),(14,-129,166)],
                  [15,17,9,.45],pale=.08)
        self.lock([(-39,-100,220),(-53,-128,214),(-72,-117,198),(-87,-88,154)],
                  [14,19,13,.5],thick=.52)
        self.lock([(-37,-105,228),(-36,-135,197),(-47,-131,175)],
                  [6,7,.4],n=8)
        self.lock([(-73,-91,215),(-62,-123,234),(-41,-117,268),(0,-77,282),(28,8,282)],
                  [11,17,16,12,.3],thick=.68,n=9)
        self.lock([(-12,-114,202),(5,-144,242),(52,-105,269),(85,-59,264),(110,-31,246)],
                  [10,17,19,13,.2],pole=FRONT,twist=-.87,pale=.1)

    def seer(self):
        for s in (-1,1):
            self.lock([(s*6,-86,241),(s*27,-126,225),(s*55,-127,195),(s*73,-119,162),
                       (s*85,-103,132),(s*81,-104,98),(s*77,-95,69)],
                      [17,24,23,19,15,10,.46],thick=.55,twist=.27*s)
            self.lock([(s*7,-105,229),(s*32,-139,206),(s*57,-138,176),(s*77,-120,155)],
                      [6,10,9,.43],pale=.1)
            self.lock([(s*5,-55,256),(s*43,-91,247),(s*77,-98,211),(s*92,-84,167),
                       (s*94,-72,114),(s*90,-82,52),(s*102,-93,11),(s*80,-78,-32)],
                      [14,22,24,20,21,16,17,.5],thick=.59,twist=.34*s)
            self.lock([(s*75,-94,190),(s*99,-82,160),(s*108,-69,112),(s*103,-68,75),
                       (s*111,-74,45)], [9,11,10,7,.4],n=8,pale=.2)
            self.lock([(s*48,9,218),(s*91,33,211),(s*119,48,178),(s*139,79,126),
                       (s*154,126,102),(s*182,142,71),(s*173,167,28),(s*127,182,-46)],
                      [15,25,28,31,26,19,14,.5],pole=Z,thick=.79,twist=s*.71)
        self.lock([(6,-120,215),(-16,-136,203),(-26,-137,179),(-42,-134,162)],
                  [6,8,5,.4],pale=.1)

    def jewel(self,p,r):
        self.trim.bead(p,(r,r*.56,r*1.51),self.metal,n=6,rings=4)
        self.stones.bead(Vec(p)+FRONT*(r*.4),(r*.73,r*.58,r*1.16),self.gem,n=6,rings=4)

    def temple(self):
        for side in (-1,1):
            for j in range(3 if not self.m else 2):
                self.lock([(side*57,-60,246-j*10),(side*85,-49,230-j*12),
                           (side*(100+j*6),-21,218-j*17),(side*(104+j*6),9,191-j*15),
                           (side*(112+j*4),58,148-j*9),(side*98,102,126-j*8)],
                          [4,16,25,22,17,.2],pole=Vec((1,0,0)),thick=.52,twist=side*.6,n=7)
            if not self.m:
                self.lock([(side*80,-79,162),(side*105,-59,151),(side*118,-29,140),
                           (side*121,14,123),(side*145,69,95),(side*122,119,52)],
                          [5,15,16,11,10,.25],pole=Vec((1,0,0)),thick=.53,n=7,pale=.13)
                self.lock([(side*96,-64,147),(side*98,-55,84),(side*84,-65,51),
                           (side*80,-97,19),(side*90,-123,-7)],
                          [6,7,6,4,.13],pole=FRONT,thick=.48,n=6,pale=.16,steps=3)
            else:
                self.lock([(side*78,-67,197),(side*98,-72,168),(side*104,-66,141),
                           (side*97,-51,125),(side*97,-40,95)],
                          [9,15,11,9,.13],pole=Vec((1,0,0)),thick=.64,n=7)
                self.lock([(side*87,-46,166),(side*105,-45,143),(side*101,-41,117),
                           (side*94,-41,90),(side*88,-39,76)],
                          [6,12,13,7,.43],pole=Vec((1,0,0)),thick=.5,n=7)
        if self.m:
            for i in range(-3,4):
                t=i/3
                u=sin(i*3.77)
                self.lock([(t*50+11,4,254),(t*58+19,59-17*t*t,246-7*u),
                           (t*88+17,101-32*t*t,218-27*t*t-11*u),
                           (t*95+6,124-42*t*t,175-19*t*t+14*u),
                           (t*89-17,116-53*t*t,135-34*t*t+17*u),
                           (t*74-32,98-42*t*t,100-33*t*t+12*u),
                           (t*63-38,77-25*t*t,69+26*u)],
                          [4,15,19,22,14,9,.23],pole=Z,thick=.49,twist=.64,n=9,pale=.05)
            for q in range(4):
                t = q/3
                self.lock([(-53+21*q,22,259-11*t),(-30+21*q,66,249-14*t),
                           (-42+26*q,108,217-32*t),(-70+26*q,115,183-48*t),
                           (-84+21*q,103,159-58*t)], [4,9,15,13,.15],pole=Z,thick=.47,n=7)
            for s in (-1,1):
                for q in range(3):
                    self.lock([(s*33,74,185+18*q),(s*(43+19*q),100-9*q,135+14*q),
                               (s*(40+25*q),96-11*q,97+9*q),
                               (s*(24+25*q),85-8*q,75+4*q),
                               (s*(15+25*q),69-8*q,48+22*sin(q*5+s))],
                              [5,16,15,9,.2],thick=.61,n=7)
            for k in range(3):
                self.lock([(-33+k*27,-116,193+7*k),(-35+k*31,-135,222+7*k),
                           (-15+k*30,-136,250+3*k),(10+k*33,-103,278),
                           (39+k*31,-55,280-9*k)],[3,7,10,6,.2],thick=.53,n=7,steps=3)
            self.lock([(-41,-108,213),(-22,-128,199),(-14,-139,180),(-28,-134,156)],
                      [9,12,8,.33],thick=.47,n=7)
            self.lock([(53,-108,220),(72,-126,206),(85,-116,182),(78,-112,158)],
                      [5,8,7,.2],n=7,steps=3,pale=.15)
        elif self.l:
            self.lock([(-27,-86,225),(-14,-123,210),(-7,-129,189),(2,-132,178)],
                      [3,13,9,.3],thick=.54,n=7)
            self.lock([(24,-97,218),(16,-122,204),(6,-132,192),(-13,-134,180)],
                      [4,13,10,.2],thick=.55,n=7)
        else:
            self.lock([(-53,-89,221),(-36,-123,214),(-18,-132,201),(-9,-136,178),
                       (-15,-134,153)], [7,14,12,7,.24],thick=.6,n=7)
            self.lock([(-19,-105,225),(-24,-124,207),(-45,-132,185),(-62,-122,151)],
                      [5,13,11,.4],thick=.56,n=7)
            self.lock([(-37,-124,211),(-58,-137,194),(-65,-138,173),(-69,-123,145),
                       (-63,-113,119)], [4,5,4,2.3,.2],thick=.52,n=6,pale=.18)
            self.lock([(-23,-119,217),(14,-137,197),(36,-142,174),(68,-126,157),
                       (79,-111,135)], [4,6,5,3,.12],thick=.39,n=6,pale=.15)

    def clasp(self):
        if self.m:
            return
        for side in (-1,1):
            if self.l:
                self.trim.sweep([(side*114,-33,181),(side*136,25,182),(side*125,89,171),
                                 (side*96,135,168),(side*47,163,140),(0,169,117)],
                                [1.1,1.7,1.9,2.1,2.7,1.8],self.metal,n=6,pole=Z,steps=3)
                self.trim.sweep([(side*130,43,159),(side*107,127,136),
                                 (side*58,165,105),(0,185,78)],
                                [1.4,1.45,1.38,1.1],self.metal,n=5,pole=Z,steps=3)
                self.jewel_on_back((side*57,165,105),5.4)
                continue
            arc = spline([(side*90,-29,165),(side*107,19,157),(side*113,69,149),
                          (side*91,119,132),(side*46,152,118),(0,165,108)],4)
            for strand in range(3):
                track = []
                for j,p in enumerate(arc):
                    a = j*1.03+tau*strand/3
                    track.append(p+Z*(9*sin(a))+Vec((side*.5,.84,0))*(8*cos(a)))
                self.lock(track,[4]+[8.5]*(len(track)-2)+[2],pole=Z,thick=.91,
                          n=6,steps=1,pale=.08*strand)
            self.trim.sweep([(side*91,124,134),(side*72,143,114),
                             (side*36,172,94),(0,180,80)],
                            [1.2,1.5,1.38,1.1],self.metal,n=5,pole=Z,steps=3)
        if self.l:
            self.jewel_on_back((0,171,115),11.3)
            self.jewel_on_back((0,188,76),7)
            return
        for j in range(6):
            a = tau*j/6
            p = Vec((0,180,107))
            d = Vec((cos(a),.51,sin(a)))
            self.trim.sweep([p,p+d*13,p+d*(23 if j%3 else 34)],
                            [1.6,5,.3],self.metal,pole=FRONT,n=6)
        self.jewel_on_back((0,193,107),10)
        self.jewel_on_back((0,203,77),5)

    def jewel_on_back(self,p,r):
        self.trim.bead(p,(r,r*.56,r*1.51),self.metal,n=6,rings=4)
        self.stones.bead(Vec(p)-FRONT*(r*.4),(r*.73,r*.58,r*1.16),self.gem,n=6,rings=4)

    def ornaments(self):
        if self.m:
            self.trim.sweep([(-103-6*cos(i*.43),-12-8*sin(i*.43),85-12*sin(i*.43))
                             for i in range(15)],1.53,self.metal)
            return
        for s in (-1,1):
            p = (s*96,-26,85)
            self.trim.bead(p,(3.3,3.3,3.3),self.metal)
            self.trim.sweep([p,(s*103,-32,78),(s*110,-35,49)],1.05,self.metal,pole=FRONT)
            self.jewel((s*110,-35,46),6.4)
            if self.l:
                self.trim.sweep([(0,-130,168),(s*26,-133,177),(s*51,-144,199),
                                 (s*86,-123,204),(s*107,-81,218)],
                                [2.1,1.7,1.4,2.6,.3],self.metal,steps=3)
                self.trim.sweep([(s*80,-113,194),(s*107,-104,204),(s*122,-85,226),(s*131,-54,254)],
                                [4,8,6,.38],self.metal,steps=3,aspect=.48)
                self.jewel((s*86,-121,202),7.8)
        if self.l:
            self.jewel((0,-131,167),8.6)
        else:
            sign = -1
            p = Vec((sign*79,-129,184))
            if self.premium:
                for i in range(7):
                    a = tau*i/7
                    self.stones.bead(p+Vec((10*cos(a),-5,10*sin(a))),(7,6,7),mix(self.gem,color("3C0922"),.47),7,4)
                self.jewel(p+FRONT*9,7.6)
            else:
                for i in range(3):
                    self.trim.sweep([p,p+Vec((-9,-4,6)),p+Vec((-21-i*3,5,11+i*10)),
                                     p+Vec((-40+i*8,16,17+i*12))],
                                    [3,5,4,.45],self.metal,aspect=.42,steps=2)
                self.jewel(p+FRONT*5,8.6)

    def finish(self):
        self.cap()
        if not self.m:
            self.cascade()
        self.crown()
        if self.m:
            self.knight()
        elif self.l:
            self.seer()
        else:
            self.curtain()
        self.temple()
        self.ornaments()
        self.clasp()
        self.roots.finish()
        self.locks.finish(hair=True)
        self.trim.finish(hair=True)
        self.stones.finish(hair=True)
        self.face.section.cache_clear()
