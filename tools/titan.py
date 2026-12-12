"""Heavy walking siege platform. All dimensions use the common S3O scene scale."""
from math import sin, cos, pi, tau
import numpy as np
from surface import Surface
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from bastion import anchor_rim, frame


def plate(m, rows, mat):
    """Superpose clipped horizontal sections. Each row has a separate rake."""
    rings=[]
    for x,y,z,w,d,b in rows:
        rings.append([(x+a,y,z+c) for a,c in [(w-b,d),(-w+b,d),(-w,d-b),(-w,-d+b),
                                                (-w+b,-d),(w-b,-d),(w,-d+b),(w,d-b)]])
    m.hull((0,0,0),rings,mat)


def hazard(m, x,y,z,width):
    m.box((x,y,z),(width,1.06,.24),BLACK,0)
    for j in range(int(width)):
        m.box((x+j-width/2+.6,y,z+.14),(.46,1.05,.08),GOLD,0,(0,0,-.39))


def access(m, center, angle, count):
    with frame(m,center,(0,angle,0)):
        for s in (-1,1):
            x=1.17*s
            m.strut((x,0,0),(x,count*1.24+.62,0),.129,STEEL,n=6)
            for i in range(0,count,4):
                m.strut((x,i*1.24,0),(x,i*1.24,-.81),.17,ARMOR,n=6)
        for i in range(count):
            h=i*1.24+.31
            m.strut((-1.13,h,0),(1.13,h,0),.108,GOLD if i%4==0 else GRAY,n=6)


def rail(m,a,b):
    p=np.array(a)
    v=np.subtract(b,a)
    steps=int(np.linalg.norm(v)/5)+1
    for i in range(steps+1):
        q=p+v*(i/steps)
        m.strut(q,q+(0,2.96,0),.119,GOLD,n=6)
    for h in (1.4,2.96):
        q=p+(0,h,0)
        m.strut(q,q+v,.114,GOLD,n=6)


def hinge(m,p,s,r):
    with frame(m,p,(0,s*pi/2,0)):
        for z,w,h,c in ((0,1,.65,DARK),(.31,.93,.22,STEEL),(.48,.83,.15,NAVY),
                        (.56,.58,.12,DARK),(.64,.44,.15,ARMOR),(.72,.21,.11,GRAY)):
            m.disc((0,0,z*r),w*r,h*r,c,'z',16,bevel=.075)
        for i in range(8):
            t=tau*i/8
            m.disc((r*.713*cos(t),r*.713*sin(t),r*.56),.05*r,.12*r,STEEL,'z',6,bevel=0)


def fastened(m,x,y,z,w,h,c):
    """Countersunk cover with a dark gasket and a replaceable corner fastener."""
    m.box((x,y,z),(w,h,.76),DARK,.17)
    m.box((x,y,z+.49),(w-.38,h-.36,.64),c,.13)
    for dx in (-1,1):
        for dy in (-1,1):
            px,py=x+dx*(w*.5-.81),y+dy*(h*.5-.76)
            m.disc((px,py,z+.833),.345,.126,BLACK,'z',8,bevel=0)
            m.disc((px,py,z+.927),.23,.185,STEEL,'z',6,bevel=0)


