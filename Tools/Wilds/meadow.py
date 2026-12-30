"""Feathered, fleeced and pied inhabitants of the smallholdings."""
from forms import *
from canopy import animal_rig, size_all

PLUM="Fur_Plum_74412E"
MARM="Fur_Marmalade_C87C3C"
OCHRE="Fur_Ochre_E5A259"
BLACKTIP="Fur_Evergreen_203F43"
DOWNS="Fur_Down_FFF0CE"
CREST= "Skin_Red_C53C27"
BEAK="Matte_Bill_F4AD32"
BONE="Matte_Horn_E8CD8C"
COFFEE="Fur_Espresso_4D3834"
WARM="Fur_Warm_F1D4A5"
BLUSH="Skin_Nose_D27D69"
BIB="Fur_Bib_FEF2D3"
CEDAR="Fur_Saddle_8D4B2E"


def birds(name):
    owl=name=="Owl"
    p=V((0,.042,.277))
    n=V((0,-.047,.433)) if owl else V((0,-.172,.452))
    pivot("Body",p)
    pivot("Head",n,"Body")
    pivot("Blink",n+V((0,-.119,.054)),"Head")
    pivot("Tail",(0,.177,.278),"Body")
    base=P("Feather coat - contour plumage","Body")
    if owl:
        base.oval(p,(.196,.17,.24),PLUM,19,13,(.163,0,0))
        base.oval(p-Y*.078,(.171,.12,.189),DOWNS,17,10)
    else:
        base.oval(p,(.166,.244,.191),MARM,22,11,(.084,0,0))
        wire(base,[(0,-.067,.266),(0,-.142,.371),(0,-.161,.447)],
             [(.144,.146),(.116,.122),(.094,.082)],OCHRE,15,3,X)
    for i in range(23):
        a=-pi*.915+pi*.831*i/22.
        d=V((cos(a),sin(a),0))
        height=.061*sin(i*4.2)
        v=p+V((d.x*.131,d.y*(.189 if owl else .239),height+.031))
        tip=v-Z*.054-Y*.012+Y*.022*height
        tuft(base,v,tip,.014,.005,MARM if owl else (PLUM if i%3 else DOWNS),d,.06,6)
    tail=P("Fan of tail plumes","Tail")
    for i in range(9):
        x=(i-4)/4.
        v=V((x*.088,.184,.26))
        tip=V((x*.139,.284+.061*(1-x*x),.052+.018*x*x)) if owl else V((x*.139,.415+.033*(1-x*x),.54-.132*x*x))
        tuft(tail,v,tip,.055,.022,(PLUM if i%2 else WARM) if owl else (BLACKTIP if i%2 else PLUM),Z,.212,8)
    for side,s in SIDES:
        pivot("Wing"+side,(s*.123,-.057,.373),"Body")
        q=V((s*.066,-.013,.188))
        pivot("Leg"+side,q,"Body")
        wing=P("Gathered wing "+side,"Wing"+side)
        wing.oval((.149*s,.061,.288),(.066,.155,.124),COFFEE if owl else PLUM,13,8,(.071,0,0))
        for j in range(7):
            h=.36-j*.021
            v=V((s*(.169+.023*sin(j*.46)),.016,h))
            tip=V((s*(.147+.034*sin(j*.53)),.272+.041*sin(j*.51),h-.114+.074*int(not owl)))
            tuft(wing,v,tip,.046,.011,
                 (MARM if j%2 else PLUM) if owl else (BLACKTIP if j%2 else PLUM),X*s,.131,7)
        for j in range(7):
            v=V((s*.163,-.073+.009*j,.36-.014*j))
            tip=V((s*.202,.105+.01*j,.309-.019*j))
            tuft(wing,v,tip,.042,.016,(WARM if j%3 else DOWNS) if owl else (OCHRE if j%3 else MARM),
                 X*s,.128,7)
        foot=P("Talon and tarsus "+side,"Leg"+side)
        ankle=V((s*.069,-.021,.038))
        wire(foot,[q,q-Z*.066+Y*.02,ankle],[.026,.017,.014],BEAK,9,2,X)
        for j in range(4):
            ring(foot,ankle+Z*(.025+.016*j)+Y*(.007+.005*j),Z,.016,.0037,OCHRE,9,4)
        for j in range(4):
            end=V((s*.07+(j-1)*.051,-.142+.035*abs(j-1),.008)) if j<3 else V((s*.075,.043,.013))
            wire(foot,[ankle,ankle.lerp(end,.62)-Z*.008,end],[.017,.011,.0054],
                 lambda i,t:BEAK if t<3 else INK,7,2,X)
    face=P("Portrait - feathering and bill","Head")
    eyes=P("Portrait - bird eyes","Blink")
    if owl:
        face.oval(n+Z*.033,(.212,.169,.181),PLUM,21,11,power=.866)
        face.oval(n-Y*.057+Z*.036,(.194,.137,.148),WARM,19,9,power=.824)
        for side,s in SIDES:
            t=n+V((s*.079,-.151,.051))
            face.oval(t,(.107,.062,.108),DOWNS,18,11)
            eye(eyes,t-Y*.052,-Y,.067,"Eye_Honey_F5AB4D",1.)
            ring(face,t-Y*.065,-Y,.081,.009,GOLD,23)
            wire(face,[t+V((s*.081,-.067,.0)),t+V((s*.12,-.036,.018)),t+V((s*.124,.023,.019))],
                 .006,GOLD,5,2,Z)
            a=n+V((.109*s,.0,.133))
            tuft(face,a,a+V((.117*s,.064,.119)),.079,.045,PLUM,-Y,.19,9)
            wire(face,[n+V((s*.014,-.197,.104)),t+Z*.086-Y*.036,t+X*s*.141+Z*.077+Y*.031],
                 [.017,.036,.003],WARM,9,3,Z)
        nose=n-Y*.195-Z*.009
        wire(face,[nose+Z*.023,nose-Y*.039,nose-Y*.048-Z*.046],
              [.028,.022,.001],BEAK,9,2,X)
        wire(face,[n+V((-.023,-.218,.051)),n+V((0,-.234,.069)),n+V((.023,-.218,.051))],
             .006,GOLD,5,2,Z)
    else:
        face.oval(n,(.113,.105,.124),OCHRE,16,11)
        for j in range(4):
            v=n+V((0,-.064+.044*j,.096-.008*j))
            face.oval(v,(.032,.032,.039+.012*j),CREST,10,6,(.36,0,0))
        for side,s in SIDES:
            face.oval(n+V((.023*s,-.077,-.075)),(.031,.041,.063),CREST,10,6,(.052,.192*s,0))
            c=n+V((s*.069,-.071,.026))
            d=V((s*.67,-1.,.071)).normalized()
            eye(eyes,c+d*.006,d,.025,"Eye_Brown_6E4224")
        wire(face,[n-Y*.072,n-Y*.121,n-Y*.182-Z*.026],[(.047,.037),(.037,.026),(.001,.001)],BEAK,10,2,X)
        wire(face,[n-Y*.092-Z*.034,n-Y*.158-Z*.032],[.023,.005],GOLD,8,1)
        for j in range(11):
            a=tau*j/11
            v=n+V((.101*cos(a),.096*sin(a),-.056))
            tuft(face,v,v+V((.025*cos(a),.029*sin(a),-.113)),.038,.017,
                 DOWNS if j%2 else WARM,V((cos(a),sin(a),0)),.115,7)


