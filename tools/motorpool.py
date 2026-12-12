"""Jackal and Warden. Run python tools/motorpool.py from the repository root."""
from math import cos, sin, tau, pi

from bastion import anchor_rim, frame
from models import ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY, RED, STEEL, TEAM, WHITE
from surface import Surface
from needle import shell


def wheel(root, index, side, span, z, radius, halfwidth, buggy=False):
    """Outboard coordinates in this block only. S3O pivots always rotate around X."""
    p = root.child('wheel'+str(index), (side*span, radius, z))
    r, w = radius, halfwidth
    with frame(p, (0, 0, 0), (0, side*pi/2, 0)):
        if not buggy:
            truck_tire(p,r,w)
            return
        p.loft([(0,0,w*d,f*r,f*r) for d, f in
                [(-1,.69),(-.95,.821),(-.69,.929),(.69,.929),(.95,.821),(1,.69)]],
               BLACK, 28, 1)
        # Opposed staggered tread lugs meet in a chevron at the crown.
        blocks = 21
        for i in range(blocks):
            for sign in (-1,1):
                a = tau*i/blocks + sign*.033
                p.box((r*.95*cos(a),r*.95*sin(a),sign*.426*w),(.095*r,r*.19,w*.81),
                      DARK,0,(side*sign*.33,0,a))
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
                  ARMOR,0,(0,0,a+.21))
            p.disc((r*.57*cos(a),r*.57*sin(a),1.101*w),.032*r,.13*w,STEEL,'z',6,bevel=0)
        p.disc((0,0,w*1.36),r*.084,w*.093,STEEL,'z',8,bevel=0)


def truck_tire(p,r,w):
    """Pressed hub and deep axle cup. The service chassis uses highway tires."""
    p.loft([(0,0,w*d,f*r,f*r) for d,f in
            [(-1,.65),(-.97,.8),(-.81,.91),(-.73,.967),
             (.73,.967),(.81,.91),(.97,.8),(1,.65)]],BLACK,32,1)
    for i in range(32):
        a=i*tau/32
        p.box((r*.977*cos(a),r*.977*sin(a),0),(.043*r,.157*r,1.47*w),
              DARK,0,(0,0,a))
    for z,rad,h,c in [(.98,.65,.16,DARK),(1.04,.58,.18,GRAY),
                      (1.14,.47,.12,ARMOR),(1.21,.35,.13,NAVY),
                      (1.29,.2,.1,GRAY)]:
        p.disc((0,0,w*z),r*rad,w*h,c,'z',24,bevel=0)
    for j in range(10):
        a=j*tau/10
        p.disc((r*.412*cos(a),r*.412*sin(a),1.217*w),.041*r,.102*w,BLACK,'z',8,bevel=0)
    for j in range(6):
        a=j*tau/6
        p.disc((r*.27*cos(a),r*.27*sin(a),1.286*w),.028*r,.082*w,STEEL,'z',6,bevel=0)


def rim(slide, z, radius, glow):
    # An open lip around the recessed lens. Keep its outer four extrema at all LODs.
    with frame(slide,(0,0,z-.27),(pi/2,0,0)):
        slide.ring((0,0,0),radius,radius*.19,.54,STEEL,24,brace=True)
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


def saddle(m,s):
    """Suspended tank on the long axis. Each mounting strap ends at a frame rail."""
    with frame(m,(s*7.89,8.04,.07)):
        m.loft([(0,0,z,r,r) for z,r in [(-4.76,.85),(-4.51,1.81),(-3.83,2.33),
                (-3.18,2.46),(3.18,2.46),(3.83,2.33),(4.51,1.81),(4.76,.85)]],
               TEAM,28,1)
        for k in (-1,1):
            for z,h,r,c in [(2.76,.87,2.52,BLACK),(2.76,.55,2.58,GRAY),
                             (4.76,.24,1.05,ARMOR),(4.97,.24,.71,GOLD)]:
                m.disc((0,0,k*z),r,h,c,'z',24,bevel=0)
            m.strut((-s*2.14,-.41,k*2.76),(-s*4.62,-2.64,k*2.76),.52,DARK,n=8)
        m.tube([(0,0,-4.97),(0,0,-5.57),(-s*2.74,0,-5.82),
                (-s*4.79,2.11,-5.09)],.29,BLACK,10)
        # A ceramic saddle cap follows the tank crown between the straps.
        # Leave both blue shoulders and the filling boss exposed.
        shell(m,[(0,1.72,-2.34,1.78,.5,.34),(0,2.11,-2.01,2.31,.78,.45),
                 (0,2.11,2.01,2.31,.78,.45),(0,1.72,2.34,1.78,.5,.34)],NAVY)
        shell(m,[(0,2.33,-2.01,1.64,.52,.27),(0,2.44,-1.72,2.14,.74,.37),
                 (0,2.44,1.72,2.14,.74,.37),(0,2.33,2.01,1.64,.52,.27)],WHITE)
        m.box((0,3.18,-.29),(2.84,.18,1.39),ARMOR,.12)
        for a in (-1,1):
            m.box((a*.65,3.31,-.29),(.81,.14,.62),GOLD,0)
            m.box((s*2.48,.03,2.77*a),(.47,1.45,1.11),ARMOR,.17)
            m.disc((s*2.77,.11,2.77*a),.31,.12,STEEL,'x',8,bevel=0)
    m.tube([(s*4.32,5.69,5.15),(s*9.72,5.04,3.85),(s*10.48,4.91,2.19),
            (s*10.48,4.91,-2.19),(s*9.72,5.04,-3.85),(s*4.32,5.69,-5.15)],
           .42,ARMOR,10)