def maintenance(t,s):
    # External deck crane on the port side and redundant cooling packs aft.
    with frame(t,(s*35,39.7,-7),(0,s*pi/2,0)):
        for i in range(3):
            x=(i-1)*6.96
            fastened(t,x,0,0,6.72,6.75,NAVY if i==1 else ARMOR)
            t.box((x,1.57,1.04),(3.5,.28,.27),WHITE,0)
            t.box((x-.67,.86,1.04),(2.16,.24,.27),GOLD,0)
        rail(t,(-10,3.53,.63),(10,3.53,.63))
    with frame(t,(s*25,35.42,11.85),(.23,0,0)):
        for i in (-1,1):
            fastened(t,i*3.85,0,0,7.4,6.34,TEAM if i==s else GRAY)
            t.box((i*3.85,-.36,1),(3.2,.39,.44),WHITE,0)
    for dx in (-1,1):
        x=s*25+dx*4.1
        t.box((x,15,-24.14),(7.67,15,4),ARMOR,.11)
        with frame(t,(x,15,-26.5),(0,pi,0)):
            fastened(t,0,0,0,7.24,13,GRAY)
            for i in range(6):
                t.box((0,i*1.3-3,1.06),(5,.57,.71),DARK,.06,(.34,0,0))
    if s<0:
        t.disc((-16,43.6,-6),3.8,4.5,DARK,n=12)
        t.disc((-16,46,-6),3.25,1.36,GOLD,n=12)
        t.box((-16,49,-6),(4.67,5.86,5),ARMOR,.16)
        for offset in (-1,1):
            a=-16+offset*1.66
            t.strut((a,50,-5),(a,55,8),.79,GOLD,n=8)
            t.ram((a,46,-6),(a,53,6),.52)
            t.strut((a,55,8),(a,53.3,16),.69,GRAY,n=8)
        t.disc((-16,53.3,16),.9,4.55,DARK,'x',10)
        t.strut((-16,53.3,16),(-16,48.85,16),.149,STEEL,n=6)
        t.box((-16,48.5,16),(1.04,1.64,1.04),GOLD,.16)
    # Flexible conduit routed around a removable side shroud.
    for i in range(3):
        t.tube([(s*(26+i),24,-18),(s*(32+i),20,-21),(s*(34+i),15,-20),
                (s*(34+i),9,-16),(s*(31+i),7,-11)],.56,BLACK if i!=1 else GRAY,n=8)


def leg(root,i,s):
    # The rear hinge sits well outside the waist so the negative space
    # between the thrust links is visible from the isometric camera.
    hip=root.child('thigh'+str(i),(15.6*s,52,-2))
    b=(6.1*s,-21,-18)
    c=(2.5*s,-23,21)
    knee=hip.child('shin'+str(i),b)
    foot=knee.child('foot'+str(i),c)
    hip.strut((0,0,0),b,5.6,DARK,.72,n=12)
    hinge(hip,(5.2*s,0,0),s,6.7)
    for side in (-1,1):
        hip.ram((4*side,-1,4.7),(6.1*s+side*4,-20,-13),1.6)
        hip.tube([(side*4,0,-5),(side*5,-5,-15),(s*5+side*4,-12,-22),
                  (6.1*s+side*4,-19,-18)],.72,BLACK,n=8)
    plate(hip,[(s*5,-16,-14,4,5,1.5),(s*4,-12,-9,6.8,7,2),
               (s*1,-2,-.5,8.6,8,2.3),(0,3,-1,8.1,6,2.7)],ARMOR)
    with frame(hip,(s*2.6,-6,3.9),(.77,0,.19*s)):
        fastened(hip,0,0,0,11.4,14,GRAY)
        hip.grille(0,1,1,8,6,7)
        hazard(hip,0,-4.2,.87,6)
    knee.disc((0,0,0),6.03,14.6,DARK,'x',16)
    hinge(knee,(7.3*s,0,0),s,5.7)
    knee.strut((0,0,0),c,4.7,ARMOR,.83,n=10)
    for side in (-1,1):
        knee.ram((5.65*side,-2,-1),(s*2.5+5.1*side,-22,19.2),1.51)
        knee.ram((2.8*side,1,4.2),(2.5*s+2.8*side,-20,25),1.24)
    # A slim, raked shin plate with independent side braces. Gaps at
    # both ends expose the polished rods and the ankle clevis.
    with frame(knee,(s*1.4,-9.1,15.3),(-.74,0,.072*s)):
        plate(knee,[(0,-11.1,0,5.2,2.1,1),(0,-6.2,.3,6.3,3.6,1.4),
                    (0,6.7,.1,7.3,4,1.6),(0,10.5,-.7,6,2.6,1.3)],DARK)
        for side in (-1,1):
            knee.box((6.2*side,0,1.4),(2.3,16,5),ARMOR,.16,(0,.13*side,.072*side))
            knee.strut((6*side,6,0),(5.1*side,12,-7),1.1,GRAY,n=8)
        fastened(knee,0,3.9,4,11.9,8.4,TEAM)
        fastened(knee,0,-4.6,3.9,10.7,7.7,GRAY)
        knee.grille(0,-4.6,4.82,7,5,7)
        for j in range(2):
            knee.box((2.19*s,5.2-j*1.07,4.93),(3.45,.52,.15),WHITE,0)
        hazard(knee,0,1.45,4.92,6)
        with frame(knee,(7.53*s,0,1.2),(0,s*pi/2,0)):
            knee.grille(0,0,0,4.2,11,5)
    for j in range(2):
        knee.tube([(s*(5+j),-2,-3),(s*(8+j),-6,-2),
                   (s*(9+j),-10,5),(s*(7+j),-14,9)],.46,BLACK,n=7)
    # Segmented sole, large heel spur and separated splayed toe pads.
    foot.disc((0,0,0),5.2,13.7,DARK,'x',14)
    hinge(foot,(6.6*s,.26,0),s,4.97)
    plate(foot,[(0,-7,0,7.3,9.9,2),(0,-4.1,0,8.3,10.7,2.9),
                (0,.8,.7,6.5,7,2.2),(0,2,.72,5.7,5,1.8)],DARK)
    foot.box((0,-4,-11.3),(13,6.4,9),ARMOR,.16,slope=.72)
    foot.box((0,-7.1,-9),(14,1.8,13),BLACK,.08)
    for side in (-1,1):
        with frame(foot,(5.6*side,-4,12),(0,.19*side,0)):
            foot.box((0,-2.92,0),(8.8,2.16,18),BLACK,.1)
            foot.box((0,-.69,0),(8.8,3.1,17.4),ARMOR,.12)
            foot.box((0,1.36,.73),(7.6,3.54,14.8),GRAY,.13,(.17,0,0),.78)
            foot.box((0,2.4,1),(4,2.2,8.6),NAVY,.11,(.17,0,0))
            foot.disc((0,1,-4),2.96,9.25,DARK,'x',12)
            foot.disc((4.68*side,1,-4),1.88,.6,STEEL,'x',10)
            for j in range(3):
                foot.box((side*4.32,-1.54,2+j*2),(.7,2.7,1.03),GRAY,0)
            hazard(foot,0,-.72,8.69,5)


