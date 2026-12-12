"""Skate surface-effect skirmisher and Osprey compound lift gunship.

Run python tools/hovercraft.py in the repository root. Each craft has
two rotary joints and a complete azimuth, elevation and recoil hierarchy.
"""
from math import pi, cos, sin, tau
import numpy as np
from bastion import anchor_rim, frame
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface, xy
from needle import shell
from wisp import chine, foil, turbine


def swivel(m,pos,lift,w):
    """Drop or raise the trunnion clear of the body before adding its slide."""
    t=m.child('turret',pos)
    base=min(w,8.54)
    for k,r,h,col in [(0,1.12,.22,DARK),(.14,.99,.12,STEEL),(.28,1,.23,ARMOR)]:
        t.disc((0,k*lift,0),r*base,h*base,col,n=32)
    for s in (-1,1):
        x=s*.86*w
        t.box((x,lift*.66,0),(.33*w,abs(lift)*1.12,.99*w),GRAY,.24)
        t.pivot(x+.08*w*s,lift,0,.41*w,s)
    p=t.child('pitch',(0,lift,0))
    p.disc((0,0,0),.19*w,1.79*w,DARK,'x',16)
    return p


def round_model(p):
    """A row of three amber-banded ceramic bodies sits in hexagonal housings."""
    p.loft([(0,0,-10.23,1.91,1.91),(0,0,-8.64,2.27,2.27),
            (0,0,10.53,2.27,2.27),(0,0,12.14,2.14,2.14),
            (0,0,14.73,1.46,1.46)],WHITE,28,1)
    p.disc((0,0,-10.11),2.11,1.56,DARK,'z',24,taper=1.07)
    p.disc((0,0,-10.9),1.71,.23,BLACK,'z',20)
    p.disc((0,0,10.78),2.29,1.17,GOLD,'z',24,taper=.99)
    p.disc((0,0,9.94),2.31,.22,ARMOR,'z',24)
    p.loft([(0,0,13.49,1.87,1.87),(0,0,14.94,1.41,1.41),
            (0,0,16.68,.67,.67),(0,0,17.06,.29,.29)],DARK,24,1)
    p.disc((0,0,13.52),1.94,.28,STEEL,'z',24,taper=.93)


def launcher(m):
    # Two reserve cassettes flank the raised central guide. The yoke
    # carries a single center slide and staggered outboard housings.
    p=swivel(m,(0,8.97,-2.16),7.37,10.18)
    shell(p,[(0,-.81,-12.4,8.91,2.69,1.28),(0,-.83,-9.63,10.21,3.41,1.33),
             (0,-.84,2.68,10.63,3.31,1.87),(0,-1.67,8.38,9.83,1.74,1.01)],ARMOR)
    for s in (-1,0,1):
        with frame(p,(s*7.07,0 if not s else -.42,0 if not s else -1.21)):
            shell(p,[(0,0,-11.12,2.97,2.91,1.24),(0,0,-9.43,3.46,3.44,1.26),
                     (0,0,7.11,3.38,3.36,1.17),(0,0,9.22,3.12,3.06,1.17)],NAVY)
            for z in (-9.34,6.28):
                shell(p,[(0,0,z-.61,3.56,3.59,1.15),(0,0,z+.61,3.56,3.59,1.15)],DARK)
                p.box((0,3.63,z),(2.39,.29,1.32),GRAY,.09)
                for a in (-1,1):
                    p.disc((a*.74,3.82,z),.16,.19,STEEL,n=6,bevel=0)
            p.disc((0,0,9.15),3.17,1.36,ARMOR,'z',8,bevel=0)
            with frame(p,(0,0,9.88),(pi/2,0,0)):
                p.ring((0,0,0),3.24,.52,.71,WHITE,n=8,brace=True)
                p.disc((0,-.23,0),2.72,.51,BLACK,n=12,bevel=0)
            shell(p,[(0,3.16,-8.47,2.14,.37,.19),(0,3.32,-7.13,2.53,.71,.31),
                     (0,3.35,4.27,2.51,.71,.33),(0,3.2,5.43,2.19,.42,.21)],
                  WHITE if not s else TEAM)
            p.vents(0,4.04,-4.73,3.76,4.11,5)
            p.hatch(0,4.08,1.21,3.64,5.04,GRAY if not s else WHITE)
            if s:
                round_model(p)
                p.box((s*3.28,.07,2.76),(1.39,5.71,9.12),TEAM,.18)
                p.box((s*3.89,.06,4.28),(.43,4.76,4.83),WHITE,.18)
                p.box((s*4.18,.12,4.28),(.21,3.76,2.94),DARK,.15)
                for z in (-.87,1.21):
                    p.box((s*4.27,0,4.21+z),(.21,3.18,.33),STEEL,.12)
                p.pivot(s*3.45,.32,-3.94,3.05,s)
                p.strut((s*4.28,-2.27,-9.34),(s*4.28,-2.27,5.16),.26,DARK)
    d=p.child('slide',(0,0,0))
    round_model(d)
    anchor_rim(d)
    d.child('muzzle',(0,0,17.12))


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


