"""Articulated Lynx, Locust and Harrow chassis. Run from the repository root."""
from math import atan2, cos, pi, sin, tau
import numpy as np

from bastion import anchor_rim, frame
from models import (ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY,
                    RED, STEEL, TEAM, WHITE, rotation)
from strider import Forging, Carapace, upright


def preserve_limits(p):
    """Keep small mechanical details that set the piece silhouette through all tiers."""
    points=np.asarray(p.verts)[:,:3]
    p.lod_anchors.extend(points.argmin(axis=0))
    p.lod_anchors.extend(points.argmax(axis=0))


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
    upright(upper,[(2.63*side,-9.6,7.71,1.21,.63),(1.72*side,-6.3,5.77,2.71,1.68),
                   (.87*side,-1.02,2.06,2.57,1.72),(.63*side,1.08,1.42,2.5,1.29)],TEAM)
    # Single leading wedge continues over the knee. The return spring stays visible.
    upper.blade((1.88*side,-4.52,6.53),3.39,9.71,1.41,TEAM,
                (.97,.12*side,-.26*side),nose=.78)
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
    lower.blade((.62*side,-1.71,2.74),3.42,7.92,1.58,NAVY,
                (2.32,.07*side,-.31*side),nose=.21)
    pad.disc((0,0,0),1.64,4.26,DARK,'x',12)
    bearing(pad,(2*side,0,0),side,1.43)
    pad.loft([(0,-2.35,-4.11,1.09,.74),(0,-1.51,-2.85,1.8,1.39),
              (0,-1.11,.54,2.26,1.91),(0,-1.74,3.12,2.2,.73)],ARMOR)
    for s in (-1,1):
        pad.loft([(s*.86,-1.79,.97,.92,1.12),(s*1.43,-1.43,3.38,1.14,1.25),
                  (s*1.63,-2.03,6.15,1.41,.86),(s*1.61,-2.53,7.35,1.16,.55)],DARK)
        pad.mark(.04,.46,.1,.58,NAVY)
        pad.box((s*1.54,-2.81,4.36),(2.32,.58,4.53),BLACK,.12)


def shoulder(t,s):
    # Shield the swinging shoulder joints with bent, swept armor. The long
    # edge points backwards, clearing the weapon arm as the muzzle rises.
    t.disc((s*7.1,7.64,1.97),2.97,6.54,ARMOR,'x',20)
    t.disc((s*9.19,7.64,1.97),3.19,1.21,DARK,'x',20)
    bearing(t,(s*10.23,7.64,1.97),s,2.34)
    with frame(t,(s*8.68,9.52,1.49),(.32,-s*.16,-s*.23)):
        t.loft([(s*1.64,-.18,-10.71,2.11,1.31),
                (s*.96,.55,-5.64,4.21,2.81),
                (s*.14,1.19,.41,4.83,3.04),
                (-s*.42,.61,3.39,4.41,2.82),
                (-s*.78,-.12,6.32,3.41,1.91)],DARK)
        t.loft([(s*1.67,.42,-11.26,2.64,1.31),
                (s*1.21,1.58,-6.21,4.11,2.57),
                (s*.11,2.21,.71,5.19,2.95),
                (-s*.14,.81,4.29,4.84,3.18),
                (-s*.86,-.64,7.34,3.88,1.97)],TEAM)
        # Unpainted rim and a single inset on the outer flank.
        t.mark(.04,.46,.91,.98,NAVY)
        edge=.48 if s<0 else .012
        t.mark(edge,edge+.066,.21,.61,ARMOR)
        t.loft([(s*1.38,-.11,-10.91,2.23,.76),(s*1.26,-.21,-7.37,3.58,.98),
                (s*.47,-.19,-3.88,3.93,1.52)],NAVY)
        # The shoulder radiator is tucked under the rear edge.
        with frame(t,(1.64*s,.21,-10.96),(0,pi,0)):
            t.grille(0,0,0,3.82,1.63,5)


