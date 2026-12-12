"""Lance siege crawler. Generate its articulated S3O with python tools/lance.py."""
from math import cos, sin, pi, tau

from bastion import anchor_rim, frame
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface
from needle import shell


def tread(m, s):
    """Continuous track, with the tensioners above a smaller row of bogies."""
    x = 14.4*s
    for z in (-12,0,12):
        m.strut((s*6,6,z),(x,5,z),1.64,GRAY,n=10)
    m.box((x,5.3,0),(7.4,6.86,33),BLACK,.14)
    for z in (-17,-11,-5.5,0,5.5,11,17):
        end = abs(z)==17
        y,r = (5.04,3.78) if end else (3.75,2.62)
        m.disc((x,y,z),r,8,BLACK,'x',16,bevel=0)
        for dx,rad,w,c in [(3.92,.89,.62,ARMOR),(4.25,.7,.4,GRAY),
                           (4.5,.49,.25,DARK),(4.66,.28,.28,STEEL)]:
            m.disc((x+s*dx,y,z),rad*r,w,c,'x',12,bevel=0)
        if end:
            for i in range(8):
                a = tau*i/8
                m.disc((x+s*4.76,y+1.95*sin(a),z+1.95*cos(a)),.22,.5,BLACK,'x',6,bevel=0)
            m.disc((x+s*4.86,y,z),.71,.34,STEEL,'x',10,bevel=0)

    # One shoe per section of the tangent spans and return arcs.
    for k in (-1,1):
        for i in range(24):
            if i<17:
                a = 0 if k>0 else pi
                y,z = 5.04-k*4.33,(i-8)*2
            else:
                a = (i-16.5)*pi/7*k
                y,z = 5.04-4.33*cos(a),k*17+4.33*sin(a)
            rot = (-a,0,0)
            m.box((x,y,z),(9.55,1.02,1.95),DARK,0,rot)
            for half in (-1,1):
                m.box((x+half*2.14,y-.59*cos(a),z+.59*sin(a)),
                      (3.91,.29,1.53),ARMOR,0,rot)
            m.disc((x+s*4.76,y,z),.42,.29,GRAY,'x',6,bevel=0)
            m.box((x,y-.76*cos(a),z+.76*sin(a)),(8.8,.13,.34),GRAY,0,rot)


def outrigger(m,s):
    """A folded stabilizer spans the gap between the two fenders."""
    with frame(m,(20.96*s,10.6,-1),(0,s*pi/2,0)):
        # Local Z points outboard. Leave the rod and pivots visible from above.
        m.box((0,0,-1.6),(13.5,2.6,2.8),DARK,.14)
        for j in (-1,1):
            m.box((j*5.3,.1,0),(3.47,4,2.02),ARMOR,.19)
            m.disc((j*5.3,.1,1.1),1.51,.62,DARK,'z',12)
            m.disc((j*5.3,.1,1.54),.88,.45,STEEL,'z',8,bevel=0)
        m.ram((-5.33,.8,.77),(5.43,-.67,.77),.74)
        m.box((5.42,-1.32,.04),(5.24,6.41,1.45),GRAY,.13,(0,0,-.21))
        m.box((6.64,-4.24,.14),(6.6,1.44,3.94),DARK,.11,(0,0,.31))
        for j in (-1,0,1):
            m.box((6.7+1.86*j,-4.43+.6*j,.14),(.83,1.65,4.23),ARMOR,.08,(0,0,.31))


