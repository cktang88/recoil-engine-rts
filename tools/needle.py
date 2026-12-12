"""Needle – four-wheel beam interceptor with an offset, stabilized optical bench."""
from math import pi, cos, sin, tau

import numpy as np

if __package__:
    from .models import (WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW,
                         GOLD, RED, LIGHT, NAVY, rotation)
    from .surface import Surface
    from .bastion import frame
else:
    from models import (WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW,
                        GOLD, RED, LIGHT, NAVY, rotation)
    from surface import Surface
    from bastion import frame


def wheel(body, index, side, z, radius, span=13):
    # The animated wheel pivots, contact patches and track spacing match drive.lua
    # and machine.lua. Work in wheel space with local +Z pointing outboard.
    p = body.child('wheel'+str(index), (side*span, radius, z))
    p.axes = rotation(0, side*pi/2)
    r, w = radius, radius*.49
    p.loft([(0,0,depth*w,size*r,size*r) for depth,size in
            [(-1,.72),(-.92,.84),(-.72,.927),(.72,.927),(.92,.84),(1,.72)]],
           BLACK, 32, 1)
    # Staggered tread shoulders and the narrow, separate blocks at the crown.
    for i in range(24):
        a = i*tau/24
        for sign in (-1,1):
            b = a+sign*.039
            p.box(((r-.35)*cos(b),(r-.35)*sin(b),sign*w*.54),
                  (.65,r*.163,w*.70),DARK,0,(sign*.34,0,b))
            p.box(((r-.77)*cos(b),(r-.77)*sin(b),sign*w*.87),
                  (.82,r*.145,.56),BLACK,0,(0,-sign*.58,b))
        p.box(((r-.29)*cos(a),(r-.29)*sin(a),0),
              (.52,r*.15,w*.36),DARK,0,(.28*(-1)**i,0,a))

    # Stepped pressed-steel dish under a bolted rim. No colored spokes.
    for depth,size,thick,mat in [(0,.64,.32,DARK),(.15,.595,.24,GRAY),
                                 (.25,.527,.30,ARMOR),(.32,.465,.21,DARK),
                                 (.42,.37,.27,GRAY),(.64,.26,.38,ARMOR),
                                 (.87,.17,.20,DARK)]:
        p.disc((0,0,w+depth),r*size,thick,mat,'z',24,bevel=0)
    for i in range(10):
        a = i*tau/10
        p.disc((.563*r*cos(a),.563*r*sin(a),w+.31),.113,.19,STEEL,'z',6,bevel=0)
        p.disc((.425*r*cos(a),.425*r*sin(a),w+.44),.20,.09,BLACK,'z',8,bevel=0)
        p.disc((.30*r*cos(a),.30*r*sin(a),w+.62),.15,.22,DARK,'z',6,bevel=0)


def suspension(m, s, z, r):
    # The wishbones span open space between the belly armor and the wheels.
    end = 13*s
    m.strut((5*s,r,z),(end,r,z),1.08,DARK,n=10,brace=True)
    m.disc((9.75*s,r,z),1.64,1.15,ARMOR,'x',12)
    for sign in (-1,1):
        m.strut((6*s,r-.9,z+sign*4.8),(10.5*s,r-.53,z),.52,ARMOR,n=8)
        m.strut((6*s,r+1.54,z+sign*3.6),(10*s,r+.68,z),.36,GRAY,n=8)
    a, b = np.array((s*7.45,r+4.7,z*.65)), np.array((s*10,r+.45,z))
    m.strut(a,b,.36,STEEL,n=8)
    m.strut(a,a+(b-a)*.64,.61,DARK,n=10)
    # Concentric collars above the polished lower rod.
    for i in range(6):
        start = a+(b-a)*(.08+.10*i)
        m.strut(start,start+(b-a)*.054,.72,GRAY if i else GOLD,n=10)


