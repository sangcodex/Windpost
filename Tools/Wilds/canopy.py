"""Articulated woodland quadrupeds, each cut from its own silhouette and markings."""
from forms import *
from carapace import TOPAZ

SNOUT="Leather_Nose_241B25"
TONGUE="Skin_Tongue_D16969"
EAR="Skin_InnerEar_DF8E72"
BOAR="Fur_Hide_843E28"
MONO="Fur_Ash_30303B"
BLACKFUR="Fur_Tips_322427"
DARKMANE="Fur_Chestnut_542926"
AMBER="Eye_Cinder_F69837"
WHITE="Fur_White_FFFBF1"
BLACKPAD="Leather_Pad_433033"
ICE=("Ceramic_Tundra_5184AF","Ceramic_Sky_8FC4DB","Eye_Frost_B4E8F7","Eye_Ice_F1FFFF")
BONE="Matte_Tusk_FFE7B4"


def size_all(factors):
    def resize(xyz):
        x,y,z=xyz
        return V((x*factors[0],y*factors[1],z*factors[2]))
    for part in PARTS:
        part.verts=[tuple(resize(p)) for p in part.verts]
    for key,(obj,p) in list(PIVOTS.items()):
        obj.location=resize(obj.location)
        PIVOTS[key]=(obj,resize(p))


def animal_rig(root,neck,chin,eye_h,hip,front,rear,tip,ear):
    pivot("Body",root)
    pivot("Head",neck,"Body")
    pivot("Jaw",chin,"Head")
    pivot("Blink",eye_h,"Head")
    pivot("Tail",hip,"Body")
    pivot("Tip",tip,"Tail")
    for side,s in SIDES:
        for key,seq in [("Fore",front),("Hind",rear)]:
            point,joint=seq
            pivot(key+side,(point[0]*s,*point[1:]),"Body")
            pivot(("Wrist" if key=="Fore" else "Hock")+side,(joint[0]*s,*joint[1:]),key+side)
        pivot("Ear"+side,(ear[0]*s,*ear[1:]),"Head")


