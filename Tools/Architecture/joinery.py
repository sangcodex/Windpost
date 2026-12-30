"""Layered doorways, hand-cut windows, eave braces and striped canvas blinds."""
import geo
from geo import *
from window_scene import window_display
from palette import *
from roof import roof
from details import flowerbox, lantern


def brace(x,y,z,scale=1.,shade=CEDAR):
    with place((x,y,z),scale=scale):
        with block('Carved corbels',.013):
            shape=[(-.073,-.646),(.023,-.646),(.026,-.008),(-.599,-.008),(-.623,-.068),(-.568,-.121),
                   (-.49,-.128),(-.383,-.164),(-.288,-.235),(-.218,-.332),(-.183,-.426),(-.151,-.492),
                   (-.158,-.558),(-.151,-.58),(-.114,-.6)]
            prism([(-.076,u,v) for u,v in shape],(.152,0,0),shade)
            box((0,-.063,-.627),(.206,.18,.067),OAK)
            box((0,-.286,.0),(.212,.66,.103),shade)
        with block('Corbel pegs'):
            for sign in [-1,1]:
                path=bezier((sign*.077,-.101,-.531),(sign*.077,-.103,-.224),(sign*.077,-.218,-.091),(sign*.077,-.512,-.077),7)
                pipe(path,.012,PINE,5)
            rod((0,-.144,-.496),(0,-.177,-.496),.026,BRONZE,7)


def eave(x0,x1,y,z,amount=6):
    with block('Console plate',.013):
        box(((x0+x1)*.5,y-.039,z+.068),(x1-x0,.127,.17),CEDAR)
        box(((x0+x1)*.5,y-.106,z+.109),(x1-x0,.034,.036),PINE)
    for i in range(amount):
        brace(x0+.106+(x1-x0-.212)*i/(amount-1),y,z)


def blind(w,zt,reach=.66,blue='Fabric_6f969d',depth=0):
    w+=.28
    fall=.329*reach/.66
    n=max(5,round(w/.22))
    sw=w/n
    if geo.far:
        axle=.084
        profile=[(-.097,zt),(-reach*.42,zt-.34*fall),(-reach*.68,zt-.662*fall),(-reach,zt-fall)]
    else:
        # Run nearly flat over the crown before tensioning the striped canvas downwards.
        axle=.393 if depth>.25 else .251 if depth else .086
        nose=max(depth+.168,axle+.101)
        profile=[(-axle,zt),(-.5*(axle+nose),zt-.012),(-nose,zt-.049),
                 (-.5*(nose+reach),zt-fall*.48),(-reach,zt-fall)]
    with block('Scalloped awning'):
        for i in range(n):
            fabric = blue if i%2 else LACE
            x=-w*.5+i*sw
            coords=[(x,py,pz) for py,pz in profile]+[(x,py,pz-.019) for py,pz in reversed(profile)]
            prism(coords,(sw,0,0),fabric)
            edge=zt-fall
            shape=[(x,edge),(x+sw,edge)]
            for j in range(9):
                t=pi*j/8
                shape.append((x+sw*.5*(1+cos(t)),edge-.072-.09*sin(t)))
            outline(shape,-reach,.017,fabric)
            pipe([(xj,-reach-.011,zj) for xj,zj in shape[2:]],.006,BRONZE,4)
        rod((-w*.5-.046,-reach+.023,zt-fall-.037),(w*.5+.046,-reach+.023,zt-fall-.037),.019,BRONZE)
        rod((-w*.5,-axle,zt),(w*.5,-axle,zt),.035,IRON)
        for s in [-1,1]:
            if not geo.far:
                offset=w*.455*s
                beam((offset,-axle,zt-.02),(offset,.011,zt-.02),.035,BRONZE,.038)
                rod((offset,-axle,zt-.025),(offset,-.007,zt-.193),.014,IRON,6)
            a=V((w*.47*s,-.084,zt-fall-.35))
            b=V((a.x,-reach+.053,zt-fall-.033))
            rod(a,b,.019,BRONZE,6)
            pipe(bezier(a,a+UP*.252,b+V((0,.262,-.05)),b,8),.012,IRON,5)
            ball((a.x,-reach+.02,zt-fall-.035),.037,BRASS,6,3)


