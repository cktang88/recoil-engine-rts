"""Jackal and Warden. Run python tools/motorpool.py from the repository root."""
from math import cos, sin, tau, pi

from bastion import anchor_rim, frame
from models import ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY, RED, STEEL, TEAM, WHITE
from surface import Surface


def wheel(root, index, side, span, z, radius, halfwidth, buggy=False):
    """Outboard coordinates in this block only. S3O pivots always rotate around X."""
    p = root.child('wheel'+str(index), (side*span, radius, z))
    r, w = radius, halfwidth
    with frame(p, (0, 0, 0), (0, side*pi/2, 0)):
        p.loft([(0,0,w*d,f*r,f*r) for d, f in
                [(-1,.69),(-.95,.821),(-.69,.929),(.69,.929),(.95,.821),(1,.69)]],
               BLACK, 28, 1)
        # Opposed staggered tread lugs meet in a chevron at the crown.
        blocks = 21 if buggy else 18
        for i in range(blocks):
            for sign in (-1,1):
                a = tau*i/blocks + sign*.033
                p.box((r*.95*cos(a),r*.95*sin(a),sign*.426*w),(.095*r,r*.19,w*.81),
                      DARK,0,(side*sign*.33,0,a))
                if buggy:
                    p.box((r*.856*cos(a),r*.856*sin(a),sign*.832*w),
                          (r*.147,r*.14,w*.25),BLACK,0,(0,-sign*.55,a))
        # Inner aluminum bead seat and a recessed brake disk.
        for depth,f,h,c in ((.98,.662,.11,DARK),(1.025,.61,.115,GRAY),
                            (1.083,.529,.105,BLACK),(1.12,.397,.093,ARMOR),
                            (1.19,.255,.19,GRAY),(1.29,.155,.085,DARK)):
            p.disc((0,0,depth*w),r*f,h*w,c,'z',18,bevel=0)
        for j in range(8):
            a = j*tau/8
            p.box((r*.373*cos(a),r*.373*sin(a),w*1.144),(.33*r,.125*r,.102*w),
                  ARMOR if buggy else NAVY,0,(0,0,a+.21))
            p.disc((r*.57*cos(a),r*.57*sin(a),1.101*w),.032*r,.13*w,STEEL,'z',6,bevel=0)
        p.disc((0,0,w*1.36),r*.084,w*.093,STEEL if buggy else TEAM,'z',8,bevel=0)


def rim(slide, z, radius, glow):
    # An open lip around the recessed lens. Keep its outer four extrema at all LODs.
    with frame(slide,(0,0,z-.27),(pi/2,0,0)):
        slide.ring((0,0,0),radius,radius*.19,.54,STEEL,24)
        slide.disc((0,-.245,0),radius*.85,.14,BLACK,n=24,bevel=0)
        slide.disc((0,-.147,0),radius*.54,.09,glow,n=20,bevel=0)
    slide.child('muzzle',(0,0,z+.08))
    anchor_rim(slide)


def turntable(m, z, y, r):
    for d,f,h,c in ((-.67,1.08,.73,ARMOR),(-.23,1,.29,STEEL),(.18,.98,.6,BLACK)):
        m.disc((0,y+d,z),r*f,h,c,n=28)
    t = m.child('turret',(0,y,z))
    t.disc((0,.59,0),r,.65,NAVY,n=28)
    for i in range(20):
        a=tau*i/20
        t.box((r*cos(a),.19,r*sin(a)),(.31,.49,.59),GRAY,0,(0,-a,0))
    return t


def wishbone(m, s, f):
    """Suspended front and back axles leave the leading tires exposed."""
    z = 10.2*f
    for y in (3.64,6.1):
        for off in (-1,1):
            m.strut((s*3,y,z+off*2.84),(s*8.29,y+.3,z+off*.7),.405,ARMOR,n=8)
        m.strut((s*5.02,y+.07,z-1.85),(s*5.02,y+.07,z+1.85),.3,GRAY,n=8)
    m.strut((s*3.1,5.5,z),(s*8.82,5,z),.55,DARK,n=12)
    m.ram((s*4.1,9.31,z+.5),(s*7.49,4.22,z),.48)
    # The shock and brake conduit arc around the outer hinge.
    m.tube([(s*4.3,8.63,z-1.3),(s*6.6,8.95,z-.8),(s*7.27,7.5,z-.31),
            (s*7.46,5.12,z+.31)],.18,BLACK,8)


