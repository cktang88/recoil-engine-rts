"""Kiln riot walker. An articulated furnace on a low, wide service chassis."""
from math import atan2, cos, pi, sin, tau

from bastion import frame, flange
from models import ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY, RED, STEEL, TEAM, WHITE, rotation
from strider import Forging


def axle(p, origin, side, radius):
    """Concentric castings with bolts around a recessed pivot pin."""
    with frame(p,origin,(0,side*pi/2,0)):
        for z,r,h,c in ((0,1,.32,DARK),(.17,.93,.16,GRAY),(.28,.75,.19,ARMOR),
                        (.37,.52,.13,BLACK),(.45,.33,.17,STEEL)):
            flange(p,z*radius,r*radius,h*radius,c,16)
        for j in range(6):
            a=tau*j/6
            p.disc((.642*radius*cos(a),.642*radius*sin(a),.392*radius),
                   radius*.069,.094*radius,GRAY,'z',6,bevel=0)


def leg(root, i, side, rank):
    # The angled front braces carry the shield, the rear pair sit further
    # back under the radiator deck. Keep all animated pivots world-aligned.
    yaw=side*(pi/2-rank*(.67 if rank>0 else .76))
    radial=rotation(0,yaw)
    hip=root.child(f'thigh{i}',(7.27*side,8.44,7.03*rank))
    knee=hip.child(f'shin{i}',radial @ (0,3.66,11.84))
    foot=knee.child(f'foot{i}',radial @ (0,-10.45,5.17))
    with frame(hip,(0,0,0),(0,yaw,0)):
        hip.disc((0,0,.48),3.11,5.56,ARMOR,n=16)
        hip.disc((0,2.89,.48),2.56,.74,GRAY,n=14)
        for s in (-1,1):
            hip.ram((s*1.95,-.34,1.43),(s*1.95,3.31,11.57),.86)
            hip.tube([(s*1.44,-1.14,1.72),(s*2.27,-1.48,5.23),
                      (s*2.51,.29,8.78),(s*1.93,2.94,11.06)],.36,BLACK,8)
        # Boxed beam between the two visible spring cylinders.
        with frame(hip,(0,0,0),(-atan2(3.66,11.84),0,0)):
            hip.box((0,0,6.26),(3.14,3.18,12.6),DARK,.13)
            hip.loft([(0,.89,.11,1.89,.42),(0,1.51,2.4,2.52,1.12),
                      (0,1.54,8.61,2.15,.82),(0,1.68,11.03,1.59,.46)],GRAY)
            hip.mark(.03,.47,.41,.61,TEAM)
            hip.mark(.04,.46,.64,.68,ARMOR)
            hip.mark(.16,.34,.21,.38,DARK)
            for j in range(3):
                hip.mark(.18,.32,.26+j*.041,.278+j*.041,STEEL,.132)

    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),2.51,6.96,DARK,'x',16)
        for s in (-1,1):
            axle(knee,(s*3.46,0,0),s,2.39)
            knee.ram((s*1.96,-.33,-.96),(s*1.96,-10.09,4.82),.81)
            knee.tube([(s*2.31,-.96,-1.57),(s*2.62,-4.51,-1.18),
                       (s*2.44,-7.27,1.17),(s*1.71,-10.16,4.92)],.35,BLACK,8)
        with frame(knee,(0,0,0),(atan2(10.45,5.17),0,0)):
            knee.box((0,.46,5.81),(3.06,2.34,11.73),ARMOR,.17)
            knee.loft([(0,1.58,-2.98,1.89,.64),(0,2.47,-1.82,3.49,1.33),
                       (0,2.61,3.55,3.77,1.59),(0,.97,9.78,2.11,.61)],DARK)
            # The top lip throws a shadow over the removable lower panel.
            knee.loft([(0,1.64,-3.13,2.16,.59),(0,3.31,-1.87,3.57,1.14),
                       (0,3.68,2.09,3.94,1.21),(0,3.91,3.29,3.19,.74)],TEAM)
            knee.mark(.02,.48,.52,.57,GRAY)
            knee.mark(.04,.46,.59,.61,WHITE)
            knee.mark(.17,.33,.27,.51,ARMOR)
            knee.mark(.191,.309,.33,.46,BLACK,.141)
            for j in range(3):
                knee.mark(.195,.305,.354+j*.036,.368+j*.036,GRAY,.194)
            with frame(knee,(0,3.09,6.52),(.37,0,0)):
                knee.box((0,0,0),(6.36,1.77,5.81),GRAY,.17,slope=.81,lean=-.6)
                knee.box((0,.93,-.42),(3.48,.35,3.35),DARK,.1)
                for j in range(4):
                    knee.box((0,1.15,-1.57+.74*j),(3.01,.25,.43),ARMOR,0,(.35,0,0))
                knee.box((0,.98,1.65),(2.14,.21,.24),GOLD,0)
                for s in (-1,1):
                    for z in (-2.21,.93):
                        knee.disc((s*2.06,.93,z),.19,.21,STEEL,n=6,bevel=0)
    with frame(foot,(0,0,0),(0,yaw,0)):
        foot.disc((0,0,0),1.37,6.49,ARMOR,'x',14)
        foot.box((0,-.93,0),(6.12,1.28,5.27),BLACK,.14,slope=.94)
        for s in (-1,1):
            foot.disc((s*3.21,0,0),1.1,.64,GRAY,'x',10,bevel=0)
            foot.disc((s*3.59,0,0),.72,.31,DARK,'x',8,bevel=0)
            foot.box((s*1.74,-1.19,.76),(2.84,.92,6.54),DARK,.11)
            foot.loft([(s*1.66,-.45,-2.51,1.14,.51),(s*1.57,.18,.24,1.31,1.04),
                       (s*1.85,-.58,3.17,1.55,.72),(s*2.11,-1.06,4.22,1.46,.54)],ARMOR)
            foot.mark(.04,.46,.51,.7,GRAY)
            foot.mark(.04,.46,.71,.77,STEEL)


