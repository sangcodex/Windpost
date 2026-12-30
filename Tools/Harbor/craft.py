"""A clinker-built launch hull and a rowboat with articulated ash oars."""
from math import sqrt, sin, cos, tau, pi

import details
import geo
from geo import UP, V, X, Y, beam, bezier, block, box, face, frame, pick, pipe, ring, rod, sweep, turned
from palette import BRASS, BRONZE, CEDAR, DARK_GOLD, ENAMEL, ESPRESSO, GRAIN, HONEY, IRON, OAK, OXIDE, PINE, SIGN
from nautical import HEMP, RED, SALT, SAND, TWINE, clamp, cleat, coil, disk, lantern, rivet, wrap


def strake(rows, color, reverse=False, lining=None):
    """Smooth along the grain while keeping a crisp, light-catching lap edge."""
    n = len(rows[0])
    for i in range(n):
        j = (i + 1) % n
        base = geo.buf.points(p for ring_ in rows for p in (ring_[i], ring_[j]))
        for k in range(len(rows)-1):
            a = base+2*k
            ids = (a,a+1,a+3,a+2)
            geo.buf.face(ids[::-1] if reverse else ids,lining if i==1 and lining else color,True)
    face(rows[0] if reverse else rows[0][::-1],color)
    face(rows[-1][::-1] if reverse else rows[-1],color)


