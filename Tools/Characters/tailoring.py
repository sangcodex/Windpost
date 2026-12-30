"""Shaped waxed coats, panel linings, knitted stockings and stitched walking boots."""
from portrait import *


ROLES = {
    "Courier":("204960","2F6377","153247","D73930","8F232C","E4553B","443446"),
    "Florist":("44776D","5C9B82","284855","EDB447","A04E32","F8D876","654152"),
    "Baker":("A64331","D17041","762D2F","254C59","243747","449497","533A32"),
    "Keeper":("40523C","637843","253D34","C24A27","893326","E37F41","353032"),
}
SHOE = "Leather_Roasted_6A3B26"
TAN = "Leather_Saddle_A96235"
WALNUT = "Leather_Walnut_452320"
PIPING = "Leather_Edge_D29356"
SOLE = "Leather_Sole_301F25"
THREAD = "Fabric_Wax_EDBE77"


def palette(role):
    return tuple('Fabric_'+k+'_'+val for k,val in zip(
        ['Jacket','Facings','Trim','Wrap','Shadow','Edge','Wool'], ROLES[role]))


def button(part, p, n, r=.014, center=LIGHT, inset=True):
    c,d = V(p),V(n).normalized()
    part.disk(c,d,r,.006,"Brass_Patina_9D6128",12)
    part.disk(c+d*.003,d,r*.85,.004,GOLD,12)
    if inset:
        part.disk(c+d*.005,d,r*.42,.003,center,9)


def buckle(part,pos,sx,sy,mat=GOLD,side=X,up=Z,radius=.0035):
    ring=ellipse(pos,(sx,sy),16,side,up,.38)
    part.rim(ring,radius,mat,6)
    p=V(pos)
    part.sweep([p-up*sy,p+up*sy*.15],radius*.72,mat,6,1)


def line_weight(x,w):
    return exp(-(x/w)**2)