def chassis(m):
    m.loft([(0,9.28,-15.11,6.43,2.31),(0,9.17,-10.12,9.68,4.72),
            (0,8.92,9.37,10.66,4.63),(0,7.51,14.41,6.64,2.63)],DARK)
    m.mark(.43,.96,.55,.61,ARMOR)
    m.mark(.48,.92,.63,.65,GRAY)
    for s in (-1,1):
        m.box((s*8.69,10.79,-.27),(5.06,4.28,21.88),NAVY,.18,slope=.77)
        m.tube([(s*7.46,7.91,-11.21),(s*10.94,7.09,-4.88),
                (s*11.25,7.18,5.21),(s*7.14,7.88,11.08)],.59,GRAY)
        for j in range(5):
            m.box((s*11.06,9.42,-3.86+j*1.91),(1.18,4.61,.79),ARMOR,.08,(.17,0,0))
        with frame(m,(s*4.97,9.34,-15.02),(0,pi,0)):
            m.box((0,0,0),(8.51,6.37,3.72),ARMOR,.18)
            m.grille(0,.36,1.77,6.84,4.41,7)
            m.box((0,-2.19,1.96),(3.22,.43,.31),RED,0)
        # Low, split glacis. Protect the navigation lamps behind a steel bar.
        m.loft([(s*4.26,9.13,7.18,4.54,3.41),(s*4.74,9.76,12.41,4.39,3.69),
                (s*4.26,8.13,16.46,3.72,2.56)],GRAY)
        m.mark(.01,.49,.49,.73,ARMOR)
        m.mark(.02,.48,.74,.78,GOLD)
        with frame(m,(s*4.6,12.06,14.21),(.61,0,0)):
            m.box((0,.11,0),(4.93,.54,3.81),ARMOR,.16)
            m.box((0,.43,0),(3.98,.23,2.69),GRAY,.09)
            for x in (-1.51,1.51):
                for z in (-.95,.95):
                    m.disc((x,.59,z),.15,.17,STEEL,n=6,bevel=0)
        m.grille(s*4.39,8.24,16.41,5.15,3.51,5)
        m.box((s*5.01,9.37,17.17),(2.54,.29,.19),LIGHT,0)
        m.tube([(s*8.21,6.63,14.26),(s*7.44,6.32,17.52),
                (s*2.24,6.48,17.62),(s*1.17,6.67,14.62)],.37,ARMOR,8)
    m.disc((0,12.71,0),10.59,2.11,ARMOR,n=28)
    m.disc((0,13.84,0),9.69,.71,STEEL,n=24)


