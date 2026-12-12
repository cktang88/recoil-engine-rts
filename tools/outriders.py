"""Articulated Lynx, Locust and Harrow chassis. Run from the repository root."""
from math import atan2, cos, pi, sin, tau
import numpy as np

from bastion import anchor_rim, frame
from models import (ARMOR, BLACK, DARK, GLOW, GOLD, GRAY, LIGHT, NAVY,
                    RED, STEEL, TEAM, WHITE, rotation)
from strider import Forging, Carapace, upright


def fit(p, size, *, tree=True, lift=0):
    """Fit a finished assembly to its chassis envelope, preserving joint origins
    and re-normalizing normals with the inverse transpose of the scale."""
    if len(p.verts):
        v=np.asarray(p.verts,dtype=float)
        v[:,:3]*=size
        v[:,1]+=lift
        v[:,3:6]/=size
        v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1)[:,None]
        p.verts=list(v)
    if tree:
        p.offset=np.asarray(p.offset)*size
        for child in p.children:
            fit(child,size)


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


def louver(p,u,v,w,h,count):
    """A flush cooling cassette, following the creases of the parent shell."""
    p.mark(u-w/2,u+w/2,v-h/2,v+h/2,ARMOR,.105)
    p.mark(u-w*.46,u+w*.46,v-h*.46,v+h*.46,BLACK,.146)
    for j in range(count):
        y=v+h*.84*((j+.5)/count-.5)
        p.mark(u-w*.42,u+w*.42,y-h*.19/count,y+h*.19/count,GRAY,.206)


def sight(p,origin,width):
    """A hooded rangefinder with an amber marker and dark blue optical glass."""
    w=width
    with frame(p,origin):
        p.box((0,0,0),(w,.45*w,.56*w),ARMOR,.14,slope=.93)
        p.box((0,.03*w,.27*w),(.87*w,.35*w,.12*w),BLACK,.13)
        p.box((0,.26*w,.05*w),(w,.09*w,.67*w),GRAY,.09)
        for x,r,c in [(-.18,.14,GLOW),(.081,.094,GOLD),(.26,.061,RED)]:
            p.disc((x*w,.04*w,.344*w),r*w,.06*w,c,'z',12)
        p.disc((-.221*w,.066*w,.377*w),.03*w,.017*w,LIGHT,'z',8,bevel=0)


