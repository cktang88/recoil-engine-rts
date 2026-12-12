"""Articulated Lynx, Locust and Harrow chassis. Run from the repository root."""
from math import atan2, cos, pi, sin, tau
import numpy as np

from bastion import anchor_rim, frame
from models import (ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY,
                    RED, STEEL, TEAM, WHITE, rotation)
from strider import Forging, Carapace, upright


def bearing(part, origin, direction, radius):
    """Hexagonal retaining plate sunk in a machined black trunnion."""
    with frame(part, origin, (0,direction*pi/2,0)):
        for z,w,d,c,n in ((0,1,.44,DARK,16),(.25,.88,.14,GRAY,16),
                          (.34,.64,.12,BLACK,14),(.43,.46,.22,ARMOR,8),
                          (.55,.25,.06,STEEL,6)):
            part.disc((0,0,z*radius),w*radius,d*radius,c,'z',n,bevel=0)
        for i in range(6):
            a=tau*i/6
            part.disc((.76*radius*cos(a),.76*radius*sin(a),.326*radius),
                      radius*.061,radius*.09,STEEL,'z',6,bevel=0)


def lens(p,pos,r,light=GLOW):
    with frame(p,pos):
        for z,w,d,m in [(0,1,.68,ARMOR),(.36,.86,.21,BLACK),(.5,.69,.15,light)]:
            p.disc((0,0,z*r),r*w,d*r,m,'z',16)
        p.disc((-.21*r,.2*r,.59*r),.17*r,.04*r,LIGHT,'z',8,bevel=0)


def jacket(p, length, radius, rings, aperture=BLACK):
    """Center the slide on the pitch axis. Preserve its rim at distance."""
    slide=p.child('slide',(0,0,0))
    r=radius
    slide.disc((0,0,length*.64),r,length*.65,DARK,'z',16)
    for z,w,d,material in rings:
        slide.disc((0,0,length*z),w*r,d*length,material,'z',16)
    for z,w,d,c in [(-.44,1.19,.56,ARMOR),(-.14,1.07,.24,STEEL),
                    (-.06,.91,.12,BLACK),(-.025,.61,.06,aperture)]:
        slide.disc((0,0,length+z*r),w*r,d*r,c,'z',20)
    anchor_rim(slide)
    slide.child("muzzle",(0,0,length+.07))
    return slide


