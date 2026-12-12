"""Lance siege crawler. Generate its articulated S3O with python tools/lance.py."""
from math import cos, sin, pi, tau

from bastion import anchor_rim, frame
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface
from titan import plate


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


def lid(m,x,y,z,w,d,mat):
    """Sheet-metal cover with two dogs and a grab handle."""
    m.box((x,y,z),(w,.31,d),DARK,.11)
    m.box((x,y+.17,z),(w-.37,.25,d-.31),mat,.12)
    for s in (-1,1):
        m.box((x+s*(w/2-.62),y+.3,z),(1.09,.3,.74),GRAY,.06)
        m.disc((x+s*(w/2-.62),y+.49,z),.21,.12,STEEL,n=6,bevel=0)
    m.tube([(x-1.02,y+.16,z+.48),(x-.86,y+.72,z+.48),
            (x+.86,y+.72,z+.48),(x+1.02,y+.16,z+.48)],.15,ARMOR,7)


def fender(m,s):
    """Three separate deck modules leave a trench for the jack and piping."""
    x=14.6*s
    m.box((x,10.79,-1.41),(11.32,1.45,37.91),DARK,.12)
    for z,d,h,mat in [(-14.1,12.6,15.53,NAVY),(-1,12.94,13.18,ARMOR),(11.92,12.35,14.96,GRAY)]:
        m.box((x,(11+h)*.5,z),(11.34,h-11,d),mat,.13,slope=.88,lean=-.8)
        m.box((19.94*s,10.55,z),(1.46,4.15,d-.32),ARMOR,.1,(0,0,.15*s))
    m.vents(x,15.59,-14.5,7.21,8.87,9)
    for i in (-1,1):
        m.strut((x+i*3.71,16.02,-19),(x+i*3.71,16.02,-9.73),.22,STEEL,n=8)
    # The forward fenders have separate outside rub rails and inner access panels.
    m.box((x,15.11,8),(9.23,.96,5.81),TEAM,.09)
    m.box((x,15.16,13.48),(9.14,.91,4.8),GRAY,.09)
    m.box((x,13.68,17.68),(9.64,1.51,5.45),WHITE,.13,(.59,0,0))
    lid(m,x-.7*s,15.67,13.16,6.64,4.1,WHITE)
    for z in (8.04,9.41):
        m.box((x-.69*s,15.63,z),(5.09,.16,.42),NAVY,0)
    m.tube([(x+s*3.68,14.62,6),(x+s*3.68,16.41,8.1),
            (x+s*3.68,16.47,15.32),(x+s*3.68,13.76,19.3)],.31,ARMOR,8)
    for j in (-1,1):
        x0=x+j*2.31
        m.box((x0,14.46,18.15),(.61,.46,4.31),GRAY,.04,(.59,0,0))
        m.box((x0,15.39,16.91),(1.16,.45,1.15),ARMOR,.06,(.59,0,0))
        for z in (11.25,17.5):
            m.disc((s*20.63,10.89+j*1.06,z),.33,.34,GRAY,'x',8,bevel=0)
    for z in (-14.2,13.5):
        with frame(m,(s*20.39,11.35,z),(0,s*pi/2,.15*s)):
            m.box((0,.26,0),(5.9,2.34,.96),NAVY,.14)
            m.box((0,.26,.51),(5.22,1.71,.43),BLACK,.09)
            for i in range(-2,3):
                m.box((i*.92,.26,.71),(.44,1.56,.39),GRAY,0,(0,0,.33))
    m.box((x,11.81,19.24),(7.97,2.16,1.92),BLACK,.13)
    m.box((x+s*1.63,11.75,20.22),(3.16,.56,.26),LIGHT,.12)
    m.box((x-s*2.51,11.75,20.22),(1.06,.56,.26),GOLD,.12)
    m.box((x+s*1.63,11.73,20.34),(.19,1.48,.22),ARMOR,0)
    for dx in (-1.17,1.17):
        m.tube([(x+dx,13.07,-9),(x+dx,13.94,-6.71),(x+dx,13.94,3.22),
                (x+dx,13.39,5.64)],.56,BLACK,8)
        for z in (-5.97,2.85):
            m.disc((x+dx,13.94,z),.67,.69,GRAY,'z',10,bevel=0)
    m.box((x,13.52,-20.38),(8.55,3.24,1.25),DARK,.18)
    for j in (-1,1):
        m.disc((x+j*1.96,13.33,-21.32),1.38,1.58,ARMOR,'z',12)
        m.disc((x+j*1.96,13.33,-22.13),1.03,.24,BLACK,'z',12,bevel=0)
    m.box((x+s*3.04,15.01,-20.93),(2.45,.52,.41),RED,.08)
    outrigger(m,s)


