"""Expansion pieces for lots wider or longer than the main dwelling."""
from math import atan2, sqrt

from geo import *
from palette import *
from joinery import arch, moulding, window, brace
from details import (ivy, hydrangea, climbing_rose, hollyhocks, flowerbox, lantern,
                     cask, woodpile, leaf, bloom, bouquet)


COPPER = colors('Metal','2b5960 315f66 365d61 316467 3d6d6a 285560')
GLAZE = colors('Glass','53635f 607772 718780 557278 596f70 5d7271 617770')
VELVET = 'Paint_2e595c'
FIR = 'Paint_3c7167'


def arcade(width,count,z0=.371,h=1.803):
    with block('Greenhouse ashlar',.009):
        for i in range(count):
            step=width/count
            x=step*(i+.5)-width*.5
            for j in range(2):
                box((x,.059,(j+.5)*.5*z0),(step-.009,.194,.5*z0-.004),pick(SLATE))
        box((0,.038,z0),(width+.026,.206,.063),pick(TRIM))
        box((0,.027,z0+h),(width+.056,.151,.107),VELVET)
    with block('Garden bay panes'):
        step=width/count
        for i in range(count):
            x=step*(i+.5)-width*.5
            with place((x,0,z0)):
                for low, high in [(0,.276),(.276,1.332),(1.332,h)]:
                    box((0,.018,(low+high)*.5),(step,.04,high-low),pick(GLAZE))
                    box((0,-.025,high),(step,.06,.047),VELVET)
                box((0,-.026,h*.5),(.025,.032,h),FIR)
                for sign in [-1,1]:
                    r=step*.414*sign
                    path=bezier((r,-.043,1.336),(r,-.044,1.58),(.046*sign,-.04,1.604),(0,-.042,h-.037),8)
                    pipe(path,.013,BRONZE,5)
                ring((0,-.056,1.508),.069,.013,BRASS,FRONT,12,6)
                rod((0,-.056,1.46),(0,-.056,1.56),.012,BRASS,6)
        for i in range(count+1):
            x=step*i-width*.5
            p=V((x,-.033,z0))
            turned(p,[(0,.067),(.092,.062),(.148,.038),(h-.157,.035),(h-.09,.052),(h,.069)],pick(COPPER),8)
            for off in [.134,1.329,h-.129]:
                ring(p+UP*off,.044,.009,BRASS,UP,8,5)


def greenhouse_door():
    locator('AnnexDoor',(0,-.077,.136))
    with block('Paired thresholds',.009):
        box((0,.02,.01),(1.335,.421,.239),SLATE[5])
        for sign in [-1,1]:
            box((sign*.296,-.194,.072),(.57,.191,.126),TRIM[3])
        for x in [-.607,.607]:
            box((x,-.034,1.168),(.107,.14,2.139),VELVET)
            box((x,-.074,2.138),(.144,.178,.066),OAK)
        for s in [-1,1]:
            box((s*.29,.021,1.154),(.567,.066,2.06),FIR)
            box((s*.287,-.022,.364),(.43,.066,.34),VELVET)
            box((s*.287,-.046,.366),(.37,.032,.242),FIR)
            for j in range(4):
                box((s*.287,-.033,.801+.367*j),(.454,.036,.326),pick(DARK_GLASS))
            box((s*.287,-.074,1.354),(.024,.031,1.473),OAK)
            for i in range(5):
                box((s*.287,-.064,.617+i*.367),(.546,.031,.033),VELVET)
            for x in [s*.044,s*.531]:
                box((x,-.061,1.352),(.045,.039,1.482),VELVET)
        box((0,-.073,2.204),(1.468,.241,.108),VELVET)
        box((0,-.075,2.264),(1.476,.269,.033),BRASS)
    with block('Paired drop pulls'):
        for s in [-1,1]:
            box((s*.079,-.082,1.219),(.066,.062,.217),DARK_GOLD)
            for z in [1.132,1.276]:
                rod((s*.079,-.111,z),(s*.079,-.156,z),.017,GOLD,7)
            rod((s*.079,-.156,1.132),(s*.079,-.156,1.276),.024,BRASS,7)