def heat_lance(t):
    """Single-sided bearing, looping hose and a bell with separate ceramic petals."""
    # The pitch joint turns inside the fork. The return hose stays on the yoke.
    t.disc((0,1,0),3.68,1.11,ARMOR,n=24)
    t.strut((-2.13,.45,0),(-4.03,4.54,.33),1.48,NAVY,end=1.21,n=12)
    for x,r,w,c in [(-4.1,2.34,2.52,TEAM),(-5.45,1.97,.53,DARK),
                    (-5.82,1.64,.33,GRAY),(-6.03,1.06,.24,ARMOR)]:
        t.disc((x,4.78,0),r,w,c,'x',20)
    t.tube([(1.44,.67,-1.18),(3.53,1.28,-2.4),(5.53,2.16,-2.33),
            (6.04,4.66,-.59),(5.41,4.78,0),(2.56,4.78,0)],.75,BLACK,12)
    t.disc((4.32,4.78,0),1.16,1.69,GOLD,'x',10)
    p=t.child('pitch',(0,4.78,0))
    p.disc((0,0,0),1.83,7.81,ARMOR,'x',18)
    # Stationary cowl. Split the shoulders at the access seam behind the slide.
    shell(p,[(0,0,-6.11,2.37,1.82,.73),(0,0,-4.97,3.84,3.37,1.17),
             (0,0,3.81,3.89,3.22,1.24),(0,0,9.37,3.06,2.71,.86)],DARK)
    shell(p,[(0,.48,-6.02,2.56,1.87,.76),(0,1.32,-4.36,4.09,2.36,.97),
             (0,1.38,2.57,4.1,2.29,.95),(0,1.38,5.41,3.92,1.88,.83)],TEAM)
    shell(p,[(0,2.49,-4.89,2.64,.69,.49),(0,3.04,-3.64,3.62,1.09,.64),
             (0,3.09,2.52,3.69,1.01,.61),(0,2.84,4.25,3.37,.83,.52)],WHITE)
    p.box((0,4.07,-.82),(5.6,.28,4.55),ARMOR,.14)
    p.vents(0,4.23,-.86,5.05,4.08,6)
    shell(p,[(0,0,5.66,3.94,3.18,1.31),(0,0,8.89,3.74,3.01,1.1),
             (0,0,11.64,3.06,2.54,.83)],GRAY)
    for k in (-1,1):
        with frame(p,(k*3.92,.65,3.75),(0,k*pi/2,0)):
            p.box((0,0,0),(3.36,2.95,.45),ARMOR,.13)
            p.box((0,0,.28),(2.96,2.53,.16),BLACK,.1)
            for j in range(4):
                p.box((j*.68-.99,0,.44),(.34,2.19,.29),GRAY,0,(0,0,.21))
    with frame(p,(0,3.09,7.94),(.094,0,0)):
        p.box((0,0,0),(4.64,.34,3.47),TEAM,.14)
        for z in (-.49,.54):
            p.box((0,.21,z),(3.81,.12,.57),WHITE,.04)
    p.disc((0,0,11.57),2.84,1.36,ARMOR,'z',24)
    p.disc((0,0,12.23),2.52,.49,STEEL,'z',24)

    # Long, flared thermal head. The incandescent core is visible through
    # deep longitudinal apertures between the individual ceramic vanes.
    d=p.child('slide',(0,0,0))
    for z,r,h,c,end in [(12.64,1.96,4.34,DARK,1),(13.87,2.18,1,STEEL,1),
                        (14.96,2.03,1.32,GOLD,1),(17.24,2.06,4.61,DARK,1),
                        (20.21,2.08,4.78,RED,1.42),(22.92,3.01,1.68,BLACK,1.1)]:
        d.disc((0,0,z),r,h,c,'z',24,taper=end)
    for j in range(8):
        with frame(d,(0,0,0),(0,0,tau*j/8)):
            d.loft([(1.77,0,14.81,.33,.48),(2.19,0,15.38,.53,.71),
                    (2.41,0,18.95,.47,.78),(3.14,0,22.34,.65,.96),
                    (3.41,0,23.8,.36,.96)],ARMOR,12,.38)
            if j%2==0:
                d.loft([(2.6,0,15.63,.15,.5),(2.77,0,18.76,.25,.59),
                        (3.46,0,21.87,.21,.71)],WHITE,12,.41)
    d.disc((0,0,23.72),3.83,1.11,ARMOR,'z',28)
    d.disc((0,0,24.47),3.58,.62,DARK,'z',28)
    rim(d,25.19,3.48,RED)


