"""Four houses built to the shared street grid, with entrances facing -Y."""
import geo
from geo import *
from palette import *
from roof import roof, gables, gutters, chimney
from joinery import eave, door, window, bay_window, brace
from details import mailbox, sign, handcart, parcel, cask, ivy, hydrangea, lantern, hollyhocks, flecks, crates, parcel_shelf
from belfry import tower


def wall_base(w,d,eave_height,tint=WALL,course=.23,rows=3):
    h=course*rows
    with block('Plaster walls',.025,2):
        box((0,0,(eave_height+h)*.5-.063),(w,d,eave_height-h+.269),tint)
    with block('Foundation mortar'):
        box((0,0,(h-.368)*.5),(w-.007,d-.007,h+.36),MORTAR)
    for side in range(4):
        width,depth=(w,d) if side%2==0 else (d,w)
        with place(rot=pi*.5*side):
            with block('Dressed plinth',.014):
                for row in range(-1,rows):
                    z=(row+.5)*course
                    span=width+(.188 if (row+side)%2 else -.182)
                    n=round(span/(course*1.723))
                    x=-span*.5
                    for j in range(n):
                        b=x+(span*.5-x)/(n-j)*(U(.82,1.18) if j<n-1 else 1.)
                        size=(b-x-.008,U(.162,.208),course-U(.004,.016))
                        box(((x+b)*.5,-depth*.5,z),size,pick(SLATE),(0,U(-.008,.008),U(-.007,.007)))
                        x=b
        with place((0,0,0),rot=side*pi*.5):
            with block('Corner studs',.012):
                top=eave_height-.037
                box((width*.5-.061,-depth*.5+.045,(top+h)*.5),(.185,.175,top-h),CEDAR)
                box((width*.5-.062,-depth*.5-.05,top-.344),(.211,.066,.59),GRAIN[3])


def dormer(x,y,base,w,eave_height,rise=.68,tiles=CLAY,paint=SEA,depth=1.94,windows=True,display=None):
    with place((x,y,0)):
        over=.175
        with block('Dormer cheeks',.012):
            box((0,depth*.5,(base+eave_height)*.5),(w,depth,eave_height-base),WALL)
            for s in [-1,1]:
                box((s*(w*.5-.012),.02,(base+eave_height)*.5),(.096,.11,eave_height-base),CEDAR)
        with place((0,depth*.5,0),rot=pi*.5):
            gables(depth+over*2,w+over*2,over,eave_height,rise,WALL,True,.033)
            roof(depth+over*2,w+over*2,eave_height,rise,tiles,.166,True,.033,finials=False)
        if windows:
            window(0,-.004,base+.12,.53*w,(eave_height-base)*.937,'shutters',paint,1,True,display=display)


def post_office():
    wall_base(8.4,6.3,3.713)
    roof(9.52,7.42,3.713,2.977)
    gables(9.52,7.42,.56,3.713,2.977,WALL,detail=True)
    gutters(9.52,7.42,3.713,2.977)
    dormer(-1.967,-2.434,4.093,2.255,5.521,.773,display='attic')
    with place(rot=pi):
        dormer(-1.658,-2.342,4.194,1.991,5.38,.695)
    with place((-2.986,.511,5.48)):
        chimney(1.681)
    with place((2.397,-2.165,0)):
        tower()
    for sign_ in [1,-1]:
        with place(rot=0 if sign_==1 else pi):
            eave(-4.13,4.13,-3.153,3.391,8)
    with place((0,-3.15,0)):
        door(.55,0)
        window(-2.284,0,1.296,1.547,1.538,'shutters',SEA,2,display='mail')
        window(2.775,0,1.205,1.325,1.54,'blind',SEA,3,True,'Fabric_75969e',display='sorting')
        sign(4.046,-.281,3.095)
        mailbox(-.69,-.045,1.434)
        handcart(-2.786,-.78,.019,-.371)
        hydrangea(1.737,-.538,.021,BLUEBELL,1.053)
        hollyhocks(-3.655,-.334,.002,1.399,PINK)
        hollyhocks(-3.219,-.461,.0,.782,CREAM)
        hollyhocks(3.424,-.314,0,1.072,CREAM)
        flecks(-.863,0,.872)
        flecks(2.021,0,1.085,2)
        ivy((-3.747,-.186,3.484),2.363,1.18,7)
        ivy((-3.038,-.258,3.467),.774,1.48,3)
        ivy((-1.199,-.166,3.468) if geo.far else (-1.097,-.411,3.468),.931,1.09,4)
        ivy((3.823,-.161,3.393),2.164,.539,4)
    with place((-4.2,0,0),rot=-pi*.5):
        bay_window(1.132,0,1.163,1.594,1.714,display='counter')
        window(-1.128,0,1.367,.905,1.39,'plain',SEA,0,True)
        window(0,0,4.008,1.084,.954,'shutters',SEA,2,False)
        ivy((2.535,-.149,3.411),2.78,.723,4)
        lantern(-.073,0,2.516)
        cask(2.177,-.504,0)
        crates(-2.444,-.563,.021,.855,.684,.571,.109)
        parcel_shelf(-2.381,0,0)
        parcel(-2.431,-.669,.736,.541,.438,.351,-.089)
        hollyhocks(.763,-.454,.008,1.105,BLUEBELL)
        flecks(1.56,0,.856,3)
    with place((4.2,0,0),rot=pi*.5):
        window(1.516,0,1.267,1.356,1.683,'shutters',SEA,2,display='reading')
        window(-1.43,0,1.248,1.57,1.563,'blind',SEA,1,False,display='routes')
        window(0,0,4.038,1.063,1.01,'shutters',SEA,2,False)
        lantern(.026,0,2.431,.842)
        ivy((2.943,-.183,3.785),3.028,.994,5)
    with place((0,3.15,0),rot=pi):
        window(-2.437,0,1.344,1.365,1.515,'shutters',SEA,1)
        window(.0,0,1.308,1.104,1.45,'plain',SEA,0,False)
        window(2.491,0,1.279,1.393,1.553,'shutters',SEA,2,False)
        ivy((1.176,-.193,3.43),1.945,.79,4)