def arch(x,z,radius,rise,n=16):
    return [(x+radius*cos(pi*j/n),z+rise*sin(pi*j/n)) for j in range(n+1)]


def moulding(x,y,z,radius,rise,width,depth,color,n=16):
    outside=arch(x,z,radius,rise,n)
    inside=arch(x,z,radius-width,rise-width,n)
    rings=[]
    for a,b in zip(outside,inside):
        rings.append([(a[0],y-depth*.5,a[1]),(a[0],y+depth*.5,a[1]),
                      (b[0],y+depth*.5,b[1]),(b[0],y-depth*.5,b[1])])
    sweep(rings,color,smooth=False)


def shutter(x,z,left,width,h,paint):
    sign=-1 if left else 1
    with place((x,-.085,z),rot=sign*U(-.13,.15)):
        with block('Painted shutter leaves',.006):
            for i in range(3):
                box((width*(i-1)/3,0,h*.5),(width/3-.006,.056,h+U(-.012,.012)),paint)
            for zh in [.129,h-.149]:
                box((0,-.048,zh),(width+.017,.048,.087),paint)
                box((-sign*width*.24,-.079,zh),(width*.51,.02,.033),IRON)
        with block('Shutter pintles'):
            for zh in [.129,h-.149]:
                for u in [-1,1]:
                    p=V((-.33*width*sign*u,-.07,zh))
                    rod(p,p+FRONT*.022,.014,BRASS,6)
                p=V((-sign*width*.525,-.082,zh))
                rod(p-UP*.052,p+UP*.052,.023,IRON,6)


def window(x,y,sill,w=1.345,h=1.54,style='shutters',paint=SEA,seed=0,garden=True,shade='Fabric_759aa4',bay=.0,display=None):
    """An inset window has a layered surround, unequal panes and rounded lintel."""
    with place((x,y,sill)):
        rise=.146 if style!='blind' else .06
        spring=h-rise
        glass_w=w-.093
        size = 4 if w>1.31 else 3
        coat=paint if style!='blind' else CEDAR
        inset=bool(display and not geo.far)
        depth=max(.217,bay) if inset else bay
        sy=-.053-depth
        pane_y=-.053 if inset else sy
        shape=[(-w*.5,.0),(w*.5,.0)]+arch(0,spring,w*.5,rise)
        with block('Window recess'):
            outline(shape,pane_y+.044,.076,ESPRESSO)
            for i in range(size):
                xa=(i/size-.5)*glass_w+.009
                xb=((i+1)/size-.5)*glass_w-.009
                for j in range(3):
                    lo=.052+j*(spring-.06)/3
                    hi=.036+(j+1)*(spring-.06)/3
                    xa1,xb1=xa+.007,xb-.007
                    if j==2:
                        a=rise*max(0.,1-(xa*2/w)**2)**.5
                        b=rise*max(0.,1-(xb*2/w)**2)**.5
                    else:
                        a=b=0
                    tone=pick(GLASS if seed%4!=0 else DARK_GLASS)
                    if not inset:
                        outline([(xa1,lo),(xb1,lo),(xb1,hi+b),(xa1,hi+a)],pane_y+.006,.018,tone)
            if inset:
                outline(shape,pane_y+.006,.018,tone)
        if inset:
            with block('Splayed window lining',.005):
                mid=(sy-.009)*.5
                if not bay:
                    for side in (-1,1):
                        box((side*(w*.5-.009),mid,spring*.5),(.077,-sy,spring+.01),coat)
                moulding(0,mid,spring,w*.5+.046,rise+.062,.081,-sy,coat)
            window_display(w,spring,depth,display)
        with block('Window frames',.009):
            for s in [-1,1]:
                box((s*(w*.5-.021),sy-.019,spring*.5),(.086,.102,spring+.03),coat)
                box((s*(w*.5+.042),sy-.003,spring*.5),(.047,.134,spring+.071),OAK)
            moulding(0,sy-.014,spring,w*.5+.063,rise+.079,.109,.131,coat)
            box((0,sy-.014,.022),(w+.128,.12,.083),coat)
            box((0,-.076-depth*.5,-.046),(w+.256,.283+depth,.081),pick(TRIM))
            for j in [1,2]:
                box((0,sy-.028,.043+j*(spring-.06)/3),(w-.054,.051,.04),OAK)
            for i in range(1,size):
                center=(i/size-.5)*glass_w
                z=spring+rise*max(0,1-(center*2/w)**2)**.5
                box((center,sy-.029,z*.5),(.038 if 2*i!=size else .065,.055,z-.028),OAK)
            for s in [-1,1]:
                box((s*w*.366,-.061-depth*.5 if inset and not bay else -.061,-.141),(.145,.199+(depth if inset and not bay else 0.),.15),OAK)
        with block('Window inlay'):
            pipe([(px,sy-.087,pz) for px,pz in arch(0,spring,w*.5+.027,rise+.036)],.012,PINE,6)
        if style=='shutters':
            width=min(w*.39,.389)
            for s in [-1,1]:
                shutter(s*(w*.5+.114+width*.5),.033,s<0,width,h-rise*.47,paint)
        elif style=='blind':
            lift=.084 if geo.far else .203 if inset else .164
            blind(w,h+lift,.613+bay,shade,depth)
        if garden:
            rail = sy-.025 if inset and not bay else -.16-depth
            flowerbox(0,rail,.006,w*.964,seed)