def coat(role):
    body,edge,trim,wrap,shadow,accent,pants=palette(role)
    piece=Part("Coat - pleated flared panels","Spine")
    a=1.19 if role=="Florist" else (1.11 if role=="Keeper" else 1.)
    extra=.18 if role=="Florist" else (.066 if role=="Keeper" else .0)
    def fabric(p,angle):
        x,y,z=p
        h=clamp((.79-z)/.36)
        back=clamp(sin(angle))
        fold=.42*sin(angle*9.4+z*4)+.56*cos(angle*12.-z*1.7)+.32*cos(angle*17.)
        flare=1.+h*(.035+.069*back)*fold+.014*sin(z*65.+angle*4.)*exp(-((z-.755)/.06)**2)
        rear=(.064*back+.018*sin(angle*5.3+.4)+extra)*h*h
        if role not in ("Florist","Keeper"):
            rear-=max(0.,.043-abs(x))*h*h*.45
        return V((x*flare,y*flare+.025*back*h,z-rear))
    def dyes(p,i,j):
        a=tau*i/48
        occlusion=.2*clamp((.67-p.z)/.23)*(.5+.5*cos(a*12+1.12))+.10*max(0,-sin(a+1.))
        return (1-occlusion,1-occlusion,1-occlusion)
    sections=[(.455,.229*a,.154),(.463,.235*a,.16),(.478,.234*a,.16),
              (.534,.218*a,.149),(.62,.19*a,.136),(.715,.16,.118),(.739,.156,.116),
              (.769,.166,.12),(.836,.182,.13),(.904,.193,.126),(.936,.187,.123),
              (.965,.149,.111),(.99,.103,.096),(.995,.085,.075)]
    # Two hinged skirts let the wool follow a lifted thigh without stretching the torso.
    lower=sections[:5]+[(.651,.181*a,.129),(.67,.171*a,.124),(.682,.162*a,.121)]
    upper=[(.641,.181*a,.132),(.647,.184*a,.136),(.659,.181*a,.131)]+sections[5:]
    fabric_rows=piece.loft(upper,body,n=48,steps=2,power=.9,warp=fabric,tint=dyes)
    lining=Part("Coat - piping and sunburst embroidery","Spine")
    lining.rim(fabric_rows[2],.0021,trim,6)
    for j in (0,7,12,17,24,31,41):
        seam=[row[j] for row in fabric_rows[2:-5]]
        lining.sweep(seam,.0021,trim,5,1,Z)
    seam=[row[36] for row in fabric_rows[2:-3]]
    for dx,col,r in [(.024,trim,.003),(.018,edge,.0016),(-.019,trim,.002)]:
        lining.sweep([p+V((dx,-.004,0)) for p in seam],r,col,6,1,X)
    lining.stitch([p+V((.013,-.004,0)) for p in seam],THREAD,.013,.00086)
    for side,s in [("L",-1.),("R",1.)]:
        skirt=Part("Coat - split riding skirt "+side,"Coat"+side)
        rows=[]
        for z,w,d in interpolate(lower,2):
            row=[]
            for j in range(27):
                u=(12 if s<0 else 36)+j-1
                angle=tau*u/48.
                p=V((w*spower(cos(angle),.9),d*spower(sin(angle),.9),z))
                if j==0 or j==26:
                    p.x*=.37
                p=fabric(p,angle)
                if s<0:
                    p.y*=1.-.027*line_weight(p.x,.035)
                row.append(p)
            rows.append(row)
        skirt.skin(rows,body,closed=False,cap=False,tint=dyes)
        inner=[[(p.x*.96,p.y*.95,p.z+.003) for p in row] for row in rows]
        skirt.skin(inner[::-1],trim,closed=False,cap=False)
        skirt.skin([inner[0],rows[0]],trim,closed=False,cap=False)
        for j in [0,-1]:
            skirt.skin([[row[j] for row in rows],[row[j] for row in inner]],trim,closed=False,cap=False)
        skirt.sweep(rows[2],.0052,trim,5,1,Z)
        skirt.sweep(rows[4],.0026,edge,5,1,Z)
        skirt.stitch(rows[3],THREAD,.013,.00099)
        for j in [0,6,13,20,26]:
            skirt.sweep([row[j] for row in rows[2:]],.002,trim,5,1,X)
        for y,z in [(-.139,.601),(-.149,.517)]:
            button(skirt,(.048*s,y+.001,z),(.13*s,-1.,-.09),.0115)
    # Folded hunting cape.
    cape=Part("Rain cape - bias cut shoulder blades","Spine")
    def shoulders(p,angle):
        return V((p.x,p.y,p.z-.037*clamp(sin(angle))+.013*cos(4*angle)))
    capecolor=edge if role in ("Courier","Keeper") else body
    rows=cape.loft([(.867,.204,.138),(.874,.208,.142),(.89,.214,.142),
                    (.937,.207,.136),(.975,.165,.116),(.994,.119,.105),(.999,.086,.076)],
                    capecolor,n=30,steps=2,warp=shoulders)
    cape.rim(rows[2],.0042,trim,6)
    cape.rim(rows[3],.0018,THREAD,5)
    cape.oval((0,0,1.001),(.087,.081,.069),"Skin_Neck_"+FACE[role][0],14,8)
    for s in [-1.,1.]:
        for y,z in [(-.125,.816),(-.119,.756),(-.121,.688)]:
            button(lining,(.048*s,y+.001,z),(.13*s,-1.,-.09),.0115)
        # True turned pocket welts with triangular buttoned flaps.
        flap=[(.115*s,-.119,.662),(.151*s,-.091,.679),(.18*s,-.043,.689)]
        lining.sweep(flap,[(.007,.003),(.019,.005),(.012,.004)],edge,8,3,Z)
        lining.sweep([V(p)-Z*.011-Y*.002 for p in flap],.0024,trim,5,3,Z)
        button(lining,(.15*s,-.097,.679),(.54*s,-1,.06),.009)
    if role in ("Baker","Florist"):
        return
    collar=Part("Underlap - collar darts","Spine")
    for s in [-1.,1.]:
        c=[(.086*s,-.12,.981),(.108*s,-.127,.925),(.059*s,-.144,.882),(.031*s,-.144,.851)]
        collar.sweep(c,[(.019,.009),(.026,.009),(.008,.007),(.001,.001)],trim,9,3,X)
        collar.sweep([V(p)-Y*.006 for p in c],[.0018,.0022,.002,.0003],edge,5,3,Z)
    if role=="Keeper":
        strap=Part("Waist strap","Spine")
        rows=strap.loft([(.704,.163,.123),(.707,.167,.127),(.75,.166,.125),(.754,.161,.123)],SHOE,
                        28,power=.9)
        strap.rim(rows[1],.0023,TAN)
        strap.rim(rows[2],.0023,TAN)
        buckle(strap,(0,-.131,.728),.038,.025)


