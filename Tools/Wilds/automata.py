"""Workshop companions: a sprouted jelly and a brass courier's assistant."""
from forms import *

GREEN="Matte_Sprout_64AC55"
LIME="Matte_Lime_A0D454"
GEL="Ceramic_Jelly_FFFFFF"
EYELET="Eye_Grape_241F4A"
BLUSH="Ceramic_Coral_FD8574"
CREAM="Eye_Cloud_FFFFF7"
DAWN="Brass_Honey_FAD18D"


def slime():
    pivot("Body",(0,0,.017))
    pivot("Blink",(0,-.301,.269),"Body")
    pivot("Core",(0,-.294,.139),"Body")
    pivot("Sprout",(.04,.007,.513),"Body")
    k=P("Whistle jelly - tidepool body","Body")
    def ripple(p,a):
        x,y,z=p
        amp=1.+(.037*sin(a*6)+.048*cos(a*5+.36))*clamp(1-z/.27)
        return V((x*amp,y*amp,z))
    def tint(p,i,j):
        x,y,z=p
        col=blend(rgb("14859C"),rgb("72E6D2"),clamp(z*2.81+.083*sin(i*.62)))
        return blend(col,rgb("D7FAE3"),clamp((.197-z)*6.13+.24*sin(x*36+y*12.)))
    rows=k.loft([(.001,.226,.211),(.014,.287,.253),(.059,.331,.292),
                 (.111,.34,.306),(.193,.317,.289),(.266,.303,.282),
                 (.353,.269,.256),(.436,.196,.201,.011),(.487,.112,.127,.031),
                 (.519,.054,.056,.048),(.532,.006,.009,.055)],GEL,33,3,.939,ripple,tint=tint)
    for j in range(9):
        a=j*tau/9.
        d=V((cos(a),sin(a),0))
        p=d*.286+Z*.077
        k.oval(p,(.077,.072,.073),"Ceramic_Spume_7CDACB",11,6)
    for j in range(11):
        a=.263+j*.536
        p=V((cos(a)*.253,sin(a)*.237,.346+.049*cos(a*4.13)))
        r=.011+.016*sin(a*11)**2
        k.oval(p,(r,)*3,"Eye_Bubble_93F2E1",9,5)
    eyes=P("Whistle jelly - warm eyes","Blink")
    for side,s in SIDES:
        p=V((s*.125,-.26,.274))
        n=V((s*.347,-1.,.088)).normalized()
        eye(eyes,p+n*.006,n,.034,EYELET,1.24)
        k.oval((.172*s,-.242,.227),(.037,.01,.018),BLUSH,11,6,(0,0,s*.47))
    wire(k,[(-.049,-.284,.238),(-.026,-.295,.222),(.0,-.299,.219),
            (.027,-.294,.222),(.048,-.284,.239)],[.002,.006,.006,.006,.002],EYELET,7,2,Z)
    wire(k,[(-.206,-.109,.405),(-.183,-.111,.434),(-.157,-.116,.449)],
         [.008,.016,.004],CREAM,8,3,Z)
    k.oval((-.125,-.11,.468),(.013,.008,.009),CREAM,9,5)
    center=P("Whistle jelly - amber heart","Core")
    for side,s in SIDES:
        wire(center,[(.011*s,-.32,.094),(.031*s,-.321,.142),(.036*s,-.316,.165)],
             [(.016,.008),(.043,.023),(.014,.013)],"Ceramic_Heart_FFA237",10,3,X)
    sprout=P("Whistle jelly - seedling","Sprout")
    wire(sprout,[(.038,0,.486),(.055,0,.554),(.034,.017,.627)],[.021,.014,.01],GREEN,7,3,X)
    for side,s in SIDES:
        p=V((.044,.012,.582))
        q=V((.04+.183*s,.063*s,.634+.061*s))
        tuft(sprout,p,q,.077,.024,GREEN if s>0 else LIME,Z,.244,11)
        wire(sprout,[p-Z*.002,p.lerp(q,.47)+Z*.077,q],[.009,.006,.0016],LIME,5,3,Y)
    sprout.oval((.036,.022,.643),(.042,.041,.039),BLUSH,12,6)