def glass_gable(y):
    with place((0,y,0),rot=pi if y>0 else 0):
        with block('Lantern transom'):
            rim=arch(0,2.171,1.272,.854,24)
            for i in range(24):
                outline([(0.,2.171),rim[i],rim[i+1]],.057,.062,pick(GLAZE))
            for i in range(13):
                q=V((rim[2*i][0],-.016,rim[2*i][1]))
                beam((0,-.016,2.171),q,.037,VELVET,.037,Y)
            moulding(0,-.053,2.171,1.307,.892,.094,.107,VELVET,24)
            moulding(0,-.094,2.171,.655,.427,.048,.078,BRASS,18)
            outline(arch(0,2.171,.388,.319,14),-.099,.083,'Glass_bf934f')
            moulding(0,-.157,2.171,.394,.323,.048,.032,VELVET,14)
            for i in [-1,0,1]:
                rod((0,-.177,2.19),(.244*i,-.177,2.19+.268-.062*abs(i)),.016,BRASS,6)


def greenhouse_roof():
    def p(a,t,offset=0.0):
        return V(((1.291+offset)*cos(a*pi),3.58*(t-.5),2.168+(.889+offset)*sin(a*pi)))
    n=16
    with block('Garden roof panels'):
        for i in range(n):
            for j in range(6):
                a,b,c,d=p(i/n,j/6),p((i+1)/n,j/6),p((i+1)/n,(j+1)/6),p(i/n,(j+1)/6)
                prism([a,b,c,d],(p(i/n,j/6,-.034)-a),pick(COPPER))
        for i in range(n+1):
            rod(p(i/n,0,.018),p(i/n,1,.018),.022,OXIDE,6)
        for j in range(7):
            pipe([p(i/n,j/6,.026) for i in range(n+1)],.026,BRONZE,7)
        box((0,0,3.078),(.129,3.639,.095),OXIDE)
        for j in range(11):
            y=3.491*(j/10-.5)
            turned((0,y,3.102),[(0,.061),(.028,.048),(.074,.014),(.137,.009)],BRASS,6)
            if j<10:
                pipe(bezier((0,y,3.169),(0,y+.077,3.048),(0,y+.277,3.063),(0,y+.349,3.169),7),.014,DARK_GOLD,5)


def conservatory():
    with place((0,-1.795,0)):
        greenhouse_door()
        for s in [-1,1]:
            with place((s*.962,0,0)):
                arcade(.661,2)
                flowerbox(0,-.053,.159,.621,1 if s>0 else 3)
    with place((0,1.796,0),rot=pi):
        arcade(2.55,6)
        ivy((.874,-.135,2.184),1.681,.628,4)
    with place((1.295,0,0),rot=pi*.5):
        arcade(3.599,8)
        for x in [-.894,.894]:
            flowerbox(x,-.061,.219,1.223,1 if x<0 else 2)
        ivy((1.684,-.124,2.181),1.749,.757,4)
        ivy((-.447,-.124,2.18),.776,1.257,4)
        hollyhocks(-.003,-.159,.015,.794)
    with block('Abutment panel',.011):
        box((-1.299,0,1.023),(.102,3.587,2.318),WALL)
        for i in range(7):
            box((-1.306,3.523*(i/6-.5),1.043),(.078,.101,2.337),OXIDE)
    watering_can(1.752,.008,.008)
    arbor_spray(-.816,-1.918,2.374)
    with place((1.471,.358,2.251),rot=pi*.5):
        arbor_spray(0,0,0)
    glass_gable(-1.796)
    glass_gable(1.796)
    greenhouse_roof()
    with block('Spandrel lights'):
        for y in [-1.78,1.78]:
            for s in [-1,1]:
                x=s*1.258
                rod((x,y,.11),(x,y,2.261),.069,OXIDE,9)
                ball((x,y,2.264),.081,BRASS,8,4)
        box((0,1.775,.021),(2.694,.155,.296),pick(SLATE))
    with block('Rain leaders'):
        for y in [-1.623,1.623]:
            pipe([(1.287,y,2.162),(1.413,y,1.998),(1.413,y,.474),(1.438,y,.322),(1.502,y,.194)],.045,OXIDE,8)
            for h in [.627,1.66]:
                turned((1.413,y,h),[(0,.053),(.041,.06)],DARK_GOLD,8)


def lean_z(x):
    return 3.373-.29*(x+1.55)