def flock(name):
    sheep=name=="Sheep"
    animal_rig((0,0,.697),(0,-.632,.827),(0,-.706,.692),(0,-.827,.871),(0,.619,.825),
               ((.158,-.392,.641),(.173,-.384,.291)),((.167,.398,.671),(.163,.539,.29)),
               (.013,.715,.592),(.111,-.704,1.005))
    hide=P("Shepherd - deep coat","Body")
    shape=[(-.638,.792,.132,.189),(-.551,.726,.274,.305),(-.412,.699,.31,.361),
           (-.16,.667,.327,.347),(.039,.665,.336,.328),(.244,.678,.322,.318),
           (.44,.712,.322,.301),(.54,.707,.259,.277),(.642,.66,.185,.196),(.66,.649,.048,.063)]
    def pied(p,i,j):
        x,y,z=p
        patch=sin(y*14.+x*5.6)+.86*cos(z*13.-x*4.96)+.41*sin(z*21.+y*27.-x*11.)
        return blend(rgb("FFF6DB"),rgb("9D4E2F"),clamp(4.1*patch+.4))
    if sheep:
        body_loft(hide,shape,DOWNS,22,2,.83)
        for i in range(115):
            a=i*2.39996
            t=1.-2.*(i+.5)/115
            n=V((sqrt(1.-t*t)*cos(a),t,sqrt(1.-t*t)*sin(a)))
            p=V((n.x*.322,n.y*.636,.689+n.z*.332))
            r=.109+rand(.004,.024)
            hide.oval(p,(r,.142,r*.931),pick(["Fur_Ecru_FCF1DC","Fur_Linen_F8E4BE",DOWNS]),8,5)
    else:
        body_loft(hide,shape,"Fur_Pied_FFFFFF",39,6,.877,tint=pied)
        hide.oval((0,.209,.374),(.179,.179,.131),BLUSH,16,8)
        for s in [-1.,1.]:
            for j in [-1.,1.]:
                p=V((s*.079,.208+.065*j,.289))
                wire(hide,[p,p-Z*.094],[.029,.021],BLUSH,8,1)
    wire(hide,[(0,-.436,.679),(0,-.54,.798),(0,-.721,.88)],
         [.237,.193,.177],WARM if sheep else CEDAR,17,3,X)
    # Leather collar and flared brass clapper.
    d=V((0,-.591,.803))
    origin=V((0,-.59,.793))
    rows=wire(hide,[origin-d*.071,origin+d*.013],[(.246,.201),(.244,.196)],
              CARMINE if not sheep else TEAL,24,1,X)
    for row in rows:
        hide.rim(row,.0065,GOLD,5)
    center=V((0,-.792,.563))
    pivot("Bell",center+Z*.117,"Body")
    bell=P("Bell and clapper","Bell")
    ring(bell,center+Z*.111,Y,.037,.008,GOLD,16)
    bell.loft([(.486,.094,.074,0,-.803),(.502,.096,.077,0,-.803),
               (.537,.076,.064,0,-.795),(.608,.072,.058,0,-.782),(.647,.042,.031,0,-.779)],
              GOLD,12,power=.648)
    bell.oval(center-Z*.089,(.025,.022,.023),BRONZE,9,5)
    for side,s in SIDES:
        for front in [True,False]:
            proximal=("Fore" if front else "Hind")+side
            distal=("Wrist" if front else "Hock")+side
            thigh=P("Pasture - "+proximal,proximal)
            shin=P("Pasture - "+distal,distal)
            p=PIVOTS[proximal][1]
            joint=PIVOTS[distal][1]
            v=V((s*.186,-.399 if front else .356,.522))
            wire(thigh,[p+Z*.094,p,v,joint+Z*.066,joint-Z*.033],
                 [(.113,.131),(.136,.142),(.124,.139),(.063,.075),(.049,.051)],
                 DOWNS if sheep else (CEDAR if s>0 else BIB),13,3,X)
            foot=V((s*.18,-.471 if front else .411,.056))
            wire(shin,[joint+Z*.052,joint,foot+Y*.053+Z*.073,foot],
                 [.052,.069,.046,.061],COFFEE if sheep else BIB,12,2,X)
            for f in [-1,1]:
                shin.oval(foot+X*f*.036-Y*.024,(.039,.086,.058),INK,10,7,(.14,.0,.13*f),
                          power=.719,warp=lambda v:ground_row(v,1.))
    tail=P("Flyswatter - root","Tail")
    tip=P("Flyswatter - tuft","Tip")
    wire(tail,[(0,.566,.889),(.016,.724,.796),(.013,.715,.592)],
         [.054,.078 if sheep else .034,.045 if sheep else .023],WARM if sheep else BIB,10,2)
    wire(tip,[(.013,.716,.637),(.044,.717,.468),(.121,.741,.351)],
         [.036,.062,.004],DOWNS if sheep else COFFEE,12,2,X)
    livestock_head(sheep)
    if sheep:
        size_all((.817,.747,.754))
    else:
        size_all((1.019,1.128,1.156))


