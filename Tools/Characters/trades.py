"""Working aprons, carry baskets, baker's scoring and the lighthouse keeper's tools."""
from insignia import *


def apron(role):
    baker=role=="Baker"
    cloth=Part("Working apron - piped canvas","Spine")
    waist=Part("Working apron - tied waist","Spine")
    fabric="Fabric_Eggshell_FFF1D6" if baker else "Fabric_Marigold_D88F38"
    edge="Fabric_Berry_BA412F" if baker else "Fabric_Cornsilk_FFE295"
    # Rounded bib fitted over the breast of the jacket.
    rows=[]
    sections=[(.654,.145,.177),(.687,.15,.173),(.747,.151,.165),(.773,.141,.161),
              (.814,.122,.157),(.866,.121,.177),(.904,.109,.177),(.93,.102,.175)]
    for z,rx,ry in interpolate(sections,2):
        row=[]
        for i in range(23):
            t=(i/11-1)
            row.append(V((rx*t,-ry+.036*t*t+.0025*cos(t*18-z*7),z+.007*t*t)))
        rows.append(row)
    cloth.skin(rows,fabric,closed=False,cap=False)
    cloth.sweep(rows[-1],.0043,edge,6,1,Z)
    cloth.sweep(rows[-2],.0021,edge,5,1,Z)
    for s in [-1,1]:
        garment=[(.089*s,-.154,.924),(.11*s,-.136,.974),(.118*s,-.072,.998),
                 (.109*s,.004,.997),(.123*s,.078,.984),(.13*s,.117,.925),
                 (.025*s,.147,.828),(-.106*s,.092,.728)]
        cloth.sweep(garment,[(.018,.007)]*len(garment),fabric,8,3,X,power=.57)
        button(cloth,(s*.084,-.158,.905),(.25*s,-1.,0),.012)
        stitch=[row[0 if s<0 else -1] for row in rows]
        cloth.sweep(stitch,.0032,edge,6,1,X)
    belt=waist.loft([(.693,.173,.178),(.697,.178,.182),(.736,.177,.18),(.744,.172,.175)],
                    fabric,26,power=.92)
    waist.rim(belt[1],.0028,edge)
    waist.rim(belt[2],.0028,edge)
    # Looped bow tied off center in the back.
    knot=V((.073,.165,.711))
    for s in [-1,1]:
        c=knot+X*s*.051
        ribbon=ellipse(c,(.054,.035),22,X,Z,.8)
        waist.rim(ribbon,.011,fabric,7)
        waist.sweep([knot,knot+V((s*.041,.029,-.044)),knot+V((s*.078,.012,-.148))],
                    [(.013,.008),(.028,.006),(.033,.005)],fabric,8,3,X,power=.48)
    waist.oval(knot,(.031,.021,.027),fabric,11,6,power=.74)
    if not baker:
        rose(cloth,(0,-.179,.855),.044,"Fabric_Saffron_E8A73A",COTTON)
    else:
        for dx in [-.044,.0,.044]:
            c=V((dx,-.168+abs(dx)*.075,.786))
            for j in range(4):
                base=c+V((0,-.004*j,.017*j))
                for s in [-1.,1.]:
                    tip=base+V((s*.015,-.005,.019))
                    cloth.sweep([base,base.lerp(tip,.5),tip],[.002,.006,.001],TAN,6,1,X)
    for side,s in [("L",-1.),("R",1.)]:
        lower=Part("Scalloped apron panel "+side,"Coat"+side)
        hem=.483 if baker else .384
        lines=[]
        for j in range(12):
            t=j/11.
            line=[]
            for i in range(14):
                u=i/13. if s>0 else 1.-i/13.
                x=u*s*(.164+.048*(1-t))
                z=hem+t*(.704-hem)+(.056*u*u+.007*sin(u*7*pi))*(1-t)**2.
                y=-.207+.035*t+.054*u**2.+.006*cos(u*15+t*1.6)
                line.append(V((x,y,z)))
            lines.append(line)
        lower.skin(lines,fabric,closed=False,cap=False)
        lower.sweep(lines[0],.005,edge,5,1,Y)
        lower.sweep(lines[1],.0019,edge,5,1,Y)
        lower.sweep([line[-1 if s>0 else 0] for line in lines],.0035,edge,5,1,Y)


def wicker(side,baker):
    s=-1. if side=="L" else 1.
    p=V((.377*s,-.084,.203))
    def basis(v):
        return p+V(v)
    k=Part("Market basket - osiers and willow hoop","Hand"+side,basis)
    straw="Wood_Osier_BA672C"
    warm="Wood_Willow_E8AB59"
    bark="Wood_Reed_934622"
    k.loft([(.0,.105,.083),(.007,.115,.091),(.112,.147,.128),
            (.124,.142,.124),(.119,.135,.117),(.023,.1,.082)],straw,24)
    for j in range(6):
        z=.014+j*.018
        path=[]
        for i in range(50):
            a=tau*i/50.
            dr=.0028*sin(a*12+pi*j)
            path.append(V((cos(a)*(.122+z*.26+dr),sin(a)*(.101+z*.26+dr),z)))
        k.rim(path,.0061,warm if j%2 else straw,5)
    k.rim(ellipse((0,0,.124),(.149,.13),32),.009,bark,7)
    for i in range(18):
        a=tau*i/18.
        k.sweep([(.12*cos(a),.096*sin(a),.008),(.146*cos(a),.125*sin(a),.125)],.0048,bark,5,1,Z)
    # Loop over the hand, bent to avoid passing through the palm.
    arch=[(.0,.128,.121),(-s*.049,.126,.227),(-s*.115,.071,.288),
          (-s*.141,.016,.306),(-s*.125,-.069,.29),(-s*.048,-.119,.227),(.0,-.128,.121)]
    k.sweep(arch,.0093,warm,10,4,X)
    k.sweep(arch[2:5],.0132,TAN,10,4,X)
    return Part("Country loaves" if baker else "Market basket - bouquet","Hand"+side,basis)