def lean_roof():
    with block('Riven cedar roof',.009):
        for i in range(17):
            y=.234*(i-8)
            box((.082,y,lean_z(.082)),(3.383,.233,.116),BARK,(0,.282,0))
            for j in range(5):
                x=-1.192+j*.637
                box((x,y,lean_z(x)+.099+U(-.006,.006)),(.729,.228,.051),pick(GRAIN),(.0,.208,.0))
        for s in [-1,1]:
            box((.108,s*1.981,lean_z(.108)+.036),(3.422,.077,.208),OAK,(0,.282,.0))
            box((.119,s*2.018,lean_z(.119)+.044),(3.438,.046,.038),PINE,(0,.282,.0))
        box((1.708,0,lean_z(1.708)),(.089,4.032,.178),CEDAR)
        for i in range(8):
            y=(i-3.5)*.544
            beam((-1.52,y,lean_z(-1.52)-.1),(1.671,y,lean_z(1.671)-.102),.139,pick(GRAIN),.103,Y)
    with block('Cedar nailheads'):
        for i in range(17):
            y=.234*(i-8)
            for j in range(5):
                x=-.928+j*.637
                rod((x,y,lean_z(x)+.118),(x,y,lean_z(x)+.162),.019,BRONZE,6)
        rod((1.781,-2.028,2.382),(1.781,2.028,2.382),.066,OXIDE,10)
        for i in range(8):
            y=(i-3.5)*.561
            ring((1.781,y,2.382),.066,.009,DARK_GOLD,Y,10,5)
        pipe([(1.783,1.766,2.38),(1.783,1.766,2.257),(1.677,1.766,2.136),
              (1.663,1.766,.271),(1.744,1.766,.166)],.058,OXIDE,9)


def split_doors():
    locator('AnnexDoor',(0,-.143,.139))
    with block('Rollback door',.006):
        for s in [-1,1]:
            x=s*.369
            box((x,-.046,1.217),(.718,.106,2.048),ESPRESSO)
            for j in range(5):
                box((x+.135*(j-2),-.11,1.211),(.131,.044,2.049),pick(HONEY))
            for h in [.281,1.336,2.143]:
                box((x,-.157,h),(.728,.062,.114),GRAIN[1])
            for offset in [-.314,.314]:
                box((x+offset,-.177,1.202),(.089,.084,2.003),CEDAR)
            beam((x-.255*s,-.172,.334),(x+.253*s,-.172,1.291),.042,GRAIN[3],.088,Y)
            for j in [-1,1]:
                for k in [0,1]:
                    box((x+j*.132,-.159,1.566+k*.328),(.234,.038,.304),pick(GLASS))
            for j in [-1,1]:
                box((x+j*.266,-.179,1.727),(.034,.044,.697),VELVET)
            box((x,-.178,1.729),(.032,.044,.701),VELVET)
            box((x,-.18,1.733),(.578,.044,.038),VELVET)
        box((0,-.154,.06),(1.759,.424,.161),SLATE[3])
        box((0,-.187,.171),(1.644,.309,.082),pick(TRIM))
    with block('Sliding rail'):
        box((0,-.168,2.378),(2.472,.077,.073),IRON)
        for sign in [-1,1]:
            for offset in [.214,.605]:
                p=V((sign*offset,-.179,2.421))
                rod(p,p+FRONT*.069,.073,SEAM,10)
                rod(p,p+FRONT*.089,.034,BRASS,7)
                box((p.x,-.216,2.261),(.073,.037,.281),IRON)
                rod((p.x,-.227,2.173),(p.x,-.256,2.173),.027,DARK_GOLD,7)
            for h in [.374,1.265]:
                box((sign*.533,-.227,h),(.341,.036,.071),IRON)
                for u in [.41,.621]:
                    rod((u*sign,-.236,h),(u*sign,-.259,h),.014,BRASS,6)
            for h in [.827,1.027]:
                rod((.068*sign,-.209,h),(.068*sign,-.299,h),.023,BRASS,6)
            rod((.068*sign,-.299,.827),(.068*sign,-.299,1.027),.023,DARK_GOLD,7)