def runner_leg(root,side,i):
    # Match the existing biped's hinge vectors. The spring and shell profiles
    # are narrower to leave daylight between the exposed load-bearing tubes.
    knee=np.array([side*1.17,-10.7,7.1])
    ankle=np.array([side*.61,-10.8,-9.18])
    upper=root.child(f'thigh{i}',(side*4.94,24.6,-1.8))
    lower=upper.child(f'shin{i}',knee)
    pad=lower.child(f'foot{i}',ankle)
    upper.disc((0,0,0),2.77,4.61,ARMOR,'x',18)
    bearing(upper,(2.19*side,0,0),side,2.43)
    upper.strut((0,0,0),knee,1.74,DARK,.7)
    upper.ram((1.1*side,-.51,-1.93),knee+[1.07*side,0,-1.84],.68)
    upper.tube([(-1.32*side,.22,-1),(-.82*side,-3.88,-1.26),
                (-.53*side,-6.92,1.57),knee],.36,BLACK,8)
    upright(upper,[(1.27*side,-9.6,7.71,1.21,.63),(.92*side,-6.3,5.77,2.71,1.68),
                   (.87*side,-1.02,2.06,2.57,1.72),(.63*side,1.08,1.42,2.5,1.29)],ARMOR)
    upper.mark(.51,.99,.17,.76,TEAM)
    upper.mark(.52,.98,.33,.39,GOLD,.12)
    # Single leading wedge continues over the knee. The return spring stays visible.
    upper.blade((1.88*side,-4.52,6.53),3.39,9.71,1.41,WHITE,
                (.97,.12*side,-.26*side),nose=.78)
    upper.mark(.06,.44,.62,.72,GOLD)
    upper.mark(.07,.43,.73,.76,ARMOR)
    louver(upper,.25,.31,.23,.24,5)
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
                (1.38*side,-7.84,-9.4),ankle],.33,DARK,8)
    # High knee deflector and flared rear tendon cover.
    upright(lower,[(1.76*side,-9.47,-7.1,.83,.5),(1.24*side,-6.16,-3.25,1.95,1.25),
                   (.21*side,-1.69,1.21,2.49,1.29),(0,.58,1.69,2.52,1.28),
                   (0,2.47,2.61,1.62,.63)],GRAY)
    lower.blade((.62*side,-1.71,1.29),3.89,6.24,1.58,NAVY,
                (2.32,.07*side,-.31*side),nose=.21)
    lower.mark(.01,.49,.09,.64,TEAM)
    lower.mark(.06,.44,.65,.68,WHITE)
    lower.disc((side*3.4,0,0),.39,.14,GOLD,'x',8,bevel=0)
    pad.disc((0,0,0),1.64,4.26,DARK,'x',12)
    bearing(pad,(2*side,0,0),side,1.43)
    pad.loft([(0,-2.35,-2.85,1.09,.74),(0,-1.51,-1.97,1.8,1.39),
              (0,-1.11,.54,2.26,1.91),(0,-1.74,3.12,2.2,.73)],ARMOR)
    for s in (-1,1):
        pad.loft([(s*.86,-1.79,.97,.92,1.12),(s*1.43,-1.43,3.38,1.14,1.25),
                  (s*1.63,-2.03,6.15,1.41,.86),(s*1.61,-2.53,8.61,1.16,.55)],DARK)
        pad.mark(.04,.46,.23,.84,WHITE)
        pad.mark(.05,.45,.67,.71,ARMOR,.13)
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
                (-s*.86,-.64,7.34,3.88,1.97)],WHITE)
        t.mark(.02,.48,.22,.24,ARMOR)
        t.mark(.02,.48,.42,.68,TEAM)
        t.mark(.03,.47,.71,.73,DARK)
        t.mark(.05,.45,.86,.98,GRAY)
        # Radiator above the actuator and an armored cooling intake below it.
        with frame(t,(1.03*s,4.23,-5.04),(-.13,0,0)):
            t.box((0,0,0),(5.41,.64,5.22),ARMOR,.16)
            t.vents(0,.46,0,4.81,4.41,7)
        t.grille(-s*.81,-.79,7.42,5.92,3.33,7)
        for i in (-1,1):
            t.disc((i*2.52-s*.81,.68,7.83),.21,.39,GOLD,'z',10)
        edge=.46 if s<0 else .015
        t.mark(edge,edge+.042,.24,.85,ARMOR,.13)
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
    # Keep the lower body on a uniform gait scale. The chest is deeper
    # vertically than the hip frame, with short swept-back shoulder armor.
    fit(m,(.60,.60,.60))
    t=m.child('turret',(0,16.59,.07))
    upright(t,[(0,-.18,.11,3.66,3.14),(0,3.33,1.17,4.84,3.99),
               (0,7.14,2.02,6.84,4.26),(0,10.21,3.02,5.82,3.15),
               (0,11.31,3.34,3.64,2.44)],ARMOR)
    for s in (-1,1):
        shoulder(t,s)
        t.tube([(s*2,1.31,-2.21),(s*3.6,3.93,-4.58),
                (s*4.07,8.16,-3.43),(s*6.14,8.49,1.32)],.57,BLACK)
        upright(t,[(s*.91,1.63,4.51,.84,.68),(s*2.46,5.94,5.57,2.11,1.72),
                   (s*3.28,8.83,6.32,2.56,1.62),(s*4.22,10.72,5.57,1.63,.96)],GRAY)
        t.mark(.53,.97,.34,.39,NAVY)
        t.mark(.55,.95,.66,.89,TEAM)
        t.ram((s*4.17,1.53,-1.51),(s*6.12,6.34,3.14),.57)
    # Recessed observation slit, protected by a wedge over brow and shoulders.
    t.loft([(0,11,-1.12,2.13,1.46),(0,12.34,2.53,3.12,2.71),
            (0,11.93,6.72,2.76,2.28),(0,10.21,9.52,1.67,1.1)],NAVY)
    t.loft([(0,12.68,-1.32,2.46,1.12),(0,13.49,3.79,3.46,2.29),
            (0,13.14,6.27,3.15,1.95),(0,11.53,10.07,2.46,.69)],WHITE)
    t.mark(.02,.48,.47,.49,ARMOR)
    t.mark(.18,.32,.03,.94,NAVY)
    t.mark(.2,.3,.71,.77,GRAY,.13)
    t.hatch(0,15.82,3.77,3.61,3.23,ARMOR)
    t.loft([(0,10.84,6.47,2.89,1.24),(0,10.55,8.83,2.42,.81),
            (0,10.23,10.11,2.09,.66)],BLACK)
    t.box((0,10.31,10.15),(3.76,.33,.19),GLOW,.09)
    t.box((.97,10.31,10.25),(1.31,.19,.04),LIGHT,0)
    sight(t,(0,9.57,10.23),3.61)
    t.box((-3.69,11.62,.86),(2.26,3.94,2.97),ARMOR,.14)
    t.strut((-3.71,13,.94),(-4.1,18.07,-.99),.119,STEEL,.56,8,brace=True)
    t.disc((-4.11,18.07,-.99),.16,.39,RED,n=8,bevel=0)
    # Bent manipulator, with the hand hanging forward of the elbow.
    t.disc((-10.88,2.32,-3.69),2.23,4.81,DARK,'x',16)
    bearing(t,(-13.12,2.32,-3.69),-1,1.84)
    t.ram((-9.16,6.79,2.48),(-9.42,2.01,-3.31),.81)
    t.strut((-10.51,7.61,1.94),(-10.87,2.32,-3.69),1.63,ARMOR,n=16)
    upright(t,[(-11.04,-3.86,2.94,1.62,1.61),(-11.21,-2.64,2.24,2.65,2.47),
               (-11.07,1.03,-1.81,2.61,2.36),(-10.74,3.24,-3.65,1.96,1.43)],TEAM)
    t.mark(.02,.48,.22,.38,WHITE)
    for side in (-1,1):
        t.strut((-11.21+side*.71,-3.01,2.42),(-11.11+side*.91,-5.43,4.48),
                .87,ARMOR,.65,n=10,brace=True)
    # The projecting arm pivots directly below the right shoulder.
    t.strut((10.49,7.36,1.84),(12.42,4.87,.5),2.12,DARK,n=16)
    t.ram((9.14,7.61,2.11),(9.14,4.73,.6),1.01)
    t.tube([(10.82,5.76,2.84),(14.54,5.19,.44),(14.22,3.26,-1.21),
            (13.64,2.27,1.39)],.58,BLACK,12)
    preserve_limits(t)
    fit(t,(.60,.67,.43),tree=False)
    p=t.child('pitch',(7.19,3.07,.22))
    p.disc((0,0,0),3.38,8.54,DARK,'x',24)
    bearing(p,(4.04,0,0),1,3.01)
    p.strut((4,0,0),(5.93,0,0),.71,TEAM,n=8,brace=True)
    p.loft([(0,.43,-8.64,2.08,2.14),(0,.23,-5.64,3.73,3.71),
            (0,0,5.32,3.76,3.39),(0,0,13.98,2.29,2.47)],NAVY)
    p.loft([(0,2.12,-6.44,2.41,1.33),(0,2.36,-1.22,3.58,1.82),
            (0,2.11,5.64,4.02,2.14),(0,1.61,11.42,3.13,1.68),
            (0,1.16,14.26,2.21,.97)],WHITE)
    p.mark(.02,.48,.28,.31,ARMOR)
    p.mark(.01,.49,.47,.71,TEAM)
    p.mark(.08,.42,.75,.78,ARMOR)
    louver(p,.25,.24,.21,.19,5)
    for side in (-1,1):
        p.loft([(side*2.93,-.41,2.36,.54,1.77),(side*3.45,-.07,5.64,1.11,2.24),
                (side*2.84,-.11,11.72,.88,1.81),(side*2.41,-.17,13.24,.56,1.22)],TEAM)
        p.mark(.02,.98,.46,.49,NAVY)
        p.mark(.02,.98,.52,.57,WHITE)
        p.strut((side*1.92,-2.39,.77),(side*1.29,-1.83,14.41),.48,STEEL,n=10)
    for z,r,h,c in [(13.76,2.74,2.33,ARMOR),(14.16,2.78,.46,GRAY),
                    (15.01,2.47,.97,DARK),(15.66,2.23,.51,STEEL)]:
        p.disc((0,0,z),r,h,c,'z',20)
    preserve_limits(p)
    slide=jacket(p,25.94,1.81,[(.64,1.07,.036,STEEL),(.71,1.19,.042,ARMOR),
                               (.79,1.12,.041,STEEL),(.86,1.21,.105,GRAY)],GLOW)
    for k in range(6):
        a=k*tau/6
        slide.strut((1.82*cos(a),1.82*sin(a),16.85),
                    (1.82*cos(a),1.82*sin(a),21.73),.22,NAVY,n=8)
    fit(p,(.49,.5,.49),tree=False)
    fit(slide,(.49,.5,.49))
    return m


