"""Jackal and Warden. Run python tools/motorpool.py from the repository root."""
from math import atan2, cos, hypot, sin, tau, pi

from bastion import anchor_rim, frame
from models import ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY, RED, STEEL, TEAM, WHITE
from surface import Surface
from needle import shell


def wheel(root, index, side, z):
    """Outboard coordinates in this block only. S3O pivots always rotate around X."""
    radius, halfwidth, span = 4.8, 2.81, 11
    p = root.child('wheel'+str(index), (side*span, radius, z))
    r, w = radius, halfwidth
    with frame(p, (0, 0, 0), (0, side*pi/2, 0)):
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


def rim(slide, z, radius, glow, name='muzzle'):
    # An open lip around the recessed lens. Keep its outer four extrema at all LODs.
    with frame(slide,(0,0,z-.27),(pi/2,0,0)):
        slide.ring((0,0,0),radius,radius*.19,.54,STEEL,24,brace=True)
        slide.disc((0,-.245,0),radius*.85,.14,BLACK,n=24,bevel=0)
        slide.disc((0,-.147,0),radius*.54,.09,glow,n=20,bevel=0)
    slide.child(name,(0,0,z+.08))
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


def wheelhouse(m,s,z,leading):
    """Separate sprung axles and closely wrapped arches above the tire crown."""
    x=11*s
    m.strut((s*4.1,6,z),(x,4.8,z),1.07,DARK,n=12)
    for f in (-1,1):
        m.strut((s*5.13,5.21,z+3.94*f),(x,4.69,z),.43,ARMOR,n=8)
    m.ram((s*6.8,8.14,z-2.43),(s*9.04,4.8,z),.52)
    with frame(m,(x,0,z)):
        # Form the underside with a constant tire gap around the wheel.
        shell(m,[(0,7.43,-5.55,3.21,.56,.37),(0,9.65,-3.16,3.92,.79,.54),
                 (0,10.41,-1.52,4.09,.83,.51),(0,10.41,1.49,4.09,.83,.51),
                 (0,9.42,3.56,3.94,.81,.54),(0,7.47,5.55,3.16,.52,.34)],ARMOR)
        shell(m,[(0,8.07,-5.12,3.23,.48,.29),(0,10.29,-2.72,3.83,.74,.51),
                 (0,11.03,-1.29,3.97,.76,.51),(0,11.03,1.67,3.97,.76,.51),
                 (0,9.93,3.51,3.84,.69,.49),(0,7.81,5.26,3.22,.46,.32)],TEAM)
        if leading:
            m.hatch(0,11.71,.09,4.91,3.03,GRAY)
            with frame(m,(0,9.58,4.31),(.84,0,0)):
                m.box((0,0,0),(5.24,.51,1.74),DARK,.12)
                m.box((0,.29,0),(4.19,.19,.59),LIGHT,.06)
        else:
            m.vents(0,11.71,.24,5.17,3.44,5)
            with frame(m,(0,9.79,-4.15),(-.71,0,0)):
                m.box((0,0,0),(5.38,.34,1.74),WHITE,.11)
                m.box((0,.21,-.17),(4.14,.16,.68),RED,.09)