def jackal():
    m=Surface()
    m.loft([(0,6.25,-14.9,3.74,1.5),(0,5.9,-11,4.7,2.74),
            (0,5.74,1,5.37,2.62),(0,5.71,11,4.4,2.25),
            (0,6.37,15.13,3.2,1.41)],DARK,16,.38)
    # A narrow impact spine, smoked canopy, and rollover hoops.
    m.loft([(0,8,-13.7,4.2,2),(0,8.8,-6,5.12,2.32),(0,8.23,2,5.73,2.71),
            (0,7.83,9.8,4.66,1.93),(0,7.02,15.34,3.78,1.01)],TEAM,20,.4)
    m.loft([(0,10.4,-.4,4.39,1.71),(0,10.94,1.91,4.43,1.65),
            (0,9.7,5.21,3.91,1.62),(0,8.95,7.59,3.48,1.21)],BLACK,16,.47)
    m.loft([(0,10.71,1.24,4.5,1.54),(0,10.5,3.03,4.33,1.76),
            (0,9.41,6.53,3.91,1.56),(0,9.27,7.14,3.47,1.19)],GLOW,16,.42)
    m.loft([(0,10.89,-.98,4.23,1.34),(0,11.62,1.27,4.49,1.31),
            (0,12.12,2.87,4.23,.63),(0,12.15,3.35,3.97,.28)],WHITE,16,.34)
    m.loft([(0,10.22,6.53,3.95,.52),(0,10.16,7.82,4.37,.8),
            (0,8.83,12.48,3.87,.96),(0,7.48,15.51,2.78,.52)],WHITE,20,.39)
    with frame(m,(0,10.46,10.12),(.284,0,0)):
        m.vents(0,0,0,4.26,4.26,5)
    m.grille(0,6.29,15.18,5.28,1.91,9)
    m.strut((0,12.48,3.25),(0,10.56,6.96),.23,GRAY,n=8)
    with frame(m,(0,9.64,13.47),(.44,0,0)):
        m.serial(0,0,0,'07',.267)
    m.tube([(-3.66,11.88,3.32),(-3.33,11.99,3.76),
            (3.33,11.99,3.76),(3.66,11.88,3.32)],.18,DARK,8)
    m.tube([(-4.61,6.3,14.32),(-3.11,4.27,15.41),(0,4.04,15.74),
            (3.11,4.27,15.41),(4.61,6.3,14.32)],.32,GRAY)
    for k,s in enumerate((-1,1)):
        for j,f in enumerate((1,-1)):
            wheel(m,1+k+2*j,s,10.1,f*10.2,5,2.6,True)
            wishbone(m,s,f)
        m.tube([(s*4.94,7.86,-5.62),(s*5.14,11.6,-2.57),
                (s*4.28,12.42,1.92),(s*4.04,11.91,3),
                (s*3.61,10.1,6.89),(s*4.72,7.74,8.68)],.37,ARMOR)
        m.tube([(s*4.47,7.32,-7.2),(s*7.24,8.11,-3.5),(s*7.18,6,2.78),
                (s*4.62,5.8,6.39)],.39,STEEL)
        # Ram intake between the wheel openings with a narrow illuminated sill.
        with frame(m,(s*5.83,6.61,-.03),(0,s*pi/2,-s*.21)):
            m.grille(0,0,0,7.46,3.18,7)
            m.box((0,-1.82,.49),(8.39,.65,1.39),TEAM,.17)
            m.box((2.44*s,-1.84,1.21),(1.22,.48,.15),GOLD,.07)
        # Skid shoe below the outriggers, with a pair of exposed pin heads.
        with frame(m,(s*5.51,6.67,10.82),(0,s*pi/2,-.25*s)):
            m.box((0,0,0),(5.84,1.06,1.17),TEAM,.23)
            for k in (-1,1):
                m.disc((k*1.96,0,.64),.29,.22,STEEL,'z',6,bevel=0)
        m.tube([(s*3.32,10.56,7.44),(s*3.74,10.43,9.13),
                (s*3.17,9.29,12.51),(s*2.61,8.28,14.77)],.165,GRAY,8)
        m.box((s*3,7.06,15.41),(1.61,.68,.59),BLACK,.16)
        m.box((s*3,7.1,15.75),(1.2,.31,.16),LIGHT,.05)
        # Canted radiator blades over the rear quarter sit clear of tire travel.
        m.loft([(s*7.79,10.99,-15.48,2.16,.48),(s*8.03,11.21,-13.8,3.59,.86),
                (s*7.42,11.62,-9.31,3.75,1.08),(s*6.72,10.7,-6.48,3.47,.77),
                (s*6.08,9.27,-4.81,2.71,.35)],TEAM,16,.36)
        m.vents(s*8,12.45,-10.48,4.57,4.72,6)
        m.box((s*8.09,11.18,-15.41),(4.07,.38,.31),RED,.09)
        for z in (-13,-7):
            m.strut((s*3.81,8,z),(s*7.86,11,z),.42,GRAY)
        with frame(m,(s*3.05,8.83,-14.32),(.17,0,0)):
            m.disc((0,0,0),1.35,3.24,ARMOR,'z',16)
            m.disc((0,0,-1.61),1.1,.24,BLACK,'z',16)
            m.disc((0,0,-1.75),.71,.12,RED,'z',16,bevel=0)

    t=turntable(m,-4.65,11.57,4.84)
    for s in (-1,1):
        t.loft([(s*3.37,2.95,-5.7,1.48,1.83),(s*3.72,3.7,-3.92,1.82,2.41),
                (s*3.61,3.32,1.29,1.57,2.78),(s*3.34,2.97,4.34,1.19,1.35)],TEAM,20,.52)
        t.pivot(s*5.02,3.71,0,1.92,s)
        with frame(t,(s*3.63,6.23,-2.11),(.05,0,0)):
            t.box((0,0,0),(2.04,.46,4.29),NAVY,.17)
            for i in range(5):
                t.box((0,.35,-1.46+.73*i),(1.63,.23,.39),GRAY,0,(.34,0,0))
        with frame(t,(s*3.57,5.76,2.08),(.57,0,0)):
            t.box((0,0,0),(2.21,.41,.68),WHITE,.08)
        t.tube([(s*3.62,3.25,-4.61),(s*3.75,3.39,-6.36),
                (s*1.44,2.24,-6.58),(s*.84,1.04,-3.94)],.5,BLACK,10)
        t.box((s*3.51,3.52,4.23),(1.61,.92,.56),ARMOR,.16)
        t.box((s*3.51,3.52,4.55),(1.28,.44,.18),GOLD,.12)
    p=t.child('pitch',(0,3.71,0))
    p.disc((0,0,0),2.04,6.17,ARMOR,'x',20)
    p.loft([(0,0,-3,1.51,1.47),(0,0,-1.92,2.04,2.12),
            (0,0,2.83,2.23,2.43),(0,0,5.49,1.9,1.83)],WHITE,20,.54)
    p.vents(0,2.29,1.24,2.14,3.77,4)
    p.disc((0,0,5.11),1.99,1.44,ARMOR,'z',20)
    d=p.child('slide',(0,0,0))
    d.disc((0,0,6.74),1.18,4.62,DARK,'z',20)
    for i in range(5):
        d.disc((0,0,6.06+.48*i),1.58,.26,STEEL if i==0 else ARMOR,'z',16,bevel=0)
    d.disc((0,0,8.56),1.39,.62,GOLD,'z',20)
    rim(d,9.45,1.47,RED)
    return m