def lower_hull(m):
    # Cross-sections at the keel, sill and shoulder give the tub a deep V,
    # with short chamfers at the rear and a forward-raked, clipped nose.
    sections = []
    for y, width, nose, tail, cut in [(3.2,4.4,17.9,-17,2), (5.2,7.45,20.5,-19,2.6),
                                      (8.2,8.0,21.3,-20,3), (9.5,7.7,20.9,-19.6,3)]:
        sections.append([(x,y,z) for x,z in (
            (width-cut,nose), (cut-width,nose), (-width,nose-cut),
            (-width,tail+1.7), (1.7-width,tail), (width-1.7,tail),
            (width,tail+1.7), (width,nose-cut))])
    m.hull((0,0,0),sections,DARK)
    m.box((0,9.4,-.52),(17.5,3.3,39.5),ARMOR,.21,slope=.88,lean=-.66)
    m.box((0,11.34,-7.49),(17.3,2.23,23.9),GRAY,.14,slope=.84,lean=.62)
    for y,r,h,mat in [(12.33,7.24,.9,DARK),(12.99,6.86,.54,GRAY),
                      (13.43,6.59,.52,BLACK),(13.94,6.82,.67,ARMOR),
                      (14.71,6.29,1.11,DARK)]:
        m.disc((0,y,-6),r,h,mat,n=24)
    m.vents(0,12.43,-16.16,11.87,4.21,7)
    # Engine end with a recessed cooler, light guards and two bumper blocks.
    m.box((0,8.15,-19.84),(13.9,5.74,1.28),ARMOR,.18)
    m.box((0,8.26,-20.61),(9.51,3.56,.59),BLACK,.07)
    for i in range(5):
        m.box((0,6.97+i*.65,-20.93),(9.12,.29,.41),GRAY,0,(-.42,0,0))
    for s in (-1,1):
        m.box((s*6,5.92,-20),(3.16,2.08,3.58),GRAY,.16)
        m.box((s*5.94,9.16,-20.54),(1.47,1.11,.64),DARK,.12)
        m.box((s*5.94,9.19,-20.89),(1.06,.43,.17),RED,0)


def shell(m,sections,material):
    """Faceted armor swept along Z. Each X/Y plane has a separate shoulder cut."""
    rings=[]
    for x,y,z,w,h,c in sections:
        # Work in a local frame with Y along the length of the body.
        rings.append([(x+a,z,b-y) for a,b in (
            (w-c,h),(c-w,h),(-w,h-c),(-w,c-h),
            (c-w,-h),(w-c,-h),(w,c-h),(w,h-c))])
    m.hull((0,0,0),rings,material,(pi/2,0,0))


def side_gear(m,s):
    """Separated drive shoulders with deep vented sills between the wheels."""
    with frame(m,(s*11,7.7,.4),(0,s*pi/2,0)):
        m.box((0,0,0),(11.85,6.56,7.27),DARK,.17,slope=.86)
        m.grille(0,.32,3.7,9.95,5.22,8)
        m.box((0,-2.29,3.98),(11.78,.42,.83),TEAM,.07)
    m.tube([(s*8,5.5,-6.2),(s*12.76,4.58,-5.08),(s*15.36,4.56,-3.78),
            (s*15.36,4.56,3.66),(s*12.89,4.61,5.05),(s*8,5.37,6.67)],.39,ARMOR,8)
    # The top planes taper inward to expose the outer edges of all four tires.
    shell(m,[(13*s,12.1,-21,2.24,.75,.43),(12*s,13.53,-16,4.73,1.47,.87),
             (11*s,13.36,-7,4.5,1.52,1.07),(10*s,11.9,-4,3.38,1.2,.74),
             (10*s,11.28,5,3.01,1.26,.66)],TEAM)
    with frame(m,(s*11.8,14.9,-11.4),(-.009,-s*.11,0)):
        if s>0:
            m.vents(0,0,0,6.21,7.46,8)
        else:
            m.hatch(0,0,0,6.28,7.63,GRAY)
            m.tube([(-3.33,0,-2.78),(-3.33,.83,-2.31),(-3.33,.83,2.29),
                    (-3.33,0,2.72)],.18,STEEL,8)
    with frame(m,(12.2*s,14.34,-17.76),(-.41,-s*.15,0)):
        for z in (-.71,.6):
            m.box((0,.06,z),(5.09,.21,.63),WHITE,.08)
    shell(m,[(11*s,11.01,4,3.76,1.24,.96),(12*s,12.56,10,4.18,1.27,.86),
             (12*s,12.54,16,4.34,1.22,.77),(10.76*s,10.63,19.4,4.33,1.47,.96),
             (10.4*s,8.02,22,3.97,1.31,.81)],ARMOR)
    m.box((s*12.13,13.76,12.9),(7.1,.51,6.01),TEAM,.14)
    m.box((s*12,14.08,12.99),(5.73,.24,4.96),GRAY,.09)
    for i in (-1,1):
        m.disc((s*12+2*i,14.18,11.38),.21,.19,DARK,n=8)
    # Hinged split skids alongside the recessed nose, each with its own heel.
    shell(m,[(10.82*s,8.71,18.73,3.86,2.31,1.34),(10.48*s,6.68,22.3,4.22,3.33,1.69),
             (10.08*s,4.86,26.54,3.97,2.75,1.38),(9.73*s,3,33.3,2.78,1.39,.65)],DARK)
    shell(m,[(10.64*s,9.36,19.42,4.07,1.98,1.11),(10.53*s,8.4,22.59,4.31,2.33,1.13),
             (10.13*s,6.07,26.98,4.12,2.16,1.09),(9.64*s,3.56,33.41,2.87,1.48,.73)],TEAM)
    with frame(m,(10.2*s,8.14,27.11),(.457,-s*.053,0)):
        shell(m,[(0,0,-6.81,3.31,.38,.24),(0,.53,-5.64,3.6,.54,.31),
                 (0,.32,.06,3.24,.63,.37),(0,-.07,6.87,2.32,.52,.37)],WHITE)
        for i in (-1,1):
            m.box((i*2.23,.91,-2.34),(.41,.41,5.02),ARMOR,.04)
            m.disc((i*1.64,.58,5.17),.17,.22,ARMOR,n=8,bevel=0)
        m.tube([(-.74,.58,2.87),(-.74,1.07,3.69),(.74,1.07,3.69),
                (.74,.58,2.87)],.21,ARMOR,8)
        m.box((0,.41,6.21),(3.84,.52,.91),GRAY,.08)
        m.box((0,.41,6.75),(2.3,.22,.3),GOLD,0)
    with frame(m,(10.57*s,11.09,19.93),(.56,0,0)):
        m.box((0,0,0),(6.56,1.37,2.21),BLACK,.16)
        m.box((0,.36,1.09),(4.77,.43,.42),LIGHT,.05)
    for i in (-1,1):
        m.disc((s*10.58+i*4.18,8.06,21.41),1.89,.61,ARMOR,'x',16)
        m.disc((s*10.58+i*4.55,8.06,21.41),1.29,.37,GRAY,'x',12)
        m.disc((s*10.58+i*4.75,8.06,21.41),.56,.23,DARK,'x',8)


