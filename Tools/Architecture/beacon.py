"""Island pilot station and lantern with individual Fresnel rings."""
from geo import *
from palette import *
from details import ivy, hollyhocks, hydrangea, crates, cask, lantern, rosette, seal
from roof import roof, gables, gutters, chimney
from joinery import arch, door, window, eave
from windmill import course, polar
from belfry import cap
from houses import wall_base


def shaft_radius(z):
    return 2.437-z*.107


def tower_wall():
    red='Paint_b74834'
    white='Plaster_f8ead2'
    with block('Pilot tower'):
        for a,b,c in [(-.31,2.013,MORTAR),(2.013,3.869,white),(3.869,5.584,red),
                      (5.584,7.332,white),(7.332,9.094,red),(9.094,10.546,white)]:
            turned((0,0,0),[(a,shaft_radius(a)),(b,shaft_radius(b))],c,56,caps=False)
        for height,c in [(2.089,TRIM[1]),(3.871,red),(5.583,TRIM[2]),(7.342,red),(9.086,TRIM[3])]:
            r=shaft_radius(height)
            turned((0,0,height),[(-.042,r+.031),(.0,r+.061),(.039,r+.016)],c,48,caps=False)
        turned((0,0,1.938),[(-.045,2.337),(.008,2.365),(.098,2.353),(.166,2.271),(.18,2.168)],SLATE[2],40)
        turned((0,0,9.785),[(0,1.396),(.029,1.521),(.108,1.53),(.172,1.39)],OXIDE,36)
        turned((0,0,10.244),[(0,1.322),(.093,1.486),(.176,1.62),(.231,1.819),
                             (.331,1.848),(.372,1.537)],OXIDE,40)
        ring((0,0,10.492),1.843,.039,BRASS,UP,40,6)
        ring((0,0,9.904),1.473,.026,DARK_GOLD,UP,40,6)
    for j in range(8):
        h0=-.424+j*.294
        course(h0,h0+.288,shaft_radius(h0)+.099,shaft_radius(h0+.29)+.095,.184,
               26,SLATE,(j%2)*.5,bevel=.018,name='Lighthouse ashlar')
    with block('Gallery brackets',.009):
        for i in range(22):
            with place(rot=i*tau/22):
                beam((0,-1.436,9.897),(0,-1.915,10.533),.106,OXIDE,.127)
                box((0,-1.759,10.526),(.148,.741,.117),IRON)
                rod((0,-1.441,9.981),(0,-1.593,9.981),.038,BRASS,7)
    with block('Lantern balcony'):
        turned((0,0,10.54),[(0,2.032),(.035,2.176),(.123,2.178),(.191,2.109)],IRON,48)
        ring((0,0,10.672),2.175,.026,GOLD,UP,48,6)
        for i in range(24):
            a=i*tau/24
            p=polar(a,2.038,10.734)
            turned(p,[(0,.071),(.046,.073),(.135,.029),(.667,.027),(.706,.046),(.767,.044)],OXIDE,8)
            ball(p+UP*.811,.054,BRASS,7,4)
            q=polar(a+pi/24,2.038,10.734)
            rod(q,q+UP*.764,.016,IRON,6)
        for z,r,c in [(10.878,.027,OXIDE),(11.193,.021,OXIDE),(11.481,.041,BRONZE)]:
            ring((0,0,z),2.039,r,c,UP,48,7)


def fresnel():
    with block('Lantern enclosure'):
        turned((0,0,10.724),[(0,1.408),(.086,1.461),(.142,1.425),(.197,1.359),(.566,1.334),
                              (.616,1.423),(.663,1.434)],OXIDE,24)
        ring((0,0,11.382),1.43,.029,BRASS,UP,24,7)
        for i in range(12):
            with place(rot=tau*i/12):
                turned((0,-1.361,11.31),[(0,.066),(.126,.087),(.217,.041),(1.279,.048),
                                         (1.362,.074),(1.458,.084)],IRON,8)
                for z in [11.496,12.602]:
                    turned((0,-1.361,z),[(0,.067),(.048,.067)],BRASS,8)
                for s in [-1,1]:
                    beam((0,-1.362,12.369),(s*.266,-1.296,12.692),.033,OXIDE,.05,Y)
                    beam((0,-1.362,11.633),(s*.188,-1.304,11.352),.03,OXIDE,.041,Y)
                box((0,-1.365,11.131),(.528,.038,.247),SEAM)
                for h in range(4):
                    box((0,-1.402,11.038+h*.063),(.497,.044,.028),OXIDE,tilt=(.573,0,0))
        turned((0,0,12.665),[(0,1.393),(.073,1.514),(.126,1.591)],OXIDE,32)
    with block('Prismatic lens'):
        locator('Lens',(0,0,12.026))
        turned((0,0,11.358),[(0,.593),(.116,.624),(.169,.389)],BRONZE,24)
        turned((0,0,11.494),[(0,.49),(.114,.715),(.438,.767),(.795,.735),(.97,.591),(1.061,.375)],'Glow_ffde89',28)
        for i in range(14):
            h=i/13
            z=11.543+i*.073
            r=.647+.158*sin(h*pi)
            turned((0,0,z),[(-.023,r-.052),(.015,r+.043),(.046,r-.012)],'Glow_ffeda2',32,caps=False)
        for z,r in [(11.525,.709),(11.959,.854),(12.016,.856),(12.519,.719)]:
            ring((0,0,z),r,.022,BRASS,UP,28,6)
        for i in range(6):
            with place(rot=tau*i/6):
                rod((0,-.819,11.366),(0,-.819,12.695),.023,BRONZE,5)
    cap(12.859,1.644,1.239)


