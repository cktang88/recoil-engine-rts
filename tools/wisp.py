"""Wisp light tilt-duct scout. Build from the project root with python tools/wisp.py."""
from math import cos, sin, tau
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface


def chine(m, mat, stations, shoulder=.28, rise=.36):
    """Plate a faceted aircraft section from stern to bow.

    Stations describe Z, signed centerline, half beam, keel and roof.
    The shoulder is a proportion of the beam and rise a proportion of depth.
    """
    rings=[]
    for z,x,w,base,roof in stations:
        h=roof-base
        b=min(.27*w,.24*h)
        y=roof-rise*h
        rings.append([(x+u,v,z) for u,v in (
            (w,y),(w,base+b*.8),(w-b,base),(-w+b,base),
            (-w,base+b*.8),(-w,y),(-w+w*shoulder,roof),(w-w*shoulder,roof))])
    m.hull((0,0,0),rings,mat)


def foil(m, s, mat, stations, upright=False):
    """Sweep a folded, beveled airfoil from root to tip. Span, offset, fore, aft, gauge."""
    rings=[]
    for span,lift,nose,tail,g in stations:
        lip=min(.18*(nose-tail),g*1.4)
        outline=[(.5*g,nose-lip),(.16*g,nose),(-.19*g,nose),(-.5*g,nose-lip*.6),
                 (-.5*g,tail+lip),(-.17*g,tail),(.12*g,tail),(.5*g,tail+lip*1.35)]
        if upright:
            ring=[(s*lift+dy,span,z) for dy,z in outline]
        else:
            ring=[(s*span,lift+dy,z) for dy,z in outline][::-s]
        rings.append(ring)
    m.hull((0,0,0),rings,mat)


def turbine(m, r, count, depth, sweep):
    """Pitched, swept fan blades, with a split leading edge and covered roots."""
    for i in range(count):
        a=tau*i/count
        rings=[]
        for t,w,l,angle in ((.12,.4,.02,.1),(.46,.81,.02,.18),(.91,1.,.64,.27),(1.,.87,.84,.32)):
            points=[]
            for side,h in ((1.,.11),(.15,.31),(-.93,.1),(-1.,-.08),(-.3,-.24),(.91,-.13)):
                z=(side*w*.43-sweep*l)*tau*r/count
                y=depth*(h+side*angle)
                points.append((r*t*cos(a)-z*sin(a),y,r*t*sin(a)+z*cos(a)))
            rings.append(points)
        m.hull((0,0,0),rings,STEEL if i%4==0 else GRAY)
    m.disc((0,.11,0),r*.245,.79,DARK,n=20,taper=.82)
    m.disc((0,.53,0),r*.174,.21,GRAY,n=16,taper=.74)
    m.disc((0,.67,0),r*.081,.14,BLACK,n=8)