def fender(m,s):
    """Deep separate prows cantilever over the ends of the return tracks."""
    x=14.4*s
    m.box((x,10.4,-1),(11.38,1.2,37.9),DARK,.15)
    m.loft([(x,12.3,-22,4.1,1.54),(x,12.8,-20.3,5.88,2.4),
            (x,13.1,-15,6.1,2.68),(x,12.7,-8.6,5.6,2.21),
            (x,12.1,-7,5,1.43)],NAVY,20,.3)
    m.vents(x,15.67,-15.6,8.65,8.11,9)
    for i in (-1,1):
        dx=x+i*2.25
        m.disc((dx,12.37,-21.94),1.7,1.61,ARMOR,'z',16)
        m.disc((dx,12.37,-22.84),1.23,.32,BLACK,'z',16)
        m.tube([(dx,10.82,-9),(dx,12.74,-7.6),(dx,12.74,5.36),
                (dx,11.48,7.61)],.58,BLACK,10)
        for z in (-6.2,3.7):
            m.disc((dx,12.74,z),.72,.87,STEEL,'z',10)
    m.box((x,14.46,-21.69),(6.75,.47,.41),RED,.05)
    # A thin dark ledge separates the armored hood from the inclined chin.
    m.loft([(x,11.9,3,4.55,1.78),(x,11.71,7,5.8,2.38),
            (x,10.6,17,6.61,3.6),(13*s,10.98,23.5,5.83,3.28),
            (12*s,11.89,27,3.89,1.84),(11.8*s,12,27.19,3.48,1.51)],ARMOR,24,.42)
    m.loft([(x,13.3,4,4.16,1.71),(x,14.1,9,5.78,2.27),
            (x,14.1,15,6.31,2.14),(13*s,13.78,22.61,5.68,1.81),
            (12*s,12.94,26.7,3.9,1.08)],TEAM,24,.32)
    m.loft([(x,15.81,6,3.47,.34),(x,16.35,8,4.11,.69),
            (x,16.53,13,4.64,.74),(13*s,15.49,21.68,3.6,.49),
            (12*s,14.38,25.14,2.31,.18)],WHITE,20,.37)
    for i in (-1,1):
        m.tube([(x+i*4.18,16.06,9.7),(x+i*4.18,17.79,10.68),
                (x+i*4.18,17.62,14.37),(x+i*4.18,16.1,15.4)],.21,ARMOR,8)
    with frame(m,(x,17.12,11.68)):
        m.hatch(0,0,0,6.56,7.46,ARMOR)
        m.serial(0,.53,0,'04',.52)
    with frame(m,(13.4*s,16.44,19.64),(.14,-s*.15,0)):
        for z in (-.7,.7):
            m.box((0,0,z),(6.41,.23,.73),TEAM,.06)
    with frame(m,(12.85*s,15.14,23.45),(.39,-.19*s,0)):
        m.box((0,0,0),(5.36,.38,3.86),ARMOR,.1)
        for i in range(4):
            m.box((0,.28,-1.22+i*.79),(4.67,.28,.42),GRAY,0,(.2,0,0))
    with frame(m,(12*s,12.11,27.09),(0,-.19*s,0)):
        m.box((0,0,0),(7.63,1.7,.85),BLACK,.17)
        m.box((0,0,.44),(5.49,.47,.18),LIGHT,.1)
        m.box((s*2.87,0,.52),(1.13,.56,.25),GOLD,.08)
    with frame(m,(20.49*s,11.31,16.68),(0,s*pi/2,0)):
        m.box((0,0,0),(11.73,4.63,1.32),DARK,.12)
        m.grille(0,0,.79,10.61,4.44,9)
    outrigger(m,s)


def chassis(m):
    m.loft([(0,8,-21.55,8,3.96),(0,8,-18.3,11.4,5.38),
            (0,8.4,1,10.73,5.68),(0,8.6,14.3,10.21,4.82),
            (0,8.4,17.8,8.46,2.77)],DARK,24,.39)
    for s in (-1,1):
        tread(m,s)
        fender(m,s)
        m.tube([(s*6,8.81,17.64),(s*6,7.48,19.24),
                (s*7.76,7.48,19.24),(s*7.76,8.81,17.64)],.37,GOLD,8)
        with frame(m,(s*4.11,8.29,-21.64),(0,pi,0)):
            m.grille(0,0,0,7.69,4.42,6)
    m.grille(0,9.23,17.67,10.75,3.92,12)
    # Recessed optical visor between the long track guards.
    m.loft([(0,12,-18.69,8.83,2.06),(0,13,-12,10.31,2.8),
            (0,13.71,5.6,9.48,2.69),(0,13.79,11.44,7,2.3),
            (0,12.5,15.84,5.36,1.54)],ARMOR,22,.47)
    m.vents(0,16.1,8.63,10.27,5.94,7)
    with frame(m,(0,13.61,15.25),(.4,0,0)):
        m.box((0,0,0),(9.37,2.97,1.58),BLACK,.16)
        m.box((0,0,.86),(7.85,1.47,.17),GLOW,.12)
        for s in (-1,1):
            m.box((s*2.78,0,.98),(.42,2.82,.24),GRAY,0)
    for y,r,h,c in [(15.4,10.92,1.87,ARMOR),(16.47,10.18,.82,STEEL),
                    (17.34,9.61,1.17,BLACK),(18.29,10.6,1.13,GRAY)]:
        m.disc((0,y,-5),r,h,c,n=32)
    for i in range(24):
        a=tau*i/24
        m.box((9.61*sin(a),17.29,-5+9.61*cos(a)),(.73,1.05,.7),ARMOR,0,(0,a,0))


