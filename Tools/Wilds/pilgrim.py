"""Tide pilgrim. Articulated tortoise, breakaway shackles, deck and abandoned house."""
from forms import *
from carapace import AQUA, TOPAZ

PINE="Fur_Marsh_6C8253"
OLIVE="Fur_Chartreuse_98A254"
MOSS="Fur_Moss_486C50"
SEA="Ceramic_Harbor_245755"
SEAGRASS="Ceramic_Kelp_31786D"
SAND="Fur_Gold_D1AA5D"
CREAM="Fur_Moon_E6CB8B"
GILL="Matte_Dark_303936"
SHELL="Ceramic_King_315961"
SLATE="Ceramic_Lichen_588073"
KNOT="Wood_Split_42281D"
BARK="Wood_Old_6F492E"
GROUND="Wood_Plank_BE8755"
DECKS=[KNOT,BARK,OAK,DARKWOOD,HONEY,GROUND]
SCRAP="Metal_Weathered_644534"
SCALE=[SHELL,SLATE,SEA,SEAGRASS]
IVY=["Fur_Leaf_638239","Fur_Leaves_7C934B","Fur_Hedge_3B6144"]


def beam(k,a,b,w,d,color,guide=Z,n=8):
    return wire(k,[a,b],[(w*.5,d*.5)]*2,color,n,1,guide,power=.354)


def knot(k,p,n,r=.03):
    k.disk(V(p),V(n),r,.012,BRONZE,8)


def woodgrain(k,a,b,flat):
    a,b=V(a),V(b)
    u=V(flat).normalized()
    for j in range(3):
        x=rand(.07,.83)
        p=a.lerp(b,x)+u*rand(-.031,.031)
        end=p+(b-a)*rand(.071,.15)
        wire(k,[p,p.lerp(end,.56)+u*rand(-.011,.011),end],[.0015,.005,.001],KNOT,4,1)


def shield(k,p,n,a,b,r,h,tone):
    points=[p+a*cos(t)*r+b*sin(t)*h for t in [tau*i/6 for i in range(6)]]
    rings=[[v.lerp(p,f)+n*u for v in points] for f,u in
           [(.0,-.068),(.0,.006),(.013,.031),(.05,.045),(.22,.074),(.29,.082),(.77,.13)]]
    k.skin(rings,lambda i,j: GOLD if j==1 else (BRONZE if j==4 else tone),soft=True)
    k.oval(p+n*.145,(.043,.04,.043),GOLD,7,5)