def duct(p,s):
    # A flat-sided crash cage outside a machined cylindrical throat.
    p.ring((0,-.17,0),5.81,1.33,2.67,DARK,12)
    p.ring((0,.98,0),5.72,1.16,.83,ARMOR,12)
    p.ring((0,1.44,0),4.67,.39,.28,GRAY,36)
    p.ring((0,1.18,0),4.33,.22,.62,STEEL,36)
    p.ring((0,-.38,0),4.71,.59,2.63,BLACK,36)
    p.ring((0,-1.63,0),4.98,.91,.41,ARMOR,24)
    fan=p.child('fan1' if s==-1 else 'fan2',(0,0,0))
    turbine(fan,4.07,17,1.14,.86)
    # Load-bearing cross, fixed above the spinning hub.
    for i in range(4):
        a=tau*i/4+.27
        p.strut((.33*cos(a),1.05,.33*sin(a)),
                (4.64*cos(a),1.24,4.64*sin(a)),.108,ARMOR,n=6)
    p.disc((0,1.09,0),.62,.36,ARMOR,n=12)
    p.disc((0,1.31,0),.35,.16,STEEL,n=6)
    for i in range(12):
        a=(i+.5)*tau/12
        mat=(GRAY,TEAM,TEAM,GRAY,ARMOR,ARMOR,GRAY,ARMOR,DARK,DARK,ARMOR,WHITE)[i]
        # Local +X is reflected on the port duct.
        x,z=s*cos(a),sin(a)
        rot=(0,-s*a,0)
        p.box((x*5.12,1.32,z*5.12),(.92,.66,2.46),mat,.14,rot)
        if i in (0,1,2,4,7,10,11):
            for k in (-1,1):
                pos=(x*5.13+k*.88*z,1.67,z*5.13-k*.88*x)
                p.disc(pos,.126,.07,DARK,n=8,bevel=0)
                p.disc((pos[0],1.715,pos[2]),.069,.05,STEEL,n=6,bevel=0)

    # Structural cheek, replaceable outer runner and recessed forward intake.
    chine(p,ARMOR,[(-7.8,4.28*s,.43,-1.13,.23),(-4.3,5.51*s,1.14,-1.56,1.58),
                   (2.96,5.81*s,.97,-1.46,1.49),(6.44,4.67*s,.72,-.84,.36)])
    chine(p,TEAM,[(-4.44,5.79*s,.78,1.09,1.66),(-2.55,6*s,.83,1.25,1.91),
                  (2.73,6.08*s,.75,1.12,1.79),(4.97,5.36*s,.52,.34,1.06)])
    p.box((s*6.78,.06,-.53),(.53,1.62,6.35),GRAY,.2)
    for i in range(6):
        p.box((s*6.09,1.92,1.9-i*.5),(1.12,.14,.26),DARK,0,(.12,s*.22,0))
    for side in (-1,1):
        p.strut((side*2.42,-.94,4.47),(side*1.19,-1.02,7.27),.27,GRAY,n=8)
    chine(p,GRAY,[(3.56,0,2.9,-1.41,.29),(5.75,s*.25,2.87,-1.37,1.52),
                  (7.56,s*.49,2.18,-.99,.9)])
    chine(p,ARMOR,[(4.46,0,2.26,1.02,1.71),(5.94,.24*s,2.55,.93,1.91),
                   (7.71,.47*s,2.12,.41,1.04)])
    p.grille(.47*s,-.08,7.35,3.78,1.51,8)
    p.box((2.42*s,.22,7.35),(.31,.41,.51),GOLD,.06)
    p.box((6.96*s,.45,1.42),(.23,.37,.83),RED if s<0 else LIGHT,.11)
    # An aft duct with a two-piece lip. Drive.lua tracks this exact nozzle.
    x=s*.37
    chine(p,ARMOR,[(-9.14,x,1.97,-1.64,1.39),(-6.83,x,2.61,-2.06,2.11),
                   (-4.12,0,3.18,-1.41,.73)])
    chine(p,GRAY,[(-8.83,x,1.57,.86,1.93),(-6.69,x,2.34,1.07,2.52),
                  (-5.17,0,2.14,.61,1.41)])
    p.vents(x,2.28,-6.94,2.38,1.92,5)
    for z,r,d,mat in [(-8.91,1.9,.73,DARK),(-9.41,1.73,.58,GRAY),(-9.76,1.54,.27,BLACK),
                      (-9.92,1.24,.11,GLOW),(-10.,.71,.12,LIGHT)]:
        p.disc((x,-.18,z),r,d,mat,'z',24,taper=1.08)
    for i in range(12):
        a=tau*i/12
        p.box((x+1.79*cos(a),-.18+1.79*sin(a),-9.13),(.26,.5,1.41),ARMOR,.08,(0,0,a))
    # Short outriggers give the tilt-duct its broad, split silhouette.
    foil(p,s,ARMOR,[(5.33,-.52,2.,-5.13,1.18),(8.,.39,.14,-7.1,.86),
                     (10.44,1.24,-3.71,-7.83,.43)])
    foil(p,s,TEAM,[(6.39,.54,1.31,-3.12,.53),(8.,.96,-.14,-4.71,.43),
                    (10.4,1.53,-3.91,-6.18,.21)])
    foil(p,s,GRAY,[(6.21,.34,-3.42,-5.58,.48),(8.23,.86,-4.97,-6.73,.33),
                   (10.12,1.45,-6.43,-7.43,.17)])
    p.box((s*10.28,1.31,-5.75),(.52,.77,4.68),DARK,.21)
    p.box((s*10.28,1.33,-3.31),(.29,.38,.29),WHITE,.12)