def splayed_leg(root,i,hip,yaw,knee,toe):
    """Link offsets are body-aligned. Model the hardware in the radial plane."""
    radial=rotation(0,yaw)
    a=root.child(f'thigh{i}',hip)
    b=a.child(f'shin{i}',radial @ knee)
    c=b.child(f'foot{i}',radial @ toe)
    return a,b,c


def harrow_leg(m,i,s,rank):
    yaw=s*(pi/2-rank*.48)
    hip,knee,shoe=splayed_leg(m,i,(5.35*s,11.8,5.03*rank),yaw,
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
            knee.mark(.02,.48,.06,.21,WHITE)
            knee.mark(.01,.49,.21,.23,NAVY)
            knee.mark(.02,.48,.24,.58,TEAM)
            knee.mark(.04,.46,.59,.61,DARK)
            knee.mark(.12,.38,.63,.84,WHITE)
            louver(knee,.25,.43,.22,.17,5)
            for side in (-1,1):
                knee.strut((side*4.12,7.61,3.21),(side*3.76,5.52,11.31),
                           .28,STEEL,n=8)
                knee.disc((side*6.84,0,.81),.62,.31,GOLD,'x',8,bevel=0)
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
            shoe.mark(.07,.43,.17,.61,GRAY)
            shoe.mark(.04,.46,.62,.78,NAVY)
            shoe.mark(.16,.34,.82,.86,GOLD)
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
                   (0,-7.57,23.58,6.78,1.55),(0,-9.56,23.96,5.18,.94)],WHITE)
        # Center service door flanked by raised sacrificial runners. Keep
        # hardware above the contact lip during the full folding motion.
        leaf.mark(.01,.49,.03,.18,ARMOR)
        leaf.mark(.02,.48,.19,.22,GRAY)
        leaf.mark(.01,.49,.39,.41,DARK)
        leaf.mark(.01,.49,.42,.67,TEAM)
        leaf.mark(.01,.49,.68,.71,ARMOR)
        leaf.mark(.02,.48,.76,.79,GOLD)
        leaf.mark(.04,.46,.8,.98,NAVY)
        for rail in (-1,1):
            leaf.loft([(rail*8.29,2.43,4.39,1.58,1.14),
                       (rail*9.11,2.61,10.19,1.82,1.43),
                       (rail*8.91,1.46,14.36,1.71,1.53),
                       (rail*7.14,-1.51,19.84,1.16,.93)],NAVY)
            leaf.mark(.05,.45,.23,.52,ARMOR)
            leaf.mark(.13,.37,.29,.45,STEEL,.13)
            leaf.mark(.08,.42,.81,.87,GRAY)
        with frame(leaf,(0,4.13,8.36),(.11,0,0)):
            leaf.box((0,0,0),(11.71,.71,8.13),ARMOR,.19,slope=.93)
            leaf.hatch(0,.44,0,10.49,7.47,GRAY)
            for bolt in (-1,1):
                leaf.disc((bolt*3.81,.83,-2.34),.36,.34,DARK,n=8)
        for k in (-1,1):
            bearing(leaf,(k*9.31,0,0),k,2.32)
            leaf.ram((k*3.59,-.62,1.6),(k*3.61,-4.39,16.6),.92)
    preserve_limits(leaf)
    leaf.child("edge1" if s<0 else "edge2",(s*23.96,-9.56,0))
    fit(leaf,(.79,.91,.46))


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
    m.mark(.01,.49,.32,.36,ARMOR)
    m.mark(.02,.48,.64,.68,DARK)
    m.mark(.03,.47,.69,.98,WHITE)
    with frame(m,(0,16.81,25.59),(.51,0,0)):
        m.grille(0,0,0,12.06,5.81,9)
        for s in (-1,1):
            m.disc((s*5.51,2.89,.41),.36,.56,GOLD,'z',8)
    m.box((0,11.07,27.11),(16.51,1.91,1.46),DARK,.21)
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
    fit(m,(.79,.85,.61),tree=False)
    t=m.child('turret',(0,23.58,-.81))
    # A tall, rotating armored housing above the central load-bearing ring.
    t.disc((0,.57,0),15.58,2.21,NAVY,n=48)
    t.loft([(0,3.16,-17.41,7.76,2.82),(0,5.07,-13.91,13.82,5.33),
            (0,5.61,-6.37,16.72,5.79),(0,4.68,1.31,17.95,4.62),
            (0,3.38,5.26,16.16,2.91)],GRAY)
    t.mark(.02,.48,.16,.36,NAVY)
    t.mark(.02,.48,.48,.53,DARK)
    with frame(t,(0,9.99,-12.44),(-.17,0,0)):
        t.vents(0,.69,0,10.21,4.89,5)
    for s in (-1,1):
        t.loft([(s*8.93,4.09,-13.71,4.66,2.93),(s*10.41,5.33,-6.11,6.92,5.74),
                (s*11.42,4.22,5.34,6.64,5.62),(s*10.21,2.48,14.91,5.24,3.15),
                (s*9.04,2.07,17.17,3.65,1.33)],WHITE)
        t.mark(.01,.49,.19,.22,ARMOR)
        t.mark(.02,.48,.34,.38,GRAY)
        t.mark(.02,.48,.39,.62,TEAM)
        t.mark(.02,.48,.63,.66,NAVY)
        t.mark(.06,.44,.77,.79,ARMOR)
        with frame(t,(s*12.44,10.66,-4.44),(.1,-s*.04,-s*.12)):
            t.box((0,0,0),(6.61,1.21,10.47),NAVY,.14)
            t.vents(0,.74,0,5.96,9.47,9)
            for side in (-1,1):
                t.strut((side*3.16,1.02,-4.6),(side*3.16,1.02,4.6),.19,STEEL,n=8)
        t.box((s*16.34,5.74,-1.57),(2.09,4.06,11.71),ARMOR,.18,(.04,0,s*.16))
        for j in (-1,1):
            t.box((s*17.21,5.86,-1.57+j*2.93),(1.22,3.74,5.51),NAVY,.19)
            t.box((s*17.86,6.82,-1.57+j*2.93),(.33,.62,3.41),GRAY,.11)
        t.loft([(s*10.41,2.32,4.84,5.09,2.19),(s*11.07,3.07,11.4,5.56,2.6),
                (s*10.27,1.74,15.78,5.66,2.26),(s*8.86,1.24,18.67,3.57,1.26)],ARMOR)
        t.disc((s*5.37,6.06,5.41),3.44,3.26,ARMOR,'x',20)
        sight(t,(s*8.97,1.59,18.07),4.74)
    # One large recessed service hatch near the crown, offset gunner sight.
    t.disc((-5.19,11.47,-6.31),4.21,.84,ARMOR,n=32)
    t.disc((-5.19,11.92,-6.31),3.72,.62,NAVY,n=32)
    t.box((-5.19,12.38,-8.43),(2.64,.41,.73),STEEL,.13)
    t.loft([(6.43,10.24,-7.53,2.46,1.32),(6.43,11.21,-4.63,3.41,1.73),
            (6.43,10.86,-1.48,3.11,1.69)],GRAY)
    t.box((6.43,11.43,-1.47),(4.77,1.14,.78),BLACK,.14)
    t.box((6.43,11.43,-1.03),(4.17,.74,.13),GLOW)
    for i in range(8):
        a=tau*i/8
        t.disc((-5.19+3.17*cos(a),12.26,-6.31+3.17*sin(a)),.29,.17,
               STEEL,n=6,bevel=0)
    t.box((-5.19,12.31,-6.37),(3.79,.31,1.47),ARMOR,.14)
    t.box((-5.19,12.54,-6.37),(2.34,.15,.46),GRAY,0)
    # Roof-mounted optical station with recessed windows and a sprung mast.
    t.loft([(0,10.81,-10.44,4.17,1.22),(0,12.06,-7.41,5.16,2.17),
            (0,12.52,-1.38,5.31,2.46),(0,11.94,3.89,4.64,2.31)],ARMOR)
    t.loft([(0,12.63,-8.16,3.28,1.21),(0,13.57,-5.68,4.96,1.92),
            (0,13.81,1.51,4.72,1.94),(0,13.04,4.37,3.71,1.46)],WHITE)
    t.mark(.02,.48,.32,.58,TEAM)
    t.mark(.02,.48,.61,.65,ARMOR)
    sight(t,(0,13.17,4.34),6.48)
    t.disc((-6.71,12.2,-10.43),1.06,2.34,NAVY,n=12)
    t.disc((-6.71,13.41,-10.43),.71,.43,STEEL,n=12)
    t.strut((-6.71,13.41,-10.43),(-6.71,19.88,-10.84),.29,DARK,.66,8,brace=True)
    preserve_limits(t)
    fit(t,(.86,1.22,.86),tree=False)
    p=t.child("pitch",(0,7.39,4.65))
    # A thick enclosed mantlet holds the raised siege sleeve above the hull.
    p.loft([(0,.31,-4.81,3.91,3.42),(0,0,1.88,5.29,5.53),
            (0,0,13.14,5.13,5.34),(0,0,21.37,4.55,4.66)],ARMOR)
    p.loft([(0,3.21,-1.27,3.41,1.91),(0,4.76,1.41,4.53,1.81),
            (0,4.62,11.62,4.69,1.74),(0,3.12,19.31,3.79,1.62)],WHITE)
    p.mark(.01,.49,.42,.63,TEAM)
    p.mark(.03,.47,.71,.75,NAVY)
    louver(p,.25,.33,.21,.24,6)
    for side in (-1,1):
        p.strut((side*4.41,-2.09,5.62),(side*3.34,-2.89,21.28),.72,DARK,n=12)
        p.strut((side*4.21,3.06,3.32),(side*3.18,3.54,20.71),.56,STEEL,n=12)
    for z,r,d,c in [(20.11,5.18,3.4,NAVY),(20.42,5.29,.48,GOLD),
                    (22.34,4.69,1.54,GRAY),(23.53,4.39,1.04,STEEL)]:
        p.disc((0,0,z),r,d,c,'z',28)
    slide=jacket(p,42.09,3.56,[(.61,1.14,.04,ARMOR),(.68,1.08,.07,GRAY),
                               (.74,1.15,.04,NAVY),(.84,1.2,.11,ARMOR)])
    # Faceted terminal shroud, with a dark inset and paired pale ribs.
    slide.loft([(0,.12,31.07,4.11,3.82),(0,.32,33.32,5.16,4.51),
                (0,.27,37.83,5.16,4.51),(0,.05,39.85,4.12,4.12)],NAVY)
    slide.mark(.02,.98,.28,.37,GRAY)
    slide.mark(.02,.98,.69,.75,STEEL)
    for side in (-1,1):
        slide.strut((side*3.26,3.12,32.08),(side*3.31,3.09,39.29),.47,ARMOR,n=8)
        slide.box((side*5.07,.11,35.93),(.71,2.68,4.66),GRAY,.16)
    preserve_limits(slide)
    fit(p,(.98,1.01,.83),tree=False)
    fit(slide,(.98,1.01,.83))
    return m


