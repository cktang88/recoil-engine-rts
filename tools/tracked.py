"""Original tracked machines. Rebuild all three S3Os with python tools/tracked.py."""
from math import pi, sin, cos, tau
from bastion import anchor_rim, frame, flange, lathe
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from needle import shell
from surface import Surface

SIDES = (-1, 1)


def crawler(m, s, x, z, width, length, radius, count):
    """Continuous belt with individual grouser shoes over two end sprockets."""
    r=radius
    x*=s
    y=r*1.15
    half=length*.5-y
    m.box((x,y,z),(width*.8,1.37*r,2*half),BLACK)
    m.box((x,y*1.4,z),(width*.95,.51*r,1.96*half),DARK,.15)
    for i in range(count):
        pos=z+half*(2*i/(count-1)-1)
        end=i in (0,count-1)
        rad=.88*r if end else min(.62*r,half/(count-1)*.99)
        h=y if end else r*.27+rad
        for dx,rr,depth,finish in [(0,1,.92,BLACK),(.44,.86,.09,ARMOR),(.49,.68,.055,DARK),
                                   (.52,.49,.04,GRAY),(.55,.22,.04,STEEL)]:
            m.disc((x+s*width*dx,h,pos),rr*rad,depth*width,finish,'x',14,bevel=0)
        if end:
            for j in range(8):
                a=j*tau/8
                m.disc((x+s*width*.546,h+.63*r*sin(a),pos+.63*r*cos(a)),
                       r*.09,width*.14,BLACK,'x',6,bevel=0)
    # The offset in the lower run is the shoe thickness including its rib.
    span=int(round(half*4/r))
    for k in SIDES:
        for i in range(span+7):
            if i<span:
                a=0 if k==1 else pi
                p=z+(2*(i+.5)/span-1)*half
                step=2*half/span
            else:
                a=(i-span+.5)*pi*k/7
                p=z+k*half+r*sin(a)
                step=r*pi/7
            with frame(m,(x,y-r*cos(a),p),(-a,0,0)):
                m.box((0,0,0),(width,r*.23,.93*step),ARMOR,0)
                m.box((0,-r*.12,0),(width*.87,r*.06,.3*step),GRAY,0)
                m.disc((s*.505*width,0,0),r*.125,.07*width,DARK,'x',6,bevel=0)


def turntable(m,y,z,r):
    for h,rad,depth,c in [(-1,.94,1.56,ARMOR),(-.34,.89,.56,STEEL),
                          (.12,.96,.61,BLACK),(.5,1,.61,DARK)]:
        m.disc((0,y+h,z),r*rad,depth,c,n=32)
    return m.child("turret",(0,y,z))


def lamp(m,p,w):
    with frame(m,p):
        m.box((0,0,0),(w,w*.37,.68),BLACK,.18)
        m.box((0,0,.36),(.64*w,.146*w,.18),LIGHT,.08)
        for s in SIDES:
            m.box((s*w*.35,0,.4),(.097*w,.144*w,.26),GOLD,0)


def tip(slide,z,r,glow=False):
    """Anchor a recessed emitter lens and the visible lip at all three LODs."""
    flange(slide,z-r*.42,r,r*.8,GRAY,24)
    slide.disc((0,0,z-r*.1),r*.88,r*.2,DARK,'z',24,bevel=0)
    slide.disc((0,0,z),r*.69,.08,GLOW if glow else BLACK,'z',24,bevel=0)
    anchor_rim(slide)
    slide.child("muzzle",(0,0,z+.09))


def scope(t,p,size):
    with frame(t,p):
        r=size
        t.disc((0,0,0),r,r*.55,DARK,n=16)
        t.box((0,.53*r,0),(r*1.83,r*.86,r*1.48),NAVY,.2,lean=-.36*r)
        t.box((0,.56*r,.57*r),(r*1.55,r*.48,r*.42),BLACK,.15)
        t.box((0,.55*r,.8*r),(r*1.36,r*.31,r*.07),GLOW,.09)
        t.box((0,r,-.13*r),(r*1.72,.19*r,r*1.72),GRAY,.14)
        t.disc((.46*r,.51*r,.84*r),r*.17,.14,STEEL,'z',12)