def jackal_head(t):
    """The long thermal projector rides alongside a short insulated sensor hood."""
    shell(t,[(-.25,1.47,-5.86,2.66,1.13,.61),(-.21,2.31,-3.56,4.43,2.05,.83),
             (-.21,2.47,.71,4.67,2.14,1.02),(-.13,1.36,6.17,3.73,.82,.58)],ARMOR)
    shell(t,[(-2.13,2.56,-5.09,1.83,1.28,.72),(-2.08,2.91,-3.48,2.71,2.41,.83),
             (-2.14,2.91,1.94,2.58,2.46,.92),(-2.18,1.84,6.49,1.81,1.12,.64)],TEAM)
    t.disc((-2.27,5.33,-.87),2.07,.54,DARK,n=20)
    t.disc((-2.27,5.68,-.87),1.84,.32,WHITE,n=20)
    t.box((-2.27,5.91,-.87),(1.62,.29,.52),GRAY,.08)
    with frame(t,(-2.18,3.8,4.56),(.52,0,0)):
        t.box((0,0,0),(3.07,.93,2.44),WHITE,.21)
        t.box((0,-.04,1.23),(2.65,.61,.37),GLOW,.12)
    t.tube([(3.78,1.22,-1.34),(5.53,1.76,-1.87),(5.91,3.12,.11),
            (5.23,3.23,1.11),(3.46,3.23,1.21)],.42,BLACK,10)
    p=t.child('pitch',(1.58,3.24,1.19))
    p.disc((0,0,0),1.63,5.89,ARMOR,'x',20)
    p.disc((3,0,0),1.27,.54,GOLD,'x',16)
    p.disc((3.31,0,0),.81,.19,DARK,'x',16)
    shell(p,[(0,0,-4.57,1.37,1.38,.52),(0,0,-3.29,2.24,1.91,.76),
             (0,0,4.32,2.28,1.91,.87),(0,0,10.18,1.81,1.43,.57)],NAVY)
    shell(p,[(0,.21,-4.03,1.42,1.26,.52),(0,.91,-2.84,2.28,1.36,.76),
             (0,1.03,4.32,2.28,1.19,.73),(0,.87,9.76,1.82,.84,.5)],WHITE)
    p.vents(0,2.29,.83,2.96,4.11,5)
    with frame(p,(0,1.98,6.95),(.091,0,0)):
        p.box((0,0,0),(2.88,.21,3.56),TEAM,.1)
        p.box((0,.13,0),(2.71,.09,.67),WHITE,0)
    p.disc((0,0,10.43),1.77,1.28,ARMOR,'z',20)
    d=p.child('slide',(0,0,0))
    for z,r,h,c,end in [(10.99,1.31,3.87,STEEL,1),(12.84,1.42,.78,GOLD,1),
                        (15.73,1.33,5.04,DARK,.76),(19.17,1.04,4.43,RED,1.34),
                        (22.18,1.41,2.35,BLACK,1.36)]:
        d.disc((0,0,z),r,h,c,'z',20,taper=end)
    for j in range(6):
        with frame(d,(0,0,0),(0,0,tau*j/6)):
            d.loft([(1.26,0,13.1,.21,.49),(1.37,0,13.93,.32,.64),
                    (1.17,0,16.73,.24,.53),(1.44,0,20.32,.33,.63),
                    (1.91,0,22.93,.36,.82)],GRAY if j%2 else ARMOR,12,.43)
    d.disc((0,0,23.09),2.17,.79,DARK,'z',24)
    rim(d,23.89,1.95,RED)


def jackal():
    m=Surface()
    # Long wedge with a deep keel tapering past the forward axle.
    shell(m,[(0,6.38,-19.79,5.51,1.61,.77),(0,6.59,-15.67,7.76,2.76,1.34),
             (0,6.67,-3.41,7.86,2.54,1.33),(0,6.66,11.69,7.68,2.33,1.24),
             (0,5.86,19.87,4.91,1.49,.81)],DARK)
    shell(m,[(0,7.96,-19.68,5.54,1.32,.81),(0,8.87,-15.47,7.67,2.04,.86),
             (0,8.88,-4.21,7.84,2.3,.91),(0,8.29,11.63,7.76,2.04,.93),
             (0,6.83,19.89,4.79,1.01,.64)],TEAM)
    shell(m,[(0,9.51,-18.21,5.13,.98,.64),(0,10.69,-12.86,6.34,1.03,.71),
             (0,10.67,-6.97,6.36,1.12,.81),(0,9.81,10.43,6.29,.85,.57),
             (0,7.81,18.48,4.64,.69,.41)],GRAY)
    m.vents(0,11.25,-15.58,9.26,5.28,8)
    with frame(m,(0,9.61,14.52),(.266,0,0)):
        m.box((0,0,0),(9.78,.69,7.29),WHITE,.18)
        m.serial(-2.61,.39,-.62,'07',.321)
        m.box((1.77,.37,.23),(1.93,.22,6.44),TEAM,.11)
        m.box((1.77,.51,2.43),(1.81,.15,.51),GOLD,.05)
    m.grille(0,6.09,19.93,7.36,2.46,11)
    for k,s in enumerate((-1,1)):
        for j,z in enumerate((6,-15)):
            wheel(m,1+k+2*j,s,z)
            wheelhouse(m,s,z,j==0)
        # A tapered side intake fills the bay between the two separate arches.
        shell(m,[(s*8.27,7.36,-10.02,1.44,1.83,.63),(s*9,7.44,-8.26,2.77,2.14,.69),
                 (s*8.67,7.43,-5.81,2.78,2.07,.97),(s*7.88,7.39,.85,1.24,1.54,.69)],ARMOR)
        with frame(m,(s*10.91,7.64,-5.27),(0,s*1.29,0)):
            m.grille(0,0,.2,7.45,3.21,7)
        m.tube([(s*6.85,7.58,-9.31),(s*10.53,5.12,-8.72),
                (s*10.37,4.61,-6.31),(s*7.42,4.93,.07)],.28,GRAY,8)
        with frame(m,(s*5.02,10.95,4.03),(.054,0,0)):
            m.box((0,0,0),(1.41,.72,15.71),NAVY,.18)
            m.box((0,.43,-.26),(.97,.34,14.16),WHITE,.16)
            m.box((0,.39,7.17),(.85,.17,.71),GOLD,.06)
        m.box((s*4.39,7.84,18.85),(1.76,1.23,1.35),BLACK,.21)
        m.box((s*4.39,7.96,19.57),(1.26,.57,.29),LIGHT,.1)
    jackal_head(turntable(m,-6.84,10.62,4.16))
    return m