def scarf(role):
    body,edge,trim,wrap,shadow,accent,pants=palette(role)
    scarf=Part("Wool - wrapped collar and rolled edge","Spine")
    def wave(p,u):
        a=sin(u*2.0+.26)+.47*sin(u*3.-2.)
        return V((p.x,p.y,p.z+.015*a+.01*sin(u+.8)))
    rows=scarf.loft([(.965,.106,.109),(.973,.154,.128),(.984,.173,.141),
                     (1.004,.173,.136),(1.01,.158,.132),(1.028,.174,.132),
                     (1.045,.163,.122),(1.055,.137,.098),(1.052,.099,.082)],
                    wrap,32,steps=2,warp=wave)
    scarf.rim(rows[8],.0041,shadow,6)
    scarf.rim(rows[4],.0036,accent,6)
    scarf.rim(rows[-5],.0045,accent,6)
    scarf.oval((.116,.126,1.027),(.056,.061,.052),wrap,14,7,(.03,-.39,.12),.78)
    for s in [-1.,1.]:
        scarf.sweep([(.104,.087,1.05),(.125,.125,1.063),(.129+s*.013,.173,1.034)],
                    [.005,.007,.003],accent if s==1 else shadow,6)
    if role=="Keeper":
        for j in range(14):
            a=tau*j/14.
            scarf.sweep([(.158*cos(a),.134*sin(a),.984),
                         (.172*cos(a),.14*sin(a),1.001),
                         (.155*cos(a),.137*sin(a),1.024)],.0022,accent,5,2,X)
        return
    tails=Part("Wool - twin windblown tails and fringes","Scarf")
    for back in [0,1]:
        reach=.624 if not back else .453
        if role=="Baker":
            reach*=.319
        if role=="Florist":
            reach*=.47
        strips=[]
        for i in range(30):
            u=i/29.
            cx=.119+u*(.438 if not back else .267)+sin(u*4.6)*.036
            if role=="Baker":
                cx=.08+u*.093*(1-2*back)
            if role=="Florist":
                cx=.121+u*.162*(1-2*back)
            cy=.131+u*reach
            z=1.027+(.125 if not back else .056)*sin(u*6.5-1.18)*u**.5-.123*back*u
            if role=="Florist":
                z-=.346*u
            if role=="Baker":
                z-=.155*u
            roll=.42*sin(u*8.1+.5)+.25*back
            half=.029+.036*sin(u*pi*.62)
            loop=[]
            for j in range(16):
                a=tau*j/16
                v=spower(sin(a),.68)
                h=(spower(cos(a),.43)*.0047+.0053*cos(6.*v-3.*u))
                loop.append(V((cx+v*half*sin(roll)+h*cos(roll),
                               cy+v*v*.021*u*u,
                               z+v*half*cos(roll)-h*sin(roll))))
            # The section is ordered for the +Y longitudinal normal.
            strips.append(loop[::-1])
        tails.skin(strips,lambda i,j: accent if j in [23,26] else (shadow if j in [22,27] else wrap))
        for j in [3,11]:
            tails.sweep([row[j] for row in strips],.0026,accent,5,1,X)
        for j in range(7):
            p=strips[-1][j+4]
            tails.sweep([p,p+V((.009,.033,.009)),p+V((.014,.047+.009*sin(j*2),.016+.012*sin(j)))],
                        [.005,.004,.001],wrap if j%2 else accent,5,2,Z)
        if not back:
            # Fine angled chevrons immediately before the fringe.
            for t in [19,20]:
                for j in range(1,4):
                    v=strips[t][j-1]
                    w=strips[t][j]
                    tails.sweep([v,w],.0018,THREAD,5,1,Y)