def runner_leg(root,side,i):
    # Match the existing biped's hinge vectors. The spring and shell profiles
    # are narrower to leave daylight between the exposed load-bearing tubes.
    knee=np.array([side*2.69,-10.7,7.1])
    ankle=np.array([side*2.23,-10.8,-9.18])
    upper=root.child(f'thigh{i}',(side*6.44,24.6,-1.8))
    lower=upper.child(f'shin{i}',knee)
    pad=lower.child(f'foot{i}',ankle)
    upper.disc((0,0,0),2.77,4.61,ARMOR,'x',18)
    bearing(upper,(2.19*side,0,0),side,2.43)
    upper.strut((0,0,0),knee,1.74,DARK,.7)
    upper.ram((1.1*side,-.51,-1.93),knee+[1.07*side,0,-1.84],.68)
    upper.tube([(-1.32*side,.22,-1),(-.82*side,-3.88,-1.26),
                (-.53*side,-6.92,1.57),knee],.36,BLACK,8)
    upright(upper,[(2.63*side,-9.6,7.71,1.21,.63),(1.72*side,-6.3,5.77,2.07,1.36),
                   (.87*side,-1.02,2.06,2.57,1.72),(.63*side,1.08,1.42,1.84,.79)],NAVY)
    upper.mark(.52,.98,.14,.24,ARMOR)
    upper.mark(.52,.98,.26,.29,GOLD)
    # A separate access panel wraps the thigh without covering the spring.
    with frame(upper,(2.33*side,-4.18,5.59),(.98,.16*side,-.39*side)):
        upper.box((0,0,0),(2.73,1.18,6.57),ARMOR,.2,slope=.81)
        upper.vents(0,.61,-.46,1.61,3.98,5)
        upper.box((0,.71,2.03),(1.57,.25,.44),GRAY,0)
    upper.blade((2.94*side,-3.66,3.96),2.6,8.87,1.65,TEAM,(.98,.14*side,-.88*side),nose=.42)
    lower.disc((0,0,0),2.13,5.28,DARK,'x',16)
    bearing(lower,(2.54*side,0,0),side,2.04)
    lower.strut((0,0,0),ankle,1.36,ARMOR,.78)
    # Long return piston behind the heel. Keep both ends in the distant rig.
    a=np.array([-.77*side,-.7,-2.38])
    b=ankle+[-1.2*side,1,-1.37]
    lower.strut(a,b,.57,STEEL,n=8,brace=True)
    lower.strut(a,a+.58*(b-a),.83,DARK,n=12)
    lower.strut(a+.54*(b-a),a+.64*(b-a),.89,ARMOR,n=12)
    lower.disc(b,.93,1.83,ARMOR,'x',12)
    lower.tube([(1.05*side,-.5,-1.87),(2.17*side,-2.2,-5.91),
                (3.44*side,-7.84,-9.4),ankle],.33,DARK,8)
    # High knee deflector and flared rear tendon cover.
    upright(lower,[(1.76*side,-9.47,-7.1,.83,.5),(1.24*side,-6.16,-3.25,1.95,1.25),
                   (.21*side,-1.69,1.59,2.49,1.29),(0,.58,2.51,2.52,1.28),
                   (0,3.1,3.21,1.62,.63)],GRAY)
    lower.mark(.52,.98,.46,.95,NAVY)
    lower.mark(.51,.99,.34,.4,WHITE)
    lower.mark(.70,.8,.61,.94,DARK,.12)
    lower.blade((2.91*side,-6.55,-5.2),2.54,10,1.68,WHITE,(2.28,.2*side,-.8*side),nose=.32)
    pad.disc((0,0,0),1.64,4.26,DARK,'x',12)
    bearing(pad,(2*side,0,0),side,1.43)
    pad.loft([(0,-2.35,-4.11,1.09,.74),(0,-1.51,-2.85,1.8,1.39),
              (0,-1.11,.54,2.26,1.91),(0,-1.74,3.12,2.2,.73)],ARMOR)
    for s in (-1,1):
        pad.loft([(s*.86,-1.79,.97,.92,1.12),(s*1.43,-1.43,3.38,1.14,1.25),
                  (s*1.63,-2.03,6.15,1.41,.86),(s*1.61,-2.53,7.35,1.16,.55)],DARK)
        pad.mark(.04,.46,.1,.58,NAVY)
        pad.mark(.04,.46,.72,.77,STEEL)
        pad.box((s*1.54,-2.81,4.36),(2.32,.58,4.53),BLACK,.12)