def fuselage(m):
    # Exposed keel between the two tilt ducts, split armored nose and optics.
    chine(m,DARK,[(-14.22,0,1.7,10.18,12.79),(-7.63,0,3.13,9.6,14.27),
                  (5.29,0,3.74,8.91,14.24),(12.78,0,2.93,9.36,12.27),
                  (15.37,0,2.15,9.65,11.38)])
    chine(m,ARMOR,[(-13.07,0,2.11,11.42,13.52),(-6.86,0,3.36,12.11,15.21),
                   (2.07,0,3.83,11.39,15.78),(6.34,0,3.36,11.77,14.65)],.4,.56)
    chine(m,GRAY,[(4.98,0,3.34,11.21,14.77),(8.89,0,3.28,10.62,13.93),
                  (14.92,0,2.52,10.67,12.09),(15.76,0,2.04,10.77,11.64)])
    # Recessed rectangular cameras under a sacrificial brow.
    m.box((0,10.48,15.44),(3.95,1.35,.72),BLACK,.14)
    for x,w,h,c in [(-1.37,.44,.24,LIGHT),(-.61,.81,.48,GLOW),(.23,.44,.32,GRAY),
                      (1.11,1.04,.24,RED)]:
        m.box((x,10.48,15.86),(w,h,.12),c,.1)
    # Fastened maintenance panel follows the break in the nose armor.
    m.box((0,12.96,11.94),(2.95,.17,4.44),ARMOR,.16,(.297,0,0))
    m.box((0,13.05,11.97),(2.69,.14,4.11),GRAY,.14,(.297,0,0))
    for i in range(3):
        m.box((-.65,13.47-.07*i,10.97+.24*i),(.87,.07,.105),WHITE,0,(.297,0,0))
    for s in (-1,1):
        for z in (-1.59,1.59):
            m.disc((s*1.08,13.15-.306*z,11.97+z),.114,.14,DARK,n=6,bevel=0)
    m.box((0,11.27,15.73),(4.79,.35,1.17),ARMOR,.14)
    chine(m,NAVY,[(1.04,0,2.91,13.87,15.91),(5.47,0,2.59,13.7,15.87),
                  (8.79,0,2.25,12.81,14.03)])
    chine(m,BLACK,[(4.28,0,2.53,14.31,15.89),(5.71,0,2.44,13.93,15.79),
                   (7.97,0,2.19,13.38,14.71)],.31,.74)
    m.box((0,15.26,6.78),(.21,.18,2.8),ARMOR,.09,(.439,0,0))
    m.box((0,16.,4.23),(3.84,.24,.38),GRAY,.12)
    m.hatch(0,15.91,2.33,3.51,2.58,TEAM)
    m.vents(0,15.48,-3.61,3.67,5.65,9)
    m.box((0,15.91,-.58),(4.23,.62,.61),ARMOR,.14)
    m.box((-.84,16.27,-.55),(.61,.21,.32),RED,.07)
    m.serial(0,15.16,-7.24,"17",.27)
    m.vents(0,14.22,-10.67,2.57,3.27,7)
    for s in (-1,1):
        for i in range(3):
            m.box((s*3.32,14.35,1.77+i*.35),(1.22,.18,.18),GRAY,0,(0,-.09*s,-.96*s))
    m.box((0,11.78,-14.12),(3.24,1.84,.81),ARMOR,.22)
    for i in range(5):
        m.box((0,11.12+.32*i,-14.55),(2.7,.19,.34),BLACK,0,(-.25,0,0))
    for s in (-1,1):
        # Individual cheek shields, separated at the service joint.
        chine(m,TEAM,[(4.16,3.04*s,1.33,9.99,14.26),(8.24,3.7*s,1.57,9.67,13.65),
                      (11.13,3.41*s,1.23,9.7,12.86)])
        chine(m,ARMOR,[(11.28,3.46*s,1.2,9.41,12.81),(14.49,2.91*s,.78,9.5,11.78),
                       (15.91,2.52*s,.44,9.87,11.29)])
        m.box((3.74*s,13.83,7.53),(1.32,.32,4.46),GRAY,.12,(.17,.11*s,0))
        for j in range(5):
            m.box((s*(3.61+.053*j),14.19-j*.08,6.11+.47*j),
                  (1.61,.17,.24),DARK,0,(.22,-s*.35,0))
        m.box((s*3.68,13.42,10.),(1.32,.21,.42),GOLD,.05,(.23,0,0))
        m.strut((s*3.,12.,11.77),(s*1.87,12.25,16.41),.092,STEEL,n=8)
        m.strut((s*1.89,12.23,16.32),(s*1.68,12.24,17.17),.06,ARMOR,n=7)
        # A central trunnion and exposed paired control links.
        m.disc((s*3.17,11.58,-1.4),1.79,2.98,ARMOR,'x',20)
        m.disc((s*3.76,11.58,-1.4),1.91,.52,STEEL,'x',20)
        m.ram((s*2.07,11.21,-7.61),(s*5.42,11.51,-5.29),.42)
        m.tube([(s*2.67,13.38,-8.81),(s*3.84,13.47,-7.81),(s*5.44,12.89,-6.21),
                (s*6.08,11.86,-5.81)],.262,BLACK,9)
        # A pair of short, clipped vertical stabilizers flank the tail intake.
        foil(m,s,ARMOR,[(11.47,2.28,-5.68,-13.26,1.19),(15.16,3.28,-7.14,-13.89,.94),
                         (18.86,4.51,-11.83,-15.49,.42)],True)
        foil(m,s,TEAM,[(14.1,3.15,-6.91,-11.62,1.06),(18.06,4.47,-11.09,-14.45,.63)],True)
        foil(m,s,WHITE,[(18.16,4.39,-11.,-15.31,.63),(18.63,4.49,-11.64,-15.42,.52)],True)
        m.strut((s*2.83,14.39,-9.37),(s*3.41,17.09,-15.11),.072,STEEL,n=7)