def cab(m):
    # A low central tub keeps the optical bench clear as it sweeps over the cab.
    shell(m,[(0,11.4,1,7.55,2.71,1.84),(0,11.14,7.81,7.76,2.97,2.1),
             (0,9.36,16.58,6.81,2.36,1.41),(0,8.73,21.39,5.77,1.75,.99)],NAVY)
    with frame(m,(0,13.56,10.96),(.23,0,0)):
        m.box((0,0,0),(10.55,.61,11.38),DARK,.2)
        m.vents(-2.53,.42,-.13,4.22,7.9,9)
        m.hatch(2.38,.42,-.13,4.65,7.92,WHITE)
    m.grille(0,7.4,21.49,10.51,3.53,9)
    m.box((0,10.19,21.38),(9,1.42,1.3),BLACK,.13)
    m.box((0,10.15,22),(7.45,.47,.41),GLOW,0)
    for s in (-1,1):
        m.ram((4.52*s,7,17.4),(7.84*s,4.29,26.2),.61)


def carriage(t):
    t.disc((0,.46,0),6.12,1.11,DARK,n=24)
    t.box((.26,1.51,-1.45),(13.32,1.82,10.47),ARMOR,.19,slope=1.04)
    for s in (-1,1):
        x=1.61+s*4.42
        shell(t,[(x,3.94,-7.9,1.56,2.64,1.05),(x,4.49,-1.71,1.6,3.47,1.16),
                 (x,4.21,1.54,1.39,3.04,.86),(x,2.36,5.67,1.04,1.13,.67)],NAVY)
        for dx,r,w,c in [(1.18,2.57,.89,DARK),(1.7,2.26,.47,GRAY),
                         (1.99,1.67,.34,ARMOR),(2.21,.81,.26,STEEL)]:
            t.disc((x+s*dx,5.47,0),r,w,c,'x',18)
        for i in range(8):
            a=i*tau/8
            t.disc((x+s*2,5.47+1.93*cos(a),1.93*sin(a)),.16,.13,STEEL,'x',6,bevel=0)
    t.tube([(6.52,3.39,2.12),(7.89,2.21,.56),(8.69,2.54,-4.47),
            (7.91,4.71,-6.49),(6.98,5.11,-6.83)],.35,BLACK,8)
    # The independent sight projects beyond the left bearing, leaving air
    # between its forward lens and the main moving beam assembly.
    shell(t,[(-6.16,5.84,-10.81,2.06,2.59,1.21),(-6.61,5.61,-6.22,2.94,3.12,1.47),
             (-6.73,5.26,2.75,2.58,2.61,1.22),(-6.31,4.36,9.81,1.81,1.47,.96)],TEAM)
    with frame(t,(-6.66,8.38,-1.68),(.1,0,0)):
        t.box((0,0,0),(4.37,.58,9.12),GRAY,.14)
        t.serial(0,.34,0,'07',.39)
    t.disc((-6.31,4.36,9.73),1.52,1.66,BLACK,'z',18)
    t.disc((-6.31,4.36,10.63),1.13,.27,GLOW,'z',18)
    t.strut((-7.16,7.04,-7.06),(-7.6,12.57,-8.47),.18,ARMOR,end=.49,n=7,brace=True)
    t.disc((-7.16,8.54,-7.4),.54,1.32,GRAY,n=10)
    for i in range(6):
        t.box((-9.26,5.6,-6.87+1.32*i),(.61,3.14,.49),ARMOR,.09,(.27,0,0))