def bay_window(x,y,sill,width=1.54,h=1.633,shade='Fabric_759aa4',display=None):
    with place((x,y,sill)):
        depth=.293
        window(0,0,0,width,h,'blind',seed=1,shade=shade,bay=depth,display=display)
        for sign in [-1,1]:
            with block('Canted bay cheeks',.009):
                a=V((sign*(width*.5+.062),-depth-.068,0))
                b=V((sign*(width*.5+.375),-.014,0))
                rod(a,a+UP*h,.049,CEDAR,8)
                rod(b,b+UP*h,.044,CEDAR,8)
                for j in range(3):
                    bottom=.04+j*h*.31
                    top=bottom+h*.303
                    prism([a+UP*bottom,b+UP*bottom,b+UP*top,a+UP*top],(-sign*.034,.034,0),pick(DARK_GLASS))
                for j in range(4):
                    beam(a+UP*h*.31*j,b+UP*h*.31*j,.051,OAK,.056,UP)
                prism([a-UP*.1,b-UP*.1,(a.x,0,-.1)],(0,0,.115),OAK)
                beam((a.x,0,0),(a.x,-depth,.01),.09,OAK)
                beam((a.x,0,h),(a.x,-depth,h),.09,OAK)
                beam((a.x,0,-.39),(a.x,-depth,-.112),.094,CEDAR)
        with block('Bay cornice',.01):
            box((0,-depth*.43,h),(width+.39,depth+.13,.106),OAK)


def stoop(w=1.58):
    with block('Stone entrance steps',.021,2):
        for i in range(3):
            wd=w-i*.13
            depth=.90-i*.27
            num=3 if i%2==0 else 2
            for j in range(num):
                x=wd*((j+.5)/num-.5)
                box((x,-depth*.5-.013,.075+.144*i),(wd/num-.006,depth,.145),pick(SLATE if i==0 else TRIM))
        for sign in [-1,1]:
            box((sign*w*.502,-.262,.284),(.219,.463,.555),pick(TRIM))
            box((sign*w*.502,-.262,.539),(.239,.496,.072),pick(SLATE))


