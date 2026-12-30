"""Small joinery and carved furnishings shared by the lakeside interiors."""
from math import sqrt, atan2
from geo import *
from palette import *
from joinery import arch, moulding
from details import bloom, leaf, ivy, seal, parcel

MAPLE=colors("Wood","9f5d34 a9633d ab754d 92502e b9774b 965530")
WALNUT=colors("Wood","5f3929 774030 72412b 683921 8e4826")
GILT='Brass_d59840'
ECRU='Fabric_f9e7ba'
INDIGO='Fabric_1c4558'
RED='Fabric_a83831'
JADE='Paint_3e716c'
MOSS='Paint_486350'
POTTERY=colors('Ceramic','256875 30797a 7b3b2d d5994b d3bc7a 733233')
FIRELIGHT='Glow_ffce78'
WICK='Wood_241c20'
WAX='Ceramic_ffdc98'
DARK='Metal_271f1d'


def relief(x,z,w,h,depth,mat):
    box((x,-depth*.5,z),(w,depth,h),mat)


def panel(w,h,thickness,shade,trim,rail=.045,raised=.018):
    """Moulded wood panel in XZ. Face at y=0, detail extending toward -Y."""
    box((0,thickness*.5,0),(w,thickness,h),shade)
    for s in [-1,1]:
        box((s*(w-rail)*.5,0,0),(rail,raised*2,h),trim)
        box((0,0,s*(h-rail)*.5),(w-rail*2,raised*2,rail),trim)
        if min(w,h)>.23:
            box((s*(w*.5-rail-.011),0,0),(.018,raised*1.4,h-rail*2),PINE)
            box((0,0,s*(h*.5-rail-.011)),(w-rail*2-.039,raised*1.4,.018),PINE)


def rose(p,r,petals=6,tone=GILT):
    p=V(p)
    for i in range(petals):
        a=tau*i/petals
        d=X*cos(a)+UP*sin(a)
        n=V((-sin(a),0,cos(a)))
        vecs=[p+d*.08*r,p+d*.54*r+n*.166*r,p+d*r,p+d*.54*r-n*.166*r]
        prism(vecs,(0,-r*.075,0),tone)
    turned(p,[(0,r*.18),(.12*r,.17*r),(.17*r,.1*r)],GOLD,9,FRONT)


def scroll(x,y,z,length,height,hand=1,tone=BRASS,r=.009):
    def curve(u,v):
        return (x+hand*u*length,y,z+height*v)
    a=bezier(curve(0,0),curve(.43,.12),curve(1.15,.06),curve(.95,.65),9)
    a+=bezier(curve(.95,.65),curve(.87,1.02),curve(.44,.91),curve(.55,.57),7)[1:]
    a+=bezier(curve(.55,.57),curve(.67,.24),curve(.88,.52),curve(.73,.58),5)[1:]
    pipe(a,r,tone,5)
    ball(a[-1],r*1.58,GOLD,7,4)


def knob(p,r=.025):
    p=V(p)
    turned(p,[(0,r),(.007,r*1.07),(.014,r*.59),(.033,r*.48),
              (.038,r*.84),(.051,r*.96),(.057,r*.78),(.061,r*.45)],BRASS,12,FRONT)


def lathe_post(p,h,r,wood=CEDAR):
    turned(p,[(t*h,a*r) for t,a in [(0,.85),(.025,1.),(.047,1),(.06,.83),
                  (.116,.73),(.154,.95),(.185,.93),(.201,.67),(.235,.57),
                  (.36,.67),(.57,.52),(.644,.41),(.706,.79),(.733,.79),
                  (.75,.59),(.78,.88),(.84,.95),(.911,.63),(.963,1.),(1.,1.)]],wood,12)
    for z,s in [(.176,.955),(.724,.814),(.972,1.021)]:
        turned(p,[(h*z,s*r),(h*z+.009,s*r)],BRASS,12)


def candle(p,height=.161,radius=.031,drips=True):
    p=V(p)
    r=radius
    turned(p,[(0,.048),(.007,.057),(.012,.055),(.017,.027),
              (.043,.021),(.056,.038),(.068,.041),(.075,.036)],GILT,13)
    qt=p+UP*.068
    turned(qt,[(0,r),(height-.012,r),(height,r*.86),(height-.013,r*.64)],WAX,13)
    if drips:
        for j in range(4):
            a=1.32*j-2.39
            u=V((cos(a),sin(a),0))
            tip=qt+UP*(height-U(.016,.059))+u*r
            pipe([qt+UP*(height-.009)+u*.81*r,qt+UP*(height-.003)+u*r,tip],
                 [.008,.008,.0045],WAX,5)
            ball(tip,.0053,WAX,6,3)
    q=qt+UP*height
    rod(q-UP*.011,q+UP*.018,.003,WICK,5)
    turned(q+UP*.011,[(0,.006),(.011,.012),(.026,.009),(.047,.0012)],FIRELIGHT,8,
           axis=(.13,0,1))