def hand_saw():
    with block('Hand saw'):
        blade = [(-.343,.142),(.251,.142),(.251,-.033)]
        for i in range(17):
            x=.251-i*.035
            z=-.033+i*.005
            blade.extend([(x-.018,z-.018),(x-.033,z+.005)])
        outline(blade,0,.021,'Metal_8c9b9b')
        grip=[(.267,.152),(.402,.153),(.434,.081),(.403,-.047),(.271,-.05)]
        pipe([(x,-.009,z) for x,z in grip],.031,ENAMEL,8,closed=True)
        for z in [.111,-.014]:
            rod((.261,-.026,z),(.261,-.051,z),.017,GOLD,7)


def plane():
    with block('Bench plane',.007):
        box((0,0,.043),(.319,.117,.072),CEDAR)
        box((0,-.006,.011),(.327,.119,.017),IRON)
        box((0,0,.106),(.033,.087,.113),IRON,(0,.41,0))
        pipe(bezier((-.121,0,.064),(-.144,0,.212),(-.065,0,.196),(-.066,0,.058),9),.021,OAK,7)
        turned((.113,0,.057),[(0,.021),(.031,.017),(.057,.029),(.07,.021)],DARK_GOLD,7)


def workbench():
    with block('Bench joinery',.009):
        for j in range(4):
            box((0,-.153*j-.071,.839),(2.084,.149,.096),pick(HONEY))
        for s in [-1,1]:
            for y in [-.133,-.467]:
                box((s*.864,y,.436),(.129,.111,.841),GRAIN[1])
            box((0,-.197+s*.09,.235),(1.781,.174,.078),pick(GRAIN))
            box((s*.864,-.31,.164),(.119,.456,.117),CEDAR)
            beam((s*.866,-.486,.438),(s*.412,-.486,.781),.068,OAK,.082,Y)
        box((0,-.555,.723),(1.938,.084,.124),OAK)
        for j in range(5):
            box((0,-.046,1.313+j*.155),(1.994,.059,.151),pick(GRAIN))
        for s in [-1,1]:
            box((s*.992,-.052,1.631),(.064,.108,.779),OAK)
    with block('Vise screw'):
        box((-.737,-.657,.737),(.356,.101,.216),VELVET)
        rod((-.734,-.677,.748),(-.734,-.808,.748),.062,IRON,8)
        rod((-.853,-.773,.62),(-.627,-.773,.875),.017,GOLD,7)
        for p in [(-.853,-.773,.62),(-.627,-.773,.875)]:
            ball(p,.027,DARK_GOLD,6,3)
        for i in range(9):
            x=-.908+i*.219
            rod((x,-.616,.728),(x,-.63,.728),.021,BRASS,7)
            for z in [1.311,1.925]:
                rod((x,-.061,z),(x,-.1,z),.013,ESPRESSO,6)
        for i in range(7):
            x=i*.207-.901
            rod((x,-.07,1.815),(x,-.154,1.815),.019,BRASS,6)
        for j in range(5):
            x=.416+j*.109
            z=1.39+U(0,.095)
            box((x,-.147,z),(.061-.006*j,.031,.301),'Metal_91a1a1')
            turned((x,-.147,z+.14),[(0,.022),(.029,.038),(.164,.034),(.19,.047),(.205,.037)],pick([OAK,OXBLOOD,SEA]),8)
            ring((x,-.147,z+.159),.033,.009,BRASS,UP,8,5)
        box((.624,-.188,1.478),(.671,.054,.068),OAK)
        for j in [-1,1]:
            rod((.617+j*.291,-.191,1.473),(.617+j*.291,-.223,1.473),.014,BRASS,7)
        p=V((.151,-.113,1.779))
        rod(p-UP*.46,p,.036,OAK,7)
        box(p,(.243,.086,.095),IRON)
        box(p+X*.113,(.046,.115,.106),BRONZE)
    with place((-.477,-.134,1.673),rot=(0,.146,0)):
        hand_saw()
    with place((-.113,-.378,.89),rot=.193):
        plane()
    with block('Timber offcuts',.004):
        for j in range(6):
            z=.318+j*.073
            box((-.169,-.239,z),(.74+U(-.076,.152),.263,.068),pick(HONEY),(0,0,U(-.052,.071)))
        for i in range(3):
            box((.568,-.291,.936+i*.079),(.622,.193,.073),pick(HONEY),(0,0,U(-.077,.12)))
        box((-.722,-.197,.903),(.387,.298,.014),LACE,(0,0,.081))
    model_boat(-.693,-.294,.911)
    with block('Beeswax and shavings'):
        for j in range(12):
            with place((U(.08,.816),U(-.576,-.429),.911),rot=U(-1,1)):
                path=[(.022*cos(i*.96),i*.006,.021*sin(i*.96)) for i in range(11)]
                pipe(path,.006,PINE,4)
        for j in [-1,1]:
            turned((.596+j*.097,-.237,.317),[(0,.096),(.045,.101),(.181,.083),(.227,.072),(.234,.011)],
                   'Ceramic_b27346',10)


