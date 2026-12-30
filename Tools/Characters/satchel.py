"""The carrier's canvas strap, leather saddlebag and correspondence."""
from insignia import *


def satchel():
    strap=Part("Satchel - padded shoulder harness","Spine")
    waypoints=[(.238,.199,.805),(.192,.142,.784),(.185,.04,.758),(.176,-.059,.761),(.126,-.099,.784),
               (.055,-.141,.825),(-.042,-.16,.875),(-.126,-.135,.926),
               (-.172,-.088,.963),(-.184,-.046,.978),(-.184,.01,.984),
               (-.17,.086,.967),(-.142,.127,.925),(-.128,.159,.894),(-.161,.192,.857)]
    # Build a non-twisting leather strip around the shoulder.
    points=smooth([V(p) for p in waypoints],3)
    rows=[]
    for i,p in enumerate(points):
        tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
        t=i/3.-1.
        if t<=2:
            radial=V((1,p.y*5,0))
        elif t<=6:
            radial=V((p.x*4,-1,.15))
        elif t<=10:
            radial=V((-.37,(t-8.5)*.55,1))
        else:
            radial=V((p.x*2,1,.2))
        up,side=frame(tangent,radial)
        rows.append(ellipse(p,(.006,.024),12,up,side,.5))
    strap.skin(rows,TAN)
    for j in (3,9):
        strap.sweep([r[j] for r in rows],.0028,WALNUT,5,1,X)
    for j in (2,10):
        strap.stitch([r[j]+(r[0]-p)*.27 for r,p in zip(rows,points)],THREAD,.016,.0013)
    buckle(strap,(.101,-.133,.8),.032,.021,GOLD,V((.47,0,.888)),V((.888,0,-.47)))
    for j in [1,2]:
        point=V((.036-j*.028,-.15-.007*j,.835+.014*j))
        strap.disk(point,-Y,.004,.003,WALNUT,8)
    def tilt(p):
        x,y,z=p
        return V((x+.047,y,z-.146*x))
    canvas=Part("Post bag - turned leather gussets","Bag",tilt)
    profiles=[(.54,.15,.044,0,.198),(.549,.183,.065,0,.20),
              (.574,.205,.074,0,.205),(.614,.213,.079,0,.207),
              (.72,.212,.078,0,.21),(.796,.201,.064,0,.205),(.811,.186,.056,0,.204)]
    rings=canvas.loft(profiles,SHOE,n=28,steps=2,power=.41)
    canvas.rim(rings[3],.0042,WALNUT)
    canvas.rim(rings[-2],.0045,PIPING)
    canvas.stitch(rings[4]+rings[4][:1],THREAD,.013,.001)
    canvas.rim(rings[-1],.005,WALNUT)
    for s in [-1,1]:
        side=V((s,0,0))
        seam=[(.186*s,.158,.805),(.209*s,.153,.743),(.213*s,.154,.63),(.205*s,.183,.565),
              (.204*s,.239,.569),(.211*s,.266,.636),(.204*s,.26,.775)]
        canvas.sweep(seam,.0042,TAN,6,2,X)
        canvas.sweep([(.2*s,.19,.692),(.218*s,.198,.723),(.218*s,.203,.782)],
                     [(.026,.005),(.026,.007),(.025,.004)],TAN,7,2,Y,power=.53)
        button(canvas,(.224*s,.199,.726),side,.009)
        buckle(canvas,(.215*s,.2,.809),.025,.036,GOLD,Y,Z,.006)
    flap=Part("Post bag - folded satchel flap","Bag",tilt)
    rows=[]
    for i in range(21):
        x=.199*(i/10.-1.)
        edge=abs(x/.199)
        t=edge**4.
        p=[(x,.202,.808-.011*t),(x,.243,.818-.008*t),(x,.273,.8-.013*t),
           (x,.292,.765-.012*t),(x,.295,.688+.039*t),
           (x,.291,.661+.044*edge+.033*t)]
        top=smooth([V(a) for a in p],2)
        inner=[v+V((0,-.011,-.005)) for v in top]
        rows.append(top+inner[::-1])
    flap.skin(rows[::-1],TAN)
    border=[r[10] for r in rows]
    flap.sweep(border,.005,WALNUT,6,1,Z)
    flap.stitch([p+Z*.009+Y*.004 for p in border],THREAD,.014,.0012)
    for j in (0,-1):
        flap.sweep(rows[j][:11],.004,WALNUT,6,1,X)
    for s in [-1,1]:
        tab=[(.151*s,.282,.788),(.151*s,.299,.75),(.151*s,.299,.708),
             (.151*s,.292,.647),(.151*s,.284,.609)]
        flap.sweep(tab,[(.019,.006),(.017,.005),(.017,.004),(.018,.004),(.013,.003)],
                   SHOE,8,2,X,power=.6)
        buckle(flap,(.151*s,.302,.694),.021,.024,GOLD,X,Z,.004)
        for z,y in [(.756,.304),(.632,.292)]:
            button(flap,(.151*s,y,z),Y,.0078)
    emblem(flap,(0,.302,.738),.091)
    mail=Part("Post bag - waxed letters and nib","Bag",tilt)
    for j,(x,y,z,a,c) in enumerate([(-.054,.203,.895,-.15,"Fabric_Vellum_FFF3D8"),
                                      (.056,.214,.939,.27,"Fabric_Bone_D6C0A0"),(.087,.228,.871,.11,COTTON)]):
        def turn(u,v,off=0):
            return V((x+u*cos(a)-v*sin(a),y+off,z+u*sin(a)+v*cos(a)))
        row=[turn(u,v) for u,v in [(-.085,0),(.085,0),(.085,-.126),(-.085,-.126)]]
        mail.skin([row,[p+Y*.006 for p in row]],c,soft=False)
        mail.sweep([turn(u,v,.008) for u,v in [(-.083,0),(0,-.052),(.083,0)]],
                   .0018,"Fabric_Crease_B47D5C",4,1,Z)
        mail.disk(turn(0,-.05,.01),Y,.012,.005,"Fabric_Seal_B93021",9)
        if j==1:
            mail.stitch([turn(-.082,-.009,.009),turn(.082,-.009,.009)],THREAD,.011,.0014)