def lynx():
    m=Forging()
    for i,s in enumerate((-1,1),1):
        runner_leg(m,s,i)
    m.disc((0,24.8,-1.8),2.88,12,ARMOR,'x',16)
    m.loft([(0,25.1,-7.31,2.42,1.23),(0,24.55,-4.8,4.79,2.31),
            (0,24.23,1.5,4.3,1.93),(0,23.38,5.3,2.05,.87)],GRAY)
    m.mark(.58,.92,.45,.68,TEAM)
    for s in (-1,1):
        m.ram((s*3.71,24.94,-3.53),(s*3.73,26.23,1.74),.41)
        m.strut((s*1.82,25.91,1.13),(s*1.72,24.89,4.81),.51,DARK,.84,n=8)
    m.grille(0,23.51,5.12,3.98,1.64,4)
    m.disc((0,27,-1),4.57,1.26,DARK,n=20)
    m.disc((0,27.76,-1),4.24,.49,STEEL,n=20)
    t=m.child('turret',(0,28,-1))
    t.loft([(0,4.54,-11.79,5.46,2.35),(0,4.06,-8.73,7.38,3.51),
            (0,3,-1.51,6.91,3.43),(0,1.14,3.78,5.1,1.76),
            (0,.54,8.15,2.64,.85)],ARMOR)
    for s in (-1,1):
        # Slanted induction cowls ending in an open exhaust throat.
        with frame(t,(s*6,5.73,-3.72),(.24,.18*s,-.18*s)):
            t.loft([(0,.26,-7.66,2.47,2.23),(0,.4,-5.42,3.54,2.6),
                    (0,.18,3.58,3.06,2.16),(-.23*s,-.27,7.63,2.31,1.26)],TEAM)
            t.mark(.01,.49,.09,.17,WHITE)
            t.mark(.04,.46,.21,.24,ARMOR)
            t.mark(.13,.37,.32,.66,DARK)
            # Sunken intakes, divided by vanes with an exposed metal lip.
            t.box((0,2.94,-1.69),(3.77,.46,6.36),DARK,.17,(.07,0,0))
            for j in range(7):
                t.box((0,3.39-j*.061,-4.22+j*.84),(3.29,.41,.46),ARMOR,0,(.41,0,0))
            for u in (-1,1):
                t.strut((u*1.86,3.41,-4.79),(u*1.86,2.99,1.52),.13,STEEL,n=8)
            t.box((2.98*s,0,1.82),(.97,2.14,7.1),NAVY,.16,(.09,-s*.09,0))
            t.box((3.43*s,.19,.88),(.23,1.04,3.64),DARK,.1,(.09,-s*.09,0))
            for j in range(3):
                t.box((s*(3.61-.09*j),.19,.04+.61*j),(.17,.98,.26),
                      GOLD if not j else GRAY,0,(.35,-s*.09,0))
            t.disc((0,.22,-7.96),1.91,1.37,DARK,'z',16)
            t.disc((0,.22,-8.7),1.57,.27,STEEL,'z',16)
            t.disc((0,.22,-8.86),1.21,.13,BLACK,'z',16)
        t.tube([(s*4.99,1.14,-3.28),(s*8.05,1.79,-6.35),
                (s*9.39,3.35,-6.34),(s*8.4,6.1,-5.24)],.46,BLACK)
        t.disc((s*4.45,4.78,3.42),2.41,3.32,DARK,'x',14)
        bearing(t,(s*6.05,4.78,3.42),s,2.19)
    # Asymmetric sensor blister on the port side and a swept aerial aft.
    t.loft([(-5.4,6.54,-2.27,1.99,1.49),(-5.53,6.26,2.53,2.46,2.06),
            (-5.05,5.54,8.29,2.14,1.46),(-5.05,5.29,9.84,1.46,.99)],NAVY)
    t.mark(.05,.45,.32,.58,WHITE)
    lens(t,(-5.32,5.31,9.9),.95)
    lens(t,(-4,5.28,9.79),.39,LIGHT)
    # Radio terminal and service steps are on the opposite side of the turret.
    t.box((5.96,8.84,-9.42),(3.12,1.36,2.51),ARMOR,.14,(.19,0,0))
    t.disc((5.42,9.61,-9.71),.43,.51,BLACK,n=10)
    t.box((5.72,5.98,5.52),(4.12,2.11,2.71),NAVY,.19,(.09,0,-.14))
    t.grille(5.71,5.97,6.83,3.68,1.59,4)
    t.blade((7.12,9.3,-10.12),2.75,6.49,.81,NAVY,(.64,.05,pi/2),nose=.28)
    t.strut((5.42,8.14,-8.71),(5.42,13.07,-12.02),.15,DARK,.63,8,brace=True)
    p=t.child('pitch',(0,4.78,3.42))
    p.loft([(0,.72,-7.33,2.66,1.78),(0,.52,-1.06,3.39,2.92),
            (0,.2,4.67,3.14,2.44),(0,0,10.74,1.36,1.19)],GRAY)
    p.mark(.08,.42,.08,.66,NAVY)
    with frame(p,(0,2.99,1.43),(.12,0,0)):
        p.hatch(0,.21,-1.91,3.61,4.18,ARMOR)
        p.vents(0,.08,2.09,2.63,3.02,5)
    p.mark(.12,.38,.67,.74,GOLD)
    p.mark(.14,.36,.76,.81,DARK)
    for s in (-1,1):
        p.tube([(s*2.39,-.82,1),(s*3.13,-1.41,3.16),
                (s*2.58,-1.29,6.41),(s*.93,-.31,10)],.31,DARK,8)
    p.disc((0,0,10.26),1.55,1.48,ARMOR,'z',14)
    jacket(p,16.28,.86,[(.71,1.09,.04,STEEL),(.81,1.12,.06,ARMOR),
                         (.88,1.17,.04,GRAY),(.93,1.14,.03,DARK)])
    return m


def splayed_leg(root,i,hip,yaw,knee,toe):
    """Link offsets are body-aligned. Model the hardware in the radial plane."""
    radial=rotation(0,yaw)
    a=root.child(f'thigh{i}',hip)
    b=a.child(f'shin{i}',radial @ knee)
    c=b.child(f'foot{i}',radial @ toe)
    return a,b,c