def outboard(m,s):
    # Side mounts with open trusses and sliding emitter carriages.
    with frame(m,(s*41,0,0)):
        m.disc((-9*s,0,0),6.45,20,STEEL,'x',16)
        hinge(m,(8.65*s,0,0),s,7.65)
        m.box((0,0,-3),(19.3,16.2,26),DARK,.18)
        for dx in (-5.5,5.5):
            m.strut((dx,-4,-17),(dx,-4,25),2.1,ARMOR,n=12)
            m.ram((dx,5,-12),(dx,5,18),1.4)
        for dz in (-11,-2,7):
            m.box((0,7.2,dz),(20,5.8,8.45),NAVY if dz!=-2 else TEAM,.16,slope=.79)
        m.vents(0,10.2,-10.4,11,6,6)
        m.grille(0,-.15,-16.4,13,9,10)
        for z,r,h,c in [(13,6.37,15,ARMOR),(19,5.56,11,STEEL),(29,4.53,22,DARK),
                        (34,4.73,4,GRAY)]:
            m.disc((0,0,z),r,h,c,'z',16,bevel=.095)
        slide=m.child('slide' if s<0 else 'slide2',(0,0,0))
        for z,r,h,c in [(41,3.71,16,STEEL),(50,4.62,8,ARMOR),
                        (54.2,3.94,.92,GRAY),(54.76,3.05,.38,BLACK),(55,1.91,.27,DARK)]:
            slide.disc((0,0,z),r,h,c,'z',16,bevel=.095)
        anchor_rim(slide)
        slide.child('muzzle' if s<0 else 'muzzle2',(0,0,55.4))
        for side in (-1,1):
            m.box((side*5.9,0,20.5),(2,10,22),GRAY,.15,(0,side*-.065,0))
            for j in range(6):
                m.box((side*4.56,0,26.74+j*1.17),(.84,5.15,.55),STEEL,0)
            m.strut((side*4.8,-4.56,9),(side*4,-3.6,40),.8,NAVY,n=8)
        m.box((0,5.9,22),(8.1,1.95,25.7),ARMOR,.18,(.1,0,0))
        m.box((0,6.92,20),(4.3,.76,16),WHITE,.13,(.1,0,0))
        m.box((0,-8.1,-5.86),(16,5,19.3),GRAY,.16,slope=1.12)
        hazard(m,0,-8.2,3.87,10)
        with frame(m,(s*9.3,1,-9),(0,s*pi/2,0)):
            fastened(m,0,0,0,9.73,13.27,GRAY)
            m.grille(0,1,1.13,8.55,7.13,8)
            hazard(m,0,-4.4,.92,7)
        # The outer skirt shadows the side rails, with an inset equipment
        # hatch and a narrow identification band facing the field camera.
        with frame(m,(s*9.51,0,4.1),(0,s*pi/2,-s*.28)):
            fastened(m,0,0,0,17,15,ARMOR)
            fastened(m,0,3.5,.91,15,6,TEAM)
            for j in range(4):
                m.box((0,-1-j*1.47,1.21),(12,.61,1.08),GRAY,.05,(.32,0,0))
        for j in range(3):
            m.tube([(s*6-j*2,-2,-12),(s*7-j*2,-6,-21),(s*4-j*2,-10,-25),
                    (-j*2,-13,-17),(-j*2,-10,-8)],.72,BLACK,n=8)


