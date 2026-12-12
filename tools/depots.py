"""Ground stations for Caldera Command. Y is up, loading doors face +Z."""
from math import tau, pi

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from .surface import Surface
    from .bastion import anchor_rim, frame, lathe
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from surface import Surface
    from bastion import anchor_rim, frame, lathe


def radiator(m, center, r, rotating=True):
    """Recessed pitched fan with an annular lip and a fixed safety cage."""
    p=m.child('rotor',center) if rotating else m
    with frame(m,center):
        m.disc((0,0,0),r,r*.25,ARMOR,n=32)
        m.disc((0,r*.13,0),r*.91,r*.05,BLACK,n=32)
        m.ring((0,r*.23,0),r,.13*r,.26*r,GRAY,32)
        m.ring((0,r*.37,0),.96*r,.04*r,.05*r,STEEL,32)
        for i in range(11):
            with frame(p,(0,0,0),(0,tau*i/11,0)):
                p.box((.5*r,.24*r,0),(.68*r,.045*r,.18*r),WHITE,.13,(.39,.18,0),lean=.04*r)
        p.disc((0,.24*r,0),.23*r,.18*r,GRAY,n=16)
        p.disc((0,.33*r,0),.16*r,.1*r,TEAM,n=12)
        for i in range(3):
            with frame(m,(0,.4*r,0),(0,pi*i/3,0)):
                m.strut((-.95*r,0,0),(.95*r,0,0),.019*r,DARK,n=6)


def caution(m,x,y,z,w,h,count):
    m.box((x,y,z),(w,h,.18*h),BLACK,0)
    for i in range(count):
        m.box((x+w*.85*((i+.5)/count-.5),y,z+h*.1),
              (.36*w/count,1.03*h,.09*h),GOLD,0,(0,0,.5))


def dish(p):
    """Ribbed parabolic antenna on a two-sided elevation yoke."""
    p.disc((0,.55,0),4.9,1.9,ARMOR)
    p.disc((0,1.6,0),4.4,.55,STEEL)
    p.box((0,2.6,-1),(10,2,7),TEAM)
    for s in (-1,1):
        p.strut((s*3.9,2,0),(s*3.9,9,-2.7),1.15,GRAY,n=8)
        p.pivot(3.9*s,9,-2.7,1.65,s)
        p.ram((s*3.1,2.9,1.2),(s*3.1,8.5,0),.54)
    with frame(p,(0,10,-1),(-.65,0,0)):
        p.box((0,0,-2),(7.8,7,4),DARK)
        lathe(p,[(3,-1.6),(6,-.63),(10,1.34),(13.8,4.1),(14,4.5),
                 (13.68,4.76),(10,2.19),(6,.8),(3,.18),(.75,0)],WHITE,48)
        with frame(p,(0,0,4.39),(pi/2,0,0)):
            p.ring((0,0,0),14.16,.59,.72,TEAM,48)
        for i in range(16):
            with frame(p,(0,0,0),(0,0,tau*i/16)):
                p.strut((2,0,-2),(9,0,.75),.52,ARMOR,n=6)
                p.strut((9,0,.75),(14,0,4.31),.47,GRAY,end=.55,n=6)
                if i%4==0:
                    p.strut((13.88,0,4.5),(.88,0,12.5),.24,ARMOR,n=8,brace=True)
                for a,b in (((13.71,0,4.64),(10,0,2.19)),((10,0,2.19),(6,0,.8)),((6,0,.8),(2,0,.15))):
                    p.strut(a,b,.092,GRAY,n=6)
        p.disc((0,0,.15),2.25,.8,GRAY,'z')
        p.disc((0,0,.65),1.47,.76,DARK,'z')
        p.disc((0,0,12.2),1.54,3.5,ARMOR,'z')
        p.disc((0,0,13.48),1.65,1.41,GOLD,'z')
        p.disc((0,0,14.4),.94,.84,GRAY,'z')