def harrow_leg(m,i,s,rank):
    yaw=s*(pi/2-rank*(.89 if rank>0 else .69))
    hip,knee,shoe=splayed_leg(m,i,(9.08*s,11.8,9.61*rank),yaw,
                             (0,5.27,14.15),(0,-14.57,6.79))
    with frame(hip,(0,0,0),(0,yaw,0)):
        hip.disc((0,0,0),4.26,6.36,ARMOR,n=16)
        hip.disc((0,3.41,0),3.55,1.09,GRAY,n=16)
        hip.disc((0,4,0),2.88,.16,BLACK,n=14,bevel=0)
        hip.strut((0,0,0),(0,5.27,14.15),2.89,DARK,.83,12)
        for side in (-1,1):
            hip.ram((side*2.98,-.41,1.62),(side*2.98,4.91,13.41),1.11)
            hip.tube([(side*1.82,-1.13,0),(side*2.58,-2.38,5.4),
                      (side*2.44,.81,10.2),(side*1.82,4.1,14.2)],.52,BLACK,8)
        hip.loft([(0,2.44,.28,3.16,1.31),(0,3.42,2.64,4.55,1.85),
                  (0,6.45,10.41,4.61,1.92),(0,6.18,13.84,3.28,1.55)],NAVY)
        hip.mark(.03,.47,.22,.47,GRAY)
        hip.mark(.07,.43,.50,.52,GOLD)
        hip.mark(.13,.37,.61,.81,DARK)
        for j in range(5):
            hip.mark(.15,.35,.63+j*.035,.642+j*.035,STEEL,.16)
    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),3.4,10.6,ARMOR,'x',18)
        for side in (-1,1):
            bearing(knee,(5.13*side,0,0),side,3.14)
            knee.ram((side*3.2,-.84,-1.74),(side*3.2,-14.1,6.38),1.07)
            knee.tube([(side*1.54,-.27,-3.26),(side*2.71,-6.36,-4.18),
                       (side*2.96,-11.16,1.36),(side*2.41,-14.4,6.7)],.49,BLACK)
        knee.strut((0,0,0),(0,-14.57,6.79),3.05,DARK,.62)
        # Overlapping angled shells protect both sides of the elbow joint.
        with frame(knee,(0,0,0),(atan2(14.57,6.79),0,0)):
            knee.loft([(0,1.25,-4.36,3.56,1.38),(0,3.56,-1.76,5.14,2.65),
                       (0,3.92,4.44,5.74,2.39),(0,2.48,12.22,3.92,1.63),
                       (0,1.39,15.6,3.18,.97)],ARMOR)
            knee.loft([(0,2.75,-6.31,3.18,1.34),(0,4.11,-4.4,5.13,2.38),
                       (0,5.16,2.36,6.18,2.27),(0,5.89,4.23,5.23,1.51)],TEAM)
            knee.mark(.05,.45,.15,.21,WHITE)
            knee.mark(.03,.47,.24,.27,DARK)
            knee.mark(.11,.39,.5,.81,ARMOR)
            knee.mark(.14,.36,.55,.78,DARK,.13)
            for j in range(4):
                knee.mark(.154,.346,.58+.048*j,.604+.048*j,GRAY,.24)
            knee.loft([(0,6,4.53,4.36,.82),(0,5.45,6.25,5.23,1.38),
                       (0,3.76,11.92,4.26,1.49),(0,2.91,13.92,3.68,.92)],GRAY)
            knee.mark(.09,.41,.69,.78,BLACK)
            knee.mark(.08,.42,.82,.86,WHITE)
            for side in (-1,1):
                knee.strut((side*4.31,4.92,4.11),(side*3.67,3.1,12.76),.39,NAVY,n=8)
                knee.disc((side*1.96,6.59,7.21),.34,.53,STEEL,n=6,bevel=0)
    with frame(shoe,(0,0,0),(0,yaw,0)):
        shoe.disc((0,0,0),2.36,9.67,DARK,'x',16)
        shoe.box((0,-1.65,.29),(10.56,1.7,9.27),BLACK,.15)
        for side in (-1,1):
            bearing(shoe,(side*4.65,0,0),side,2.09)
            shoe.loft([(side*2.31,-1.14,-4.16,2.28,.99),
                       (side*2.7,.47,-1.2,2.61,1.69),
                       (side*2.88,.47,2.27,2.91,1.56),
                       (side*3.14,-1.29,5.81,2.73,1.04)],ARMOR)
            shoe.mark(.06,.44,.33,.54,GRAY)
            shoe.mark(.02,.48,.73,.91,NAVY)
            for j in range(3):
                shoe.box((side*3.09,-1.96,3.04-2.27*j),(5.41,.97,1.25),DARK,.06)


