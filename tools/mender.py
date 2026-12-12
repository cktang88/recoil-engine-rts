"""Mender. Air-cushion recovery tender with a slewing service boom and two tools."""
from math import pi, tau, sin, cos
from models import WHITE, ARMOR, BLACK, GRAY, TEAM, NAVY, GLOW, STEEL, GOLD, DARK, LIGHT, rotation
from surface import Surface


def cheek(p, x, depth, outline, paint, bevel=.08):
    """Extrude a convex side plate. The outline is counterclockwise in Z, Y."""
    z0, y0 = (sum(col)/len(col) for col in zip(*outline))
    h = depth*.5
    cut = min(h*.42, bevel)
    layers = []
    for dx, k in [(-h,.94),(-h+cut,1),(h-cut,1),(h,.94)]:
        layers.append([(-(y-y0)*k,dx,(z-z0)*k) for z,y in outline])
    p.hull((x,y0,z0),layers,paint,(0,0,-pi/2))


def pin(p, x, y, z, r, length):
    """Transverse retaining pin and bearing races."""
    p.disc((x,y,z),r,length,DARK,'x',14)
    for s in (-1,1):
        for d,ratio,m in [(.02,.85,GRAY),(.12,.64,ARMOR),(.2,.32,STEEL)]:
            p.disc((x+s*(length*.5+d),y,z),r*ratio,.12,m,'x',12,bevel=0)


def impeller(body, s):
    """Outboard lift ducts. The upper shrouds are stationary intake screens."""
    x,z = s*8.4,-6.6
    body.box((s*6,10.9,-5.6),(6.9,3.7,8.6),ARMOR,.15)
    body.box((x,9.9,z),(7.9,5.1,10.6),DARK,.33,slope=1.08)
    body.box((x,12.6,z),(8.7,1.5,10.9),NAVY,.3)
    body.disc((x,13.3,z),3.91,.48,BLACK,n=32)
    body.ring((x,13.52,z),4.11,.49,.6,GRAY,32)
    body.ring((x,13.65,z),3.56,.13,.22,STEEL,32)
    body.origin=(x,13.52,z)
    for j in range(14):
        body.axes=rotation(0,tau*j/14,0)
        body.box((0,0,2.24),(.69,.14,2.59),ARMOR,0,(0,.28,.33))
    body.axes=rotation()
    body.origin=(0,0,0)
    body.disc((x,13.84,z),1.04,.67,GRAY,n=12,taper=.65)
    body.disc((x,14.21,z),.54,.15,DARK,n=10)
    for i in (-1,0,1):
        body.box((x+1.76*i,14.02,z),(.15,.19,7.66-i*i*.9),DARK,0)
    # Three scalloped side shields expose black gasket lines.
    for i in range(3):
        zz=z+2.36*(i-1)
        body.box((12.31*s,10.63,zz),(.78,4.5,2.21),TEAM if i else ARMOR,.19,(0,0,-s*.12))
        body.box((12.86*s,11.85,zz),(.15,.34,1.81),WHITE if i else GOLD,0,(0,0,-s*.12))
        body.box((12.83*s,10.83,zz),(.23,.58,1.48),DARK,0)
    for y,r,h,m in [(7.65,3.72,1.94,ARMOR),(6.62,3.43,.5,BLACK),
                    (6.21,3.55,.56,GRAY),(5.83,3.34,.43,DARK)]:
        body.disc((x,y,z),r,h,m,n=20,taper=.91)
    body.ring((x,5.53,z),3.42,.52,.54,ARMOR,24)
    body.disc((x,5.43,z),2.87,.15,GLOW,n=20,bevel=0)
    for j in range(6):
        a=j*tau/6
        body.box((x+3.51*cos(a),6.72,z+3.51*sin(a)),(.46,1.91,.87),
                 ARMOR,0,(0,-a,0))