def shoulders(t,s):
    x=25*s
    with frame(t,(x,0,-3)):
        # Keel, intake, cheek plates and forward maintenance sponson.
        plate(t,[(0,8,0,7,15,3),(0,16,0,10,21,4),(0,35,-3,12,21,5),
                 (0,41,-4,11,18,4),(0,43,-5,9.5,15,2)],ARMOR)
        for i in range(3):
            t.box((s*4,31.2,9-i*10),(16,14.8,9.52),TEAM if i==1 else GRAY,.21,
                  (.02,0,-s*.23),.76)
        with frame(t,(s*12.58,31,-6),(0,s*pi/2,-s*.21)):
            t.grille(0,0,0,15,8.55,12)
        t.box((0,26.1,18.7),(18,16,5),NAVY,.21,(.24,0,0),.93)
        with frame(t,(0,26,21.47),(.24,0,0)):
            t.grille(0,1.3,0,13.8,6.8,10)
            hazard(t,0,-4.6,.32,11)
            for dx in (-6,6):
                t.box((dx,-2.9,.2),(1.75,1.02,.52),LIGHT,.1)
        t.box((0,7.1,0),(14.4,16.5,24),DARK,.21)
        t.ram((5*s,2,7),(4*s,19,14),2)
        # Ceramic rear exhaust stacks, shrouds and heat-darkened lips.
        for i in range(2):
            a=4.16*(i*2-1)
            t.disc((a,38,-16),3.19,23,DARK,n=12)
            for y in (39,44,47.5):
                t.disc((a,y,-16),3.54,1.37,STEEL,n=12)
            t.disc((a,49,-16),2.86,1.68,ARMOR,n=12)
            t.disc((a,49.92,-16),2.38,.21,BLACK,n=12,bevel=0)
        t.box((0,43,-1),(18,2,21),GRAY,.13)
        # Slotted spill vanes project aft, breaking up the roofline at range.
        with frame(t,(s*5.6,35,-21),(-.48,0,s*-.19)):
            t.box((0,0,0),(10.1,21,7.8),DARK,.16,slope=.78)
            for j in range(6):
                t.box((0,-7+j*2.65,-3.6),(9,1.25,4),GRAY,.09,(-.28,0,0))
            t.box((s*4.8,2,0),(2,14.3,7.9),TEAM,.08)
            t.box((0,10,0),(8.1,.83,7.4),ARMOR,.09)
            t.vents(0,10.51,0,5.4,5.7,6)
        if s>0:
            # Asymmetrical bank of recessed shutters.
            t.box((0,48.6,-1),(16.7,10,19),NAVY,.17,(-.14,0,0))
            for dx in (-4.9,0,4.9):
                for y in (47.8,52):
                    t.disc((dx,y,8.81),2.08,1.86,ARMOR,'z',10)
                    t.disc((dx,y,9.8),1.65,.43,BLACK,'z',10)
                    t.disc((dx,y,10.1),1.32,.46,GRAY,'z',8)
            t.vents(0,54.1,2,11,7,8)
        else:
            # Open maintenance platform and a short antenna mast.
            t.hatch(0,44,1,8,9)
            rail(t,(-8.1,44,-9),(-8.1,44,8))
            rail(t,(-8.1,44,8),(6.5,44,8))
            for j in range(3):
                px=-5.5+j*3
                h=52+j*3.3
                t.disc((px,46,-8),.93,4,ARMOR,n=8)
                t.strut((px,47,-8),(px,h,-8),.3,STEEL,.53,n=8,brace=True)
                t.disc((px,h,-8),.37,1.1,RED,n=8,bevel=0)