def wheelguard(m,s):
    # Separate side sponsons spanning pairs of wheels, gapped around the steps.
    for z in (-13.2,13.2):
        x=s*13.86
        m.loft([(x,13.46,z-12.66,3.31,.57),(x,13.84,z-10.16,4.43,1.42),
                (x,14,z-4.2,4.64,1.52),(x,13.85,z+9.8,4.42,1.39),
                (x,13.44,z+12.65,3.22,.55)],NAVY,16,.28)
        m.loft([(x,14.06,z-12.34,3.22,.36),(x,15.09,z-7.7,4.49,1.33),
                (x,15.23,z+1.42,4.58,1.78),(x,14.56,z+8.1,4.19,1.12),
                (x,13.98,z+12.48,3.37,.34)],TEAM,16,.36)
        with frame(m,(s*18,14.14,z),(0,s*pi/2,0)):
            for i in (-1,0,1):
                m.box((6.42*i,0,0),(6.24,2.69,.85),GRAY if i else ARMOR,.18)
                m.box((6.42*i,.37,.43),(5.36,.53,.16),TEAM if i else GOLD,.04)
                for k in (-1,1):
                    m.disc((6.42*i+2.24*k,-.42,.49),.23,.28,STEEL,'z',6,bevel=0)
        m.tube([(s*17.4,15.91,z-6.06),(s*17.63,16.92,z-5.78),
                (s*17.63,17.13,z+3.98),(s*17.41,16.1,z+4.77)],.2,STEEL,8)
    with frame(m,(s*14.42,16.81,11.5),(.035,0,0)):
        m.hatch(0,0,0,5.04,7.71,WHITE)
    with frame(m,(s*14.19,16.51,-14.2)):
        m.vents(0,.19,0,5.49,9.38,10)
    with frame(m,(s*13.62,15.55,21.4),(.31,0,0)):
        for j in (-1,1):
            m.box((0,0,j*.93),(6.71,.32,1.01),WHITE,.04,(0,-.13*s,0))
    m.box((s*14.32,13.41,25.48),(6.44,1.85,1.38),ARMOR,.21)
    m.box((s*14.32,13.41,26.14),(5.47,1.12,.35),BLACK,.2)
    m.box((s*13.77,13.54,26.39),(3.6,.55,.21),LIGHT,.09)
    m.box((s*16.15,13.54,26.41),(.84,.63,.21),GOLD,.06)
    m.box((s*14.3,13.48,-25.68),(4.48,.48,.38),RED,.08)