def chassis(m):
    plate(m,[(0,3.9,-1,7.28,17.12,2.09),(0,6,0,10.6,21.47,2.22),
             (0,10,.4,10.62,21.87,1.97),(0,13.61,-1,9.3,20,2.21)],DARK)
    for s in (-1,1):
        tread(m,s)
        fender(m,s)
    plate(m,[(0,10,1.5,10.92,21.6,2.77),(0,12.53,.73,10.88,20.86,2.6),
             (0,15.17,-1.2,9.82,19.2,2.1)],ARMOR)
    m.box((0,11.21,21),(18.81,2.83,4.21),GRAY,.13,(.46,0,0))
    m.grille(0,8.32,22.02,11.65,3.23,12)
    for s in (-1,1):
        m.box((s*7.42,8.38,21.13),(3.15,4.54,4.68),ARMOR,.12)
        m.tube([(s*6.69,8.81,22.94),(s*6.57,7.48,24.15),
                (s*8.43,7.48,24.15),(s*8.31,8.81,22.94)],.35,GOLD,8)
        m.box((s*5.15,14.1,18.76),(8.56,1.33,6.49),NAVY,.14,(.48,0,0))
        m.box((s*5.15,15.47,11.37),(8.67,1.22,9.73),GRAY,.13)
        with frame(m,(s*5.15,14.1,18.76),(.48,0,0)):
            m.box((0,.72,0),(7.09,.34,4.91),ARMOR,.12)
            for i in range(-2,3):
                m.box((i*1.28,.91,0),(.81,.36,4.51),GRAY,0)
        # Rear service doors sit directly below the raised turntable.
        with frame(m,(s*4.52,8.29,-21.51),(0,pi,0)):
            m.box((0,0,0),(8.31,6.09,1.61),ARMOR,.14)
            m.box((0,0,.81),(7.14,5.1,.72),GRAY,.09)
            for j in (-1,1):
                m.disc((j*2.75,1.88,1.24),.29,.21,DARK,'z',6,bevel=0)
            m.box((0,.91,1.25),(3.86,.5,.32),WHITE,0)
            m.box((-.71,-.07,1.25),(2.43,.42,.32),ARMOR,0)
    # Asymmetric forward deck. A bolted hatch sits alongside the ventilation bank.
    m.vents(5.15,16.19,11.4,7.23,7.9,8)
    for h,r,mat in [(16.32,3.55,DARK),(16.69,3.27,ARMOR),(16.96,2.91,GRAY)]:
        m.disc((-5.15,h,11.4),r,.52,mat,n=16)
    m.box((-5.15,17.28,11.76),(4,.7,1.36),BLACK,.12)
    m.box((-5.15,17.47,12.39),(3.39,.4,.38),GLOW,.06)
    # A dark gap between deck and turntable gives the swivel room to read.
    for y,r,h,c in [(15.4,10.92,1.87,ARMOR),(16.47,10.18,.82,STEEL),
                    (17.34,9.61,1.17,BLACK),(18.29,10.6,1.13,GRAY)]:
        m.disc((0,y,-5),r,h,c,n=32)
    for i in range(24):
        a=tau*i/24
        m.box((9.61*sin(a),17.29,-5+9.61*cos(a)),(.73,1.05,.7),ARMOR,0,(0,a,0))


