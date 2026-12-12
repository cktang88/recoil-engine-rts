"""Open assembly works with a travelling bridge crane and an extraction fan.

The clear lane runs along +Z. The gantry rests at rail height and has room
to travel twelve units each way without hitting the rear control gallery.
"""
from math import pi

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from .surface import Surface
    from .bastion import frame
    from .depots import caution, radiator
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from surface import Surface
    from bastion import frame
    from depots import caution, radiator


def apron(m):
    """Recessed twin conveyor beds, inspection covers and a ribbed exit ramp."""
    m.box((0,1,-7),(119,6,113),DARK,.11)
    m.box((0,4,-6),(117,3,111),ARMOR,.1)
    m.box((0,5.6,10),(61,1.06,77),DARK,.06)
    for i in range(7):
        z=-21+10.6*i
        m.box((0,6.3,z),(20,.72,10.1),GRAY,.05)
        for s in (-1,1):
            m.box((s*8.6,6.68,z+3),(.74,.16,2.66),DARK,0)
    for s in (-1,1):
        m.box((s*17,6.25,10),(13.3,.54,76),BLACK,0)
        for i in range(22):
            z=-26+3.4*i
            m.disc((17*s,6,z),1.32,10.5,ARMOR,'x',10,bevel=0)
            m.box((17*s,7.33,z),(8.2,.17,.54),STEEL,0)
        for x in (11.27,22.76):
            m.box((x*s,6.83,10),(1.1,.87,76),GRAY,0)
        m.box((s*25.1,6.44,10),(1.13,.47,75),GOLD,0)
        for z in (-16,4,24,41):
            m.box((s*26.8,6.65,z),(.84,.74,6.87),LIGHT,0)
        # Rising buttresses and marked maintenance access at the bay mouth.
        m.box((s*33,6.32,46),(13,6,9),NAVY,.16,slope=.8,lean=-1.86)
        m.box((s*32,9.34,45),(9,.51,5),GRAY,.07)
    with frame(m,(0,2.05,55.24),(.349,0,0)):
        m.box((0,0,0),(58,4,23),ARMOR,.07)
        for s in (-1,1):
            m.box((s*13.12,2.13,0),(25.6,.89,22.5),GRAY,.05)
            m.box((s*25,2.66,0),(1.28,.26,22),GOLD,0)
            for i in range(7):
                m.box((s*16,2.67,-9.5+i*3.14),(12.91,.39,1.36),DARK,0)
            for z in (-7,0,7):
                m.box((s*3.03,2.72,z),(6.96,.32,1.4),WHITE,0,(0,s*.53,0))


def cabin(m):
    """Rear parts store and a cantilevered, glazed production office."""
    m.box((0,21,-44),(108,40,36),ARMOR,.08)
    m.box((0,40,-44),(107,4,36),DARK,.08)
    m.box((0,42,-44),(104,3,35),TEAM,.1)
    m.box((0,22,-25),(53,35,5),DARK,.08)
    for i in range(7):
        m.box((0,8.6+i*4,-22),(43,3.73,1.55),GRAY,.07)
        for x in (-14,0,14):
            m.box((x,8.43+i*4,-21.1),(12.5,1.71,.51),NAVY,0)
    m.box((0,36,-23),(54,6.12,7),TEAM,.07)
    caution(m,0,35.7,-19.45,43,2.52,16)
    for s in (-1,1):
        m.box((s*23,20,-21),(3,29,3),ARMOR,.1)
        m.box((s*23,21,-19.26),(1.57,21,.88),STEEL,.04)
        m.box((s*23,12,-18.9),(2.35,7,1.54),GOLD,.07)
    # Three equipment bays on the rear facade.
    with frame(m,(0,0,-62),(0,pi,0)):
        m.box((0,42,.45),(96,3,2.4),TEAM,.06)
        for x in (-39,-20,0,20,39):
            m.box((x,19,0),(18,34,2.1),NAVY,.08)
            m.grille(x,22,1.16,15,15,7)
            m.box((x,9,1.58),(13,4,1),GRAY,.1)
            m.box((x,33,1.57),(13,3,1.32),TEAM,.06)
    with frame(m,(-10,43,-39)):
        m.box((0,1.5,0),(37,7,29),ARMOR,.15)
        m.box((0,5.11,0),(42,2.36,31),GRAY,.15)
        m.box((0,10,0),(39,8.91,28),GLOW,.11,slope=1.05)
        for s in (-1,1):
            for x in (-14,-7,0,7,14):
                m.box((x,10,14*s),(1.1,9.16,1.67),DARK,0)
            for z in (-8,0,8):
                m.box((s*19.67,10,z),(1.98,9.16,1.1),DARK,0,(0,0,-s*.1))
        m.box((0,15,0),(44,3.8,32),WHITE,.13,slope=.91)
        m.box((0,17,0),(40,2.6,30),TEAM,.13,slope=.95)
        m.serial(-6,18.36,0,'04',1.99)
        m.vents(10,18.3,-2,11,15,7)
        m.hatch(10,18.44,9,10,5,GRAY)
        m.disc((-15,19,-8),1.88,2.7,ARMOR,n=10)
        m.strut((-15,20,-8),(-15,33,-8),.94,STEEL,.38,8,brace=True)
        m.disc((-15,33,-8),.73,1.56,RED,n=8)
        for y in (23,27):
            m.box((-15,y,-8),(6.8,.64,.85),GRAY,0)
        # Narrow service balcony facing the line.
        m.box((0,3.86,16),(35,1.61,6),DARK,.08)
        for x in (-16,-8,0,8,16):
            m.box((x,6.7,18.6),(.49,4.63,.51),GRAY,0)
        for y in (7.01,8.96):
            m.box((0,y,18.6),(33.06,.39,.41),GOLD,0)


