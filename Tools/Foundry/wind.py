"""The five resonant reeds of a salt-worn harbour lyre."""
from math import tau

from bench import BEAM, FLAG, OAK, SIDES, dot
from coast import apron, rock, shells
from fittings import coiled
from geo import pick, FRONT, UP, block, locator, outline, pipe, pivot, place, rod, turned
from jewels import GALE
from pigment import BRASS, BRONZE, GILT, OXIDE, SHELL, SILVER


def _windcatcher():
    e = GALE
    with pivot("Drive",(0,.519,1.219)),block("Vane"):
        rod((0,.519,1.13),(0,.519,1.399),.019,BRASS,10)
        turned((0,.519,1.19),[(0,.055),(.061,.046),(.083,.027)],e.enamel,9)
        for i in range(3):
            with place((0,.519,1.211),i*tau/3):
                rod((0,0,0),(.163,0,.063),.009,GILT)
                outline([(.035,.017),(.187,.073),(.132,.093),(.184,.171),(.059,.11)],
                        0,.012,e.enamel)
                outline([(.078,.04),(.129,.072),(.105,.077),(.164,.15),(.091,.107)],
                        -.006,.01,e.foil)
                rod((.049,0,.013),(.056,0,.117),.007,BRASS)
        turned((0,.519,1.356),[(0,.008),(.02,.031),(.078,.002)],e.energy,6,smooth=False)
    locator("Vane",(.184,.519,1.382))


def _reed(i):
    e = GALE
    x = (i-2)*.116
    z = 1.05-abs(i-2)*.037
    end = (.392,.264,.343,.229,.433)[i]
    with block("Leather suspension"):
        rod((x,.518,z-.008),(x,.518,z+.101),.012,BRONZE)
        rod((x-.034,.518,z),(x+.034,.518,z),.016,GILT)
    with pivot(f"Reed{i}",(x,.518,z)),block("Reed with wind sail"):
        for s in SIDES:
            rod((x+s*.01,.518,z),(x+s*.021,.518,z-.131),.0037,BRASS,5)
        turned((x,.518,0),[(end+.109,.028),(end+.128,.035),(end+.156,.027),(z-.148,.027),
                           (z-.139,.031),(z-.112,.031),(z-.103,.021)],
               OXIDE if i%2 else SILVER,10)
        for h in (z-.203,end+.191):
            rod((x,.518,h),(x,.518,h+.019),.031,BRASS,9)
        for j in range(i+1):
            dot((x-.013+.006*j,.491,z-.229),.0026,GILT,FRONT,.004)
        for k in range(3):
            x0 = x-.017
            outline([(x0,end+.221+.025*k),(x+.02,end+.236+.025*k),(x0,end+.232+.025*k)],
                    .49,.003,e.base)
        rod((x,.518,end+.071),(x,.518,end+.122),.007,GILT)
        outline([(x-.029,end+.056),(x+.013,end+.106),(x+.034,end+.06),(x-.009,end-.006)],
                .518,.015,e.enamel)
        outline([(x-.018,end+.052),(x+.014,end+.085),(x+.001,end+.057),(x+.02,end+.057),
                 (x-.01,end+.017),(x-.002,end+.052)],.509,.007,e.energy)


def gale():
    e = GALE
    apron(e)
    with block("Whalebone scrolls"):
        for s in SIDES:
            x = .412*s
            rock((x,.46,.032),.164,.279,pick(FLAG),6)
            pipe([(x,.483,.14),(.454*s,.512,.444),(.509*s,.516,.728),
                  (.481*s,.52,.955),(.378*s,.521,1.053),(.325*s,.519,1.066)],
                 (.091,.084,.072,.055,.047,.032),pick(OAK),9)
            pipe([(.382*s,.413,.159),(.41*s,.446,.439),(.455*s,.46,.778),(.418*s,.466,.931),
                  (.298*s,.479,1.065)],.016,GILT)
            coiled((.439*s,.505,.312),.088,.105,UP,4)
            coiled((.484*s,.517,.878),.071,.107,UP,4)
            for i in range(3):
                with place((.496*s,.518,.592+.12*i),(0,-.19*i*s,0)):
                    outline([(s*u,v) for u,v in ((0,0),(.076,.05),(.149,.164),
                                                 (.055,.121),(0,.078))],0,.039,e.enamel)
                    outline([(s*u,v) for u,v in ((.028,.054),(.13,.144),(.044,.103))],
                            -.021,.014,e.foil)
            shells(x,.332,.152)
            for j in range(3):
                u = (.466+.015*j)*s
                h = .49+.075*j
                outline([(u-.018,h),(u,h+.039),(u+.018,h),(u,h-.02)],.434,.011,BRONZE)
                dot((u,.428,h),.008,SHELL)
            pipe([(.411*s,.468,.419),(.46*s,.446,.582),(.469*s,.443,.717)],.005,BRONZE,5)
            for u in (.077,.097):
                rod((x+.044*s,.506,.359),(x+.162*s,.151+u,.106),.014,BRONZE)
            rock((x+.123*s,.225,.034),.127,.203,pick(FLAG))
        pipe([(-.391,.52,1.009),(-.22,.52,1.06),(0,.52,1.123),(.22,.52,1.06),(.391,.52,1.009)],
             .041,BEAM,9)
        for s in SIDES:
            outline([(0,1.073),(s*.32,.969),(s*.331,1.041),(0,1.164)],.519,.074,e.base)
            rod((0,.472,1.112),(.338*s,.472,1.015),.011,GILT)
        turned((0,.518,1.099),[(0,.085),(.061,.066),(.079,.04)],BRONZE,10)
    for i in range(5):
        _reed(i)
    _windcatcher()
    return {"Vane":"Drive"}