def portlight(x,y,z,r=.314):
    with place((x,y,z)):
        with block('Porthole bronze'):
            turned((0,0,0),[(-.185,r+.082),(.014,r+.084),(.061,r+.027),(.096,r+.02)],BRONZE,24,FRONT)
            rod((0,-.089,0),(0,-.107,0),r-.026,pick(DARK_GLASS),21)
            ring((0,-.094,0),r,.036,BRASS,FRONT,24,6)
            for i in range(8):
                p=V((cos(i*tau/8)*(r+.036),-.061,sin(i*tau/8)*(r+.036)))
                ball(p,.017,GOLD,6,3)
            box((0,-.117,0),(.039,.04,r*1.89),IRON)
            box((0,-.122,0),(r*1.89,.042,.041),IRON)


def windows():
    for level,z in enumerate([2.574,4.108,5.996,7.671,9.159]):
        for i in range(4):
            a=i*tau/4+level*pi*.25
            r=shaft_radius(z)
            if (level==0 and i in [0,1]) or (level==1 and i==1):
                continue
            with place(rot=a):
                if level in [0,2]:
                    with place((0,-r-.014,z)):
                        with block('Arched embrasure',.019):
                            outline([(-.421,-.077),(.421,-.077)]+arch(0,.685,.42,.327),.116,.259,TRIM[1])
                            outline([(-.315,-.0),(.315,-.0)]+arch(0,.645,.315,.261),-.032,.067,IRON)
                            outline([(-.264,.042),(.264,.042)]+arch(0,.644,.264,.22),-.056,.039,pick(GLASS))
                            box((0,-.114,-.035),(.935,.218,.101),SLATE[4])
                        with block('Mullioned panes'):
                            box((0,-.092,.471),(.047,.053,.836),OXIDE)
                            for zh in [.312,.651]:
                                box((0,-.091,zh),(.579,.056,.044),OXIDE)
                else:
                    portlight(0,-r,z+.404,.254 if level==4 else .34)
    with place((0,-2.47,0)):
        with block('Keeper portal',.014):
            box((0,.358,1.365),(2.44,.764,2.494),WALL)
            outline([(-.861,.419),(.861,.419)]+arch(0,2.021,.862,.946),.294,.623,WALL)
            for side in [-1,1]:
                for j in range(3):
                    box((side*1.043,.238,.129+j*.217),(.316,.683,.216),pick(SLATE))
        door(0,-.038,NAVY,2.052,False)
        seal((0,-.197,3.098),.608)
    with place(rot=pi*.692):
        with block('Steel service ladder'):
            for s in [-1,1]:
                rod((.221*s,-2.301,3.004),(.221*s,-1.562,9.837),.024,OXIDE,7)
                for h in [3.153,4.917,6.783,8.822]:
                    r=shaft_radius(h)
                    rod((.221*s,-r+.054,h),(.221*s,-r-.183,h),.019,BRONZE,6)
            for j in range(23):
                h=3.13+j*.285
                r=shaft_radius(h)+.184
                rod((-.217,-r,h),(.217,-r,h),.022,IRON,6)