def cheek(t,s):
    """Forked carriage with an open centre and externally braced side bearings."""
    x=9.5*s
    t.box((x,2.36,-3.2),(8.78,4.91,24.91),DARK,.15)
    t.box((x,6.85,-4.77),(8.31,9.8,23.7),ARMOR,.17,slope=.93,lean=-1.86)
    # High aft bins and a sloped joint cover form two independent masses.
    t.box((x,7.36,-12.27),(9.46,10.54,12.31),NAVY,.13,slope=.98)
    t.box((x,11.26,-12.27),(9.57,4.7,12.53),TEAM,.11,slope=.91)
    t.box((x,3.3,-12.32),(9.63,1.51,12.69),GRAY,.1)
    t.box((x,9.21,.04),(8.36,5.91,10.78),GRAY,.11,slope=.9,lean=-1.75)
    t.box((x,5.68,5.61),(8.38,4.71,5.37),GRAY,.12,(.49,0,0))
    t.box((x,11.95,-1.14),(7.81,.78,6.73),WHITE,.1)
    t.box((x,10.79,3.9),(7.4,1.38,5.6),WHITE,.1,(.63,0,0))
    for i in range(3):
        t.box((x,11.13-.73*i,4.49+1.01*i),(5.82,.36,.65),ARMOR,0,(.63,0,0))
    t.grille(x,4.03,8.18,6.64,3.01,6)
    # This exposed grab rail spans the shoulder seam above the ram.
    t.tube([(s*12.68,11.14,-16.92),(s*12.68,14.69,-15.63),
            (s*12.68,14.69,-7.98),(s*12.68,11.92,-5.24)],.23,ARMOR,8)
    for i in (0,1):
        t.box((s*14,11.84,-10.52-i*1.21),(1.11,2.02,.53),WHITE,.05)
    if s<0:
        lid(t,x,12.43,-1.5,6.76,5,GRAY)
    # Flush steel hinge and an angled piston leading to the rear cassette.
    with frame(t,(s*13.39,7.02,0),(0,s*pi/2,0)):
        for z,r,d,c in [(0,4.41,1.64,DARK),(.93,3.94,.72,GRAY),
                        (1.47,3.41,.62,ARMOR),(1.85,1.98,.51,NAVY),(2.23,1.15,.43,STEEL)]:
            t.disc((0,0,z),r,d,c,'z',16)
        for i in range(8):
            a=tau*i/8
            t.disc((2.71*sin(a),2.71*cos(a),1.83),.29,.25,STEEL,'z',6,bevel=0)
    t.box((s*14.68,7.3,-12.14),(1.86,8.11,9.39),ARMOR,.15)
    t.ram((s*15.64,9.48,-15.1),(s*15.71,5.92,-3.23),1.03)
    for j in (0,1):
        t.tube([(s*13.75,3.93+j,-14.86),(s*15.99,3.19+j,-12.43),
                (s*16.19,2.56+j,-6.94),(s*14.1,4.13+j,-2.92)],.4,BLACK,8)
    t.box((x,7.83,-18.61),(7.56,8.66,1.54),DARK,.12)
    for i in range(7):
        t.box((x,4.54+i*1.11,-19.46),(6.41,.57,.82),GRAY,0,(-.36,0,0))
    t.box((x,3.19,-19.24),(6.42,.61,.82),GOLD,0)


def instruments(t):
    # Twin whip aerials and a rotating rectangular sight on the left bin.
    x=-9.5
    t.disc((x,13.94,-10.39),3.2,1.28,DARK,n=18)
    t.disc((x,14.78,-10.39),2.82,.81,STEEL,n=16)
    t.box((x,16.47,-10.39),(6.43,3.36,5.57),ARMOR,.14)
    t.box((x,16.45,-7.53),(5.73,2.35,.78),BLACK,.11)
    t.box((x+.74,16.45,-7.06),(3.5,.99,.23),GLOW,.09)
    t.box((x-1.98,16.45,-7.06),(.61,.99,.23),RED,.09)
    t.box((x,18.17,-10.16),(6.52,.65,5.86),GRAY,.12)
    t.box((x,18.48,-10.23),(3.97,.31,3.63),ARMOR,.11)
    for i in (-1,1):
        t.box((x,18.67,-10.24+.63*i),(3.75,.24,.61),GRAY,.04)
    for i in (0,1):
        x=7.06+i*1.88
        t.disc((x,14.11,-16.22),.72,1.96,DARK,n=10)
        t.strut((x,14.1,-16.22),(x,21.23-2*i,-17.42),.21,BLACK,.52,8,brace=True)
    t.vents(10.27,13.65,-10.47,5.6,6.57,7)
    t.serial(9.47,12.36,-1.15,'04',.65)