def track(m,s):
    """Continuous rising belt with separate ground shoes and pressed hubs."""
    x=s*14.3
    profile=[(-12.23,.47),(14.61,.47),(17.91,3.15),(17.91,6.48),
             (16.34,8.74),(-6.26,17.56),(-10.21,17.56),(-12.69,15.44),
             (-16.46,5.91),(-16.16,2.97)]
    m.hull((x,0,0),[[(-y,w,z) for z,y in profile] for w in (-4.47,4.47)],
           BLACK,(0,0,-pi/2))
    for (a,b),(c,d) in zip(profile,profile[1:]+profile[:1]):
        dz,dy=c-a,d-b
        length=hypot(dy,dz)
        steps=round(length/1.76)
        rot=(-atan2(dy,dz),0,0)
        for j in range(steps):
            u=(j+.5)/steps
            y,z=b+dy*u,a+dz*u
            m.box((x,y,z),(9.58,.64,length/steps*.93),DARK,0,rot)
            m.box((x,y-.32*dz/length,z+.32*dy/length),
                  (8.85,.28,length/steps*.38),ARMOR,0,rot)
            m.disc((x+s*4.81,y,z),.29,.29,GRAY,'x',8,bevel=0)
    # Suspended return rollers sit on a high crossbeam. Cantilevered
    # links continue down to the four road wheels beneath it.
    with frame(m,(s*18.82,0,0),(0,s*pi/2,0)):
        m.box((.87*s,8.58,0),(18.9,1.84,.91),ARMOR,.19)
        m.box((7.24*s,10.64,.13),(6.87,5.72,.83),NAVY,.21)
        for j in range(4):
            u=(11.88-8.57*j)*s
            mount=(8.42-6.32*j)*s
            m.strut((mount,8.63,.56),(u,4.46,.56),.53,GRAY,n=8)
            m.disc((mount,8.63,.62),.71,.32,DARK,'z',10,bevel=0)
            m.disc((mount,8.63,.8),.34,.28,STEEL,'z',8,bevel=0)
    for z,y,r in [(-11.88,4.69,3.69),(-3.33,4.22,3.34),
                  (5.23,4.22,3.34),(13.83,4.58,3.54),
                  (-8.32,13.18,3.67),(.24,10.52,2.44)]:
        for dx,f,w,c in [(4.12,1,.97,BLACK),(4.52,.91,.54,GRAY),
                         (4.81,.79,.21,NAVY),(4.96,.54,.21,DARK),
                         (5.12,.31,.24,ARMOR)]:
            m.disc((x+s*dx,y,z),r*f,w,c,'x',16,bevel=0)
        for i in range(6):
            a=tau*i/6
            m.disc((x+s*5.01,y+r*.68*sin(a),z+r*.68*cos(a)),.17,.22,STEEL,'x',6,bevel=0)
    with frame(m,(x,0,0)):
        # A shallow sloping fascia leaves the return belt and running gear visible.
        shell(m,[(0,16.39,-12.11,4.17,.82,.61),(0,17.43,-9.8,4.97,1.18,.73),
                 (0,17.31,-6.26,4.99,1.31,.79),(0,8.59,15.74,4.98,1.18,.71),
                 (0,7.63,17.97,4.37,.76,.45)],TEAM)
        with frame(m,(0,14.26,4.14),(.375,0,0)):
            m.box((0,0,0),(8.04,.77,19.91),DARK,.13)
            m.box((0,.31,0),(7.68,.72,19.27),WHITE,.19)
            m.vents(0,.79,-4.73,5.96,6.84,8)
            m.hatch(0,.74,3.09,5.98,5.63,GRAY)
            for z in (7.36,8.39):
                m.box((0,.73,z),(6.66,.24,.64),TEAM,.07)
        m.box((0,7.84,17.99),(7.34,1.35,.83),ARMOR,.16)
        m.box((0,7.99,18.41),(4.99,.42,.24),LIGHT,.08)
        m.box((s*2.99,7.99,18.43),(.78,.47,.22),GOLD,.08)
        m.box((0,17.23,-12.13),(5.16,.42,.26),RED,.08)


