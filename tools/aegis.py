"""Aegis six-wheel field station with a folding, truck-mounted scanning array."""
from math import tau, pi, sin, cos

import numpy as np

from models import (WHITE, ARMOR, DARK, TEAM, NAVY, GRAY, STEEL, GOLD, BLACK,
                    LIGHT, GLOW, RED, rotation)
from surface import Surface


def wheel(body,side,index,z):
    tire=body.child('wheel'+str(index),(side*23.5,9,z))
    tire.axes=rotation(0,side*pi/2,0)
    # Rounded tire shoulder with staggered directional lugs and inset wheel rim.
    tire.loft([(0,0,-5.1,6.9,6.9),(0,0,-4.3,8.14,8.14),
               (0,0,-3,8.51,8.51),(0,0,3,8.51,8.51),
               (0,0,4.7,8,8),(0,0,5.3,6.6,6.6)],BLACK,28,1)
    for i in range(23):
        tire.axes=rotation(i*tau/23)
        for k in (-1,1):
            tire.box((k*2.37,8.41,k*.23),(4.64,.98,1.54),DARK,0,(0,k*.31,0))
    tire.axes=rotation()
    for x,r,h,mat in [(5.08,6.25,.69,DARK),(5.53,5.18,.64,GRAY),
                      (5.84,4.61,.36,ARMOR),(6.13,3.2,.88,NAVY),
                      (6.63,2.05,.62,STEEL),(7.02,1.42,.51,DARK)]:
        tire.disc((side*x,0,0),r,h,mat,'x',20,bevel=.11 if h>.65 else 0)
    for i in range(10):
        tire.axes=rotation(tau*i/10)
        tire.disc((side*6.18,3.91,0),.37,.51,STEEL,'x',6,bevel=0)
    tire.axes=rotation()


def chassis(body):
    body.loft([(0,12,-30,14,4.5),(0,12,-25,17.4,7),(0,12,20,17.4,7),
               (0,12,29,14.5,6),(0,12,32,11,3.5)],DARK,16,.38)
    body.box((0,19,-2),(38,8,56),ARMOR,.15,slope=.88,lean=-2)
    body.box((0,21,3),(33,6,55),NAVY,.2,slope=.92,lean=-2.7)
    for index,z in enumerate((20,0,-20)):
        body.disc((0,9,z),2.68,46,DARK,'x',12)
        for s in (-1,1):
            wheel(body,s,index*2+(1 if s<0 else 2),z)
            body.ram((s*15.8,15,z-5),(s*21,9,z),1.23)
            # Separate folded sponsons leave a clear gap above each tire.
            body.box((s*23,20.1,z),(14.3,3.24,19.7),DARK,.15,slope=.91)
            body.box((s*23.1,22,z),(14.7,3.48,19.32),TEAM if index!=1 else GRAY,
                     .16,slope=.78,lean=-1.66 if index==0 else 0)
            body.box((s*29.1,20.54,z),(2.26,4.6,17.65),NAVY,.19,slope=.74)
            for dz in (-6.6,6.6):
                body.disc((s*30.2,20.49,z+dz),.72,.53,STEEL,'x',8,bevel=0)
            # Recessed side marker and bolt-on sacrificial rub rails.
            body.box((s*30.02,20.57,z),(.85,2.55,10.2),ARMOR,.19)
            body.box((s*30.48,20.57,z),(.41,.89,6.21),GRAY,.13)
            if index==0:
                body.box((s*23,22.43,25.1),(9.1,3.8,4.32),WHITE,.1,slope=.93,lean=-.4)
                body.box((s*23,23.09,20.93),(9.1,2.44,1.33),WHITE,.05)
                body.box((s*23,20.39,29.35),(8.9,3.61,1.71),ARMOR,.16)
                body.box((s*28.12,20.26,29.38),(1.15,1.28,.74),GOLD,.12)
                body.vents(s*23,23.76,15.75,6.6,4.8,4)
                for j in (-1,1):
                    body.disc((s*23+j*1.76,20.28,30.27),1.36,.72,BLACK,'z',12)
                    body.disc((s*23+j*1.76,20.28,30.71),.91,.33,LIGHT,'z',12,bevel=0)
            elif index==1:
                body.hatch(s*23,23.84,z,8.2,13.7,NAVY)
                body.tube([(s*27.4,22.17,-7),(s*27.4,24.81,-5.7),
                           (s*27.4,24.81,5.7),(s*27.4,22.17,7)],.41,STEEL,8)
            else:
                body.vents(s*23,23.89,z,8.4,13,10)
                body.box((s*23,20,-29.87),(6.2,1.1,.46),RED,.1)
    # Front bumper, towing eyes and a split radiator below the cab.
    body.box((0,9.5,31),(30,4.88,5.1),ARMOR,.21,slope=.9)
    body.grille(0,14.23,31.74,15.1,5.21,13)
    for s in (-1,1):
        body.box((s*12,11.25,32.1),(5,5.75,3.7),GRAY,.2,lean=-1.37)
        body.disc((s*12,10.12,33.52),1.61,1.29,BLACK,'z',12)
        body.disc((s*12,10.12,34.05),.92,.65,GOLD,'z',8)
        body.box((s*8.3,8.95,33.64),(1.23,2.93,.22),GOLD,0,(0,0,-.49))
        body.box((s*5.6,8.95,33.64),(1.23,2.93,.22),GOLD,0,(0,0,-.49))
        body.box((s*11,21.13,27),(9,6.9,11.5),TEAM,.18,slope=.74,lean=-4.5)
        body.box((s*11,21.43,29.7),(4.4,.8,2),DARK,.09,(.69,0,0))
        body.strut((s*15.5,20,26),(s*15.5,25.7,21.8),.49,STEEL)
    # Left-hand observation cab with an armored sun visor and black glazing.
    body.box((-5,24.37,17.33),(20,6.12,19.37),GRAY,.18,slope=.85,lean=-3)
    body.box((-5,27.43,15.23),(19.1,5.56,16.5),BLACK,.18,slope=.88,lean=-3.7)
    body.box((-5,30.34,12.21),(18.6,1.83,16.7),TEAM,.2,slope=.91,lean=-.72)
    body.box((-5,30.34,12.21),(4,2,16.1),WHITE,.09,lean=-.72)
    body.box((-5,27.36,21.76),(1.18,6.54,1.2),ARMOR,.14,(-.59,0,0))
    body.vents(-5,31.43,9,10,6,5)
    body.box((8.6,24.01,14.34),(13,4.53,22.23),ARMOR,.17,slope=.85,lean=-3)
    body.box((0,19.25,29.14),(13,4.4,7.2),GRAY,.18,(.45,0,0))
    body.box((0,21.6,29.99),(10.8,.65,3.5),BLACK,.07,(.45,0,0))
    for i in range(-4,5):
        body.box((i*1.12,22.01,30.26),(.49,.41,2.97),STEEL,0,(.45,0,0))
    for s in (-1,1):
        body.tube([(s*8.51,9.8,32),(s*8.51,11.22,34.1),
                   (s*10.38,12.94,34.12),(s*12.4,13.13,31.61)],.44,DARK,8)


