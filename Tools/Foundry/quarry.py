"""A pair of basalt jaws, ember seam and tide-smith's rocking bellows."""
from math import tau

from bench import BEAM, FLAG, SHALE, SIDES, dot, worn
from coast import COAL, apron, rock
from fittings import rim
from geo import pick, FRONT, UP, block, box, locator, outline, pipe, pivot, place, rod, sweep, turned
from jewels import EMBER
from pigment import BRASS, BRONZE, CORD, GILT, HEART, INK, OXIDE, PITCH, RUSSET


def _slab(s):
    e = EMBER
    x = .152*s
    with pivot("ShardL" if s>0 else "ShardR",(x,.521,.224)), block("Cleft tooth"):
        p = ((.015,.182),(.264,.164),(.294,.36),(.228,.548),(.273,.706),(.177,1.006),(.086,.879),
             (.093,.746),(.014,.665),(.038,.571),(.015,.473),(.069,.357))
        def border(offset,scale):
            return [((.158+(a-.158)*scale)*s,offset,.518+(z-.518)*scale) for a,z in p]
        sweep([border(.499,.807),border(.475,1),border(.401,1),border(.372,.923)],COAL,
              reverse=s<0,smooth=False)
        outline([(a*s,z) for a,z in ((.076,.419),(.147,.529),(.078,.66),(.14,.72),(.143,.798),
                                     (.219,.69),(.172,.593),(.206,.557))],.367,.02,e.enamel)
        outline([(a*s,z) for a,z in ((.12,.486),(.154,.551),(.116,.632),(.169,.671),(.144,.634),
                                     (.18,.568))],.356,.009,e.energy)
        for k in range(3):
            u = .124+.019*k
            outline([(u*s,.318+k*.016),((u+.04)*s,.333+k*.016),((u+.048)*s,.355+k*.016)],
                    .373,.024,HEART)
        for j in range(3):
            outline([(s*a,z) for a,z in ((.155+.021*j,.796-.054*j),(.174+.021*j,.778-.046*j),
                                         (.155+.02*j,.85-.058*j))],.367,.016,RUSSET)
        outline([(s*a,z) for a,z in ((.045,.485),(.108,.548),(.062,.526),(.076,.579),(.052,.552))],
                .367,.021,e.enamel)
        outline([(s*a,z) for a,z in ((.112,.797),(.167,.882),(.171,.962),(.139,.894))],
                .373,.012,INK)
        rim((x,.365,.224),.051,.009,.014,HEART,FRONT,12)
        rod((x,.615,.224),(x,.366,.224),.052,BRONZE,10)
        dot((x,.366,.224),.031,GILT)
        dot((x,.358,.224),.012,INK)
        dot((x,.35,.224),.007,e.energy)


def _blower():
    e = EMBER
    x = .505
    with block("Feed elbows"):
        turned((x,-.197,0),[(.041,.131),(.127,.139),(.161,.122)],INK,10,smooth=False)
        rim((x,-.197,.149),.133,.024,.021,BRASS,UP,12)
        for s in SIDES:
            box((x+s*.124,-.128,.283),(.035,.063,.416),BEAM)
            box((x+s*.124,-.127,.412),(.049,.074,.043),BRONZE)
            dot((x+s*.124,-.166,.41),.015,GILT)
        pipe([(x,-.124,.113),(x,.104,.115),(.432,.312,.13),(.302,.546,.173)],
             .037,HEART,8)
        for dy in (-.047,.023,.087):
            rod((x,dy,.115),(x,dy+.031,.115),.045,BRASS,9)
    with pivot("Bellows",(x,-.197,.156)),block("Salt leather folds"):
        for k in range(4):
            z = .156+k*.044
            turned((x,-.197,z),[(0,.087),(.021,.113),(.044,.087)],RUSSET if k%2 else CORD,
                   10,smooth=False)
        turned((x,-.197,.332),[(0,.115),(.022,.115),(.039,.103)],BRONZE,10,smooth=False)
        dot((x,-.197,.372),.054,BRASS,UP,.017)
    with pivot("Drive",(x,-.128,.472)),block("Hand pump"):
        rod((x-.157,-.128,.472),(x+.157,-.128,.472),.032,BRASS,10)
        rod((x,-.128,.472),(x,-.457,.627),.029,BEAM,8)
        rod((x-.098,-.457,.627),(x+.098,-.457,.627),.037,PITCH,10)
        for s in SIDES:
            rod((x+.094*s,-.457,.627),(x+.113*s,-.457,.627),.039,BRASS,8)
        rod((x,-.128,.472),(x,-.196,.403),.021,BRONZE)
        rod((x-.043,-.196,.403),(x+.043,-.196,.403),.022,INK)
    locator("Handle",(x,-.457,.627))


def ember():
    e = EMBER
    apron(e)
    with block("Scoria bed"):
        worn(-.432,.432,.054,.118,.499,.291,COAL,.046,.014)
        for s in SIDES:
            worn(.204*s-.091,.204*s+.091,.118,.317,.567,.104,pick(SHALE))
            box((.214*s,.542,.218),(.186,.052,.071),BRONZE)
            rock((.474*s,.244,.044),.131,.361,COAL,6,.042*s)
            rock((.561*s,.098,.044),.116,.236,pick(FLAG))
            for i in range(3):
                x = (.402+i*.085)*s
                h = (.307,.209,.327)[i]
                with place((x,.135+.053*i,.049),(0,s*(i-1)*.217,0)):
                    turned((0,0,0),[(0,.044),(.053,.068),(h,.029),(h+.058,.003)],e.enamel,
                           5,smooth=False)
                    turned((0,0,0),[(h-.053,.041),(h,.029),(h+.07,.0009)],e.energy,5,smooth=False)
        # The cleft uncovers this faceted crystal instead of an emissive plane.
        turned((0,.611,.109),[(0,.061),(.042,.077),(.061,.066),(.129,.048)],BRONZE,9)
        rim((0,.611,.219),.064,.027,.026,HEART,UP,10)
        for s in SIDES:
            rod((.064*s,.598,.149),(.201*s,.558,.235),.019,OXIDE,8)
            rod((.065*s,.59,.15),(.055*s,.559,.266),.013,BRASS,7,tip=.004)
        with place((0,.611,.211)):
            turned((0,0,0),[(0,.041),(.232,.076),(.392,.047),(.583,.002)],e.glass,7,smooth=False)
            for i in range(4):
                with place((0,0,.263),(0,i*tau/4,0)):
                    outline([(a*.002,z*.002) for a,z in e.skin],-.075,.017,HEART)
                    outline([(a*.002,z*.002) for a,z in e.glint],-.088,.014,e.energy)
            dot((0,-.079,.263),.054,e.energy,FRONT,.024)
    for s in SIDES:
        _slab(s)
    _blower()
    return {"Handle":"Drive"}
