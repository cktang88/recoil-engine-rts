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


def leg(root,i,s):
    # The rear hinge sits well outside the waist so the negative space
    # between the thrust links is visible from the isometric camera.
    hip=root.child('thigh'+str(i),(18.6*s,52,-2))
    b=(7.6*s,-21,-18)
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
               (s*1,-2,-.5,8.6,8,2.3),(0,3,-1,8.1,6,2.7)],WHITE)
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
    # The cast shinguard bridges the twin shocks. Its forward spur
    # terminates above the toe hinges to clear the ankle when walking.
    with frame(knee,(s*1.4,-9.1,15.3),(-.74,0,.072*s)):
        knee.loft([(0,0,-3.8,4,8),(0,.4,-.1,7.66,11.3),(0,.74,3.7,6.3,9.93),
                   (0,2.1,5.7,4.7,7.31)],DARK,16,.55)
        for side in (-1,1):
            knee.loft([(side*5.6,-.3,-2,1.34,7.6),(side*6.23,.4,1.84,2.37,9.2),
                       (side*4.9,.61,4.7,1.86,8.68),(side*3.6,3.12,6.8,1.32,5.73)],GRAY,14,.52)
            knee.strut((6*side,6,0),(5.1*side,12,-7),1.1,GRAY,n=8)
        knee.loft([(0,5.6,2.32,5.92,6.86),(0,6.5,4.41,6.32,6.07),
                   (0,5.67,7.3,4.46,4.22),(0,4.31,8.12,3.41,2.02)],TEAM,16,.52)
        with frame(knee,(0,-4.9,5.2),(-.28,0,0)):
            knee.grille(0,0,.25,8.38,5.72,8)
            hazard(knee,0,3.31,.4,7)
        for j in range(2):
            knee.box((2.3*s,4.75-j*1.08,8.13),(2.14,.57,.24),WHITE,0)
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
    with frame(foot,(13*s,-4,-3.5),(0,.19*s,0)):
        foot.box((0,-2.9,0),(12,2.2,8),BLACK,.12)
        foot.box((0,-1.13,0),(11.7,2.92,7.6),GRAY,.13,slope=.73)
        foot.strut((-5*s,2,0),(3*s,0,0),1.35,WHITE,n=8)
        foot.strut((-5*s,3,0),(1*s,1,0),.68,STEEL,n=8)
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


# Cross sections on the larger castings have a raised crown and recessed
# lower corners. Two narrow bevels along each fold catch the skylight.
def casing(m,sections,mat,bands=()):
    profile=np.array([(1,.23),(.71,.86),(.46,1),(-.46,1),(-.71,.86),
                      (-1,.23),(-.93,-.6),(-.59,-1),(.59,-1),(.93,-.6)])
    profile=np.stack([(1-f)*profile+f*np.roll(profile,1,axis=0) for f in (.087,0)]
                     +[.913*profile+.087*np.roll(profile,-1,axis=0)],axis=1).reshape(-1,2)
    rows=np.asarray(sections,dtype=float)
    mids=rows[1:-1]
    bevel=np.stack([.93*mids+.07*rows[:-2],mids,.93*mids+.07*rows[2:]],axis=1)
    rows=np.vstack((rows[0],bevel.reshape(-1,5),rows[-1]))
    grid=rows[:,None,:3]+np.pad(profile[None,:,:]*rows[:,None,3:5],((0,0),(0,0),(0,1)))
    m._skin(grid,mat)
    for z0,z1,finish in bands:
        # Wrap the paint break around the very same sections as the armor.
        def rim(z):
            i=np.searchsorted(rows[:,2],z)-1
            u=(z-rows[i,2])/(rows[i+1,2]-rows[i,2])
            return rows[i]*(1-u)+rows[i+1]*u
        strip=np.vstack((rim(z0),rows[(rows[:,2]>z0)&(rows[:,2]<z1)],rim(z1)))
        strip[:,3:5]+=.119
        sleeve=strip[:,None,:3]+np.pad(profile[None,:,:]*strip[:,None,3:5],((0,0),(0,0),(0,1)))
        m._skin(sleeve,finish,caps=False)