def back_arch(m,s):
    # Short arches brace the rear deck and leave the knobby tread exposed.
    with frame(m,(s*8.78,10.51,-10.23)):
        m.strut((-s*4.93,-2.18,-2.36),(-s*1.87,.41,-2.36),.5,ARMOR)
        m.strut((-s*4.93,-2.18,2.36),(-s*1.87,.41,2.36),.5,ARMOR)
        shell(m,[(0,-.29,-4.61,2.09,.41,.32),(0,.72,-2.47,2.73,.79,.54),
                 (0,.78,2.69,2.81,.72,.45),(0,.05,4.17,2.37,.47,.31)],ARMOR)
        shell(m,[(0,.45,-4.14,2.02,.41,.27),(0,1.33,-2.39,2.67,.67,.36),
                 (0,1.36,2.62,2.77,.66,.39),(0,.76,3.77,2.14,.43,.28)],TEAM)
        m.hatch(0,2.07,.02,3.74,4.13,GRAY)
        m.box((0,-.13,-4.59),(2.58,.38,.17),RED,.05)


def jackal():
    m=Surface()
    # The central driverless pod runs *inside* a double hoop frame.
    m.loft([(0,6.03,-14.31,3.76,1.51),(0,5.98,-11,4.14,2.8),
            (0,5.38,-.3,4.66,2.36),(0,5.05,9.34,3.84,1.69),
            (0,5.61,15.17,2.55,1.08)],DARK,16,.39)
    m.loft([(0,7.84,-11,3.97,1.51),(0,8.26,-6.62,4.62,2.36),
            (0,7.82,-2.61,4.21,2.08),(0,7.22,4.39,3.37,1.74),
            (0,6.98,11.03,2.23,1.12)],ARMOR,20,.44)
    m.loft([(0,8.53,7.49,3.82,.89),(0,8.77,9.01,4.68,1.41),
            (0,8.61,10.45,4.56,1.48),(0,7.63,15.94,2.83,1.24),
            (0,6.78,16.51,2.32,.72)],TEAM,20,.32)
    m.loft([(0,7.57,13.81,3.24,.94),(0,7.02,16.21,3.22,1.27),
            (0,7.02,16.73,2.84,1.14)],BLACK,16,.33)
    # Restrained nose plate over a single driving lamp.
    with frame(m,(0,9.63,12.03),(.3,0,0)):
        m.loft([(0,.05,-1.79,2.44,.21),(0,.15,-1.53,3.44,.42),
                (0,.16,1.51,2.83,.34),(0,.11,2.45,1.69,.18)],WHITE,16,.32)
        m.serial(0,.56,.03,'07',.334)
    m.box((0,7.3,16.75),(4.66,.36,.23),LIGHT,.08)
    m.tube([(-3.44,5.72,13.36),(-3.11,4.39,16.82),(-2.82,4.28,17.41),
            (2.82,4.28,17.41),(3.11,4.39,16.82),(3.44,5.72,13.36)],.43,ARMOR)
    m.box((0,5.05,15.48),(5.64,.53,3.36),GRAY,.16,(-.21,0,0))

    # The front crossmember and the crossed roll braces replace a windshield.
    m.strut((-4.04,12.05,-3.21),(4.04,12.05,-3.21),.54,ARMOR)
    m.strut((-4.48,10.05,8.84),(4.48,10.05,8.84),.53,ARMOR)
    m.disc((0,10.15,-5.81),4.09,2.93,DARK,n=24)
    m.box((0,7.76,-12.03),(8.3,3.56,5.12),GRAY,.25)
    m.vents(0,9.58,-12.01,7.72,4.49,8)
    for k,s in enumerate((-1,1)):
        for j,f in enumerate((1,-1)):
            wheel(m,1+k+2*j,s,10.1,f*10.2,5,2.6,True)
            wishbone(m,s,f)
        saddle(m,s)
        back_arch(m,s)
        m.tube([(s*3.19,7.46,-14.13),(s*4.42,11.76,-5.82),
                (s*4.42,12.05,-3.21),(s*4.48,10.05,8.84),
                (s*3.78,9.38,11.44),(s*3.14,6.71,15.49)],.53,GRAY,10)
        m.strut((s*4.42,12.05,-3.21),(-s*4.38,10.05,8.84),.32,ARMOR,n=10)
        m.strut((s*4.42,12.05,-3.21),(s*4.6,5.08,4.83),.46,ARMOR,n=10)
        m.strut((s*4.4,10.05,8.84),(s*4.6,5.08,4.83),.46,ARMOR,n=10)
        m.strut((s*4.4,11.64,-6.1),(s*4.61,5,-4.52),.51,NAVY,n=10)
        # Angled heat outlets lean past the rear frame without covering the tires.
        with frame(m,(s*3.27,8.46,-12.74),(.55,0,-s*.07)):
            m.disc((0,0,0),1.13,6.66,ARMOR,'z',20)
            m.disc((0,0,-2.56),1.34,1.85,GRAY,'z',20)
            m.disc((0,0,-3.53),1.12,.21,BLACK,'z',20)
            with frame(m,(0,0,-3.52),(pi/2,0,0)):
                m.ring((0,0,0),1.38,.24,.58,ARMOR,n=20)
        m.box((s*3.12,6.59,-14.71),(1.63,.54,.39),RED,.09)
    heat_lance(turntable(m,-5.81,12.17,3.98))
    return m