def optics(body):
    # Small independent tracking camera on the starboard blister.
    turret=body.child('turret',(9.4,26,16))
    turret.disc((0,.22,0),4.9,2.15,DARK,n=24,taper=.89)
    turret.disc((0,1.45,0),4.44,1.23,GRAY,n=20)
    for s in (-1,1):
        turret.box((s*3.85,3.1,0),(1.35,5.11,6),ARMOR,.13,slope=.87)
        turret.disc((s*4.36,4.16,0),1.8,1.22,STEEL,'x',12)
    pitch=turret.child('pitch',(0,4.18,0))
    pitch.box((0,0,0),(6.79,5.2,7.2),TEAM,.22)
    pitch.disc((-.8,0,3.42),2.11,1.1,DARK,'z',18)
    pitch.disc((-.8,0,4.15),1.54,.92,BLACK,'z',18)
    pitch.disc((-.8,0,4.71),.97,.34,LIGHT,'z',16)
    pitch.box((1.98,.37,3.61),(.59,1.52,.4),GOLD,.08)
    pitch.child('muzzle',(-.8,0,5.02))


def antenna(p):
    # Reinforced, faceted panel cassettes on a shallow concave arc.
    for i,(x,z,angle,width,height) in enumerate(
            [(-20.8,6.81,.32,15,14.8),(-3.6,5.48,0,19.5,17.3),
             (13.49,6.82,-.32,15,14.8)]):
        p.origin=np.array((x,17.46,z))
        p.axes=rotation(0,angle,0) @ rotation(-.35)
        p.box((0,0,-.7),(width,height,3.46),NAVY,.23,slope=.97)
        p.box((0,0,.55),(width-.66,height-.81,2.1),GRAY,.25)
        p.box((0,0,1.55),(width-1.68,height-2.11,.95),BLACK,.16)
        nx=13 if i==1 else 10
        # Crosslaid conductive mesh, with deeper breaks at module boundaries.
        for j in range(nx):
            xx=(width-2.91)*((j+.5)/nx-.5)
            p.box((xx,0,2.07),(.22,height-2.88,.23),ARMOR if j%3 else GRAY,0)
        for j in range(9):
            y=(height-3.06)*(j/8-.5)
            p.box((0,y,2.16),(width-2.52,.21,.22),GRAY,0)
        for s in (-1,1):
            p.box((0,s*(height/2-.84),1.7),(width-1,.98,1.41),TEAM,.15)
            p.box((s*(width/2-.95),0,1.64),(1.05,height-2.43,1.54),ARMOR,.12)
            for k in (-1,1):
                p.disc((s*(width/2-1.11),k*(height/2-1.33),2.41),.39,.37,STEEL,'z',6,bevel=0)
            p.box((s*width*.25,0,-2.33),(1.4,height-.33,1.83),GRAY,.14)
            p.strut((s*width*.26,-height*.39,-3),(0,0,-3.46),.55,ARMOR,brace=True)
        p.box((0,0,-3.4),(width,2.54,2.21),DARK,.16)
        p.box((0,height*.5,-.26),(width*.62,.69,2.69),WHITE,.14)
        if i!=1:
            s=-1 if i==0 else 1
            p.box((s*(width*.5-.26),0,0),(1.47,height-1,4.5),TEAM,.17)
            p.box((s*(width*.5-.26),height*.28,0),(1.61,1.27,4.66),GOLD,.09)
            p.disc((s*(width*.5-.26),height*.5,0),.63,1,RED,n=10)
    p.axes=rotation()
    p.origin=np.zeros(3)