def scanner(t,s):
    # Each ear has a face of inset planar sensor tiles and a finned back.
    with frame(t,(s*10.8,8.7,-8.17),(-.32,s*.53,0)):
        t.box((0,0,-.78),(10.72,10.21,3.73),DARK,.23)
        t.loft([(0,0,-3.02,4.32,3.38),(0,.12,-2.56,5.44,4.49),
                (0,.25,.51,5.89,5.45),(0,.27,1.19,5.69,5.24)],WHITE,20,.32)
        t.box((0,.24,1.22),(10.28,9.61,.57),BLACK,.19)
        for j in range(-3,4):
            for i in range(-2,3):
                wide=.75 if abs(j)==3 and abs(i)==2 else 1
                t.box((i*1.79,.23+j*1.19,1.55),(1.61*wide,1.05,.19),
                      NAVY if (j+i)%3 else ARMOR,0)
        t.box((0,-4.71,1.28),(4.53,.32,.21),GLOW,.03)
        t.box((0,5.59,-.12),(5.28,.47,2.01),TEAM,.15)
        with frame(t,(0,0,-3.07),(0,pi,0)):
            t.grille(0,0,0,8.28,6.53,8)
    t.strut((s*6.34,1.16,-3.42),(s*10.84,8.58,-9.68),1.42,ARMOR)
    t.ram((s*9.33,2.83,-7.21),(s*12.58,9.86,-11.16),.78)
    t.tube([(s*4.5,1.64,-6.58),(s*6.9,2.74,-10.99),(s*10.1,6.92,-12.47),
            (s*10.71,9.42,-9.38)],.62,BLACK,8)