def relay():
    m=Surface()
    m.child('muzzle',(0,69,0))
    for y,r,h,c,taper in [(1.3,19.8,3.4,DARK,.98),(4.4,18.9,3.1,GRAY,.92),
                           (10,16.2,10,ARMOR,.99),(16,15.8,2.5,BLACK,1),
                           (17.5,16.7,2,TEAM,.93),(19,15.1,1,GRAY,.97)]:
        m.disc((0,y,0),r,h,c,n=12,taper=taper)
    for i in range(6):
        with frame(m,(0,0,0),(0,i*pi/3,0)):
            m.box((0,11.5,14.92),(12,10,2.1),NAVY,.09)
            if i==0:
                m.box((0,9.6,16.1),(7.8,12,1.5),DARK)
                for j in range(5):
                    m.box((0,6.2+j*1.65,17),(6.4,1.53,.55),GRAY,.08)
                caution(m,0,14.4,17,6.6,1.14,6)
                m.box((0,2.2,18.5),(8,2.4,5.1),GRAY,.1,(.47,0,0))
            else:
                m.grille(0,11.4,16.14,9,6.6,7)
                m.box((0,15.5,15.7),(8,.7,1.25),STEEL)
            with frame(m,(0,0,0),(0,pi/6,0)):
                m.box((0,9,17.35),(5.4,16,4.3),WHITE,.16,slope=.67,lean=-2.9)
                m.box((0,4,18.5),(5.8,5.4,4),ARMOR)
                m.strut((0,5.6,19.8),(0,15.9,17.38),.61,GRAY,n=8)
                m.box((0,15.5,17.2),(3,2.5,1.6),TEAM)
                m.box((0,15.5,18.02),(1.8,.51,.21),LIGHT,0)
    radiator(m,(0,19.5,10.2),4.1)
    m.box((0,22,-2),(17,6,15),ARMOR,.19,slope=.76)
    m.box((0,24,-2),(14,4,12),TEAM)
    for s in (-1,1):
        m.box((s*10,20,1),(3.6,2,11),GRAY,.18)
        m.vents(s*10,21.1,1,3,7.5,6)
        for i in (0,1):
            x=s*(1.5+1.52*i)
            m.tube([(x,18,-12),(x,20,-12),(x,21,-11),(x,21,-6)],
                   .61,GOLD if i else GRAY,n=8)
    with frame(m,(0,25,-2)):
        m.disc((0,10,0),3.65,23,DARK,n=12,taper=.63)
        for i in range(4):
            with frame(m,(0,0,0),(0,pi*i/2,0)):
                a=(-6,0,6)
                b=(-3.8,20,3.8)
                m.strut(a,b,.97,WHITE,n=8,brace=True)
                for j in range(3):
                    u=6-j*.73
                    v=u-.73
                    s=(-1)**j
                    m.strut((s*u,j*6.67,u),(-s*v,(j+1)*6.67,v),.46,GRAY,n=8)
                    m.strut((-u,j*6.67,u),(u,j*6.67,u),.46,ARMOR,n=8)
                m.ram((-7,-6,6.2),(-4.98,8,5.2),.8)
                m.box((0,11,5.8),(3.1,9,1.5),WHITE,.14)
                m.box((0,8.35,5.8),(3.3,1.28,1.7),TEAM)
                m.tube([(0,8,5.8),(0,5,5.8),(0,3,4),(0,3,1)],.34,DARK,n=8)
    m.disc((0,44.8,-2),7.25,2,ARMOR,n=12)
    m.disc((0,46,-2),6.7,1.1,TEAM,n=12)
    dish(m.child('ring',(0,46.45,-2)))
    return m


def crane(m):
    """Travelling hoist, supported from a slewing pedestal above the loading bay."""
    m.disc((0,3,0),10,7,ARMOR,n=16,taper=.78)
    m.disc((0,7,0),7.2,2,GOLD)
    m.disc((0,9,0),7.5,2,DARK)
    m.box((0,14,0),(17,11,15),TEAM)
    m.box((9,14.8,4),(7,10,9),WHITE)
    m.box((9,16.1,4),(7.4,4.8,9.4),GLOW)
    m.box((19,21,0),(10,15,14),GRAY)
    m.box((19,24,0),(10.5,3,14.5),DARK)
    for z in (-4,4):
        for y in (18,26):
            m.box((-19,y,z),(81,2.1,2.1),GOLD,.08)
        for i in range(10):
            m.strut((-59+i*8,22+4*(-1)**i,z),(-51+i*8,22-4*(-1)**i,z),.79,NAVY,n=6)
        m.strut((-4,26,z),(0,40,z),1.04,GOLD,n=8)
        m.strut((4,26,z),(0,40,z),1.04,GOLD,n=8)
        m.strut((-57,26,z),(0,40,z),.54,DARK,n=6,brace=True)
        m.strut((17,26,z),(0,40,z),.77,DARK,n=6)
        m.strut((-49,17,z*.66),(-49,3,z*.55),.42,STEEL,n=6)
    for x in (-59,-42,-24,-8,8):
        m.box((x,26,0),(2,2.2,10),GOLD)
    m.box((-49,17,0),(8,5,12),GRAY)
    m.box((-49,3,0),(4,4,6),GOLD)
    m.disc((-49,.8,0),1.5,3.1,DARK,n=12)
    m.box((0,39.7,0),(4,2.4,10),GRAY)
    m.disc((0,41.4,0),1.1,1.7,RED,n=8)