def loaves(k):
    crust="Matte_Honey_DC802F"
    baked="Matte_Brown_B45826"
    flour="Matte_Crumb_FFCE71"
    for i in range(3):
        p=V((.024*i-.04,-.056+i*.052,.101))
        axis=V((.25*(-1 if i==1 else 1),.236*(i-1),1.)).normalized()
        length=.2+.036*i
        k.sweep([p+axis*z*length for z in [0.,.25,.68,.87,.964,1.]],
                [.034,.039,.041,.037,.021,.004],crust if i%2 else baked,14,2,X)
        for j in range(4):
            q=p+axis*(.075+j*.032)
            k.sweep([q+V((-.024,-.022,-.005)),q-Y*.039,q+V((.028,-.025,.018))],
                    [.001,.005,.001],flour,6,3,Z)
    k.oval((.05,-.085,.153),(.067,.052,.059),crust,14,8)
    for i in range(3):
        u=i*.031-.026
        k.sweep([(.01+u,-.12,.169),(.049+u,-.135,.174),(.078+u,-.116,.193)],
                [.001,.004,.001],flour,6,3,Z)


def bouquet(k):
    leaves=["Leaf_Bottle_2F6744","Leaf_Sage_84A34F","Leaf_Olive_587437"]
    petals=[("Flower_Rose_C4313D","Flower_Coral_F2665A"),("Flower_Butter_FFBD4B","Flower_Vanilla_FFED97"),
            ("Flower_Ivory_FFF3C9","Flower_White_FFF8E8"),("Flower_Iris_6256BA","Flower_Cornflower_9A9CE9")]
    for i in range(16):
        a=i*2.4
        d=V((cos(a),sin(a),0))
        c=d*(.106+.021*sin(a*5))+Z*(.212+.057*sin(a*2)+.028*cos(a*4))
        start=Z*.071+d*.032
        k.sweep([start,c*.68,c],.0037,leaves[0],6,2,Y)
        tip=c+d*.052+Z*.012
        k.sweep([start,c*.73,(tip+c)*.46,tip],[(.003,.002),(.022,.007),(.018,.005),(.001,.001)],
                leaves[i%3],6,2,d.cross(Z))
        rose(k,c,.023+.012*cos(a*4)**2,*petals[i%4],axis=(d*.81+Z*.48).normalized())
    for i in range(5):
        d=V((cos(i*1.26),sin(i*1.26),0))
        p=d*.037+Z*(.257+.008*i)
        k.sweep([p-Z*.14,p],.004,leaves[1],6,1,Y)
        rose(k,p,.036,*petals[(i+2)%4],axis=Z)


def keeper():
    k=Part("Keeper - maritime brass field glasses","Spine")
    for s in [-1.,1.]:
        cord=[(s*.127,-.091,.963),(s*.117,-.149,.884),(s*.09,-.181,.807)]
        k.sweep(cord,.0085,TAN,7,3,X)
        def axis(h):
            return V((.062*s,-.212+h*.26,.791+h))
        for bottom,top,r1,r2,color in [(-.083,-.066,.053,.053,GOLD),(-.066,.012,.05,.037,INKBLUE),
                                       (.012,.044,.038,.033,TAN),(.044,.064,.034,.037,INKBLUE)]:
            k.sweep([axis(bottom),axis(top)],[r1,r2],color,14,1)
        k.disk(axis(-.084),(0,-.26,-1),.042,.007,"Eye_Glass_315A69",16)
        k.disk(axis(.063),(0,.26,1),.028,.009,"Eye_Glass_263E49",16)
        button(k,axis(.012)-Y*.038,-Y,.0083)
    k.sweep([(-.035,-.218,.782),(.035,-.218,.782)],.015,GOLD,11,1)
    k.disk((0,-.242,.786),-Y,.016,.024,WALNUT,11)
    rope=Part("Keeper - coils and hanging keys","Spine")
    for i in range(4):
        loop=ellipse((.164+i*.003,.013,.588+i*.008),(.071,.115),29,Y,Z)
        rope.rim(loop,.0074,"Fabric_Hemp_CCA06B",6)
    rope.sweep([(.146,0,.748),(.191,.0,.716),(.186,0,.674),(.153,0,.691)],
               [(.02,.004),(.019,.008),(.02,.005),(.015,.004)],SHOE,8,3,Y)
    link=V((.159,-.082,.668))
    rope.rim(ellipse(link,(.024,.021),16,X,Z),.0036,GOLD)
    for j in range(3):
        p=link+V((-.021+j*.016,-.019,-.026))
        q=p+V((.015*j,-.017,-.067+.013*j))
        rope.rim(ellipse(p,(.009,.009),12,Y,Z),.0032,LIGHT)
        rope.sweep([p,q],.0048,GOLD,7,1)
        rope.sweep([q,q-X*.016],.0048,GOLD,6,1,Z)


def craft(role):
    if role in ("Florist","Baker"):
        baker=role=="Baker"
        apron(role)
        k=wicker("L" if baker else "R",baker)
        if baker:
            loaves(k)
        else:
            bouquet(k)
    elif role=="Keeper":
        keeper()