def hand(role,side,s):
    bone="Hand"+side
    skin="Skin_Honey_"+FACE[role][0]
    glove=role=="Courier" or role=="Keeper"
    base=SHOE if glove else skin
    k=Part("Glove - "+side if glove else "Fingers - "+side,bone)
    k.loft([(.51,.022,.029,.234*s,-.095),(.52,.035,.048,.235*s,-.097),
            (.551,.037,.052,.238*s,-.096),(.578,.033,.04,.236*s,-.079),
            (.602,.025,.032,.233*s,-.073)],base,n=12,steps=2)
    for j in range(4):
        length=[.05,.065,.064,.05][j]
        start=V((s*.236,-.136+j*.025,.53))
        middle=start+V((s*.008,.0,-length*.66))
        tip=start+V((-s*.006,.0,-length))
        k.sweep([start,middle,tip,tip-X*s*.005],
                [(.025,.014),(.019,.013),(.014,.012),(.003,.004)],base,9,2,X)
        if glove:
            k.sweep([start+V((.024*s,.002,0)),middle+V((.017*s,.002,.0))],
                    [.0018,.0006],TAN,4,1)
    k.sweep([(.226*s,-.114,.559),(.211*s,-.136,.549),(.195*s,-.146,.528),(.196*s,-.142,.512)],
            [.023,.023,.019,.008],base,10,2,X)
    if glove:
        k.sweep([(.264*s,-.059,.58),(.27*s,-.089,.584),(.266*s,-.119,.577)],
                .003,TAN,6,2,Z)
        button(k,(.272*s,-.094,.581),(s,-.1,.1),.0085)


def limbs(role):
    body,edge,trim,wrap,shadow,accent,pants=palette(role)
    for side,s in [("L",-1.),("R",1.)]:
        arm=Part("Wool - gathered sleeve "+side,"Arm"+side)
        fore=Part("Wool - gauntlet cuff "+side,"Elbow"+side)
        def folds(p,a):
            u=sin(a*4.+p.z*12.)*.0046
            return V((p.x+u*cos(a),p.y+u*sin(a),p.z+.0056*sin(a*2+p.z*13.)))
        arm.loft([(.73,.043,.049,.236*s,-.001),(.749,.059,.061,.237*s,0),
                  (.761,.062,.062,.236*s,0),(.773,.058,.064,.234*s,.004),
                  (.784,.064,.065,.232*s,.005),(.82,.067,.068,.217*s,.005),
                  (.88,.077,.077,.194*s,0),(.915,.077,.075,.181*s,.003),
                  (.939,.069,.062,.171*s,.002),(.955,.046,.045,.164*s,0),(.96,.012,.018,.162*s,.001)],
                 body,n=16,steps=2,warp=folds)
        arm.sweep([(.245*s,.016,.913),(.267*s,.019,.868),(.288*s,.023,.813),(.295*s,.012,.755)],
                  [.001,.0025,.0023,.001],edge,6,3,Y)
        fore.loft([(.586,.035,.045,.233*s,-.077),(.603,.052,.061,.234*s,-.069),
                   (.639,.054,.061,.238*s,-.051),(.665,.062,.061,.239*s,-.039),
                   (.682,.059,.06,.239*s,-.035),(.698,.063,.064,.239*s,-.026),
                   (.721,.06,.063,.237*s,-.017),(.739,.064,.068,.235*s,-.008),
                   (.763,.056,.057,.235*s,-.002),(.793,.031,.036,.235*s,.003)],
                  body,n=16,steps=2,warp=folds)
        def cuff(p,a):
            return V((p.x,p.y,p.z-.34*(p.y+.063)))
        rows=fore.loft([(.578,.053,.049,.234*s,-.071),(.585,.062,.06,.234*s,-.07),
                        (.625,.071,.069,.237*s,-.052),(.64,.071,.069,.238*s,-.048),
                        (.646,.069,.065,.238*s,-.046)],trim,18,steps=1,warp=cuff)
        fore.rim(rows[1],.003,edge,5)
        fore.rim(rows[3],.0024,THREAD,5)
        button(fore,(.293*s,-.073,.615),(s,-.28,-.19),.011)
        hand(role,side,s)
        thigh=Part("Breeches - "+side,"Leg"+side)
        shin=Part("Stocking - "+side,"Knee"+side)
        thigh.loft([(.305,.051,.054,.109*s,-.012),(.323,.068,.065,.109*s,-.011),
                    (.335,.074,.077,.111*s,-.008),(.343,.071,.071,.112*s,-.011),
                    (.363,.081,.086,.112*s,-.009),(.377,.087,.089,.113*s,-.009),
                    (.43,.079,.082,.108*s,-.003),(.55,.077,.079,.103*s,-.002),(.606,.067,.068,.102*s,0)],
                   pants,n=16,steps=2,warp=folds)
        hem=thigh.loft([(.305,.06,.064,.109*s,-.012),(.309,.068,.068,.109*s,-.012),
                        (.331,.073,.073,.111*s,-.012),(.337,.066,.068,.111*s,-.012)],
                       trim,16)
        thigh.rim(hem[1],.0026,edge)
        knit=shin.loft([(.128,.049,.044,.118*s,.006),(.163,.05,.052,.116*s,.002),
                        (.192,.051,.049,.115*s,.001),(.209,.055,.053,.115*s,.002),
                        (.226,.057,.055,.114*s,0),(.254,.059,.055,.112*s,-.005),
                        (.285,.057,.053,.111*s,-.012),(.314,.058,.053,.11*s,-.012),
                        (.351,.056,.052,.109*s,-.011)],COTTON,16,steps=1)
        for row in [knit[5],knit[6]]:
            shin.rim(row,.0035,wrap,5)
        for j in range(0,16,2):
            shin.sweep([row[j] for row in knit[2:8]],.0015,"Fabric_Knit_C29E81",4,1,Y)
        boot(role,side,s)