def cottage():
    from details import rosette, climbing_rose, woodpile, apple_basket, dovecote
    wall_base(5.6,4.6,3.294,'Plaster_f4d4ad')
    with place(rot=pi*.5):
        roof(5.72,6.72,3.294,3.035,tiles=BLUE)
        gables(5.72,6.72,.56,3.294,3.035,'Plaster_f4d4ad',detail=True)
        gutters(5.72,6.72,3.294,3.035)
        dormer(.376,-2.361,3.744,1.855,5.032,.638,BLUE,'Paint_8e4532',1.828,display='attic')
        for side in [-1,1]:
            with place(rot=0 if side==1 else pi):
                eave(-2.207,2.207,-2.81,2.997,5)
    with place((1.043,.561,4.65)):
        chimney(1.935)
    with place((0,-2.30,0)):
        door(0,0,'Paint_993e2c',1.682,False)
        window(-1.833,0,1.211,1.045,1.369,'plain',SEA,0,True,display='reading')
        window(1.967,0,1.194,1.038,1.39,'blind',SEA,3,True,'Fabric_ba5736',display='preserves')
        with block('Overdoor house mark'):
            turned((0,-.024,3.087),[(0,.228),(.081,.206),(.092,.17)],GRAIN[2],14,FRONT)
            ring((0,-.121,3.087),.184,.023,BRASS,FRONT,16,6)
            for i in range(6):
                a=i*tau/6
                d=V((cos(a),0,sin(a)))
                ball(V((0,-.149,3.087))+d*.073,(.031,.061),GOLD,6,3,d)
        rosette(0,-.032,4.548,.733)
        for side in [-1,1]:
            ivy((side*.963,-.218,4.513),1.157,.84,3)
            brace(1.318*side,-.085,3.267,.879)
        with block('Jettied gable',.016):
            box((0,-.154,3.276),(4.346,.323,.125),CEDAR)
            box((0,-.304,3.319),(4.442,.061,.053),OAK)
            for side in [-1,1]:
                beam((side*.868,-.095,3.388),(side*.868,-.095,4.979),.094,CEDAR)
                beam((side*.973,-.095,3.448),(side*1.789,-.095,4.196),.088,OAK)
        hydrangea(.992,-.518,.004,CREAM,.894)
        apple_basket(1.611,-.47,.014,.974)
        woodpile(-1.734,-.039,0,1.187,4)
        hollyhocks(-2.338,-.406,.006,.817,BLUEBELL)
        if geo.far:
            climbing_rose(-2.547,-.124,.15,2.996,.47)
        else:
            climbing_rose(-2.663,-.121,.15,2.996,.318)
        dovecote(1.216,-.294,3.643)
        flecks(-1.237,0,.872,2)
        flecks(2.318,0,.996,3)
    with place((2.8,0,0),rot=pi*.5):
        window(.395,0,1.217,1.509,1.487,'shutters',SEA,0,display='garden')
        lantern(-1.176,0,2.164,.85)
        climbing_rose(1.754,-.11,.003)
        cask(-1.715,-.397,0,.824)
        flecks(-1.35,0,1.113)
    with place((-2.8,0,0),rot=-pi*.5):
        bay_window(-.321,0,1.167,1.642,1.365,'Fabric_b4563e',display='preserves')
        climbing_rose(1.455,-.128,.06,2.764,.777)
        woodpile(-1.339,-.07,0,1.12,4)
        ivy((-1.738,-.137,3.029),1.792,.891,4)
    with place((0,2.3,0),rot=pi):
        rosette(0,-.027,4.409,.59)
        window(-1.338,0,1.318,1.296,1.381,'shutters','Paint_487163',3,display='folds')
        window(1.268,0,1.361,1.415,1.382,'shutters','Paint_487163',0,False)
        ivy((.184,-.148,3.508),2.116,.731,4)


