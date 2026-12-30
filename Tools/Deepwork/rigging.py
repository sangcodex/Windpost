"""A worn timber set and the mine's service hoist."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Worksites'))
from frame import *
from math import ceil

PIT=colors("Wood","69402a 77452f 7e5238 6e4736 734834 75543b 876342")
OLD=colors("Wood","895530 a15f35 99693f 875537 775033")
OIL=colors("Metal","3b3a3e 373439 40393a 2d313a 564339")
WET=colors("Stone","29343c 354249 41404a 344649 292e3b 444350")
TORCH="Glow_ffb94e"
SULFUR="Paint_e6a029"
RED="Paint_a43b27"
DARK="Metal_22232c"
MICA="Eye_91edff"
MIST="Ceramic_56bbb5"
CLOTH="Fabric_a74232"


def stud(p,axis=FRONT,r=.023):
    p=V(p)
    d=V(axis).normalized()
    turned(p,[(0,r*1.29),(.13*r,1.24*r),(.51*r,r),(.86*r,.871*r)],pick(OIL),8,d,False)
    turned(p+d*.81*r,[(0,.87*r),(.11*r,.842*r)],BRONZE,6,d,False)


def chain(a,b,count,r=.036,mat=DARK):
    a,b=V(a),V(b)
    u,v,t=frame(b-a)
    step=(b-a).length/count
    ht=(step+.36*r)*.593
    for j in range(count):
        p=a.lerp(b,(j+.5)/count)
        d=u if j%2 else v
        ring_pts=[p+t*ht*cos(angle)+d*r*sin(angle) for angle in [i*tau/10 for i in range(10)]]
        pipe(ring_pts,r*.239,mat if j%3 else BRONZE,5,True)


def sheave(p,r,thickness,mat=IRON):
    c=V(p)
    d=FRONT
    axis=p
    segment=thickness*.5
    for v in [-1,1]:
        ring(c+Y*(segment*v),r,.061*r,mat,FRONT,29,5)
        ring(c+Y*(segment*v),.789*r,.046*r,BRONZE,FRONT,25,5)
        for j in range(10):
            n=X*cos(tau*j/10)+UP*sin(tau*j/10)
            stud(c+n*.874*r+Y*segment*v,Y*v,.047*r)
    turned(c,[(-segment,r*.786),(-segment,r),(-segment*.69,r*.894),
              (.691*segment,r*.895),(segment,r),(segment,r*.787)],mat,29,FRONT,caps=False)
    turned(c,[(-segment*1.57,r*.212),(-segment*1.28,r*.219),(-segment*.84,r*.171),
              (segment*.84,r*.173),(segment*1.31,r*.218),(segment*1.55,r*.21)],BRONZE,15,FRONT)
    for i in range(8):
        n=X*cos(tau*i/8)+UP*sin(tau*i/8)
        beam(c+n*.146*r,c+n*.829*r,.121*r,mat,.104*r,Y)
    stud(c+d*(segment*1.57),d,r*.142)


def mine_light(p,s,tag):
    with place(p,scale=s):
        locator(tag,(0,0,0))
        with block("Pit lamp - cage and wick"):
            turned((0,0,0),[(-.243,.054),(-.216,.132),(-.194,.134),(-.163,.104),
                              (-.15,.087)],DARK,11)
            turned((0,0,0),[(-.162,.091),(-.134,.105),(.112,.106),(.148,.076)],TORCH,13)
            for z in [-.143,.136]:
                ring((0,0,z),.104,.012,GOLD,UP,14)
            for j in range(7):
                v=X*cos(tau*j/7)+Y*sin(tau*j/7)
                pipe([v*.139-UP*.185,v*.117-UP*.116,v*.117+UP*.113,v*.143+UP*.151],.009,BRONZE,5)
            turned((0,0,0),[(.137,.108),(.158,.154),(.181,.165),(.197,.147),
                              (.231,.081),(.264,.042)],pick(OIL),11)
            ring((0,0,.274),.056,.012,BRASS,Y,13)


def sigil(p,scale=1.,alert=False):
    with place(p,scale=scale):
        with block("Mine sign - trimmed enamel",.006):
            outline([(-.261,-.118),(-.196,-.237),(.196,-.237),(.261,-.118),
                     (.261,.147),(.164,.239),(-.164,.239),(-.261,.147)],0,.052,BRONZE)
            turned((0,0,0),[(.018,.213),(.042,.208),(.053,.201)],RED if alert else SEA,23,FRONT)
            for u in [-.192,.192]:
                for j in [-1,1]:
                    stud((u,-.031,.153*j),FRONT,.013)
        with block("Mine sign - crossed tools"):
            ring((0,-.057,0),.184,.009,GOLD,FRONT,23)
            if alert:
                outline([(-.015,-.06),(-.033,.024),(-.03,.115),(.03,.115),
                         (.033,.024),(.015,-.06)],-.071,.015,CREAM)
                ball((0,-.071,-.102),.024,CREAM)
            else:
                for s in [-1.,1.]:
                    with place((0,-.063,0),rot=(0,.709*s,.0)):
                        rod((0,0,-.142),(0,0,.113),.0127,GOLD,7)
                        if s<0:
                            box((0,0,.11),(.111,.036,.046),BUTTER)
                        else:
                            pipe([(-.094,0,.08),(-.043,0,.097),(0,0,.113),(.061,0,.105),(.094,0,.08)],
                                 [.004,.014,.023,.013,.004],CREAM,6)


def gantry():
    with block("Adit set - pine posts, head timber and lintel",.014,2):
        box((0,0,4.643),(6.194,.57,.459),pick(PIT))
        box((0,.018,4.962),(6.201,.481,.155),pick(OLD))
        for s in [-1.,1.]:
            x=2.784*s
            box((x,0,2.288),(.428,.472,4.469),pick(PIT))
            box((x,0,.136),(.601,.664,.272),pick(WET))
            box((x,0,.309),(.547,.606,.08),BRONZE)
            box((x,0,4.317),(.529,.572,.197),pick(OLD))
            box((x,-.267,2.346),(.137,.073,3.956),pick(OLD))
            # All bracing is kept outside the central walking rectangle.
            beam((s*2.788,0,3.248),(s*1.976,0,4.491),.229,OAK,.284,Y)
            for j in [-1,1]:
                beam((x,0,1.967),(x,.56*j,.088),.133,BARK,.151,X)
                box((x,.502*j,.128),(.317,.288,.189),pick(PIT))
                box((x,.614*j,.084),(.371,.109,.128),IRON)
        for j in range(9):
            box(((j-4)*.652,.074,5.061),(.178,1.018,.174),pick(PIT),(.0,-.016+.011*j,.0))
        for j in range(4):
            box((0,.313-j*.232,5.172),(6.093,.217,.071),pick(PIT))
    with block("Adit set - iron shoes, scarring, forged joints"):
        for s in [-1.,1.]:
            x=s*2.78
            for z,w,d,h in [(.436,.476,.63,.183),(.581,.478,.587,.061),
                            (1.721,.478,.626,.116),(3.179,.48,.627,.139),
                            (4.097,.482,.626,.143),(4.774,.498,.648,.394)]:
                box((x,-.014,z),(w,d,h),pick(OIL))
                for dx in [-.144,.144]:
                    for sy in [-1.,1.]:
                        stud((x+dx,sy*d*.5-.014,z),Y*sy,.033 if h>.1 else .019)
            for dx in [-1,1]:
                for j in range(3):
                    p=V((x+dx*U(.081,.161),-.242,U(.741,3.479)))
                    pipe([p,p+UP*.121+X*.024,p+UP*.338+X*.021,p+UP*.545-X*.012],
                         [.001,.006,.004,.001],ESPRESSO,4)
            beam((s*2.657,-.174,3.508),(s*2.136,-.174,4.326),.066,IRON)
            for j in range(4):
                p=V((s*(2.622-.14*j),-.203,3.541+.224*j))
                stud(p,r=.027)
            for j in range(3):
                x0=s*(1.109+j*.433)
                box((x0,.0,4.744),(.111,.616,.647),pick(OIL))
                for h in [4.486,4.772]:
                    stud((x0,-.318,h),r=.032)
    with block("Adit set - braided safety line"):
        for side,s in [("L",1),("R",-1)]:
            p=V((2.282*s,-.298,4.396))
            chain(p,p-UP*.832,7,.045)
            ring(p,.079,.02,BRONZE,FRONT,14)
            beam(p+Y*.241,p-Y*.119,.059,IRON)
            mine_light(p-UP*1.052,.79,"Lamp"+side)
            rope((.445*s,-.33,4.858),(s*2.038,-.347,4.913),.161,.023,CORD)
            rope((.558*s,-.283,4.798),(s*2.082,-.271,4.978),.089,.017,IRON)
            for h in [1.281,2.211]:
                wrap((s*2.781,0,h),r=.331,rows=3)
        for x in [-1.645,1.645]:
            p=V((x,-.387,4.776))
            rod(p+Y*.221,p-Y*.107,.055,BRASS)
    for label,s in [("L",1),("R",-1)]:
        p=V((s*1.645,-.382,4.776))
        with pivot("Cog"+label,p):
            with block("Adit set - running return pulley"):
                sheave(p,.222,.107)
    with block("Adit set - wagon road sign",.011):
        for j in range(3):
            box((0,-.317,4.594+j*.185),(1.642-j*.054,.113,.179),pick(OLD))
        for s in [-1,1]:
            box((s*.626,-.376,4.768),(.089,.094,.628),BRONZE)
            for i in [0,1]:
                box((s*(.31+.153*i),-.41,4.788),(.059,.027,.326),SULFUR)
    sigil((0,-.442,4.788),1.11)
    with block("Adit set - service loop and coiled rope"):
        for i in range(5):
            ring((2.736,-.314-i*.039,1.377),.294-i*.022,.022,CORD,Y,25,6)
        ring((2.735,-.433,1.63),.117,.02,BRONZE,X,12,5)
        pipe([(2.714,-.294,1.152),(2.617,-.219,.783),(2.385,-.269,.097),
              (2.517,-.513,.029)],.017,CORD,5)
        for i in range(4):
            p=V((-2.789,-.359,.895+.127*i))
            box(p,(.396,.023,.069),SULFUR,(0,.289,.0))


def cage():
    # The moving leaf and hook retain their own frames even when parented to the car.
    with pivot("Cage",(0,0,0)):
        with block("Rescue lift - sole, runners and carriage",.009):
            box((0,0,.051),(1.642,1.425,.101),pick(OIL))
            for j in range(9):
                box((0,(j-4)*.153,.146),(1.60,.147,.079),pick(OLD))
            for side in [-1.,1.]:
                box((0,side*.694,.133),(1.625,.079,.124),BRONZE)
                box((side*.791,0,.143),(.07,1.392,.128),BRONZE)
                for h in [-1.,1.]:
                    p=V((.736*side,.632*h,0))
                    box(p+UP*1.236,(.109,.111,2.274),pick(OIL))
                    for z in [.271,1.108,2.195]:
                        box(p+UP*z,(.146,.142,.116),BRONZE)
                    box(p+UP*2.374,(.193,.169,.111),pick(OLD))
                box((0,side*.645,2.296),(1.59,.106,.147),DARK)
                box((.748*side,0,2.321),(.113,1.384,.202),DARK)
            for j in range(7):
                box(((j-3)*.214,0,2.422),(.204,1.382,.043),pick(PIT))
        with block("Rescue lift - rock guard and diagonal straps"):
            for side in [-1.,1.]:
                x=.748*side
                for j in range(6):
                    rod((x,(j-2.5)*.183,.181),(x,(j-2.5)*.183,2.271),.021,IRON,8)
                for h in [.37,1.052,1.952]:
                    box((x,0,h),(.074,1.287,.076),BRONZE)
                for v in [-1,1]:
                    beam((x,-.604*v,.26),(x,.604*v,1.004),.039,IRON,.046,X)
                for j in range(8):
                    p=V(((j-3.5)*.183,.632,.203))
                    rod(p,p+UP*2.086,.022,IRON,8)
                for h in [.43,1.105,1.958]:
                    box((0,.639,h),(1.442,.076,.061),pick(PIT))
                for y in [-.641,.641]:
                    for z in [.272,1.11,2.2]:
                        stud((side*.738,y-.069,z),r=.022)
                for y in [-.58,.58]:
                    corner=V((.717*side,y,2.481))
                    ring(corner,.079,.021,BRONZE,X,13,6)
                    chain(corner,UP*3.341,11,.049)
            for i in range(12):
                x=(i-5.5)*.124
                box((x,-.746,.124),(.075,.013,.097),SULFUR,(0,.37,.0))
            q=V((0,-.678,2.323))
            box(q,(.688,.058,.151),RED)
            box(q-Y*.031,(.29,.03,.129),CREAM)
            box(q-Y*.049,(.128,.015,.035),RED)
            box(q-Y*.051,(.032,.015,.098),RED)
            rope((-.671,.547,2.188),(.609,.562,2.163),.27,.012,BRONZE)
            for s in [-1.,1.]:
                rope((s*.67,.181,1.918),(s*.67,-.385,1.918),.129,.011,CORD,8)
        with place((.738,-.663,2.079),scale=.56):
            mine_light((0,0,0),1.,"LampL")
        with place((-.738,-.663,2.079),scale=.56):
            mine_light((0,0,0),1.,"LampR")
        with block("Rescue lift - packed canvas and abandoned hardhat"):
            for j in range(4):
                ring((.521,.347,.209+j*.032),.127,.017,CORD,UP,14,5)
            p=V((-.479,.376,.191))
            turned(p,[(0,.167),(.026,.181),(.036,.138),(.084,.13),
                     (.146,.082),(.163,.039)],SULFUR,17)
            ring(p+UP*.047,.141,.015,CEDAR,UP,17,5)
            turned(p+UP*.071-Y*.126,[(0,.053),(.037,.054),(.05,.045)],DARK,13,FRONT)
            rod(p+UP*.071-Y*.174,p+UP*.071-Y*.181,.036,TORCH,9)
    for name in ["LampL","LampR"]:
        bpy.data.objects["WP_"+name].parent=bpy.data.objects["WP_Cage"]
    with pivot("Gate",(-.664,-.671,.212)):
        with block("Rescue lift - gated half-leaf",.006):
            for z in [.25,.972,1.174]:
                box((0,-.677,z),(1.336,.074,.073),IRON)
            for s in [-1,1]:
                box((.642*s,-.677,.703),(.063,.078,.943),BRONZE)
                beam((.614*s,-.683,.29),(-.614*s,-.683,.931),.054,IRON,.042,Y)
                for j in range(4):
                    box((s*(.084+.149*j),-.676,.609),(.027,.037,.66),pick(OIL))
            box((.513,-.716,1.066),(.174,.081,.183),SULFUR)
        with block("Rescue lift - latch and hinge pins"):
            for z in [.318,1.081]:
                turned((-.666,-.669,z),[(-.079,.064),(.065,.063),(.08,.039)],DARK,11)
            ring((.501,-.771,1.107),.049,.009,GOLD,Y,13)
            box((.502,-.774,1.044),(.09,.034,.077),BRONZE)
            rivet((.507,-.795,1.041),r=.012)
    with pivot("Hook",(0,0,3.36)):
        with block("Rescue lift - spliced chain and swivel"):
            ring((0,0,3.293),.098,.023,GOLD,Y,18,7)
            pipe(bezier((0,0,3.628),(-.303,0,3.241),(.144,0,3.181),(.118,0,3.467),17),
                 .039,DARK,9)
            turned((0,0,3.618),[(-.012,.042),(.026,.071),(.046,.042),(.119,.048),
                                  (.161,.075),(.194,.048)],BRONZE,11)
            chain((0,0,3.773),(0,0,4.421),6,.041)
    for label in ["Gate","Hook"]:
        bpy.data.objects["WP_"+label].parent=bpy.data.objects["WP_Cage"]