def crew_car(m):
    """Single cab projects ahead of the front axle. Engine occupies the other bay."""
    # Forward structure, fuel cell step and wraparound visor.
    with frame(m,(8.61,0,0)):
        m.loft([(0,15.23,10.3,5.78,3.41),(0,16.33,12.25,7.21,4.23),
                (0,16.43,22.16,7.57,4.44),(0,15.51,27.67,7.09,3.46),
                (0,14.69,30.19,6.51,2.12)],TEAM,24,.25)
        m.loft([(0,19.46,15.9,7.12,2.14),(0,19.57,17.22,7.42,2.53),
                (0,19.33,24.36,7.49,2.21),(0,18.33,28.41,7.14,1.57),
                (0,17.67,30.08,6.74,.53)],BLACK,20,.25)
        m.loft([(0,19.48,17.21,7.22,1.98),(0,19.57,18.24,7.62,2.09),
                (0,19.43,24.09,7.67,1.92),(0,18.64,28.62,7.26,1.49),
                (0,17.66,30.26,6.47,.41)],GLOW,20,.32)
        m.loft([(0,21.19,10.58,5.95,.62),(0,21.53,12.73,7.68,1.22),
                (0,21.65,23.37,7.79,1.08),(0,21.11,26.79,7.74,.78),
                (0,20.42,28.37,7.42,.32)],WHITE,24,.23)
        with frame(m,(0,19.11,28.97),(-.87,0,0)):
            m.box((0,0,0),(13.4,4.34,.59),BLACK,.16)
            for s in (-1,1):
                m.box((s*3.23,0,.33),(5.99,3.42,.16),GLOW,.12)
                m.box((s*6.61,0,.31),(.46,4.61,.57),GRAY,.08)
        # Separate access panel, porthole and raised door seal on both sides.
        for s in (-1,1):
            with frame(m,(s*7.48,16.44,19.46),(0,s*pi/2,0)):
                m.box((0,0,0),(9.43,6.79,.37),DARK,.1)
                m.box((0,0,.18),(9.03,6.31,.54),TEAM,.1)
                m.box((0,-1.58,.51),(7.42,2.11,.19),ARMOR,.14)
                m.box((0,-1.61,.63),(6.77,1.49,.15),GRAY,.13)
                m.box((0,-1.57,.75),(4.21,.51,.16),TEAM,.03)
                m.box((s*2.92,.47,.55),(1.77,.42,.37),ARMOR,.08)
                m.box((0,2.78,.45),(8.67,3.6,.37),BLACK,.18)
                m.box((0,2.78,.63),(7.59,2.84,.17),GLOW,.12)
                m.tube([(s*5.56,-1.18,0),(s*5.56,-.95,.89),
                        (s*5.56,2.48,.89),(s*5.56,2.74,0)],.22,ARMOR,8)
        # Short armored brow over the headlamps.
        m.loft([(0,15.86,26.39,7.16,1.34),(0,15.46,29.89,7.21,1.59),
                (0,15.16,31.44,6.42,.98)],TEAM,16,.25)
        m.box((0,15.24,31.42),(10.88,1.38,.37),BLACK,.18)
        for j in range(-5,6):
            m.box((.91*j,15.24,31.64),(.52,1.07,.23),GRAY,0,(0,0,-.23))
        m.disc((0,22.7,17.61),3.62,.37,DARK,n=28)
        m.disc((0,22.96,17.61),3.38,.43,GRAY,n=28)
        m.tube([(-1.1,23,17.61),(-.95,23.52,17.61),
                (.95,23.52,17.61),(1.1,23,17.61)],.18,ARMOR,8)
        for i in range(10):
            a=i*tau/10
            m.disc((2.94*cos(a),23.18,17.61+2.94*sin(a)),.18,.16,ARMOR,n=8,bevel=0)
        for k in (-1,1):
            m.box((k*5.96,22.74,18.33),(1.33,.14,11.11),TEAM,.1)
            m.box((k*5.96,22.88,23.03),(1.33,.14,1.61),NAVY,.1)
            m.box((k*5.96,22.99,23.03),(.89,.12,1.08),GOLD,.06)
        with frame(m,(0,22.51,23.86),(.145,0,0)):
            m.serial(0,.03,.14,'41',.58)
    # The much lower engine enclosure on the other side integrates a radiator.
    with frame(m,(-7.71,0,0)):
        m.loft([(0,14.23,9.66,6.31,2.69),(0,14.57,11.16,7.88,3.54),
                (0,14.71,22.65,8.27,3.46),(0,14.51,28.21,7.68,2.86),
                (0,14.04,29.56,7.11,2.12)],NAVY,20,.26)
        m.loft([(0,18,10.1,6.16,.68),(0,18.18,12.31,8.31,1.13),
                (0,18.19,23.82,8.4,1.02),(0,17.16,29.17,7.75,.57)],
               WHITE,20,.28)
        m.box((0,19.18,18.74),(13.6,.49,11.31),ARMOR,.12)
        m.vents(0,19.41,18.74,12.71,10.62,12)
        for i in (-1,1):
            m.box((i*7.14,19.31,18.74),(.57,.45,11.81),TEAM,.08)
            m.box((i*3.33,19.76,18.74),(.25,.15,10.62),DARK,0)
        with frame(m,(0,18.71,26.91),(.22,0,0)):
            m.box((0,.11,0),(13.49,.39,2.78),TEAM,.09)
            m.box((0,.32,0),(9.53,.12,.69),WHITE,.07)
        m.grille(0,14.65,29.79,13.18,4.26,14)
        # Trimmed upright exhaust behind the engine.
        m.tube([(-6.23,13.42,11.51),(-7.11,14.01,10.26),(-7.11,18.57,9.48),
                (-7.11,21.67,9.48)],1.06,ARMOR,14)
        m.disc((-7.11,19.38,9.48),1.41,4.65,GRAY,n=18)
        m.disc((-7.11,22.56,9.48),1.07,2.56,DARK,n=18)
        m.disc((-7.11,23.86,9.48),.94,.13,BLACK,n=16)
    m.box((0,10.11,29.81),(34.04,3.49,3.91),ARMOR,.2)
    m.box((0,11.91,29.81),(32.81,.52,3.79),GRAY,.14)
    for s in (-1,1):
        m.box((s*12.53,10.31,31.81),(6.46,1.97,.74),BLACK,.14)
        m.box((s*11.88,10.4,32.29),(4.06,1.09,.35),LIGHT,.16)
        m.box((s*14.92,10.4,32.29),(.84,1.09,.35),GOLD,.16)
        m.strut((s*7.21,7.32,22.3),(s*7.21,10.21,30.33),1.21,DARK)
        m.tube([(s*4.72,9.7,31.76),(s*4.72,8.04,32.91),
                (s*6.76,8.04,32.91),(s*6.76,9.7,31.76)],.38,GOLD,8)


