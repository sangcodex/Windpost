"""Recessed displays behind the street-facing sash. Local -Y is outdoors."""
from math import cos, sin, tau
import geo
from geo import V, Y, UP, FRONT, block, place, face, box, beam, pipe, prism, rod, ball, turned, ring
from palette import BRASS, BRONZE, DARK_GOLD, GOLD, PINE, CEDAR, OAK, SEA, ENAMEL, NAVY, OXBLOOD, LACE, GLOW

IVORY = 'Fabric_f5d7a6'
LINEN = 'Fabric_dfbb8b'
SKY = 'Fabric_91babd'
SAGE = 'Fabric_aabc89'
CRIMSON = 'Fabric_cb6644'


def curtains(color, accent):
    """Two pinch-pleat panels, with a deep fold at each tie and free hems."""
    with block('Window drapery'):
        rod((-.487,-.109,.945),(.487,-.109,.945),.011,BRASS,7)
        for s in (-1,1):
            ball((s*.472,-.109,.945),.021,GOLD,7,3)
            rows=[]
            for z,width in [(.071,.172),(.091,.165),(.259,.13),(.404,.081),(.444,.079),
                            (.598,.118),(.781,.172),(.911,.216),(.937,.225)]:
                pts=[]
                for i in range(13):
                    t=i/12
                    shift = .015*sin(t*tau*3)*(.55+width*3)+.008*t
                    h=z-.014*cos(t*tau*3) if z<.12 else z-.007*sin(3.14*t)
                    pts.append((s*(.494-t*width),-.118-shift,h))
                rows.append(pts)
            n = geo.buf.points(p for row in rows for p in row)
            for j in range(len(rows)-1):
                for i in range(12):
                    k=n+13*j+i
                    quad=(k,k+1,k+14,k+13)
                    tone=accent if j in (0,3,7) else color
                    geo.buf.face(quad[::-1] if s>0 else quad,tone,True)
            pipe([row[-1] for row in rows],.005,accent,5,caps=False)
            rod((.494*s,-.154,.397),(.391*s,-.149,.437),.009,BRASS,6)
            rod((.394*s,-.15,.437),(.367*s,-.154,.359),.005,GOLD,5)
            turned((.367*s,-.154,.31),[(0,.018),(.023,.012),(.052,.006)],BRASS,7)


def shelf(w,h,y,depth):
    with block('Brass shelf brackets'):
        for s in (-1,1):
            p = V((s*w*.39,y,h))
            rod(p,p+FRONT*depth,.011,DARK_GOLD,6)
            beam(p-UP*.067,p+FRONT*depth*.82,.013,BRASS,.015)
    with block('Window display shelf',.004):
        box((0,y-depth*.5,h-.017),(w,depth,.034),CEDAR)
        box((0,y-depth-.001,h-.011),(w+.014,.012,.021),PINE)


def lamp(x,y,z,scale=1.):
    """A mushroom-shaped opaline lamp with a narrow fluted stem."""
    with place((x,y,z),scale=scale):
        with block('Opaline lamp'):
            turned((0,0,0),[(0,.066),(.012,.068),(.028,.044),(.061,.018),(.136,.012),
                            (.151,.031),(.173,.026)],BRASS,10)
            turned((0,0,0),[(.161,.033),(.173,.043),(.186,.046),(.201,.033)],GLOW,10)
            turned((0,0,0),[(.177,.086),(.19,.09),(.228,.075),(.267,.051),(.275,.021)],
                   'Glow_ffad4d',12)
            for h,r in [(.183,.09),(.264,.052)]:
                ring((0,0,h),r,.006,BRONZE,UP,12,4)
            ball((0,0,.284),.016,GOLD,7,3)


def books(x,y,z,tones=(NAVY,OXBLOOD,SEA,'Fabric_d79545')):
    with place((x,y,z)):
        with block('Clothbound ledgers'):
            for j,tone in enumerate(tones):
                height=(.196,.158,.177,.231)[j]
                with place((.056*(j-1.5),0,0),rot=(0,.172 if j==3 else 0,0)):
                    box((0,0,height*.5),(.041,.105,height-.007),IVORY)
                    for s in [-1,1]:
                        box((s*.022,-.001,height*.5),(.008,.116,height),tone)
                    box((0,-.054,height*.5),(.047,.02,height),tone)
                    for h in [.025,height-.039]:
                        box((0,-.065,h),(.048,.003,.009),GOLD)


def letter(x,y,z):
    with place((x,y,z),rot=(0,-.073,.079)):
        with block('Mail from the bay'):
            box((0,.023,.092),(.237,.057,.181),'Fabric_c49357')
            box((0,-.018,.095),(.228,.039,.143),LACE)
            for s in [-1,1]:
                rod((s*.111,-.039,.158),(0,-.039,.073),.005,CEDAR,5)
                rod((s*.107,-.039,.025),(.033*s,-.039,.097),.003,LINEN,5)
            rod((0,-.04,.077),(0,-.054,.077),.024,'Paint_b93026',9)
            box((0,-.009,.025),(.272,.123,.047),OAK)