def tender_pier():
    with block('Wharf boards',.008):
        for j in range(17):
            y=-2.349-j*.199
            box((0,y,.022),(2.192+U(-.03,.03),.194,.113),pick(HONEY))
        for s in [-1,1]:
            box((s*.836,-3.945,-.139),(.176,3.461,.276),CEDAR)
            for y in [-2.995,-4.238,-5.399]:
                turned((s*1.039,y,-1.837),[(0,.14),(2.363,.124),(2.39,.096)],CEDAR,10,smooth=False)
                box((s*.973,y,-.311),(.128,.165,.683),GRAIN[0])
    with block('Manila mooring lines'):
        for s in [-1,1]:
            for y in [-2.995,-4.238,-5.399]:
                p=V((s*1.039,y,.0))
                turned(p,[(.421,.129),(.543,.133),(.577,.111)],OXIDE,10)
                for i in range(4):
                    ring(p+UP*(.287+i*.033),.123,.019,'Fabric_d0ac79',UP,10,5)
                ball(p+UP*.586,.038,BRASS,7,4)
            for y0,y1 in [(-2.994,-4.238),(-4.238,-5.399)]:
                x=s*1.048
                path=bezier((x,y0,.362),(x,y0-.411,.127),(x,y1+.411,.127),(x,y1,.362),10)
                pipe(path,.023,'Fabric_cca56a',6)
        for j in range(4):
            ring((.541,-4.688,.104+j*.039),.241-.012*j,.025,'Fabric_ceb486',UP,18,6)
        pipe(bezier((.321,-4.666,.187),(.182,-5.447,.187),(.884,-5.02,.087),(1.04,-5.151,.104),12),.026,'Fabric_cda665')
        for s in [-1,1]:
            for i in range(17):
                for x in [.686,.893]:
                    rod((s*x,-2.349-i*.199,.077),(s*x,-2.349-i*.199,.089),.011,IRON,6)


def life_ring(p,scale=1):
    with place(p,scale=scale):
        with block('Life preserver'):
            for i in range(8):
                angle=(i*pi/4)
                path=[V((.346*cos(angle+j*pi/24),0,.346*sin(angle+j*pi/24))) for j in range(7)]
                pipe(path,.087,ENAMEL if i%2==0 else LACE,9,caps=False)
            ring((0,.039,0),.478,.013,'Fabric_b48352',FRONT,25,5)


def cabin():
    with place((3.577,.113,0)):
        wall_base(3.532,3.382,2.921,'Plaster_edd4ae')
        roof(4.301,4.139,2.923,1.62,CLAY,.203,sag=.099)
        gables(4.301,4.139,.38,2.923,1.62,WALL,False,.097)
        gutters(4.301,4.139,2.923,1.62,.099)
        eave(-1.691,1.691,-1.705,2.698,4)
        window(.316,-1.692,1.035,1.241,1.269,'shutters',SEA,1)
        life_ring((-.897,-1.814,1.724),.856)
        with place((1.763,0,0),rot=pi*.5):
            window(0,0,1.129,1.334,1.24,'blind',SEA,2,False,'Fabric_c3573b')
            portlight(0,-.058,3.36,.326)
            lantern(1.157,-.016,1.975,.809)
        with place((.641,.527,3.418)):
            chimney(1.348)
        with place(rot=pi):
            window(0,-1.692,1.096,1.194,1.267,'shutters',SEA,1,False)
        ivy((1.409,-1.878,2.667),1.919,.645,4)
        hollyhocks(1.134,-2.061,0,1.072,CREAM)
        cask(-.859,-2.027,.006,.853)


def signal_staff():
    with place((-3.449,.511,0)):
        with block('Signal mast'):
            rod((0,0,-.14),(0,0,5.634),.09,OAK,10,.033)
            rod((-1.107,0,4.686),(1.107,0,4.686),.034,CEDAR,7)
            ball((0,0,5.671),.091,BRASS)
            for s in [-1,1]:
                rod((0,0,5.561),(s*1.121,0,4.69),.013,LACE,5)
                rod((s*1.107,0,4.686),(0,0,.814),.012,'Fabric_dcb583',5)
                beam((0,0,1.136),(s*.571,0,.096),.085,CEDAR)
                for j in range(3):
                    with place((s*(.973-.153*j),-.084,4.296-.588*j)):
                        c=[ENAMEL,YELLOW,NAVY][j if s==1 else 2-j]
                        for i in range(4):
                            x0=s*(.127*i-.03)
                            x1=x0+.127*s
                            z0=.054*sin(i*1.117+j*.785)
                            z1=.054*sin((i+1)*1.117+j*.785)
                            for k in range(2):
                                v=k*.174
                                a=V((x0,z0,v-.079))
                                b=V((x1,z1,v-.079-.016*s))
                                prism([a,b,b+UP*.177,a+UP*.177],(0,.009,0),c if (i//2+k)%2==0 else LACE)
            for h in [.15,.58,1.116,4.642]:
                turned((0,0,h),[(0,.122),(.077,.118)],OXIDE,8)
    crates(-3.053,-.236,.011,.923,.791,.857,.021)
    crates(-3.819,-.569,.011,.639,.594,.647,.096)
    cask(-2.932,1.135,.023,1.096)
    hydrangea(-1.748,-1.976,.009,CREAM,.892)


def beacon():
    tower_wall()
    windows()
    fresnel()
    tender_pier()
    cabin()
    signal_staff()