def harrow_cheek(t,s):
    # Side cassette, two capped deck panels and a dust baffle on the back.
    with frame(t,(11.75*s,6.21,-.83),(.07,-s*.033,-s*.08)):
        t.loft([(0,1.11,-18.96,3.64,3.94),(.63*s,.47,-16.15,5.36,5.59),
                (.64*s,0,-3.71,6.15,6.03),(0,-.63,9.57,5.39,5.03),
                (-.54*s,-.83,14.44,3.97,3.48)],NAVY)
        t.mark(.04,.46,.18,.33,ARMOR)
        t.mark(.06,.44,.64,.83,TEAM)
        with frame(t,(.12*s,.62,-1.18),(0,0,s*.035)):
            t.box((0,5.43,-8.17),(10.51,1.71,15.11),ARMOR,.19,slope=.81)
            t.vents(0,6.42,-8.83,7.42,11.34,11)
            for u in (-1,1):
                t.tube([(u*3.98,5.66,-13.1),(u*3.96,7.21,-12.34),
                        (u*3.96,7.21,-4.8),(u*3.94,5.88,-4.11)],.18,STEEL,8)
        t.box((0,5.29,5.21),(10,2.63,12.1),GRAY,.17,(.16,0,0),slope=.87,lean=-1.19)
        with frame(t,(0,6.68,4.51),(.16,0,0)):
            t.hatch(0,0,0,6.43,7.63,NAVY)
            if s>0:
                t.serial(0,.53,0,'14',.51)
            else:
                t.box((0,.62,0),(3.99,.41,5.19),GRAY,.15)
                t.vents(0,.93,0,3.41,4.29,6)
        t.loft([(4.51*s,.97,-13.73,1.81,4.68),(5.64*s,.82,-9.12,2.66,5.55),
                (6.62*s,.49,3.85,2.69,5.62),(5.1*s,-.12,12.27,1.64,4.38)],ARMOR)
        # Three individual overlapping applique slabs, canted away from the roof.
        for j in range(3):
            with frame(t,((7+.39*j)*s,.82,-8.55+7.12*j),(.13,-s*.12,-s*.24)):
                t.box((0,0,0),(3.75,11.8,7.48),TEAM if j!=1 else GRAY,.19,slope=.86)
                t.box((1.89*s,.07,0),(.38,8.39,5.43),NAVY,.13)
                t.box((2.1*s,2.66,0),(.22,1.28,4.38),WHITE if j==0 else ARMOR,0)
                for u in (-1,1):
                    t.disc((2.08*s,-3.28,1.71*u),.36,.36,STEEL,'x',6,bevel=0)
        with frame(t,(-.18*s,.08,-18.61),(0,pi,0)):
            t.grille(0,0,.81,7.7,5.5,6)
            t.box((0,3.48,.55),(4.37,.55,.72),RED)
        t.loft([(0,1.06,8.18,4.64,5.48),(-.43*s,.78,12.68,5.8,5.62),
                (-.71*s,-.24,17.24,5.16,4.65),(-1.11*s,-.95,19.38,4.15,2.86)],TEAM)
        t.mark(.05,.45,.51,.62,WHITE)
        t.mark(.02,.48,.64,.67,DARK)
        t.mark(.04,.46,.77,.98,GRAY)
        t.grille(-1.06*s,-.95,19.34,6.89,3.4,4)
        t.box((-1.07*s,1.56,19.45),(3.46,.45,.17),LIGHT,.07)
        for j in (-1,1):
            t.tube([(j*2.35*s,1.3,16.56),(j*2.35*s,2.91,17.13),
                    (j*2.35*s,2.91,18.37),(j*2.35*s,1.31,18.96)],.23,ARMOR,8)