def bridge(m):
    """Control island with a cantilevered gallery and roof-mounted emitter."""
    m.box((0,14,0),(48,39,49),NAVY,.14,slope=.78)
    for s in (-1,1):
        m.box((20*s,16,-10),(9,41,21),WHITE,.23,slope=.8)
        m.box((20*s,16,-10),(9.8,6,21.6),TEAM,.21)
        m.strut((15*s,4,23),(23*s,33,20),2.3,GRAY,n=8)
        m.strut((21*s,4,-22),(23*s,33,-21),1.9,STEEL,n=8)
        m.box((12*s,18,24.3),(7,30,4),GRAY,.17)
        m.box((12*s,21,24.75),(7.3,13,4.5),TEAM)
    m.grille(0,16,24.6,14,16,6)
    # Rear service access to the gallery, clear of the paired recuperators.
    with frame(m,(0,0,-25),(0,pi,0)):
        for s in (-1,1):
            m.grille(11*s,17,.1,11,16,5)
            m.box((3*s,15,1),(1.15,33,2.5),GOLD,.11)
            m.box((11*s,6,.3),(11,4,1.5),GRAY)
        for y in range(3,31,3):
            m.strut((-3,y,1.66),(3,y,1.66),.49,STEEL,n=6)
    m.box((0,33,0),(46,11,53),TEAM,.16,slope=1.24)
    m.box((0,38.5,0),(59,5,54),DARK,.16)
    m.box((0,44,0),(56,8,51),GLOW,.14,slope=1.05)
    for i in (-1,1):
        for x in range(-20,21,8):
            m.box((x,44,i*25.5),(1.23,9,2),DARK,.08,(-.14*i,0,0))
        for z in (-16,-8,0,8,16):
            m.box((28.5*i,44,z),(3,9,1.23),DARK,.08,(0,0,-.14*i))
    m.box((0,49.5,0),(63,6,58),WHITE,.18,slope=.91)
    m.box((0,52,1),(53,3,51),TEAM,.18)
    for x in (-24,24):
        m.vents(x,53.56,0,5,15,8)
        m.disc((x,54,-18),2.7,3,ARMOR,n=12)
        m.disc((x,56,-18),1.3,1.7,RED,n=8)
    m.disc((0,56,0),21,6,ARMOR,n=32,taper=.83)
    m.disc((0,59,0),17.6,2,TEAM,n=32)
    m.disc((0,60.6,0),16.7,1.5,STEEL,n=32)
    defense(m.child('turret',(0,61,0)))