def pillar(m):
    """A canted open-frame mast supports the elevated tracking head."""
    shell(m,[(0,11.66,-11.73,3.71,3.11,1.46),(0,12.47,-8.37,5.36,5.34,1.71),
             (0,12.58,-2.11,5.45,5.71,1.39),(0,9.78,3.4,4.11,2.82,.86)],ARMOR)
    m.disc((0,16.09,-5.71),3.84,15.21,DARK,'x',24)
    for s in (-1,1):
        m.pivot(s*7.05,16.09,-5.71,3.86,s)
        with frame(m,(s*3.89,21.31,-4.28),(.296,0,0)):
            m.box((0,0,0),(3.42,14.52,6.29),DARK,.21)
            m.box((0,.14,.47),(3.61,12.03,6.51),TEAM,.18)
            m.box((0,1.27,3.82),(3.17,9.74,.47),WHITE,.15)
            with frame(m,(s*1.91,.42,0),(0,s*pi/2,0)):
                m.box((0,0,0),(4.15,8.24,.51),ARMOR,.16)
                m.box((0,0,.33),(3.46,7.41,.31),GRAY,.18)
                m.box((0,-1.17,.58),(.69,4.11,.16),NAVY,.08)
        m.ram((s*5.12,11.36,2.94),(s*4.38,25.46,.58),.87)
        m.tube([(s*1.21,12.16,-9.21),(s*1.71,18.34,-9.12),
                (s*1.61,25.39,-6.73),(s*1.18,27.17,-3.11)],.68,BLACK,10)
    m.disc((0,26.22,-2.64),3.14,12.68,ARMOR,'x',20)
    m.box((0,27.47,-2.64),(10.82,4.64,9.68),NAVY,.24)
    m.grille(0,26.89,2.11,7.51,3.61,7)


def projector(p,s):
    name='port' if s<0 else 'starboard'
    a=p.child(name,(s*12.25,0,0))
    shell(a,[(0,-.18,-12.05,2.61,2.29,1.11),(0,-.44,-10.31,3.81,4.28,1.46),
             (0,-.42,6.68,3.89,4.34,1.33),(0,0,11.85,2.86,2.81,1.17)],ARMOR)
    shell(a,[(0,.46,-11.71,2.67,2.35,1.14),(0,1.38,-10.29,3.89,3.12,1.33),
             (0,1.36,5.29,4.06,3.14,1.16),(0,.88,10.62,3.27,2.13,.86)],TEAM)
    shell(a,[(0,3.48,-10.48,2.89,.82,.47),(0,4.11,-8.91,3.54,.89,.51),
             (0,4.09,4.99,3.52,1.13,.66),(0,3.11,9.32,2.72,.76,.48)],WHITE)
    a.vents(0,5.06,-4.94,5.28,6.11,7)
    with frame(a,(0,5.18,2.4),(-.017,0,0)):
        a.box((0,0,0),(5.14,.42,5.06),TEAM,.17)
        for i in (-1,1):
            a.box((0,.26,.91*i),(4.61,.14,.84),WHITE,.07)
    with frame(a,(s*3.76,-.54,-7.06),(0,s*pi/2,0)):
        a.grille(0,0,.13,5.72,4.64,5)
    a.pivot(s*3.82,.26,0,3.42,s)
    a.disc((0,0,11.97),2.73,2.91,DARK,'z',24)
    a.disc((0,0,13.38),2.49,.69,STEEL,'z',24)
    a.box((0,0,-12.11),(4.15,1.56,.61),BLACK,.18)
    a.box((0,.11,-12.47),(3.71,.61,.19),GOLD,.11)
    d=a.child('slide' if s<0 else 'slide2',(0,0,0))
    for z,r,h,c,end in [(14.27,2.18,5.42,ARMOR,1),(16.27,2.36,1.17,GOLD,1),
                        (21.74,2.16,10.81,NAVY,.76),(27.82,1.64,3.91,STEEL,1),
                        (32.43,1.94,7.36,DARK,1),(36.94,2.31,1.81,ARMOR,1)]:
        d.disc((0,0,z),r,h,c,'z',24,taper=end)
    for j in range(4):
        with frame(d,(0,0,0),(0,0,tau*j/4)):
            shell(d,[(1.98,0,17.09,.53,1.09,.36),(2.08,0,18.11,.64,1.51,.41),
                     (1.66,0,25.43,.48,1.13,.31),(1.59,0,26.38,.31,.73,.21)],GRAY)
            d.box((2.52,0,19.87),(.41,.67,4.11),DARK,.03)
    for z,c in [(27.06,BLACK),(29.68,ARMOR),(32.14,GRAY),(34.55,GRAY)]:
        d.disc((0,0,z),2.26,.92,c,'z',20)
    rim(d,38.23,2.18,BLACK,'muzzle' if s<0 else 'muzzle2')