def harrow():
    m=Forging()
    for i in range(4):
        harrow_leg(m,i+1,(-1,1)[i%2],1-2*(i//2))
    m.loft([(0,12.8,-17.63,8.01,2.76),(0,13.92,-10.39,12.63,5.78),
            (0,13.4,8.41,13.31,5.86),(0,12.19,15.19,8.87,3.65)],ARMOR)
    for z,r,h,c in [(17,13.94,2.76,NAVY),(18.46,13.01,.72,DARK),
                    (19.2,12.53,.84,STEEL),(19.88,12.9,.71,ARMOR)]:
        m.disc((0,z,0),r,h,c,n=32)
    for j in range(24):
        with frame(m,(0,18.5,0),(0,j*tau/24,0)):
            m.box((0,0,13.16),(1.13,.91,.88),GRAY,0)
    m.grille(0,12.48,15.56,12.8,4.27,9)
    t=m.child("turret",(0,20.19,0))
    t.loft([(0,5.43,-20.25,7.42,3.17),(0,5.47,-15.41,9.51,5.92),
            (0,4.67,2.61,11.46,5.55),(0,2.26,11.84,8.53,2.74)],ARMOR)
    t.vents(0,11.67,-12.27,9.33,6.29,6)
    for s in (-1,1):
        harrow_cheek(t,s)
        t.disc((s*6.32,8.35,3.06),4.42,4.61,DARK,'x',18)
        t.ram((s*5.23,1.72,-5.88),(s*5.23,7.88,2.85),1.22)
        t.loft([(s*5.79,8.33,-17,1.04,1.27),(s*5.82,10.11,-11.04,2.07,2.34),
                (s*5.87,11.37,4.63,2.18,2.11),(s*5.98,9.26,9.19,1.52,1.61)],GRAY)
        t.mark(.07,.43,.32,.52,TEAM)
    t.disc((-10.63,13.82,-2.16),2.71,2.4,DARK,n=20)
    t.box((-10.63,15.73,-2.16),(5.31,2.98,4.83),ARMOR,.21)
    lens(t,(-11.4,15.75,.26),1.04)
    lens(t,(-9.45,15.72,.25),.66,LIGHT)
    t.disc((13.91,13.67,-11.63),1.06,1.24,ARMOR,n=12)
    t.disc((13.91,14.32,-11.63),.72,.62,BLACK,n=12)
    t.strut((13.91,12.58,-11.63),(14.95,20.37,-12.59),.21,DARK,.51,n=8,brace=True)
    p=t.child("pitch",(0,8.35,3.06))
    p.loft([(0,.26,-10.17,3.84,3.52),(0,.23,-4.77,5.02,5.09),
            (0,0,10.26,4.84,4.72),(0,0,15.78,3.86,3.76)],NAVY)
    p.mark(.08,.42,.19,.61,TEAM)
    p.mark(.06,.44,.69,.75,WHITE)
    p.mark(.12,.38,.83,.9,GOLD)
    for s in (-1,1):
        p.tube([(s*3.6,2.46,-5.39),(s*4.19,4.24,-4.55),
                (s*4.28,4.19,9.66),(s*2.66,1.47,14.29)],.48,BLACK)
    for j in range(6):
        p.box((0,5.13,1.42*j-1.42),(4.23,.64,.76),ARMOR,.12,(.31,0,0))
    p.disc((0,0,15.23),3.89,2.77,ARMOR,'z',24)
    p.disc((0,0,16.41),3.26,1.45,STEEL,'z',24)
    slide=jacket(p,28.72,2.63,[(.63,1.09,.06,GRAY),(.76,1.28,.15,GRAY),
                               (.81,1.34,.045,NAVY),(.89,1.13,.13,ARMOR)])
    for j in range(8):
        a=tau*j/8
        slide.strut((2.74*cos(a),2.74*sin(a),20.41),
                    (2.74*cos(a),2.74*sin(a),24.19),.29,STEEL,n=8)
    return m


def locust_leg(m,i,s,rank):
    # Long cambered lower links give this chassis a wide stance. The forward
    # pair sit higher while the rear pair extend back for stability.
    yaw=s*(pi/2-rank*(.62 if rank>0 else .98))
    rise=6.19 if rank>0 else 4.53
    reach=6.32 if rank>0 else 7.41
    down=rise+5.89
    outward=5.23 if rank>0 else 6.71
    arm,knee,heel=splayed_leg(m,i,(4.34*s,7.04,4.78*rank),yaw,
                             (0,rise,reach),(0,-down,outward))
    with frame(arm,(0,0,0),(0,yaw,0)):
        arm.disc((0,.41,.32),1.92,3.82,DARK,n=12)
        arm.disc((0,2.36,.32),1.61,.34,STEEL,n=12,bevel=0)
        arm.disc((0,2.58,.32),1.23,.21,ARMOR,n=12,bevel=0)
        arm.strut((0,0,0),(0,rise,reach),1.39,ARMOR,.78)
        arm.ram((s*rank*1.24,.08,.31),(s*rank*1.26,rise-1.08,reach+.76),.48)
        arm.tube([(-s*rank*.83,.5,.1),(-s*rank*1.58,1.05,2.66),
                  (-s*rank*1.46,rise-.54,reach+.44)],.27,BLACK,8)
        with frame(arm,(0,0,0),(-atan2(rise,reach),0,0)):
            arm.loft([(0,1.15,.48,1.28,.54),(0,1.51,1.86,1.98,.76),
                      (0,1.25,6.86,1.26,.62),(0,1.06,8.67,1.09,.43)],TEAM,12,.5)
            arm.mark(.03,.47,.59,.66,DARK)
            arm.mark(.08,.42,.7,.74,WHITE)
    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),1.81,4.86,DARK,'x',14)
        for a in (-1,1):
            bearing(knee,(a*2.32,0,0),a,1.62)
        knee.strut((0,0,0),(0,-down,outward),1.41,ARMOR,.55)
        knee.ram((s*rank*.82,-.56,-1.41),(s*rank*.82,1.38-down,outward-1.71),.57)
        knee.tube([(-.83*s*rank,-.11,-1.23),(-.92*s*rank,-4.19,-1.4),
                   (-.89*s*rank,-down+3.09,outward-3.36),(0,-down,outward)],.24,BLACK,8)
        with frame(knee,(0,0,0),(atan2(down,outward),0,0)):
            length=(down**2+outward**2)**.5
            # A swept fin overhangs the pivot and becomes a hard leading edge
            # at the front of the foot. Leave the rear spring exposed.
            knee.loft([(0,.12,-3.76,.76,.56),(0,1.79,-2.43,1.92,1.08),
                       (0,2.03,.89,2.33,1.39),(0,1.68,4.89,1.82,1.08),
                       (0,1.13,length-2.41,1.03,.81),(0,.36,length,.74,.37)],NAVY,12,.53)
            knee.mark(.06,.44,.16,.41,TEAM)
            knee.mark(.01,.49,.49,.54,WHITE)
            knee.mark(.02,.48,.56,.58,BLACK)
            knee.mark(.21,.29,.6,.79,GOLD)
            knee.loft([(0,.34,-4.03,.52,.39),(0,2.23,-2.98,1.4,.88),
                       (0,3.21,.09,1.81,.85),(0,2.71,3.76,.85,.62)],GRAY,12,.54)
            knee.mark(.13,.37,.42,.76,DARK)
            for j in range(3):
                knee.mark(.155,.345,.49+j*.083,.52+j*.083,STEEL,.127)
    with frame(heel,(0,0,0),(0,yaw,0)):
        heel.disc((0,0,0),1.09,3.11,DARK,'x',12)
        for s in (-1,1):
            heel.disc((s*1.61,0,0),.76,.29,STEEL,'x',10,bevel=0)
            heel.loft([(s*.91,-.58,-1.67,.58,.56),(s*.95,.32,-.17,.81,.71),
                       (s*.94,-.18,1.32,.76,.65),(s*1.21,-.81,2.66,.55,.34)],ARMOR,10,.47)
            heel.mark(.08,.42,.54,.73,GRAY)
        heel.box((0,-.79,.36),(2.66,.72,3.83),BLACK,.18)