def carapace():
    base=P("Hearthkeeper - weathered shell","Body")
    profile=[(.369,1.197,1.617),(.404,1.579,1.972),(.511,1.862,2.168),
             (.717,2.035,2.279),(.893,2.113,2.351),(1.112,2.228,2.433),
             (1.314,2.281,2.493),(1.476,2.31,2.522),(1.538,2.257,2.453),
             (1.821,2.161,2.376),(2.044,1.963,2.169),(2.184,1.756,2.022),
             (2.326,1.314,1.752),(2.4,.956,1.134)]
    rows=base.loft(profile,lambda i,j: MOSS if j<9 else (SAND if j<15 else SEA),44,2,power=.884)
    for i in [4,6,9,12,15,16]:
        base.rim(rows[i],.042 if i!=15 else .07,pick([SAND,GOLD,CREAM]) if i<15 else SEAGRASS,7)
    pivot("Armor",(0,0,1.476),"Body")
    pivot("Core",(0,-2.37,1.98),"Body")
    pivot("BackPlate",(0,1.865,1.69),"Armor")
    frameplate=P("Sea wall - star cover","Armor")
    weak=P("Sea wall - living pearl","Core")
    q=V((0,-2.37,1.98))
    weak.oval(q,(.37,.204,.342),EMBERS,21,11)
    ring(weak,q-Y*.069,-Y,.349,.043,GOLD,19)
    panel(frameplate,(0,-2.575,1.972),.751,.171,.723,STORM,.185,.481)
    raised(frameplate,(0,-2.682,1.98),-Y,.304,BRONZE,.062,SEA,18)
    for i in range(8):
        d=V((cos(i*pi/4),0,sin(i*pi/4)))
        wire(frameplate,[q-Y*.387,q-Y*.382+d*.119,q-Y*.374+d*(.249 if i%2==0 else .18)],
             [.019,.046,.006],LIGHT,7,1,Y)
    crystal(frameplate,q-Y*.334,q-Y*.439,.096,AQUA,9)
    for side,s in SIDES:
        pivot("Plate"+side,(1.912*s,0,1.48),"Armor")
        k=P("Sea wall - barnacle mosaic "+side,"Plate"+side)
        rear=P("Sea wall - rear bays "+side,"BackPlate")
        for j in range(9):
            u=-1.396+j*.3489
            x=s*spower(cos(u),.9)
            y=spower(sin(u),.89)
            p=V((2.343*x,2.573*y,1.423))
            n=V((x,y,.071)).normalized()
            a=Z.cross(n).normalized()
            b=n.cross(a).normalized()
            dst=rear if j>=7 else k
            shield(dst,p,n,a,b,.538,.373,pick(SCALE))
            p=p+n*.136
            for z in [-.194,.186]:
                for sign in [-1,1]:
                    dst.disk(p+a*.289*sign+b*z-n*.083,n,.035,.073,BRONZE,8)
            for i in range(2):
                seed=p+Z*.274+a*.361*(i-.5)-n*.233
                n2=V((x,y,.632)).normalized()
                shield(dst,seed,n2,a,n2.cross(a),.292,.389,pick(SCALE))
                if (i+j)%3:
                    crystal(dst,seed+n2*.076,seed+n2*rand(.226,.414),.113,AQUA,5)
                for k2 in range(3):
                    q0=seed+a*rand(-.164,.168)+Z*rand(-.062,.079)
                    dst.oval(q0+n2*.058,(.072,.082,.093),pick(IVY),7,5)
            if j in (0,4,7):
                anchor=V((p.x,p.y,1.325))
                ring(dst,anchor,n,.106,.023,BRONZE,16)
                for i in range(3):
                    dir=n if i%2==0 else a
                    ring(dst,anchor+Z*(-.151-i*.124),dir,(.076,.115),.019,COAL,13)


def shackle(bone,key,p):
    pivot(key,p,bone)
    k=P("Shackle - iron lock "+key,key)
    q=V(p)
    s=1 if q.x>0 else -1
    radius=.564 if key.startswith("Fore") else .55
    rows=k.loft([(q.z+offset,radius*scale,radius*.965*scale,q.x,q.y)
                 for offset,scale in [(-.182,.94),(-.157,1.),(-.081,1.),(-.053,.958),
                                      (.096,.954),(.113,1.002),(.161,1.02),(.184,.953)]],
                lambda i,j:COAL if j not in (1,5) else BRONZE,24)
    for j in [1,6]:
        k.rim(rows[j],.014,LIGHT)
    for j in range(12):
        a=tau*j/12.
        n=V((cos(a),sin(a),0))
        raised(k,q+n*radius*.954,n,.039,COAL,.039,GOLD,8)
    n=V((s*.818,-.574 if q.y<0 else .574,0)).normalized()
    a=Z.cross(n)
    c=q+n*.593
    raised(k,c,n,.23,STORM,.124,BRONZE,14)
    k.disk(c+n*.114,n,.17,.08,GOLD,14)
    k.disk(c+n*.161+Z*.027,n,.054,.019,INK,13)
    plate(k,[c+n*.167-Z*.089-a*.043,c+n*.167-Z*.089+a*.043,c+n*.167+Z*.027],n*.008,INK)
    for j in range(4):
        p1=c+n*.151+Z*.111*(1. if j<2 else -1.)+a*.128*(1 if j%2 else -1)
        k.disk(p1,n,.019,.018,EMBERS,8)
    ring(k,c+n*.045+Z*.226,n,.132,.03,GOLD,19)
    for j in range(4):
        ring(k,c-a*(.152+j*.137)-Z*(.091+j*.073),n if j%2 else Z,
             (.139,.081),.023,COAL,13)
    for j in range(3):
        v=q-n*.14+a*.543-Z*.126+a*rand(-.115,.132)
        crystal(k,v,v+Z*rand(.104,.177)+a*.102,.064,TOPAZ,6)