def boar():
    animal_rig((0,0,.51),(0,-.433,.626),(0,-.655,.48),(0,-.741,.664),(0,.551,.609),
               ((.16,-.302,.551),(.167,-.29,.208)),((.181,.306,.524),(.206,.477,.219)),
               (.033,.737,.54),(.176,-.53,.77))
    body=P("Razorback - swaying amber hide","Body")
    shape=[(-.563,.609,.102,.131),(-.512,.592,.215,.273),(-.389,.601,.287,.351),
           (-.24,.601,.33,.378),(-.083,.578,.339,.374),(.067,.531,.307,.337),
           (.25,.519,.271,.289),(.376,.492,.278,.287),(.513,.486,.23,.259),
           (.609,.511,.14,.179),(.652,.497,.051,.059)]
    def tint(p,i,j):
        x,y,z=p
        v=(.7+.22*cos(x*19+y*7.)*.49+.194*sin(i*3.7))*(.61+.39*clamp(1.35-z))
        dark=clamp((z-.774)*5.3)
        return blend((v,.84*v,.91*v),(.21,.18,.19),dark)
    body_loft(body,shape,"Fur_Saddle_BE6941",30,3,tint=tint)
    for j in range(17):
        t=j/16
        y=-.477+t*.981
        z=.881+.072*cos((t-.226)*3.4)-.099*t
        width=.046+.021*cos(j*2.3)**2
        v=V((sin(j*2.6)*.044,y,z))
        tip=v+V((.027*sin(j*6.),.153-.064*t,.137+.049*cos(j*1.1)-.073*t))
        tuft(body,v,tip,width,.035,MONO if j%3 else BLACKFUR,Z,.135,8)
        for s in [-1,1]:
            p=v+X*s*.084-Z*.046
            tuft(body,p,tip+V((s*.13,.031,-.067)),.041,.031,DARKMANE if j%3 else MONO,
                 V((s*.48,0,1)),.143,7)
    for side,s in SIDES:
        for j in range(12):
            t=j/11
            q=V((s*(.252+.048*sin(pi*t)),-.428+.654*t,.492+.168*sin(3.311*t)))
            tuft(body,q,q+V((s*.022,.126,-.148)),.039,.018,BOAR if j%2 else DARKMANE,
                 s*X,.14)
        for j in range(4):
            x=s*(.298-.008*j)
            wire(body,[(x,-.138+.041*j,.582),(s*.32,-.091+.042*j,.549),
                       (s*.31,-.02+.041*j,.503)], [.003,.008,.001], "Fur_Scar_D99661",5,2,Z)
    skull=P("Charger - heavy brow, snout and bristled cheeks","Head")
    face=[(-.994,.514,.083,.061),(-.934,.52,.136,.099),(-.836,.534,.124,.097),
          (-.759,.574,.143,.156),(-.708,.604,.194,.183),(-.606,.64,.239,.209),
          (-.513,.654,.254,.216),(-.397,.628,.193,.167),(-.361,.606,.15,.105)]
    body_loft(skull,face,"Fur_Earth_994826",28,3,.904,
              tint=lambda p,i,j:blend((.94,.874,.77),(.38,.37,.344),clamp((p.z-.54)*2.1+abs(p.x)*.5)))
    skull.oval((0,-.987,.513),(.146,.059,.099),"Skin_Russet_BC6A51",22,11,(.17,0,0),.798)
    skull.oval((0,-1.021,.504),(.133,.029,.082),"Skin_Berry_8F493F",20,10,(.134,0,0),.83)
    mask=P("Razorback - volcanic eyes","Blink")
    jaws=P("Boar - ivory tusks and palate","Jaw")
    body_loft(jaws,[(-.956,.428,.077,.031),(-.891,.406,.108,.056),
                    (-.767,.415,.134,.068),(-.683,.448,.143,.083),(-.592,.48,.169,.081)],
              DARKMANE,18,3,.83)
    for side,s in SIDES:
        skull.oval((s*.059,-1.049,.517),(.026,.009,.038),SNOUT,14,7,(.16,.16*s,0))
        wire(skull,[(s*.031,-1.053,.51),(s*.052,-1.055,.553),(s*.073,-1.048,.551),
                    (s*.091,-1.04,.534)],[.003,.007,.007,.003],"Skin_Moon_E18E6D",6,2,X)
        p=V((s*.159,-.736,.664))
        n=V((s*.66,-1.,.14)).normalized()
        skull.oval(p,(.07,.056,.058),INK,13,8)
        eye(mask,p+n*.037,n,.045,AMBER,.84)
        wire(skull,[(s*.049,-.786,.713),(s*.135,-.752,.731),(s*.204,-.715,.762),
                    (s*.237,-.64,.773)],[(.019,.021),(.054,.032),(.048,.031),(.008,.003)],DARKMANE,10,3,Z)
        for j in range(6):
            d=V((s,.06,-.14))
            v=V((s*(.17+.042*cos((j-2)*.41)),-.631,.727-.036*j))
            tuft(skull,v,v+V((s*.127,.147,-.03-.045*sin(j))),.049,.027,
                 BLACKFUR if j%3 else DARKMANE,d,.09)
        # Tusks sweep out of the cheeks and back toward the eyes.
        base=V((s*.118,-.813,.425))
        wire(jaws,[base,(s*.168,-.866,.415),(s*.226,-.896,.456),
                  (s*.279,-.9,.526),(s*.29,-.881,.611),(s*.273,-.838,.696)],
                  [.066,.071,.054,.043,.024,.0013],BONE,12,3,X)
        for t in range(3):
            ring(jaws,(s*(.172+.018*t),-.868-.011*t,.423+.011*t),
                  (s*.6,-.27,.4),.066-.005*t,.0052,BRONZE if t==0 else GOLD,15)
        wire(jaws,[(s*.161,-.733,.45),(s*.224,-.751,.482),(s*.243,-.761,.548)],
             [.034,.022,.001],IVORY,9)
        ear=P("Boar - nicked ear "+side,"Ear"+side)
        wire(ear,[(.162*s,-.502,.743),(.239*s,-.512,.812),(.317*s,-.502,.86),
                  (.383*s,-.535,.837)],[(.068,.042),(.079,.035),(.049,.018),(.001,.003)],
             DARKMANE,11,3,Z)
        wire(ear,[(s*.185,-.539,.777),(.261*s,-.544,.811),(.343*s,-.53,.856)],
             [(.021,.014),(.048,.011),(.002,.001)],EAR,9,2,Z)
        if s>0:
            ring(ear,(s*.317,-.536,.807),Y,.028,.005,GOLD,12)
    ring(skull,(0,-1.044,.442),Y,.057,.009,GOLD,20)
    # A broken iron crown under the ears.
    wire(skull,[(-.221,-.616,.801),(-.149,-.7,.799),(0,-.733,.783),
                (.15,-.701,.799),(.217,-.621,.791)],[(.037,.019)]*5,STORM,9,2,Z,power=.54)
    raised(skull,(0,-.755,.788),-Y,.053,BRONZE,.016,LIGHT,12)
    for j in [-1,0,1]:
        p=V((.104*j,-.708,.803))
        crystal(skull,p,p+V((j*.044,-.026,.11-.023*abs(j))),.043,TOPAZ,5)
    for side,s in SIDES:
        for front in [True,False]:
            key=("Fore" if front else "Hind")+side
            joint=("Wrist" if front else "Hock")+side
            k=P("Boar - muscular "+key,key)
            q=P("Boar - cloven hoof "+joint,joint)
            p=PIVOTS[key][1]; elbow=PIVOTS[joint][1]
            bend=V((s*.192,-.237 if front else .302,.347))
            wire(k,[p+Z*.106,p,bend,elbow+Z*.028,elbow-Z*.025],
                 [(.083,.104),(.119,.167),(.114,.132),(.061,.069),(.046,.048)],
                 lambda i,j:BOAR if j<6 else DARKMANE,14,3,X)
            foot=V((s*.18,-.367 if front else .376,.067))
            wire(q,[elbow+Z*.057,elbow,foot+Z*.021,foot-Z*.017],
                 [.051,.066,.061,.043],BLACKFUR,12,3,X)
            ring(q,elbow-Z*.018,foot-elbow,.064,.009,LEATHER,14)
            for dx in [-1,1]:
                def toe(v):
                    return V((v.x,v.y,max(v.z,.0009)))
                q.oval(foot+X*dx*.038-Y*.029-Z*.021,(.038,.101,.059),
                       SNOUT,12,7,(.227,0,dx*.051),.754,toe)
    tail=P("Boar - spiral tail","Tail")
    wire(tail,[(0,.557,.614),(.096,.684,.632),(.111,.729,.715),
               (.025,.738,.736),(-.021,.732,.675),(.024,.736,.615),(.033,.736,.531)],
         [.031,.021,.017,.016,.014,.016,.023],BOAR,9,3,X)
    tuft(P("Boar - tail brush","Tip"),(.033,.736,.569),(.064,.786,.439),.035,.022,MONO,Y)