def deck_plates(m,s):
    """Skate bow plating, pressure-duct access and rim-replacement panels."""
    # The segmented intake liner is removable from above. Attach each
    # scalloped part to the dark load ring at the two ends of its arc.
    x,z=s*16.79,1.12
    m.ring((x,8.53,z),8.41,2.25,.51,DARK,48)
    for j in range(6):
        start=j*tau/6+.024
        stop=(j+1)*tau/6-.024
        sections=[]
        for angle in np.linspace(start,stop,9):
            sections.append([(x+u*cos(angle),v,z+u*sin(angle)) for u,v in
                              [(6.54,8.58),(6.54,9.02),(6.73,9.13),(8.12,9.13),
                               (8.3,8.96),(8.3,8.58)]])
        m.hull((0,0,0),sections,TEAM if j in (0,3) else WHITE)
        for a in (start+.09,stop-.09):
            m.disc((x+7.43*cos(a),9.14,z+7.43*sin(a)),.19,.16,ARMOR,n=6,bevel=0)
    m.disc((x,8.91,z),.63,.26,STEEL,n=16)
    m.disc((x,9.11,z),.39,.23,GOLD,n=6,bevel=0)
    # Vent the aft drive above its outlet. The light plate protects the
    # intake plumbing on the inner edge of each rudder.
    with frame(m,(16.11*s,10.64,-12.57),(.046,-.12*s,0)):
        m.box((0,0,0),(6.53,.77,7.46),DARK,.21)
        m.box((0,.37,0),(6.26,.38,7.11),WHITE,.18)
        m.vents(0,.61,.13,4.79,5.31,6)
    # The shoulder cap overlaps the blue and the tub beneath it. The
    # leading edge remains dark, giving the lip a consistent thickness.
    shell(m,[(10.02*s,8.13,8.51,3.97,.56,.32),(12.43*s,8.42,10.34,5.37,.54,.31),
             (9.54*s,8.28,14.06,4.93,.51,.27),(6.43*s,7.79,19.13,2.74,.28,.15)],WHITE)
    with frame(m,(10.78*s,8.98,12.64),(.08,-s*.52,0)):
        m.box((0,.03,0),(5.11,.31,3.62),ARMOR,.16)
        m.box((0,.18,0),(4.62,.24,3.14),GRAY,.14)
        m.tube([(-.9,.32,0),(-.81,.73,0),(.81,.73,0),(.9,.32,0)],.11,STEEL,8)
        for dx in (-1.73,1.73):
            m.disc((dx,.36,0),.14,.18,DARK,n=6,bevel=0)
    m.strut((s*14.68,8.88,11.26),(s*8.18,8.41,18.07),.18,ARMOR,n=8)
    m.tube([(s*8.04,6.52,19.83),(s*7.22,6.18,20.84),
            (s*6.72,5.92,21.83),(s*6.41,6.41,21.34)],.19,GOLD,8)
    # Overlapping armor fingers cover the open side skirts.
    for j in range(4):
        a=(j-1.5)*.42
        with frame(m,(x+s*8.27*cos(a),5.31,z+8.27*sin(a)),(0,-s*a,0)):
            m.box((0,0,0),(.62,3.84,3.28),ARMOR,.24,slope=1.27)
            m.box((s*.32,.47,0),(.26,2.06,2.97),NAVY,.17)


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
    with frame(m,(0,9.01,11.09),(.062,0,0)):
        m.box((0,.14,0),(7.39,.48,6.31),ARMOR,.23)
        m.vents(0,.39,0,6.15,4.81,6)
    for s in (-1,1):
        lift_well(m,s)
        deck_plates(m,s)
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
    # Vented armored chin with a long, independent axial slide.
    p=swivel(m,(0,8.61,22.08),-4.31,6.24)
    shell(p,[(0,0,-7.36,3.24,2.71,1.01),(0,0,-3.81,4.66,3.71,1.31),
             (0,0,4.72,4.48,3.48,1.42),(0,0,9.87,3.09,2.77,1.03)],NAVY)
    for s in (-1,1):
        shell(p,[(4.08*s,0,-2.48,.61,2.77,.29),(4.23*s,.18,-1.16,1.26,3.24,.72),
                 (4.11*s,.21,5.43,1.08,3.11,.54),(3.21*s,.28,9.73,.72,2.16,.38)],TEAM)
        p.box((4.37*s,.21,4.82),(1.21,4.97,8.83),DARK,.19,rot=(0,-s*.16,0))
        for z in range(6):
            p.box((s*(5.37-.18*z),.38,1.78+z*1.07),(.39,3.77,.57),GRAY,.09,
                  rot=(.19,-s*.16,0))
        p.tube([(s*3.,-1.94,-7.41),(s*5.7,-2.33,-5.51),
                (s*5.72,-2.43,1.46),(s*4.42,-2.41,5.91)],.39,DARK)
        p.box((s*3.11,2.78,5.73),(2.11,.73,7.85),WHITE,.14,(.09,-s*.16,0))
    for z,r,h,c in [(9.46,3.09,2.71,ARMOR),(10.54,3.24,.92,WHITE),(11.16,2.97,.44,DARK)]:
        p.disc((0,0,z),r,h,c,'z',20)
    d=p.child('slide',(0,0,0))
    d.disc((0,0,16.71),1.97,14.53,DARK,'z',24)
    for z,r,h,c in [(11.96,2.32,2.49,STEEL),(13.71,2.62,1.02,ARMOR),
                    (19.13,2.7,1.41,TEAM),(20.04,2.53,.56,STEEL),
                    (22.21,2.26,3.97,ARMOR),(23.83,2.57,1.15,WHITE),
                    (24.64,2.41,.73,DARK),(25.16,2.24,.41,GRAY),
                    (25.39,1.86,.19,BLACK)]:
        d.disc((0,0,z),r,h,c,'z',24)
    for j in range(10):
        x=2.11*cos(tau*j/10)
        y=2.11*sin(tau*j/10)
        d.strut((x,y,13.75),(x,y,18.96),.37,ARMOR,n=8)
    anchor_rim(d)
    d.child('muzzle',(0,0,25.54))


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
    m.hatch(0,24.42,6.19,7.06,5.41,WHITE)
    for s in (-1,1):
        m.tube([(s*5.57,23.56,-.41),(s*5.57,24.51,.17),
                (s*5.57,24.81,7.76),(s*5.57,23.59,8.51)],.21,STEEL,8)
    with frame(m,(0,22.64,-8.81),(-.21,0,0)):
        m.box((0,0,0),(11.32,1.47,9.61),ARMOR,.18)
        m.vents(0,.77,0,9.51,8.47,10)
    m.box((0,24.49,.87),(3.43,.36,.83),ARMOR,.24)
    m.box((0,24.66,.87),(2.1,.21,.46),BLACK,.17)