def vase(x,y,z,s=1.):
    with place((x,y,z),scale=s):
        with block('Dried asters'):
            turned((0,0,0),[(0,.046),(.028,.058),(.083,.066),(.131,.038),(.16,.035),(.168,.045)],
                   'Ceramic_408783',10)
            ring((0,0,.16),.04,.006,GOLD,UP,10,4)
            for i in range(6):
                t=i*2.4
                d=V((cos(t),.514*sin(t),0))
                tip=d*.079+UP*(.277+.054*sin(t*3.6))
                rod((0,0,.15),tip,.004,'Paint_587339',4,caps=False)
                p=tip*.812
                face([p,p+d*.062-UP*.025,p+d*.071+UP*.046,p+UP*.026],'Paint_8c9740')
                for j in range(5):
                    t=j*tau/5
                    a=V((cos(t),0,sin(t)))*.028
                    b=V((-sin(t),0,cos(t)))*.013
                    face([tip,tip+a*.79-b,tip+a+FRONT*.009,tip+a*.79+b],IVORY if i%2 else CRIMSON)
                rod(tip,tip+FRONT*.014,.009,'Paint_deae42',5)


def jars(x,y,z):
    with place((x,y,z)):
        with block('Glazed preserves'):
            for i,tone in enumerate(['Ceramic_95482d','Ceramic_657345','Ceramic_d38a38']):
                with place(((i-1)*.116,0,0),scale=[.82,1.12,.974][i]):
                    turned((0,0,0),[(0,.043),(.017,.054),(.103,.053),(.139,.034),(.151,.038)],tone,9)
                    turned((0,0,.134),[(0,.047),(.016,.044),(.028,.034)],IVORY,9)
                    box((0,-.051,.071),(.065,.007,.043),LACE)
                    box((0,-.055,.073),(.041,.007,.009),BRONZE)
                    ring((0,0,.14),.042,.005,ENAMEL,UP,9,4)


def window_display(w,spring,depth,scene):
    """The pane remains just in front of the plaster, sash stands further out."""
    aperture=w-.119
    h=spring-.053
    front=-depth-.053
    with place((0,0,.056),scale=(aperture,1,h)):
        if scene in ('mail','attic','reading','garden','folds'):
            tint,tie={'mail':(IVORY,'Fabric_af4638'),'attic':(LINEN,SEA),
                      'reading':('Fabric_f6dda3',CRIMSON),'garden':(SAGE,LINEN),
                      'folds':(SKY,IVORY)}[scene]
            curtains(tint,tie)
        if scene=='folds':
            return
        z=.324
        y=(front-.056)*.5
        shelf(.94,z,-.056,-.06-front)
        x=.129 if w>1.31 else 0
        if scene=='mail':
            lamp(-x,y,z,.92)
            letter(.151,y,z)
        elif scene=='sorting':
            books(-.254,y,z)
            letter(.117,y,z)
            lamp(.344,y,z,.746)
        elif scene=='routes':
            books(-.255,y,z)
            letter(.126,y,z)
            shelf(.95,.035,-.056,-.06-front)
            with block('Sorting trays'):
                for s in (-1,1):
                    for m in range(4):
                        dx=.223*s+m*.004
                        h=.068+m*.035
                        box((dx,y,h),(.278,.103,.032),LINEN if m%2 else LACE)
                    box((.222*s,y,.069),(.056,.117,.114),CRIMSON)
                    box((.222*s,y,.182),(.06,.109,.022),IVORY)
                    box((.222*s,y-.06,.116),(.085,.019,.066),BRASS)
        elif scene=='attic':
            lamp(.018,y,z,.817)
        elif scene=='reading':
            lamp(-.138,y,z,.838)
            books(.124,y,z)
        elif scene=='preserves':
            jars(-.164,y,z)
            vase(.18,y,z,.95)
        elif scene=='garden':
            vase(.028,y,z,.943)
        elif scene=='counter':
            books(-.249,y,z)
            lamp(.146,y,z,1.089)
            shelf(.95,.663,-.056,-.06-front)
            letter(-.158,y,.663)
            jars(.183,y,.663)


def winter_garden(pos,zbase):
    """Group objects against the actual sweep of the seven bay windows."""
    with block('Conservatory sill'):
        for i in range(7):
            p,q=pos(i/7,zbase+.447),pos((i+1)/7,zbase+.447)
            prism([p,q,q+Y*.241,p+Y*.241],(0,0,-.053),OAK)
    for i in range(7):
        p = pos((i+.5)/7,zbase+.448)+Y*.112
        p.x += .072 if i%2==0 else -.051
        if i in (0,6):
            lamp(*p,.944)
        elif i in (2,4):
            vase(*p,1.451 if i==2 else 1.217)
        elif i==1:
            books(*p)
        elif i==5:
            jars(*p)
        else:
            with block('Orangery pendant'):
                lamp_pos=p+UP*.685-V((.059,0,0))
                rod(lamp_pos,lamp_pos+UP*.717,.011,BRASS,6)
                turned(lamp_pos,[(-.053,.029),(-.019,.068),(.063,.073),(.112,.036)],GLOW,10)
                turned(lamp_pos,[(.043,.123),(.064,.121),(.121,.069),(.153,.026)],BRONZE,12)