def cheek(t,s):
    """An oversized exposed journal under a tapering split temple."""
    x=10.63*s
    t.loft([(x,4.83,-18,4.26,3.41),(x,6.63,-12.54,5.48,5.04),
            (x,6.67,-3,5.1,6.6),(x,6.61,2.71,5.11,5.61),
            (8*s,4.33,12.3,2.97,2.31)],ARMOR,24,.39)
    # Rising rear counterweights carry the radiator faces clear of the hull.
    shell(t,[(12.4*s,10.5,-21,3.87,2.65,1.57),(12.28*s,10.5,-19,5,4.42,1.7),
             (11.4*s,10.48,-12,5.62,5.1,1.69),(10.34*s,11.6,-4.54,4.86,2.76,1.6),
             (10*s,11.7,1.37,3.15,1.41,.91)],NAVY)
    with frame(t,(s*16.98,10.36,-13.2),(0,s*pi/2-.1*s,0)):
        t.box((0,0,0),(11.18,7.12,.87),BLACK,.16)
        for i in range(9):
            t.box((i*1.16-4.64,0,.52),(.69,6.77,1),GRAY,.08,(0,0,.17))
        t.box((0,-3.46,.79),(11.24,.62,.82),TEAM,.08)
    with frame(t,(11.88*s,15.34,-13),(.06,-.15*s,0)):
        t.vents(0,0,0,7.6,9.48,10)
        for dx in (-4.14,4.14):
            t.strut((dx,.23,-5),(dx,.23,5),.22,STEEL,n=8)
    with frame(t,(12.44*s,10.67,-21),(0,pi,0)):
        t.grille(0,0,0,7.46,4.76,6)
        t.box((0,2.16,.63),(6,.33,.46),GOLD,0)
    # Concentric drive rings break up the slab side. Two arms cradle each.
    for dx,rad,thick,mat in [(5.2,6.22,2.74,DARK),(6.63,5.79,.8,GRAY),
            (7,4.7,.55,BLACK),(7.23,3.87,.72,ARMOR),(7.72,2.24,.54,STEEL),
            (8.08,1.88,.39,DARK)]:
        t.disc((x+s*dx,6.72,0),rad,thick,mat,'x',24)
    for i in range(10):
        a=i*tau/10
        t.disc((x+s*7.18,6.72+5.16*cos(a),5.16*sin(a)),.25,.46,ARMOR,'x',8)
    t.ram((s*16.92,3.26,-15.7),(s*17.3,5.1,-4),.91)
    t.tube([(s*15,11.2,-15),(s*17.5,10,-11),(s*17.38,9,-6.55),
            (s*16.37,7.33,-4.68)],.46,BLACK,10)
    shell(t,[(x,12.34,-5.74,4.33,1.69,1.02),(x,12.26,-2,5.1,2.18,1.56),
             (x,11.53,3,5.07,2.44,1.58),(s*9.66,8.68,10,4.14,2.21,1.45),
             (s*8.8,5.34,14.64,2.74,.77,.52)],TEAM)
    # Journal cap with a separate inclined cover and exposed sealing strip.
    with frame(t,(x,12.48,6.34),(.41,-s*.09,0)):
        t.box((0,0,0),(7.18,.87,7.73),DARK,.13)
        t.box((0,.51,0),(6.94,.78,7.21),WHITE,.16)
        for i in (-1,1):
            for j in (-1,1):
                t.disc((2.53*i,.96,j*2.82),.24,.16,ARMOR,n=8,bevel=0)
        t.tube([(-1.72,.91,.13),(-1.52,1.58,.13),(1.52,1.58,.13),
                (1.72,.91,.13)],.22,GOLD,8)
    with frame(t,(9.1*s,8.64,12.27),(.79,-s*.12,0)):
        t.box((0,0,0),(5.87,.71,5.19),GRAY,.12)
        t.box((0,.39,0),(4.36,.32,2.64),BLACK,.08)
        for i in (-1,1):
            t.box((i*.91,.57,0),(1.51,.37,1.31),GLOW,.07)
    if s>0:
        for i in (0,1):
            a=(s*(14.51-1.72*i),14.62,-18.45)
            t.disc(a,.61,1.78,NAVY,n=10)
            t.strut(a,(a[0],21.34-2*i,-20.62),.19,STEEL,.52,8,brace=True)
    else:
        t.disc((x,14.2,-2.27),2.93,1.73,DARK,n=20)
        t.box((x,15.48,-2.17),(4.93,2.34,4.73),ARMOR,.14,lean=-.82)
        t.box((x,15.51,-.08),(3.96,.99,.42),GLOW,.13)