def fairings(m,s):
    """Field-removable engine shells and the two boom-root service doors."""
    x=s*24.66
    # Split inlet cladding. The exposed marine-blue shoulder terminates
    # against a composite lip around the dark mouth and the recessed louvers.
    shell(m,[(x,22.43,5.02,4.62,.71,.52),(x,22.23,6.53,5.56,1.12,.72),
             (x,20.13,10.41,5.03,.81,.59),(x,18.32,12.63,4.43,.41,.28)],DARK)
    shell(m,[(x,22.69,5.31,4.31,.71,.41),(x,22.68,6.64,5.22,.96,.52),
             (x,20.61,10.38,4.61,.68,.44),(x,18.59,12.56,4.12,.33,.24)],WHITE)
    with frame(m,(x,22.47,8.87),(.54,0,0)):
        m.box((0,.11,0),(6.12,.58,3.96),ARMOR,.21)
        m.vents(0,.39,0,5.46,3.42,5)
        for dx in (-3.61,3.61):
            m.strut((dx,.51,-2.63),(dx,.31,1.81),.13,STEEL,n=8)
    for dx in (-1,1):
        # Light cheek plates protect the inlet rim at its two lower corners.
        shell(m,[(x+dx*5.26,14.24,7.8,.74,1.92,.54),
                 (x+dx*5.73,14.29,9.92,.57,2.36,.46),
                 (x+dx*5.27,14.46,13.19,.32,1.93,.21)],WHITE)
        m.box((x+dx*5.86,14.47,10.91),(.56,2.84,1.26),ARMOR,.19)
        m.box((x+dx*5.98,15.32,10.91),(.56,.84,.85),GOLD,.15)
    # Trailing shroud carries heat shields and a cooling-air bypass.
    shell(m,[(x,18.62,-12.12,3.4,.63,.41),(x,20.46,-8.3,4.13,1.03,.83),
             (x,21.52,-5.81,5.46,1.51,.87),(x,22.91,-1.14,4.57,1.11,.74)],NAVY)
    with frame(m,(x,22.53,-5.94),(-.36,0,0)):
        m.box((0,0,0),(7.72,1.41,6.42),WHITE,.23)
        m.box((0,.63,0),(6.41,.58,5.42),ARMOR,.18)
        m.vents(0,.94,0,5.91,4.86,7)
    # The outboard service door is inset into the flared cowl.
    with frame(m,(x+6.41*s,18.36,1.54),(0,0,-s*1.32)):
        m.box((0,0,0),(5.34,.76,9.58),DARK,.26)
        m.box((0,.29,0),(4.72,.61,8.99),GRAY,.21)
        m.hatch(0,.61,-.69,4.12,5.47,TEAM)
        m.box((0,.68,2.89),(3.94,.28,.71),WHITE,.1)
    # A dark spindle shoe continues across the leading edge.
    m.disc((x,24.16,2.41),3.52,.41,ARMOR,n=24)
    for i in range(8):
        a=tau*i/8
        m.disc((x+3.11*cos(a),24.39,2.41+3.11*sin(a)),.24,.19,STEEL,n=6,bevel=0)
    with frame(m,(s*12.86,20.19,2.33),(.01,0,-.073*s)):
        m.box((0,0,0),(4.95,.39,9.86),ARMOR,.17)
        m.box((0,.21,0),(4.48,.24,9.34),WHITE,.16)
        m.hatch(0,.35,1.16,3.74,5.22,GRAY)
        m.box((0,.43,-3.15),(4.46,.21,1.78),TEAM,.11)
    # Rudder flash and fairing around the hinge give a solid trailing edge.
    foil(m,s,WHITE,[(24.36,13.66,-29.54,-35.41,1.66),
                    (26.44,14.52,-30.51,-35.82,1.29)],True)
    foil(m,s,ARMOR,[(15.96,11.31,-32.81,-35.19,.93),
                    (26.63,14.83,-35.13,-37.41,.52)],True)
    shell(m,[(s*9.46,17.56,-22.82,1.88,.63,.29),
             (s*9.33,18.13,-19.51,2.27,.79,.33),
             (s*8.77,18.69,-12.17,2.28,.61,.3)],TEAM)
    with frame(m,(s*9.27,18.94,-17.49),(-.08,-s*.061,0)):
        m.vents(0,.24,0,3.36,5.14,6)
    # Lower bay latch and a strip of team paint along the cockpit sill.
    with frame(m,(s*9.46,13.33,17.5),(.02,-s*.18,0)):
        m.box((0,0,0),(1.1,3.13,8.13),ARMOR,.21)
        m.box((.39*s,.11,0),(.68,2.47,7.62),TEAM,.13)
        for z in (-2.88,2.88):
            m.disc((s*.76,.04,z),.24,.21,STEEL,'x',6,bevel=0)


def osprey():
    m=Surface()
    cockpit(m)
    for s in (-1,1):
        nacelle(m,s)
        outrigger(m,s)
        keel(m,s)
        boom(m,s)
        fairings(m,s)
    chin_mount(m)
    return m


if __name__=='__main__':
    skate().save('skate')
    osprey().save('osprey')