def anvil():
    """Deep V glacis with a low, wide, rear-bustled turret above the ring."""
    m=Surface()
    shell(m,[(0,10,-32,13,4,2),(0,10,-26,18,7,4),
             (0,11,15,17,7,3),(0,10,32,13,2,1)],ARMOR)
    shell(m,[(0,16,-24,16,1,.7),(0,17,3,19,2.4,1.2),
             (0,15,19,17,2.1,1.1),(0,11,32,12,1.6,.8)],NAVY)
    m.vents(0,17.6,-26,22,9,8)
    for s in SIDES:
        crawler(m,s,19.6,0,11,63,5.9,8)
        # Stepped, overlapping skirt tiles expose the lower suspension.
        m.box((19.3*s,14.28,0),(13.6,2.1,57),DARK)
        for i in range(5):
            with frame(m,(25.35*s,12.9,(i-2)*10.82),(0,s*pi/2,-s*.16)):
                m.box((0,0,0),(11,9.9,1.69),BLACK,.15,lean=.93)
                m.box((0,.46,.56),(10.28,8.61,1.68),TEAM if i<3 else ARMOR,.09,lean=.85)
                m.box((0,.4,1.97),(8.11,.38,.21),DARK,0)
                for dx in (-3.6,3.6):
                    m.disc((dx,2.14,1.97),.37,.51,STEEL,'z',6,bevel=0)
        x=s*19.8
        shell(m,[(x,14.5,-32,5.3,1.43,.81),(x,16,-24,6.8,2.86,1.1),
                 (x,16,10,6.8,2.64,1.08),(x,15,27,6.11,1.81,.86),
                 (x,13.32,31.24,5.7,1.41,.74)],GRAY)
        m.vents(x,18.84,-18,9.4,11.3,11)
        m.hatch(x,18.68,-5,9.62,10.78,ARMOR)
        lamp(m,(x,13.36,31.45),6.8)
        with frame(m,(x,17.74,18.67),(.11,0,0)):
            m.box((0,0,0),(11.6,.78,16.47),TEAM,.19)
            for z in (4,5.66):
                m.box((0,.42,z),(10.61,.17,.85),WHITE,0)
            m.vents(0,.41,-2.84,8.71,6.8,7)
        with frame(m,(6.72*s,15.54,24.32),(.335,-s*.124,0)):
            m.box((0,0,0),(11.95,1.23,13.33),TEAM,.22)
            for j in range(4):
                m.box((0,.89,1.4+j*1.32),(10.11,.54,.85),ARMOR,0)
            m.tube([(-1.8,.5,-3.9),(-1.48,1.6,-3.9),(1.48,1.6,-3.9),(1.8,.5,-3.9)],.29,GOLD,8)
        m.grille(6*s,9.7,32.04,10,2.36,9)
        with frame(m,(s*8.39,10,-32),(0,pi,0)):
            m.grille(0,0,0,10,5.35,8)
            m.box((0,3.13,.45),(6,.61,.41),RED,0)
    t=turntable(m,19.72,-3,13.1)
    t.box((0,4,-5),(31,7,29),ARMOR,.24,slope=.84)
    t.box((0,5.5,-16),(31,7.31,11),NAVY,.22,slope=.95)
    t.vents(0,9.26,-16,24,6.6,7)
    for s in SIDES:
        x=s*11.1
        # Paired cheek wedges converge into the centerline.
        shell(t,[(x,5,-11,6.46,4.5,2),(x,6,1,8.79,5.91,3.6),
                 (s*10,5,10,6,4.84,2.1),(s*8.2,4.56,17,3,1.23,.72)],DARK)
        shell(t,[(x,6,-10,6.53,4.38,2),(x,7,1,9.07,5.13,3.1),
                 (s*10,6,10,6.2,4.34,2),(s*8.2,5,17,3.22,1.31,.7)],TEAM)
        with frame(t,(s*10.56,10.07,8.92),(.3,-s*.32,0)):
            t.box((0,0,0),(8.28,1,10),GRAY,.18)
            t.box((0,.54,3),(6.9,.24,1.17),WHITE,.09)
            t.vents(0,.5,-1.7,6.2,4.71,5)
        t.box((s*18,5.91,-11.93),(3.78,6.41,13.6),GRAY,.16,lean=1.1)
        t.vents(s*18,9.11,-11,2.97,8.6,9)
        t.tube([(s*19,8,-13),(s*20.63,8,-12),(s*20.63,8,-5),(s*18,8,0)],.31,STEEL,8)
        # Angled applique tiles protect the shoulders. Leave a distinct
        # recessed dark band between the upper and lower stacks.
        with frame(t,(s*16.62,6.52,6.1),(.06,s*1.13,0)):
            t.box((0,0,0),(11,4.86,1.43),BLACK,.14)
            for dx in (-3.58,0,3.58):
                t.box((dx,0,.61),(3.37,4.32,1.54),NAVY,.07,lean=-1.13)
                t.box((dx,.66,1.34),(2.86,2.5,.49),GRAY,.07,lean=-.88)
                for i in SIDES:
                    t.disc((dx+i*.78,.7,1.29),.19,.51,STEEL,'z',6,bevel=0)
        with frame(t,(s*19.41,6.52,-11.93),(0,s*pi/2,0)):
            t.grille(0,0,.46,10.4,3.46,8)
        t.strut((s*15,8,-16),(s*15.3,14,-18),.32,ARMOR,.45,8,brace=True)
        t.tube([(s*14,8,-17),(s*14.25,8.86,-21.5),(s*14,8.86,-23.71),
                (s*14,3,-23.71),(s*14,3,-19)],.29,GRAY,8)
        t.ellipsoid((s*14,8.68,-2.41),(2.49,2.96,2.49),ARMOR,n=18,rings=7)
        t.disc((s*14,11.39,-2.41),1.77,1.19,BLACK,n=18)
        t.disc((s*14,12.02,-2.41),1.68,.68,GLOW,n=18)
        t.disc((s*14,12.52,-2.41),1.93,.54,GRAY,n=18)
        # Rear sight and access ladder braced against the bustle.
        for z in (-12,-17):
            t.tube([(s*12.61,8,z),(s*12.61,10.36,z),
                    (s*15.23,10.36,z),(s*15.23,8,z)],.26,STEEL,8)
        for z in (-1,3,7):
            m.tube([(s*24.61,17.61,z),(s*24.61,19.61,z),
                    (s*26.91,19.61,z),(s*26.91,15.96,z)],.24,STEEL,8)
        with frame(m,(s*16.2,12.53,31.24)):
            m.tube([(-.68,0,-1),(-.68,-.37,.92),(-.68,-1.74,1.41),
                    (.68,-1.74,1.41),(.68,-.37,.92),(.68,0,-1)],.26,GRAY,8)
    for h in (4,5.81,7.61):
        t.strut((-14,h,-23.71),(14,h,-23.71),.22,ARMOR,n=8)
    for x in (-7,0,7):
        t.strut((x,3.81,-23.71),(x,7.81,-23.71),.24,STEEL,n=8)
    scope(t,(9,12,-4),3.29)
    t.disc((-9,11.83,-4),4.49,1.16,ARMOR,n=24)
    t.disc((-9,12.5,-4),3.46,.54,GRAY,n=20)
    t.serial(-9,12.93,-4,"14",.51)
    for i in range(10):
        a=tau*i/10
        t.disc((-9+4.01*cos(a),12.43,-4+4.01*sin(a)),.19,.46,STEEL,n=8,bevel=0)
    p=t.child("pitch",(0,6.54,6))
    p.loft([(0,0,-6,4,4),(0,0,0,5.16,5.94),(0,0,10,4.45,4.12),
            (0,0,14,3.62,3.31)],ARMOR,24,.41)
    p.vents(0,5.73,2,6.81,6.22,6)
    for s in SIDES:
        p.tube([(s*3.31,3.22,6),(s*3.51,3.11,12),
                (s*2.81,2.1,15.42),(s*2.51,1.9,21.1)],.33,BLACK,10)
        p.strut((s*1.21,3.64,13),(s*.91,3.19,23),.39,ARMOR,n=10)
    for z,r,h,c in [(15,3.2,4,BLACK),(16,3.43,1,STEEL),(20,3.23,7,NAVY),
                    (23.44,3.22,1,DARK),(24.3,2.93,.73,GRAY)]:
        flange(p,z,r,h,c,24)
    slide=p.child("slide",(0,0,0))
    lathe(slide,[(2.65,21),(2.43,26),(2.28,35),(1.83,44)],ARMOR,24)
    for z in (27,35,39):
        flange(slide,z,2.59,1.1,STEEL if z==27 else GRAY,20)
    shell(slide,[(0,0,40,2.7,2.46,1),(0,0,42,3.36,2.79,1.33),
                 (0,0,47,2.87,2.66,1.18)],NAVY)
    for s in SIDES:
        for z in (42,44,46):
            slide.box((s*(3.37-(z-42)*.094),0,z),(.31,2.51,1.12),BLACK,0,(0,-s*.11,0))
    tip(slide,48.5,2.54)
    return m