def lynx():
    m=Forging()
    for i,s in enumerate((-1,1),1):
        runner_leg(m,s,i)
    # Narrow exposed spine, with the waist forward of the hip axis.
    m.disc((0,24.53,-1.8),2.52,12,ARMOR,'x',18)
    m.loft([(0,24.8,-5.73,2.62,1.26),(0,24.31,-3.31,4.82,2.12),
            (0,24.46,1.87,4.41,2.24),(0,23.49,4.38,2.26,1.12)],NAVY)
    for s in (-1,1):
        m.ram((s*4,24.26,-3.1),(s*3.58,27.14,1.11),.81)
    m.disc((0,26.61,.12),4.32,1.69,DARK,n=24)
    m.disc((0,27.56,.12),4.02,.41,STEEL,n=24)
    t=m.child('turret',(0,27.65,.12))
    upright(t,[(0,-.18,.11,3.66,3.14),(0,3.33,1.17,4.84,3.99),
               (0,7.14,2.02,6.84,4.26),(0,10.21,3.02,5.82,3.15),
               (0,11.31,3.34,3.64,2.44)],ARMOR)
    for s in (-1,1):
        shoulder(t,s)
        t.tube([(s*2,1.31,-2.21),(s*3.6,3.93,-4.58),
                (s*4.07,8.16,-3.43),(s*6.14,8.49,1.32)],.57,BLACK)
        upright(t,[(s*.91,1.63,4.51,.84,.68),(s*2.46,5.94,5.57,2.11,1.72),
                   (s*3.28,8.83,6.32,2.56,1.62),(s*4.22,10.72,5.57,1.63,.96)],GRAY)
    # Recessed observation slit, protected by a wedge over brow and shoulders.
    t.loft([(0,11,-1.12,2.13,1.46),(0,12.34,2.53,3.12,2.71),
            (0,11.93,6.72,2.76,2.28),(0,10.21,9.52,1.67,1.1)],NAVY)
    t.loft([(0,12.68,-1.32,2.46,1.12),(0,13.49,3.79,3.46,2.29),
            (0,13.14,6.27,3.15,1.95),(0,11.53,10.07,2.46,.69)],WHITE)
    t.loft([(0,10.84,6.47,2.89,1.24),(0,10.55,8.83,2.42,.81),
            (0,10.23,10.11,2.09,.66)],BLACK)
    t.box((0,10.31,10.15),(3.76,.33,.19),GLOW,.09)
    t.box((.97,10.31,10.25),(1.31,.19,.04),LIGHT,0)
    # Counterbalance and a compact manipulator drawn backwards in the stride.
    t.disc((-10.88,2.32,-3.69),2.23,4.81,DARK,'x',16)
    bearing(t,(-13.12,2.32,-3.69),-1,1.84)
    t.ram((-9.16,6.79,2.48),(-9.42,2.01,-3.31),.81)
    t.strut((-10.51,7.61,1.94),(-10.87,2.32,-3.69),1.63,ARMOR,n=16)
    upright(t,[(-11.04,-2.86,-9,1.62,1.61),(-11.21,-.64,-7.74,2.65,2.47),
               (-11.07,2.03,-5.81,2.61,2.36),(-10.74,3.24,-3.65,1.96,1.43)],TEAM)
    for side in (-1,1):
        t.strut((-11.21+side*.71,-2.01,-8.42),(-11.11+side*.91,-4.43,-10.48),
                .87,ARMOR,.65,n=10)
    # Offset right arm carries a light burst projector in a gimballed cradle.
    t.strut((10.49,7.36,1.84),(11.56,3.74,4.91),1.84,DARK,n=16)
    t.ram((9.14,7.61,2.11),(9.14,3.8,5.61),.78)
    p=t.child('pitch',(11.39,3.61,5.64))
    p.disc((0,0,0),2.44,5.56,DARK,'x',20)
    bearing(p,(2.58,0,0),1,2.21)
    p.strut((2.39,0,0),(3.92,0,0),.59,ARMOR,n=8,brace=True)
    p.loft([(0,1.13,-8.37,1.46,1.64),(0,.35,-4.29,2.41,2.81),
            (0,0,3.76,2.27,2.04),(0,0,10.37,1.51,1.26)],ARMOR)
    p.loft([(0,1.27,1.16,1.84,1.26),(0,1.83,4.86,1.94,1),
            (0,1.24,10.72,1.43,.41)],GRAY)
    p.disc((0,0,10.41),1.46,1.13,NAVY,'z',20)
    preserve_limits(p)
    jacket(p,16.41,.82,[(.73,1.21,.07,STEEL),(.85,1.31,.14,DARK)])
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
            # One continuous wedge. Its lower face exposes the telescopic rams.
            knee.loft([(0,1.43,-5.01,3.06,1.62),(0,3.74,-2.23,5.65,2.69),
                       (0,4.84,3.41,7.47,3.71),(0,4.53,10.51,6.23,2.41),
                       (0,2.18,15.49,4.28,1.53)],NAVY)
            knee.loft([(0,3.04,-5.83,3.23,1.52),(0,5.14,-3.21,6.16,2.42),
                       (0,6.16,3.16,7.81,3.67),(0,6.85,7.23,7.13,2.44),
                       (0,5.36,11.52,5.89,2.13),(0,3.87,15.23,5.11,1.48)],GRAY)
            knee.mark(.03,.47,.14,.51,TEAM)
            knee.mark(.11,.39,.54,.56,DARK)
            knee.loft([(0,5.92,9.97,5.83,1.34),(0,5.31,13.41,5.63,1.42),
                       (0,2.64,17.66,4.82,.94)],ARMOR)
        preserve_limits(knee)
    with frame(shoe,(0,0,0),(0,yaw,0)):
        shoe.disc((0,0,0),2.36,9.67,DARK,'x',16)
        shoe.box((0,-1.65,.29),(10.56,1.7,9.27),BLACK,.15)
        for side in (-1,1):
            bearing(shoe,(side*4.65,0,0),side,2.09)
            shoe.loft([(side*2.31,-1.14,-4.16,2.28,.99),
                       (side*2.7,.47,-1.2,2.61,1.69),
                       (side*2.88,.47,2.27,2.91,1.56),
                       (side*3.14,-1.29,5.81,2.73,1.04)],ARMOR)
            shoe.mark(.02,.48,.73,.91,NAVY)
            for j in range(3):
                shoe.box((side*3.09,-1.96,3.04-2.27*j),(5.41,.97,1.25),DARK,.06)


