"""Needle – four-wheel beam interceptor with an offset, stabilized optical bench."""
from math import pi, cos, sin, tau

import numpy as np

from models import (WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW,
                    GOLD, RED, LIGHT, NAVY, rotation)
from surface import Surface


def wheel(body, index, side, z, radius):
    # The animated wheel pivots, contact patches and track spacing match drive.lua
    # and machine.lua. Work in wheel space with local +Z pointing outboard.
    p = body.child('wheel'+str(index), (side*13, radius, z))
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


def side_gear(m, s):
    # Small cantilevered rear racks leave the outer shoulders of the tires bare.
    m.strut((s*6.52,8.35,-17.21),(s*9.71,13.1,-17.21),.61,ARMOR,n=8)
    m.box((s*10,13.41,-13.86),(7.92,.73,13.47),DARK,.13)
    m.box((s*10.93,13.82,-13.92),(5.92,.48,13),GRAY,.08)
    m.box((s*10.98,14.65,-14.82),(5.71,1.67,10.52),TEAM,.14,slope=.9)
    if s > 0:
        m.vents(s*10.97,15.51,-15.94,3.81,6.22,7)
    else:
        # Twin strapped field cases on the port shelf, open cooling on the right.
        for z in (-17.98,-14.65):
            m.box((-11.18,16.24,z),(4.54,1.61,3.01),DARK,.11)
            m.box((-11.18,17.12,z),(4.53,.41,3),GRAY,.06)
            for dx in (-1.42,1.42):
                m.box((-11.18+dx,16.44,z),(.41,1.99,3.18),ARMOR,.02)
                m.box((-11.18+dx,17.46,z+.67),(.54,.14,.49),STEEL,0)
        m.tube([(-13.23,14.68,-19.14),(-14.34,15.94,-19),
                (-14.34,15.94,-13.05),(-13.23,14.68,-12.94)],.18,DARK,8)
    m.box((s*11,15.5,-11.55),(4.48,.16,.76),WHITE,0)
    m.box((s*11,15.5,-10.69),(4.48,.15,.33),WHITE,0)
    m.box((s*13.66,12.27,-8.2),(.66,3.53,2.79),ARMOR,.1,(.52,0,0))

    # Narrow equipment locker between the wheels. The flanking rails are
    # continuous through the bends so they also read at grazing angles.
    m.box((s*9.91,7.77,.36),(5.78,6.62,10.82),DARK,.2,slope=.85,lean=-.58)
    m.box((s*10.11,10.44,-.44),(5.72,2.81,10.9),NAVY,.13,slope=.81)
    m.box((s*12.76,8.62,.14),(.81,5.17,9.16),GRAY,.12)
    m.box((s*13.19,8.68,.14),(.29,4.6,8.27),ARMOR,.06)
    for i in range(6):
        m.box((s*13.37,8.54,-2.96+i*1.18),(.24,2.52,.55),BLACK,0,(.37,0,0))
    m.hatch(s*10.32,11.95,-.39,4.39,7.93,GRAY)
    for dz in (-3.38,3.56):
        for dy in (-1.83,1.83):
            m.disc((s*13.41,8.62+dy,dz),.16,.24,STEEL,'x',6,bevel=0)
    m.box((s*13.51,10.32,.41),(.25,.48,3.27),GRAY,.07)
    m.box((s*13.68,10.32,1.29),(.15,.35,1.02),GOLD,0)
    m.tube([(s*8,5.5,-6.2),(s*12.76,4.58,-5.08),(s*14.16,4.56,-3.78),
            (s*14.16,4.56,3.66),(s*12.89,4.61,5.05),(s*8,5.37,6.67)],.39,ARMOR,8)
    m.box((s*12.73,4.63,.07),(2.43,.29,7.31),GRAY,.07)
    for i in range(7):
        m.box((s*12.81,4.83,-2.89+i*.99),(1.56,.1,.39),DARK,0)

    # The front wheel arches are split into folded plates on short supports.
    m.box((s*9.55,11.94,12.24),(6.34,.65,9.56),DARK,.08)
    m.box((s*9.62,12.49,12.34),(6.57,.56,9.16),GRAY,.09)
    m.box((s*9.55,11.64,17.95),(6.03,.69,3.99),ARMOR,.12,(.52,0,0))
    m.box((s*9.55,11.86,6.72),(6.09,.69,3.11),ARMOR,.12,(-.51,0,0))
    m.box((s*10.66,12.93,12.1),(4.12,.64,8.01),TEAM,.11)
    for dz in (-2.78,2.78):
        m.box((s*10.65,13.27,12.1+dz),(3.54,.17,.39),ARMOR,0)
        for dx in (-1.28,1.28):
            m.disc((s*10.65+dx,13.41,12.1+dz),.16,.13,STEEL,n=6,bevel=0)