def exchanger(t,s):
    """Canted louver banks, each with an undercut revealing the hot core."""
    with frame(t,(s*5.46,8.48,-12.09),(.365,0,s*.18)):
        t.box((0,0,0),(10.42,9.16,12.61),DARK,.17,slope=.89)
        t.box((0,3.86,0),(10.13,2.19,11.79),GRAY,.13,slope=.94)
        t.box((0,4.94,-.01),(8.07,.81,10.38),BLACK,.12)
        for j in range(8):
            z=-4.21+j*1.21
            t.box((0,5.39,z),(6.71,.15,.29),RED,0)
            t.box((0,5.88,z-.18),(7.41,.38,.98),ARMOR,0,(-.55,0,0))
            t.box((0,6.23,z-.58),(7.42,.2,.19),GRAY,0)
        for x in (-4.11,4.11):
            t.box((x,5.64,0),(.81,1.92,10.78),NAVY,.11,lean=-.41)
            for z in (-4.28,4.28):
                t.disc((x,6.61,z),.26,.24,STEEL,n=6,bevel=0)
        # Insulation and a folded lip protect the front of the radiator bank.
        t.box((0,2.07,6.06),(7.93,3.84,.91),NAVY,.08)
        for j in range(6):
            t.box((-3.11+1.24*j,2.29,6.52),(.51,2.31,.43),ARMOR,0,(0,0,.1))
        for j in range(5):
            t.box((-2+j,4.53,5.84),(.43,.63,.32),GOLD,0,(0,0,.48))
        # Rear couplings and conduit are visible below the louver overhang.
        for x in (-1.94,1.94):
            t.disc((x,1.69,-6.46),1.67,1.54,GRAY,'z',14)
            t.disc((x,1.69,-7.33),1.18,.32,DARK,'z',12)
            t.tube([(x,1.69,-7.4),(x,.82,-8.47),
                    (x,-2.62,-8.2),(x,-3.74,-5.07)],.72,BLACK,10)


