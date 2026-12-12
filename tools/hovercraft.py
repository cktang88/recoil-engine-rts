"""Skate surface-effect skirmisher and Osprey compound lift gunship.

Run python tools/hovercraft.py in the repository root. Each craft has
two rotary joints and a complete azimuth, elevation and recoil hierarchy.
"""
from math import pi, cos, sin, tau
import numpy as np
from bastion import anchor_rim, frame
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface, xy
from wisp import chine, foil, turbine


def swivel(m,pos,lift,w):
    """Drop or raise the trunnion clear of the body before adding its slide."""
    t=m.child('turret',pos)
    for k,r,h,col in [(0,1.12,.22,DARK),(.14,.99,.12,STEEL),(.28,1,.23,ARMOR)]:
        t.disc((0,k*lift,0),r*w,h*w,col,n=32)
    for s in (-1,1):
        x=s*.86*w
        t.box((x,lift*.66,0),(.33*w,abs(lift)*1.12,.99*w),GRAY,.24)
        t.pivot(x+.08*w*s,lift,0,.41*w,s)
    p=t.child('pitch',(0,lift,0))
    p.disc((0,0,0),.19*w,1.79*w,DARK,'x',16)
    return p


def round_model(p):
    """White ceramic body, amber collar and dark seeker under a clear cap."""
    p.loft([(0,0,-8.3,1.35,1.35),(0,0,-7.1,1.78,1.78),
            (0,0,5.42,1.78,1.78),(0,0,7.49,1.56,1.56),
            (0,0,8.94,1.18,1.18)],WHITE,24,1)
    p.disc((0,0,-8.27),1.52,1.31,DARK,'z',20,taper=1.08)
    p.disc((0,0,-8.91),1.04,.21,BLACK,'z',20)
    p.disc((0,0,5.16),1.82,1.52,GOLD,'z',24,taper=.99)
    p.loft([(0,0,8.52,1.34,1.34),(0,0,9.89,1.02,1.02),
            (0,0,11.62,.48,.48),(0,0,11.95,.19,.19)],DARK,20,1)
    for j in range(4):
        with frame(p,(0,0,0),(0,0,pi/4+j*pi/2)):
            foil(p,1,GRAY,[(1.29,0,-2.5,-8.66,.34),(2.95,0,-6.74,-8.67,.15)])
            foil(p,1,WHITE,[(1.48,0,4.03,1.04,.28),(2.45,0,1.91,1.05,.12)])


def launcher(m):
    # The two spare rounds rest either side of the raised center guide.
    # Only the firing position recoils. All three share pitch and traverse.
    p=swivel(m,(0,8.97,-3.91),6.4,6.92)
    chine(p,ARMOR,[(-10.62,0,6.69,-3.02,-.61),(-6.76,0,8.56,-3.47,-1.13),
                   (3.15,0,8.44,-3.23,-1.19),(8.58,0,3.47,-2.83,-1.23)])
    for s in (-1,1):
        with frame(p,(s*5.97,-.55,-2.1)):
            p.box((0,-1.83,-.84),(5.38,1.28,13.18),DARK,.23)
            round_model(p)
            p.loft([(2.59*s,-.63,-8.21,.4,.82),(2.77*s,-.26,-5.98,.58,1.83),
                    (2.69*s,-.42,-.24,.57,1.94),(2.74*s,-.82,5.27,.32,.87)],TEAM,12,.5)
            for z in (-2.22,3.46):
                p.disc((0,0,z),1.91,.56,ARMOR,'z',24)
        p.tube([(s*3.17,-2.32,-8.46),(s*3.18,-.32,-7.51),
                (s*3.11,.11,-5.36),(s*2.82,-1.42,6.24)],.36,STEEL,10)
    p.box((0,-1.81,.76),(4.71,1.02,16.51),DARK,.21)
    p.disc((0,0,-8.31),2.18,1.48,ARMOR,'z',24)
    p.disc((0,0,-2.48),1.99,1.06,STEEL,'z',24)
    d=p.child('slide',(0,0,0))
    round_model(d)
    anchor_rim(d)
    d.child('muzzle',(0,0,12.))