def chassis(body):
    body.box((0,10.87,-.44),(14.7,6.81,20.65),DARK,.21,slope=1.08,lean=-.96)
    body.box((0,13.65,-.76),(16.4,2.41,20.33),ARMOR,.18,slope=.91,lean=-1.15)
    body.box((0,8.53,1.57),(13.83,1.34,17.71),GRAY,.12)
    body.box((0,11.65,6.36),(12.46,5.68,10.64),GRAY,.19,slope=.86,lean=-2.44)
    # Recessed front air intakes, pull points, narrow work lamps.
    body.box((0,10.3,11.04),(9.64,2.4,1.09),DARK,.12)
    body.grille(0,10.32,11.29,6.91,1.9,11)
    body.box((0,8.89,11.52),(10.08,.62,1.87),ARMOR,.11)
    body.box((0,12.05,10.51),(8.98,.88,.84),BLACK,.08)
    body.box((0,12.17,10.93),(6.86,.28,.21),GLOW,0)
    body.box((0,13.85,8.68),(10.71,1.28,4.59),NAVY,.12,(.27,0,0))
    body.box((0,11.32,-11.57),(10.61,4.73,1.15),ARMOR,.15)
    body.box((0,11.39,-12.21),(9.34,3,.27),BLACK,.13)
    for i in range(5):
        body.box((0,10.31+.53*i,-12.49),(8.99,.24,.61),GRAY,0,(-.36,0,0))
    for s in (-1,1):
        body.box((s*6.16,11.48,-11.43),(1.48,1.05,.75),DARK,.11)
        body.box((s*6.16,11.48,-11.87),(1.08,.45,.14),GOLD,0)
        body.tube([(s*5.11,8.87,-11.61),(s*5.57,8.45,-12.71),
                   (s*6.58,8.45,-12.71),(s*7.09,8.98,-11.34)],.26,GRAY,8)
        body.box((s*4.45,10.19,11.93),(1.42,1.78,1.53),ARMOR,.13)
        body.disc((s*4.45,10.19,12.72),.43,.17,BLACK,'z',8)
        body.box((s*4.45,10.86,12.72),(.97,.22,.21),GOLD,0)
        for i in range(3):
            body.box((s*(3.87+.37*i),12.17,11.03),(.27,.28,.27),LIGHT,0)
        body.box((s*5.17,13.79,8.51),(.75,1.21,5.2),TEAM,.1,(.27,0,0))
        body.box((s*6.9,11.2,3.49),(2.91,5.57,7.74),ARMOR,.2,slope=.88,lean=-1.4)
        body.box((s*7.11,13.9,2.41),(2.48,1.12,6.81),TEAM,.15,(.13,0,0))
        body.vents(s*6.95,14.66,.73,1.96,2.89,4)
        body.strut((s*6.41,11.3,.41),(s*10.5,11.3,.41),1.89,GRAY)
        # Landing runners on tubular standoffs.
        for z in (-6.2,4.96):
            body.strut((s*5.02,8.6,z-1.1),(s*6.01,4.82,z),.46,ARMOR)
        body.box((s*6.01,4.81,.38),(1.08,.81,16.32),DARK,.17)
        body.box((s*6.01,5.4,9.55),(1.08,.77,2.8),GRAY,.13,(-.48,0,0))
        impeller(body,s)
    body.hatch(0,14.8,6.46,6.28,3.22,GRAY)
    body.origin=(0,13.85,8.68)
    body.axes=rotation(.27,0,0)
    body.box((0,.66,1.31),(7.04,.07,.92),GOLD,0)
    for i in range(-3,4):
        body.box((i,.72,1.31),(.45,.07,.97),BLACK,0,(0,-.41,0))
    for s in (-1,1):
        body.disc((s*4.24,.66,1.14),.19,.12,STEEL,n=6,bevel=0)
        body.box((s*4.15,.66,-.44),(.48,.15,1.75),ARMOR,.06)
    body.origin=(0,0,0)
    body.axes=rotation()
    # Expose the spinning center turbine through the belly shroud.
    body.disc((0,7.1,.32),5.83,1.72,ARMOR,n=24)
    body.ring((0,6.17,.32),5.48,.81,1.31,GRAY,n=24)
    gyro=body.child('gyro',(0,5.91,.32))
    gyro.disc((0,0,0),4.52,.47,BLACK,n=24)
    for i in range(12):
        gyro.axes=rotation(0,tau*i/12,0)
        gyro.box((0,-.29,2.72),(1.04,.26,3.13),GRAY,0,(.12,.16,.23))
    gyro.disc((0,-.46,0),1.78,.94,ARMOR,n=16,taper=1.15)