def scan_panel(t):
    """Tall, swept-back array on a folding truss behind the elevation pivot."""
    # The two truss legs land inside the rotating deck. No parts attach to the cab.
    for s in (-1,1):
        t.strut((s*5.66,1.64,-6.33),(s*4.1,15.4,-10.71),1.12,ARMOR,n=12)
        t.strut((s*6.73,1.64,-2.13),(s*4.22,14.3,-10.49),.82,GRAY,n=12)
        t.tube([(s*5.5,1.17,-6.11),(s*4.21,3.9,-10.37),
                (s*4.03,8.34,-11.92),(s*4.09,14.18,-10.34)],.44,BLACK,10)
    with frame(t,(0,17.33,-8.24),(-.43,0,0)):
        # Tall whip at one end and an off-axis optical receiver break the
        # rectangular silhouette of the main search panel from long distance.
        t.disc((-15.46,4.56,.07),.81,3.51,DARK,n=14)
        t.disc((-15.46,5.92,.07),.65,1.84,GRAY,n=14)
        t.strut((-15.46,6.26,.07),(-15.46,11.25,.07),.23,ARMOR,.52,n=10,brace=True)
        for s in (-1,1):
            t.strut((s*12.94,4.1,1.71),(s*1.29,1.42,6.86),.26,GRAY,n=8)
            t.strut((s*12.94,-4.1,1.71),(s*1.29,1.14,6.86),.26,GRAY,n=8)
        t.loft([(0,1.21,5.7,.71,.67),(0,1.21,6.76,1.88,1.58),
                (0,1.21,8.6,1.31,1.14)],ARMOR,16,.56)
        t.disc((0,1.21,8.64),1.21,.42,GRAY,'z',16)
        t.disc((0,1.21,8.91),.84,.31,BLACK,'z',16)
        t.disc((0,1.21,9.13),.63,.21,GLOW,'z',16)
        # The beveled silhouette and inlaid matrix remain visible from above.
        t.loft([(0,0,-3.44,11.81,4.84),(0,0,-2.75,15.65,6.21),
                (0,0,-.84,17.21,6.58),(0,0,1.34,17.14,6.47),
                (0,0,1.57,16.87,6.31)],TEAM,32,.39)
        t.loft([(0,0,1.34,16.5,5.82),(0,0,1.96,16.05,5.67)],BLACK,32,.39)
        for x in range(-5,6):
            for y in range(-2,3):
                if abs(x)==5 and abs(y)==2:
                    continue
                t.box((2.74*x,2.07*y,2),(2.54,1.88,.18),NAVY,0)
        for s in (-1,1):
            t.box((s*16.88,0,-.39),(1.18,6.28,4.54),WHITE,.18)
            t.box((s*16.88,0,1.96),(1.24,3.74,.29),ARMOR,.14)
            t.box((s*16.88,0,2.13),(.68,2.92,.18),GOLD,.09)
            # Backbone radiator on the rear of the panel.
            t.box((s*6.23,0,-3.28),(11.84,8.62,.97),ARMOR,.16)
            for i in range(12):
                t.box((s*(i*.87+1.49),0,-3.87),(.37,7.65,.67),DARK,0)
        t.disc((0,-3.67,-3.33),1.36,16.21,ARMOR,'x',18)
        t.disc((0,-3.67,-3.33),1.53,6.74,GRAY,'x',18)