def lift_well(m,s):
    # The two low side wells pump into a continuous skirt. Their dark
    # bellmouths stay unobstructed even from directly overhead.
    x,z=s*16.79,1.12
    for y,r,b,h,mat in [(4.08,8.11,2.39,3.58,BLACK),(6.37,8.49,2.03,2.12,DARK),
                         (7.94,8.38,2.33,1.42,TEAM),(8.41,6.59,.65,.61,ARMOR)]:
        m.ring((x,y,z),r,b,h,mat,48)
    m.disc((x,3.8,z),6.89,.76,BLACK,n=32)
    fan=m.child('fan1' if s<0 else 'fan2',(x,6.47,z))
    turbine(fan,5.75,9,1.96,s*.39)
    for i in range(3):
        a=i*tau/3+.17
        m.strut((x,8.11,z),(x+6.79*cos(a),8.48,z+6.79*sin(a)),.24,DARK,1.64,8)
    m.disc((x,8.31,z),1.58,.84,DARK,n=20)
    m.disc((x,8.78,z),1.04,.21,TEAM,n=16)
    # Flared aft hull wraps around the drive outlets and carries the rudders.
    m.loft([(15.57*s,6.26,-17.96,4.11,2.91),(16.15*s,5.94,-14.42,5.33,3.58),
            (17.1*s,5.81,-9.17,6.16,3.17),(17.45*s,5.11,-6.17,6.74,2.29)],ARMOR,24,.46)
    chine(m,TEAM,[(-17.42,15.81*s,4.66,6.28,9.86),(-13.,16.26*s,5.68,6.76,10.84),
                  (-8.71,17.38*s,5.9,6.15,9.44),(-5.06,17.56*s,5.31,6.12,8.53)])
    with frame(m,(s*15.57,6.42,-17.96),(0,pi,0)):
        m.box((0,0,0),(8.37,5.64,1.54),DARK,.31)
        m.box((0,0,.68),(7.71,4.76,.79),BLACK,.27)
        for dx in (-2.24,0,2.24):
            m.box((dx,0,1.08),(.41,4.15,1.42),GRAY,.14,(0,-.21*s,0))
    foil(m,s,TEAM,[(7.34,19.23,-7.82,-18.14,1.91),(10.38,20.6,-10.3,-19.48,1.21),
                   (13.37,22.48,-15.21,-20.12,.61)],True)
    m.box((s*22.24,13.09,-18.43),(.71,.56,2.42),LIGHT if s>0 else RED,.18)
    # Tapered splash guard, connecting the front lip to the outside of the duct.
    foil(m,s,ARMOR,[(9.,5.18,18.34,5.98,2.88),(19.,5.67,12.41,7.79,2.76),
                    (24.12,6.14,6.37,3.22,1.91)])
    foil(m,s,TEAM,[(7.62,6.69,18.33,6.61,1.69),(18.84,7.23,12.63,7.81,1.17),
                   (24.12,7.23,6.28,3.44,.88)])