def workshop(body):
    # Removable compressor pack next to the boom. A split in the top cover
    # allows the cooler and tool cartridges to be changed independently.
    body.box((-3.47,16.84,-2.49),(7.36,5.96,13.41),DARK,.15,slope=.89)
    body.box((-3.47,17.83,-2.52),(6.86,4.72,13.62),ARMOR,.12,slope=.93)
    body.box((-3.47,20.12,.52),(6.28,.92,6.81),TEAM,.13)
    body.box((-3.47,20.08,-6.12),(6.33,.85,5.85),GRAY,.12)
    body.vents(-3.47,20.59,-6.12,5.27,4.27,7)
    # Low-contrast painted workshop cross with inspection fasteners.
    body.box((-3.47,20.62,.52),(1.16,.12,3.72),WHITE,0)
    for s in (-1,1):
        body.box((-3.47+s*1.22,20.62,.52),(1.28,.12,1.16),WHITE,0)
    for s in (-1,1):
        for t in (-1,1):
            body.disc((-3.47+2.45*s,20.61,.52+2.73*t),.17,.11,STEEL,n=6,bevel=0)
    for i in range(4):
        x=-5.72+i*1.52
        body.disc((x,17.16,4.28),.68,4.11,GRAY,'y',10)
        body.disc((x,18.42,4.28),.71,.64,GOLD if i==0 else ARMOR,n=10)
        body.disc((x,19.39,4.28),.42,.61,DARK,n=10)
    body.box((-3.49,16.82,5.05),(6.74,.56,.48),ARMOR,.11)
    for i in range(2):
        x=-7.26-.68*i
        body.disc((x,16.72,-1.59),.52,4.78,ARMOR,n=10)
        body.strut((x,18.54,-1.59),(x,25.81-i*2.46,-2.96+i*.47),.13,DARK,.57,8,brace=True)
        body.tube([(x,16.49,-1.59),(x,15.59,-3.71),(-6.74,16.45,-5.46)],.19,BLACK,7)
    for j in range(3):
        body.box((-6.99,17.84,-6.6+j*1.51),(.57,3.42,.89),NAVY,.12)
    body.box((2.93,15.68,-8.85),(5.45,2.42,4.33),GRAY,.14)
    body.serial(2.93,16.96,-8.85,'41',.41)


def boom(body):
    # The turntable is offset to leave room for the compressor on its left.
    table=body.child('turret',(3.69,14.63,-2.41))
    for y,r,h,m in [(0,3.68,1.51,ARMOR),(.92,3.47,.48,STEEL),
                    (1.32,3.62,.47,DARK),(1.76,3.56,.56,GRAY)]:
        table.disc((0,y,0),r,h,m,n=24)
    table.box((0,2.43,0),(6.14,1.08,5.12),ARMOR,.12)
    for s in (-1,1):
        cheek(table,s*2.23,1.13,[(-2.4,2.41),(2.18,2.41),(1.15,5.69),
                                (-.44,8.64),(-2.73,8.64),(-3.31,7.53)],NAVY)
        table.ram((s*2.92,2.41,1.43),(s*2.92,6.84,6.53),.5)
        table.tube([(s*2.56,2.03,-1.72),(s*2.96,4.8,-3.68),
                    (s*2.89,7.15,-3.14),(s*2.38,7.88,-1.67)],.24,BLACK,8)
    pin(table,0,7.36,-1.53,1.56,6.08)
    pin(table,0,6.84,6.53,.69,6.54)
    jib=table.child('pitch',(0,7.36,-1.53))
    # Telescoping box girder with load sheaves and a suspended diagnostic tool.
    cheek(jib,0,3.54,[(-2.09,-.52),(-1.21,-1.24),(8.76,-1.18),(9.55,-.45),
                      (9.55,1.04),(8.12,1.84),(-1.54,1.84),(-2.09,1.03)],GRAY)
    jib.box((0,.38,11.29),(2.74,2.07,7.52),DARK,.09,(-.082,0,0))
    jib.box((0,1.49,11.15),(2.61,.42,6.98),GRAY,.09,(-.082,0,0))
    jib.box((0,.35,8.96),(4.05,3.05,1.23),ARMOR,.12)
    jib.box((0,.37,9.42),(4.11,3.08,.32),GOLD,.09)
    jib.box((0,1.82,3.54),(3.83,.52,8.83),TEAM,.08)
    jib.vents(0,2.18,1.31,3.11,3.15,4)
    for s in (-1,1):
        cheek(jib,s*1.91,.54,[(1.31,.03),(2.49,-.87),(7.58,-.72),
                                (8.16,1.38),(1.79,1.57)],TEAM)
        for i in range(3):
            jib.box((s*2.19,.45,3.88+.68*i),(.09,1.03,.31),WHITE,0,(.45,0,0))
        jib.tube([(s*1.53,1.55,-1.82),(s*1.36,2.77,.61),(s*1.36,2.65,5.44),
                  (s*1.09,2.49,8.54),(s*.96,2.28,12.25),(s*.91,1.43,14.52)],.16,BLACK,8)
        cheek(jib,s*1.49,.61,[(13.21,.16),(14.51,-1.04),(15.88,-.61),
                               (16.09,1.36),(15.27,1.91),(13.21,1.71)],GRAY)
        jib.strut((s*.69,.21,14.69),(s*.61,-3.56,14.69),.14,DARK,n=8)
    pin(jib,0,.54,14.87,1.08,4.06)
    jib.box((0,-3.85,14.69),(2.61,2.24,2.56),ARMOR,.17,slope=.76)
    jib.box((0,-3.33,14.69),(2.47,.53,2.67),GOLD,.12)
    jib.box((0,-4.32,15.99),(2.12,.82,.32),BLACK,.08)
    jib.box((0,-4.31,16.17),(1.48,.35,.18),GLOW,0)
    jib.child('muzzle',(0,-4.31,16.32))