def outboard(m,s):
    # A long suspended carriage with an armored saddle at the aft bearing.
    with frame(m,(s*46,0,0)):
        m.disc((-12*s,0,0),6.45,26,STEEL,'x',16)
        casing(m,[(1*s,2,-24,4.1,5.2),(.3*s,1,-18,8.2,9.1),(0,0,-5,9.2,10.4),
                  (0,-.56,9,8,8.45),(0,0,17,6.1,5.2)],DARK)
        hinge(m,(8.65*s,0,0),s,7.65)
        for dx in (-5.5,5.5):
            m.strut((dx,-4,-17),(dx,-4,25),2.1,ARMOR,n=12)
            m.ram((dx,5,-12),(dx,5,18),1.4)
        casing(m,[(0,7,-21,4.1,1.83),(0,9,-11,8.45,4.16),
                  (0,8,2,9.16,3.5),(0,6.6,13,6.4,2.73),(0,5.1,23,4.2,1.22)],
               GRAY,[(-6,2,TEAM),(3.21,4.2,WHITE),(10,10.71,DARK)])
        m.vents(0,13.02,-11,7.3,6,5)
        with frame(m,(0,2,-24.6),(0,pi,0)):
            m.grille(0,0,0,7.1,8.31,6)
        for z,r,h,c in [(13,6.37,15,ARMOR),(19,5.56,11,STEEL),(29,4.53,22,DARK),
                        (34,4.73,4,GRAY)]:
            m.disc((0,0,z),r,h,c,'z',20,bevel=.095)
        slide=m.child('slide' if s<0 else 'slide2',(0,0,0))
        for z,r,h,c in [(41,4.08,16,STEEL),(50,5.63,8,ARMOR),
                        (54.2,3.94,.92,GRAY),(54.76,3.05,.38,BLACK),(55,1.91,.27,DARK)]:
            slide.disc((0,0,z),r,h,c,'z',20,bevel=.095)
        for y in (-3.6,3.6):
            for x in (-4.06,4.06):
                slide.strut((x,y,41.52),(x,y,53.14),.68,WHITE,n=8)
        slide.disc((0,0,46.1),5.84,1.2,WHITE,'z',20)
        slide.disc((0,0,52.61),5.84,1.2,WHITE,'z',20)
        anchor_rim(slide)
        slide.child('muzzle' if s<0 else 'muzzle2',(0,0,55.4))
        for side in (-1,1):
            casing(m,[(7.36*side,-1.5,4,2,3.3),(8.36*side,-2.3,10,2.21,6.8),
                      (7*side,.23,21,1.81,5.72),(5.44*side,.45,32,1.16,2.9)],
                   TEAM if side==s else GRAY,[(16.43,17.27,WHITE),(25,25.86,ARMOR)])
            m.strut((side*4.8,-4.56,9),(side*4,-3.6,40),.8,NAVY,n=8)
            m.strut((side*3.66,4.82,14),(side*2.7,4.31,38),.73,STEEL,n=8)
        for z in (20,24,28,31,37):
            m.disc((0,0,z),5.1,1.17,ARMOR,'z',16,bevel=.075)
        with frame(m,(s*8.71,1,-13),(0,s*pi/2,-s*.16)):
            fastened(m,0,0,0,10.89,12.34,GRAY)
            m.grille(0,1,1.13,8.55,7.13,8)
            hazard(m,0,-4.4,.92,7)
        for j in range(3):
            m.tube([(s*5-j*2,0,-18),(s*7-j*2,-6,-23),(s*4-j*2,-10,-23),
                    (-j*2,-13,-17),(-j*2,-9,-8)],.72,BLACK,n=8)