def skate():
    m=Surface()
    # A continuous rubber air dam and a single unbroken chisel-shaped prow.
    m.loft([(0,4.63,-18.55,12.01,1.94),(0,4.31,-13.11,18.55,2.55),
            (0,4.11,-6.3,21.32,2.44),(0,4.16,5.38,21.68,2.32),
            (0,4.44,11.4,17.86,2.32),(0,5.1,18.63,9.27,1.92),
            (0,6.37,21.31,5.2,.93)],BLACK,36,.41)
    m.loft([(0,6.81,-19.71,6.72,1.01),(0,6.87,-13.42,12.03,1.86),
            (0,6.64,-4.,10.78,2.36),(0,6.55,5.04,11.61,2.17),
            (0,6.8,11.06,13.11,1.55),(0,6.81,18.87,8.02,1.21),
            (0,7.12,21.57,5.38,.69)],NAVY,24,.39)
    chine(m,TEAM,[(6.18,0,9.32,6.22,8.57),(10.41,0,14.77,6.67,8.36),
                  (18.79,0,9.13,6.45,7.9),(21.84,0,5.43,6.66,7.73)])
    # Recessed central keel covers the duct between the wells.
    chine(m,DARK,[(3.81,0,5.88,7.27,9.06),(10.37,0,5.43,7.91,8.85),
                  (16.76,0,3.17,7.27,8.44)])
    chine(m,NAVY,[(3.81,0,5.42,8.28,9.22),(10.37,0,4.91,8.43,9.01),
                  (16.31,0,2.81,7.91,8.64)])
    for s in (-1,1):
        lift_well(m,s)
    # The smoked glass strip under the beak is the sole front-facing sensor.
    m.loft([(0,7.21,19.28,7.73,.71),(0,7.07,21.86,5.28,.81),
            (0,7.03,22.27,4.96,.62)],DARK,16,.43)
    m.box((0,7.04,22.27),(7.38,.67,.27),GLOW,.18)
    m.box((0,7.03,22.46),(2.67,.25,.11),LIGHT,.04)
    m.loft([(0,7.32,-20.13,5.31,1.84),(0,8.46,-16.14,6.77,2.52),
            (0,8.78,-12.86,6.04,2.56),(0,8.31,-9.11,5.19,1.48)],TEAM,24,.47)
    launcher(m)
    return m


def rotor(m,s):
    # Large three-blade proprotors. A compact transmission joins the rotor
    # hub to the spindles below, leaving most of each blade in clean air.
    r=m.child('fan1' if s<0 else 'fan2',(s*24.66,26.11,2.41))
    for i in range(3):
        with frame(r,(0,0,0),(0,i*tau/3+.27,0)):
            r.disc((2.88,0,0),.68,3.97,STEEL,'x',16)
            r.disc((4.02,0,0),.89,1.82,DARK,'x',16)
            with frame(r,(0,0,0),(s*.31,0,0)):
                foil(r,1,ARMOR,[(4.08,0,.82,-.9,.83),(5.74,0,1.62,-1.63,.63),
                     (9.37,0,1.87,-1.58,.57),(17.11,.37,1.52,-1.39,.39),
                     (19.46,.69,.99,-1.51,.28),(20.23,.87,.11,-1.76,.22)])
                foil(r,1,STEEL,[(5.53,.12,1.59,1.13,.33),(9.41,.12,1.94,1.39,.27),
                      (16.77,.47,1.65,1.18,.21),(19.37,.76,1.09,.57,.12)])
                foil(r,1,GOLD,[(18.16,.69,1.21,-1.39,.18),(19.54,.85,.79,-1.47,.18)])
    for y,rad,h,col in [(-.98,2.26,1.2,ARMOR),(-.13,2.02,.76,DARK),(.52,2.36,.72,ARMOR)]:
        r.disc((0,y,0),rad,h,col,n=24)
    r.ellipsoid((0,.86,0),(2.13,1.85,2.13),GRAY,n=24,rings=14)