def workshop():
    lean_roof()
    with block('Tool shed lining'):
        outline([(-1.5,-.21),(1.475,-.21),(1.475,lean_z(1.475)),(-1.5,lean_z(-1.5))],.0,3.715,CEDAR)
        box((0,0,.033),(3.035,3.743,.372),MORTAR)
    for side in [-1,1]:
        with place((0,side*1.853,0),rot=pi if side>0 else 0):
            with block('Vertical feather boards',.005):
                for i in range(18):
                    x=(i-8.5)*.166
                    h=lean_z(-x*side)-.241
                    box((x,-.007,.201+h*.5),(.163,.044,h),pick(GRAIN))
                for i in range(7):
                    box(((i-3)*.43,-.029,.088),(.422,.147,.252),pick(SLATE))
                for sign in [-1,1]:
                    h=lean_z(-1.439*sign*side)
                    box((sign*1.441,-.027,.102+h*.5),(.134,.128,h-.231),OAK)
                beam((-1.464,-.057,lean_z(1.464*side)-.187),(1.462,-.057,lean_z(-1.462*side)-.187),
                     .105,CEDAR,.141,Y)
    with place((-.192,-1.87,0)):
        split_doors()
        lantern(1.215,-.039,1.958,.924)
        woodpile(1.224,-.143,0,.746,5)
        hollyhocks(-.984,-.233,.008,.693,CREAM)
    with place((1.482,0,0),rot=pi*.5):
        with block('Workshop rails',.009):
            for i in range(9):
                box(((i-4)*.414,-.022,.13),(.406,.172,.268),pick(SLATE))
            for h in [.294,1.018,2.126]:
                box((0,-.027,h),(3.639,.088,.116),OAK)
            for x in [-1.772,-.92,1.251,1.767]:
                box((x,-.029,1.26),(.095,.115,2.221),CEDAR)
        with place((.073,-.072,0)):
            workbench()
        cask(-1.409,-.458,.011,.837)
        lantern(-1.331,-.157,1.857,.694)
        ivy((1.481,-.177,2.163),1.621,.699,5)
        pulley(-1.613,-.096,1.812)
    with place((0,1.884,0),rot=pi):
        window(-.015,0,.829,1.132,1.191,'shutters',VELVET,1,False)
        woodpile(.411,-.05,.014,1.471,4)
        ivy((.83,-.193,2.885),1.434,.641,4)
        climbing_rose(1.123,-.153,.023,2.443,.553)
        hollyhocks(-1.157,-.203,.015,1.011,PINK)


def loveseat():
    with block('Garden settle',.009):
        for j in range(6):
            box((0,-.112*j,.448),(2.661,.106,.053),pick(HONEY))
        for side in [-1,1]:
            for y in [-.051,-.524]:
                beam((side*1.137,y,.021),(side*1.062,y,.436),.091,CEDAR)
                box((side*1.109,y,.576),(.091,.089,.257),OAK)
            box((side*1.102,-.264,.711),(.152,.697,.081),pick(HONEY))
            beam((side*1.124,.057,.217),(side*1.124,.126,1.199),.071,OAK)
        for j in range(14):
            x=(j-6.5)*.161
            h=.617+.087*cos(x*2.697)
            box((x,.028,.514+h*.5),(.134,.043,h),pick(HONEY),tilt=(-.159,0,0))
        pipe([(x,.123,1.131+.088*cos(2.697*x)) for x in (i*.11 for i in range(-11,12))],.037,CEDAR,8)
        box((0,-.514,.394),(2.553,.077,.084),GRAIN[4])
    with block('Striped seat cushions',.027,2):
        for j in [-1,1]:
            box((j*.686,-.241,.517),(.625,.509,.102),pick([OXBLOOD,FIR]))
            box((j*.743,-.011,.768),(.517,.141,.437),'Fabric_edc074',tilt=(-.276,.133*j,0))