def breaker():
    """Oversized rail carriage, exposed cooling drums, rear service catwalk."""
    m=Surface()
    m.box((0,11,-1),(43,14,72),DARK,.16)
    m.box((0,17,-2),(47,5,74),ARMOR,.13)
    m.vents(0,19.66,-29,25,11,11)
    m.grille(0,12,35,23,10,14)
    m.vents(0,19.7,26,12,11,10)
    for s in SIDES:
        x=s*25
        for k in SIDES:
            z=21*k
            crawler(m,s,25,z,14,39,6.59,5)
            with frame(m,(x,0,z),(0,pi if k<0 else 0,0)):
                # Individually suspended quarter-track housings leave a gap
                # below the wide side doors amidships.
                shell(m,[(0,17,-18,7.28,1,.56),(0,18,-12,8.94,3.11,1.36),
                         (0,18,11,9.33,3.68,1.28),(0,15,19,8,1.33,.75)],NAVY)
                for j in (-1,1):
                    m.disc((j*5.72,18.42,-9.72),1.16,7.55,ARMOR,n=12)
                    m.disc((j*5.72,22.16,-9.72),.76,.59,STEEL,n=8)
                m.vents(0,21.58,-6.3,8.1,10.21,9)
                if k<0:
                    m.hatch(0,21.77,6.3,13.12,10.86,ARMOR)
                    m.box((0,15.66,18.83),(12,.88,.91),RED,.09)
                else:
                    m.box((0,21.38,5.16),(16.81,1.26,12.44),TEAM,.14)
                    m.serial(0,22.13,5.49,"07",1.17)
                    lamp(m,(0,15.15,19),9)
                with frame(m,(0,18.94,14.86),(.583,0,0)):
                    m.box((0,0,0),(16.78,.83,8.14),GRAY,.09)
                    for d in (-2,0,2):
                        m.box((0,.42,d),(14.71,.5,.76),GOLD if k>0 else DARK,0)
            with frame(m,(s*33,14.31,z),(0,s*pi/2,0)):
                m.box((0,0,0),(26,6.7,3.29),ARMOR,.14)
                m.grille(0,0,1.9,21,5.7,14)
                for dx in (-11,11):
                    m.box((dx,.27,2.41),(2.13,6.83,2.16),TEAM,.09)
        # A jack and two armored clevises bridge the front and rear units.
        with frame(m,(s*31,11,0),(0,s*pi/2,0)):
            m.box((0,0,0),(14.19,9.43,4.1),DARK,.14)
            m.disc((0,0,2),4.94,1.46,GRAY,'z',18)
            m.disc((0,0,2.78),3.42,1.11,ARMOR,'z',18)
            m.disc((0,0,3.61),2.11,.73,STEEL,'z',14)
            m.ram((-7.72,4,3.1),(7.72,2.32,3.1),.69)
        with frame(m,(13*s,18.93,30.31),(.21,s*.15,0)):
            m.box((0,0,0),(11.73,6.17,14.3),GRAY,.13,slope=.84,lean=-1.38)
            m.box((0,.81,6.79),(8.71,2.34,1.19),BLACK,.21)
            m.box((0,1,7.34),(7.48,1.36,.65),GLOW,.15)
            m.hatch(0,3.08,-.18,7.2,8.67,NAVY)
            for i in SIDES:
                m.tube([(3.87*i,2.51,-4),(3.87*i,4,-3.72),
                        (3.87*i,4,2.94),(3.87*i,2.36,3.21)],.26,ARMOR,8)
        for dz in (-4,4):
            m.ram((s*18,11,dz),(s*25,18,dz*2),1.27)
        m.tube([(24*s,18,-11),(25*s,22,-9),(29*s,22,-5),
                (29*s,22,5),(25*s,22,9),(24*s,18,11)],.94,DARK,10)
    t=turntable(m,23,-4,18)
    t.disc((0,1,0),17,3.71,ARMOR,n=32)
    t.box((0,2,-8),(42,4.71,36),NAVY,.11)
    t.box((0,3,-25),(46,1.41,6.27),GRAY,.12)
    for i in range(6):
        t.strut((-20+8*i,3,-27),(-20+8*i,7.43,-27),.29,ARMOR,n=8)
    for y in (5.6,7.43):
        t.strut((-20.29,y,-27),(20.29,y,-27),.29,GOLD,n=8)
    for s in SIDES:
        # Raised split trunnions sit above a broad industrial access platform.
        x=s*14.61
        shell(t,[(x,7,-20,6.28,3.1,1.84),(x,9.4,-8,7.63,8.39,3.92),
                 (x,10.32,2,7.88,9.54,3.51),(x,6.7,13,7.31,4.66,2.31),
                 (x,4.82,15,5.98,2.76,1.72)],TEAM)
        for a in (-1,1):
            with frame(t,(x+a*4.61,12.19,9),(.65,0,0)):
                t.box((0,0,0),(3.66,2.23,15.35),GRAY,.11)
                t.box((0,1.18,2.72),(3.1,.45,1.23),WHITE,0)
                t.box((0,1.18,.59),(3.1,.45,.61),WHITE,0)
        t.box((s*14.61,19.22,-1.2),(11.12,2.73,10.72),ARMOR,.14)
        t.vents(x,20.61,-1,9.13,8.12,9)
        t.pivot(s*21.1,10.62,0,7.67,s)
        for j in range(10):
            a=tau*j/10
            t.box((s*23.7,10.62+6.85*cos(a),6.85*sin(a)),(1.98,.75,1),GOLD,0,(a,0,0))
        # Overhung service tanks and their return lines.
        with frame(t,(s*17,10.64,-15.48)):
            flange(t,0,6.61,13.38,DARK,24)
            for z in (-6.44,-3.81,3.81,6.44):
                flange(t,z,6.91,.92,GRAY,20)
            flange(t,-7,5.57,1.35,BLACK,24)
            flange(t,-7.8,4.46,.65,STEEL,24)
            for j in range(3):
                t.tube([(s*5.31,1.34*j,5),(s*8,1.34*j,4),(s*8.82,1.34*j,-2.87),
                        (s*6.3,1.34*j,-4.52)],.46,ARMOR if j<2 else GOLD,10)
        with frame(t,(x,12.19,-14),(-.51,0,0)):
            t.box((0,0,0),(8.97,2.71,11.1),TEAM,.12)
            t.hatch(0,1.45,0,7,8.55,GRAY)
    # Long tapered barrel, service lines and an independently animated jacket.
    p=t.child('pitch',(0,11.41,0))
    p.loft([(0,0,-24,5.1,4.36),(0,0,-19,7.37,6.71),
            (0,0,2,7.27,7.81),(0,0,18,6.35,6.7),
            (0,0,34,5.35,5.58),(0,0,42,4.62,4.53)],DARK,24,.48)
    p.vents(0,7.51,-1,11.85,18,13)
    p.box((0,6.83,19.5),(9.2,1.56,22.78),NAVY,.18,(.083,0,0))
    p.serial(0,7.61,18.62,"07",.89)
    for s in SIDES:
        p.ram((s*6.3,-2.43,12),(s*4.17,-1.63,43.81),1.33)
        p.tube([(s*4.67,4.81,7),(s*5.71,5.26,12),
                (s*5.64,4.72,22),(s*4.1,3.61,37)],.63,GRAY,10)
        p.tube([(s*3.7,4,-20),(s*4.32,7,-16),(s*3.98,7.52,-11),
                (s*3.46,6.5,-8)],.73,ARMOR,10)
        with frame(p,(s*6.11,1.28,23),(.06,s*pi/2,0)):
            p.grille(0,0,0,19.86,5.73,13)
    for z,r,h,c in [(33,6.12,1.76,TEAM),(39,5.62,1.52,GRAY),(42,5.82,2.85,ARMOR),
                    (44,4.96,1.17,STEEL),(45,4.67,1.34,BLACK)]:
        flange(p,z,r,h,c,28)
    slide=p.child('slide',(0,0,0))
    lathe(slide,[(4.11,41),(4.13,48),(3.38,55),(3.16,61)],GRAY,24)
    for j in range(10):
        a=tau*j/10
        slide.strut((3.97*sin(a),3.97*cos(a),48),(3.27*sin(a),3.27*cos(a),57),.39,DARK,n=8)
    for z,r,h,c in [(47.91,4.53,1.4,STEEL),(58.46,4.29,2.72,ARMOR),
                    (63,4.48,7.21,DARK),(66.13,4.61,1.31,GRAY)]:
        flange(slide,z,r,h,c,24)
    for j in range(3):
        flange(slide,60.41+j*1.88,4.87,1.01,ARMOR,24)
    tip(slide,69.45,3.88)
    return m