def projector(p):
    """Segmented linear emitter carried on the moving pitch piece."""
    # A deep central spine remains visible in the gap between the cheek plates.
    p.box((0,0,-1.17),(9.67,8.29,18.71),DARK,.13)
    p.box((0,2.96,-1.81),(8.91,4.82,15.34),GRAY,.12,slope=.86)
    p.vents(0,5.41,-1.83,6.8,11.56,10)
    p.box((0,0,8.18),(10.24,9.46,5.41),ARMOR,.23)
    for z,r,h,c in [(11,4.55,1.41,GRAY),(12.07,3.92,1.02,BLACK),
                    (12.74,3.61,1.03,STEEL),(13.39,3.37,.73,DARK)]:
        p.disc((0,0,z),r,h,c,'z',16)
    # Long team-painted sleeve with dark windows on the side and thin raised rails.
    with frame(p,(0,0,0),(pi/2,0,0)):
        plate(p,[(0,13.38,0,3.15,2.95,1.18),(0,14.03,0,3.48,3.24,1.34),
                 (0,21.92,0,3.48,3.24,1.34),(0,24.6,0,2.65,2.53,1.09),
                 (0,31.76,0,2.65,2.53,1.09),(0,32.14,0,2.33,2.28,.97)],TEAM)
    for s in (-1,1):
        p.box((s*3.46,0,18.19),(.47,3.49,6.46),BLACK,.12)
        for j in range(5):
            p.box((s*3.74,0,15.76+j*1.21),(.46,3.24,.54),GRAY,0,(.21,0,0))
        p.box((s*2.61,0,27.93),(.45,2.53,6.58),ARMOR,.14)
        p.box((s*2.86,0,27.93),(.21,.57,6.13),STEEL,0)
        p.box((s*1.49,3.24,18.13),(.51,.57,7.61),GRAY,.05)
        p.tube([(s*3.91,-2.9,8.36),(s*3.21,-2.89,12.22),
                (s*2.36,-2.96,18.74),(s*1.92,-2.02,24.72)],.41,DARK,8)
    p.box((0,3.21,18.13),(1.98,.49,7.61),ARMOR,.14)
    for z in (25.26,26.69):
        p.box((0,2.56,z),(3.27,.16,.74),WHITE,0)
    # Exposed dark segment and stepped, clipped end cap keep the tip distinct
    # from the long painted section even at the far detail level.
    p.disc((0,0,32.29),2.79,1.35,ARMOR,'z',16)
    p.disc((0,0,33.47),2.35,1.27,STEEL,'z',16)
    slide=p.child("slide",(0,0,0))
    for z,r,h,c in [(38.41,1.94,9.41,DARK),(35.31,2.06,.71,GRAY),
                    (41.84,2.46,1.24,GRAY)]:
        slide.disc((0,0,z),r,h,c,'z',16)
    slide.box((0,0,44.97),(5.3,5.21,5.52),ARMOR,.18,lean=-.63)
    slide.disc((0,0,47.49),2.05,.61,DARK,'z',16)
    slide.disc((0,0,47.77),1.42,.18,BLACK,'z',14,bevel=0)
    for s in (-1,1):
        for j in (0,1,2):
            slide.box((s*2.6,0,43.39+1.27*j),(.34,2.79,.73),BLACK,0,(.18,0,0))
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
    instruments(t)
    projector(t.child("pitch",(0,7,0)))
    return m


if __name__ == '__main__':
    lance().save('lance')
