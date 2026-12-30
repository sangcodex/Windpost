"""Clock, bell, weather vane and raised copper roof."""
import geo
from geo import *
from palette import *


def dial(radius=.758,moving=True):
    with place(scale=radius):
        with block('Enamel clock dial'):
            turned((0,0,0),[(-.007,1),(.061,1.053),(.079,1.058),(.113,1),(.125,.917)],BRONZE,40,FRONT)
            ring((0,-.086,0),1.013,.038,BRASS,FRONT,40,6)
            turned((0,-.106,0),[(0,.938),(.031,.937),(.039,.917)],'Glow_ffdfa1',40,FRONT)
            ring((0,-.146,0),.91,.017,IRON,FRONT,40,5)
            ring((0,-.149,0),.574,.012,DARK_GOLD,FRONT,32,5)
            ring((0,-.149,0),.531,.011,DARK_GOLD,FRONT,32,5)
            for i in range(0,60,5 if geo.far else 1):
                a=i*tau/60
                v=V((sin(a),0,cos(a)))
                length=.059 if i%5==0 else .026
                m=v*.881-Y*.154
                beam(m,m-length*v,.015 if i%5==0 else .009,IRON,.012,Y)
            symbols={'I':[(-.021,-.095,.021,-.095),(-.021,.095,.021,.095),(0,-.095,0,.095)],
                     'V':[(-.043,.095,0,-.095),(0,-.095,.043,.095)],
                     'X':[(-.038,.095,.038,-.095),(-.038,-.095,.038,.095)]}
            for i,roman in enumerate(['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']):
                a=i*tau/12
                with place(rot=(0,a,0)):
                    if geo.far and not moving:
                        box((0,-.159,.701),(.034,.013,.147),IRON)
                        continue
                    widths=[.06 if letter=='I' else .09 for letter in roman]
                    start=-sum(widths)*.5
                    for letter,w in zip(roman,widths):
                        u=start+w*.5
                        for xa,za,xb,zb in symbols[letter]:
                            beam((xa+u,-.158,.7+za),(xb+u,-.158,.7+zb),.012,IRON,.019,Y)
                        start+=w
            turned((0,-.154,0),[(0,.114),(.064,.094),(.086,.097),(.144,.064)],BRONZE,12,FRONT)
            ball((0,-.311,0),.067,GOLD,10,4)
            for sign in [-1,1]:
                a=sign*.852
                for b in [-.843,.843]:
                    rod((a,.171,b),(a,-.039,b),.071,BRONZE,9)
                    ring((a,-.051,b),.066,.014,BRASS,FRONT,10,5)
                    ball((a,-.057,b),.036,GOLD,7,3)
        for name,length,y,angle in [('Hour',.595,-.216,-pi*.34),('Minute',.806,-.262,pi*.32)]:
            def hand():
                with block('Filigree '+name.lower()):
                    outline([(-.024,-.226),(.024,-.226),(.034,.156),(.043,.56*length),(.072,.71*length),
                             (.016,.89*length),(0,length),(-.016,.89*length),(-.072,.71*length),(-.043,.56*length),
                             (-.034,.156)],y,.029,SEAM)
                    rod((0,y-.026,.118),(0,y-.026,.658*length),.009,GOLD,5)
                    ring((0,y-.023,-.172),.052,.012,IRON,FRONT,12,5)
                    rod((0,y-.023,.7*length),(0,y-.033,.7*length),.027,BRASS,6)
            if moving:
                with pivot(name,(0,y,0)):
                    hand()
            else:
                with place(rot=(0,angle,0)):
                    hand()


def vane(height):
    with place((0,0,height)):
        with block('North wind spire'):
            turned((0,0,0),[(0,.118),(.051,.115),(.121,.074),(.331,.038),(.918,.015),(.98,.0+.006)],BRASS,10)
            ball((0,0,.285),.125,GOLD,10,5)
            ball((0,0,.898),.043,GOLD,7,4)
        with pivot('Vane',(0,0,.54)):
            with block('Wind pointer'):
                rod((-.67,0,.629),(.691,0,.629),.019,BRASS)
                outline([(-.761,.633),(-.476,.748),(-.536,.639),(-.474,.528)],0,.039,BRONZE)
                for i in range(3):
                    outline([(-.51+i*.099,.634),(-.36+i*.099,.734),(-.41+i*.099,.638),
                             (-.35+i*.099,.543)],-.003,.032,BRASS)
                n=10
                for j in range(n):
                    us=[j/n,(j+1)/n]
                    def p(t,h):
                        return V((.089+t*.917-.135*max(0,t-.8)*5*(1.-2*abs(h-.5)),
                                  .15*sin(6.28*t),.774-.168*t-.266*h))
                    for side in [-1,1]:
                        a,b=(us if side==1 else us[::-1])
                        for k in range(2):
                            face([p(a,k*.5),p(a,(k+1)*.5),p(b,(k+1)*.5),p(b,k*.5)],'Fabric_c34432')
                        for k in [0.,1.]:
                            rod(p(a,k),p(b,k),.006,GOLD,5,caps=False)
                rod((.087,0,.523),(.087,0,.814),.015,BRASS)


