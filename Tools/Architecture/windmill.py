"""A flour mill with a weatherboard skirt, gallery and tensioned canvas sails."""
from geo import *
from palette import *
from joinery import door, window, arch
from roof import chimney
from belfry import vane
from details import ivy, hydrangea, hollyhocks, crates, cask, lantern, dovecote


def polar(a,r,h):
    return V((sin(a)*r,-cos(a)*r,h))


def course(low,high,r0,r1,thickness,count,tones,offset=0.,joint=.009,bevel=.0,name='Ashlar course'):
    with block(name,bevel):
        for j in range(count):
            a=tau*(j+offset)/count+joint*.5/r0
            b=tau*(j+offset+1)/count-joint*.5/r0
            r=U(-.008,.008)
            corners=[]
            for h,radius in [(low,r0+r),(high,r1+r)]:
                corners.append([polar(a,radius,h),polar(b,radius,h),
                                polar(b,radius-thickness,h),polar(a,radius-thickness,h)])
            sweep(corners,pick(tones),smooth=False)


def drum():
    with block('Miller masonry'):
        turned((0,0,-.316),[(0,2.552),(1.085,2.541),(1.143,2.463),(3.775,2.204)],'Plaster_f3dfbc',48)
        turned((0,0,3.423),[(0,2.203),(.207,2.123),(3.61,1.738)],'Plaster_f0d1a5',48)
        for z,r in [(.75,2.566),(3.114,2.275),(3.591,2.193),(5.488,1.986),(6.702,1.886)]:
            turned((0,0,z),[(-.065,r),(-.046,r+.045),(.038,r+.045),(.071,r)],CEDAR if z>1 else MORTAR,32,smooth=False)
            ring((0,0,z+.053),r+.012,.023,OAK if z>1 else SLATE[2],UP,32,5)
    for j in range(4):
        lo=j*.263-.287
        course(lo,lo+.257,2.662-.016*j,2.646-.016*j,.144,34,SLATE,(j%2)*.5,bevel=.014)
    course(5.576,5.839,2.004,1.976,.126,31,BRICK,.5,bevel=.011,name='Stringcourse brick')
    course(5.845,6.092,1.981,1.955,.134,31,BRICK,0,bevel=.011,name='Stringcourse brick')
    for i in range(4):
        z=6.094+i*.138
        course(z,z+.17,1.972-i*.017,1.926-i*.017,.142,28,GRAIN,.0,joint=.004,name='Weatherboards')
    with block('Upper oak framing',.014):
        for i in range(12):
            a=tau*(i+.5)/12
            with place(rot=a):
                beam((0,-2.145,3.653),(0,-1.922,5.486),.124,GRAIN[1],.166)
                beam((0,-1.976,5.334),(.409,-1.906,5.482),.08,OAK)
                beam((0,-1.976,5.334),(-.409,-1.906,5.482),.08,OAK)
                beam((0,-1.843,6.472),(0,-2.279,6.826),.122,GRAIN[0],.122)
                beam((0,-1.71,6.805),(0,-2.371,6.872),.097,OAK,.134)


def gallery():
    with block('Gallery knee timbers',.013):
        for i in range(16):
            with place(rot=tau*(i+.5)/16):
                beam((0,-2.298,2.782),(0,-2.901,3.278),.114,CEDAR,.115)
                beam((0,-2.178,3.307),(0,-3.027,3.307),.154,OAK,.138)
                box((0,-2.329,2.746),(.175,.156,.113),CEDAR)
    with block('Gallery tie bolts'):
        for i in range(16):
            with place(rot=tau*(i+.5)/16):
                rod((0,-3.039,3.307),(0,-3.061,3.307),.043,DARK_GOLD,7)
                for sign in [-1,1]:
                    rod((0,-2.782,3.181),(sign*.073,-2.782,3.181),.028,BRONZE,6)
    with block('Radial walkway',.007):
        for i in range(56):
            a=tau*i/56+.002
            b=tau*(i+1)/56-.002
            prism([polar(a,2.19,3.37),polar(a,3.0,3.37),polar(b,3.0,3.37),polar(b,2.19,3.37)],
                  (0,0,.079),pick(HONEY))
    with block('Criss-crossed balustrade',.007):
        for i in range(20):
            a,b=tau*i/20,tau*(i+1)/20
            u,v=polar(a,2.922,3.454),polar(b,2.922,3.454)
            beam(u-UP*.03,u+UP*.771,.09,pick(GRAIN))
            for z in [.137,.679]:
                beam(u+UP*z,v+UP*z,.072,OAK,.084,UP)
            beam(u+UP*.163,v+UP*.645,.051,SEA,.056,UP)
            beam(u+UP*.645,v+UP*.163,.051,SEA,.056,UP)
    with block('Brass gallery nails'):
        for i in range(20):
            a=tau*i/20
            p=polar(a,2.922,4.187)
            turned(p,[(0,.085),(.047,.092),(.077,.066),(.126,.013)],OXIDE,6,smooth=False)
            q=polar(a+pi/20,2.892,3.852)
            rod(q,q+polar(a+pi/20,.063,0),.048,BRASS,7)
    for i in [2,7,13,17]:
        a=tau*i/20
        with place(rot=a):
            ivy((0,-2.994,4.037),U(.675,1.016),.86,3)


