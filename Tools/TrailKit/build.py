"""Windpost travel furnishings, caravan and cave apparatus. Z up, -Y forward."""
import sys
from pathlib import Path
from math import exp, atan2
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(HERE),str(HERE.parent/'Rooms'),str(HERE.parent/'Architecture')]
from geo import *
from furnishings import *

COPPER='Metal_a96640'
RAIN='Fabric_286072'
HONEYCOMB='Fabric_e9a34b'
PETROL='Paint_254758'
BONE='Wood_e6b668'
RIM='Metal_272d31'
GEM='Glass_51d1ca'
CLOTH='Fabric_d2463d'
CORD='Fabric_eabe81'
LEAF='Paint_4d7866'
GREEN='Fabric_277773'
PURPLE='Fabric_704562'
TRIM_GOLD='Fabric_efb547'

def dial(position,scale=1,face_color=PETROL):
    with place(position,scale=scale):
        turned((0,-.02,0),[(0,.28),(.016,.298),(.04,.296),(.058,.265),(.062,.213)],BRASS,36,FRONT)
        rod((0,-.061,0),(0,-.083,0),.262,face_color,32)
        for r in [.196,.235]:
            ring((0,-.085,0),r,.006,GOLD,FRONT,31,5)
        for j in range(24):
            with place(rot=(0,j*tau/24,0)):
                beam((0,-.091,.216),(0,-.091,.253 if j%3==0 else .237),.009,GOLD)
                if j%3==0:
                    outline([(-.038,.057),(0,.168 if j%6 else .207),(.038,.057),(0,.013)],-.104,.019,GILT)
        ring((0,-.115,0),.055,.011,BRONZE,FRONT)
        ball((0,-.122,0),.052,GEM,12,6)