def cab(t):
    t.disc((0,.59,0),10.11,1.76,DARK,n=28)
    t.loft([(0,5.36,-15.86,6.76,3.11),(0,5.61,-7.19,9.84,5.51),
            (0,5.43,4.36,8.19,5.33),(0,4.59,12.49,5.42,3.12)],ARMOR)
    t.disc((0,5.66,0),3.61,27.31,DARK,'x',18)
    for s in (-1,1):
        exchanger(t,s)
        # Angled shoulder strakes flank the tapered centre deck.
        t.loft([(s*6.97,8.41,-5.11,1.56,1.54),(s*6.67,8.93,-2.69,2.66,2.63),
                (s*5.91,7.71,6.64,2.42,2.72),(s*4.17,5.77,13.27,1.63,1.96)],NAVY)
        t.mark(.02,.48,.34,.46,TEAM)
        t.mark(.02,.48,.49,.52,WHITE)
        t.mark(.16,.34,.64,.9,DARK)
        for j in range(5):
            t.mark(.178,.322,.66+j*.046,.68+j*.046,GRAY,.16)
        t.tube([(s*5.61,10.05,-2.46),(s*5.18,11.73,.54),
                (s*4.68,10.64,5.83),(s*3.11,8.53,11.33)],.32,STEEL,9)
    # Raised access hatch behind the sloped forward panel.
    t.box((0,10.82,-.74),(8.81,2.08,8.94),GRAY,.14,slope=.86,lean=-.78)
    t.hatch(0,12.02,-1.16,6.71,6.58,ARMOR)
    t.serial(0,12.44,-1.61,'47',.39)
    t.tube([(-1.42,12.03,1.32),(-1.29,12.96,1.32),
            (1.29,12.96,1.32),(1.42,12.03,1.32)],.17,STEEL,8)
    with frame(t,(0,9.23,7.38),(.42,0,0)):
        t.box((0,0,0),(9.54,3.51,11.14),TEAM,.14,slope=.81,lean=-1.63)
        t.box((-.26,1.83,-.38),(5.36,.38,6.84),DARK,.13)
        for j in range(7):
            t.box((-.26,2.13,-3.08+j*.86),(4.73,.28,.47),ARMOR,0,(.34,0,0))
        t.box((2.98,1.92,-1.53),(.39,.37,5.21),WHITE,0)
        t.box((2.98,1.92,1.93),(.39,.37,.79),WHITE,0)
    t.box((0,5.67,12.78),(8.94,4.31,3.44),DARK,.17,slope=.81,lean=-1.02)
    t.box((0,5.69,14.02),(5.42,1.84,1.32),BLACK,.09)
    t.box((-.51,5.87,14.73),(3.07,.59,.11),GLOW,0)
    t.box((1.61,5.87,14.73),(.69,.59,.11),LIGHT,0)
    t.box((0,6.73,14.21),(6.79,.61,2.24),ARMOR,.11,(.19,0,0))
    for s in (-1,1):
        t.box((s*3.82,4.53,14.27),(1.19,4.18,2.46),GRAY,.13,(.37,0,0))
    # A single whip on the port side breaks the paired silhouette.
    t.disc((-8.41,11.61,-2.66),.73,2.66,GRAY,n=10)
    t.strut((-8.41,12.67,-2.66),(-9.36,18.41,-4.93),.167,BLACK,.48,8,brace=True)


