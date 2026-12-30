"""Working tools for the forge, mine and fishing quay."""
from workshop import *


def smith():
    bib=overalls("Smith",TAN,CARBON,STITCH)
    for s in [-1.,1.]:
        for j in range(4):
            p=V((s*(.138-.011*j),-.157,.696+.052*j))
            button(bib,p,-Y,.006,STITCH,False)
    # A stamped anvil on the fire apron.
    plate(bib,[(-.071,-.186,.837),(.066,-.186,.837),(.074,-.186,.823),
               (.031,-.186,.801),(.027,-.186,.786),(.044,-.186,.769),
               (-.044,-.186,.769),(-.027,-.186,.786),(-.036,-.186,.809)],
          (0,-.005,0),COCOA,.043)
    wire(bib,[(-.066,-.195,.836),(.066,-.195,.836)],.003,LIGHT,5,1)
    belt=P("Smith - tong loops and hammer frog","Bag")
    p=V((-.197,.068,.65))
    wire(belt,[p+X*.055,p-Z*.116,p-X*.018-Z*.187],[(.044,.009)]*3,COCOA,8,3,Y,power=.48)
    shaft=V((.024,.126,1)).normalized()
    wire(belt,[p-shaft*.258,p-shaft*.21,p+shaft*.101,p+shaft*.147],
         [.027,.019,.023,.026],DARKWOOD,10,2,X)
    for j in range(8):
        ring(belt,p-shaft*(.141+j*.011),shaft,.021,.0035,TAN,11,4)
    head=p+shaft*.126
    wire(belt,[head-Y*.122,head-Y*.106,head-Y*.077,head+Y*.036,head+Y*.071,head+Y*.113],
         [(.059,.049),(.056,.046),(.044,.039),(.054,.044),(.046,.031),(.019,.028)],
         lambda i,j:BANDS if j in (0,4) else COAL,12,1,Z,power=.464)
    button(belt,head-X*.041,-X,.011)
    for j in [-.011,.031]:
        ring(belt,p-Z*.014+Z*j,Z,.036,.009,TAN,13)
    for s in [-1.,1.]:
        wire(belt,[(.168,.167,.884),(.163,.171,.713),(.144+s*.021,.178,.576),
                   (.163+s*.02,.163,.466)],.009,COAL,7,3,X)
    raised(belt,(.166,.184,.693),Y,.02,BRONZE,.017,LIGHT)
    ring(belt,(.157,.16,.676),Z,.053,.009,TAN,15)
    for side,s in SIDES:
        fore=P("Smith - segmented gauntlet "+side,"Elbow"+side)
        band=fore.loft([(.576,.058,.056,.236*s,-.082),(.582,.064,.061,.235*s,-.081),
                       (.65,.073,.075,.24*s,-.044),(.695,.072,.068,.24*s,-.034),
                       (.708,.066,.061,.237*s,-.034)],CARBON,18,1)
        for layer in [band[1],band[3]]:
            fore.rim(layer,.0041,TAN,5)
        for j in [1,2,3]:
            button(fore,(s*.303,-.068+.008*j,.59+.028*j),s*X,.006)
        for j in range(3):
            ring(fore,(s*.236,-.034,.69+.017*j),(.0,.26,1.),.069,.009,LINEN,15)
        boot=P("Smith - steel toe "+side,"Foot"+side)
        toe=V((s*.123,-.112,.048))
        boot.oval(toe,(.069,.061,.048),STORM,13,7,power=.744)
        wire(boot,[toe-X*.061,toe+Z*.048-Y*.014,toe+X*.061],.006,GOLD,6,2,Y)


def harness(k,dye,trim):
    for s in [-1.,1.]:
        line=[(.126*s,-.086,.675),(.113*s,-.136,.762),(.119*s,-.141,.907),
              (.14*s,-.109,.963),(.155*s,-.041,.99),(.152*s,.052,.989),
              (.132*s,.144,.925),(.127*s,.173,.799),(.159*s,.13,.679)]
        wire(k,line,[(.022,.009)]*len(line),dye,9,3,X,power=.534)
        buckle(k,(s*.116,-.157,.818),.029,.031,trim)
        for j in [0,1,2]:
            k.disk((s*.116,-.152,.757+j*.013),-Y,.0038,.003,trim,7)