def nacelle(m,s):
    # The gearbox is forward of the main exhaust trunk. Dark inlet scoops
    # sit below the transmission and feed the aft turbine.
    x=s*24.66
    m.loft([(x,15.97,-14.51,3.24,3.21),(x,15.88,-9.89,4.81,4.93),
            (x,16.27,-2.74,6.41,6.83),(x,16.77,3.44,6.78,7.21),
            (x,16.31,9.16,5.88,5.07),(x,15.4,10.78,5.41,3.46)],ARMOR,32,.76)
    m.loft([(x,17.37,-10.84,3.91,3.7),(x,17.51,-5.85,5.85,5.13),
            (x,17.22,.72,6.82,6.79),(x,17.33,4.02,6.93,6.8),
            (x,17.02,9.31,6.17,4.76),(x,17.01,10.86,5.26,2.24)],TEAM,28,.69)
    # Rounded intake lip, turned inwards to reveal its depth from below.
    dx,dy=xy(40,.65)
    def intake(rows,mat):
        rings=[np.column_stack((x+dx*rx,y+dy*ry,np.full(40,z)))
               for z,y,rx,ry in rows]
        m._skin(np.array(rings),mat,caps=False)
    lip=(13.67,14.45,4.92,3.17)
    intake([(8.37,14.36,5.94,3.68),(11.65,14.41,5.87,3.96),
            (13.04,14.45,5.69,3.83),(13.48,14.45,5.46,3.71),
            (13.79,14.45,5.12,3.38),lip],GRAY)
    intake([lip,(13.29,14.46,4.63,2.97),(12.57,14.46,4.46,2.84),
            (11.18,14.46,4.23,2.74)],DARK)
    m.loft([(x,14.47,10.06,4.79,3.31),(x,14.48,11.35,4.46,2.96)],BLACK,24,.58)
    m.box((x,14.58,12.23),(.39,6.29,2.18),ARMOR,.18)
    for dx in (-2.26,2.26):
        m.box((x+dx,14.42,11.97),(.17,5.81,1.08),ARMOR,.16)
    m.loft([(x,18.74,9.68,4.13,2.51),(x,18.11,11.61,5.24,1.23),
            (x,18.12,12.48,4.43,.59)],TEAM,20,.63)
    for y,r,h,c in [(23.,4.23,1.27,DARK),(23.68,3.89,1.32,TEAM),(24.43,2.76,.71,STEEL),
                    (24.99,2.44,.73,DARK)]:
        m.disc((x,y,2.41),r,h,c,n=32,taper=.89)
    for z,r,d,col in [(-13.11,4.12,2.61,GRAY),(-15.,3.88,2.15,ARMOR),
                       (-16.04,3.46,1.42,STEEL),(-16.86,3.21,.34,BLACK)]:
        m.disc((x,15.97,z),r,d,col,'z',28,taper=1.08)
    m.disc((x,15.97,-17.13),2.58,.33,DARK,'z',28)
    m.disc((x,15.97,-17.31),1.96,.14,BLACK,'z',28)
    m.loft([(x,15.12,-2.33,7.01,.62),(x,15.13,1.23,7.21,.74),
            (x,15.13,4.21,7.23,.62)],NAVY,16,.66)
    m.box((x+s*7.13,15.19,3.1),(.37,.68,2.15),RED if s<0 else LIGHT,.23)
    rotor(m,s)


def outrigger(m,s):
    # A deep through-wing houses the cross drive. The swept joint fairing
    # turns downward into a circular tilting spindle on the outer panel.
    foil(m,s,DARK,[(4.,16.26,10.38,-10.01,6.71),(12.1,16.87,8.78,-9.11,4.66),
                   (19.15,17.17,7.43,-6.12,3.19),(23.,17.18,7.,-4.,2.74)])
    foil(m,s,WHITE,[(5.21,18.28,10.39,-8.44,4.66),(11.44,18.37,9.11,-7.72,3.35),
                    (16.21,18.43,8.19,-6.11,2.32),(19.26,18.17,7.42,-4.27,1.78)])
    foil(m,s,GRAY,[(9.1,17.21,-8.26,-10.44,1.94),(17.54,17.64,-5.31,-8.24,1.61)])
    m.disc((s*17.42,16.83,1.96),4.47,5.03,TEAM,'x',24)
    m.disc((s*18.23,16.83,1.96),4.69,.84,DARK,'x',24)
    m.disc((s*18.87,16.83,1.96),4.63,.44,STEEL,'x',24)
    m.ram((s*7.14,11.02,-3.86),(s*18.79,14.73,-.93),.76)