COATS={
    # Mantle, flank, cheek, leg accent and eye.
    "FrostWolf":("46577D","809AB0","F5EFE0","273554","87DFFF"),
    "Fox":("C64E25","F78A38","FFF2D9","402832","B1C94A"),
    "Hound":("793921","D4843D","FFF1D5","754029","67442D"),
}


def lure(name,neck):
    k=P("Wayfarer - stitched collar and pendant","Body")
    c=V(neck)
    d=V((0,-.64,.76))
    rows=wire(k,[c-d*.049,c-d*.039,c+d*.021,c+d*.029],
              [(.177,.143),(.188,.153),(.187,.144),(.174,.132)],
              CARMINE if name!="FrostWolf" else TEAL,23,1,X)
    k.rim(rows[1],.0076,BRONZE,5)
    k.rim(rows[2],.0068,GOLD,5)
    for j in range(0,23,3):
        p=V(rows[1][j]).lerp(rows[2][j],.5)
        n=(p-c).normalized()
        raised(k,p+n*.004,n,.0146,BRONZE,.009,LIGHT,8)
    clasp=c+V((0,-.127,-.126))
    ring(k,clasp,Y,.021,.0047,GOLD,13)
    medallion=clasp-Z*.063
    raised(k,medallion,-Y,.045,GOLD,.028,TEAL if name=="Hound" else SCARLET,14)
    k.disk(medallion-Y*.023,-Y,.016,.013,GOLD,6)