def locust_cell(t,s):
    with frame(t,(4.3*s,3.57,-1.9),(.18,-s*.12,-s*.41)):
        # The rear heat sink has a stack of dark, separated cooling fins.
        t.loft([(0,.07,-9.91,1.7,1.61),(0,.38,-7.51,2.31,2.12),
                (0,0,-2.06,2.41,2.33),(0,0,6.19,1.72,1.66)],ARMOR,16,.83)
        for j in range(8):
            t.disc((0,.21+sin(pi*j/7)*.14,-8.99+.69*j),
                   2.36+.28*sin(pi*j/7),.39,NAVY if j%2 else DARK,'z',16)
        t.disc((0,0,-9.81),1.84,.84,GRAY,'z',14)
        t.disc((0,0,-10.3),1.42,.24,BLACK,'z',14)
        t.disc((0,0,-10.49),.79,.17,RED,'z',14)
        t.loft([(0,.07,-3.74,2.37,2.21),(.21*s,.23,-2.66,2.74,2.56),
                (.31*s,.15,1.56,2.64,2.37),(-.21*s,-.08,6.54,1.94,1.76),
                (-.64*s,-.47,8.11,1.08,.89)],TEAM,20,.64)
        t.mark(.02,.48,.12,.18,NAVY)
        t.mark(.05,.45,.65,.71,WHITE)
        t.mark(.13,.37,.23,.5,ARMOR)
        for j in range(4):
            t.mark(.145,.355,.26+.055*j,.283+.055*j,GRAY,.136)
        t.strut((s*1.58,2.03,-9.32),(s*1.63,2.18,-3.21),.22,ARMOR,n=8)
        t.strut((-s*1.58,2.03,-9.32),(-s*1.63,2.18,-3.21),.22,ARMOR,n=8)
        t.tube([(s*2.06,-.83,-7.48),(s*2.86,-1.41,-4.26),
                (s*2.95,-1.15,1.81),(s*1.54,-.41,5.48)],.33,BLACK,8)
        t.tube([(s*2.23,.26,-7.21),(s*2.85,.07,-5.19),
                (s*2.81,.09,-2.08),(s*2.13,.29,4.11)],.19,STEEL,8)
        lens(t,(-.47*s,-.49,8.1),.73,LIGHT if s<0 else GLOW)