def tea_table():
    with block('Little tea table'):
        turned((0,0,0),[(0,.211),(.045,.237),(.121,.089),(.171,.064),(.337,.041),(.429,.103),(.449,.13)],OAK,14)
        turned((0,0,0),[(.448,.367),(.477,.379),(.501,.366)],pick(HONEY),22)
        ring((0,0,.491),.368,.013,CEDAR,UP,22,6)
        turned((-.094,-.123,.498),[(0,.101),(.019,.117),(.027,.072)],LACE,14)
        turned((-.094,-.123,.514),[(0,.044),(.021,.043),(.057,.063),(.097,.069),(.089,.062),(.059,.056)],LACE,14)
        ring((-.094,-.123,.612),.067,.006,BRASS,UP,14,5)
        rod((-.094,-.123,.592),(-.094,-.123,.598),.056,BRONZE,14)
        ring((-.158,-.123,.582),.036,.008,LACE,FRONT,12,5)
        with place((.049,.151,.507),rot=.313):
            box((0,0,.012),(.397,.213,.026),OXBLOOD)
            for sign in [-1,1]:
                box((sign*.097,0,.034),(.186,.197,.019),SIGN,(0,sign*.073,0))
                box((sign*.091,0,.048),(.187,.194,.007),LACE,(0,sign*.158,0))
                for i in range(6):
                    box((sign*.091,(i-2.5)*.022,.054),(.108 if i%3 else .127,.005,.003),OAK,(0,sign*.159,0))
            box((0,-.034,.059),(.017,.267,.008),ENAMEL)


def wicker(x,y,z):
    with place((x,y,z)):
        with block('Suspended baskets'):
            for i in range(3):
                d=V((sin(i*tau/3),cos(i*tau/3),0))
                rod((0,0,.0),d*.241-UP*.53,.011,IRON,5)
            ring((0,0,-.017),.049,.011,DARK_GOLD)
            turned((0,0,-.738),[(.003,.056),(.043,.131),(.096,.172),(.152,.223),(.227,.249)],OAK,13)
            for j in range(4):
                ring((0,0,-.578-.041*j),.227-.033*j,.021,pick(HONEY),UP,14,5)
            bouquet((0,0,-.521),.259,pick([CREAM,PINK,BLUEBELL]),39)


def wisteria(x,y,z,count=6):
    palette=colors('Flower','9f83c9 9480bf ab94da d6beef 8a73ac c4afe7')
    with place((x,y,z)):
        with block('Trailing wisteria'):
            for j in range(count):
                p=V(((j-.5*count)*.123,U(-.184,.136),U(-.089,.069)))
                h=U(.241,.655)
                stem=bezier(p,p-UP*.21,p+V((.219,0,-h*.65)),p-UP*h,9)
                pipe(stem,.007,'Stem_748338',4,caps=False)
                for k,q in enumerate(stem):
                    a=k*2.4
                    v=V((cos(a),sin(a),-.367))
                    if k<3:
                        leaf(q,v*U(.101,.193),U(.033,.071),pick(HERBS))
                    for turn in [v,-v]:
                        center=q+turn*.031
                        bloom(center,turn-UP*.52,.056-.0031*k,pick(palette),pick(palette),3)