def footed_vase(x,y,z,scale=1.,tone=None,pal=CREAM):
    with place((x,y,z),scale=scale):
        with block("Fluted vase"):
            color=tone or pick(POTTERY)
            turned((0,0,0),[(0,.085),(.01,.094),(.027,.087),(.064,.084),
                            (.118,.111),(.187,.103),(.221,.068),(.233,.046),
                            (.286,.044),(.294,.059),(.309,.058),(.312,.044),(.298,.032)],
                   color,18)
            for h,r in [(.025,.093),(.095,.103),(.201,.091),(.295,.0595)]:
                ring((0,0,h),r,.0034,BRASS,UP,19,4)
            for s in [-1,1]:
                pipe(bezier((.044*s,0,.262),(.144*s,0,.283),(.148*s,0,.179),
                            (.101*s,0,.162),9),.011,color,7)
            for j in range(11):
                a=j*2.4
                tip=V((cos(a)*U(.085,.152),sin(a)*U(.08,.16),U(.436,.658)))
                start=V((cos(a)*.026,sin(a)*.026,.292))
                rod(start,tip,.0045,"Stem_4b7238",5,.0022)
                leaf(start.lerp(tip,.53),(.086*cos(a),.074*sin(a),.105),.037,pick(HERBS),
                     normal=(.4*cos(a),.48*sin(a),1))
                leaf(start.lerp(tip,.28),(-.054*sin(a),.082*cos(a),.077),.025,pick(HERBS),
                     normal=(.2*cos(a),.46*sin(a),1))
                n=V((cos(a),sin(a),U(.41,1.12))).normalized()
                bloom(tip,n,U(.043,.062),pick(pal),GOLD,7)
                bloom(tip+n*.012,n,U(.026,.038),pick(pal),GOLD,5)
                ball(tip+n*.028,.0115,GOLD,7,4)


def lantern_shade(p,scale=1.):
    with place(p,scale=scale):
        turned((0,0,0),[(.01,.028),(.05,.066),(.115,.086),(.174,.067),
                       (.205,.04),(.232,.029)],FIRELIGHT,14)
        for h,r in [(.014,.048),(.049,.072),(.192,.057),(.217,.047)]:
            ring((0,0,h),r,.0062,BRASS,UP,14)
        for j in range(6):
            d=V((cos(j*pi/3),sin(j*pi/3),0))
            pipe([d*.034+UP*.004,d*.074+UP*.056,d*.088+UP*.113,d*.07+UP*.175,d*.038+UP*.231],.005,BRONZE,5)
        turned((0,0,0),[(-.037,.022),(-.013,.035),(.005,.063),(.023,.061),(.025,.036)],GILT,12)
        turned((0,0,.217),[(0,.042),(.02,.071),(.042,.041),(.07,.026)],BRONZE,12)
        ball((0,0,.291),.024,GILT,8,4)


def landscape(x,y,z,w=1.36,variant=0,window=False):
    """A cut-paper panorama inside a deep bevelled frame."""
    h=.618
    swatches=("f5b971","ffdc9a","f9ab69","d18153","4f8289","8fa699","345965","20494d","bd7554","fcdb82")
    ice=("93c5cc","f7d6ac","f1bea3","bf796b","618d9c","8db8ad","457685","28485c","d56e4f","f6c18a")
    colors=[('Glass_' if window else 'Paint_')+s for s in (ice if variant%2 else swatches)]
    with place((x,y,z),scale=w):
        with block("Panorama - mountains, lake and tiny sail"):
            outline([(-.5,-h*.5),(.5,-h*.5),(.5,h*.5),(-.5,h*.5)],0,.012,colors[0])
            rod((-.179,.0,.123),(-.179,-.009,.123),.113,colors[1],38)
            def layer(offset,pairs,shade,bottom=-h*.5):
                fill=([(-.5,bottom)]+pairs+[(.5,bottom)])
                outline(fill,-.006-offset*.003,.003,shade)
            layer(2,[(-.5,.117),(-.314,.175),(-.27,.128),(-.098,.016),
                     (.131,.162),(.22,.241),(.301,.152),(.34,.177),(.5,.069)],colors[4])
            outline([(.13,.161),(.22,.241),(.278,.181),(.24,.164),
                     (.203,.194),(.192,.163)],-.014,.002,colors[1])
            layer(3,[(-.5,.03),(-.395,.123),(-.239,.056),(-.088,-.028),(.06,.032),
                     (.17,.02),(.39,.121),(.5,.1)],colors[5])
            layer(4,[(-.5,-.078),(.5,-.078)],colors[4])
            for j in range(19):
                px=U(-.38,.352)
                ht=U(-.263,-.09)
                box((px,-.021,ht),(U(.015,.086),.002,.0047),pick([colors[1],colors[5]]))
            layer(6,[(-.5,.021),(-.331,-.053),(-.166,-.092),(.044,-.137),
                     (.192,-.094),(.289,-.052),(.5,.025)],colors[6],-.142)
            for sign in [-1,1]:
                for j in range(7):
                    pos=V((sign*(.251+.037*j),-.028,-.126+.012*j))
                    hh=U(.11,.222)*(1+j*.106)
                    for level in range(3):
                        rr=hh*(.196-.037*level)
                        zz=pos.z+hh*.218*level
                        outline([(pos.x-rr,zz),(pos.x,zz+hh*.477),(pos.x+rr,zz)],
                                pos.y-.0014*(level+j),.0011,colors[7] if j%3 else colors[6])
            outline([(.002,-.207),(.029,-.232),(.16,-.232),(.19,-.203)],-.032,.002,colors[8])
            rod((.092,-.034,-.204),(.092,-.034,-.043),.0023,colors[7],5)
            outline([(.091,-.059),(.091,-.186),(.003,-.192)],-.036,.002,colors[1])
            outline([(.097,-.095),(.182,-.193),(.097,-.191)],-.036,.002,colors[9])
            for dx,dz in [(-.074,.172),(.03,.138),(-.042,.126)]:
                pipe([(dx-.022,-.026,dz+.011),(dx,-.026,dz),(dx+.024,-.026,dz+.011)],
                     .0024,colors[7],5)
        with block("Panorama - walnut mount",.004):
            for s in (-1,1):
                box((s*.484,-.027,0),(.036,.067,h+.03),BARK)
                box((s*.46,-.049,0),(.013,.027,h-.03),GILT)
                box((0,-.027,s*(h*.5-.015)),(1.,.067,.036),CEDAR)
                box((0,-.049,s*(h*.5-.037)),(.915,.027,.012),GOLD)