def cap():
    profile=[(6.902,2.479),(7.028,2.178),(7.194,1.947),(7.426,1.749),(7.674,1.532),
             (7.893,1.384),(8.109,1.131),(8.296,.85),(8.475,.561),(8.581,.279),(8.657,.087)]
    with block('Bell roof shell'):
        turned((0,0,0),profile,OXIDE,42)
        turned((0,0,6.828),[(0,2.19),(.011,2.352),(.073,2.457),(.083,2.389)],CEDAR,42)
        ring((0,0,6.888),2.383,.038,BRONZE,UP,42,6)
    with block('Swept shingles'):
        for i,((h0,r0),(h1,r1)) in enumerate(zip(profile,profile[1:])):
            count=max(10,round(tau*r0/.31))
            for j in range(count):
                a=tau*(j+(i%2)*.5)/count
                groove=.003
                section=[]
                for f in (0,.5,1.):
                    t=a+tau*f/count+groove*(1-2*f)
                    s=.074 if f==.5 else .057
                    section.append([polar(t,r0+.006,h0-.012),polar(t,r0+s,h0+.019),polar(t,r0+s,h0+s),
                                    polar(t,r1+.021,h1+.066),polar(t,r1,h1+.017)])
                sweep(section,pick(BLUE),smooth=False)
    with block('Standing ribs'):
        for i in range(6):
            a=i*tau/6
            pipe([polar(a,r+.071,h+.056) for h,r in profile],.024,OXIDE,7)
        turned((0,0,8.579),[(0,.246),(.102,.262),(.168,.134)],OXIDE,15)
    vane(8.701)


def canvas(index):
    with place(rot=(0,pi*.25+index*pi*.5,0)):
        with block('Sail spars',.011):
            box((0,0,2.008),(.152,.171,3.892),CEDAR)
            beam((.595,.0,.889),(1.05,0,3.789),.049,GRAIN[0],.076,Y)
            for i in range(10):
                t=i/9
                v=.529+.417*t
                h=.897+t*2.886
                beam((-.181,.025,h),(v+.188,.012,h),.056,pick(HONEY),.037,Y)
        with block('Sailcloth'):
            def cloth(t,u):
                w=.508+.431*t
                y=-.084-.126*sin(pi*u)-.029*sin(t*7.)*sin(pi*u)-.047*sin(pi*9*t)
                z=.914+t*2.843
                return V((.074+u*w,y,z))
            for j in range(9):
                for i in range(4):
                    a,b=i/4,(i+1)/4
                    for t0,t1 in [(j/9,(j+.5)/9),((j+.5)/9,(j+1)/9)]:
                        corners=[cloth(t0,a),cloth(t0,b),cloth(t1,b),cloth(t1,a)]
                        c='Fabric_be5441' if j==8 and i==3 else ('Fabric_fdf0cd' if (i+j)%3 else 'Fabric_efdfb9')
                        prism(corners,(0,.014,0),c)
            for i in range(5):
                u=i*.25
                pipe([cloth(j/18,u)-Y*.004 for j in range(19)],.012 if i%4==0 else .006,
                     'Fabric_cf8f4a' if i%4==0 else 'Fabric_d4b281',5,caps=False)
        with block('Halyards and collars'):
            for j in range(10):
                t=j/9
                p,q=cloth(t,.997),V((.595+.455*t,.0,.889+2.9*t))
                rod(p,q,.009,CEDAR,5)
                rod((0,-.079,.889+2.9*t),(0,-.099,.889+2.9*t),.029,BRONZE,7)
                rod(q-UP*.021,q+UP*.027,.057,BRONZE,7)
            for h in [.386,.703,2.811,3.813]:
                box((0,0,h),(.182,.189,.077),OXIDE)
                rod((0,-.087,h),(0,-.113,h),.023,GOLD,6)
            rod((.594,.012,.905),(.144,.012,.135),.019,IRON,5)
            rod((.121,-.044,.391),(.349,-.081,.899),.015,BRONZE,5)