def payload(m):
    t=m.child('turret',(0,8.77,2))
    t.disc((0,0,0),2.64,1.88,ARMOR,n=24)
    t.disc((0,-.86,0),2.31,.33,STEEL,n=24)
    p=t.child('pitch',(0,-2,0))
    p.box((0,0,0),(4.11,2.76,4.61),DARK,.22)
    for s in (-1,1):
        p.disc((s*1.96,0,0),1.34,.78,GRAY,'x',16)
        p.disc((s*2.39,0,0),.79,.21,ARMOR,'x',12)
        p.disc((s*2.51,0,0),.41,.22,STEEL,'x',6)
        p.box((s*.88,0,3.88),(1.62,1.93,5.22),ARMOR,.18)
        p.disc((s*.81,-.06,7.97),.49,4.24,DARK,'z',12)
        p.disc((s*.81,-.06,9.55),.61,1.23,GRAY,'z',12)
        p.disc((s*.81,-.06,10.16),.42,.12,BLACK,'z',12)
        p.child('muzzle' if s>0 else 'muzzle2',(s*.81,-.06,10.23))


def wisp():
    m=Surface()
    fuselage(m)
    payload(m)
    for i,s in enumerate((-1,1),1):
        pod=m.child('pod'+str(i),(s*8.75,11.58,-1.4))
        duct(pod,s)
    return m


if __name__=='__main__':
    wisp().save('wisp')