def helper():
    teal="Paint_Enamel_287B80"
    dark="Paint_Petrol_26414B"
    white="Paint_Milk_F8DCA6"
    coral="Paint_Vermilion_C84327"
    pivot("Body",(0,0,.301))
    pivot("Head",(0,-.014,.469),"Body")
    pivot("Blink",(0,-.243,.59),"Head")
    pivot("Rotor",(0,-.008,.822),"Body")
    k=P("Helper - postal barrel","Body")
    rings=k.loft([(.116,.11,.106),(.133,.14,.127),(.19,.163,.162),(.343,.181,.172),
                  (.391,.174,.162),(.426,.146,.136),(.442,.117,.113)],
                 teal,n=21,steps=2,power=.614)
    for j in [2,4,8,10]:
        k.rim(rings[j],.008,GOLD if j%4 else BRONZE,5)
    for i in range(3):
        ring(k,(0,0,.433+.014*i),Z,.103,.0076,COAL,17)
    panel(k,(0,-.165,.288),.197,.042,.126,COAL,.301)
    panel(k,(0,-.191,.291),.174,.016,.099,white)
    for s in [-1.,1.]:
        wire(k,[(s*.084,-.202,.337),(0,-.202,.283)],.0043,LEATHER,6,1,X)
    raised(k,(0,-.205,.276),-Y,.016,coral,.011,coral)
    panel(k,(0,.178,.292),.294,.118,.221,LEATHER)
    panel(k,(0,.213,.334),.311,.069,.132,BRIDLE)
    for s in [-1.,1.]:
        panel(k,(s*.089,.247,.301),.027,.017,.146,COCOA)
        raised(k,(s*.089,.261,.292),Y,.012,GOLD,.008,LIGHT,7)
    head=P("Helper - binocular canopy","Head")
    rings=head.loft([(.451,.168,.143),(.473,.209,.171),(.524,.235,.192),
                     (.647,.236,.187),(.689,.204,.163),(.72,.138,.105),(.732,.081,.079)],
                    white,n=24,steps=2,power=.562)
    head.rim(rings[2],.011,BRONZE)
    head.rim(rings[9],.014,teal)
    head.oval((.0,-.009,.694),(.244,.203,.081),teal,19,8,power=.86)
    panel(head,(0,-.191,.591),.386,.073,.164,dark,.28,.466,20)
    eyes=P("Helper - pilot light","Blink")
    for side,s in SIDES:
        p=V((s*.089,-.228,.597))
        head.disk(p,-Y,.073,.022,GOLD,19)
        head.disk(p-Y*.013,-Y,.062,.014,COAL,19)
        eyes.oval(p-Y*.031,(.031,.009,.047),GEM,14,8,power=.66)
        eyes.oval(p-Y*.04-X*.006+Z*.021,(.009,.003,.011),PEARL,8,5)
        raised(head,(s*.236,-.01,.593),s*X,.069,BRONZE,.047,GOLD)
        ring(head,(s*.248,-.01,.591),X,.046,.009,coral,15)
        pivot("Arm"+side,(s*.163,0,.354),"Body")
        pivot("Hand"+side,(s*.308,-.091,.197),"Arm"+side)
        arm=P("Helper - telescoping sleeve "+side,"Arm"+side)
        p=V((s*.179,0,.35))
        q=V((s*.283,-.018,.271))
        tip=V((s*.306,-.087,.189))
        arm.oval(p,(.061,.073,.082),coral,12,6)
        wire(arm,[p,q,tip],[.037,.046,.034],COAL,10,2,X)
        arm.oval(q,(.049,.051,.051),PATINA,11,6)
        raised(arm,q-Y*.045,-Y,.028,BRONZE,.012,GOLD)
        for j in range(4):
            ring(arm,q.lerp(tip,.183+.163*j),tip-q,.043,.006,GOLD,11)
        palm=P("Helper - gripping tool "+side,"Hand"+side)
        palm.oval(tip,(.043,.043,.035),GOLD,9,5)
        for j in [-1,1]:
            wire(palm,[tip,tip+X*j*.033-Z*.031-Y*.019,tip+X*j*.039-Z*.059-Y*.039,
                       tip+X*j*.02-Z*.078-Y*.049],[.014,.016,.014,.009],STORM,8,2)
        pivot("Wheel"+side,(s*.104,0,.091),"Body")
        wheel=P("Helper - driving wheel "+side,"Wheel"+side)
        center=V((s*.105,0,.092))
        wheel.disk(center,s*X,.091,.078,COAL,25)
        raised(wheel,center+s*X*.041,s*X,.065,GOLD,.014,coral,13)
        for j in range(8):
            n=Y*cos(j*pi/4)+Z*sin(j*pi/4)
            wheel.oval(center+s*X*.049+n*.044,(.007,)*3,BRONZE,7,4)
    for j in range(5):
        panel(head,((j-2)*.021,-.201,.502),.009,.015,.024,COAL)
    wire(head,[(0,0,.724),(0,0,.833)],.019,GOLD,10,1)
    rotor=P("Helper - walnut rotor","Rotor")
    rotor.oval((0,-.008,.823),(.044,.044,.041),GOLD,12,6)
    for s in [-1.,1.]:
        wire(rotor,[(0,0,.822),(.114*s,.011*s,.834),(.239*s,.029*s,.841),
                    (.307*s,.078*s,.839)],[(.018,.013),(.038,.014),(.047,.009),(.006,.003)],
             lambda i,j:coral if j>6 else OAK,9,3,Y)
    rotor.oval((0,-.008,.863),(.022,.022,.018),EMBERS,9,6)


def generate(name):
    if name=="Slime":
        slime()
    else:
        helper()