def canid(name):
    wolf=name=="FrostWolf"
    fox=name=="Fox"
    dog=name=="Hound"
    mantle,flank,chest,leg,iris=COATS[name]
    hide="Fur_Coat_"+flank
    back="Fur_Mantle_"+mantle
    bib="Fur_Bib_"+chest
    tips="Fur_Tips_"+leg
    animal_rig((0,0,.49),(0,-.421,.678),(0,-.561,.631),(0,-.679,.73),
               (0,.414,.613),((.118,-.269,.489),(.114,-.237,.247)),
               ((.127,.287,.486),(.135,.408,.208)),(.041,.663,.425),
               (.103,-.477,.809))
    body=P("Canid - tapered thorax and waist","Body")
    sec=[(-.492,.571,.069,.084),(-.431,.539,.131,.174),(-.337,.506,.18,.235),
         (-.216,.491,.19,.219),(-.082,.481,.151,.177),(.081,.506,.125,.128),
         (.183,.519,.141,.149),(.277,.523,.161,.166),(.398,.506,.153,.15),
         (.479,.503,.098,.102),(.511,.508,.042,.047)]
    def tint(p,i,j):
        x,y,z=p
        upper=clamp((z-.528-.035*cos(12*y)-.023*sin(15*x+y*26))/.122)
        lower=clamp((.422-z-.058*y-.011*cos(34*y))/.073)
        if dog:
            upper=clamp(upper+1.32*stripe(y-.215,.123)*stripe(z-.499,.139))
        return blend(blend(rgb(flank),rgb(mantle),upper),rgb(chest),lower)
    body_loft(body,sec,"Fur_Weather_FFFFFF",28,4,.968,tint=tint)
    wire(body,[(0,-.273,.478),(0,-.369,.577),(0,-.438,.643),(0,-.521,.718)],
         [(.174,.189),(.184,.164),(.138,.129),(.123,.113)],hide,19,3,X)
    for side,s in SIDES:
        for j in range(7):
            t=j/6.
            p=V((s*(.126+.011*sin(j)),-.353,.686-.052*j))
            q=p+V((s*(.045+.028*sin(pi*t)),.15,-.105))
            tuft(body,p,q,.049,.02,back if j<3 else hide,X*s,.105)
        for j in range(8):
            p=V((s*(.012+.016*j),-.453+.012*j,.546-.021*j))
            q=p+V((.031*s,-.019,-.172+.009*j))
            tuft(body,p,q,.047,.025,bib,-Y,.085)
        if wolf:
            for j in range(5):
                p=V((s*(.094+.017*j),-.32+.009*j,.708-.043*j))
                q=p+V((s*(.062+.026*sin(j)),.118,.146-.041*j))
                crystal(body,p,q,.042+rand(-.006,.014),ICE,5)
            for j in range(3):
                p=V((s*(.113+j*.019),-.269+.007*j,.715-.041*j))
                wire(body,[p,p+Y*.09+Z*.021,p+Y*.15],[.009,.016,.002],GEM,5,2,X)
    lure(name,(0,-.427,.618))
    canid_face(name,hide,back,bib,tips,iris)
    for side,s in SIDES:
        for front in [True,False]:
            upper=("Fore" if front else "Hind")+side
            lower=("Wrist" if front else "Hock")+side
            k=P("Canid - thigh "+upper,upper)
            a=P("Canid - sock "+lower,lower)
            p=PIVOTS[upper][1]
            joint=PIVOTS[lower][1]
            bend=V((.13*s,-.21 if front else .243,.364))
            anatomical=[p+Z*.088,p,bend,joint+Z*.038,joint-Z*.031]
            wire(k,anatomical,[(.055,.071),(.071,.098),(.058,.072 if front else .104),(.039,.051),(.031,.035)],
                lambda i,j: hide if j<7 else (tips if fox else bib),13,3,X)
            foot=V((s*.124,-.315 if front else .254,.044))
            ankle=V((s*.121,-.256 if front else .327,.082))
            wire(a,[joint+Z*.036,joint,ankle,foot],
                 [(.033,.046),(.041,.048),(.032,.033),(.024,.039)],
                 lambda i,j: tips if fox and j<6 else bib,12,3,X)
            a.oval(foot,(.056,.081,.044),bib,14,8,power=.826)
            for i in range(4):
                finger=foot+V(((i-1.5)*.024,-.055+.009*abs(i-1.5),-.012))
                a.oval(finger,(.016,.032,.03),bib,9,5,(0,0,.147*(i-1.5)))
                if wolf:
                    wire(a,[finger-Y*.013,finger-Y*.036-Z*.012],[.009,.0009],MONO,6,1)
    tail=P("Canid - brush root","Tail")
    tip=P("Canid - brush tip","Tip")
    points=[(0,.391,.602),(.014,.513,.583),(.032,.607,.483),(.041,.663,.425)]
    if dog:
        points=[(0,.391,.602),(.014,.547,.655),(.024,.65,.634),(.041,.663,.562)]
        dest=points[-1]
        obj,_=PIVOTS["Tip"]
        obj.location=V(dest)-PIVOTS["Tail"][1]
        PIVOTS["Tip"]=(obj,V(dest))
    wire(tail,points,[.057,.073,.081 if wolf or dog else .112,.061],back,15,3,X)
    end=[points[-2],points[-1],(.022,.728,.363),(-.022,.811,.314),(-.077,.858,.319)]
    if dog:
        end=[points[-2],points[-1],(.043,.713,.577),(.022,.738,.652),(-.032,.726,.724)]
    wire(tip,end,[.054,.077 if not fox else .109,.086 if fox else .065,.051,.002],
         lambda i,j:bib if j>=5 else hide,15,3,X)
    for j in range(8):
        q=V(points[2])+V((.056*cos(j*2.4),.018,.041*sin(j*2.4)))
        tuft(tail,q,q+V((.017*cos(j*2.4),.106,-.094 if not dog else -.039)),.023,.009,
             hide if j%3 else back,q-V(points[2]),.094)
    if dog:
        body.oval((0,.03,.61),(.149,.178,.051),COCOA,18,8,power=.648)
        for side,s in SIDES:
            q=V((s*.166,.031,.487))
            panel(body,q,.108,.229,.195,LEATHER,.31)
            panel(body,q+Z*.059,.126,.239,.105,BRIDLE,.27)
            raised(body,q+s*X*.066,s*X,.029,GOLD,.017,CARMINE,10)
            wire(body,[q-X*.006*s,q+Z*.126,(s*.093,.037,.671),(.0,.036,.662)],.017,COCOA,6,2)
    if fox:
        size_all((.79,.742,.732))
    elif dog:
        size_all((.887,.733,.761))


