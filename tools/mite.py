"""Mite light raider. An exposed four-link chassis below a narrow sensor deck."""
from math import atan2, pi
from bastion import frame, flange
from models import ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, NAVY, STEEL, TEAM, WHITE, rotation
from strider import Forging


def leg(root, i, side, rank):
    # The legs are swept aft at the rear and biased outwards at the front.
    # Build each assembly in its radial plane, with the rig axes left upright.
    yaw=side*(pi/2-rank*(.68 if rank>0 else .82))
    radial=rotation(0,yaw)
    hip=root.child(f'thigh{i}',(2.42*side,3.81,3.19*rank))
    knee=hip.child(f'shin{i}',radial @ (0,2.88,4.37))
    pad=knee.child(f'foot{i}',radial @ (0,-6.12,3.13))
    with frame(hip,(0,0,0),(0,yaw,0)):
        hip.disc((0,0,.32),.94,1.56,DARK,n=12)
        hip.disc((0,.81,.32),.73,.16,GRAY,n=10)
        hip.disc((0,.91,.32),.39,.11,BLACK,n=8,bevel=0)
        # Open elbow with a bright sliding shaft alongside the load link.
        hip.ram((.49,.20,.79),(.49,2.84,4.33),.29)
        hip.strut((.49,2.45,3.8),(.49,2.89,4.37),.32,DARK,n=8,brace=True)
        hip.tube([(-.57,.23,.46),(-.71,.54,2.25),(-.68,2.5,4.32)],.151,BLACK,8)
        with frame(hip,(0,0,0),(-atan2(2.88,4.37),0,0)):
            hip.box((-.23,0,2.54),(.8,1,5.12),ARMOR,.16,slope=.72)
            hip.loft([(-.18,.36,.23,.61,.22),(-.13,.61,1.36,.73,.36),
                      (-.23,.56,3.34,.57,.28),(-.26,.48,4.72,.41,.11)],GRAY)
            hip.mark(.02,.48,.32,.56,TEAM,.032)
            hip.mark(.02,.48,.59,.63,DARK,.028)
            for j in range(3):
                hip.mark(.15,.35,.70+j*.054,.73+j*.054,DARK,.031)

    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),.79,1.72,DARK,'x',14)
        for s in (-1,1):
            for x,r,h,color in ((.85,.63,.2,GRAY),(.97,.49,.12,BLACK),(1.05,.27,.12,STEEL)):
                knee.disc((s*x,0,0),r,h,color,'x',10,bevel=0)
            for y,z in ((-.28,.26),(.32,.18),(0,-.41)):
                knee.disc((s*1.035,y,z),.061,.076,GRAY,'x',6,bevel=0)
        knee.ram((0,-.33,-.56),(0,-5.88,2.94),.32)
        knee.tube([(.56,-.01,-.24),(.62,-2.61,.12),(.22,-5.72,2.88)],.115,BLACK,7)
        # The guard only covers the upper hinge. Leave the lower wishbone
        # open all the way through to the ground for a thin profile in motion.
        with frame(knee,(0,0,0),(atan2(6.12,3.13),0,0)):
            for s in (-1,1):
                knee.strut((s*.47,.59,.03),(s*.27,.1,6.81),.24,ARMOR,.63,8)
                knee.box((s*.41,.62,2.93),(.35,.48,2.19),GRAY,.1,(.12,0,0))
            knee.loft([(0,.07,-1.13,.38,.21),(0,.71,-.48,.84,.42),
                       (0,1.02,1.24,.7,.38),(0,.86,3.28,.28,.1)],GRAY)
            knee.mark(.04,.46,.32,.52,TEAM,.038)
            knee.mark(.04,.46,.54,.57,WHITE,.032)
            knee.mark(.18,.32,.61,.84,DARK,.038)
            knee.mark(.18,.32,.67,.71,GOLD,.045)
            for s in (-1,1):
                knee.disc((s*.42,1.257,.57),.083,.13,STEEL,n=6,bevel=0)
                knee.box((s*.41,1.34,1.3),(.09,.14,.91),ARMOR,0,(.23,0,0))
    with frame(pad,(0,0,0),(0,yaw,0)):
        pad.disc((0,0,0),.41,1.12,DARK,'x',10)
        for s in (-1,1):
            pad.disc((s*.57,0,0),.27,.11,STEEL,'x',8,bevel=0)
        pad.box((0,-.38,.07),(.88,.38,1.97),BLACK,.17,slope=1.16)
        pad.box((0,-.21,.22),(1.03,.59,1.77),ARMOR,.16,slope=.8,lean=-.48)
        pad.box((0,-.16,.75),(.67,.21,.64),GRAY,.09,(.31,0,0))


