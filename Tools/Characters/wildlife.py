"""Lake wildlife. Full silhouettes and independent pivots remain legible at small scales."""
from atelier import *

SNOW="Matte_Pearl_FFF5E0"
FOG="Matte_CoolWhite_D6E1E3"
ICE="Matte_Wing_A9C6D1"
INK="Matte_Cap_202637"
GREY="Matte_Feather_587382"
EYE="Eye_Ink_15131A"
SHINE="Eye_Glint_FFFDF5"
BEAK="Matte_Orange_EA7434"
BILL="Matte_Gold_FCBF5D"


def plume(part,base,tip,curl,width,lift,color):
    a=V(base)
    b=V(tip)
    c=V(curl)
    axis=(b-a).cross(Z)
    part.sweep([a,a.lerp(b,.31)+c*.75,a.lerp(b,.61)+c,a.lerp(b,.86)+c*.54,b],
        [(.19*width,.003),(.88*width,lift),(width,lift),(.55*width,lift*.55),(.001,.0006)],
        color,7,1,axis)


def tern():
    pivot("Body",(0,0,.117))
    pivot("Head",(0,-.116,.143),"Body")
    k=Part("Arctic tern - body and forked tail","Body")
    profile=[(-.146,.149,.013,.015),(-.115,.142,.04,.037),(-.077,.134,.057,.054),
             (-.027,.128,.069,.064),(.025,.128,.067,.058),(.076,.132,.052,.039),
             (.126,.14,.032,.022),(.164,.144,.018,.013)]
    rows=[ellipse((0,y,z),(rx,rz),18,X,-Z) for y,z,rx,rz in interpolate(profile,3)]
    k.skin(rows,lambda i,j: FOG if j>4 and 10<=i<=16 else SNOW)
    for suffix,s in [("L",-1),("R",1)]:
        for j in range(5):
            plume(k,(s*.007,.09,.136),(s*(.012+.022*j),.214+.031*j,.145+.006*j),
                  (.004*s,-.006,.013),.014,.005,SNOW if j%2 else FOG)
        k.sweep([(.023*s,.031,.088),(.021*s,.063,.073),(.022*s,.093,.085)],
                [.008,.005,.005],BEAK,7,2,X)
        for j in range(-1,2):
            tip=V((s*.022+j*.007,.112,.086))
            k.sweep([(.022*s,.091,.082),tip], [.0034,.001],BEAK,5,1,X)
        pivot("Wing"+suffix,(s*.049,-.035,.149),"Body")
        wing=Part("Arctic tern - scapulars and primaries "+suffix,"Wing"+suffix)
        start=V((.039*s,-.04,.141))
        bend=V((.21*s,-.078,.196))
        end=V((.383*s,-.006,.191))
        wing.sweep([start,(.087*s,-.041,.154),(.143*s,-.056,.176),bend,
                    (.293*s,-.044,.202),end],
                   [(.044,.024),(.062,.027),(.058,.024),(.054,.017),(.042,.01),(.008,.002)],
                   ICE,14,3,Y)
        # Secondary feathers meet the body along the trailing edge.
        for i in range(9):
            t=i/8
            a=start.lerp(bend,t)
            plume(wing,a,a+V((s*(.035+.042*t),.157-.052*t,.007)),
                  (.003*s,.009,.011),.021,.005,FOG if i%2 else SNOW)
        for i in range(9):
            t=i/8
            a=bend.lerp(end,t*.71)
            plume(wing,a,a+V((s*(.092+.057*t),.127-.106*t,-.022*t)),
                  (.01*s,.012,.014),.017,.004,GREY if i>4 else ICE)
        for i in range(7):
            a=start.lerp(bend,.13+i*.14)
            plume(wing,a+Z*.015,a+V((s*.028,.083,.024)),(.004*s,.007,.007),.022,.008,ICE)
        wing.sweep([start+V((0,-.026,.011)),(.111*s,-.108,.167),(.212*s,-.13,.196),
                    (.319*s,-.063,.201),(.429*s,.005,.171)],
                   [.006,.009,.008,.005,.0006],SNOW,7,3,Y)
    head=Part("Arctic tern - crown, mask and tapered beak","Head")
    head.oval((0,-.145,.15),(.048,.061,.049),SNOW,20,12)
    head.loft([(.151,.043,.061,0,-.143),(.162,.049,.061,0,-.145),
               (.181,.042,.048,0,-.145),(.197,.024,.028,0,-.143),(.201,.004,.005,0,-.14)],
              INK,21,steps=2)
    head.sweep([(0,-.188,.15),(0,-.213,.144),(0,-.248,.14),(0,-.264,.131)],
               [(.014,.012),(.012,.009),(.005,.005),(.001,.001)],BEAK,9,2,X)
    head.sweep([(0,-.19,.139),(0,-.223,.135),(0,-.259,.13)],[(.011,.007),(.008,.004),(.001,.001)],BILL,7,2,X)
    for s in [-1,1]:
        head.oval((s*.041,-.17,.158),(.008,.011,.011),EYE,12,6)
        head.oval((s*.047,-.173,.163),(.0023,.003,.003),SHINE,8,4)