def turtle_legs():
    for side,s in SIDES:
        for fore in [True,False]:
            parent=("Fore" if fore else "Hind")+side
            lower=("Wrist" if fore else "Hock")+side
            lock=("ForeLock" if fore else "HindLock")+side
            y=-1 if fore else 1
            start=V((s*1.363,y*1.15,1.016))
            band=V(((2.04 if fore else 2.07)*s,-1.47 if fore else 1.34,.72 if fore else .68))
            ankle=band+V((s*.117,.119*y,-.189))
            pivot(parent,start,"Body")
            pivot(lower,ankle,parent)
            leg=P("Tortoise - folded leg "+parent,parent)
            foot=P("Tortoise - weatherproof foot "+lower,lower)
            wire(leg,[start,start.lerp(band,.593)+Z*.134,band,ankle],
                 [(.408,.366),(.508,.534),(.446,.43),(.381,.37)],PINE,18,3,Y)
            pad=ankle+V((s*.14,.06*y,0))
            foot.loft([(.002,.449,.46,pad.x,pad.y),(.051,.479,.509,pad.x,pad.y),
                       (.177,.496,.522,pad.x,pad.y),(.318,.46,.479,pad.x,pad.y),
                       (.469,.427,.461,ankle.x,ankle.y),(.621,.405,.401,ankle.x,ankle.y),
                       (.705,.331,.351,ankle.x,ankle.y)],MOSS,21,2,power=.83,
                      tint=lambda p,i,j:blend((.391,.48,.55),(1.,1.,1.),clamp(p.z*2.12)))
            for j in range(4):
                a=(j-1.5)*.462+.67
                n=V((s*cos(a),y*sin(a),0))
                v=V((pad.x,pad.y,.17))+n*.393
                wire(foot,[v,v+n*.155-Z*.038,v+n*.244-Z*.147],
                     [(.145,.106),(.121,.092),(.027,.023)],IVORY,11,3,Z)
                for h in range(2):
                    c=v+n*(.078-.062*h)+Z*(.112+.134*h)
                    foot.oval(c,(.121,.112,.079),PINE if h else OLIVE,9,5)
            shackle(parent,lock,band)


def turtle_face():
    pivot("Head",(0,-1.91,1.136),"Body")
    pivot("Jaw",(0,-2.813,.982),"Head")
    pivot("Blink",(0,-3.186,1.325),"Head")
    pivot("Tail",(0,2.016,.941),"Body")
    pivot("Tip",(0,2.695,.686),"Tail")
    neck=P("Tortoise - layered skin","Body")
    head=P("Tortoise - thoughtful face","Head")
    chin=P("Tortoise - keratin chin","Jaw")
    eyes=P("Tortoise - twelve winters","Blink")
    wire(neck,[(0,-1.606,.941),(0,-1.955,1.033),(0,-2.44,1.112),(0,-2.793,1.115)],
         [(.646,.46),(.616,.432),(.539,.379),(.503,.361)],PINE,22,3,X)
    for j in range(5):
        ring(neck,(0,-1.978-j*.138,1.039+j*.021),(.0,-1,.13),(.604-.011*j,.427-.009*j),
             .048,MOSS if j%2 else OLIVE,23)
    body_loft(head,[(-3.747,1.036,.132,.119),(-3.596,1.157,.451,.246),(-3.352,1.229,.591,.342),
                    (-3.044,1.24,.696,.456),(-2.779,1.265,.649,.471),
                    (-2.562,1.261,.539,.359),(-2.441,1.147,.364,.241)],PINE,28,3,.835)
    body_loft(chin,[(-3.64,.962,.191,.059),(-3.512,.927,.436,.111),
                    (-3.207,.869,.581,.195),(-2.893,.873,.606,.228),
                    (-2.641,.884,.453,.174)],SAND,24,3,.914)
    for side,s in SIDES:
        p=V((s*.542,-3.327,1.354))
        n=V((.71*s,-.744,.014)).normalized()
        head.oval(p,(.213,.172,.217),MOSS,17,8)
        ring(head,p+n*.137,n,.149,.036,OLIVE,24)
        eye(eyes,p+n*.158,n,.129,"Eye_Pool_258C83",1.039)
        wire(head,[(s*.293,-3.519,1.434),(s*.487,-3.456,1.536),(s*.659,-3.316,1.582),
                   (.826*s,-3.184,1.531)],[(.041,.051),(.091,.081),(.072,.071),(.001,.001)],CREAM,10,3,Z)
        for i in range(4):
            p=V((s*(.641+.016*sin(i)), -3.121+.128*i,1.272))
            d=V((s,0,.178)).normalized()
            shield(head,p,d,Z.cross(d),Z,.091,.099,pick([MOSS,OLIVE,SEA]))
        for i in range(7):
            p=V((.58*s,-3.336+.087*i,1.082))
            q=p+V((s*.11,.12,-.197-.132*sin(i*2.34)**2))
            tuft(head,p,q,.094,.043,MOSS if i%2 else PINE,s*X,.162)
        head.oval((s*.179,-3.688,1.139),(.068,.047,.041),INK,10,6,(.54,.0,s*.38))
        wire(head,[(s*.123,-3.698,1.156),(.183*s,-3.682,1.181),(.226*s,-3.649,1.164)],
             [.015,.027,.009],OLIVE,7,2,Z)
        wire(chin,[(.02*s,-3.7,1.003),(.346*s,-3.58,.998),(.548*s,-3.354,1.044),(.625*s,-3.17,1.059)],
             [.008,.017,.019,.006],GILL,6,3,Z)
        for j in range(3):
            q=V((s*(.082+j*.069),-3.354+j*.082,1.571+j*.036))
            head.oval(q,(.106,.142,.044),MOSS if j%2 else SLATE,10,5)
    tail=P("Tortoise - ridgeback tail","Tail")
    last=P("Tortoise - tail tip","Tip")
    wire(tail,[(0,2.017,.898),(0,2.438,.789),(0,2.708,.685)],
         [(.379,.337),(.232,.277),(.191,.134)],PINE,16,3,X)
    wire(last,[(0,2.539,.764),(.0,2.861,.609),(.243,3.282,.467)],
         [(.206,.214),(.166,.154),(.015,.022)],MOSS,16,4,X)
    for j in range(6):
        p=V((.017*j,2.629+j*.083,.891-.049*j))
        crystal(last,p-Z*.096,p+Z*(.209-.02*j)+Y*.091,.078,AQUA)