def livestock_head(sheep):
    base=COFFEE if sheep else CEDAR
    second=COFFEE if sheep else BLUSH
    head=P("Pasture - soft nose and crest","Head")
    chin=P("Pasture - chin","Jaw")
    eyes=P("Pasture - gentle eyes","Blink")
    head.oval((0,-.762,.855),(.216,.193,.246),base,18,13,(.127,0,0))
    head.oval((0,-.887,.751),(.153,.149,.162),base,17,10)
    head.oval((0,-.949,.687),(.197 if not sheep else .126,.109,.104),second,17,9,power=.833)
    chin.oval((0,-.915,.621),(.118,.121,.051),second,13,7)
    chin.oval((0,-1.018,.637),(.059,.009,.008),COFFEE,9,5)
    if sheep:
        for j in range(12):
            a=tau*j/12
            head.oval((.159*cos(a),-.778+.126*sin(a),1.047+.008*sin(j*1.73)),
                      (.073,.069,.073),DOWNS,10,6)
        head.oval((0,-.738,1.071),(.159,.117,.089),DOWNS,13,8)
    else:
        wire(head,[(0,-.979,.732),(.026,-.968,.839),(-.019,-.929,.956),(.004,-.858,1.047)],
             [(.071,.041),(.061,.032),(.042,.024),(.016,.016)],BIB,12,3,X)
    for side,s in SIDES:
        c=V((s*.14,-.886,.879))
        n=V((s*.53,-.823,.063)).normalized()
        eye(eyes,c+n*.019,n,.051,"Eye_Chestnut_825123",1.136)
        wire(head,[(s*.073,-.937,.933),(s*.137,-.895,.963),(s*.202,-.832,.937)],
             [.006,.019,.004],WARM,7,2,Z)
        head.oval((s*.066,-1.042,.709),(.023,.014,.024),INK,10,6,(.063,.21*s,.361*s))
        ear=P("Pasture - curved ear "+side,"Ear"+side)
        wire(ear,[(s*.117,-.732,.965),(s*.236,-.73,.954),(.341*s,-.742,.927),(.387*s,-.754,.962)],
             [(.027,.024),(.081,.042),(.058,.023),(.003,.002)],base,10,2,Z)
        wire(ear,[(s*.189,-.756,.971),(s*.273,-.769,.943),(.34*s,-.764,.948)],
             [(.026,.006),(.041,.01),(.013,.004)],BLUSH,9,3,Z)
        if sheep:
            points=[(s*.136,-.679,1.052),(s*.212,-.633,1.016),(.251*s,-.578,.888),
                    (.233*s,-.617,.772),(.214*s,-.748,.777),(.206*s,-.789,.849)]
            wire(head,points,[.061,.066,.051,.042,.028,.004],BONE,12,3,X)
            for j in range(1,4):
                p=V(points[j])
                ring(head,p,V(points[j+1])-V(points[j-1]),.075-.01*j,.0058,BRIDLE,13)
        else:
            wire(head,[(s*.129,-.709,1.029),(s*.217,-.644,1.108),(.227*s,-.679,1.216)],
                 [.061,.047,.004],BONE,11,3,X)
            if s<0:
                panel(ear,(s*.292,-.766,.856),.061,.021,.091,BEAK)
                raised(ear,(s*.292,-.786,.889),-Y,.01,GOLD,.005)
                wire(ear,[(s*.292,-.776,.86),(s*.292,-.776,.83)],.005,COFFEE,5,1,X)


def generate(name):
    if name in ("Owl","Hen"):
        birds(name)
    else:
        flock(name)