def torch(p,s):
    # Keep the emitter and effect marker on the same pitch joint. The jacket
    # is rectangular, splitting into two heat shields around the terminal slot.
    with frame(p,(12*s,0,0)):
        p.loft([(s*1.94,.46,-11.76,3.51,3.03),(s*1.92,.29,-7.73,5.37,4.89),
                (s*1.47,.14,3.72,5.1,4.27),(s*.29,.05,11.13,3.46,3.24)],ARMOR)
        axle(p,(s*6.89,.31,-.81),s,3.47)
        p.loft([(s*1.61,3.84,-11.61,3.51,1.54),(s*2.28,4.48,-7.67,5.21,2.71),
                (s*1.51,4.03,4.84,4.94,2.37),(s*.67,2.98,9.31,3.79,1.37)],GRAY)
        p.mark(.03,.47,.34,.48,TEAM)
        p.mark(.04,.46,.50,.52,ARMOR)
        p.mark(.02,.48,.69,.77,DARK)
        p.mark(.02,.48,.78,.81,GOLD)
        p.mark(.12,.38,.84,.89,ARMOR)
        with frame(p,(s*1.76,6.84,-2.42),(.065,0,0)):
            p.vents(0,0,0,4.83,7.18,8)
            for x in (-3.12,3.12):
                p.tube([(x,-1.51,-3.83),(x,.79,-3.13),
                        (x,.79,2.71),(x,-1.31,3.43)],.18,ARMOR,8)
        with frame(p,(s*1.02,5.47,6.87),(.42,0,0)):
            p.box((0,0,0),(4.91,.32,3.14),ARMOR,.1)
            p.box((0,.21,0),(4.26,.23,2.36),NAVY,.06)
            if s>0:
                p.box((.46,.36,0),(.33,.08,1.72),WHITE,0,(0,-.27,0))
                p.box((-.31,.36,0),(.33,.08,1.72),WHITE,0,(0,-.27,0))
            else:
                for j in range(3):
                    p.box((0,.39,-.57+j*.57),(2.32,.19,.31),ARMOR,0,(.41,0,0))
            for x in (-1.72,1.72):
                for z in (-.77,.77):
                    p.disc((x,.39,z),.16,.14,STEEL,n=6,bevel=0)
        # Two return lines cross the trunnion at different heights.
        for j in range(2):
            p.tube([(s*2.56,1.69+j*1.61,-10.83),(s*6.53,1.21+j*1.51,-12.36),
                    (s*8.58,-.51+j*1.29,-8.91),(s*7.29,-3.88+j*.84,-2.61),
                    (s*6.36,-3.21+j*.91,5.73),(s*3.24,-1.31+j*.91,12.83)],
                   .62 if j else .82,GRAY if j else BLACK,10)
        for x,y,z in ((6.64,-2.74,3.12),(7.02,-3.12,-.45)):
            p.box((s*x,y,z),(2.02,2.74,.84),ARMOR,.13,(0,-s*.125,0))
            p.disc((s*(x+1.02),y,z),.27,.23,STEEL,'x',6,bevel=0)
        p.box((s*2.21,0,-11.59),(7.86,6.78,2.34),DARK,.16)
        for j in range(5):
            p.box((s*2.27,2.19-j*1.12,-12.91),(5.23,.53,.82),GRAY,0,(-.33,0,0))
        p.box((s*.31,0,13.22),(6.68,6.33,12.23),DARK,.17)
        for z in (9.41,16.91):
            p.box((s*.24,0,z),(7.99,7.44,1.29),GRAY,.15,slope=.95)
            p.box((s*.24,0,z+.77),(7.55,7.04,.52),ARMOR,.13)
        for side in (-1,1):
            p.box((s*.28,side*3.11,13.15),(4.76,.48,5.71),BLACK,.08)
            for j in range(5):
                p.box((s*.28,side*3.31,11.09+1.04*j),(3.98,.29,.28),RED,0)
                p.box((s*.28,side*3.54,11.53+1.04*j),(4.56,.41,.64),GRAY,0,(side*.28,0,0))
            p.box((side*3.24+s*.31,0,13.23),(.57,3.36,6.81),ARMOR,.12)
            p.box((side*3.58+s*.31,0,13.23),(.23,.71,5.61),STEEL,0)
            with frame(p,(0,0,0),(0,0,pi if side<0 else 0)):
                p.loft([(0,2.48,17.83,3.51,.74),(0,2.27,19.19,4.16,1.17),
                        (0,1.71,22.18,3.91,.96),(0,1.32,23.76,3.42,.62)],ARMOR)
                p.mark(.04,.46,.32,.47,GRAY)
                p.mark(.08,.42,.57,.62,BLACK)
                p.mark(.08,.42,.65,.69,GOLD)
                p.mark(.03,.47,.88,.94,STEEL)
        p.box((0,0,20.65),(6.19,3.63,5.46),BLACK,.11)
        p.box((0,0,23.41),(5.39,1.09,.18),DARK,.08)
        p.box((0,0,23.54),(4.84,.46,.15),RED,0)
        p.box((0,0,23.64),(3.19,.14,.11),LIGHT,0)
        p.child('muzzle' if s>0 else 'muzzle2',(0,0,24))


def kiln():
    root=Forging()
    chassis(root)
    for i in range(4):
        leg(root,i+1,(-1,1)[i%2],1-2*(i//2))
    turret=root.child('turret',(0,13.67,0))
    cab(turret)
    pitch=turret.child('pitch',(0,5.66,0))
    for s in (-1,1):
        torch(pitch.swivel(s,(s*12,0,0)),s)
    return root


if __name__ == '__main__':
    kiln().save('kiln')