def extraction(m):
    """Roof fan opposite a pair of tapered furnace flues with shared plumbing."""
    m.box((-44,42,-43),(32,6,36),GRAY,.11)
    m.box((-44,45,-43),(31,2.34,34),TEAM,.15)
    radiator(m,(-44,46.32,-43),13.55)
    m.children[-1].name='fan'
    m.box((36,43,-43),(42,7,35),GRAY,.12)
    m.box((36,46.4,-43),(40,3,33),TEAM,.09)
    for i in range(2):
        h=31-i*7
        with frame(m,(29+i*17,47.4,-45)):
            m.disc((0,h*.5,0),7.72,h,GRAY,n=16,taper=.81)
            for y,r,w,mat in [(1,8.29,4.62,DARK),(5,8,4,WHITE),
                              (10,7.91,4.5,TEAM),(h-3.8,7.08,2.8,ARMOR)]:
                m.disc((0,y,0),r,w,mat,n=16)
            m.disc((0,h+.11,0),6.08,.5,BLACK,n=16)
            m.ring((0,h+.48,0),6.71,1.17,2.81,STEEL,n=24)
            for z in (-3,0,3):
                m.strut((-5.7,h+1.18,z),(5.7,h+1.18,z),.58,DARK,n=6)
            m.tube([(0,15,5),(0,15,8.1),(0,13,10.6),(0,3,10.6),
                    (0,1,12.5),(0,1,16),(0,-3,19)],1.57,ARMOR,n=10)
            m.disc((0,6,10.6),1.94,2,STEEL,n=10)
            m.disc((0,10,10.6),1.94,2,GOLD,n=10)
    for i in range(3):
        x=12.4+i*2.51
        m.tube([(x,43,-29),(x,50,-29),(x,52,-32),
                (x,52,-53),(x,49,-56),(x,44,-56)],.95,GRAY if i else GOLD,n=8)
        for z in (-35,-51):
            m.disc((x,52,z),1.26,1,DARK,'z',n=8)


def railhouse(m,s):
    """Side spine carrying a rail, reinforced outer panels and an end tower."""
    m.box((s*43,21,5),(28,38,89),ARMOR,.12,slope=.87)
    m.box((s*43,39,7),(29,5,84),DARK,.1)
    m.box((s*43,42,7),(29,4,83),TEAM,.11)
    for z in (-13,8,29):
        m.box((s*48,44.14,z),(13,1.05,19),NAVY,.09)
        if z==8:
            m.hatch(s*48,44.76,z,11,15,GRAY)
        else:
            m.vents(s*48,44.71,z,10,13,7)
    # Outside wall is split into equipment cassettes by braced ribs.
    for z in (-48,-27,-6,15,36):
        with frame(m,(s*54,0,z),(0,s*pi/2,0)):
            m.box((0,22,.59),(18.95,33,5),NAVY,.11,slope=.91)
            m.box((0,32,3.14),(15.5,8,1.69),TEAM,.09)
            m.grille(0,20,3.29,14,13,6)
            m.box((0,8,3.1),(15,5.5,2.49),GRAY,.09)
    for z in (-37.5,-16.5,4.5,25.5):
        with frame(m,(s*55,0,z),(0,s*pi/2,0)):
            m.box((0,21,1.91),(6,39,7.73),GRAY,.17,slope=.64,lean=-4)
            m.box((0,6,3),(9,11,8.7),ARMOR,.15,slope=.78)
            m.box((0,12,4.29),(5.77,5.24,5.28),TEAM,.09)
            m.ram((0,13,6.48),(0,38,2.11),1.29)
    # Inner guide lamps sit on the line of the clearance wall.
    for z in (-9,10,29):
        m.box((s*30,22,z),(4.52,34,15.7),NAVY,.08)
        m.box((s*27.42,28,z),(1.37,3.05,12),ARMOR,.1)
        m.box((s*26.64,28,z),(.44,1.31,8.81),LIGHT,0)
        m.box((s*27.46,14,z),(1.84,9.41,6.8),GRAY,.11)
        m.box((s*26.43,13,z),(.49,3,7),GOLD,0)
    # Continuous I-beam and polished running surface under the travelling bogies.
    for y,w,h,mat in [(45.2,8,3.04,GRAY),(48.1,3.69,5,ARMOR),(50.4,6.62,1.25,STEEL)]:
        m.box((s*35,y,8),(w,h,67),mat,.025)
    for z in (-22,38):
        m.box((s*35,50.94,z),(7.06,5.32,2.5),DARK,.12)
        m.box((s*35,53.55,z),(6.49,1.04,2.81),GOLD,.07)
    # Frontmost block has a narrow personnel door, floodlight and ladder.
    with frame(m,(s*45,0,46)):
        m.box((0,21,0),(26,39,15),GRAY,.14,slope=.87,lean=-3)
        m.box((0,42,-1.5),(24,7,12),TEAM,.08)
        m.box((0,40.7,4.47),(18,4,2),DARK,.09)
        m.box((0,40.7,5.61),(14,1.55,.54),LIGHT,.09)
        m.box((0,20,6),(14,28,3),ARMOR,.08)
        m.grille(0,26,7.48,13,12,6)
        m.box((0,11,7.68),(8,14,1.82),DARK,.08)
        m.box((0,10,8.58),(6.92,11,.61),GRAY,.08)
        m.box((0,12,8.96),(4,3.1,.36),GLOW,.09)
        caution(m,0,17.85,8.91,9,1.45,6)
        m.box((0,2,9),(12,4,6),ARMOR,.11)
        for i in range(3):
            m.box((0,3.69-i*1.2,11+i*1.66),(10,1.45,2.12),GRAY,.08)
        for x in (7.77,11.4):
            m.box((s*x,22,6.47),(.57,42,.67),GOLD,0)
            for y in (6,22,39):
                m.box((s*x,y,4.37),(.96,1.14,4.63),ARMOR,0)
                m.disc((s*x,y,6.88),.41,.48,STEEL,'z',6,bevel=0)
        for y in range(4,44,3):
            m.box((s*9.59,y,6.51),(3.88,.51,.59),STEEL,0)
        m.disc((0,46,-2.1),1.7,2.42,DARK,n=12)
        m.disc((0,47.42,-2.1),1.2,1.7,RED,n=10)


