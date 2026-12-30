"""Hydraulic iris with a glazed fan wheel above an opening tide sluice."""
from math import tau

from bench import FLAG, SHALE, SIDES, dot, worn
from coast import CLAY, apron, fan, rock, shells
from fittings import rim
from geo import FRONT, UP, block, box, locator, outline, pick, pipe, pivot, place, rod, turned
from jewels import TIDE
from pigment import BRASS, BRONZE, GILT, OXIDE, SHELL

WHEEL = (0,.396,.847)


def tide():
    e = TIDE
    apron(e)
    with block("Brick sea wall"):
        worn(-.387,.387,.061,.163,.542,.227,pick(SHALE))
        worn(-.312,.312,.178,.532,.617,.091,e.base)
        for s in SIDES:
            x = .301*s
            worn(x-.071,x+.071,.165,.849,.549,.181,e.enamel,.022)
            for z in (.22,.477,.642,.842):
                box((x,.537,z),(.148,.214,.038),BRASS if z==.477 else CLAY)
            rod((x,.525,.856),(x,.525,.984),.067,OXIDE,10,tip=.041)
            rod((x,.525,.975),(x,.525,1.011),.054,GILT)
            box((s*.238,.462,.363),(.029,.048,.466),BRONZE)
            for h in (.293,.345,.397):
                box((s*.289,.456,h),(.048,.016,.009),SHELL)
            shells(s*.314,.455,.572)
        rod((0,.634,.847),(0,.537,.847),.291,OXIDE,24)
        rod((0,.545,.847),(0,.517,.847),.268,e.base,24)
        rod((0,.531,.847),(0,.396,.847),.043,BRONZE,10)
        for k in (-1,0,1):
            x = k*.137
            rod((x,.582,.223),(x,.536,.223),.051,BRASS,10)
            rod((x,.535,.223),(x,.525,.223),.042,e.glass,10)
            dot((x,.523,.223),.019,e.energy)
        for s in SIDES:
            x = .505*s
            rock((x,.186,.041),.155,.276,pick(FLAG),7,-s*.039)
            turned((x,.194,0),[(.099,.117),(.138,.139),(.211,.087),(.321,.097),(.411,.066)],
                   CLAY,12)
            for z,r in ((.197,.106),(.284,.102),(.403,.081)):
                rim((x,.194,z),r,.021,.019,e.enamel,UP,12)
            pipe([(x,.194,.352),(x,.194,.498),(x,.123,.553),(x,.03,.538),
                  (x,-.019,.467)],.052,OXIDE,9)
            rod((x,.003,.487),(x,-.029,.453),.068,BRASS,10)
            rod((x,-.029,.453),(x,-.038,.444),.047,e.base,10)
            fan(x,.088,.192,.061,SHELL)
        pipe([(-.286,.583,.779),(-.406,.54,.589),(-.503,.376,.364),(-.503,.194,.289)],.05,OXIDE)
        pipe([(.286,.583,.779),(.406,.54,.589),(.503,.376,.364),(.503,.194,.289)],.05,OXIDE)
        for j in range(7):
            x = (j-3)*.061
            rod((x,.405,.147),(x,.359,.141),.015,CLAY,6,tip=.009)
        for s in SIDES:
            x = .295*s
            for j in range(4):
                h = .674+j*.034
                box((x,.454,h),(.045-.007*j,.019,.009),SHELL if j==3 else OXIDE)
            with place((x,.447,.957)):
                outline([(-.025,-.043),(0,-.026),(.015,0),(.017,.022),(-.01,0)],.021,.006,BRASS)
    with pivot("Drive",WHEEL),place(WHEEL),block("Glazed impeller"):
        rim((0,0,0),.292,.028,.062,CLAY,FRONT,30)
        rim((0,-.028,0),.283,.011,.018,BRASS,FRONT,30)
        rim((0,-.033,0),.253,.012,.022,OXIDE,FRONT,30)
        for i in range(3):
            with place(rot=(0,tau*i/3,0)):
                outline([(-.057,.024),(-.136,.094),(-.153,.158),(-.114,.232),(-.028,.272),
                         (.058,.262),(.149,.203),(.099,.218),(.042,.192),(.052,.143),
                         (.109,.144),(.061,.104),(-.01,.107),(-.051,.146)],0,.042,e.enamel)
                pipe([(-.044,-.024,.034),(-.124,-.024,.135),(-.086,-.024,.212),
                      (.018,-.024,.244),(.102,-.024,.204)],.008,SHELL,5)
                dot((-.064,-.034,.27),.016,OXIDE)
                dot((-.064,-.042,.27),.009,GILT)
        turned((0,0,0),[(-.03,.06),(.039,.076),(.062,.061)],BRASS,12,FRONT)
        rod((0,-.058,0),(0,-.068,0),.047,e.glass,10)
        dot((0,-.069,0),.023,e.energy)
    with pivot("Gate",(0,.455,.171)), block("Rising shutter"):
        for k in range(5):
            z = .192+k*.051
            worn(-.217,.217,z-.023,z+.023,.451,.048,e.base if k%2 else e.enamel,.008,.004)
        for s in SIDES:
            box((s*.164,.421,.293),(.035,.024,.239),CLAY)
            for h in (.211,.391):
                dot((s*.164,.409,h),.009,GILT)
        fan(0,.423,.212,.119,BRASS)
    locator("Hub",(0,.319,.847))
    return {}
