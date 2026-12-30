"""Curved peaked cap, segmented beret and individual notched plume barbs."""
from insignia import *


def courier():
    dome=Part("Peaked cap - eight crown panels","Head")
    band=Part("Peaked cap - leather and embroidery","Head")
    def cap(p,a):
        x,y,z=p
        h=clamp((z-1.338)/.23)
        folds=1.+(.014*cos(a*8)+.007*sin(a*15))*sin(h*pi)
        return V((x*folds-.029*h, y*folds+.016*h,
                  z-.117*x-.133*y+.004*sin(4.*a+1.)))
    panels=[(1.322,.216,.196),(1.331,.228,.21),(1.357,.241,.218),
            (1.392,.246,.224),(1.402,.255,.23),(1.418,.273,.247),
            (1.451,.289,.256),(1.478,.28,.246),(1.504,.248,.219),
            (1.528,.197,.175),(1.546,.131,.114),(1.56,.071,.06),(1.566,.009,.009)]
    rows=dome.loft(panels,lambda i,j: ("Leather_Rim_342020" if j<3 else
                                     ("Fabric_Band_132F43" if j<8 else ("Fabric_Crown_205369" if (i//6)%2 else "Fabric_Crown_234E64"))),
                   48,2,warp=cap)
    band.rim(rows[2],.0057,"Leather_Brim_36242B",7)
    band.rim(rows[5],.0027,"Leather_Ochre_925024",5)
    band.rim(rows[8],.0038,GOLD,6)
    band.rim(rows[10],.0057,"Fabric_Welt_183B50",6)
    for j in range(0,48,6):
        points=[row[j]*1.+V((.0008*cos(j*tau/48),.0008*sin(j*tau/48),0)) for row in rows[10:-1]]
        dome.sweep(points,.0021,"Fabric_Pleat_163648",5,1,Z)
        dome.stitch([p+Z*.003+X*.003 for p in points[:12]],"Fabric_Stitch_56808C",.012,.0011)
    band.disk((-.029,.012,1.568),(.106,.122,1),.022,.018,"Fabric_Peak_1E3D4F",16)
    band.disk((-.029,.012,1.577),(.106,.122,1),.01,.005,LIGHT,10)
    # Construct the visor as a continuous doubled sheet with a rolled lip.
    top=[]
    for j in range(7):
        u=j/6
        rib=[]
        for i in range(31):
            a=(i/15-1)*1.145
            x=sin(a)*.236
            y=-cos(a)*(.209+.112*u*(cos(a*1.281)**.57))
            z=1.348+.018*cos(a*2.)-.012*u-.014*u*u-.116*x-.016*y
            rib.append(V((x,y,z)))
        top.append(rib)
    low=[[p-Z*.009 for p in row] for row in top]
    band.skin(top[::-1],"Leather_Peak_1D2931",False,False)
    band.skin(low,"Leather_Lining_572E23",False,False)
    edge=top[-1]+[r[-1] for r in top[-2::-1]]+top[0][-2::-1]+[r[0] for r in top[1:-1]]
    band.skin([[p-Z*.009 for p in edge],edge],"Leather_Piping_6B3A24",True,False)
    band.sweep(top[-1],.0036,TAN,6,1,Z)
    band.stitch([p+Z*.0012 for p in top[-2]],PIPING,.015,.00135)
    cord=[cap(V((.244*sin(a),-.226*cos(a),1.374-.016*cos(a))),a-pi*.5) for a in
          [-1.31+i*.0873 for i in range(31)]]
    band.sweep(cord,.0045,GOLD,7,1,Z)
    for p in [cord[0],cord[-1]]:
        button(band,p,(p.x,p.y,.01),.0185)
    # The pin has a convex silhouette and gold flourishes.
    band.disk((-.011,-.247,1.465),-Y,.046,.019,"Leather_Cockade_5E3420",18)
    emblem(band,(-.011,-.257,1.465),.083,-1)
    plume()


def plume():
    k=Part("Cap pin - quill and swan feather","Head")
    path=[(.21,-.102,1.353),(.246,-.056,1.426),(.288,.012,1.492),(.324,.112,1.57),
          (.342,.225,1.65),(.332,.33,1.682),(.294,.409,1.697)]
    k.sweep(path,[.004,.004,.004,.004,.003,.002,.0002],"Brass_Quill_B58B57",7,4,X)
    curve=smooth([V(p) for p in path],5)
    for side in [-1,1]:
        for j in range(5,len(curve)-4):
            t=(j-5)/(len(curve)-10.)
            p=curve[j]
            opposite=curve[j+1]
            normal=(opposite-p).normalized().cross(X).normalized()*side
            r=(.028+.035*sin(pi*t))*(1-t**4)
            if side<0:
                r*=.8
            if j in ([8,17,18] if side>0 else [15,23]):
                r*=.64
            axis=opposite-p
            mid=p+axis*.91+normal*r*.56
            tip=p+axis*2.28+normal*r
            k.sweep([p,mid,tip-V((0,.005,.002)),tip],
                    [(.011,.004),(.016,.004),(.009,.002),(.0004,.0003)],
                    ["Fabric_Ivory_FFEBC9","Fabric_Flax_DFBF95","Fabric_Snow_FFF7DE"][j%3],6,1,axis)
    k.disk((.236,-.081,1.372),(.89,-.35,.05),.022,.014,GOLD)
    k.disk((.244,-.084,1.372),(.89,-.35,.05),.012,.006,"Ceramic_Seal_D73726")


def hat(role):
    {"Courier":courier,"Florist":straw_hat,"Baker":bonnet,"Keeper":keeper_cap}[role]()


def bonnet():
    bonnet=Part("Baker - twisted linen toque","Head")
    linen="Fabric_Linen_FFF0D0"
    piping="Fabric_Crust_D48A4C"
    def puff(p,a):
        x,y,z=p
        h=clamp((z-1.327)/.333)
        w=1.+.027*cos(a*9.-1.25*z)+.041*sin(a*13.+h*1.9)
        w*=.831+.169*clamp((z-1.366)/.092)
        return V((x*w+.052*h*h,y*w+.033*h,z+.003*cos(a*13)+.014*h*sin(a*7.)+.021*clamp((1.44-z)/.07)))
    profile=[(1.335,.219,.201),(1.38,.248,.235),(1.397,.252,.238),
             (1.427,.266,.244),(1.491,.293,.268),(1.54,.295,.26),
             (1.589,.277,.244),(1.627,.199,.196),(1.642,.125,.127),
             (1.648,.059,.071),(1.647,.002,.006)]
    rows=bonnet.loft(profile,linen,n=72,steps=2,warp=puff,
                     tint=lambda p,i,j: (1.,1.-.068*abs(sin(i*.61)),1.-.126*abs(sin(i*.631))))
    rows=bonnet.loft([(1.321,.235,.207),(1.329,.243,.218),(1.397,.26,.236),
                      (1.403,.251,.227)],"Fabric_Flour_F2D9A9",42,steps=2,
                     warp=lambda p,t: p+Z*(p.x*.075-.071*p.y))
    for ring in (rows[1],rows[5]):
        bonnet.rim(ring,.0038,"Fabric_Sun_D4894D",5)
    bonnet.stitch(rows[4]+rows[4][:1],COTTON,.017,.0013)
    wheat=Part("Baker - golden wheat badge","Head")
    for s in [-1,1]:
        wheat.sweep([(0,-.247,1.36),(.033*s,-.252,1.363),(.072*s,-.242,1.406)],
                    [.003,.004,.001],GOLD,6)
        for i in range(4):
            p=V(((.021+.011*i)*s,-.248+.0002*i,1.358+.006*i))
            for side in [-1,1]:
                w=.021*s if side>0 else -.005*s
                v=.006 if side>0 else .023
                wheat.sweep([p,p+V((w*.47,-.003,.52*v)),p+V((w,-.001,v))],
                            [.001,.006,.0004],LIGHT if i%2 else GOLD,6,1,Y)


def straw_hat():
    k=Part("Florist - willow sunhat","Head")
    straw="Fabric_Raffia_E0A95A"
    border="Fabric_Wheat_EDC87D"
    shadow="Fabric_Reed_B7723F"
    ribbon="Fabric_Persimmon_B53936"
    def upturn(p,a):
        x,y,z=p
        r=sqrt(x*x+y*y)
        flare=clamp((r-.208)*5.7)
        return V((x,y,z+.023*sin(3*a+.4)*flare+.058*x-.091*y-.03*flare))
    brim=k.loft([(1.343,.21,.192),(1.343,.354,.312),(1.349,.385,.364),
                 (1.357,.373,.353),(1.364,.276,.252),(1.37,.241,.228),
                 (1.417,.237,.221),(1.484,.226,.196),(1.527,.191,.163),
                 (1.553,.133,.113),(1.564,.064,.052),(1.567,.004,.008)],
                straw,48,1,.985,upturn)
    k.rim(brim[2],.006,border,6)
    k.rim(brim[4],.0032,shadow,5)
    # Concentric warp threads and short weft stitches.
    for j in range(6):
        t=j/6
        loop=[p.lerp(q,t) for p,q in zip(brim[3],brim[4])]
        k.rim(loop,.0019,shadow if j%2==0 else border,4)
        if j in [1,4]:
            k.stitch([p+Z*.0015 for p in loop],border,.023,.0015)
    wrap=k.loft([(1.358,.25,.237),(1.371,.254,.238),(1.392,.247,.236),
                 (1.421,.239,.223),(1.433,.243,.23),(1.438,.236,.226)],
                ribbon,36,1,warp=upturn)
    k.rim(wrap[1],.004,"Fabric_Ribbon_DF5C46")
    k.rim(wrap[4],.0035,THREAD)
    bunch=Part("Florist - daisies and keepsake pins","Head")
    for j in range(7):
        u=pi*1.035+j*.126
        normal=V((cos(u),sin(u),.19))
        center=normal*.253+Z*(1.354+.031*sin(j*2.21))
        r=.045+.014*sin(j*1.7)
        shade=("Fabric_Camellia_DC3D38","Fabric_Freesia_F49C41","Fabric_Daisy_FFE59D")[j%3]
        rose(bunch,center,r,shade,COTTON if j%3==2 else shade,normal)
        bunch.sweep([center,center+normal*.013+Z*.038,center+normal*.003+Z*.074+X*.03],
                    [(.004,.002),(.013,.003),(.0003,.0003)],"Fabric_Mint_3E7360",6,2,Y)
    for sign in [-1,1]:
        u=V((-.216,.019,1.395))
        k.sweep([u,u+Y*.054*sign-X*.034,u+Y*.09*sign],
                [(.011,.012),(.038,.02),(.012,.009)],ribbon,9,3,Z)
    for s in [-1.,1.]:
        k.oval((.206*s,.222,.854),(.011,.011,.011),LIGHT,9,4)


def keeper_cap():
    k=Part("Keeper - skipper's watch cap","Head")
    red="Fabric_Wine_9F3024"
    dark="Fabric_Rib_862F26"
    gold="Fabric_Harbor_E6AB56"
    def knit(p,a):
        x,y,z=p
        h=clamp((z-1.321)/.315)
        rib=1+.008*cos(a*38)
        return V((x*rib-.045*h*h,y*rib+.054*h*h,z+.031*x-.125*y))
    rows=k.loft([(1.315,.219,.21),(1.328,.239,.223),(1.385,.242,.224),
                 (1.422,.24,.223),(1.481,.229,.202),(1.554,.189,.161),
                 (1.601,.121,.113),(1.618,.046,.047),(1.619,.003,.006)],red,80,2,warp=knit)
    fold=k.loft([(1.315,.237,.214),(1.325,.249,.23),(1.389,.253,.234),
                 (1.406,.244,.227),(1.402,.237,.213)],dark,80,1,warp=knit)
    k.rim(fold[1],.0038,gold)
    k.rim(fold[3],.004,red)
    for j in range(0,80,2):
        pts=[v[j] for v in fold[1:4]]
        k.sweep(pts,.0029,red,4,2,Z)
    for j in range(0,80,5):
        pts=[v[j] for v in rows[7:15]]
        k.sweep(pts,.002,dark,4,1,X)
    pom=Part("Keeper - yarn pompom","Head")
    pom.oval((-.043,.056,1.654),(.059,.06,.05),gold,17,8,
             warp=lambda p:p+V((sin(p.y*269.),cos(p.z*467.),sin(p.x*582.)))*.005)
    badge=Part("Keeper - anchor pin","Head")
    badge.disk((.003,-.237,1.397),-Y,.047,.016,"Leather_Crest_432C26",20)
    ring=ellipse((.002,-.246,1.397),(.041,.041),24,X,Z)
    badge.rim(ring,.0024,GOLD)
    badge.rim(ellipse((.002,-.25,1.417),(.007,.007),12,X,Z),.0026,GOLD)
    badge.sweep([(.002,-.25,1.412),(.002,-.25,1.37)],.0034,GOLD,6,1)
    badge.sweep([(-.012,-.25,1.402),(.016,-.25,1.402)],.0027,LIGHT,6,1)
    badge.sweep([(-.027,-.25,1.393),(-.021,-.25,1.381),(.002,-.25,1.37),
                 (.025,-.25,1.381),(.031,-.25,1.393)],.0038,GOLD,7,3)