def locust():
    m=Carapace()
    for i in range(4):
        locust_leg(m,i+1,(-1,1)[i%2],1-2*(i//2))
    m.loft([(0,7.71,-8.1,2.34,1.81),(0,7.38,-5.76,4.78,3.06),
            (0,7.11,3.31,5.37,2.77),(0,7.39,8.34,3.27,1.74)],NAVY,16,.62)
    m.mark(.01,.49,.14,.27,ARMOR)
    m.mark(.08,.42,.73,.84,TEAM)
    m.grille(0,7.46,8.36,4.67,1.73,6)
    for y,r,h,c in [(9.64,4.36,1.13,DARK),(10.41,4.18,.49,GRAY),(10.86,3.86,.54,ARMOR)]:
        m.disc((0,y,0),r,h,c,n=24)
    t=m.child('turret',(0,11.08,0))
    t.loft([(0,4.04,-10.96,1.54,1.34),(0,3.86,-8.85,3.27,2.04),
            (0,2.61,-1,4.09,2.81),(0,2.04,3.41,3.86,2.64),
            (0,1.06,7.67,1.91,1.52)],GRAY,16,.62)
    t.blade((0,5.61,-4.17),5.31,14.76,2.63,WHITE,(.19,0,0),nose=.55,arch=.22)
    t.mark(.11,.39,.22,.48,NAVY)
    t.mark(.04,.46,.56,.64,TEAM)
    t.mark(.07,.43,.68,.72,ARMOR)
    # Inspection cover with a dark longitudinal heat sink.
    with frame(t,(0,7.09,-5.48),(.14,0,0)):
        t.box((0,0,0),(2.86,.67,5.68),NAVY,.18)
        t.vents(0,.31,0,2.15,4.91,7)
    for j in range(3):
        t.box((0,6.56-j*.21,-.49+.71*j),(2.06,.27,.36),DARK,0,(.25,0,0))
    for s in (-1,1):
        locust_cell(t,s)
        t.disc((s*2.55,2.91,4.75),1.79,2.37,DARK,'x',12)
        t.ram((s*1.14,1.61,-.45),(s*4.43,3.38,-7.1),.72)
    p=t.child("pitch",(0,2.91,4.75))
    p.loft([(0,0,-2.76,1.91,1.66),(0,0,1.37,2.3,2.15),
            (0,0,3.64,1.78,1.59),(0,0,6.16,.99,1.09)],ARMOR,16,.59)
    for s in (-1,1):
        p.blade((s*1.29,.29,4.82),1.77,6.29,1.09,GRAY,(.13,-s*.13,s*1.11),nose=.43)
        p.tube([(s*1.67,.66,1.56),(s*2.34,.51,3.58),
                (s*1.91,.51,5.84),(s*1.22,.21,7.21)],.27,DARK,8)
    p.disc((0,0,6.29),1.31,.69,STEEL,'z',14)
    jacket(p,10.97,.77,[(.67,1.32,.11,ARMOR),(.75,1.11,.05,GLOW),
                        (.82,1.48,.061,NAVY),(.89,1.19,.051,STEEL)],GLOW)
    return m


if __name__ == '__main__':
    for model in (lynx,harrow,locust):
        model().save(model.__name__)