class Clinker:
    def __init__(self, packet):
        self.large = packet
        self.length = 5.28 if packet else 3.53
        self.half = self.length*.5
        self.radius = .939 if packet else .715
        self.n = 10 if packet else 8
        self.height = .616 if packet else .445
        self.draft = .462 if packet else .301
        self.boards = (['Paint_273b44', 'Paint_26464b', 'Paint_284654', 'Paint_814330', 'Paint_973f2b',
                        'Paint_be573b', 'Paint_e5d1a2', 'Paint_22747a', 'Paint_296770', 'Paint_27566a'] if packet else
                       ['Wood_4b3225', 'Wood_593c2a', 'Wood_75492d', 'Wood_925635',
                        'Paint_355968','Paint_366b76','Paint_498087','Paint_f4d69e'])
        self.stations = [i/18.-1. for i in range(37)]

    def width(self, t, u=1.):
        beam = 1.-.908*t*t-.082*t**4 if t<0. else sqrt(1. - .837*t*t)
        return self.radius * beam * (.037 + .963 * sin(u*pi*.5)**.872)

    def free(self, t):
        return self.height + (.322 if self.large else .21)*max(0,-t)**3 + .116*max(0,t)**2

    def bottom(self,t):
        return -self.draft + self.draft*(.78*t*t + .62*max(-t,0)**5)

    def pt(self, s, t, u, offset=0.):
        x = s*(self.width(t,u) + offset)
        z = self.bottom(t) + (self.free(t)-self.bottom(t))*(.059+.941*u**1.22)
        return V((x, t*self.half, z))

    def make(self):
        self.shell()
        self.trim()
        self.frames()
        if self.large:
            self.floor(.394,.17,-.916,.973)
        else:
            self.floor(.009,.122,-.86,.941)
        self.stern()
        self.bow()

    def shell(self):
        with block("Clinker planking"):
            for side in (-1,1):
                for i,color in enumerate(self.boards):
                    rows = []
                    lo = i/self.n
                    hi = (i+1)/self.n
                    for t in self.stations:
                        a = self.pt(side,t,lo)
                        b = self.pt(side,t,hi)
                        out = side*X
                        scale = min(1., max(.14, self.width(t)*12.))
                        inner = min(.034, self.width(t,lo)*.76)
                        rows.append([
                            a + out*.027*scale-UP*.006,
                            a - out*inner-UP*.005,
                            b - out*inner,
                            b + out*.008*scale,
                            b.lerp(a,.09) + out*.013*scale,
                            a.lerp(b,.098) + out*.032*scale])
                    strake(rows,color,side<0,pick(HONEY+GRAIN))
        with block("Lapped seams and roves"):
            for side in (-1,1):
                for i in range(1,self.n):
                    u = i/self.n
                    p = [self.pt(side,t,u,.026)-UP*.006 for t in self.stations]
                    pipe(p,.0048,ESPRESSO,4,caps=False)
                    if i < 3:
                        continue
                    for q in range(2,35,4):
                        t = self.stations[q]
                        point = self.pt(side,t,u+.028,.035)
                        rivet(point,X*side,.009,BRONZE)
        with block("Keel shoe"):
            points = [V((.0,t*self.half,self.bottom(t)+.021)) for t in self.stations]
            pipe(points,.052,CEDAR,8)
            pipe([p-UP*.037 for p in points],.018,IRON,6)

    def trim(self):
        with block("Mahogany gunwale"):
            for s in (-1,1):
                rows = []
                for t in self.stations:
                    q = self.pt(s,t,1)
                    dr = X*s
                    span = min(.070, self.width(t)*.87)
                    rows.append([q+dr*.055-UP*.027, q-dr*span-UP*.027, q-dr*span+UP*.029,
                                 q+dr*.037+UP*.029, q+dr*.055+UP*.016])
                strake(rows, pick([OAK,CEDAR]), s<0)
                p = [self.pt(s,t,1,.048)+UP*.009 for t in self.stations]
                pipe(p,.014,DARK_GOLD,7)
                for u,offset,r,color in ((.805,.027,.019,ESPRESSO),(.822,.033,.011,BRASS),(.679,.026,.008,SIGN)):
                    pipe([self.pt(s,t,u,offset) for t in self.stations],r,color,6)
                for t in self.stations[2:-1:3]:
                    rivet(self.pt(s,t,1,.0)+UP*.032,UP,.011,DARK_GOLD)
        with block("Brass guard strips"):
            for s in (-1,1):
                for t0,t1 in [(-.987,-.834),(.896,.998)]:
                    pts = [self.pt(s,t0+(t1-t0)*j/8,1,.046) for j in range(9)]
                    pipe(pts,.026,BRASS,6)
                    for p in pts[1:-1:3]:
                        rivet(p+X*s*.026,X*s,.012,BRONZE)

    def frames(self):
        with block("Bent oak ribs"):
            for j in range(14):
                t = -.839 + j*.132
                for s in (-1,1):
                    spine = [self.pt(s,t,k/13,-.041) for k in range(14)]
                    pipe(spine,.029 if self.large else .023,pick(GRAIN),7)
                    for k in (8,11):
                        rivet(spine[k] - X*s*.026,-X*s,.012,BRONZE)
        with block("Inner sheer clamp"):
            for s in (-1,1):
                for v in [.833,.954]:
                    pipe([self.pt(s,t,v,-.058) for t in self.stations[2:]],.024,CEDAR,7)

    def floor(self, z, width, first, last):
        limit = self.radius * (.899 if self.large else .744)
        n = int(limit/width*2)//2
        with block("Laid deck"):
            for j in range(-n,n+1):
                x = j*width
                rows = []
                for i in range(49):
                    t = first+(last-first)*i/48.
                    q = (z - .046 - self.bottom(t)) / (self.free(t) - self.bottom(t))
                    u = clamp((q - .059) / .941)**(1./1.22)
                    span = self.width(t,u) - .047
                    a = max(x - .5*width + .00175,-span)
                    b = min(x + .5*width - .00175,span)
                    if b-a < .014:
                        continue
                    y = self.half*t
                    rows.append([(b,y,z-.042),(a,y,z-.042),(a,y,z-.006),
                                 (a+.005,y,z),(b-.005,y,z),(b,y,z-.006)])
                if len(rows) > 1:
                    strake(rows, pick(HONEY))
        with block("Hatch fasteners"):
            for s in (-1, 1):
                for t in self.stations[9:30:4]:
                    x = .37 if self.large else .23
                    rivet((s*x,t*self.half,z+.001),UP,.011,BRONZE)

    def stern(self):
        y = self.half
        with block("Transom"):
            for j in range(self.n):
                u = j/self.n
                v = (j+1)/self.n
                a,b,c,d = self.pt(-1,1,u),self.pt(1,1,u),self.pt(1,1,v),self.pt(-1,1,v)
                geo.prism([a,b,c,d], -Y*.052, self.boards[j])
            rod(self.pt(-1,1,1)-X*.043,self.pt(1,1,1)+X*.043,.041,OAK,9)
            for s in (-1,1):
                pipe([self.pt(s,1,j/self.n)+Y*.002 for j in range(self.n+1)],.039, OAK,7)
        with block("Stern bench",.012):
            y0,y1 = .822,.988
            a = self.width(y0)-.049
            b = self.width(y1)-.047
            h = self.free(.89) - .041
            geo.prism([(-a,y0*y,h),(a,y0*y,h),(b,y1*y,h),(-b,y1*y,h)], -UP*.044,PINE)
        cleat((0.,y*.9,h+.001),0,.62)

    def bow(self):
        y = -self.half
        high = self.free(-1.)
        low = self.bottom(-1.)
        with block("Stem and foredeck"):
            pipe([(0,y+.24,low-.253),(0,y-.015,low-.023),(0,y-.047,high-.219),(0,y-.059,high+.049)],
                 [.067,.063,.047,.032],OAK,9)
            pipe([(0,y-.061,low-.06),(0,y-.092,low+.054),(0,y-.099,high-.056),(0,y-.079,high+.054)],
                 .015,DARK_GOLD,7)
            for z in (high-.119, high-.29):
                rivet((0,y-.116,z),-Y,.018,BRASS)
            ring((0,y-.117,high-.22),.052,.012,IRON,X,12,6)
            t0 = -.742 if self.large else -.701
            deck_start = self.half*t0
            for j in range(5):
                a = -1 + (1+t0)*j/5.
                b = -1 + (1+t0)*(j+.982)/5.
                p = [self.pt(-1,a,1),self.pt(1,a,1),self.pt(1,b,1),self.pt(-1,b,1)]
                geo.prism([v+UP*.005 for v in p],-UP*.059,pick(HONEY))
            rod((-self.width(t0),deck_start,self.free(t0)),(self.width(t0),deck_start,self.free(t0)),.033,CEDAR,9)