def sails():
    z=6.104
    with block('Wind shaft cradle'):
        turned((0,-1.803,z),[(0,.471),(.114,.486),(.189,.412),(.419,.388),(.541,.287),(.829,.264),
                              (.872,.236),(1.294,.182),(1.506,.177)],CEDAR,12,FRONT,smooth=False)
        for d,r in [(.157,.477),(.633,.307),(.823,.308),(1.193,.226),(1.415,.241)]:
            turned((0,-1.803-d,z),[(-.062,r),(-.041,r+.014),(.04,r+.014),(.067,r)],OXIDE,12,FRONT)
            ring((0,-1.827-d,z),r+.014,.014,BRASS,FRONT,12,5)
    with place((0,-3.37,z)):
        with pivot('Sails',(0,0,0)):
            for i in range(4):
                canvas(i)
            with block('Mill boss'):
                turned((0,0,0),[(-.228,.171),(-.136,.264),(-.102,.347),(.135,.347),
                                  (.183,.291),(.228,.243),(.385,.109)],OXIDE,16,FRONT)
                ring((0,-.155,0),.319,.032,BRASS,FRONT,16,6)
                ball((0,-.398,0),.119,GOLD,9,5)
                for i in range(8):
                    a=tau*i/8
                    p=V((.218*cos(a),-.221,.218*sin(a)))
                    rod(p,p+FRONT*.055,.034,DARK_GOLD,7)


def flour_sack(x,y,z,s=1.):
    with place((x,y,z),scale=s):
        with block('Burlap sacks'):
            turned((0,0,0),[(0,.221),(.037,.243),(.211,.227),(.37,.211),(.494,.174),(.536,.068),
                              (.597,.081),(.679,.122)],'Fabric_c9a177',11)
            ring((0,0,.554),.083,.018,BRONZE,UP,10,5)
            rod((0,-.172,.246),(0,-.242,.246),.119,OXBLOOD,14)
            for i in range(4):
                with place((0,-.244,.246),rot=(0,.705+i*pi*.5,0)):
                    box((.018,0,.055),(.034,.011,.082),LACE)
                    rod((0,0,0),(0,0,.104),.006,LACE,4)


def windmill():
    drum()
    gallery()
    cap()
    sails()
    with place((-.915,.847,7.467)):
        chimney(1.25)
    with place((0,-2.553,0)):
        with block('Limewash entry',.011):
            box((0,.381,1.441),(2.35,.777,2.279),WALL)
            outline([(-.849,.259),(.849,.259)]+arch(0,2.073,.849,.849),.273,.56,WALL)
            for sign in [-1,1]:
                for j in range(3):
                    box((sign*1.036,.252,.137+.228*j),(.294,.611,.217),pick(TRIM))
        door(0,0,'Paint_91422f',1.873,False)
    for i in [1,2,3,4,5,6,7]:
        with place(rot=tau*i/8):
            with block('Bay jambs',.012):
                outline([(-.623,1.024),(.623,1.024)]+arch(0,2.481,.623,.231),-2.27,.319,WALL)
            window(0,-2.436,1.156,1.024,1.46,'plain',SEA,i,i%3==1)
            if i in (2,4,6):
                lantern(.661,-2.182,2.032,.72)
    for i in range(6):
        with place(rot=tau*i/6):
            with block('Gallery jambs',.009):
                outline([(-.551,3.793),(.551,3.793)]+arch(0,5.021,.551,.219),-1.962,.276,WALL)
            window(0,-2.096,3.866,.865,1.301,'plain',SEA,i,False)
    with place((0,-2.788,.012)):
        flour_sack(-1.271,1.001,0,1.11)
        flour_sack(-1.782,.89,0,.814)
        crates(1.453,.534,.015,.74,.58,.528,-.216)
        flour_sack(1.454,.565,.593,.849)
        hollyhocks(1.59,.153,.004,.75,CREAM)
    cask(-2.68,.208,.01,.974)
    hydrangea(2.586,1.027,.012,PINK,.864)
    for i in [2,5,9,13]:
        with place(rot=i*tau/16):
            ivy((0,-2.531,3.352),2.62,.861,5)
            hollyhocks(0,-2.699,.007,1.27,CREAM)
    with place(rot=pi):
        dovecote(.011,-2.171,5.978)