def hull(m):
    m.loft([(0,3.63,-6.31,1.52,.54),(0,3.82,-4.74,2.84,1.29),
            (0,3.85,3.79,3.01,1.39),(0,3.45,6.21,1.71,.65)],ARMOR)
    m.mark(.46,.99,.43,.51,BLACK,.034)
    m.mark(.03,.47,.63,.67,GRAY,.034)
    for s in (-1,1):
        m.box((s*2.25,4.39,-3.32),(1.61,1.84,6.88),DARK,.16,slope=.89)
        m.box((s*2.42,4.99,-4.33),(1.51,1.27,5.17),TEAM,.19,slope=.79,lean=.51)
        m.box((s*2.42,5.66,-5.48),(1.05,.11,.33),WHITE,0)
        m.box((s*2.42,5.68,-3.59),(.65,.17,2.61),NAVY,.09)
        m.tube([(s*2.56,3.72,-4.52),(s*3.27,3.39,-1.59),
                (s*3.28,3.54,1.55),(s*2.42,3.92,3.61)],.17,GRAY,8)
        # Split angled cheeks. The navigation window sits deep in the break.
        m.loft([(s*2.18,4.61,1.47,.39,.25),(s*2.34,4.66,3.61,.91,.69),
                (s*1.68,4.07,6.53,.52,.53),(s*1.55,3.56,6.91,.31,.17)],GRAY)
        m.mark(.04,.46,.46,.58,ARMOR,.04)
        m.mark(.04,.46,.61,.64,WHITE,.04)
    m.box((0,3.85,5.67),(3.43,1.08,1.43),BLACK,.15)
    m.box((-.15,4.04,6.42),(1.92,.23,.08),GLOW,0)
    m.box((.96,4.04,6.42),(.19,.23,.08),GOLD,0)
    m.box((0,4.48,6.1),(3.06,.37,1.18),ARMOR,.15,(.26,0,0))
    for s in (-1,1):
        for j in range(3):
            m.box((s*3.07,4.1,-1+.83*j),(.6,1.18,.27),GRAY,.12,(.21,0,0))
        m.tube([(s*1.51,4.09,5.31),(s*1.42,4.34,5.94),(s*1.34,4.21,6.61),
                (s*1.28,3.72,6.34)],.069,STEEL,7)
        for y in (3.62,4.07):
            m.disc((s*1.45,y,6.42),.087,.09,STEEL,'z',6,bevel=0)
    m.vents(0,5.13,-4.51,2.63,3.02,7)
    m.disc((0,5.22,0),2.93,.67,DARK,n=20)
    m.disc((0,5.63,0),2.68,.34,STEEL,n=20)
    m.disc((0,5.85,0),2.8,.34,ARMOR,n=20)