def platform():
    pivot("Platform",(0,0,2.55),"Body")
    deck=P("Causeway - level salvage platform","Platform")
    panel(deck,(0,0,2.517),4.296,4.69,.052,KNOT,.104,.09,28)
    for j in range(18):
        y=(j-8.5)*4.7/18.
        panel(deck,(0,y,2.492),4.30,4.7/18.-.006,.116,pick(DECKS[1:]),.138,.19,24)
        for s in [-1.,1.]:
            knot(deck,(s*1.996,y,2.551),Z,.018)
    for s in [-1.,1.]:
        beam(deck,(1.823*s,-2.36,2.343),(1.823*s,2.36,2.343),.209,.192,BARK)
        beam(deck,(-2.177,2.236*s,2.288),(2.177,2.236*s,2.288),.17,.154,DARKWOOD)
        for x in [-1.984,-.681,.681,1.984]:
            panel(deck,(x,2.343*s,2.397),.108,.07,.283,STORM)
            raised(deck,(x,2.397*s,2.411),Y*s,.031,BRONZE,.014,LIGHT)
    rail=P("Causeway - weathered ropes, stanchions and knotted ladders","Platform")
    for side,s in SIDES:
        for j,y in enumerate([-2.21,-1.22,.294,1.293,2.206]):
            x=2.051*s
            z=2.55
            panel(rail,(x,y,z+.346),.138,.147,.852,pick(DECKS))
            panel(rail,(x,y,z+.737),.174,.182,.098,PATINA)
            raised(rail,(x,y,z+.783),Z,.066,GOLD,.016,BRONZE,8)
            for h in range(3):
                ring(rail,(x,y,z+.529+h*.032),Z,.102,.018,BRIDLE,12)
            if not j:
                continue
            prev=[-2.21,-1.22,.294,1.293,2.206][j-1]
            for f in [.0,.264]:
                c=z+.578-f
                wire(rail,[(x,prev,c),(x,(prev+y)*.5,c-.126),(x,y,c)],.022,BRIDLE,7,4,X)
        center=s*1.36
        for dx in [-.289,.289]:
            p=V((center+dx,-2.389,2.546))
            q=V((center+dx,-2.722,.232))
            wire(rail,[p,p.lerp(q,.5)-Y*.038,q],.038,BRIDLE,9,4,X)
            wire(rail,[p+Y*.201,p-Z*.012,p-Z*.29-Y*.047],.046,BRONZE,7,2,X)
        for j in range(8):
            c=V((center,-2.445-.034*j,2.343-.27*j))
            beam(rail,c-X*.337,c+X*.337,.064,.094,pick(DECKS),Z)
            for dx in [-.289,.289]:
                ring(rail,c+X*dx,X,.057,.013,DARKWOOD,10,5)
        for j in range(6):
            p=V((s*(1.747+rand(-.134,.139)),1.786+rand(-.226,.226),2.526))
            crystal(deck,p,p+V((.036*s,.024,rand(.139,.385))),.09,AQUA)
    inlay=P("Causeway - tide compass","Platform")
    center=V((0,-1.201,2.556))
    ring(inlay,center,Z,.416,.011,STORM,48,5)
    ring(inlay,center,Z,.441,.0041,LIGHT,48,4)
    inlay.disk(center,Z,.118,.006,BRONZE,19)
    for i in range(8):
        n=V((cos(i*pi/4),sin(i*pi/4),0))
        cross=Z.cross(n)
        p=center+n*.059
        q=center+n*(.387 if not i%2 else .267)
        for f in [-1.,1.]:
            plate(inlay,[p,q,p+n*.113+cross*.077*f],Z*.0033,LIGHT if f>0 else SEA)
    raised(inlay,center+Z*.005,Z,.077,GOLD,.008,SEAGRASS,16)
    # The far guardrail is interrupted by the ruin.
    beam(rail,(-2.128,2.188,3.184),(2.131,2.188,3.184),.079,.123,LEATHER)