def skirt(m,s):
    # The two outboard shields slide into the space between the legs. Rotate
    # around Z by -s*.44 radians to lower each broad edge into its braced pose.
    leaf=m.child('shield1' if s<0 else 'shield2',(s*14.74,23.88,0))
    with frame(leaf,(0,0,0),(0,s*pi/2,0)):
        leaf.disc((0,0,.11),2.52,18.06,ARMOR,'x',20)
        leaf.loft([(0,-.82,.12,9.82,1.69),(0,-.32,5.89,12.44,2.23),
                   (0,-2.06,14.62,12.08,2.21),(0,-6.17,19.82,8.94,1.37),
                   (0,-9.22,21.43,6.29,.92)],DARK)
        leaf.loft([(0,1.03,.17,10.81,1.87),(0,1.85,4.48,13.71,2.66),
                   (0,.51,14.65,13.14,2.93),(0,-3.41,20.42,10.41,2.26),
                   (0,-7.57,23.58,6.78,1.55),(0,-9.56,23.96,5.18,.94)],TEAM)
        leaf.mark(.02,.48,.53,.55,NAVY)
        leaf.mark(.05,.45,.77,.94,ARMOR)
        for k in (-1,1):
            bearing(leaf,(k*9.31,0,0),k,2.32)
            leaf.ram((k*3.59,-.62,1.6),(k*3.61,-4.39,16.6),.92)
    preserve_limits(leaf)
    leaf.child("edge1" if s<0 else "edge2",(s*23.96,-9.56,0))