def canid_face(name,hide,back,bib,tips,iris):
    wolf=name=="FrostWolf"
    fox=name=="Fox"
    dog=name=="Hound"
    head=P("Canid - cheek mask and face","Head")
    eyes=P("Canid - dark limbus and irises","Blink")
    mouth=P("Canid - chin, teeth and tongue","Jaw")
    head.oval((0,-.552,.722),(.179,.169,.157),hide,24,14,power=.904)
    head.oval((0,-.567,.644),(.161,.144,.099),bib,19,11)
    snout=.781 if dog else (.89 if fox else .856)
    muzzle=[(-snout,.682,.052,.043),(-snout+.056,.669,.075,.054),(-.689,.67,.102,.081),(-.581,.719,.131,.123)]
    body_loft(head,muzzle,bib,19,3,power=.837)
    head.oval((0,-snout,.704),(.067 if dog else .053,.047,.041),SNOUT,14,7,power=.711)
    head.oval((-.013,-snout-.036,.724),(.024,.006,.005),"Eye_Pearl_937580",10,4)
    body_loft(mouth,[(-snout+.021,.609,.041,.023),(-snout+.106,.606,.084,.037),
                    (-.623,.615,.109,.061),(-.542,.631,.071,.064)],bib,16,2)
    mouth.oval((0,-snout+.13,.637),(.089,.123,.026),INK,12,7)
    if not wolf:
        wire(mouth,[(0,-snout+.106,.639),(0,-snout+.013,.624),(0,-snout-.028,.58)],
             [(.044,.013),(.041,.014),(.024,.007)],TONGUE,10,3,X)
    for side,s in SIDES:
        ear=P("Canid - ear "+side,"Ear"+side)
        if dog:
            outer=[(.131*s,-.492,.821),(.195*s,-.493,.803),
                   (.226*s,-.541,.73),(.229*s,-.547,.611),(.208*s,-.551,.55)]
            wire(ear,outer,[(.051,.045),(.087,.043),(.101,.036),(.084,.039),(.027,.013)],back,14,3,Y)
        else:
            reach=.036 if fox else 0
            wire(ear,[(.113*s,-.478,.776),(.129*s,-.468,.858),
                     (.163*s,-.451,.928+reach),(.181*s,-.459,.986+reach)],
                 [(.073,.042),(.067,.046),(.035,.021),(.002,.004)],
                 lambda i,j:tips if j>6 else back,13,3,X)
            wire(ear,[(.118*s,-.513,.834),(.143*s,-.507,.88),
                      (.172*s,-.477,.955+reach)],
                 [(.04,.009),(.044,.012),(.001,.002)],EAR if fox else bib,10,3,X)
        c=V((s*.083,-.688,.742))
        n=V((s*.48,-1.,.089)).normalized()
        if dog:
            head.oval(c+n*.003,(.072,.029,.081),back if s>0 else hide,13,8,(.0,0,s*.4))
        head.oval(c+n*.009,(.044,.024,.046),INK,14,7,(.0,0,s*.43))
        r=.044 if not wolf else .036
        eye(eyes,c+n*.031,n,r,"Eye_Lake_"+iris,.9 if wolf else 1.,fox)
        if not dog:
            wire(head,[(s*.029,-.713,.782),(s*.097,-.684,.815),(.166*s,-.612,.827)],
                 [.01,.027,.004],bib,10,3,Z)
        if wolf:
            wire(head,[(s*.027,-.718,.762),(s*.079,-.733,.78),(.14*s,-.686,.801)],
                 [.008,.018,.005],tips,7,3,Z)
            for j in range(3):
                p=V((s*(.064+.011*j),-snout+.082+j*.031,.66))
                wire(head,[p,p-Z*(.072-.016*j)],[.016,.001],BONE,7,1,X)
        for j in range(4):
            p=V((s*.127,-.59,.74-.041*j))
            tuft(head,p,p+V((s*(.108-.006*j),.089,-.023*j)),.039,.023,
                 bib if j>1 else hide,s*X,.112)
        for j in range(3):
            head.oval((s*(.067+j*.005),-snout+.066+j*.014,.665-.007*(j%2)),
                      (.0037,.0044,.0037),tips,6,3)
    wire(head,[(0,-.742,.694),(0,-.718,.754),(0,-.668,.825),(0,-.549,.872)],
         [(.038,.022),(.023,.018),(.014,.011),(.001,.001)],bib,9,3,X)
    if wolf:
        for i in [-1,0,1]:
            p=V((i*.052,-.495,.843))
            crystal(head,p,p+V((i*.039,.064,.112 if i==0 else .071)),.031,ICE,5)


def generate(name):
    if name=="Boar":
        boar()
    else:
        canid(name)