def defense(t):
    """Split yoke with a +Z pulse emitter on a separate elevation pivot."""
    t.disc((0,.6,0),16.1,2.2,DARK,n=32)
    t.box((0,3,-4),(36,5,24),NAVY,.19,slope=.89)
    t.box((0,8,-11.8),(32,9,11),TEAM,.19,slope=.84)
    t.vents(0,12.6,-12,19,7,6)
    with frame(t,(0,8,-17.4),(0,pi,0)):
        t.grille(0,0,0,20,5,11)
    for s in (-1,1):
        x=s*12
        t.loft([(x,9,-16,3.8,4),(x,11,-9,6,8),(x,13,2,6,11),
                (x,15,9,5.6,8.6),(x,16,13,4.4,6.1)],GRAY,16,.5)
        t.box((x,17.4,2),(10.7,13.8,19),TEAM,.2,slope=.9,lean=-3)
        t.box((x,23.7,1),(10.4,2.6,17.5),WHITE,.16,lean=-1)
        t.vents(x,25,-1,7,9,6)
        t.pivot(17.65*s,17,6,5.3,s)
        if s<0:
            t.grille(x,17,13.48,7.6,6.2,6)
        else:
            t.box((x,17,13.5),(6.8,7.4,3.4),ARMOR,.12)
            t.box((x,18.6,15.3),(5.9,2.6,.5),GLOW,.17)
            t.box((x,15.8,15.3),(5.9,1.9,.4),BLACK,.13)
            t.box((x+1.5,15.8,15.6),(2.4,.6,.35),LIGHT,.1)
        t.strut((s*14,4,-10),(s*16,14,0),1.17,ARMOR,n=8)
    p=t.child('pitch',(0,17,6))
    p.disc((0,0,0),4.6,18,DARK,'x',16)
    p.loft([(0,0,-8,4.1,4.8),(0,0,-3,6,6.1),(0,0,4,5.6,5.9),
            (0,0,9,4.7,4.7)],ARMOR,16,.58)
    p.box((0,5.6,.2),(7.8,2.1,11),WHITE,.19)
    caution(p,0,5.7,5.69,5.4,1.2,5)
    lathe(p,[(4.35,8),(4.35,10),(3.35,11.5),(3.35,17),
             (2.6,18.5),(2.6,23)],STEEL,20)
    for i in range(8):
        with frame(p,(0,0,0),(0,0,i*tau/8)):
            p.box((0,3.43,13.9),(1.44,1.18,8.36),DARK,.14)
    for z,r,h,c in ((9,4.6,1.5,NAVY),(10,4.25,.72,GOLD),(18,3.95,1.7,TEAM)):
        p.disc((0,0,z),r,h,c,'z',16)
    slide=p.child('slide',(0,0,0))
    for z,r,h,c in ((22.9,3.54,4.7,ARMOR),(25.4,3.4,1,GRAY),(26,2.57,.44,BLACK),
                    (26.25,1.69,.25,GOLD),(26.4,1.35,.3,DARK),(26.55,.77,.18,RED)):
        slide.disc((0,0,z),r,h,c,'z',16)
    anchor_rim(slide)
    slide.child('muzzle',(0,0,26.7))


def search_array(m):
    """Keep the scanner below the crane and out of the firing animation."""
    m.disc((0,1.8,0),8,4.4,ARMOR,n=12,taper=.78)
    m.disc((0,4,0),6,1.4,GRAY,n=12)
    r=m.child('ring',(0,4.5,0))
    r.disc((0,1,0),5.6,3,DARK,n=16)
    r.box((0,4,0),(8,7,8),TEAM)
    with frame(r,(0,10,0),(-.3,-.45,0)):
        r.box((0,0,0),(34,10,4),GRAY,.22)
        for i in range(8):
            r.box(((i-3.5)*3.86,0,2),(3.7,8.5,1),NAVY,.07)
            r.box(((i-3.5)*3.86,0,2.6),(3.4,7.7,.5),ARMOR,.05)
        for s in (-1,1):
            r.box((s*16.7,0,0),(2,11,5.5),WHITE,.15)
            r.strut((0,0,-5),(s*15,0,-1),1,DARK,n=8)


def powerhouse(m,s):
    m.box((0,25,0),(38,44,106),ARMOR,.2,slope=.77)
    m.box((0,48,0),(35,5,103),DARK,.16)
    m.box((0,51,0),(36,4,103),TEAM,.24)
    m.box((0,54,4),(30,4,38),GRAY,.13)
    radiator(m,(0,57,4),14,s>0)
    m.grille(0,28,53,20,25,8)
    m.box((0,46,52),(20,4,3),GRAY)
    m.box((0,46.1,53.5),(13,1.15,1.1),LIGHT,.08)
    for d in (-1,1):
        m.box((d*11,18,54),(6,30,8),WHITE,.11,slope=.8,lean=-2)
        m.box((d*11,10,55),(7,7,10),TEAM)
        m.disc((11*d,21,57.5),1.53,2,ARMOR,'z',8)
    if s<0:
        with frame(m,(-4,53,38)):
            search_array(m)
    else:
        m.vents(0,53.1,36,18,21,10)
    with frame(m,(0,0,0),(0,s*pi/2,0)):
        for x in (-40,-20,0,20,40):
            m.box((x,26,16.4),(16,40,5),NAVY,.12,slope=.9,lean=-2)
            m.grille(x,32,18.4,14,18,6)
            m.box((x,17,18.2),(14,8,3),GRAY,.15)
        for x in (-30,-10,10,30):
            m.box((x,25,21.2),(6,41,10),WHITE,.13,slope=.65,lean=-5.4)
            m.box((x,13,22.5),(7.5,19,10),GRAY,.17,slope=.87,lean=-1)
            m.box((x,15,22.8),(7.5,6,10),TEAM)
            m.ram((x,16,27),(x,43,20.9),1.68)
        m.box((0,46,17),(93,4,4),GRAY,.05)
        m.box((0,48,18),(89,2,4),TEAM,.05)
    # Paired recuperator stacks with recessed black throat and steel collars.
    for d in (-1,1):
        with frame(m,(7.7*d,52,-33)):
            h=24+d*3
            m.disc((0,h/2,0),7.6,h,GRAY,n=16,taper=.79)
            for y,r,mat in ((5,7.9,ARMOR),(12,7.25,TEAM),(h-2,6.8,DARK)):
                m.disc((0,y,0),r,3,mat,n=16)
            m.disc((0,h,0),5.6,.6,BLACK,n=16)
            m.ring((0,h+1,0),6.3,1.1,3,STEEL,n=20)
            for z in (-3,0,3):
                m.strut((-5.65,h+1,z),(5.65,h+1,z),.57,ARMOR,n=6)
            m.tube([(0,13,6),(0,13,9),(0,11,12),(0,2,12),(0,0,14)],1.15,DARK,n=8)