def bridge(t):
    # A narrow command cab on a pitched glacis. Window frames are scaled
    # to a seated crew member rather than the width of the platform.
    plate(t,[(0,0,0,12,16,5),(0,7,2,20,21,5),(0,18,1,21,23,5),
             (0,37,-3,18.2,20,4.8),(0,42,-6,14.7,16,3)],DARK)
    for s in (-1,1):
        t.box((s*10,16,21.5),(15,21,6.8),ARMOR,.19,(.26,0,s*.12),.81)
        t.box((s*11,16,25.2),(8,17,1.67),TEAM,.17,(.26,0,s*.12),.8)
        t.box((s*7.45,29,17.9),(12,8.7,6.3),GRAY,.2,(.47,0,s*.12),.81)
        t.box((s*10,5.75,16),(15,5.5,8),GRAY,.21,(-.32,0,0))
        t.ram((s*13,0,-6),(s*21,12,-15),2.16)
        t.vents(s*6.6,42.19,-13,10.7,12,12)
        for j in range(2):
            t.tube([(s*(14+j*2),16,-19),(s*16,10,-26-j*2),(s*11,5,-29-j*2),
                    (s*6,4,-26-j*2),(s*5,8,-18)],.77,BLACK,n=8)
    t.box((0,15,24),(6.5,21,5.1),NAVY,.16,(.22,0,0))
    with frame(t,(0,14,26.9),(.22,0,0)):
        t.grille(0,0,0,5.7,12,6)
    # Side access ladder, working platform and individual windscreen panes.
    access(t,(17.2,10,24.63),0,15)
    t.box((-3,33,17),(24.8,1.25,9.2),ARMOR,.11)
    rail(t,(-15,33.58,21.4),(8.8,33.58,21.4))
    with frame(t,(-3,37.9,10)):
        t.box((0,0,0),(21,10.7,13.1),NAVY,.18)
        t.box((0,1.4,6.56),(18,4.6,1.6),BLACK,.12,(-.21,0,0))
        for i in range(5):
            x=(i-2)*3.38
            t.box((x,1.42,7.52),(3.1,3.1,.5),GLOW,.125,(-.21,0,0))
        t.box((0,4.59,1.72),(22.88,2.18,16.63),GRAY,.19)
        t.box((0,5.94,1.45),(17.2,.8,9),ARMOR,.13)
        t.serial(0,6.46,1.45,"041",.75)
        for x in (-9,9):
            t.box((x,-1.75,6.81),(1.59,1.02,.84),LIGHT,.12)
    t.box((10,38,10),(4.34,9.1,9),ARMOR,.11)
    t.disc((10,43.2,10),2.2,1.93,GRAY,n=12)
    t.box((10,45,10),(4,2.3,4.16),DARK,.1)
    t.box((10,45,12.12),(2.54,1.33,.32),RED,.13)
    t.box((0,23.4,-22.24),(25.2,24,6.9),NAVY,.14)
    with frame(t,(0,23,-26),(0,pi,0)):
        t.grille(0,0,0,20,14,19)
        hazard(t,0,-9.6,0,16)


def titan():
    root=Surface()
    root.box((0,52,-2),(36,13.6,20),DARK,.16,slope=.79)
    for y,r,h,c in [(57,16,3,STEEL),(59.1,15,2.1,BLACK),(61,15.8,2.7,ARMOR)]:
        root.disc((0,y,0),r,h,c,n=24)
    t=root.child('turret',(0,62,0))
    p=t.child('pitch',(0,13,2))
    bridge(t)
    for i,s in enumerate((-1,1),1):
        leg(root,i,s)
        shoulders(t,s)
        maintenance(t,s)
        arm=p.swivel(s,(41*s,0,0))
        outboard(arm,s)
    return root


if __name__=='__main__':
    titan().save('titan')
