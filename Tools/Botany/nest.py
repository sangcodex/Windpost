"""Woven branch cup with fitted liner, willow twigs, and three speckled eggs."""
from math import cos, pi, sin, tau
from random import Random

from flora_mesh import GOLDEN, UP, X, Y, Plant, curve, frame, radial, shades, unit

WILLOW = shades("Bark", "634028 7a4c30 8d5732 8d6946 68472e 77452c 965c30 a17549")
HAY = shades("Wood", "b6884d a78048 caa06b c09758 d8b67c 936334 83532c")
MOSS = shades("Moss", "758235 788948 898338 6b8240 6f6728")
SHELL = shades("Matte", "c5e6de b6dedc afdad7")
SPECK = shades("Matte", "877254 998771 726349 af936e 9c7254 755138")


def egg(batch, center, axis, index):
    rng = Random(670 + 43 * index)
    axis = unit(axis)
    x,y = frame(axis)

    def on_shell(u, v, offset=0.):
        z = sin(v)
        width = .0379 * (1.-.141*z)
        radial_axis = x*cos(u) + y*sin(u)
        return center + axis*(.055*z + offset*z) + radial_axis*((width+offset)*cos(v))

    n = 20
    verts = [center - axis * .055]
    sides = 12
    for j in range(1,sides):
        for i in range(n):
            verts.append(on_shell(tau*i/n, pi*(j/sides-.5)))
    verts.append(center + axis * .055)
    faces = []
    for i in range(n):
        a = i+1
        b = (i+1)%n+1
        faces.extend([(0,b,a),(a+(sides-2)*n,b+(sides-2)*n,len(verts)-1)])
        for j in range(sides-2):
            v,w = a+j*n,b+j*n
            faces.append((v,w,w+n,v+n))
    batch.add(verts, faces, SHELL[index])
    for j in range(39):
        u = rng.uniform(0,tau)
        v = rng.uniform(-1.134,1.04)
        radius = rng.uniform(.017,.065)
        ring = []
        for i in range(6):
            angle = tau*i/6.
            r = radius*rng.uniform(.821,1.38)
            ring.append(on_shell(u+cos(angle)*r/max(.43,cos(v)),v+.74*sin(angle)*r,.00019))
        batch.add(ring,[(0,1,2,3,4,5)],rng.choice(SPECK))


def basket(nest):
    rng = nest.rng
    inner = []
    count = 19
    for j in range(5):
        t = j/4.
        r = .032 + .136*t
        for i in range(count):
            a = tau*i/count
            inner.append(radial(a)*r + UP*(.026 + .114*t**1.91))
    quads = []
    for j in range(4):
        for k in range(count):
            i,w = j*count+k, j*count+(k+1)%count
            quads.append((i,i+count,w+count,w))
    quads.append(tuple(range(count)))
    nest.wood.add(inner, quads, HAY[-1])

    def rim(u,t):
        radius = .075 + .111*(1.-(1.-t)**2)
        r = radius * (1 + .067*sin(u*3.0+t)-.047*cos(u*.97)) + .004*sin(6.0*u + t*14.0)
        h = .012 + .136*t + .0072*sin(4*u+t*.98) + .002 * cos(2.64*u)
        return radial(u)*r + UP*h

    for j in range(17):
        t = j/16.
        angle = rng.uniform(0,tau)
        steps = 25
        w = rng.uniform(.0044,.0091)
        path = []
        for k in range(steps+1):
            a = angle + k/steps*tau*1.035
            p = rim(a,t) + UP*.006*sin(k*.95+j) + radial(a)*(.008*cos(k*1.967+j)+.003)
            path.append(p)
        nest.wood.tube(path,[w*.59,w,w*.94,w*.54],rng.choice(WILLOW+HAY[:2]),5,.094,.76)
    for j in range(43):
        theta = j*GOLDEN
        turn = rng.uniform(.62,1.52)
        lo = rng.uniform(.01,.49)
        hi = rng.uniform(.66,1.)
        reach = rng.uniform(.072,.251)
        base = rim(theta,lo)
        points = []
        for i in range(7):
            f = i/6.
            angle = theta + turn*f
            m = rim(angle,lo+(hi-lo)*f) + radial(angle)*(.014*sin(6.2*f+j)+.007)
            points.append(m)
        points[-1] += radial(theta+turn)*reach*.203 + UP*reach*.16
        nest.wood.tube(points,[.005,.0043,.0028,.0012],rng.choice(WILLOW),4,.187,.39)
        if j%3==0:
            fork = [points[4], points[5]-UP*.006, points[6]-UP*.018-X*.02]
            nest.wood.tube(fork,[.003,.002,.0013],rng.choice(WILLOW),4)
    for j in range(33):
        a = rng.random()*tau
        x = radial(a)
        y = UP.cross(x)
        h = rng.uniform(.053,.137)
        p = x*h+UP*(.029+.086*(h/.16)**1.98)
        path = [p-y*.043+UP*.006,p,p+y*.043+UP*.007]
        nest.detail.tube(path,[.0016,.0021,.00084],rng.choice(HAY),4)
    for j in range(11):
        angle = rng.uniform(0,tau)
        base = rim(angle,rng.uniform(.09,.7))
        d = radial(angle)
        s = UP.cross(d)
        for i in range(4):
            start = base + s*rng.uniform(-.011,.011)
            end = start + d*rng.uniform(.013,.032)+UP*rng.uniform(-.023,.012)
            nest.green.leaf(start,end,s*.009,rng.choice(MOSS),.008,-.002,1)


def nest(variation=0, lod=0):
    tree = Plant(4408)
    tree.wood.name = "Basket and twigs"
    tree.green.name = "Wood sorrel"
    tree.detail.name = "Soft straw"
    tree.flowers.name = "Three eggs"
    basket(tree)
    for i in range(3):
        aim = radial(i*tau/3+.23)
        p = aim*.054 + UP*(.088 + i*.002)
        egg(tree.flowers,p,UP*.94+aim*.62+UP.cross(aim)*.19,i)
    for batch in (tree.wood,tree.green,tree.flowers,tree.detail):
        batch.verts = [v*.861+UP*.005 for v in batch.verts]
    return tree