def citadel():
    m=Surface()
    m.box((0,2.3,-5),(137,6,120),DARK,.14)
    m.box((0,6,-6),(133,5,118),GRAY,.12,slope=.97)
    m.box((0,30,-10),(82,51,96),ARMOR,.14,slope=.87)
    m.box((0,55,-10),(79,5,98),DARK,.12)
    m.box((0,58,-10),(76,4,96),GRAY,.16)
    for s in (-1,1):
        with frame(m,(43*s,0,-4)):
            powerhouse(m,s)
        for z in (-34,-14,6,26):
            m.box((65*s,2.8,z),(13,6.8,12),DARK,.15)
            m.box((65*s,5.5,z),(12,2.3,10),ARMOR,.12)
        with frame(m,(48*s,0,-57),(0,pi,0)):
            m.grille(0,28,0,15,28,7)
            m.box((0,45,1),(14,3,3),TEAM)
    # A roll-up door recessed behind a lintel, with paired tracks and floor guides.
    m.box((0,28,38),(58,45,7),BLACK,.07)
    for i in range(9):
        m.box((0,10.85+4.11*i,42),(46,3.92,1.87),GRAY,.11)
        for x in (-15,0,15):
            m.box((x,10.64+4.11*i,42.89),(13.4,1.58,.66),ARMOR,.08)
    m.box((0,49,42),(60,8,14),TEAM,.1)
    caution(m,0,48,49,43,2.6,16)
    for s in (-1,1):
        m.box((s*24,26,43),(5,42,5),STEEL)
        m.box((s*24,26,45),(3,36,4),DARK)
        m.box((s*25,23,46),(4,9,5),GOLD)
        m.box((s*12,54,40),(23,5,9),WHITE)
        m.box((s*12,54,44.5),(14,1.55,1),DARK,.04)
        m.box((s*12,54,45.1),(10,.8,.4),LIGHT,.06)
    with frame(m,(0,3.17,55.4),(.304,0,0)):
        m.box((0,0,0),(56,4,32),ARMOR,.06)
        for s in (-1,1):
            m.box((s*13,1.8,0),(25,1.21,31),GRAY,.06)
            m.box((s*23,2.6,0),(1.6,.35,30),GOLD,0)
            for i in range(10):
                m.box((s*16,2.41,i*3-14),(10,.23,.85),DARK,0)
    with frame(m,(0,0,-59),(0,pi,0)):
        m.box((0,31,0),(64,52,10),NAVY)
        for x in (-22,0,22):
            m.grille(x,33,5,20,36,8)
            m.box((x,53,5),(19,4,3),TEAM)
    with frame(m,(-9,58,-26)):
        bridge(m)
    with frame(m,(26,59,22),(0,.21,0)):
        crane(m)
    m.vents(-11,60.12,11,23,11,5)
    m.serial(-11,60.3,27,'01',2.1)
    for i in range(3):
        x=19+4.1*i
        m.tube([(x,58,-51),(x,65,-51),(x,68,-47),(x,68,-13),(x,65,-9),(x,57,-9)],
               1.82,GRAY if i else GOLD,n=10)
        for z in (-42,-24,-16):
            m.disc((x,68,z),2.05,1.36,DARK,'z',n=10)
    return m


if __name__=='__main__':
    relay().save('relay')
    citadel().save('citadel')