def flak_station(t):
    """Offset circular cassette balances a long armored flak projector."""
    t.box((0,1.49,-1.4),(18.23,2.74,15.67),ARMOR,.26)
    for s in (-1,1):
        shell(t,[(s*5.43,3.07,-5.71,1.59,1.83,.51),
                 (s*5.43,4.1,-3.18,1.98,2.79,.72),
                 (s*5.43,7.82,3.66,2.21,6.47,1.17),
                 (s*5.43,9.32,7.03,1.94,5.07,1.09),
                 (s*5.43,11.37,9.56,1.11,2.73,.72)],NAVY)
        t.ram((s*7.44,1.71,-4.39),(s*6.13,11.83,6.27),1.19)
        with frame(t,(s*7.55,5.73,2.19),(0,s*pi/2,0)):
            t.box((0,0,0),(6.82,5.12,.72),TEAM,.23)
            t.grille(0,0,.38,5.91,4.29,6)

    # Drive side. The layered rim surrounds a dark recessed center and
    # ends in a flush cap, matching the wheels below.
    with frame(t,(10.26,12.29,6.03),(0,pi/2,0)):
        for z,r,h,c in [(-.3,5.64,6.54,ARMOR),(-.47,5.85,4.52,TEAM),
                        (1.94,5.91,.57,DARK),(2.46,5.87,.69,WHITE),
                        (3.05,5.27,.83,NAVY),(3.52,4.73,.34,GRAY),
                        (3.78,3.87,.42,DARK),(4.08,1.89,.65,ARMOR)]:
            t.disc((0,0,z),r,h,c,'z',32)
        for i in range(8):
            a=tau*i/8
            t.box((2.63*cos(a),2.63*sin(a),4.07),(2.4,.59,.54),ARMOR,0,(0,0,a))
            t.disc((4.33*cos(a),4.33*sin(a),3.77),.21,.23,DARK,'z',8,bevel=0)
        t.disc((0,0,4.43),1.15,.23,TEAM,'z',12)
        t.disc((0,0,4.57),.71,.17,GRAY,'z',8)
    t.pivot(-8.1,12.29,6.03,3.92,-1)
    scan_panel(t)
    p=t.child('pitch',(0,12.29,6.03))
    p.disc((0,0,0),3.29,12.88,DARK,'x',24)
    # Ceramic shoulder armor with a dark separation line and inset cooling
    # panels. The collar at the nose stays attached during recoil.
    shell(p,[(0,0,-6.17,3.62,2.88,.71),(0,0,-4.53,4.71,4.21,1.03),
             (0,0,7.98,4.79,4.22,1.33),(0,0,16.81,3.73,3.07,.97)],DARK)
    shell(p,[(0,.71,-5.78,3.83,2.19,.94),(0,.82,-3.51,4.91,3.79,1.23),
             (0,.87,7.51,5.03,3.93,1.11),(0,1.36,13.52,4.53,2.97,1.29)],TEAM)
    shell(p,[(0,3.28,-4.69,3.58,.75,.41),(0,4.01,-3.47,4.42,1.22,.87),
             (0,4.17,6.44,4.51,1.31,.84),(0,3.61,11.81,4.16,1.18,.69)],WHITE)
    p.vents(0,5.44,1.41,6.17,7.43,8)
    for s in (-1,1):
        with frame(p,(s*4.74,.85,7.93),(0,s*pi/2,0)):
            p.box((0,0,0),(9.14,4.72,.71),ARMOR,.13)
            p.box((0,0,.37),(8.47,3.82,.35),BLACK,.14)
            for j in range(7):
                p.box((1.07*(j-3),0,.56),(.53,3.61,.51),GRAY,0,(0,0,.21*s))
        p.box((s*3.28,5.33,1.42),(.42,.61,8.42),ARMOR,.11)
    with frame(p,(0,5.13,8.59),(.1,0,0)):
        p.box((0,0,0),(7.17,.62,4.87),TEAM,.11)
        for z in (-.79,.79):
            p.box((0,.36,z),(6.13,.17,.68),WHITE,.04)
    p.disc((0,0,15.83),3.94,3.82,ARMOR,'z',24)
    p.disc((0,0,17.96),3.64,.88,GRAY,'z',24)
    p.disc((0,0,18.66),3.4,.83,BLACK,'z',24)

    d=p.child('slide',(0,0,0))
    for z,r,h,c,end in [(19.35,2.79,5.97,STEEL,1),(21.87,3.05,1.22,NAVY,1),
                        (22.74,2.98,.67,GOLD,1),(24.33,2.91,2.62,ARMOR,.86),
                        (30.02,2.31,10.76,NAVY,.84),(36.36,1.92,6.19,STEEL,1),
                        (38.51,2.32,1.07,DARK,1),(40.16,2.69,2.33,TEAM,1),
                        (41.6,2.96,1.13,GRAY,1),(44.38,2.78,4.64,ARMOR,1),
                        (46.77,3.16,1.08,BLACK,1)]:
        d.disc((0,0,z),r,h,c,'z',24,taper=end)
    # The ribbed casing is interrupted by dark gaps between its four quadrants.
    for j in range(4):
        with frame(d,(0,0,0),(0,0,tau*j/4)):
            shell(d,[(2.18,0,24.22,.46,1.61,.31),(2.21,0,25.19,.74,1.77,.51),
                     (2.09,0,31.73,.64,1.47,.42),(1.97,0,33.22,.33,.87,.23)],WHITE)
            d.box((2.83,0,27.76),(.28,.59,5.31),NAVY,.11)
            d.box((2.73,0,44.31),(.53,1.48,4.19),GRAY,.13)
            for z in (43.51,45.11):
                d.box((3.02,0,z),(.13,1.15,.81),BLACK,0)
    d.disc((0,0,33.76),2.56,1.48,DARK,'z',24)
    rim(d,47.69,2.88,BLACK)