def miner():
    k=P("Miner - harness and safety buckles","Spine")
    harness(k,TAN,GOLD)
    for j in range(3):
        q=V((-.05+j*.048,-.151,.762))
        panel(k,q,.041,.029,.062,STORM,.257)
        raised(k,q-Y*.015,-Y,.009,GOLD,.004,LIGHT,8)
    p=V((0,.244,.791))
    pack=hand_bag(p,COCOA,TAN)
    panel(pack,p-Z*.107,.347,.154,.162,LEATHER,.296)
    panel(pack,p+Y*.077-Z*.121,.221,.054,.103,TEAL,.234)
    for s in [-1.,1.]:
        c=p+Z*.145
        ring(pack,c+X*s*.093,X,.067,.013,TAN,14)
        for i in range(3):
            ring(pack,c+X*s*.234,X,.051-.015*i,.003,GOLD,16)
        q=p+V((.166*s,.041,-.124))
        crystal(pack,q,q+V((.028*s,.019,.141)),.041,
                ("Ceramic_Ore_125175","Ceramic_Ore_267A9F","Ceramic_Peak_47BABB",GEM),6)
    wire(pack,[p+Z*.145-X*.234,p+Z*.145+X*.234],.061,CLOVER,15,1,Y)
    # A strapped pick and a loop of climbing rope.
    p=V((.173,.364,.973))
    wire(pack,[p+V((-.364,.0,-.411)),p+V((.013,.0,.014))],.016,DARKWOOD,9,1)
    wire(pack,[p+V((-.136,0,.081)),p-X*.061+Z*.051,p,p+X*.047-Z*.081,p+X*.052-Z*.153],
         [.004,.021,.034,.023,.004],STORM,8,3,Y)
    button(pack,p+Y*.036,Y,.014)
    for j in range(4):
        ring(pack,(-.183-.009*j,.231,.763),X,(.076,.101),.0074,STITCH,21)
    for side,s in SIDES:
        sleeve=P("Miner - shoulder guard "+side,"Arm"+side)
        sleeve.oval((.198*s,-.011,.907),(.082,.084,.065),COCOA,13,7)
        button(sleeve,(s*.274,-.042,.916),s*X,.018)
        knee=P("Miner - knee plates "+side,"Knee"+side)
        knee.oval((s*.108,-.078,.307),(.052,.027,.056),STORM,13,7,power=.716)
        for dx in [-1,1]:
            button(knee,(s*.109+.026*dx,-.1,.327),-Y,.006)


def angler():
    bib=overalls("Angler",CLOVER,COCOA,GOLD)
    # A steep woven shoulder strap and cork floats.
    wire(bib,[(-.182,.046,.69),(-.173,-.107,.737),(-.129,-.182,.759),
              (-.063,-.194,.792),(.014,-.195,.836),(.101,-.181,.887),
              (.161,-.138,.939),(.181,-.029,.98),(.189,.101,.93),(.068,.215,.865)],
         [(.021,.009)]*10,TAN,9,3,Z,power=.49)
    for j in range(5):
        u=.142-.047*j
        p=V((u,-.191+.014*abs(j-2),.699+.006*j))
        wire(bib,[p+Z*.014,p+Z*.056],.003,CARBON,5,1)
        bib.oval(p,(.014,.014,.025),SCARLET if j%2 else LIGHT,9,6)
        ring(bib,p,Z,.014,.004,LINEN,10)
    pack=P("Angler - fly creel and landing net","Bag")
    p=V((-.046,.218,.675))
    basket=[]
    for j in range(8):
        w=.144+.004*j
        basket.append(ellipse(p+Z*(.016*j),(w,.094+j*.003),26,power=.53))
    pack.skin(basket,BRIDLE)
    for j,row in enumerate(basket):
        pack.rim(row,.0078,HONEY if j%2 else OAK,5)
    for i in range(0,26,2):
        wire(pack,[q[i] for q in basket],.006,COCOA,5,1,X)
    panel(pack,p+Z*.131,.36,.24,.026,DARKWOOD)
    button(pack,p+Y*.129+Z*.097,Y,.019)
    handle=V((.124,.291,.993))
    wire(pack,[handle,handle-X*.226-Z*.469],.014,HONEY,9,1,Y)
    ring(pack,handle,Y,(.143,.178),.012,BRONZE,23)
    for i in range(-4,5):
        u=i/5
        r=sqrt(1.-u*u)
        wire(pack,[handle+X*.14*u-Z*.175*r,handle+X*.14*u+Y*(.034*r),
                   handle+X*.14*u+Z*.175*r],.0019,CREAM,4,2,Y)
        wire(pack,[handle+Z*.175*u-X*.14*r,handle+Z*.175*u+Y*(.034*r),
                   handle+Z*.175*u+X*.14*r],.0019,CREAM,4,2,Y)