def cap(z, rx=1.04, h=.86):
    with block('Aged copper cupola'):
        turned((0,0,z),[(-.105,.92*rx),(-.068,rx),(.004,rx),(.035,.944*rx)],OXIDE,32)
        ring((0,0,z-.042),rx,.019,DARK_GOLD,UP,32,6)
        profile=[(0,.958),(.117,.893),(.275,.803),(.414,.652),(.542,.437),(.606,.251),(.687,.158),(.752,.097)]
        n=16
        for j in range(n):
            a,b=(j*tau/n,(j+1)*tau/n)
            def p(r,t,k):
                return V((rx*r*cos(t),rx*r*sin(t),z+h*k))
            c=pick(PATINA)
            path=[p(r,a,k) for k,r in profile]
            for (s,r),(s1,r1) in zip(profile,profile[1:]):
                face([p(r,a,s),p(r,b,s),p(r1,b,s1),p(r1,a,s1)],c)
            pipe(path,.018,OXIDE,6)
        ring((0,0,z+h*.607),rx*.247,.021,BRASS,UP,16,6)
        turned((0,0,z+h*.673),[(0,.131),(.093,.152),(.14,.066)],OXIDE,16)
    vane(z+h*.739)


def tower(base=3.78):
    center=5.043
    bottom=6.018
    s=.863
    with block('Clock house'):
        box((0,0,(base+5.954)*.5),(s*2,s*2,5.954-base),OXIDE)
        for side in range(4):
            with place(rot=pi*.5*side):
                for i in range(5):
                    x=(i-2)*.377
                    y=-s
                    loft=[(base,.391),(base+.044,.379),(base+.212,.276),(base+.435,.159),(.852+base,.054),(5.163,.046),(5.87,.043)]
                    c=pick(PATINA)
                    def p(q,u,v):
                        return (q*(1+u*.405),y-u,v)
                    for (a,t),(b,u) in zip(loft,loft[1:]):
                        face([p(x-.192,t,a),p(x+.192,t,a),p(x+.192,u,b),p(x-.192,u,b)],c)
                    pipe([p(x+.19,t+.007,v) for v,t in loft],.016,OXIDE,6)
                box((s+.047,-s-.047,4.922),(.127,.138,2.016),OXIDE)
                box((s+.038,-s-.123,5.177),(.082,.04,1.41),pick(PATINA))
                with place((0,-s-.063,center)):
                    if side in (0,2):
                        dial(.795,side==0)
                    else:
                        turned((0,0,0),[(0,.516),(.049,.548),(.074,.503)],OXIDE,24,FRONT)
                        turned((0,-.067,0),[(0,.478),(.022,.465)],ESPRESSO,24,FRONT)
                        ring((0,-.084,0),.48,.043,BRASS,FRONT,24,6)
                        for k in range(-3,4):
                            radius=(.421**2-(k*.109)**2)**.5
                            box((0,-.135,k*.109),(radius*2,.115,.068),pick(PATINA),(.294,0,0))
    with block('Clock cornice',.014):
        for z,w,h,c in [(5.857,1.971,.09,CEDAR),(5.94,2.097,.077,BRONZE),(6.011,2.181,.125,PATINA[3]),(6.068,2.223,.038,BRASS)]:
            box((0,0,z),(w,w,h),c)
    with block('Cupola railing'):
        for side in range(4):
            with place(rot=side*pi*.5):
                for i in range(7):
                    x=(i-3)*.228
                    turned((x,-.806,bottom+.034),[(0,.038),(.05,.026),(.13,.027),(.17,.034),(.199,.022),(.27,.017),(.312,.029)],IRON,6)
                rod((-.76,-.806,bottom+.35),(.76,-.806,bottom+.35),.03,BRONZE,8)
                rod((-.76,-.806,bottom+.116),(.76,-.806,bottom+.116),.019,IRON,8)
                for x in [-.757,.757]:
                    turned((x,-.806,bottom+.056),[(0,.064),(.047,.077),(.251,.055),(.329,.083),(.399,.047)],OXIDE,7)
                    ball((x,-.806,bottom+.477),.066,BRASS,7,4)
        for j in range(8):
            a=(j+.5)*tau/8
            p=V((.744*cos(a),.744*sin(a),6.072))
            turned(p,[(0,.098),(.069,.106),(.142,.062),(.844,.067),(.937,.129),(1.001,.105)],OXIDE,10)
            for h in [.111,.891]:
                ring(p+UP*h,.081,.013,BRASS,UP,9,5)
            rod((0,0,7.072),p+UP*.991,.034,BRONZE,6)
        rod((-.665,0,7.068),(.665,0,7.068),.068,IRON)
    with pivot('Bell',(0,0,7.018)):
        with block('Brass time bell'):
            turned((0,0,6.426),[(0,.285),(.044,.307),(.066,.299),(.111,.262),(.219,.205),(.375,.184),
                                (.444,.169),(.49,.133),(.511,.05),(.57,.043),(.594,.055)],DARK_GOLD,22)
            for h,r in [(6.46,.301),(6.517,.279),(6.81,.179)]:
                ring((0,0,h),r,.012,GOLD,UP,22,5)
            ball((0,0,6.362),.073,BRONZE,9,5)
            rod((0,0,6.33),(0,0,6.51),.027,DARK_GOLD,7)
    cap(7.143,1.065,.91)