def harrow():
    m=Forging()
    for i in range(4):
        harrow_leg(m,i+1,(-1,1)[i%2],1-2*(i//2))
    # Broad overlapping scutes. Each shell overhangs the previous one, with
    # a continuous undercut along the lower perimeter that exposes the feet.
    m.loft([(0,13.8,-22.31,10.95,3.83),(0,15.51,-16.34,15.21,6.61),
            (0,15.95,-2.39,19.88,7.83),(0,14.76,13.51,17.76,7.19),
            (0,12.21,21.09,10.49,3.63)],ARMOR)
    m.loft([(0,16.91,-24.32,11.69,3.11),(0,19.31,-17.41,15.25,5.28),
            (0,20.22,-1.67,17.55,6.47),(0,18.48,14.24,16.12,5.41),
            (0,14.13,23.66,11.72,2.56)],NAVY)
    # Front guard wraps down over the center gap between the armored legs.
    m.loft([(0,21.78,6.63,15.07,2.69),(0,21.53,14.24,16.32,3.44),
            (0,17.06,22.71,12.18,3.68),(0,11.07,27.23,9.4,1.69)],TEAM)
    m.mark(.03,.47,.68,.72,ARMOR)
    m.mark(.11,.39,.83,.98,GRAY)
    m.loft([(0,19.66,-24.42,10.66,3.45),(0,22.31,-18.12,16.22,4.49),
            (0,23.94,-7.32,18.94,4.14),(0,24.11,6.38,17.09,3.91),
            (0,21.25,16.29,13.99,2.98)],GRAY)
    m.mark(.03,.47,.15,.21,ARMOR)
    with frame(m,(0,18.22,-24.37),(0,pi,0)):
        m.grille(0,0,0,16.8,4.56,14)
        for s in (-1,1):
            m.box((s*9.21,1.41,0),(1.43,.76,.54),RED)
    for s in (-1,1):
        m.disc((s*14.74,23.88,0),2.83,25.31,NAVY,'z',16)
        skirt(m,s)
    m.disc((0,26.14,-1.32),14.81,2.18,DARK,n=40)
    m.disc((0,27.54,-1.32),14.42,.81,STEEL,n=40)
    t=m.child('turret',(0,27.74,-1.32))
    # Shallow armored cupola with the front cut away for the breech.
    t.disc((0,.57,0),15.58,2.21,NAVY,n=48)
    t.loft([(0,3.16,-17.41,7.76,2.82),(0,5.07,-13.91,13.82,5.33),
            (0,5.61,-6.37,16.72,5.79),(0,4.68,1.31,17.95,4.62),
            (0,3.38,5.26,16.16,2.91)],TEAM)
    for s in (-1,1):
        t.loft([(s*8.93,4.09,-13.71,4.66,2.93),(s*10.41,5.33,-6.11,6.92,5.74),
                (s*11.42,4.22,5.34,6.64,5.62),(s*10.21,2.48,14.91,5.24,3.15),
                (s*9.04,2.07,17.17,3.65,1.33)],TEAM)
        t.mark(.02,.48,.48,.51,NAVY)
        t.loft([(s*10.41,2.32,4.84,5.09,2.19),(s*11.07,3.07,11.4,5.56,2.6),
                (s*10.27,1.74,15.78,5.66,2.26),(s*8.86,1.24,18.67,3.57,1.26)],ARMOR)
        t.disc((s*5.37,6.06,5.41),3.44,3.26,ARMOR,'x',20)
        t.box((s*8.97,1.53,18.61),(4.56,.43,.42),GLOW,.14)
    # One large recessed service hatch near the crown, offset gunner sight.
    t.disc((-5.19,11.47,-6.31),4.21,.84,ARMOR,n=32)
    t.disc((-5.19,11.92,-6.31),3.72,.62,NAVY,n=32)
    t.box((-5.19,12.38,-8.43),(2.64,.41,.73),STEEL,.13)
    t.loft([(6.43,10.24,-7.53,2.46,1.32),(6.43,11.21,-4.63,3.41,1.73),
            (6.43,10.86,-1.48,3.11,1.69)],GRAY)
    t.box((6.43,11.43,-1.47),(4.77,1.14,.78),BLACK,.14)
    t.box((6.43,11.43,-1.03),(4.17,.74,.13),GLOW)
    p=t.child("pitch",(0,6.06,5.41))
    p.loft([(0,.31,-4.81,3.91,3.42),(0,0,1.88,5.06,4.98),
            (0,0,10.14,4.69,4.54),(0,0,13.62,3.77,3.72)],NAVY)
    p.disc((0,0,13.66),4.02,2.88,ARMOR,'z',24)
    p.disc((0,0,15.16),3.43,1.09,STEEL,'z',24)
    slide=jacket(p,25.77,3.13,[(.69,1.08,.11,DARK),(.78,1.19,.13,GRAY)])
    # Heavy slab-sided collar with a deep recessed bore.
    slide.loft([(0,0,17.44,3.29,3.11),(0,.32,19.96,4.34,4.12),
                (0,0,22.31,4.48,4.06),(0,0,23.75,3.84,3.54)],ARMOR)
    preserve_limits(slide)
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
        arm.disc((0,.12,0),1.48,2.61,ARMOR,n=16)
        arm.disc((0,1.41,0),1.26,.41,DARK,n=16)
        arm.strut((0,0,0),(0,rise,reach),.89,DARK,.69)
        arm.ram((s*rank*.9,.12,.21),(s*rank*.91,rise-.42,reach+.31),.43)
        arm.tube([(-s*rank*.83,.5,.1),(-s*rank*1.03,1.05,2.66),
                  (-s*rank*1.07,rise-.54,reach+.44)],.25,BLACK,8)
        # A split yoke transmits the load through both sides of each knee.
        with frame(arm,(0,0,0),(-atan2(rise,reach),0,0)):
            for side in (-1,1):
                arm.loft([(side*.52,.59,.38,.42,.51),(side*.62,.89,2.66,.51,.76),
                          (side*1.02,.48,6.81,.37,.59),(side*1.35,0,8.68,.33,.54)],
                         GRAY,12,.5)
    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),1.39,3.51,DARK,'x',18)
        for a in (-1,1):
            bearing(knee,(a*1.74,0,0),a,1.16)
        knee.strut((0,0,0),(0,-down,outward),.79,NAVY,.44)
        knee.ram((s*rank*.57,-.34,-.98),(s*rank*.51,.96-down,outward-1.18),.43)
        knee.tube([(-.61*s*rank,-.11,-1.23),(-.67*s*rank,-4.19,-.96),
                   (-.49*s*rank,-down+3.09,outward-2.16),(0,-down,outward)],.18,BLACK,8)
        with frame(knee,(0,0,0),(atan2(down,outward),0,0)):
            length=(down**2+outward**2)**.5
            # Each narrow, swept strut ends in a tungsten ground spike.
            knee.loft([(0,.12,-2.31,.56,.31),(0,1.61,-1.57,1.17,.76),
                       (0,2.14,1.46,1.32,.91),(0,2.01,4.14,1.07,.83),
                       (0,1.21,length-2.91,.62,.67),(0,.22,length,.43,.39)],TEAM,16,.67)
            knee.mark(.02,.48,.55,.98,ARMOR)
            knee.loft([(0,.07,-1.81,.74,.31),(0,.92,-.05,1.11,.68),
                       (0,1.19,3.73,1.04,.91),(0,.48,length-1.16,.42,.37)],DARK,12,.68)
    with frame(heel,(0,0,0),(0,yaw,0)):
        heel.disc((0,0,0),.79,1.87,ARMOR,'x',14)
        heel.loft([(0,-.14,-.86,.86,.47),(0,-.12,.01,.95,.83),
                   (0,-.44,.96,.83,.51),(0,-.92,1.94,.38,.23)],DARK,12,.61)
        heel.box((0,-.88,.11),(1.68,.54,1.99),BLACK,.18)