def lifering(p, axis, radius=.262):
    """Striped canvas-wrapped buoy with a perimeter grab line."""
    a,b,n = frame(axis)
    p = V(p)
    with block("Cork life preserver"):
        ring(p,radius,.236*radius,ENAMEL,n,36,9)
        for j in range(4):
            arcs = []
            for k in range(5):
                angle = j*tau/4 + (k-2)*.079
                arcs.append(p+(a*cos(angle)+b*sin(angle))*radius)
            pipe(arcs,.251*radius,SALT,9)
            t = j*tau/4
            d = a*cos(t)+b*sin(t)
            ring(p + d * radius*1.25,.039,.009,HEMP,n,8,4)
        pts = []
        for j in range(48):
            t = tau*j/48.
            scale = 1.305 + .1*abs(sin(2*t))
            pts.append(p+(a*cos(t)+b*sin(t))*radius*scale)
        pipe(pts,.0085,TWINE,5,closed=True)


def oar(hull, side):
    p = hull.pt(side,.04,1,.0) + UP*.132
    axis = V((side*.905,-.219,-.369)).normalized()
    across = V((.219*side,.905,0.)).normalized()
    normal = axis.cross(across)
    with block("Oarlocks"):
        disk(p-UP*.078,UP,.038,.128,OXIDE)
        disk(p-UP*.094,UP,.066,.027,BRASS)
        ring(p,.062,.011,BRASS,axis,18,7)
        for i in (-1,1):
            rod(p+across*i*.052-UP*.019,p-UP*.078,.011,BRONZE)
    with geo.pivot('OarL' if side>0 else 'OarR',p):
        with block("Ash sweep"):
            turned(p,[(-.674,.023),(-.659,.029),(-.56,.026),(-.548,.034),(-.148,.042),(.118,.039),
                      (.853,.028),(1.089,.019)],PINE,12,axis)
            turned(p,[(-.113,.042),(-.096,.048),(.092,.046),(.121,.041)],'Leather_623f2d',11,axis)
            for h in [-.057,.068]:
                disk(p+axis*h,axis,.046,.015,DARK_GOLD)
            wrap(p-axis*.437,axis,.036,3,.071,.009,HEMP)
        with block("Carved paddle"):
            rings = []
            for t,r,h in [(.884,.031,.024),(.982,.068,.023),(1.14,.098,.019),(1.374,.093,.014),
                          (1.451,.072,.012),(1.464,.061,.01)]:
                c = p+axis*t
                rings.append([c + across*(cos(i*tau/10.)*r) + normal*(sin(i*tau/10.)*h) for i in range(10)])
            for k in range(len(rings)-1):
                sweep(rings[k:k+2],(PINE, SAND, SALT, RED, BRASS)[k],caps=False)
            face(rings[-1],BRASS)
            face(rings[0][::-1],OAK)
            pipe([p+axis*.887+normal*.024,p+axis*1.076+normal*.019,p+axis*1.233+normal*.016],
                 [.018,.012,.003],OAK,6)


def skiff():
    hull = Clinker(False)
    hull.make()
    with block("Teak thwarts",.009,2):
        for y in (-.69,.7):
            for k in range(3):
                u = y+(k-1)*.113
                w = hull.width(u/hull.half,.931)-.047
                box((0,u,.356),(w*2.,.108,.048),pick(HONEY))
            for s in (-1,1):
                beam((s*.237,y,.022),(s*.47,y,.332),.053,CEDAR,.069)
    with block("Knee plates"):
        for s in (-1,1):
            for y in (-.69,.7):
                for j in [-1,0,1]:
                    rivet((s*.514,y+.108*j,.381),UP,.013,BRONZE)
    geo.locator('Seat',(0,.7,.38))
    for s in (-1,1):
        oar(hull,s)
    p = hull.pt(1,-.815,1)
    pos = V((0,p.y,p.z+.176))
    lantern(pos,.623)
    geo.locator('Lens',pos)
    with block("Painter and docking eye"):
        coil((0,-.926,.018),.151,3.2,TWINE,.016,1.32,.27,.024)
        p = V((0,-hull.half-.105,.442))
        pipe(bezier(p,(-.05,-1.89,.241),(-.149,-1.485,.814),(-.065,-1.265,.412),11),.014,TWINE,6)
        pipe(bezier((-.065,-1.265,.412),(-.02,-1.16,.147),(-.05,-.992,.033),(.107,-.928,.035),9),.014,TWINE,6)
    details.parcel(.07,1.207,.022,.441,.27,.295,-.13)
    cleat((0,-1.328,.553),0,.67)
    for s in [-1,1]:
        lifering((s*.708,.881,.427),X*s,.143)