def carriage(m):
    t=m.child('turret',(0,5.53,0))
    t.disc((0,.51,0),2.84,.96,DARK,n=20)
    t.box((0,.78,-.81),(5.13,.92,5.12),ARMOR,.17)
    # Dissimilar side modules distinguish the exposed mast from the sensor.
    for s in (-1,1):
        t.box((s*1.99,1.38,-.31),(1.31,1.79,5.02),NAVY,.17,lean=-.7)
        t.disc((s*2.6,1.86,0),.76,.41,GRAY,'x',12)
        t.disc((s*2.84,1.86,0),.55,.18,DARK,'x',12,bevel=0)
        t.disc((s*2.95,1.86,0),.25,.14,STEEL,'x',6,bevel=0)
    t.box((-2.21,2.57,-1.66),(1.46,1.57,3.57),TEAM,.11,slope=.86,lean=-.29)
    t.box((-2.21,2.57,.15),(1.21,.73,.36),BLACK,.05)
    t.box((-2.21,2.59,.34),(.81,.28,.05),GLOW,0)
    t.box((-2.21,3.38,-1.57),(.93,.13,1.62),ARMOR,.09)
    for j in range(3):
        t.box((-2.21,3.46,-2.08+.39*j),(.79,.09,.14),GRAY,0)
    t.box((2.02,2.31,-2.31),(1.16,1.39,2.15),GRAY,.16)
    t.disc((2.02,3.06,-2.45),.42,.4,DARK,n=10)
    t.strut((2.02,3.23,-2.45),(2.28,6.37,-3.94),.107,ARMOR,.39,7,brace=True)
    t.strut((2.02,3.23,-2.45),(2.09,4,-2.8),.2,BLACK,.71,8)
    t.tube([(2.59,1.16,1.18),(2.96,1.54,1.41),
            (3.07,1.36,2.24),(2.32,1.21,2.44)],.082,GRAY,8)
    for s in (-1,1):
        for j in range(4):
            t.box((s*2.68,1.43,-2.94+j*.43),(.21,.92,.21),GRAY,0,(.31,0,0))
    p=t.child('pitch',(0,1.91,0))
    p.loft([(0,.13,-4.51,.87,.81),(0,.17,-3.51,1.42,1.24),
            (0,.11,2.42,1.36,1.05),(0,0,3.82,.84,.71)],DARK)
    p.loft([(0,1.11,-4.42,.89,.34),(0,1.29,-3.91,1.43,.57),
            (0,1.08,1.49,1.39,.56),(0,.77,3.28,.84,.18)],TEAM)
    p.mark(.01,.49,.41,.45,WHITE,.037)
    p.mark(.01,.49,.47,.49,ARMOR,.04)
    p.mark(.17,.33,.54,.79,NAVY,.039)
    p.mark(.21,.29,.62,.75,GRAY,.052)
    p.box((0,1.805,-1.31),(1.83,.16,2.22),DARK,.08,(.04,0,0))
    for i in range(6):
        p.box((0,1.89-.013*i,-2.18+.339*i),(1.59,.16,.132),ARMOR,0,(-.32,0,0))
    for s in (-1,1):
        p.tube([(s*.85,1.12,1.41),(s*1.06,1.34,1.51),
                (s*.91,1.17,2.61),(s*.77,.65,2.98)],.066,STEEL,8)
        for i in range(3):
            p.box((s*.91,.08,4.21+.41*i),(.09,.52,.11),BLACK,0,(.24,-s*.06,0))
        p.strut((s*.68,-.27,2.41),(s*.41,-.32,7.3),.23,STEEL,.71,10)
        p.box((s*.59,.07,5.1),(.47,1.09,3.69),GRAY,.12,(.06,-s*.06,0),.81,-.51)
        p.box((s*.84,.11,4.69),(.11,.44,1.54),ARMOR,0,(0,-s*.06,0))
    for z,r,h,color in ((5.46,.53,4.1,ARMOR),(7.08,.57,.51,GRAY),(7.82,.38,1.11,STEEL),
                        (8.62,.51,.94,DARK),(9.14,.48,.21,GRAY),(9.26,.36,.11,BLACK),
                        (9.33,.21,.08,GLOW)):
        flange(p,z,r,h,color,12)
    p.child('muzzle',(0,0,9.6))


def mite():
    m=Forging()
    hull(m)
    for i in range(4):
        leg(m,i+1,(-1,1)[i%2],1-2*(i//2))
    carriage(m)
    return m


if __name__ == '__main__':
    mite().save('mite')