def bedroom():
    round_table(0)
    shelves(-2.45,0)
    shelves(2.45,1)
    desk(-2.62,.25)
    with place((3.118,.175,0)):
        with block("Cherrywood berth and bolted mortises",.009,2):
            for h in [-1,1]:
                for s in [-1,1]:
                    box((s*.524,h*.979,.389 if h==1 else .291),(.083,.099,.779 if h==1 else .58),BARK)
                box((0,h*.999,.311),(1.086,.094,.217),CEDAR)
                box((h*.518,0,.251),(.062,1.942,.18),OAK)
                box((h*.518,0,.325),(.068,1.944,.031),GILT)
            for j in range(12):
                box((0,(j-5.5)*.15,.299),(1.026,.14,.045),pick(WALNUT))
            outline([(-.5,.283),(-.5,.801),(-.355,.811),(-.15,.941),(.15,.941),(.355,.811),(.5,.801),(.5,.283)],.991,.114,SEA)
        with block("Fluted ends and hand cut star"):
            for s in [-1,1]:
                lathe_post((s*.524,.991,.671),.41,.064,OAK)
                ball((s*.524,.991,1.1),.067,BRASS,14,7)
                ball((s*.524,-.985,.624),.056,BRASS,11,6)
                pipe([(.519*s,.981,.81),(.335*s,.981,.828),(.134*s,.981,.945),(0,.981,.95)],.032,OAK,9)
                scroll(.138*s,.928,.743,.341,.059,s,BRASS,.009)
            dial((0,.941,.797),.459)
        with block("Feather bed and pillowcases"):
            cushion((0,0,.416),1.082,1.917,.205,ECRU,TRIM_GOLD)
            for s in [-1,1]:
                with place((s*.225,.71,.567),(.113,0,.057*s)):
                    cushion((0,0,0),.486,.391,.203,'Fabric_fff2d8',RAIN)
                    for j in [-1,1]:
                        pipe([(.17*j,-.14,.079),(.172*j,0,.097),(.17*j,.14,.08)],.006,SEA,5)
        with block("Patchwork quilt - scalloped rim and channel stitching"):
            def cloth(u,v):
                x=u*.628
                y=-.306+v*.749
                folds=.014*sin(12*x-3*y)+.008*sin(8*x+9*y)+.005*cos(20*y)
                y+=.017*sin(8*x)+.009*cos(9*x+2*v)
                drop=.196*abs(u)**11+.128*max(0,-v)**14
                return V((x,y,.552+folds-drop+.022*exp(-((y-.24)/.13)**2)))
            palette=[GREEN,INDIGO,RAIN,'Fabric_285b63','Fabric_287466']
            for i in range(28):
                for j in range(36):
                    u=i/14-1;v=j/18-1
                    tint=pick(palette[:1]) if j>=33 else palette[((i//4)*2+(j//4)*3)%5]
                    if i in [1,26] or j in [1,30]: tint=TRIM_GOLD
                    if j in [31,32]:tint=CLOTH
                    face([cloth(u,v),cloth(u+1/14,v),cloth(u+1/14,v+1/18),cloth(u,v+1/18)],tint,True)
            for j in range(4,30,4):
                for i in range(4,26,4):
                    u=i/14-1;v=j/18-1
                    tint=ECRU if i%8==0 else TRIM_GOLD
                    path=[cloth(u+du,v+dv)+UP*.007 for du,dv in [(-.07,0),(0,.081),(.07,0),(0,-.081)]]
                    pipe(path,.004,tint,4,True)
                    ball(cloth(u,v)+UP*.008,.009,TRIM_GOLD,6,4)
            for j in (0,29,31,35):
                pipe([cloth(i/14-1,j/18-1)+UP*.005 for i in range(29)],.006,ECRU,5)
            for i in range(25):
                p=cloth((i-12)/12,-1)
                rod(p,p+V((.012*sin(i),-.016,-.067)),.008,TRIM_GOLD,5,.003)
            for s in [-1,1]:
                for j in range(5):
                    rod((s*.553,(j-2)*.39,.245),(s*.56,(j-2)*.39,.245),.016,GOLD,9)
    with block("House shoes at the side"):
        for s in [-1,1]:
            with place((2.187+s*.091,.54+s*.055,.048),.062*s):
                ball((0,0,0),(.077,.134,.032),BARK,14,6)
                ball((0,.033,.027),(.073,.093,.049),RED,13,6)
                rod((-.064,-.016,.059),(.064,-.016,.059),.012,HONEYCOMB,8)
    locator("Bed",(2.92,.081,.48))

def shutters():
    for sign,key in [(-1,'Left'),(1,'Right')]:
        x=sign*.75
        with pivot(key,(x,0,0)):
            with block("Jalousie leaves",.006):
                for j in range(5):
                    box((x-sign*(.073+.15*j),0,0),(.147,.052,1.339),SEA if j%2 else LEAF)
                for z in [-.41,.41]:
                    box((sign*.377,-.047,z),(.741,.055,.095),BARK)
                    box((sign*.423,-.078,z),(.633,.009,.03),BRASS)
                beam((x-.061*sign,-.051,.358),(sign*.079,-.051,-.358),.061,OAK)
            with block("Hinges, latches, pins"):
                for z in [-.41,.41]:
                    rod((x,0,z-.084),(x,0,z+.084),.028,BRONZE,10)
                    for j in range(5):
                        rod((x-sign*(.056+j*.132),-.081,z),(x-sign*(.056+j*.132),-.089,z),.012,GOLD,8)
                knob((.095*sign,-.047,.013))
                rose((.421*sign,-.04,.241),.115,8,GOLD)

def parasol():
    with block("Bent oak handle and ivory ferrules"):
        rod((0,0,-.104),(0,0,.94),.014,OAK,12)
        pipe([(.053*(1-cos(pi*j/12)),0,-.101-.053*sin(pi*j/12)) for j in range(13)],.019,CEDAR,8)
        for h in [-.094,.037,.581,.879,.951]:
            turned((0,0,h),[(0,.019),(.005,.023),(.029,.02)],BRASS,9)
        ball((0,0,.99),.025,GOLD,10,6)
    with block("Oiled silk gores, ivory edge and twelve steel spokes"):
        count=12
        for k in range(count):
            def point(u,q):
                a=(k+u)*tau/count
                radial=q*.702
                return V((cos(a)*radial,sin(a)*radial,.945-.247*q*q-.021*(sin(u*pi)**2)*q**4))
            for i in range(4):
                for j in range(6):
                    a=i/4;b=(i+1)/4;u=j/6;v=(j+1)/6
                    face([point(a,u),point(a,v),point(b,v),point(b,u)],RAIN if k%3 else GREEN,True)
                face([point(i/4,1.),point((i+1)/4,1),point((i+1)/4,1)-UP*.019,point(i/4,1)-UP*.019],CORD)
            for q in [.128,.913]:
                pipe([point(j/6,q)+UP*.004 for j in range(7)],.006,TRIM_GOLD,5)
            pipe([point(0,j/7)-UP*.008 for j in range(8)],.007,BARK,6)
            rod((0,0,.605),point(0,.563),.006,GILT,6)
            ball(point(0,1.),.016,GOLD,7,5)
            if k%2==1:
                wire=[point(u,v)+UP*.006 for u,v in [(.255,.744),(.5,.613),(.745,.744),(.5,.874)]]
                pipe(wire,.006,ECRU,5,True)

def save(name,fn,seed):
    reset(seed)
    fn()
    bpy.context.view_layer.update()
    count=info()
    dest=ROOT/'ArtSource'/'TrailKit'
    dest.mkdir(exist_ok=True,parents=True)
    path=dest/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False,compress=True)
    print('TRAIL',name,count,flush=True)

if __name__=='__main__':
    tasks={'Bedroom':bedroom,'Shutters':shutters,'Parasol':parasol}
    import roads
    tasks.update(Caravan=roads.caravan,Railcar=roads.minecart,Strongbox=roads.strongbox,Sail=roads.sail)
    todo=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for i,(k,fn) in enumerate(tasks.items()):
        if not todo or k in todo:
            save(k,fn,219+i)