def warden():
    m=Surface()
    shell(m,[(0,7.92,-14.92,7.46,4.31,1.72),(0,8.28,-10.26,11.37,5.16,1.83),
             (0,7.36,8.45,10.93,4.36,1.92),(0,6.31,14.31,7.91,2.94,.87),
             (0,5.96,18.21,3.74,1.89,.72)],ARMOR)
    shell(m,[(0,11.99,-12.41,7.02,1.43,.68),(0,12.23,-7.78,9.76,2.64,1.16),
             (0,10.28,7.43,8.96,1.92,1.06),(0,7.29,17.13,3.41,1.13,.64)],TEAM)
    with frame(m,(0,10.66,11.07),(.359,0,0)):
        m.box((0,0,0),(9.97,.78,7.01),WHITE,.18)
        m.serial(0,.49,0,'41',.65)
    m.grille(0,6.14,18.04,6.17,2.16,7)
    for s in (-1,1):
        track(m,s)
    pillar(m)
    t=turntable(m,-2.43,29.76,5.83)
    t.loft([(0,4.38,-14.61,3.42,2.31),(0,4.34,-11.62,6.11,4.79),
            (0,4.97,-4.28,7.51,5.74),(0,4.83,5.56,6.69,5.31),
            (0,4.54,11.32,4.92,3.54),(0,4.41,13.84,2.31,2.41)],NAVY,20,.53)
    shell(t,[(0,6.94,-12.39,4.21,1.72,.87),(0,7.82,-8.5,6.37,2.21,1.2),
             (0,8.41,-.42,6.93,2.51,1.41),(0,7.51,7.34,5.21,2.16,.91),
             (0,5.72,13.52,2.28,1.11,.57)],TEAM)
    shell(t,[(0,9.29,-9.4,4.82,.63,.39),(0,10.01,-5.35,5.27,1.38,.73),
             (0,10.13,.34,5.34,1.32,.76),(0,9.04,6.45,4.32,.98,.58),
             (0,6.64,12.52,2.31,.69,.43)],WHITE)
    t.disc((0,11.28,-2.74),3.68,.39,ARMOR,n=24)
    t.disc((0,11.51,-2.74),3.41,.25,TEAM,n=24)
    t.disc((0,11.71,-2.74),2.72,.24,GRAY,n=24)
    t.box((0,11.89,-2.74),(3.26,.25,.71),DARK,.1)
    with frame(t,(0,10.53,4.08),(.22,0,0)):
        t.hatch(0,.14,0,6.39,4.14,GRAY)
    t.box((0,4.63,13.48),(5.42,3.37,1.66),ARMOR,.25)
    t.disc((0,4.71,14.29),1.56,.84,BLACK,'z',20)
    t.disc((0,4.71,14.81),1.19,.42,GLOW,'z',20)
    p=t.child('pitch',(0,5.21,0))
    p.disc((0,0,0),2.79,23.54,DARK,'x',24)
    for s in (-1,1):
        p.disc((s*7.71,0,0),3.78,1.46,GRAY,'x',20)
        projector(p,s)
    return m


if __name__=='__main__':
    jackal().save('jackal')
    warden().save('warden')