def pike():
    """Low-profile racing chassis. Slim forward canards flank the cooling duct."""
    m=Surface()
    m.loft([(0,4.38,-17,4.2,2.13),(0,5.67,-13,7.16,3.35),
            (0,6,3,8.43,3.86),(0,5.21,13,6.37,2.16),
            (0,4.34,16,4.56,1.04)],ARMOR,24,.37)
    m.vents(0,9.6,4,6.1,5.73,7)
    with frame(m,(0,7.61,10.81),(.283,0,0)):
        m.vents(0,0,0,5.72,7.36,9)
    m.grille(0,4.55,15.68,7.19,2.11,10)
    for s in SIDES:
        x=10*s
        crawler(m,s,10,-1,5.8,32,3.41,7)
        # The aft deck breaks around the exposed circular heat exchangers.
        m.loft([(s*10.72,8.26,-17,2.31,1.21),(s*10.55,9.32,-14,3.61,1.75),
                (x,9.17,-6,3.97,1.7),(x,8.89,3,3.67,1.11),
                (x,8.57,7,2.85,.81)],NAVY,20,.41)
        with frame(m,(s*10.42,11.05,-11.6)):
            m.disc((0,0,0),2.97,.46,BLACK,n=20)
            m.ring((0,.16,0),3.05,.43,.52,GRAY,n=20)
            for j in range(8):
                a=tau*j/8
                m.box((1.53*sin(a),.29,1.53*cos(a)),(.55,.32,1.95),
                      ARMOR,0,(0,a+.36,.18))
            m.disc((0,.52,0),.83,.51,STEEL,n=14)
            m.disc((0,.82,0),.61,.11,DARK,n=12,bevel=0)
        with frame(m,(s*10.46,9.13,-16.65),(0,pi,0)):
            m.grille(0,0,0,5.86,2.36,5)
            m.box((0,.81,.78),(4.17,.28,.21),RED,0)
        # Each nose is a deep rib with a ceramic plate crossing the outer edge.
        m.loft([(s*8.21,10.1,-6,1.72,1.34),(s*9.1,10.42,-2,4.31,1.86),
                (s*9.4,9.33,7,4.96,1.83),(s*8.61,8.35,13,4.25,1.36),
                (s*7.71,6.83,19,2.81,.74)],TEAM,20,.45)
        m.loft([(s*9.4,8.57,4,3.91,.51),(s*9.57,8.66,12,4.3,.78),
                (s*8.58,7,17,3.27,.94),(s*7.59,6.33,20.21,2.25,.72)],DARK,18,.32)
        m.loft([(s*7.48,11,-3,1.71,.59),(s*7.78,11.73,0,2.31,.84),
                (s*7.22,10.31,10,2.71,.73),(s*6.63,7.76,18,1.76,.34)],WHITE,16,.51)
        with frame(m,(s*7.59,6.55,19.97),(.28,-s*.13,0)):
            lamp(m,(0,0,0),4.16)
        with frame(m,(s*7.58,11.64,6.2),(.143,-.047*s,0)):
            m.vents(0,.11,-1.71,3.44,5.52,6)
            for j in (1.71,2.74):
                m.box((0,.31,j),(4.57,.16,.56),NAVY,0)
        with frame(m,(13.18*s,7.44,-1),(0,s*pi/2,0)):
            m.box((0,0,0),(15.74,3.92,1.23),DARK,.2)
            m.grille(0,.14,.61,12.11,3.46,8)
            m.box((0,-1.38,.91),(13.86,.47,.87),TEAM,.12)
        m.tube([(s*9.28,11,-7.51),(s*10.71,12.47,-6),
                (s*11.77,12.47,-2),(s*12.84,10.63,2)],.44,DARK,10)
        m.tube([(s*10.55,10.72,-7.51),(s*11.66,12.08,-6),
                (s*12.79,12,-2),(s*13.36,10.01,2)],.23,STEEL,8)
        with frame(m,(s*3.7,6.3,-16.1),(0,pi,0)):
            flange(m,0,2.38,2.66,STEEL)
            flange(m,1.23,2.04,1.34,BLACK)
            flange(m,1.9,1.68,.27,ARMOR)
            flange(m,2.09,1.26,.26,DARK)
    m.disc((0,10.46,-5),5.37,2.24,ARMOR,n=24)
    t=turntable(m,12.23,-5,5.71)
    t.box((0,1.22,-1),(11.24,2.11,10.66),ARMOR,.18)
    for s in SIDES:
        t.loft([(s*3.73,2.47,-7,1.06,1.15),(s*4.83,3.43,-5,1.85,2.39),
                (s*5.24,3.75,-1,2.24,2.74),(s*4.71,3.45,4,1.29,1.57),
                (s*4.06,2.62,6.13,.74,.67)],TEAM,16,.48)
        t.pivot(6.68*s,3.26,-.56,2.14,s)
        t.box((s*5.22,6.16,-1.46),(3.47,.81,5.92),GRAY,.19)
        t.vents(5.22*s,6.62,-1.46,2.42,4.15,6)
    p=t.child('pitch',(0,3.78,0))
    p.loft([(0,0,-7.81,2.33,1.26),(0,0,-6.71,3.18,2.44),
            (0,0,-1,3.11,2.73),(0,0,5,2.62,1.76),
            (0,0,11,1.85,1.17)],GRAY,20,.48)
    scope(p,(0,2.06,-4.6),1.85)
    for s in SIDES:
        # Twin conductor rails project beyond the central focusing sleeve.
        shell(p,[(s*2,0,4,.86,1.71,.34),(s*2.13,0,7,.91,1.63,.36),
                 (s*1.96,0,17,.61,1.2,.24),(s*1.68,0,20,.44,.83,.23)],ARMOR)
        p.strut((s*2.91,.11,6),(s*2.31,.11,18.32),.28,GLOW,n=8)
        p.tube([(s*2.81,-.28,-6),(s*3.58,-.81,-5),
                (s*3.51,-.87,-2),(s*2.81,-1.43,3)],.31,BLACK,8)
        for j in (7.5,8.56):
            p.box((s*2.22,1.64,j),(1.42,.32,.54),GOLD,0)
    for j in range(6):
        flange(p,11.68+j*1.36,1.38-j*.055,1.72,STEEL if j%2 else DARK,16)
    slide=p.child('slide',(0,0,0))
    flange(slide,19,1.14,5.77,DARK,18)
    flange(slide,21.39,1.36,.75,STEEL,18)
    tip(slide,22.77,1.25,True)
    return m


if __name__=='__main__':
    for design in (anvil, breaker, pike):
        design().save(design.__name__)
