"""Inner-court glazed conservatory, wrought gallery and half-timber infill."""
import geo
from geo import *
from window_scene import winter_garden
from palette import *
from details import flowerbox, ivy, lantern


def glasshouse(x,y,width):
    with place((x,y,0)):
        z0=.412
        h=1.849
        bay=.544
        panels=7
        delta=width/panels
        def pos(t,z):
            return V(((t-.5)*width, -bay*(1-.39*(t*2.-1.)**4),z))
        with block('Conservatory plinth',.011):
            box((0,-.133,z0*.5),(width,.384,z0),OXIDE)
            for i in range(panels):
                a,b=pos(i/panels,.0),pos((i+1)/panels,.0)
                prism([a,b,(b.x,.01,0),(a.x,.01,0)],(0,0,z0-.054),pick(RUBBLE))
                beam(a+UP*(z0-.043),b+UP*(z0-.043),.093,PINE,.153,UP)
                beam(a+UP*.117,b+UP*.117,.178,pick(SLATE),.039,UP)
        with block('Leaded garden bays'):
            for i in range(panels):
                a,b=pos(i/panels,z0),pos((i+1)/panels,z0)
                for sy,ey in [(0,.442),(.446,1.294),(1.3,h)]:
                    offset=Y*(0. if geo.far else .228)
                    prism([a+UP*sy+offset,b+UP*sy+offset,b+UP*ey+offset,a+UP*ey+offset],
                          (0,.041,0),pick(DARK_GLASS if sy==0 else GLASS))
                for dh in [.456,1.312,h-.034]:
                    beam(a+UP*dh,b+UP*dh,.056,OXIDE,.074,UP)
                p0=a+FRONT*.044
                p1=b+FRONT*.044
                mid=(p0+p1)*.5
                pipe(bezier(p0+UP*1.377,p0+UP*1.775,mid+UP*1.675,mid+UP*(h-.022),6),.018,DARK_GOLD,5)
                pipe(bezier(p1+UP*1.377,p1+UP*1.775,mid+UP*1.675,mid+UP*(h-.022),6),.018,DARK_GOLD,5)
                ring(mid+UP*1.541,.072,.013,BRASS,FRONT,12,5)
                beam(mid+UP*.491,mid+UP*1.274,.029,OXIDE,.034,X)
                rod(mid+UP*.816,mid+UP*.816+Y*.075,.023,BRASS,6)
            for i in range(panels+1):
                p=pos(i/panels,z0)+FRONT*.041
                turned(p,[(0,.041),(.074,.073),(.146,.052),(.191,.032),(h-.161,.03),
                          (h-.095,.056),(h-.019,.054),(h,.073)],OXIDE,8)
                for zh in [.177,h-.153]:
                    turned(p+UP*zh,[(-.021,.041),(.019,.041)],BRASS,8)
            for side in [-1,1]:
                box((side*width*.5,-.144,z0+h*.5),(.038,.358,h),pick(GLASS))
                for zh in [.458,1.313,h-.042]:
                    box((side*width*.5,-.147,z0+zh),(.065,.366,.064),OXIDE)
                box((side*width*.5,-.022,z0+h*.5),(.086,.104,h),OXIDE)
        if not geo.far:
            winter_garden(pos,z0)
        with block('Bent glass canopy'):
            ztop=z0+h
            def arch_top(t):
                base=pos(t,ztop)
                return bezier((base.x,base.y-.136,base.z),(base.x,base.y-.137,base.z+.406),
                              (base.x,-.242,base.z+.446),(base.x,.045,base.z+.52),6)
            for i in range(panels):
                a,b=arch_top(i/panels),arch_top((i+1)/panels)
                for j in range(6):
                    prism([a[j],b[j],b[j+1],a[j+1]],(0,.029,-.026),pick(PATINA))
                pipe(a,.024,DARK_GOLD,6)
                p0,p1=a[0],b[0]
                beam(p0,p1,.098,OXIDE,.088,UP)
                beam(p0-UP*.059,p1-UP*.059,.025,BRASS,.086,UP)
            pipe(arch_top(1),.024,DARK_GOLD,6)
        for side in [-1,1]:
            flowerbox(.802*side,-.614,z0-.245,.997,2 if side>0 else 0)


def gallery(x,y,z,width):
    with place((x,y,z)):
        with block('Balcony decking',.009):
            for j in range(6):
                box((0,-.153*j-.08,0),(width,.151,.071),pick(HONEY))
            for side in [-1,1]:
                for xpos in [side*width*.484,side*width*.32,side*.41]:
                    box((xpos,-.465,-.123),(.116,.951,.153),CEDAR)
            box((0,-.923,-.066),(width+.113,.095,.183),CEDAR)
            box((0,-.974,-.035),(width+.134,.036,.057),PINE)
        with block('Ironwork railing'):
            for side in [-1,1]:
                for j in range(4):
                    x=side*((width-.102)*.5)
                    p=V((x,-.917+j*.299,.037))
                    turned(p,[(0,.037),(.086,.044),(.154,.022),(.607,.021),(.688,.044),(.726,.031)],IRON,7)
                    ball(p+UP*.779,.046,BRASS,7,3)
                for zh in [.142,.747]:
                    rod((x,-.911,zh),(x,-.016,zh),.039 if zh>.3 else .021,IRON,7)
            for zh in [.143,.745]:
                rod((-width*.5,-.913,zh),(width*.5,-.913,zh),.033 if zh>.3 else .019,IRON,8)
            count=10
            w=(width-.1)/count
            for i in range(count):
                a=V(((i-count*.5)*w,-.913,.136))
                b=a+X*w
                rod(a,a+UP*.605,.017,IRON,6)
                d=(a+b)*.5+UP*.31
                path=bezier(a+UP*.021,a+X*(w*.679)+UP*.012,a+UP*.264,d,6)
                pipe(path,.014,IRON,5)
                pipe([2*d-p for p in path],.014,IRON,5)
                path=[V((2*d.x-p.x,p.y,p.z)) for p in path]
                pipe(path,.014,IRON,5)
                pipe([2*d-p for p in path],.014,IRON,5)
                ball(d,.039,DARK_GOLD,7,3)
        for side in [-1,1]:
            flowerbox(width*.27*side,-.964,.358,width*.371,3 if side<0 else 2)
        ivy((-.318,-1.019,.472),.592,.526,3)


def panel_frame(w,base,top,bays=4,braces=True):
    with block('Oak panel courses',.012):
        for z in [base,top]:
            box((0,-.041,z),(w,.101,.134),CEDAR)
        for i in range(bays+1):
            x=w*(i/bays-.5)
            box((x,-.039,(base+top)*.5),(.094,.123,top-base+.014),GRAIN[0])
        if not braces:
            return
        for sign in [-1,1]:
            x=sign*(w*.5-.05)
            q=sign*(w*.5-w/bays+.041)
            beam((x,-.037,base+.052),(q,-.037,top-.057),.078,CEDAR,.104,Y)