def scan_table(body):
    body.disc((0,24.18,-11),14.24,2.95,DARK,n=32,taper=.94)
    body.disc((0,25.54,-11),12.84,1.16,STEEL,n=32)
    p=body.child('halo',(0,26,-11))
    p.disc((0,1,0),12.61,2.47,ARMOR,n=32,taper=.9)
    p.disc((0,2.45,0),10.96,1.43,NAVY,n=28)
    for j in range(16):
        p.axes=rotation(0,j*tau/16,0)
        p.box((0,1.3,11.92),(2.34,1.8,1.29),GOLD if j%4==0 else DARK,.13)
    p.axes=rotation()
    p.box((0,6.7,-1),(15.66,8.33,14.1),TEAM,.18,slope=.78,lean=-1)
    p.box((0,10.47,-1),(14,2,11.3),ARMOR,.17)
    p.grille(0,7.04,5.49,9.58,4.41,8)
    for s in (-1,1):
        p.box((s*5.62,13,-1.4),(3.8,11.74,6.06),GRAY,.22,slope=.71,lean=2.9)
        p.ram((s*8.47,3.21,-5.4),(s*7.24,16.85,.41),1.53)
        p.disc((s*7.41,17.4,.62),3.57,3.21,ARMOR,'x',16)
        p.disc((s*9.16,17.4,.62),2.46,1.37,STEEL,'x',14)
        p.disc((s*9.93,17.4,.62),1.47,.78,GOLD,'x',10)
        p.strut((s*7.8,16.76,.52),(s*17,17.32,2.7),1.17,ARMOR,brace=True)
        p.ram((s*5.83,5.1,4.83),(s*12.75,12.52,4.1),1.08)
        p.tube([(s*4.7,6,-5),(s*6.42,8,-9.4),(s*6.24,14,-10.32),
                (s*4.55,18,-6.55),(s*4.3,18,1)],.56,BLACK,8)
    p.disc((0,17.4,.62),3.34,15,GRAY,'x',18)
    antenna(p)
    # Standoff feed on a triangulated bracket. The flared end faces the array.
    for s,x,z in [(-1,-16.4,9.35),(1,15.8,11.18)]:
        p.strut((x,12.11,z),(s*1.75,17,17.35),.58,ARMOR,brace=True)
        p.strut((s*7.7,24.78,4.32),(s*1.43,18.33,16.88),.32,STEEL,brace=True)
        p.disc((x,12.11,z),1.07,1.81,GRAY,'z',12)
    p.disc((0,17.71,15.34),3.22,2.82,DARK,'z',16,taper=.57)
    p.disc((0,17.71,14.14),3.31,.76,STEEL,'z',16)
    p.disc((0,17.71,17.76),2.15,2.65,GRAY,'z',12)
    p.disc((0,17.71,19.02),1.83,.61,GOLD,'z',12)
    p.disc((0,17.71,19.63),1.32,.94,ARMOR,'z',10)
    p.disc((0,17.71,20.21),.67,.37,RED,'z',10)
    # Offset auxiliary receiver and its folding boom.
    p.box((15.05,16.55,.5),(16.7,3.4,3.74),ARMOR,.18)
    p.box((23.82,16.32,3.43),(5.88,16.54,8.12),TEAM,.21,slope=.9,lean=-4.5)
    p.box((23.82,16.32,5.23),(4.95,14.32,4.69),GRAY,.2,(-.29,0,0))
    p.box((23.82,21.12,1.83),(5.78,1.44,7.63),WHITE,.14,(-.27,0,0))
    p.box((23.82,19.58,2.3),(5.94,.74,7.85),GOLD,.12,(-.27,0,0))
    for j in range(5):
        p.box((23.82,12.91+j*1.49,8.75-j*.46),(3.82,.85,.94),DARK,.12,(-.36,0,0))
    p.disc((23.82,24.91,-.05),1.47,2.67,ARMOR,n=12,taper=.73)
    p.strut((23.82,25.9,-.05),(23.82,33.88,-.05),.42,DARK,end=.4,n=8,brace=True)
    p.disc((23.82,33.85,-.05),.4,.73,RED,n=8)


def aegis():
    body=Surface()
    chassis(body)
    optics(body)
    scan_table(body)
    return body


if __name__=='__main__':
    aegis().save('aegis')