def pergola():
    with block('Porch flooring',.005):
        for j in range(20):
            box(((j-9.5)*.217,0,.074),(.213,2.306,.114),pick(HONEY))
        for s in [-1,1]:
            box((s*2.167,0,.071),(.075,2.33,.167),CEDAR)
        box((0,-1.167,.074),(4.49,.097,.169),GRAIN[0])
    with block('Porch stanchions',.008):
        for x in [-1.948,1.948]:
            for y in [-.929,.906]:
                box((x,y,.241),(.311,.311,.483),pick(SLATE))
                box((x,y,.482),(.347,.344,.092),pick(TRIM))
                box((x,y,1.555),(.183,.167,2.218),pick(GRAIN))
                box((x,y,2.528),(.269,.244,.136),OAK)
                for h in [.546,.683,2.411]:
                    box((x,y,h),(.214,.218,.076),OXIDE)
            box((x,.017,2.632),(.173,2.447,.153),OAK)
            for j in range(4):
                box((x,(j-1.5)*.462,.54),(.061,.076,.877),OAK)
            for z in [.299,.94]:
                box((x,0,z),(.103,1.812,.094),CEDAR)
        for y in [-.916,.086,.931]:
            box((0,y,2.69),(4.523,.207,.167),CEDAR)
            for side in [-1,1]:
                box((side*2.208,y,2.701),(.083,.223,.176),PINE)
    for side in [-1,1]:
        for y in [-.911,.915]:
            with place((side*1.948,y,2.565),rot=-side*pi*.5):
                brace(0,0,0,1.05)
    with block('Vine arbor',.009):
        for i in range(13):
            x=(i-6)*.366
            ply=[(-1.263,2.845),(-1.261,2.932),(-1.082,2.881),(.237,2.905),(1.204,2.938),
                 (1.207,2.823),(-1.032,2.767),(-1.071,2.826)]
            prism([(x-.049,y,z) for y,z in ply],(.099,.0,.0),pick(HONEY))
        for i in range(6):
            y=.064+i*.216
            box((0,y,2.955+.029*y),(4.542,.239,.071),pick(GRAIN),tilt=(.102,0,0))
        for side in [-1,1]:
            box((side*2.243,.652,2.989),(.093,1.328,.071),OXIDE,tilt=(.062,0,0))
    with block('Overhead climbers'):
        for i in range(10):
            path=[]
            for j in range(22):
                x=4.286*(j/21-.5)
                p=V((x,-1.018+i*.191+.092*sin(x*3.87+i),3.023+.086*sin(x*4.57+i*1.92)))
                path.append(p)
                for s in [-1,1]:
                    leaf(p,(U(-.104,.125),U(.079,.197)*s,U(-.053,.081)),U(.053,.095),pick(HERBS),True,(0,-.365,1))
            pipe(path,.009,'Stem_657537',5,caps=False)
    with place((0,.816,.134)):
        loveseat()
    with place((-.344,-.367,.139),rot=.147):
        tea_table()
    for side in [-1,1]:
        ivy((side*1.984,-1.083,2.902),2.675,.48,5)
        wisteria(side*1.794,-1.112,2.879,8)
        wicker(side*1.275,-.915,2.677)
        hydrangea(side*1.629,-.48,.141,PINK if side<0 else CREAM,1.135)
        lantern(side*1.919,-1.008,1.97,.794)
    wisteria(.121,-1.086,2.954,6)
    music_chime(-.713,-.904,2.601)
    with place((1.315,.846,2.845),rot=pi):
        wisteria(.06,0,.0,6)


def watering_can(x,y,z):
    with place((x,y,z),rot=-.241):
        with block('Garden watering can'):
            turned((0,0,0),[(0,.146),(.033,.167),(.276,.168),(.322,.131),(.327,.089)],SEA,20)
            rod((0,0,.324),(0,0,.328),.085,SEAM,16)
            for h in [.027,.259]:
                ring((0,0,h),.166,.012,BRASS,UP,20,5)
            pipe(bezier((0,-.119,.302),(.014,-.161,.725),(.011,.149,.719),(0,.116,.304),16),.018,OXIDE,7)
            pipe(bezier((.153,0,.087),(.362,0,.061),(.352,0,.344),(.143,0,.289),12),.019,BRONZE,7)
            pipe([(-.119,0,.071),(-.213,0,.114),(-.412,0,.339),(-.477,0,.371)],
                 [.059,.042,.021,.049],OXIDE,9)
            d=V((-.614,0,.787))
            p=V((-.469,0,.364))
            turned(p,[(0,.034),(.039,.086),(.057,.093)],DARK_GOLD,12,d)
            for i in range(9):
                v=V((.787*cos(i*tau/9),sin(i*tau/9),.614*cos(i*tau/9)))
                rod(p+d*.053+v*.061,p+d*.061+v*.061,.008,BRONZE,5)


def arbor_spray(x,y,z):
    with place((x,y,z)):
        with block('Blooming jasmine'):
            for sign in [-1,1]:
                path=bezier((0,.0,.0),(.14*sign,-.142,-.302),(.46*sign,-.091,-.08),(.632*sign,-.06,-.461),14)
                pipe(path,.012,'Stem_604b35',6)
                for j,p in enumerate(path):
                    for k in [-1,1]:
                        leaf(p,(k*.123,-.092,U(-.149,.04)),U(.052,.083),pick(HERBS),True)
                    if j%2:
                        bouquet(p,.087,pick([CREAM,PINK]),8,.103)