def boot(role,side,s):
    def move(p):
        return V((p.x+s*.118-p.y*s*.057,p.y,p.z))
    boot=Part("Boot - cut vamp and welt "+side,"Foot"+side,move)
    def toe(p,a):
        return V((p.x*(1.-sin(a)*.105),p.y,p.z))
    boot.loft([(.001,.067,.121,0,-.039),(.007,.076,.131,0,-.039),
               (.026,.078,.134,0,-.039),(.031,.074,.132,0,-.039)],SOLE,24,power=.72,warp=toe)
    upper=boot.loft([(.028,.073,.128,0,-.039),(.033,.077,.129,0,-.038),
                     (.049,.076,.127,0,-.037),(.069,.074,.123,0,-.034),
                     (.083,.071,.112,0,-.027),(.096,.069,.09,0,-.01),
                     (.111,.067,.072,0,.003),(.139,.068,.067,0,.003),
                     (.153,.066,.065,0,.005),(.172,.071,.069,0,.006),
                     (.192,.071,.068,0,.004)],SHOE,24,2,.84,toe)
    boot.rim(upper[3],.0037,PIPING,5)
    boot.rim(upper[13],.0027,TAN,5)
    boot.sweep([(-.073,-.075,.044),(-.051,-.086,.089),(0,-.088,.098),
                (.051,-.086,.089),(.073,-.075,.044)],.0026,TAN,6,3,Y)
    rows=boot.loft([(.155,.071,.069,.0,.005),(.161,.077,.075,.0,.004),
                    (.199,.078,.072,.0,.003),(.205,.072,.07,.0,.003)],TAN,20)
    boot.rim(rows[1],.0035,WALNUT)
    boot.rim(rows[2],.0032,PIPING)
    belt=boot.loft([(.116,.067,.078,.0,-.003),(.12,.071,.079,.0,-.003),
                    (.147,.074,.076,0,-.003),(.151,.07,.071,0,-.003)],WALNUT,20)
    boot.rim(belt[2],.0016,PIPING)
    buckle(boot,(.073*s,-.018,.133),.023,.016,GOLD,Y,Z,.0039)
    for t in [-.012,.026]:
        button(boot,(.076*s,t,.181),(s,0,0),.0065,inset=False)
    for i in range(2):
        z=.099+.013*i
        y=-.087+.008*i
        boot.sweep([(-.036,y+.007,z),(.0,y-.003,z+.005),(.036,y+.008,z)],
                   .0028,TAN,5,2,Z)
    if role=="Keeper":
        rows=boot.loft([(.176,.071,.068,0,.003),(.202,.073,.069,0,.003),
                        (.251,.075,.068,0,-.003),(.284,.077,.072,0,-.007),
                        (.29,.071,.066,0,-.007)],WALNUT,21)
        boot.rim(rows[3],.0057,TAN,6)
        button(boot,(.075*s,-.019,.255),(s,-.1,0),.0092)
    if role=="Florist":
        from insignia import rose
        rose(boot,(0,-.083,.11),.028,shade="Fabric_Linen_FFD17F",hi=COTTON,axis=-Y+Z*.7)
    for j in range(5):
        y=-.126+.045*j
        boot.loft([(.0002,.047,.012,0,y),(.005,.057,.013,0,y)],SOLE,10,power=.6)


def outfit(role):
    coat(role)
    limbs(role)
    scarf(role)