def warden():
    m=Surface()
    m.loft([(0,10.16,-27.92,8.4,5.93),(0,10.21,-23.21,11.38,6.66),
            (0,10.66,11.42,11.62,6.43),(0,10.69,22.13,10.68,6.06),
            (0,11.01,27.67,8.41,2.65)],ARMOR,20,.4)
    m.loft([(0,14.82,-27.42,8.07,2.51),(0,15.31,-23.45,11.84,3.27),
            (0,15.49,2.43,12.48,3.54),(0,15.38,10.48,12.13,3.35),
            (0,14.8,19.45,11.34,2.47),(0,12.6,27.57,8.57,.99)],TEAM,20,.24)
    # Low forward vision band under the overlapping top plate.
    m.loft([(0,17.92,5.72,8.76,.88),(0,17.4,12.94,9.27,2.22),
            (0,16.14,19.81,8.13,2.44),(0,15.49,22.46,6.91,1.13)],DARK,20,.32)
    with frame(m,(0,16.48,21.65),(-.56,0,0)):
        m.box((0,0,0),(15.31,2.49,1.88),BLACK,.18)
        for i in range(-2,3):
            m.box((i*2.82,0,.98),(2.51,1.51,.32),GLOW,.15)
        m.box((0,1.2,.62),(15.63,.36,1.65),GRAY,.11)
        for i in (-1.5,-.5,.5,1.5):
            m.box((i*2.82,0,1.21),(.2,1.86,.23),STEEL,.04)
    m.loft([(0,19.14,5.63,7.51,.39),(0,19.41,8.67,9.76,.89),
            (0,19.14,15.42,9.51,1.19),(0,17.83,20.11,8.03,.49)],WHITE,20,.34)
    m.hatch(-4.24,20.18,12.54,6.67,7.54,GRAY)
    m.serial(4.71,20.33,12.39,'41',.65)
    m.grille(0,11.18,27.66,12.21,3.46,16)
    with frame(m,(0,14.87,25.26),(.52,0,0)):
        m.box((0,0,0),(14.14,.6,2.43),GRAY,.11)
        for s in (-1,1):
            m.box((s*5.6,.35,0),(1.41,.22,1.63),ARMOR,.08)
        m.box((0,.35,0),(7,.19,.3),WHITE,.05)
    m.box((0,8.97,27.41),(20.85,1.22,2.91),NAVY,.21)
    with frame(m,(0,18.41,-21.87),(-.076,0,0)):
        m.vents(0,0,0,16,8.86,9)
    with frame(m,(0,11.27,-27.77),(0,pi,0)):
        m.box((0,0,0),(13,10,1.27),GRAY,.11)
        m.grille(0,2.18,.62,9.84,3.7,13)
        for x in (-4,4):
            m.disc((x,-2.36,1.42),1.85,2.06,ARMOR,'z',16)
            m.disc((x,-2.36,2.44),1.49,.21,BLACK,'z',16)
    for k,s in enumerate((-1,1)):
        for i,z in enumerate((19.8,6.6,-6.6,-19.8)):
            wheel(m,2*i+k+1,s,14.65,z,6.1,2.81)
            m.strut((s*8.26,7.85,z-1.86),(s*14.65,6.1,z),1.45,GRAY,n=10)
        wheelguard(m,s)
        m.tube([(s*6.69,9.43,28.47),(s*7.09,8.13,29.11),
                (s*8.89,8.13,29.11),(s*9.41,9.4,28.1)],.44,GOLD,8)

    t=turntable(m,-5.2,18.99,9.75)
    t.box((0,1.47,-3.75),(18.32,2.15,14.35),ARMOR,.2)
    for s in (-1,1):
        scanner(t,s)
        t.loft([(s*5.73,4.33,-7.77,2.49,2.37),(s*6.94,5.04,-4.63,3.71,4.46),
                (s*7.53,5.29,1.23,3.63,5.07),(s*6.86,4.97,7.54,2.89,3.87),
                (s*6.39,4.22,10.22,1.92,2.44)],TEAM,20,.34)
        t.pivot(s*10.56,5.67,1.34,3.68,s)
        with frame(t,(s*6.97,9.25,6.67),(.35,0,0)):
            t.box((0,0,0),(3.73,.32,.57),WHITE,.07)
            t.box((0,.01,1.16),(3.38,.32,.57),WHITE,.07)
        with frame(t,(s*7.54,10.05,2.36),(.11,0,0)):
            t.vents(0,.16,0,4.76,5.92,6)
        t.box((s*6.39,4.54,10.12),(3.49,3.28,1.49),ARMOR,.28)
        t.disc((s*6.39,4.54,10.94),1.28,.53,BLACK,'z',16)
        t.disc((s*6.39,4.54,11.22),.98,.25,GLOW,'z',16)
    p=t.child('pitch',(0,5.67,1.34))
    p.disc((0,0,0),3.22,10.14,GRAY,'x',20)
    p.loft([(0,0,-2.41,2.46,2.16),(0,0,-1.13,3.68,3.92),
            (0,0,4.44,3.53,3.61),(0,0,9.51,2.91,2.91)],WHITE,20,.43)
    p.vents(0,3.61,2.98,4.45,4.33,6)
    p.disc((0,0,9.63),2.79,1.64,ARMOR,'z',24)
    d=p.child('slide',(0,0,0))
    d.disc((0,0,16.45),1.14,16.16,DARK,'z',20)
    d.disc((0,0,11.62),2.03,3.88,STEEL,'z',20)
    for j in range(8):
        a=tau*j/8
        with frame(d,(0,0,0),(0,0,a)):
            d.box((1.38,0,16.74),(.72,.72,9.03),GRAY,.12)
    for z in (13.47,17.36,20.89):
        d.disc((0,0,z),1.88,.87,ARMOR,'z',20)
    d.disc((0,0,23.25),1.45,2.37,GRAY,'z',20)
    d.disc((0,0,22.59),1.59,.58,GOLD,'z',20)
    rim(d,24.94,1.56,BLACK)
    return m


if __name__=='__main__':
    jackal().save('jackal')
    warden().save('warden')