def court():
    from court import glasshouse, gallery, panel_frame
    from details import climbing_rose, woodpile, rosette
    ochre = 'Plaster_f4e2c2'
    rust = 'Paint_315d63'
    brick_paint = 'Paint_914433'
    ember = colors('Roof','964437 994837 a55042 a1553f 8f453c 934637 a65343 aa5840 b2634a')
    with place((0,1.3,0)):
        wall_base(7,3.4,4.92,ochre)
        roof(8.06,4.46,4.92,1.82,ember)
        gables(8.06,4.46,.53,4.92,1.82,ochre,detail=False)
        gutters(8.06,4.46,4.92,1.82)
        with place(rot=pi):
            eave(-3.38,3.38,-1.704,4.601,7)
        with place((.294,.341,5.919)):
            chimney(1.443)
    with place((-2,-1.7,0)):
        wall_base(3,2.6,3.661,'Plaster_f5d9a8')
    with place((-2,-1.195,0),rot=pi*.5):
        roof(4.63,4.02,3.66,2.572,ember,.205)
        gables(4.63,4.02,.51,3.66,2.572,'Plaster_f5d9a8')
        gutters(4.63,4.02,3.66,2.572,front=True,downpipes=(-1,),near_end=True)
        for s in [-1,1]:
            with place(rot=0 if s==-1 else pi):
                a,b=(-1.68,.639) if s==-1 else (-.639,1.68)
                eave(a,b,-1.51,3.373,3)
    with place((-2,-3,0)):
        door(0,0,rust,1.722,True)
        window(0,0,3.697,1.06,1.273,'shutters',brick_paint,0,display='reading')
        with block('King post truss',.011):
            box((0,-.092,3.42),(3.093,.229,.167),CEDAR)
            box((0,-.108,3.567),(3,.172,.062),OAK)
            for s in [-1,1]:
                beam((s*.799,-.046,4.989),(s*.026,-.046,5.82),.106,CEDAR,.119,Y)
                beam((s*1.34,-.045,3.508),(s*1.34,-.045,4.009),.111,CEDAR,.135,Y)
            box((0,-.094,5.585),(.107,.148,.972),CEDAR)
            ring((0,-.196,5.238),.086,.027,BRASS)
        climbing_rose(-1.401,-.123,.008,3.342,.311)
        hydrangea(-1.154,-.437,.008,BLUEBELL,1.032)
        hydrangea(1.119,-.378,.008,PINK,.817)
        ivy((1.341,-.109,3.691),1.209,.581,4)
    with place((-.499,-1.846,0),rot=pi*.5):
        climbing_rose(-.089,-.083,.018,2.991,.608)
        lantern(.562,0,2.194,.81)
        flecks(.277,-.009,.94)
    with place((1.504,-.40,0)):
        glasshouse(0,0,3.366)
        gallery(0,-.018,3.097,3.773)
        for s in [-1,1]:
            lantern(s*1.725,-.112,2.06,.822)
            window(s*.827,0,3.198,1.169,1.31,'plain',rust,0,False,display='folds' if s<0 else 'attic')
            brace(s*1.471,-.129,4.471,.896)
        with block('Conservatory rails',.013):
            box((0,-.081,4.594),(3.754,.18,.14),CEDAR)
            box((0,-.067,3.792),(.139,.139,1.454),OAK)
            for s in [-1,1]:
                box((s*1.637,-.056,3.846),(.137,.142,1.497),CEDAR)
        hollyhocks(-1.393,-.838,.0,.959,PINK)
        hydrangea(1.355,-.913,.011,CREAM,.812)
    with place((3.5,1.3,0),rot=pi*.5):
        panel_frame(3.34,3.012,4.69)
        window(0,0,3.16,1.413,1.255,'plain',rust,2,True)
        window(0,0,1.112,1.536,1.361,'blind',rust,3,True,'Fabric_d49456',display='preserves')
        rosette(0,-.04,5.338,.402)
        ivy((1.416,-.141,4.961),3.617,.944,4)
        if geo.far:
            climbing_rose(-1.259,-.154,.008,3.161,.589)
        else:
            climbing_rose(-1.401,-.096,.008,3.161,.434)
    with place((-3.5,0,0),rot=-pi*.5):
        with place((-1.37,0,0)):
            panel_frame(2.821,3.079,4.693)
        window(-1.873,0,3.368,.917,1.109,'plain',rust,2,True)
        window(-1.695,0,1.228,1.264,1.513,'shutters',rust,2,False,display='reading')
        window(1.683,0,1.239,1.019,1.396,'blind',rust,1,True,'Fabric_d49456',display='garden')
        lantern(.043,-.111,2.316,.766)
        woodpile(-1.613,-.164,0,1.565,4)
        hollyhocks(2.646,-.43,.0,1.165,PINK)
        ivy((.271,-.096,3.261),2.456,.83,4)
    with place((0,3.0,0),rot=pi):
        panel_frame(6.989,3.021,4.661,3,False)
        for i in range(3):
            x=(i-1)*2.104
            window(x,-.017,3.243,1.162,1.076,'plain',rust,i,False)
            window(x,0,1.22,1.309,1.402,'shutters' if i==1 else 'plain',brick_paint,i+1,i!=1)
        ivy((-2.991,-.188,4.286),2.807,.778,5)
        cask(1.224,-.39,.015,.863)
        cask(1.892,-.437,.01,.978)