def optics(p):
    # A long, low beam projector reads as one narrow stepped profile overhead.
    # The protected optical core sits between two interrupted heat shields.
    p.box((0,0,-1.7),(6.11,5.11,15.97),DARK,.18,slope=.89,lean=-1.18)
    p.box((0,.21,-7.77),(6.42,5.51,6.02),ARMOR,.17,slope=.93,lean=.71)
    p.box((0,2.49,-1.81),(6.33,1.93,14.58),TEAM,.12,slope=.79,lean=-2.32)
    p.vents(0,3.51,-6.67,3.62,5.51,7)
    p.box((0,3.49,.22),(3.47,.32,5.87),GRAY,.14)
    p.box((0,3.68,.35),(.64,.13,4.53),ARMOR,0)
    p.box((0,.22,-10.49),(4.67,3.51,1.46),BLACK,.13)
    for i in range(5):
        p.box((0,-1.07+.65*i,-11.23),(4.28,.29,.47),GRAY,0,(.27,0,0))
    p.box((0,0,8.19),(4.74,4.25,11.06),ARMOR,.15,slope=.86,lean=-1.36)
    p.box((0,2.07,8.03),(4.81,1.03,9.03),GRAY,.14,(.123,0,0))
    # Front service cover and small two-part identification stripe.
    p.box((0,2.66,7.7),(3.68,.17,6.84),TEAM,.06,(.123,0,0))
    for z,h in [(9.46,.71),(10.24,.36)]:
        p.box((0,2.82-.124*(z-7.7),z),(3.38,.17,h),WHITE,0,(.123,0,0))
    for side in (-1,1):
        for z in (5.19,8.69):
            p.disc((side*1.39,2.81-.124*(z-7.7),z),.14,.24,STEEL,n=6,bevel=0)
    p.disc((0,0,20.31),1.18,17.44,DARK,'z',12)
    p.box((0,1.34,20.98),(2.47,.61,17.49),ARMOR,.12)
    p.box((0,-1.34,20.98),(1.58,.49,17.49),GRAY,.08)
    for s in (-1,1):
        p.box((s*2.26,.06,7.48),(.76,3.87,9.37),GRAY,.12,(.08,0,0))
        p.box((s*2.65,.14,7.17),(.31,2.39,6.27),BLACK,.07)
        for i in range(6):
            p.box((s*2.81,.14,4.78+i*.97),(.18,2.18,.47),ARMOR,0,(.33,0,0))
        p.box((s*1.21,.35,19.73),(.37,.55,16.23),STEEL,.08)
    for z,length in [(13.4,2.64),(17.36,.89),(24.85,.89),(27.83,2.13)]:
        p.box((0,0,z),(3.18,3.71,length),ARMOR,.18)
    for s in (-1,1):
        shell(p,[(1.95*s,.17,11.91,.84,1.89,.65),(2.02*s,.23,16.56,.71,1.77,.55),
                 (1.87*s,.24,22.56,.48,1.11,.33),(1.46*s,.14,27.97,.41,.77,.23)],WHITE)
        p.tube([(1.27*s,-1.47,10.36),(1.32*s,-2.42,14.56),
                (1.26*s,-2.89,20.11),(1.31*s,-1.16,27.9)],.19,BLACK,8)
    p.box((0,0,30.1),(3.67,3.32,4.89),GRAY,.15,slope=.86,lean=-.51)
    for s in (-1,1):
        p.box((s*1.76,.06,29.32),(.31,1.71,2.47),DARK,.11)
        for i in range(3):
            p.box((s*1.94,.06,28.55+i*.71),(.21,1.31,.34),ARMOR,0,(.33,0,0))
    p.box((0,0,31.63),(3.71,3.59,1.61),DARK,.12)
    p.box((0,0,32.51),(2.81,2.69,.68),BLACK,.17)
    p.disc((0,0,32.92),1.02,.26,ARMOR,'z',12)
    p.disc((0,0,33.08),.71,.17,GLOW,'z',12,bevel=0)
    p.child('muzzle',(0,0,33.2))


def needle():
    m = Surface()
    lower_hull(m)
    cab(m)
    for i,s in enumerate((-1,1),1):
        side_gear(m,s)
        for j,z,r in [(i,13,5.6),(i+2,-13,6.4)]:
            suspension(m,s,z,r)
            wheel(m,j,s,z,r)
    t = m.child('turret',(0,15.2,-6))
    carriage(t)
    optics(t.child('pitch',(1.61,5.47,0)))
    return m


if __name__ == '__main__':
    needle().save('needle')