def ruin():
    pivot("House",(0,1.11,2.55),"Platform")
    k=P("Pilgrim inn - split timber and hand-laid plaster","House")
    plaster="Plaster_Daisy_E7C58D"
    navy="Paint_Depth_275564"
    for i in range(8):
        panel(k,((i-3.5)*.307,.313,2.712),.302,.252,.333,pick([SLATE,SEA,SHELL]),.217)
    panel(k,(0,1.119,3.519),2.448,1.683,1.907,plaster,.181,.17,28)
    for s in [-1.,1.]:
        for h in [-1.,1.]:
            x=s*1.169
            y=1.11+h*.841
            beam(k,(x,y,2.565),(x,y,4.518),.151,.138,DARKWOOD,X)
            beam(k,(s*1.114,y,3.924),(s*.698,y,4.416),.094,.121,BARK,Y)
            knot(k,(x,y+h*.095,3.882),Y*h)
        beam(k,(s*1.229,.225,2.887),(s*1.229,1.966,2.887),.105,.092,DARKWOOD)
        beam(k,(s*1.218,.221,4.371),(s*1.218,1.936,4.371),.106,.107,BARK)
        beam(k,(-1.293,1.11+s*.866,4.354),(1.272,1.11+s*.866,4.354),.13,.132,BARK)
        plate(k,[(-1.23,1.11+s*.83,4.403),(1.23,1.11+s*.83,4.403),
                 (0,1.11+s*.83,5.216)],(0,.061*s,0),plaster)
        for j in range(4):
            z=3.212+.21*j
            panel(k,(s*1.232,1.045,z),.047,.803,.196,pick([STORM,COCOA]),.08)
        for j in [-1.,1.]:
            beam(k,(s*1.275,1.046+.429*j,3.021),(s*1.275,1.046+.429*j,3.971),.073,.097,OAK,X)
            beam(k,(s*1.276,.624,3.488+.454*j),(s*1.276,1.471,3.488+.454*j),.079,.094,BARK,X)
        beam(k,(s*1.291,.644,3.087),(s*1.291,1.433,3.752),.046,.114,GROUND,X)
        for j in range(6):
            height=2.848+.213*j
            panel(k,(s*.857,.238,height),.377,.083,.203,
                  pick([navy,COAL,STORM,BRONZE]),.109)
        beam(k,(s*1.067,.16,3.019),(s*.638,.174,3.684),.031,.099,GROUND,Y)
        beam(k,(s*.638,.158,3.45),(s*1.081,.17,3.929),.033,.081,BARK,Y)
    for j in range(7):
        x=(j-3)*.126
        h=1.294+sqrt(max(.0,.404**2-x*x))
        panel(k,(x,.189,2.564+.5*h),.121,.101,h,navy,.087,.29)
    for s in [-1.,1.]:
        beam(k,(s*.479,.151,2.561),(s*.479,.151,3.887),.129,.161,DARKWOOD,X)
    wire(k,[(.479*cos(j*pi/22),.148,3.867+.429*sin(j*pi/22)) for j in range(23)],.074,BARK,9,1,Y)
    for z in [2.71,3.43]:
        beam(k,(-.478,.11,z),(.42,.109,z),.076,.061,OAK)
    raised(k,(.313,.062,3.291),-Y,.077,BRONZE,.044,LIGHT)
    ring(k,(0,.083,3.855),Y,.139,.0164,GOLD,17)
    # A tiny sandbank moth emblem over the lintel.
    for s in [-1.,1.]:
        tuft(k,(0,.081,3.846),(.135*s,.083,3.942),.046,.014,LIGHT,-Y)
        tuft(k,(0,.081,3.846),(.127*s,.083,3.789),.037,.018,GOLD,-Y)
    k.oval((0,.036,3.851),(.035,.042,.063),EMBERS,10,5)
    roof=P("Pilgrim inn - sagging shingled roof and moss","House")
    for side,s in SIDES:
        def atop(x,y):
            return V((s*x,y,5.274-.882*abs(x)**.812+.188*x*x+.094*sin(y*2.4)))
        for j in range(12):
            y=-.013+.198*j
            path=[atop(x*.183,y) for x in range(9)]
            for q,v in zip(path,path[1:]):
                beam(roof,q,v,.216,.109,BARK,Y)
            for i in range(6):
                x=.017+i*.221
                if s<0 and 4<=j<=6 and 2<=i<=4:
                    continue
                a=atop(x,y)+Z*(.161-.014*i)
                b=atop(x+.309,y)+Z*(.126-.014*i)
                beam(roof,a,b,.194,.072,pick(["Tile_993D26","Tile_B5522B","Tile_9E5639","Tile_734956"]),Y)
                if rand(0,1)<.3:
                    roof.oval(b+Z*.049,(.089,.126,.039),pick(IVY),8,4)
        for yy in [-.139,2.292]:
            pts=[atop(j*.193,yy) for j in range(9)]
            wire(roof,pts,.091,OAK,9,2,Y)
            for i in range(2):
                beam(roof,pts[i+3],pts[i+3]-X*s*.122-Z*.249,.073,.063,HONEY,Y)
    wire(roof,[V((0,y,5.362+.094*sin(y*2.4))) for y in [-.125,.432,.974,1.533,2.283]],
         .116,BRONZE,10,2,X)
    # Clay chimney with a weather pointer and pennant.
    for i in range(7):
        panel(roof,(.72,1.606,4.752+.111*i),.362,.327,.108,pick([BRONZE,BARK,SCRAP]),.18)
    panel(roof,(.72,1.606,5.517),.441,.443,.113,SLATE)
    panel(roof,(.72,1.606,5.579),.287,.306,.016,INK)
    for i in range(9):
        a=i*tau/9
        p=V((.809*cos(a),.198,4.261+.281*sin(a)))
        q=p+V((.109,-.071,-.823-.417*sin(i*3.29)**2))
        wire(roof,[p,p.lerp(q,.5)+X*.069,q],[.023,.016,.004],MOSS,6,3,X)
        for j in range(8):
            v=p.lerp(q,j/8)+X*.074*sin(j*.346)
            tuft(roof,v,v+V((.092*(-1 if j%2 else 1),-.038,-.119)),.047,.014,pick(IVY),-Y,.098,6)
    pivot("Banner",(0,.082,5.339),"House")
    flag=P("Pilgrim inn - torn pennant","Banner")
    wire(flag,[(0,.082,5.331),(0,.082,6.276)],.025,BRONZE,9,1)
    flag.oval((0,.082,6.286),(.061,.061,.073),GOLD,11,5)
    for j in range(3):
        pts=[V((.019+.096*i,.082+.079*sin(i*.747+j*.184),6.19-.1*j-.088*sin(.35*i))) for i in range(8-j)]
        for p,q in zip(pts,pts[1:]):
            plate(flag,[p,q,q-Z*.101,p-Z*.101],(.0,-.006,0),SCARLET if j!=1 else CARMINE)


def generate(name):
    pivot("Body",(0,0,1.123))
    carapace()
    turtle_legs()
    turtle_face()
    platform()
    ruin()