def warden():
    m=Surface()
    # Two longitudinal frame rails carry the cab and rotating station.
    for k,s in enumerate((-1,1)):
        m.box((s*6.7,8.14,.69),(3.46,6.68,57.11),DARK,.12)
        for i,z in enumerate((19.8,6.6,-6.6,-19.8)):
            wheel(m,2*i+k+1,s,14.65,z,6.1,2.81)
            m.strut((0,6.1,z),(s*14.65,6.1,z),1.54,ARMOR,n=12)
            m.strut((s*6,8.46,z-3.1),(s*13.68,6.1,z),.83,NAVY,n=10)
        m.box((s*8.49,9.38,-10.3),(4.46,5.71,28.88),ARMOR,.12)
        # One major folded plate for each wheel pair. The aft pair has an open
        # frame around the running board so the launcher appears lightly carried.
        m.loft([(s*12.72,12.91,-27.57,4.59,.47),(s*12.72,13.15,-25.47,5.24,.63),
                (s*12.72,13.31,-2.27,5.21,.61),(s*12.72,13.08,-.52,4.94,.44)],
               GRAY,16,.27)
        m.box((s*13.91,13.31,13.67),(7.82,1.56,26.87),ARMOR,.16)
        m.box((s*13.45,15.21,3.83),(8.24,3.37,6.31),TEAM,.13)
        m.hatch(s*13.45,16.91,3.83,6.71,4.75,GRAY)
        with frame(m,(s*17.61,15.21,3.83),(0,s*pi/2,0)):
            m.box((0,0,0),(3.71,2.29,.26),DARK,.09)
            for y in (-.51,.51):
                m.box((0,y,.19),(2.85,.39,.27),GRAY,.02)
        # Equipment lockers and tie-downs are inset into the rear shoulders.
        with frame(m,(s*14.47,13.92,-13.46)):
            m.box((0,0,0),(6.01,.89,21.94),NAVY,.1)
            m.vents(0,.44,-5.14,4.61,8.45,8)
            m.hatch(0,.46,5.38,4.93,8.42,GRAY)
            m.box((s*3.07,-.37,0),(.83,1.5,21.24),TEAM,.1)
            for z in (-9.12,9.12):
                m.box((s*3.37,-.33,z),(.47,.56,1.65),GOLD,.03)
        for j in (-1,1):
            m.box((s*17.52,15.21,3.83+j*2.11),(.35,3.39,.74),ARMOR,.08)
        m.box((s*13.44,8.31,-26.34),(7.44,9.54,.61),BLACK,.08,(-.13,0,0))
        m.tube([(s*16.18,13.71,-21.94),(s*16.18,15.96,-21.94),
                (s*16.18,15.96,-5.31),(s*16.18,13.71,-5.31)],.23,STEEL,8)
        m.box((s*13.79,12.06,-27.64),(7.37,2.24,1.77),ARMOR,.18)
        m.box((s*13.79,12.06,-28.59),(5.78,.68,.29),RED,.06)
    m.box((0,12.08,-1.33),(23.47,3.81,53.12),ARMOR,.11)
    m.box((0,14.36,-8.65),(26.66,1.77,30.14),ARMOR,.24)
    # Deck access ladder folds over the rear sill between the frame rails.
    for s in (-1,1):
        m.tube([(s*4.31,14,-25.82),(s*4.31,13.93,-28.18),
                (s*4.31,7.64,-29.68),(s*4.31,7.03,-26.57)],.29,ARMOR,8)
    for row in range(3):
        m.box((0,13.47-row*2.58,-28.49-row*.59),(8.54,.44,1.26),ARMOR,.17)
    m.box((0,9.72,-27.16),(19.4,2.12,2.81),GRAY,.12)
    m.box((0,8.92,18.22),(22.86,7.83,20.38),NAVY,.17)
    crew_car(m)
    flak_station(turntable(m,-9.23,15.73,9.82))
    return m


if __name__=='__main__':
    jackal().save('jackal')
    warden().save('warden')