def travelling_bridge(g):
    """Two rail bogies, open trusses and twin cable runs to a lifting spreader."""
    for s in (-1,1):
        for z in (-5,5):
            g.disc((s*35,2.51,z),2.55,5.2,DARK,'x',12)
            g.disc((s*37.64,2.51,z),1.66,.62,STEEL,'x',12)
        g.box((s*35,5,0),(12,5,17),ARMOR,.09)
        g.box((s*35,9,0),(12.1,5.1,14.66),TEAM,.11)
        g.box((s*35,12,0),(9.6,2.22,13.17),GRAY,.09)
        g.vents(s*35,13.19,0,7.6,8,5)
        for y in (5,14):
            g.box((0,y,s*5.18),(65,2.31,2.46),GOLD,.04)
        for i in range(10):
            a,b=-32+6.4*i,-32+6.4*(i+1)
            g.strut((a,9.5+4.52*(-1)**i,s*5.18),
                    (b,9.5-4.52*(-1)**i,s*5.18),.97,GRAY,n=8)
        g.box((0,15,s*5.18),(64,1.13,1.57),STEEL,.05)
        g.box((s*22,4,5.4),(13,3,2.31),ARMOR,.09)
        g.box((s*22,4,6.61),(10,1.16,.49),LIGHT,.07)
        for x in (6,21,29):
            g.box((s*x,13.97,0),(2.14,2.14,12),GOLD,.06)
    # Winch and service cabin.
    g.box((0,15,0),(23,3.66,16.47),DARK,.1)
    g.box((0,18,0),(21,4.38,15),TEAM,.09)
    g.box((0,19.83,0),(15,2.46,10.47),GRAY,.1)
    g.disc((0,21.84,0),2.79,11.41,ARMOR,'x',16)
    for s in (-1,1):
        g.disc((s*5.52,21.84,0),3.11,1.1,GOLD,'x',16)
        g.box((s*7.66,20.71,0),(3.45,4.8,8),TEAM,.14)
        for z in (-2.76,2.76):
            g.strut((s*6.46,16,z),(s*6.46,-15,z),.45,STEEL,n=8,brace=True)
        g.disc((s*6.46,-14.3,0),2.68,1.98,ARMOR,'x',12)
        g.box((s*9.08,-18.38,0),(4.47,8,6),GRAY,.14,slope=.75)
        g.box((s*9.08,-21.89,0),(5.39,2.54,7.6),GOLD,.08)
    g.box((0,-16.43,0),(21,4.17,7.16),TEAM,.07)
    caution(g,0,-16.19,3.64,14.5,2.25,7)
    g.box((-16,3,0),(9.51,12,12),NAVY,.18,slope=1.14)
    g.box((-16,1,0),(10.1,5.21,12.7),GLOW,.14)
    g.box((-16,4.51,0),(11,2.35,13.6),WHITE,.09)
    for x in (-19,-16,-13):
        g.box((x,1,6.41),(.55,5.44,.71),ARMOR,0)


def factory():
    m=Surface()
    apron(m)
    cabin(m)
    for s in (-1,1):
        railhouse(m,s)
    extraction(m)
    travelling_bridge(m.child('gantry',(0,51,8)))
    return m


if __name__=='__main__':
    factory().save('factory')