def keel(m,s):
    # Armored gear sponson under the cabin. The lower runner continues
    # beyond its shock struts to meet the ground at a shallow angle.
    x=s*8.91
    m.loft([(s*6.4,10.11,-20.37,1.06,1.9),(s*8.,9.22,-14.62,2.67,3.16),
            (x,8.69,-4.61,3.94,3.87),(x,8.69,6.42,3.74,3.53),
            (s*7.16,9.74,16.02,2.81,2.5),(s*5.26,10.12,20.44,1.63,1.51)],ARMOR,24,.68)
    m.loft([(s*7.74,10.83,-14.27,2.21,1.91),(x,10.21,-4.49,4.12,2.92),
            (x,10.16,5.82,4.11,2.76),(s*7.11,10.48,16.35,2.64,1.88),
            (s*6.68,10.77,17.11,1.74,1.51)],TEAM,24,.54)
    for z in (-7.,7.):
        m.ram((x,2.38,z),(x-s*2.09,7.83,z-1.51),.72)
        m.strut((x,2.34,z),(x+.92*s,6.56,z+1.23),.69,DARK)
    m.tube([(x,4.31,-11.57),(x,2.26,-8.69),(x,2.1,-4.26),
            (x,2.1,7.51),(x,2.84,10.21),(x,4.17,12.16)],.66,DARK)
    m.box((x,2.03,0),(2.3,1.18,18.37),ARMOR,.32)


def boom(m,s):
    # Two swept longerons carry the H-tail, leaving an open central slot.
    m.loft([(s*10.42,15.17,-36.12,1.01,1.73),(s*10.11,15.06,-32.61,1.93,2.14),
            (s*9.1,14.26,-22.43,2.41,2.82),(s*8.85,14.14,-15.12,3.06,3.46),
            (s*7.83,14.84,-4.24,4.12,4.73)],NAVY,20,.63)
    m.loft([(s*10.32,16.66,-34.11,1.09,.74),(s*9.69,16.38,-26.44,1.89,1.16),
            (s*9.13,16.54,-16.34,2.62,1.68),(s*7.93,17.18,-4.12,3.76,2.04)],WHITE,20,.62)
    foil(m,s,DARK,[(10.37,9.56,-28.3,-34.2,1.47),(15.71,10.24,-23.18,-35.57,2.09),
                   (28.44,14.97,-31.72,-37.86,.73)],True)
    foil(m,s,TEAM,[(15.6,10.58,-24.38,-33.7,2.14),(23.45,13.26,-28.63,-34.97,1.46),
                    (28.58,15.19,-31.63,-36.14,.75)],True)
    m.box((s*14.93,28.51,-36.33),(.81,.54,1.88),RED,.18)
    foil(m,s,WHITE,[(0,16.51,-28.94,-35.81,1.74),
                    (11.04,16.86,-29.21,-35.67,1.11)])


def chin_mount(m):
    p=swivel(m,(0,8.61,21.85),-5.23,3.96)
    p.loft([(0,0,-5.,1.92,1.64),(0,0,-2.41,2.68,2.46),
            (0,0,3.14,2.61,2.2),(0,0,5.57,1.9,1.69)],ARMOR,20,.48)
    for s in (-1,1):
        p.box((s*2.23,.13,1.32),(1.12,3.67,6.87),TEAM,.26)
    p.disc((0,0,5.52),1.74,1.37,STEEL,'z',20)
    d=p.child('slide',(0,0,0))
    d.disc((0,0,10.09),.95,9.74,DARK,'z',20)
    for z,r,h,c in [(7.,1.42,.85,ARMOR),(11.82,1.33,.85,GRAY),(14.12,1.38,1.2,ARMOR),
                    (14.94,1.07,.52,STEEL),(15.29,.86,.28,BLACK)]:
        d.disc((0,0,z),r,h,c,'z',20)
    for j in range(8):
        x=1.06*cos(tau*j/8)
        y=1.06*sin(tau*j/8)
        d.strut((x,y,6.79),(x,y,14.33),.18,STEEL,n=8)
    anchor_rim(d)
    d.child('muzzle',(0,0,15.51))