def shoulder(t,s):
    # Aft-swept turbine nacelles form the two high points of the silhouette.
    # Keep the cutout between them and the bridge visible from overhead.
    with frame(t,(25.9*s,0,0)):
        t.disc((0,13,2),7.2,14.62,DARK,'x',16)
        t.ram((-4*s,0,5),(3*s,25,-5),2.16)
        t.strut((-6*s,4,-8),(3*s,32,-23),3.54,ARMOR,n=12)
        casing(t,[(2*s,29,-40,5,6),(2*s,29,-34,9.7,11.5),
                  (s,24,-15,11.45,15.9),(0,21,2,9.11,14.24),
                  (-3*s,20,15,7,8.76),(-5*s,21.8,23,5.8,5.42)],DARK)
        # Forward guard has a ridge on its inboard edge. Sweeping the
        # sections inwards opens a notch for the moving outer assembly.
        casing(t,[(3*s,38,-37,6.9,2.42),(4*s,40,-25,11.7,7.5),
                  (4*s,36,-13,12.68,8.12),(2*s,30,4,11.21,7.12),
                  (-.86*s,27,15,8.79,6.5),(-4*s,26.6,24.33,5.23,3.29)],
               WHITE,[(-24,-23.13,DARK),(-12.84,-12,DARK),(-3.33,11.24,TEAM),
                     (12.45,14.19,WHITE),(18.52,19.42,ARMOR)])
        with frame(t,(-4*s,23.4,24.8),(.19,0,0)):
            t.grille(0,.26,0,10.3,8.6,9)
            hazard(t,0,-4.78,.32,8)
        # Outer breakwater and its recessed cooling shutters.
        casing(t,[(11*s,31,-37,1,4),(14*s,35,-27,3.86,8),
                  (14*s,32,-9,4.24,8.14),(13*s,30,2,4.36,6.32),
                  (7*s,27,14,1.85,2.57)],TEAM,[(-25,-23.31,WHITE),(-6,-4,DARK)])
        with frame(t,(18.26*s,32.1,-15),(.04,s*pi/2,-s*.13)):
            t.box((0,0,0),(17.26,7.63,.55),DARK,.1)
            for i in range(6):
                t.box((-6.85+2.74*i,0,.71),(1.42,6.09,1.63),GRAY,.08,(0,.22,-.11))
        # Ram air tower, raised for one side to carry the sensor cluster.
        with frame(t,(4*s,42.5,-22),(-.17,0,-s*.12)):
            plate(t,[(0,-6,0,8.1,10.64,3),(0,.67,-1,7.88,11,3),
                     (0,7,-3,6.35,8.1,2.84),(0,9.7,-3.56,5.66,7.94,2.25)],NAVY)
            t.box((0,9.77,-3.51),(10.7,.73,15.87),GRAY,.16)
            t.vents(0,10.22,-3.44,7.01,11,9)
            with frame(t,(0,4.54,7.89),(.51,0,0)):
                t.grille(0,0,0,10.21,6.19,9)
            t.box((s*7,2.66,-3.21),(1.22,9.7,8.8),ARMOR,.1,(0,0,.16*s))
            if s<0:
                for j in (-1,1):
                    t.strut((j*3.6,8.5,-8),(j*3.6,16.82+j*1.56,-8),.21,STEEL,n=7,brace=True)
                    t.disc((j*3.6,16.76+j*1.56,-8),.35,.83,RED,n=8,bevel=0)
        # Staging deck cantilevered beyond the upper turbine housing.
        with frame(t,(17*s,39.7,-13)):
            t.box((0,0,0),(13.7,1.22,32.17),GRAY,.21)
            t.hatch(0,.71,-5,9.13,12.26,ARMOR)
            rail(t,(6.24*s,.61,-15.2),(6.24*s,.61,15.1))
            rail(t,(6.24*s,.61,15.1),(-4.61*s,.61,15.1))
            for j in (-1,0,1):
                t.strut((5.5*s,-.48,j*10),(-.4*s,-7.82,j*10),.78,ARMOR,n=8)
            t.disc((3*s,2.31,-13),1.64,4.7,DARK,n=12)
            t.strut((3*s,4,-13),(3*s,14.12,-13),.26,STEEL,n=8,brace=True)
        for j in (-1,1):
            y=29.54+4.08*j
            for z,r,d,c in ((-39,3.89,5,ARMOR),(-41.81,3.53,2.44,STEEL),
                            (-42.7,3.09,1.09,BLACK),(-43.42,2.21,.54,DARK)):
                t.disc((s*1.44,y,z),r,d,c,'z',18)
        for i in range(3):
            t.tube([(s*(7+i),30,-23),(s*(10+i),21,-26),(s*(10+i),15,-20),
                    (s*(8+i),12,-14),(s*4,13,-11)],.66,BLACK if i!=1 else GRAY,n=8)