def locust_leg(m,i,s,rank):
    # Equal radial travel on all three pairs. The middle links are mounted
    # perpendicular to the body and form the outside edge of each tripod.
    yaw=s*(pi/2-rank*.80)
    rise,reach,down,outward=4.8,9.05,13.45,9.3
    arm,knee,heel=splayed_leg(m,i,(4.1*s,9.8,2.48+7.07*rank),yaw,
                             (0,rise,reach),(0,-down,outward))
    flank=s*(rank or 1)
    with frame(arm,(0,0,0),(0,yaw,0)):
        arm.disc((0,.12,0),1.48,2.61,ARMOR,n=16)
        arm.disc((0,1.41,0),1.26,.41,DARK,n=16)
        arm.strut((0,0,0),(0,rise,reach),.89,DARK,.69)
        arm.ram((flank*.9,.12,.21),(flank*.91,rise-.42,reach+.31),.43)
        arm.tube([(-flank*.83,.5,.1),(-flank*1.03,1.05,2.66),
                  (-flank*1.07,rise-.54,reach+.44)],.25,BLACK,8)
        # A split yoke transmits the load through both sides of each knee.
        with frame(arm,(0,0,0),(-atan2(rise,reach),0,0)):
            for side in (-1,1):
                arm.loft([(side*.52,.59,.38,.42,.51),(side*.62,.89,2.66,.51,.76),
                          (side*1.02,.48,6.81,.37,.59),(side*1.35,0,10.24,.33,.54)],
                         GRAY,12,.5)
    with frame(knee,(0,0,0),(0,yaw,0)):
        knee.disc((0,0,0),1.39,3.51,DARK,'x',18)
        for a in (-1,1):
            bearing(knee,(a*1.74,0,0),a,1.16)
        knee.strut((0,0,0),(0,-down,outward),.79,NAVY,.44)
        knee.ram((flank*.57,-.34,-.98),(flank*.51,.96-down,outward-1.18),.43)
        knee.tube([(-.61*flank,-.11,-1.23),(-.67*flank,-4.19,1.12),
                   (-.49*flank,-down+3.09,outward-3.04),(0,-down,outward)],.18,BLACK,8)
        with frame(knee,(0,0,0),(atan2(down,outward),0,0)):
            length=(down**2+outward**2)**.5
            # Each narrow, swept strut ends in a tungsten ground spike.
            knee.loft([(0,.12,-2.31,.56,.31),(0,1.61,-1.57,1.17,.76),
                       (0,2.14,1.46,1.32,.91),(0,2.01,4.14,1.07,.83),
                       (0,1.21,length-2.91,.62,.67),(0,.22,length,.43,.39)],TEAM,16,.67)
            knee.mark(.02,.48,.06,.17,WHITE)
            knee.mark(.03,.47,.18,.2,ARMOR)
            knee.mark(.05,.45,.33,.37,GOLD)
            knee.mark(.01,.49,.52,.62,WHITE)
            knee.mark(.02,.48,.64,.98,ARMOR)
            knee.loft([(0,1.64,-1.84,.62,.31),(0,2.57,.06,1.12,.63),
                       (0,2.83,1.42,1.08,.44),(0,2.49,3.6,.91,.39)],WHITE,12,.43)
            louver(knee,.25,.46,.21,.44,4)
            knee.loft([(0,.07,-1.81,.74,.31),(0,.92,-.05,1.11,.68),
                       (0,1.19,3.73,1.04,.91),(0,.48,length-1.16,.42,.37)],DARK,12,.68)
    with frame(heel,(0,0,0),(0,yaw,0)):
        heel.disc((0,0,0),.79,1.87,ARMOR,'x',14)
        heel.loft([(0,-.14,-.86,.86,.47),(0,-.12,.01,.95,.83),
                   (0,-.44,.96,.83,.51),(0,-.92,1.94,.38,.23)],DARK,12,.61)
        heel.box((0,-.88,.11),(1.68,.54,1.99),BLACK,.18)


