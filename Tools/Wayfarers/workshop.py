"""New faces and garment constructions on the shared twenty-pivot skeleton."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"Wilds"))
from forms import *
from portrait import FACE,Portrait
from tailoring import ROLES,limbs,button,buckle,palette
from studio import person_rig
from insignia import rose

atelier.SOURCE=ROOT/"ArtSource"/"Wayfarers"
atelier.CHECKS=ROOT/".local"/"Wilds"/"Wayfarers"
DEST=atelier.SOURCE

# Skin, cheeks, hair shadow, body, edge glints, iris.
FACES={
    "Smith":("C7835D","8D4933","2E1D25","40252A","794434","9B5E2A"),
    "Miner":("F1B486","BD5A4A","361F28","65372A","A9582D","3D7570"),
    "Angler":("B57350","914535","433134","635257","A48C78","20475D"),
    "Child":("FAD0A1","DE7766","69382D","A54628","E87637","674120"),
    "Host":("F6BA8B","BC6857","602A2A","8D3E2D","CF6A40","396957"),
    "Folk":("B97950","9F4E32","301E22","4B2E2D","77402B","414F56"),
    "Herbalist":("E5A880","B7634C","927576","CAC1AE","F3EED4","655649"),
}
DYES={
    "Smith":("BFA277","EFE1B7","474148","B64529","77372A","C58049","42383C"),
    "Miner":("3D6267","477F7C","213548","DFA133","96571B","FBC75B","534848"),
    "Angler":("C58236","E7A143","20445A","2B5362","1A3136","7BA883","343F43"),
    "Child":("D74D32","F6994C","8B3629","4F9895","357277","FFE39A","634648"),
    "Host":("F5E1BE","FFEDD3","874437","AB3342","641C41","D8854F","542A3B"),
    "Folk":("67885B","91AA62","39463D","B77337","814535","E6BD77","6C4C33"),
    "Herbalist":("805079","AB7D91","4D3355","466D5D","374C4A","ACBB6C","3F3445")
}
FACE.update(FACES)
ROLES.update(DYES)
SIZES={
    "Smith":(1.19,1.117,1.163),
    "Miner":(1.13,1.072,1.059),
    "Angler":(1.169,1.122,1.056),
    "Child":(.703,.723,.649),
    "Host":(.995,1.013,1.033),
    "Folk":(1.038,.984,1.019),
    "Herbalist":(1.042,1.,.959)
}
LINEN="Fabric_Bleached_FFECC4"
DENIM="Fabric_DeepBlue_2A4655"
WINE="Fabric_Garnet_842639"
OILSKIN="Leather_Oiled_B47D36"
TAN="Leather_Grained_9D5A30"
CARBON="Leather_Forged_33262A"
CLOVER="Fabric_Malachite_396F5E"
MIST="Fabric_Canvas_C6CAB4"
STITCH="Fabric_Thread_CFA96A"
TARNISH="Brass_Dim_AE7340"
VIOLET="Fabric_Plum_5F3C67"
CREAM="Fabric_Chalk_F8DFAC"
BANDS="Metal_Tin_8798A5"
ONXY="Eye_Polished_1E2531"


def quarter(name):
    # Keep the original hip and contact protocol while changing age and build.
    ax,ay,az=SIZES[name]
    def transform(p):
        x,y,z=p
        big=clamp((z-.94)/.114)
        head_scale={
            "Child":.858,"Smith":1.025,"Angler":1.054,"Host":1.,
            "Miner":1.022,"Herbalist":.976,"Folk":1.
        }[name]
        wx=ax+(head_scale-ax)*big
        wy=ay+(head_scale-ay)*big
        height=z*az+(head_scale-az)*max(z-1.014,0.)
        return V((wx*x,wy*y,height))
    for part in PARTS:
        part.verts=[tuple(transform(p)) for p in part.verts]
    for key,(ob,p) in list(PIVOTS.items()):
        PIVOTS[key]=(ob,transform(p))
    for key,(ob,p) in PIVOTS.items():
        base=ob.parent.name[3:] if ob.parent else None
        ob.location=p-PIVOTS[base][1] if base else p


def waistline(name):
    fabric,top,trim,main,dark,lining,pants=palette(name)
    body=P("Waistcoat - pleated gabardine","Spine")
    curve=.011 if name in ("Smith","Angler","Folk") else .0
    def folds(p,t):
        x,y,z=p
        waist=clamp(1-abs(z-.741)/.13)
        r=1.+waist*(.025*sin(t*13+4*z)+.018*cos(68*z+5*t))
        return V((x*r,(y-curve*clamp(-y*11))*r,z+.005*sin(7*t)*waist))
    rows=body.loft([(.637,.161,.12),(.651,.174,.131),(.7,.17,.128),
                    (.731,.157,.124),(.746,.164,.124),(.774,.17,.128),
                    (.846,.184,.136),(.907,.198,.136),(.939,.188,.127),
                    (.98,.127,.098),(1.008,.083,.076)],fabric,34,2,.934,folds,
                   tint=lambda p,i,j:blend((.68,.67,.61),(1,1,1),clamp((p.z-.62)*3.+.22)))
    body.rim(rows[3],.004,trim)
    body.oval((0,0,1.013),(.084,.077,.074),"Skin_Neck_"+FACES[name][0],15,8)
    for s in [-1,1]:
        path=[(.13*s,-.088,.931),(.103*s,-.134,.91),(.039*s,-.143,.864),(.019*s,-.14,.811)]
        wire(body,path,[(.019,.007),(.041,.008),(.021,.006),(.003,.003)],top,8,3,X)
        wire(body,[V(p)-Y*.008 for p in path],.0026,trim,6,2,X)
    for j in range(5):
        button(body,(0,-.147-curve,.688+.049*j),-Y,.009,LIGHT,False)
    belt=P("Work belt - holes, brass buckle and stays","Spine")
    material=main if name in ["Host","Herbalist","Child"] else COCOA
    loop=belt.loft([(.662,.172,.139+curve),(.668,.181,.146+curve),
                    (.712,.178,.141+curve),(.718,.167,.134+curve)],
                   material,28,1,power=.829)
    for row in [loop[1],loop[2]]:
        belt.rim(row,.0029,lining)
    buckle(belt,(0,-.151-curve,.691),.038,.024,GOLD)
    for s in [-1.,1.]:
        for j in range(3):
            raised(belt,((.07+j*.027)*s,-.142-curve+.015*j,.69),
                   V((s*.42,-1.,0)).normalized(),.0045,STORM,.005,None,7)
    skirt=name in ("Folk","Herbalist","Host")
    hem=.268 if skirt else (.478 if name=="Child" else .467)
    dye=main if skirt else trim
    width=.308 if skirt else .227
    for side,s in SIDES:
        part=P("Workwear - split hem "+side,"Coat"+side)
        rows=[]
        for i in range(13):
            u=i/12
            t=1.-u
            w=.158+(width-.158)*t**1.28
            depth=.117+(.117 if skirt else .046)*t**1.14
            points=[]
            for j in range(21):
                a=pi*(j/20-.5)+(pi if s<0 else 0)
                r=1.+t*(.047*sin(11*a+u)+.025*cos(7*a+t*2.43))
                x=w*r*cos(a)
                y=depth*r*sin(a)
                z=.699*u+hem*t+t*.017*sin(6*a+.2)-t*.024*max(0,sin(a))
                if j in (0,20):
                    x-=s*.008
                    y+=s*.002
                points.append(V((x,y,z)))
            rows.append(points)
        part.skin(rows,dye,cap=False,closed=False)
        for j in [1,2]:
            wire(part,rows[j],.005 if j==1 else .0027,
                 lining if j==1 else dark,6,1,Z)
        if skirt:
            part.stitch(rows[3],STITCH,.017,.0014)
        for j in [0,7,13,20]:
            wire(part,[q[j] for q in rows],.003,dark,5,1,Y)
    kerchief=P("Personal kerchief","Spine")
    scarfcolor=main if not skirt else trim
    def wave(p,a):
        return p+Z*(.011*sin(2.*a+.37)+.006*cos(a+1.63))
    folds=kerchief.loft([(.954,.103,.093),(.968,.152,.133),(.988,.154,.128),
                         (1.001,.127,.112),(1.011,.136,.118),(1.033,.123,.107),(1.041,.091,.082)],
                        scarfcolor,n=24,steps=2,warp=wave)
    kerchief.rim(folds[3],.004,dark)
    kerchief.rim(folds[8],.0035,lining)
    kerchief.oval((.083,-.123,.986),(.037,.037,.039),scarfcolor,11,6,power=.78)
    for s in [-1,1]:
        wire(kerchief,[(.084,-.125,.989),(.101+s*.018,-.146,.952),
                       (.113+s*.027,-.148,.908),(.108+s*.047,-.151,.895)],
             [(.017,.011),(.024,.009),(.021,.007),(.008,.003)],scarfcolor,8,2,X)
    limbs(name)
    for p in PARTS:
        if p.name.startswith("Stocking - "):
            p.slots={k.replace("_Cream_FFE6B8","_Cream_C99A6C"):v for k,v in p.slots.items()}
        if p.name.startswith("Fingers -") and name in ("Miner","Smith"):
            p.slots={("Leather_Hand_5B3327" if k.startswith("Skin_") else k):v
                     for k,v in p.slots.items()}
    if name in ("Miner","Smith","Angler","Folk"):
        for side,s in SIDES:
            gaiter=P("Gaiter "+side,"Knee"+side)
            c=OILSKIN if name=="Angler" else CARBON
            rows=gaiter.loft([(.198,.064,.059,.118*s,.004),(.215,.072,.073,.117*s,.001),
                              (.233,.071,.074,.114*s,0.),(.277,.073,.072,.109*s,-.009),
                              (.304,.081,.074,.109*s,-.011),(.308,.075,.073,.109*s,-.01)],c,17)
            gaiter.rim(rows[3],.0052,BRIDLE)
            gaiter.rim(rows[4],.0042,STITCH)
            buckle(gaiter,(s*.183,.0,.263),.021,.018,GOLD,Y,Z,.003)
            cuff=P("Cuff "+side,"Elbow"+side)
            z=.645
            ring(cuff,(.236*s,-.047,z),(.0,.268,1.),(.069,.067),.0085,
                 LIGHT if name=="Smith" else top,17,6)


def overalls(name,mat,color,thread):
    body=P("Apron - bib and band","Spine")
    bib=[]
    depth=.028 if name in ("Smith","Angler") else .021
    for j in range(12):
        t=j/11
        row=[]
        for i in range(19):
            x=i/9-1
            dawn=.004*cos(x*13+t*2)
            row.append(V((x*(.159-.048*t),-.154-depth+x*x*.029+dawn,.665+.254*t+.004*sin(x*6))))
        bib.append(row)
    body.skin(bib,mat,closed=False,cap=False)
    wire(body,bib[-1],.005,thread,5,1,Z)
    for s in [-1,1]:
        j=0 if s<0 else -1
        wire(body,[q[j] for q in bib],.004,color,6,1,Y)
        path=[(.083*s,-.144-depth,.901),(.114*s,-.142,.955),(.134*s,-.094,.994),
              (.129*s,.011,.997),(.132*s,.102,.967),(.123*s,.136,.911),
              (.019*s,.153,.82),(-.114*s,.106,.717)]
        wire(body,path,[(.019,.006)]*len(path),color,7,3,X)
        button(body,(s*.084,-.15-depth,.902),(.31*s,-1.,.07),.011)
    for side,s in SIDES:
        k=P("Apron - weighted tails "+side,"Coat"+side)
        rows=[]
        for j in range(12):
            t=j/11
            row=[]
            for i in range(13):
                u=(i if s>0 else 12-i)/12
                w=.164+.067*(1-t)
                h=.446 if name=="Smith" else .383
                if name=="Host":
                    h=.326
                    w+=.023*(1-t)
                z=h+(.709-h)*t+(.017*cos(4.*u*pi)+.035*u**3)*(1-t)
                y=-.217+t*.037+u**2*.068+.005*cos(12*u+t*1.73)
                if name=="Host":
                    y-=.031*(1.-t)
                row.append(V((s*w*u,y,z)))
            rows.append(row)
        k.skin(rows,mat,closed=False,cap=False)
        wire(k,rows[0],.005,color,5,1,Y)
        k.stitch([q-Y*.003 for q in rows[1]],thread,.012,.0016)
        wire(k,[r[-1 if s>0 else 0] for r in rows],.004,color,6,1,X)
    band=P("Apron - wide belt","Spine")
    rows=band.loft([(.634,.181,.191,0,-.034),(.643,.191,.184,0,-.025),
                    (.678,.189,.187,0,-.023),(.69,.18,.181,0,-.021)],color,24,power=.709)
    band.rim(rows[1],.0027,thread,5)
    band.rim(rows[2],.0035,thread,5)
    buckle(band,(.0,-.216,.662),.031,.022,GOLD)
    return body


def loops(k,center,r,mat,rim):
    c=V(center)
    k.disk(c,-Y,r,.015,mat,17)
    ring(k,c-Y*.008,Y,r*.93,.004,rim,21)


def hand_bag(p,material,flap,fastener=GOLD):
    bag=P("Pack - stitched hide satchel","Bag")
    p=V(p)
    panel(bag,p,.342,.158,.235,material,.316,.47,20)
    panel(bag,p+V((0,.066,.059)),.353,.069,.163,flap,.247,.59,19)
    for s in [-1,1]:
        c=p+X*s*.11+Y*.102
        panel(bag,c,.033,.022,.189,COCOA)
        buckle(bag,c+Y*.014,.024,.017,fastener)
    return bag