def manipulator(body, s, index):
    # Each arm folds down outside its duct then reaches under the front armor.
    arm=body.child(f'arm{index}',(s*10.21,11.3,.41))
    pin(arm,0,0,0,1.97,3.39)
    pin(arm,s*1.4,-2.86,5.54,1.31,3.74)
    pin(arm,s*.34,-3.55,10.12,.96,3.15)
    arm.strut((0,0,0),(s*1.4,-2.86,5.54),1.41,DARK,.87)
    arm.ram((s*2.01,-.29,1.24),(s*3.17,-2.31,5.58),.49)
    cheek(arm,s*1.24,2.51,[(.14,-1.43),(4.86,-3.29),(6.26,-2.39),
                           (5.08,.13),(1.12,1.16)],GRAY)
    cheek(arm,s*2.54,.28,[(1.73,.16),(4.86,-1.36),(4.47,-.03),(1.69,.8)],TEAM)
    arm.box((s*.89,-3.19,7.94),(2.1,1.86,5.52),ARMOR,.12,(.14,-s*.23,0))
    arm.box((s*.93,-2.15,7.83),(2.14,.61,3.91),TEAM,.12,(.14,-s*.23,0))
    for i in range(3):
        arm.box((s*(1.21-.12*i),-1.69-.07*i,7.02+i*.51),
                (1.33,.17,.27),DARK,0,(.14,-s*.23,0))
    arm.tube([(s*1.71,.46,-.51),(s*3.22,1.37,1.19),(s*3.71,.41,4.27),
              (s*2.38,-1.04,8.11),(s*1.34,-3.24,10.54)],.26,BLACK,9)
    if s>0:
        # Broad lifting jaws with replaceable bronze pads.
        for j in (-1,1):
            arm.box((j*.93,-3.54,11.77),(.93,1.41,3.32),GRAY,.11,
                    (-.16,-.21-j*.18,0))
            arm.box((j*.62-.39,-3.24,13.26),(.51,.89,.71),GOLD,.07)
    else:
        arm.disc((0,-3.41,11.37),1.33,3.14,GRAY,'z',12,taper=.68)
        arm.disc((0,-3.41,12.69),.97,.49,ARMOR,'z',12)
        arm.disc((0,-3.41,13.27),.66,1.13,STEEL,'z',10,taper=.49)
        arm.disc((0,-3.41,13.87),.26,.19,GLOW,'z',10)


def mender():
    body=Surface()
    chassis(body)
    workshop(body)
    boom(body)
    for index,s in enumerate((-1,1),1):
        manipulator(body,s,index)
    return body


if __name__=='__main__':
    mender().save('mender')