def cab(m):
    # Asymmetric observation cell beside the air intake. A narrow recessed
    # screen sits under the visor. Keep clear of the rotating upper assembly.
    m.box((0,10.43,10.49),(16.04,2.96,18.17),GRAY,.18,slope=.91,lean=-1.41)
    m.box((-3.43,12.2,9.82),(8.71,2.6,13.89),NAVY,.11,slope=.88,lean=-1.45)
    m.box((-3.48,13.97,9.09),(8.12,1.53,12.5),BLACK,.12,slope=.89,lean=-1.06)
    m.box((-3.49,14.95,8.49),(8.54,.69,12.44),GRAY,.11,slope=.93,lean=-.68)
    m.box((-3.48,15.42,8.44),(7.34,.31,11.16),TEAM,.12)
    m.hatch(-3.49,15.63,7.18,5.47,6.57,GRAY)
    for x in (-6.95,-2.37,-.15):
        m.box((x,13.88,14.8),(.45,2.27,.73),ARMOR,.08,(-.56,0,0))
    m.box((-7.63,13.91,8.96),(.48,1.84,.73),ARMOR,.1)
    m.tube([(-6.38,15.36,5.35),(-6.38,16.04,5.96),
            (-6.38,16.04,10.14),(-6.38,15.36,10.81)],.14,ARMOR,8)
    for x in (-5.4,-1.59):
        m.disc((x,15.71,11.35),.24,1.52,ARMOR,'x',8,bevel=0)
        m.box((x,15.65,11.85),(1.17,.25,.69),GRAY,.05)
    m.box((4.1,12.39,9.47),(6.31,2.28,14.63),ARMOR,.12,slope=.94,lean=-.89)
    m.vents(4.13,13.57,9.9,4.68,9.35,10)
    m.box((.94,12.94,10.37),(.73,1.08,10.4),DARK,.08)

    # Glacis, recessed radiator, two tiny work lamps and a tubular brush guard.
    m.box((0,10.43,18.04),(14.11,1.51,6.26),GRAY,.11,(.38,0,0),slope=.95)
    m.box((0,10.93,18.58),(7.08,1.11,5.39),ARMOR,.13,(.38,0,0))
    m.grille(0,7.78,21.34,8.08,2.97,9)
    m.box((0,5.46,21.58),(15.08,1.87,2.43),ARMOR,.11)
    for s in (-1,1):
        m.box((s*6.26,8.11,20.45),(3.74,2.83,2.97),ARMOR,.18,lean=-.59)
        m.box((s*6.38,8.33,21.68),(3.04,1.36,.72),BLACK,.09)
        m.box((s*6.19,8.5,22.09),(1.74,.46,.19),LIGHT,0)
        m.box((s*7.52,8.5,22.09),(.51,.46,.21),GOLD,0)
        m.box((s*4.41,5.81,22.51),(.91,1.38,1.22),GRAY,.09)
        m.disc((s*4.41,5.81,23.15),.32,.22,DARK,'z',8,bevel=0)
        m.tube([(s*7.14,5.47,21.98),(s*8.51,6.21,22.44),
                (s*8.51,9.33,22.42),(s*6.61,10.03,21.44),
                (s*5.43,10.15,19.78)],.28,DARK,8)


def carriage(t):
    # Heavy inboard bearing, asymmetrical saddle and a separate glass sensor
    # pack on the short side. The right-side beam housing pivots between cheeks.
    t.disc((0,.46,0),6.12,1.11,DARK,n=24)
    t.box((.26,1.51,-1.45),(13.32,1.82,10.47),ARMOR,.19,slope=1.04)
    for s in (-1,1):
        x = 1.61+s*4.42
        t.box((x,3.91,-.7),(2.59,5.8,8.76),NAVY,.12,slope=.79,lean=-.87)
        t.disc((x+s*1.18,5.47,0),2.31,.88,DARK,'x',16)
        t.disc((x+s*1.7,5.47,0),1.84,.47,GRAY,'x',16)
        t.disc((x+s*1.97,5.47,0),1.23,.26,ARMOR,'x',12)
        for i in range(6):
            a=i*tau/6
            t.disc((x+s*2,5.47+1.52*cos(a),1.52*sin(a)),.16,.13,STEEL,'x',6,bevel=0)
    t.box((5.71,4.74,-5.72),(3.46,6.12,6.65),TEAM,.16,slope=.87,lean=.86)
    t.vents(5.85,7.86,-5.04,2.34,3.71,5)
    t.tube([(6.52,3.39,2.12),(7.89,2.21,.56),(8.69,2.54,-4.47),
            (7.91,4.71,-6.49),(6.98,5.11,-6.83)],.35,BLACK,8)
    # Armored top shoulder, painted identification bars and offset whip aerial.
    t.box((-6.01,4.27,-1.56),(5.78,5.63,12.38),ARMOR,.16,slope=.94,lean=-.58)
    t.box((-6.08,6.74,-1.32),(5.51,2.31,12.45),TEAM,.13,slope=.87,lean=-1.44)
    t.box((-6.12,5.24,4.39),(5.13,3.23,1.71),DARK,.16,lean=-.67)
    t.box((-6.12,5.31,5.05),(4.41,1.66,.56),BLACK,.12)
    t.box((-6.48,5.36,5.36),(2.91,.84,.12),GLOW,0)
    t.box((-4.5,5.36,5.36),(.44,.79,.13),STEEL,0)
    t.serial(-6,7.98,-.36,'07',.41)
    t.disc((-7.16,8.37,-6.06),.69,1.55,DARK,n=10)
    t.strut((-7.16,8.74,-6.06),(-7.6,12.57,-8.47),.18,ARMOR,end=.49,n=7,brace=True)
    t.box((-8.86,4.49,-2.44),(.51,3.06,6.77),GRAY,.15)
    for i in range(5):
        t.box((-9.13,4.51,-4.67+1.11*i),(.23,1.79,.56),DARK,0,(.3,0,0))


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