def cockpit(m):
    # A single panoramic visor with armored posts. The broad overhanging
    # sill shades the lower glass and doubles as a fairing for the sensor.
    m.loft([(0,13.74,-18.78,5.44,3.29),(0,13.81,-13.11,8.72,5.61),
            (0,13.43,-6.98,10.36,8.31),(0,13.6,6.47,10.21,8.84),
            (0,13.66,15.21,8.84,6.34),(0,13.06,23.17,7.51,4.51),
            (0,12.71,26.21,5.14,2.61)],NAVY,36,.64)
    m.loft([(0,16.71,-17.21,6.16,2.61),(0,16.89,-12.46,9.16,4.21),
            (0,17.67,-4.81,10.01,5.36),(0,17.78,5.91,10.04,6.01),
            (0,17.83,13.77,10.15,5.51),(0,17.91,15.21,9.74,5.26)],WHITE,32,.59)
    glass=[(14.4,0,9.73,13.81,22.96),(19.66,0,9.07,13.53,22.4),
           (24.11,0,7.81,13.44,19.72),(27.68,0,6.54,13.43,15.61)]
    chine(m,BLACK,glass,.36,.58)
    # Straight sections follow the glazing facets from quarter lights to nose.
    for a,b in zip(glass,glass[1:]):
        m.strut((0,a[4],a[0]),(0,b[4],b[0]),.24,GRAY)
    for s in (-1,1):
        for a,b in zip(glass,glass[1:]):
            m.strut((s*.64*a[2],a[4],a[0]),(s*.64*b[2],b[4],b[0]),.21,ARMOR)
        for z,_,w,lo,hi in glass[:2]:
            h=hi-.58*(hi-lo)
            m.strut((0,hi,z),(s*.64*w,hi,z),.32,WHITE)
            m.strut((s*.64*w,hi,z),(s*w,h,z),.32,WHITE)
            m.strut((s*w,h,z),(s*w,lo,z),.32,WHITE)
        chine(m,WHITE,[(7.03,s*9.12,1.11,10.69,15.34),(16.17,s*8.44,1.54,11.28,15.16),
                       (23.12,s*7.18,1.17,10.38,14.71),(27.78,s*5.64,1.01,11.21,14.15)])
        m.box((s*8.37,13.71,22.24),(.74,1.17,3.31),DARK,.18,(.13,-.23*s,0))
        m.box((s*8.57,13.89,22.31),(.56,.53,2.79),LIGHT,.17,(.13,-.23*s,0))
    m.loft([(0,11.63,18.43,8.51,2.89),(0,12.11,24.41,7.74,3.02),
            (0,12.39,27.92,6.56,2.98),(0,12.66,29.42,4.97,2.49),
            (0,12.71,30.04,3.72,2.14)],WHITE,24,.57)
    m.loft([(0,12.64,28.77,4.56,1.82),(0,12.72,30.37,3.54,1.91),
            (0,12.79,31.16,2.99,1.29)],DARK,20,.48)
    for s in (-1,1):
        m.disc((s*1.4,12.82,31.17),.94,.39,ARMOR,'z',24)
        m.disc((s*1.4,12.82,31.39),.72,.21,GLOW,'z',24)
    # One large access plate defines the shoulder behind the glazing.
    m.loft([(0,20.8,-8.36,5.96,1.58),(0,21.86,-2.36,6.18,2.09),
            (0,22.26,8.84,6.34,1.99),(0,21.93,14.31,6.18,1.98)],TEAM,24,.48)
    m.box((0,23.96,4.41),(9.67,.59,11.66),DARK,.27)
    m.box((0,24.23,4.41),(8.96,.31,10.92),TEAM,.28)
    m.box((0,24.49,.87),(3.43,.36,.83),ARMOR,.24)
    m.box((0,24.66,.87),(2.1,.21,.46),BLACK,.17)


def osprey():
    m=Surface()
    cockpit(m)
    for s in (-1,1):
        nacelle(m,s)
        outrigger(m,s)
        keel(m,s)
        boom(m,s)
    chin_mount(m)
    return m


if __name__=='__main__':
    skate().save('skate')
    osprey().save('osprey')