def door(x,y,paint=NAVY,stoop_width=1.78,hood=True,lights=2):
    with place((x,y,0)):
        locator('Door',(0,-.285,.433))
        stoop(stoop_width)
        t=.438
        spring=2.07
        r=.559
        outer=.788
        with block('Doorway shadow'):
            outline([(-r-.045,t),(r+.045,t)]+arch(0,spring,r+.045,r+.045),-.044,.12,ESPRESSO)
            outline([(-r,t),(r,t)]+arch(0,spring,r,r),-.111,.047,paint)
            outline(arch(0,spring,r-.064,r-.064),-.149,.043,pick(GLASS))
            for i in range(5):
                angle=i*pi/4
                d=V((cos(angle),0,sin(angle)))
                beam((0,-.185,spring),V((0,-.185,spring))+d*.486,.042,paint,.057,Y)
            turned((0,-.202,spring),[(0,.097),(.02,.09),(.026,.032)],BRASS,12,FRONT)
        with block('Dressed limestone surround',.012):
            for i in range(13):
                a=pi*i/13+.006
                b=pi*(i+1)/13-.006
                width=outer+(.064 if i==6 else .012 if i in [0,12] else .0)
                radial=[(r+.021,a),(width,a),(width,b),(r+.021,b)]
                outline([(rad*cos(t0),spring+rad*sin(t0)) for rad,t0 in radial],-.121,.307 if i==6 else .251,pick(TRIM))
            for sign in [-1,1]:
                for j in range(6):
                    box((sign*(outer+r+.016)*.5,-.117,t+(spring-t)*(j+.5)/6),
                        (outer-r-.015,.234+U(-.012,.012),(spring-t)/6-.006),pick(TRIM))
                box((sign*(outer+r+.024)*.5,-.144,spring-.023),(.261,.302,.082),pick(TRIM))
        with block('Blue door rails',.009):
            moulding(0,-.183,spring,r+.021,r+.021,.079,.075,paint,20)
            for sign in [-1,1]:
                box((sign*(r-.033),-.179,(spring+t)*.5),(.099,.072,spring-t),paint)
                for j in range(3):
                    box((sign*(.122+j*.121),-.143,(spring+t)*.5),(.115,.037,spring-t-.01),paint)
            box((0,-.172,(spring+t)*.5),(.088,.067,spring-t),paint)
            for z in [t+.055,t+.799,spring-.039]:
                box((0,-.182,z),(r*2-.054,.074,.104),paint)
            for side in [-1,1]:
                for bottom,height in [(t+.137,.59),(t+.873,.652)]:
                    center=side*.257
                    for s in [-1,1]:
                        box((center+s*.185,-.179,bottom+height*.5),(.028,.048,height),paint)
                        box((center,-.179,bottom+height*(s+1)/2),(.396,.048,.036),paint)
        with block('Door hardware'):
            for xj in [-.52,.52]:
                for h in [.714,1.349,1.857]:
                    rod((xj,-.201,h),(xj,-.231,h),.016,BRASS,7)
            box((0,-.232,1.246),(.454,.046,.137),BRASS)
            box((0,-.26,1.251),(.391,.02,.077),ESPRESSO)
            box((0,-.289,1.269),(.393,.068,.047),GOLD,(-.36,0,0))
            for j in [-1,1]:
                rod((.215*j,-.252,1.246),(.215*j,-.268,1.246),.012,DARK_GOLD,7)
            turned((.451,-.218,1.371),[(0,.051),(.039,.033),(.06,.061),(.099,.042)],BRASS,12,FRONT)
            box((.451,-.218,1.3),(.057,.027,.237),DARK_GOLD)
            ball((.45,-.259,1.241),.022,SEAM,6,3)
            turned((0,-.199,1.882),[(0,.082),(.011,.121),(.047,.083),(.076,.058)],DARK_GOLD,10,FRONT)
            ring((0,-.298,1.776),.101,.022,BRASS,FRONT,20,7)
            ball((0,-.291,1.887),.045,GOLD)
            rod((0,-.232,1.678),(0,-.279,1.678),.035,GOLD)
            for side in [-1,1]:
                for h in [.77,1.752]:
                    u0=side*.523
                    u1=side*.235
                    rod((u0,-.226,h),(u1,-.226,h),.016,BRONZE,6)
                    pipe(bezier((u1,-.226,h),(side*.125,-.226,h+.047),(side*.163,-.226,h+.132),
                                (side*.211,-.226,h+.067),8),.012,BRONZE,6)
                    rod((side*.296,-.233,h),(side*.296,-.253,h),.023,GOLD,6)
            for j in range(5):
                rod((-.46+j*.23,-.247,.529),(-.46+j*.23,-.276,.529),.013,BRASS,6)
        if hood:
            with place((0,-.438,0),rot=pi*.5):
                roof(1.075,2.303,2.835,.48,pitch=.151,arched=True,sag=.011,finials=False)
            for sign in [-1,1]:
                brace(sign*.835,-.043,2.787,1.24)
        for sign in ([-1,1] if lights==2 else [1] if lights else []):
            lantern(sign*1.081,-.008,2.211,.97)