def locust():
    m=Carapace()
    for i in range(4):
        locust_leg(m,i+1,(-1,1)[i%2],1-2*(i//2))
    # Exposed triangular truss joins each hip to the narrow central bus.
    m.loft([(0,7.06,-8.27,1.81,1.19),(0,7.34,-4.81,3.38,2.08),
            (0,7.88,2.24,3.73,2.01),(0,7.33,7.01,1.81,1.21)],ARMOR,16,.47)
    for side in (-1,1):
        for row in (-1,1):
            m.strut((0,7.41,0),(side*4.32,7.04,row*4.78),1.38,DARK,.82,12)
            m.strut((0,7.16,row*5.88),(side*4.3,7.11,row*4.78),.86,ARMOR,1.01,12)
    m.disc((0,9.61,0),3.16,1.26,NAVY,n=24)
    m.disc((0,10.21,0),2.91,.49,STEEL,n=24)
    t=m.child('turret',(0,10.44,0))
    # Elevated energy buffer balanced against the forward forks. A dark gap
    # below the bow highlights the transition to the leg assembly.
    t.loft([(0,4.67,-11.21,2.44,1.94),(0,2.81,-5.44,2.61,2.33),
            (0,1.53,1.01,3.49,2.17),(0,1.69,5.41,2.16,1.79)],NAVY,20,.62)
    with frame(t,(0,5.86,-9.09),(.36,0,0)):
        t.loft([(0,0,-6.11,1.68,1.68),(0,.17,-4.88,3.19,2.96),
                (0,.21,-2.33,3.82,3.41),(0,0,2.38,3.79,3.32),
                (0,-.38,4.74,2.74,2.66),(0,-.71,5.6,2.08,2.09)],TEAM,28,.94)
        t.mark(.04,.46,.44,.47,DARK)
        t.mark(.05,.45,.72,.92,WHITE)
        for z,r,d,c in ((-5.61,2.73,.84,NAVY),(-6.26,2.06,.43,STEEL),
                        (-6.63,1.91,.42,BLACK),(-6.89,1.43,.32,GLOW)):
            t.disc((0,0,z),r,d,c,'z',20)
    for s in (-1,1):
        t.tube([(s*2.63,3.87,-9.53),(s*3.61,2.33,-7.42),
                (s*2.91,1.52,-3.82),(s*3.46,3.12,.31)],.52,BLACK,12)
        t.loft([(s*2.26,3.16,-4.31,.76,.62),(s*3.13,4.11,-1.31,.96,1.41),
                (s*3.53,3.93,2.19,1.03,1.93),(s*3.44,3.41,4.53,.66,1.27)],
               GRAY,16,.54)
        bearing(t,(s*4.37,3.81,1.92),s,1.51)
    p=t.child("pitch",(0,3.81,1.92))
    p.disc((0,0,0),1.81,6.68,ARMOR,'x',20)
    p.disc((0,0,1.01),2.63,3.87,DARK,'z',20)
    # The copper windings run between two insulating end caps, exposed in
    # profile and from above. The gap through the forks stays readable.
    for z,r,h,c in [(3.16,2.61,.74,WHITE),(4.71,2.24,2.84,GOLD),
                    (6.31,2.49,.62,WHITE),(6.94,2.04,.77,NAVY)]:
        p.disc((0,0,z),r,h,c,'z',24)
    for j in range(5):
        p.disc((0,0,3.69+j*.5),2.27,.119,ARMOR,'z',24,bevel=0)
    # Carry the fork and discharge point on the same articulated frame.
    fork=p.child('slide',(0,0,0))
    for s in (-1,1):
        fork.loft([(s*2.14,0,1.29,.87,1.21),(s*3.71,.14,3.16,1.24,1.61),
                (s*4.27,.34,6.07,1.11,1.54),(s*4.16,.41,10.58,.86,1.21),
                (s*2.66,.11,14.42,.61,.77)],TEAM,16,.57)
        fork.mark(.04,.46,.61,.94,GRAY)
        fork.tube([(s*2.19,-.46,1.11),(s*3.84,-.31,3.82),
                (s*3.16,.01,7.43),(s*3.34,.01,9.83),
                (s*2.31,.01,13.97)],[.31,.31,.21,.19,.12],GLOW,8)
        fork.tube([(s*3.41,.38,12.36),(s*2.73,.16,14.37),
                (s*1.51,0,15.54)],[.54,.68,.37],STEEL,12)
        fork.ellipsoid((s*1.48,0,15.54),(.43,.41,.5),LIGHT,n=12,rings=7)
    anchor_rim(fork)
    fork.child('muzzle',(0,0,16.09))
    return m


if __name__ == '__main__':
    for model in (lynx,harrow,locust):
        model().save(model.__name__)