def locust():
    m=Carapace()
    for i in range(6):
        locust_leg(m,i+1,(-1,1)[i%2],1-i//2)
    # Exposed triangular truss joins each hip to the narrow central bus.
    m.loft([(0,7.06,-8.27,1.81,1.19),(0,7.34,-4.81,3.38,2.08),
            (0,7.88,2.24,3.73,2.01),(0,7.33,9.08,1.81,1.21)],ARMOR,16,.47)
    for side in (-1,1):
        for row in (-1,0,1):
            center=2.48+row*7.07
            m.strut((0,7.41,center-2.7),(side*4.1,7.04,center),1.38,DARK,.82,12)
            m.strut((0,7.16,center),(side*4.1,7.11,center),.86,ARMOR,1.01,12)
    m.loft([(0,6.13,-3.78,1.76,1.18),(0,6.51,2.67,3.43,1.74),
            (0,6.76,8.88,2.53,1.14)],GRAY,16,.67)
    sight(m,(0,7.14,9.29),3.52)
    m.disc((0,9.61,0),3.16,1.26,NAVY,n=24)
    m.disc((0,10.21,0),2.91,.49,STEEL,n=24)
    fit(m,(1,1,1),tree=False,lift=2.76)
    t=m.child('turret',(0,13.20,0))
    # Elevated energy buffer balanced against the forward forks. A dark gap
    # below the bow highlights the transition to the leg assembly.
    t.loft([(0,4.67,-11.21,2.44,1.94),(0,2.81,-5.44,2.61,2.33),
            (0,1.53,1.01,3.49,2.17),(0,1.69,5.41,2.16,1.79)],NAVY,20,.62)
    with frame(t,(0,5.86,-9.09),(.36,0,0)):
        t.loft([(0,0,-6.11,1.68,1.68),(0,.17,-4.88,3.19,2.96),
                (0,.21,-2.33,3.82,3.41),(0,0,2.38,3.79,3.32),
                (0,-.38,4.74,2.74,2.66),(0,-.71,5.6,2.08,2.09)],NAVY,28,.64)
        # Ceramic-insulated capacitor inside a two-piece thermal shroud.
        t.loft([(0,.44,-6.27,2.49,2.43),(0,.98,-3.89,3.96,2.99),
                (0,1.04,.11,4.11,3.08),(0,.69,2.89,3.94,2.81),
                (0,.42,4.94,2.75,1.96)],WHITE,20,.49)
        t.mark(.02,.48,.15,.18,ARMOR)
        t.mark(.01,.49,.39,.67,TEAM)
        t.mark(.04,.46,.69,.71,DARK)
        t.mark(.04,.46,.86,.92,GRAY)
        t.box((0,3.86,-1.27),(3.46,.73,6.63),NAVY,.14)
        t.vents(0,4.31,-1.27,2.55,5.79,7)
        for s in (-1,1):
            t.loft([(s*2.56,-.63,-5.41,.91,1.61),(s*3.16,-.32,-3.34,1.32,2.49),
                    (s*3.56,-.42,1.16,1.14,2.21),(s*2.89,-.73,4.13,.83,1.57)],
                   TEAM,16,.43)
            t.mark(.03,.97,.27,.31,NAVY)
            t.mark(.02,.98,.61,.72,GRAY)
            t.strut((s*2.81,2.47,-5.14),(s*3.42,2.38,3.4),.22,DARK,n=8)
            # External coolant return lines follow the lower edge of the housing.
            t.tube([(s*2.79,-1.72,-4.61),(s*3.48,-2.39,-2.23),
                    (s*3.28,-2.31,1.69),(s*2.73,-1.72,4.04)],.29,STEEL,8)
        for z,r,d,c in ((-5.61,2.73,.84,NAVY),(-6.26,2.06,.43,STEEL),
                        (-6.63,1.91,.42,BLACK),(-6.89,1.43,.32,GLOW)):
            t.disc((0,0,z),r,d,c,'z',20)
    for s in (-1,1):
        t.tube([(s*2.63,3.87,-9.53),(s*3.61,2.33,-7.42),
                (s*2.91,1.52,-3.82),(s*3.46,3.12,.31)],.52,BLACK,12)
        t.loft([(s*2.26,3.16,-4.31,.76,.62),(s*3.13,4.11,-1.31,.96,1.41),
                (s*3.53,3.93,2.19,1.03,1.93),(s*3.44,3.41,4.53,.66,1.27)],
               GRAY,16,.54)
        t.mark(.01,.49,.29,.53,NAVY)
        t.mark(.03,.47,.57,.61,GOLD)
        bearing(t,(s*4.37,3.81,1.92),s,1.51)
    fit(t,(1.12,.73,1.04),tree=False)
    p=t.child("pitch",(0,2.78,1.99))
    p.disc((0,0,0),2.36,6.68,ARMOR,'x',24)
    p.disc((0,0,1.61),3.21,5.49,DARK,'z',24)
    for z,r,h,c in [(3.11,3.43,.62,STEEL),(4.36,3.61,1.17,WHITE),
                    (7.22,3.14,5.12,GOLD),(9.92,3.61,.92,WHITE),
                    (10.93,3.52,1.14,NAVY),(11.83,2.79,.76,ARMOR),
                    (12.24,2.44,.28,BLACK),(12.31,1.68,.27,GLOW)]:
        p.disc((0,0,z),r,h,c,'z',28)
    for j in range(8):
        p.disc((0,0,4.97+j*.59),3.21,.23,DARK,'z',28,bevel=0)
    # Independently swept profiles form the fork's rigid saddle, porcelain
    # contact blocks and exposed return lines. Leave daylight down the center.
    fork=p.child('slide',(0,0,0))
    for s in (-1,1):
        Forging.loft(fork,[(s*2.73,0,1.47,1.21,1.49),(s*4.79,.16,4.61,1.83,2.97),
                           (s*6.24,.27,8.51,1.73,2.43),(s*6.42,.29,16.11,1.29,1.92),
                           (s*3.57,0,22.44,1.02,1.33)],NAVY)
        # Upper shields have a long, tapered outer edge.
        Forging.loft(fork,[(s*2.97,.82,1.49,1.16,1.37),(s*5.34,1.33,4.38,1.93,2.43),
                           (s*6.54,1.81,9.64,2.16,1.79),(s*6.71,1.47,14.86,1.81,1.52),
                           (s*5.64,.84,18.61,1.42,1.16)],WHITE)
        fork.mark(.01,.49,.19,.22,ARMOR)
        fork.mark(.02,.48,.29,.59,TEAM)
        fork.mark(.02,.48,.61,.65,GRAY)
        louver(fork,.25,.49,.24,.34,7)
        Forging.loft(fork,[(s*6.69,.11,6.72,.77,1.53),(s*7.57,-.24,9.54,1.47,2.22),
                           (s*7.61,-.31,14.98,1.05,1.72),(s*5.41,-.29,20.42,.71,1.28)],TEAM)
        fork.mark(.01,.99,.31,.35,ARMOR)
        fork.mark(.01,.99,.69,.79,WHITE)
        # Bright charging elements stay behind the armature's dark inner lip.
        fork.tube([(s*3.78,-.31,5.49),(s*4.16,.61,9.13),(s*4.64,.47,13.24),
                   (s*4.71,.28,16.14),(s*3.32,.12,20.72)],
                  [.38,.41,.39,.37,.25],GLOW,12)
        fork.tube([(s*5.66,-1.29,6.74),(s*6.17,-2.41,9.68),(s*6.36,-1.78,15.23),
                   (s*3.53,-.84,21.68)],.32,STEEL,10)
        Forging.loft(fork,[(s*5.78,.17,17.26,1.41,1.76),(s*5.16,.08,19.32,1.55,1.87),
                           (s*3.43,0,22.91,1.27,1.43),(s*2.42,0,24.42,1.02,.93)],ARMOR)
        fork.mark(.02,.98,.18,.29,GOLD)
        fork.mark(.04,.46,.41,.66,GRAY)
        fork.tube([(s*3.91,.08,21.49),(s*2.53,.01,23.91),(s*1.89,0,24.83)],
                  [.68,.73,.55],STEEL,12)
        fork.disc((s*1.89,0,24.91),.57,.39,LIGHT,'z',16,bevel=0)
    anchor_rim(fork)
    fork.child('muzzle',(0,0,25.16))
    fit(p,(.8,.79,.69),tree=False)
    fit(fork,(.8,.79,.69))
    return m


if __name__ == '__main__':
    for model in (lynx,harrow,locust):
        model().save(model.__name__)