def trout():
    pivot("Body",(0,0,.091))
    pivot("Head",(0,-.099,.1),"Body")
    pivot("Tail",(0,.122,.086),"Body")
    k=Part("Lake trout - iridescent scales","Body")
    profile=[(-.208,.094,.009,.012),(-.189,.097,.023,.029),(-.153,.102,.033,.046),
             (-.116,.102,.043,.062),(-.061,.098,.046,.075),(-.006,.092,.043,.071),
             (.054,.09,.036,.053),(.111,.087,.023,.028),(.153,.09,.019,.022)]
    rows=[ellipse((0,y,z),(rx,rz),34,X,-Z) for y,z,rx,rz in interpolate(profile,6)]
    def color(p,i,j):
        z=.5-.5*sin(tau*i/34.)
        middle=exp(-((z-.5)/.12)**2)
        v=(1-z)**1.8
        fleck=.92+.08*cos(i*3.76+j*2.05)
        return tuple(((a*v+b*(1-v))*(1-middle)+c*middle)*fleck for a,b,c in
                     zip(rgb("FFE9B1"),rgb("267A77"),rgb("F37D60")))
    k.skin(rows,"Matte_Scale_FFFFFF",tint=color)
    for i in range(115):
        m=(i*13+3)%34
        j=(i*37)%40+5
        if 3<=m<=14:
            continue
        k.oval(rows[j][m],(.002,.0026,.0024),INK,6,3)
    for suffix,s in [("L",-1),("R",1)]:
        k.oval((s*.03,-.163,.108),(.008,.013,.013),BILL,12,7)
        k.oval((s*.035,-.165,.109),(.006,.009,.009),EYE,12,6)
        k.oval((s*.04,-.169,.111),(.002,.003,.003),SHINE,7,4)
        k.sweep([(s*.021,-.146,.134),(s*.039,-.12,.109),(s*.038,-.115,.08),
                 (s*.024,-.135,.066)], [.002,.004,.003,.001],FOG,6,3,X)
        pivot("Fin"+suffix,(s*.033,-.08,.081),"Body")
        fin=Part("Lake trout - pectoral "+suffix,"Fin"+suffix)
        for j in range(6):
            fin.sweep([(s*.033,-.08,.081),(s*(.052+.004*j),-.047,.064),
                       (s*(.069+.006*j),-.01-j*.009,.044)],
                      [(.004,.004),(.008,.003),(.002,.001)],BEAK if j%2 else BILL,6,2,Y)
    k.sweep([(-.021,-.193,.087),(0,-.21,.086),(.021,-.193,.087)],.0027,INK,6,3,Z)
    for i in range(8):
        t=i/7.
        k.sweep([(0,-.04+.084*t,.144),(0,-.023+.073*t,.161),
                 (0,.015+.057*t,.193-.022*t)],[(.007,.009),(.005,.008),(.002,.005)],GREY if i%3 else BEAK,6,2,X)
    tail=Part("Lake trout - forked caudal fan","Tail")
    for j in range(-6,7):
        t=j/6.
        y=.209+.049*abs(t)**1.5
        tail.sweep([(0,.113,.086+t*.019),(0,.16,.086+t*.028),(0,.194,.086+t*.05),
                    (0,y,.086+t*.072)],[(.011,.005),(.008,.006),(.004,.008),(.0015,.0065)],
                   BEAK if j%3 else BILL,7,2,X)


def animal(name):
    {"Tern":tern,"Trout":trout}[name]()