def bridge(t):
    # Narrow neck, broad swept shoulders and a deep armored prow.
    casing(t,[(0,22,-32,9,6),(0,20,-24,16.26,12.42),
              (0,16,-4,21.97,17.64),(0,13,13,18.24,13.22),
              (0,15,24,12.88,8.22),(0,13,32,8.61,4.67)],DARK)
    for s in (-1,1):
        t.ram((s*10,0,-9),(s*18,15,-17),2.16)
        t.ram((s*8,0,4),(s*15,15,12),2.13)
        casing(t,[(s*14,19,-8,6.46,7),(s*13,16,5,7.25,13.76),
                  (s*11,14,19,6.75,11.13),(s*8,15,29,5.12,7.7),
                  (s*5,15,36,4.32,4.71)],ARMOR,[(19.6,20.56,DARK),(25,32.46,TEAM)])
        with frame(t,(s*5.13,15.56,36.6),(.19,0,s*.11)):
            t.grille(0,0,0,7.27,6.47,6)
            t.box((s*1.1,3.69,.32),(4,.61,.79),LIGHT,.14)
        t.tube([(s*5,4,-14),(s*7,2,-24),(s*12,10,-28),(s*14,23,-22)],1,BLACK)
        with frame(t,(s*11.26,22.86,-14),(0,0,-s*.35)):
            t.box((0,7.66,0),(4.25,21.9,26),ARMOR,.21,(.13,0,0))
    # Forward command deck, glazing and heavy forward-sloped roof.
    casing(t,[(0,29,-24,9,5),(0,29,-10,14,9),(0,28,6,14.63,9.54),
              (0,25,21,12.63,6.87),(0,22.7,34,7.72,3.76)],NAVY,
           [(18.44,19.61,GRAY),(23,29.57,TEAM)])
    with frame(t,(0,31,14.92),(.25,0,0)):
        t.box((0,0,0),(22.8,8.61,12.5),BLACK,.17)
        for i in range(5):
            t.box(((i-2)*3.82,1.4,6.46),(3.42,3.91,.86),GLOW,.13,(-.16,0,0))
        for s in (-1,1):
            t.box((s*10.71,1,5.64),(1.17,6.86,3.61),GRAY,.09)
        t.box((0,4.68,-.65),(24.67,2.14,17.41),GRAY,.17)
        t.box((0,5.89,-.86),(12.44,.65,10),ARMOR,.12)
        t.serial(0,6.49,-.86,'041',.76)
    # Projecting bridge deck and exposed triangular lattice under the lip.
    with frame(t,(0,29,30.6)):
        t.box((0,0,0),(28.17,1.13,20.7),WHITE,.17)
        t.box((0,-3.38,0),(26.14,1.28,20.7),ARMOR,.14)
        t.box((0,-1.66,7.95),(24.29,2.73,1.13),BLACK,.11)
        for i in range(8):
            t.strut((-12+i*3,-.4-2.46*(i%2),9.6),(-9+i*3,-2.86+2.46*(i%2),9.6),
                    .25,STEEL,n=6)
        for s in (-1,1):
            t.box((s*12.7,-1.53,1.31),(2.43,4.49,17.72),WHITE,.17)
            rail(t,(s*13.11,.55,-8),(s*13.11,.55,9.74))
            t.hatch(s*6.42,.67,1.63,10.6,11.68,ARMOR)
        rail(t,(-13.11,.55,9.74),(13.11,.55,9.74))
    with frame(t,(0,20.7,37.22)):
        t.box((0,0,0),(15.7,8.14,8.7),ARMOR,.18)
        t.box((0,0,4.35),(13.1,6.4,1.38),BLACK,.21)
        for x,r,c in ((-3.52,1.81,GLOW),(.29,.68,RED),(3.32,1.18,GOLD)):
            t.disc((x,0,5.46),r+.57,2.12,GRAY,'z',16)
            t.disc((x,0,6.36),r+.37,.58,BLACK,'z',16)
            t.disc((x,0,6.69),r,.45,c,'z',16)
    with frame(t,(-12.88,11.82,35.31),(.21,-.36,0)):
        access(t,(0,0,0),0,14)
    # Dorsal walkways and offset communications platform above two radiator banks.
    t.box((0,35,-8.01),(24,4.57,21.64),ARMOR,.18)
    for s in (-1,1):
        t.vents(s*5.34,37.37,-10,8.51,14.53,9)
        rail(t,(s*11.38,37.26,-17.35),(s*11.38,37.26,1.32))
    t.disc((5,38,-3),4.83,2.67,STEEL,n=20)
    t.box((5,41,-3),(8.25,4.56,6.26),ARMOR,.18)
    t.box((5,42,.46),(6.81,2.78,1.44),BLACK,.19)
    for x,r,c in ((3.2,.94,GLOW),(5.34,.83,RED),(7.07,.53,GRAY)):
        t.disc((x,42,1.41),r,.67,c,'z',12)
    t.box((5,43.96,-3),(9.83,1.72,8.07),WHITE,.13)
    t.box((0,23,-30.5),(22,16,6),NAVY,.14)
    with frame(t,(0,23,-33.9),(0,pi,0)):
        t.grille(0,0,0,19,12,17)
        hazard(t,0,-6.8,.28,16)


def titan():
    root=Surface()
    root.box((0,52,-2),(41,13.6,20),DARK,.16,slope=.79)
    for y,r,h,c in [(57,16,3,STEEL),(59.1,15,2.1,BLACK),(61,15.8,2.7,ARMOR)]:
        root.disc((0,y,0),r,h,c,n=24)
    t=root.child('turret',(0,62,0))
    p=t.child('pitch',(0,13,2))
    bridge(t)
    for i,s in enumerate((-1,1),1):
        leg(root,i,s)
        shoulder(t,s)
        arm=p.swivel(s,(46*s,0,0))
        outboard(arm,s)
    return root


if __name__=='__main__':
    titan().save('titan')