def projector(p):
    p.loft([(0,0,-13.31,3.93,3.35),(0,.63,-11.4,4.91,4.39),
            (0,.95,0,5.13,5.97),(0,.37,9.48,5.25,5.11),
            (0,0,13,4.26,4.08)],DARK,28,.43)
    p.vents(0,6.74,.33,7.96,7.54,8)
    for z,r,h,c in [(11,4.87,1.41,GRAY),(12.07,4.53,1.02,BLACK),
                    (12.74,4.48,1.03,STEEL),(13.39,4.12,.73,DARK)]:
        p.disc((0,0,z),r,h,c,'z',24)
    p.loft([(0,0,13.3,4.21,4.13),(0,.11,15.1,4.6,4.58),
            (0,.4,20.7,4.24,4.07),(0,.21,26.66,3.6,3.36),
            (0,0,31.87,2.78,2.73)],ARMOR,24,.72)
    for s in (-1,1):
        with frame(p,(s*4.36,.24,19.59),(0,-s*.08,0)):
            p.box((0,0,0),(.71,4.73,10.63),BLACK,.11)
            for i in range(8):
                p.box((s*.39,0,-4.29+i*1.23),(.39,4.04,.59),GRAY,0,(.26,0,0))
        p.tube([(s*3.91,-2.9,8.36),(s*4.04,-3.37,12.22),
                (s*3.47,-3.54,21.74),(s*2.04,-2.02,31.72)],.42,DARK,8)
        p.strut((s*1.77,4.81,13.94),(s*1.41,3.36,28.53),.32,ARMOR,n=10)
    for z in (25.26,26.69):
        p.box((0,3.76-.15*(z-25.26),z),(3.92,.27,.76),WHITE,.12,(.15,0,0))
    for s in (-1,1):
        with frame(p,(s*3.54,.28,27.51),(0,-s*.15,0)):
            p.box((0,0,0),(.73,3.51,7.67),BLACK,.11)
            for i in range(7):
                p.box((s*.41,.11,-3.08+i*1.03),(.43,3.12,.51),STEEL,0,(.17,0,0))
        p.strut((s*1.39,3.35,28.48),(s*1.11,2.65,32.16),.32,ARMOR,n=10)
    p.disc((0,0,32.29),2.79,1.35,ARMOR,'z',16)
    p.disc((0,0,33.47),2.35,1.27,STEEL,'z',16)
    slide=p.child("slide",(0,0,0))
    for z,r,h,c in [(38.41,1.94,9.41,DARK),(35.31,2.06,.71,GRAY),
                    (41.84,2.46,1.24,GRAY)]:
        slide.disc((0,0,z),r,h,c,'z',16)
    for z,r,h,c in [(44.17,2.27,4.81,GRAY),(46.21,2.49,1.51,ARMOR),
                    (47.29,2.31,.97,STEEL),(47.77,2.11,.18,DARK)]:
        slide.disc((0,0,z),r,h,c,'z',28)
    for i in range(8):
        a=i*pi/4
        slide.strut((1.97*sin(a),1.97*cos(a),36.4),
                    (1.97*sin(a),1.97*cos(a),41.67),.21,ARMOR,n=8)
    slide.disc((0,0,47.81),1.74,.11,BLACK,'z',26,bevel=0)
    anchor_rim(slide)
    slide.child("muzzle",(0,0,47.9))


def lance():
    m=Surface()
    chassis(m)
    t=m.child("turret",(0,19,-5))
    t.disc((0,.27,0),10.19,1.41,ARMOR,n=32)
    t.box((0,1.06,-4.17),(26.18,2.44,19.66),DARK,.15)
    for s in (-1,1):
        cheek(t,s)
    projector(t.child("pitch",(0,7,0)))
    return m


if __name__ == '__main__':
    lance().save('lance')