def pulley(x,y,z):
    with place((x,y,z)):
        with block('Shed pulley',.007):
            beam((0,.017,.121),(0,-.342,.212),.057,OAK,.061)
            beam((0,.018,-.195),(0,-.259,.207),.056,CEDAR,.072)
            rod((0,-.241,.218),(0,-.351,.218),.059,IRON,8)
        with block('Pulley tackle'):
            p=V((0,-.316,.047))
            rod(p+UP*.018,p+UP*.176,.029,IRON,8)
            rod(p+Y*.046,p-Y*.043,.099,GRAIN[1],14)
            ring(p-Y*.044,.088,.021,BRASS,FRONT,16,6)
            rod(p-Y*.046,p-Y*.078,.025,IRON,8)
            path=[(-.109,-.31,-.82)]+[(.109*cos(t),-.313,.047+.109*sin(t)) for t in (j*pi/12 for j in range(12,-1,-1))]+[(.109,-.31,-.761)]
            pipe(path,.013,LACE,6)
            for j in range(6):
                ring((-.067,-.303,-.836-.009*j),.076,.009,'Fabric_eac87a',FRONT,18,5)
            hook=bezier((.109,-.309,-.743),(.102,-.31,-.932),(.274,-.312,-.884),(.195,-.311,-.813),12)
            pipe(hook,.017,BRONZE,7)


def model_boat(x,y,z):
    with place((x,y,z),rot=.17):
        with block('Shipwright model',.002):
            box((0,0,.017),(.39,.154,.026),VELVET)
            for side in [-1,1]:
                box((side*.135,0,.064),(.027,.123,.094),OAK)
        with block('Scale cutter'):
            def hull(t,u):
                return V((.27*t*(.928+.091*u),(.028+.049*u)*(1.-abs(t)**2),.05+.105*u+.058*abs(t)**3))
            for i in range(12):
                a,b=i/6-1,(i+1)/6-1
                for j in range(4):
                    lo,hi=j*.25,(j+1)*.25
                    for sign in [-1,1]:
                        corners=[hull(a,lo),hull(a,hi),hull(b,hi),hull(b,lo)]
                        for p in corners:
                            p.y*=sign
                        prism(corners,(0,-.006*sign,.001),GRAIN[j] if j<3 else OAK)
            for sign in [-1,1]:
                path=[]
                for j in range(13):
                    p=hull(j/6.-1,1.)
                    p.y*=sign
                    path.append(p)
                pipe(path,.006,BRASS,5)
            for t in [-.54,-.22,.28,.64]:
                p=hull(t,.866)
                box((p.x,0,p.z),(.04,p.y*2,.011),PINE)
            rod((-.049,0,.072),(-.049,0,.528),.009,BRONZE,7)
            rod((-.06,0,.232),(.173,0,.211),.007,OAK,5)
            outline([(-.037,.232),(.165,.221),(-.038,.487)],0,.012,LACE)
            outline([(-.231,.224),(-.067,.448),(-.068,.238)],0,.011,'Fabric_c55a36')
            outline([(-.054,.489),(-.164,.538),(-.054,.547)],0,.009,ENAMEL)


def music_chime(x,y,z):
    with place((x,y,z)):
        with block('Porch chimes'):
            ring((0,0,.0),.064,.012,DARK_GOLD,FRONT,13,5)
            rod((0,0,-.048),(0,0,-.251),.009,LACE,5)
            turned((0,0,-.277),[(0,.178),(.027,.181),(.084,.062)],DARK_GOLD,16)
            for i in range(7):
                a=tau*i/7
                p=V((cos(a)*.143,sin(a)*.143,-.312))
                rod(p+UP*.046,p-UP*.127,.005,CEDAR,4)
                d=.284+.152*sin(a)
                turned(p,[(-d-.082,.021),(-d-.064,.031),(-d-.022,.018),(-.125,.019),(-.097,.021)],BRASS if i%2==0 else OXIDE,8)
            pipe([(0,0,-.227),(0,0,-.655),(.077,-.018,-.921)],.007,CEDAR,5)
            ball((0,0,-.613),.066,BRONZE)
            outline([(.035,-.918),(.079,-.971),(.118,-.91),(.082,-.841)],-.017,.019,SEA)
