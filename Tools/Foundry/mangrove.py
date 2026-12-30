"""Living tidal nursery. Salt roots guard a seed raised by two folding leaves."""
from math import cos, sin, tau

from bench import FLAG, MOSS, SIDES, dot
from coast import FIR, apron, rock, shells
from fittings import rim
from geo import pick, UP, X, U, V, block, frame, locator, outline, pipe, pivot, place, rod, sweep, turned
from jewels import GROVE
from pigment import BRASS, BRONZE, GILT, OXIDE

BARK = ("Bark_70371e","Bark_7e4a29","Bark_754632","Bark_512b26")
MOSSY = ("Leaf_739745","Leaf_889b3b","Leaf_367853","Leaf_2d8052","Leaf_386747")


def _leaf(base,tip,r,color):
    a = V(base)
    vec = V(tip)-a
    u,v,d = frame(vec,X if abs(vec.normalized().x)<.885 else UP)
    curve = [(0,.08,.0),(.211,.617,.18),(.45,1,.32),(.778,.659,.23),(1,.017,0)]
    rows = []
    for t,w,h in curve:
        p = a+vec*t+v*h*r
        rows.append([p+u*(r*w*k)+v*r*j for k,j in ((-1,0),(0,-.206),(1,0),(0,.137))])
    sweep(rows,color,smooth=False)
    rod(rows[0][1],rows[2][1],r*.048,GROVE.foil,4,tip=r*.012)


def _clump(x,y,z,scale):
    for i in range(5):
        a = i*tau/5
        d = scale*U(.101,.204)
        leaf = (x+d*cos(a),y+d*sin(a),z+U(.032,.18)*scale)
        _leaf((x,y,z),leaf,U(.034,.066)*scale,pick(MOSSY))


def _bud():
    e = GROVE
    with pivot("Drive",(0,.52,.703)),block("Rising seed"):
        rod((0,.52,.48),(0,.52,.796),.023,OXIDE,9)
        turned((0,.52,.613),[(0,.037),(.047,.083),(.078,.074),(.117,.028)],BRASS,10)
        turned((0,.52,.697),[(0,.037),(.059,.082),(.107,.069),(.161,.012)],
               e.energy,9,smooth=False)
        for j in range(5):
            with place((0,.52,.667),j*tau/5):
                pipe([(0,-.042,0),(0,-.079,.049),(0,-.08,.098),(0,-.006,.196)],
                     (.014,.011,.008,.003),GILT,5)
                _leaf((0,-.071,.031),(0,-.106,.107),.022,e.enamel)
        rim((0,.52,.693),.086,.013,.026,e.base,UP,12)
    locator("Seed",(0,.52,.856))
    for s in SIDES:
        x = .136*s
        with pivot("LeafL" if s>0 else "LeafR",(x,.477,.643)),block("Folded calyx"):
            pipe([(x,.477,.633),(.166*s,.48,.745),(.158*s,.489,.862),
                  (.117*s,.497,.93)],(.032,.038,.021,.009),e.base,7)
            _leaf((x,.477,.646),(.137*s,.5,.969),.041,pick(MOSSY))
            _leaf((x,.472,.662),(.136*s,.38,.897),.042,e.foil)
            pipe([(x,.432,.657),(.166*s,.397,.752),(.142*s,.397,.841),
                  (.129*s,.383,.895)],(.011,.005,.006,.002),GILT,6)
            dot((x,.448,.643),.026,BRONZE)
            dot((x,.439,.643),.012,GILT)


def grove():
    e = GROVE
    apron(e)
    with block("Mangrove roots"):
        for i,s in enumerate(SIDES):
            x = .508*s
            rock((x,.224,.029),.144,.198,MOSS)
            rock((x,.058,.031),.129,.14,pick(FLAG))
            pipe([(.044*s,.54,.154),(.173*s,.556,.476),(.332*s,.518,.642),(.408*s,.469,.879),
                  (.53*s,.426,1.011+.136*i)],(.126,.104,.079,.058,.018),pick(BARK),9)
            pipe([(.31*s,.51,.61),(.378*s,.525,.948),(.48*s,.524,1.158+.095*i)],
                 (.069,.043,.013),FIR,8)
            pipe([(.413*s,.487,.814),(.544*s,.365,.627),(.591*s,.197,.223),
                  (.557*s,.025,.064)],(.061,.064,.052,.027),pick(BARK),8)
            for j in range(3):
                pipe([(.18*s,.491,.408),((.291+.05*j)*s,.351,.343-j*.036),
                      ((.416+.051*j)*s,.248,.154),((.46+.068*j)*s,.111,.089)],
                     (.041,.032,.027,.021),BARK[j],6)
            pipe([(.308*s,.462,.616),(.372*s,.436,.753),(.476*s,.401,.866),
                  (.57*s,.349,.712)],.013,e.enamel,6)
            pipe([(.069*s,.412,.19),(.146*s,.461,.488),(.292*s,.464,.638),(.35*s,.444,.788)],
                 (.005,.018,.013,.001),BARK[3],5)
            pipe([(.557*s,.015,.072),(.585*s,.151,.23),(.545*s,.321,.597),(.443*s,.404,.762)],
                 (.009,.013,.019,.001),FIR,6)
            pipe([(.542*s,.08,.123),(.492*s,.07,.153),(.458*s,.076,.164),(.421*s,.102,.073)],
                 (.027,.028,.024,.013),FIR,6)
            _clump(.52*s,.433,.985+.133*i,.81)
            _clump(.469*s,.523,1.132+.092*i,1.117)
            _clump(.359*s,.525,.916,.693)
            _clump(.536*s,.182,.145,.741)
            if i:
                rock((.527,-.194,.027),.113,.118,MOSS)
                _clump(.524,-.191,.129,.813)
            for u in range(3):
                with place((.451*s,.446,1.108+.106*i),u*tau/3):
                    a = (.064,.023,-.158-u*.029)
                    rod((0,0,0),a,.005,GROVE.enamel,5)
                    turned(a,[(-.043,.004),(-.018,.021),(0,.016)],e.energy if u==1 else e.glass,
                           6,smooth=False)
            shells(.521*s,.082,.124)
        turned((0,.525,0),[(.056,.136),(.166,.164),(.267,.125),(.476,.09),(.54,.137),(.615,.161)],
               FIR,10,smooth=False)
        for j in range(5):
            with place((0,.524,.3),j*tau/5):
                pipe([(0,-.114,-.201),(-.077,-.125,-.097),(-.068,-.097,.12),
                      (0,-.111,.193),(.077,-.121,.266)],(.037,.049,.026,.022,.017),pick(BARK),7)
        rim((0,.52,.622),.064,.04,.019,BRONZE,UP,10)
        rim((0,.525,.591),.169,.036,.043,OXIDE,UP,12)
        rim((0,.525,.611),.17,.019,.014,BRASS,UP,12)
        for j in range(5):
            a = tau*j/5
            with place((0,.525,.512),a):
                outline([(x*.00151,z*.00151) for x,z in e.skin],-.153,.016,GILT)
    _bud()
    return {"Seed":"Drive"}
