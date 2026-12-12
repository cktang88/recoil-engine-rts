"""Bastion: six independently rigged outriggers carrying a reinforced deck."""
from contextlib import contextmanager
from math import atan2, cos, pi, sin, tau
import numpy as np

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY, rotation
    from .surface import Surface
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY, rotation
    from surface import Surface


class Walker(Surface):
    """Reserve the densest tessellation for the large shields and body."""
    def _skin(self,grid,mat,normals=None,caps=True):
        if normals is None and grid.shape[:2] == (10,16):
            grid=grid[[0,1,2,3,5,7,9]]
            if np.ptp(grid,axis=(0,1)).max() < 9:
                grid=grid[:,::2]
            else:
                grid=grid[:,[0,1,3,4,5,7,8,9,11,12,13,15]]
        super()._skin(grid,mat,normals,caps)

    def ram(self,a,b,r):
        a=np.array(a)
        d=np.array(b)-a
        self.strut(a,b,.66*r,STEEL,n=8)
        self.strut(a,a+.58*d,r,ARMOR,n=8)
        for u,v,mat in ((.32,.37,GOLD),(.54,.64,DARK),(.91,1,ARMOR)):
            self.strut(a+u*d,a+v*d,r*1.08,mat,n=8)


def hatch(m,side,first):
    """Conformal segmented radiator panels following the outer shell triangles."""
    # Each of seven shell cross-sections has 12 vertices plus a UV seam.
    skin=np.asarray(m.verts[first:first+91]).reshape(7,13,8)
    def point(u,v,h):
        if side<0: u=6-u
        i,j=int(u),int(v)
        a,b=u-i,v-j
        if a+b<=1:
            row=(1-a-b)*skin[j,i]+a*skin[j,i+1]+b*skin[j+1,i]
        else:
            row=(a+b-1)*skin[j+1,i+1]+(1-a)*skin[j+1,i]+(1-b)*skin[j,i+1]
        return row[:3]+row[3:6]*h

    def band(u0,u1,v0,v1,z,mat):
        cols=[u0]+[i for i in range(1,6) if u0<i<u1]+[u1]
        rows=[v0]+[i for i in range(1,6) if v0<i<v1]+[v1]
        for u,v in zip(cols,cols[1:]):
            for a,b in zip(rows,rows[1:]):
                pts=np.array([point(u,a,z),point(v,a,z),point(v,b,z),point(u,b,z)])
                m.face(pts[::side],mat)
    # Dark collar, raised cooling ribs, warning chevrons, and flush panel gaps.
    band(.85,5.14,1.25,1.4,.085,ARMOR)
    band(.85,5.14,1.4,1.54,.1,GOLD)
    band(.82,5.08,3.52,3.58,.11,BLACK)
    band(1.64,3.5,1.96,3.03,.14,DARK)
    band(1.7,3.44,2,3,.2,BLACK)
    for i in range(5):
        a=2.06+i*.184
        band(1.85,3.31,a,a+.095,.29,GRAY)
    band(2.42,3.16,3.15,3.27,.17,GRAY)
    band(2.42,2.49,3.68,5.04,.12,ARMOR)
    band(2.49,2.66,3.68,4.08,.15,TEAM)
    band(2.49,2.66,4.13,4.23,.15,TEAM)
    band(2.49,2.66,4.28,4.38,.15,TEAM)


@contextmanager
def frame(piece, center, angles=(0, 0, 0)):
    """Rotate local modeling space while preserving world-aligned animation axes."""
    old = piece.origin, piece.axes
    piece.origin = piece.axes @ center + piece.origin
    piece.axes = piece.axes @ rotation(*angles)
    try:
        yield
    finally:
        piece.origin, piece.axes = old


def lathe(m, profile, finish, n=12):
    """Smooth turned profile around +Z. Radius followed by height."""
    angles = np.arange(n)*tau/n
    rings = np.array([[r*np.cos(angles), r*np.sin(angles), np.full(n,z)] for r,z in profile])
    m._skin(rings.transpose(0,2,1), finish)


def flange(m, z, radius, length, finish, n=12):
    chamfer = min(.09*radius,length*.22)
    l=length/2
    lathe(m,[(radius-chamfer,z-l),(radius,z-l+chamfer),(radius,z+l-chamfer),
             (radius-chamfer,z+l)],finish,n)


def stud(m, p, size, height, mat):
    m.disc(p,size,height,mat,'z',6,bevel=0)


def bearing(m, position, yaw, r):
    with frame(m, position, (0,yaw,0)):
        flange(m,0,r,r*1.71,DARK)
        flange(m,.87*r,.87*r,.24*r,STEEL)
        flange(m,1.02*r,.73*r,.19*r,ARMOR)
        flange(m,1.12*r,.34*r,.18*r,GOLD,10)
        stud(m,(0,0,1.25*r),r*.24,.13*r,BLACK)
        for i in range(4):
            a=tau*i/4
            stud(m,(.55*r*cos(a),.55*r*sin(a),1.14*r),.075*r,.09*r,STEEL)


def leg(root, index, sign, rank):
    # Raked front and rear legs fan out from the same elliptical hip shell.
    yaw = sign*(pi/2-rank*.79)
    hip = (sign*(8.2 if rank else 11.4),17.8,rank*9.7)
    thigh = root.child('thigh'+str(index),hip)
    span = 14 if rank else 15
    radial = rotation(0,yaw,0)
    knee = radial @ (0,3,span)
    shin = thigh.child('shin'+str(index),knee)
    ankle = radial @ (0,-18.6,4.1)
    foot = shin.child('foot'+str(index),ankle)
    with frame(thigh,(0,0,0),(0,yaw,0)):
        # Cable bundles follow the lower edge of the knee linkage.
        thigh.tube([(0,0,-2),(0,0,5),(0,3,span)],[3.7,2.2,2.8],DARK)
        thigh.ram((-2.7,.44,1),(-2.7,2.4,span-1),1.12)
        thigh.tube([(2.1,-.6,1),(3.4,-1,5),(3.2,1,span-1)],.64,BLACK,7)
        thigh.tube([(1.2,-1.2,0),(2.3,-1.8,6),(2.1,.2,span-1)],.34,GOLD,6)
        thigh.blade((0,3.48,span*.48),8.9,span+1,2.6,GRAY,(-.22,0,0),nose=.55)
        thigh.blade((0,4.39,span*.5),7.4,span-.62,1.4,NAVY,(-.25,0,0),nose=.24)
        thigh.strut((0,4.99,span*.25),(0,6.05,span*.7),.51,STEEL,.68,7)

    with frame(shin,(0,0,0),(0,yaw,0)):
        bearing(shin,(0,0,0),pi/2,3.58)
        bearing(shin,(0,0,0),-pi/2,3.58)
        shin.tube([(0,0,0),(0,-9,1.2),(0,-18,4.1)],[2.76,1.82,1.54],ARMOR,10)
        shin.ram((-2.45,-1,-.27),(-2.2,-16.91,3.2),1.13)
        shin.ram((2.3,-1,-.27),(2.1,-17.6,3),.95)
        shin.tube([(1.1,-2,-2.2),(1.52,-5.4,-2.9),(1.4,-10,-.4),(.5,-16,3)],.41,BLACK,6)
        # Replaceable shin plates leave the heel actuator accessible.
        with frame(shin,(0,0,0),(1.33,0,0)):
            shin.loft([(0,.2,-3,2.1,.5),(0,2,-1.72,4.03,1.3),(0,2.2,3.1,4.5,1.9),
                       (0,1.5,10.4,3.21,1.34),(0,1,14,1.67,.88)],DARK,12)
            shin.box((0,3.59,6.32),(7.73,3.46,16.84),GRAY,.24,(.096,0,0),.8,-.8)
            shin.box((0,4.41,1.16),(8.1,3.21,6.37),TEAM,.19,(-.08,0,0),.81)
            shin.box((0,5.11,8.85),(6.24,1.01,8.27),WHITE,.2,(.1,0,0))
            shin.box((0,5.64,7.44),(3.7,.41,4.03),BLACK,.13,(.1,0,0))
            for j in range(4):
                shin.box((0,6.08-.08*j,6.18+.8*j),(3.49,.21,.44),ARMOR,0,(.35,0,0))
            for side in (-1,1):
                for z in (1.14,10.77):
                    shin.disc((side*2.44,6.22-z*.07,z),.24,.34,STEEL,n=6,bevel=0)
            shin.box((0,4.39,13.29),(6.55,1.21,1.14),ARMOR,.11)
            shin.box((0,4.97,13.3),(3.61,.12,.53),GOLD,0)
    with frame(foot,(0,0,0),(0,yaw,0)):
        foot.disc((0,.11,0),2.09,5.67,ARMOR,'x',12)
        for side in (-1,1):
            foot.disc((side*2.91,.11,0),1.49,.45,STEEL,'x',8,bevel=0)
            foot.disc((side*3.21,.11,0),1.04,.4,BLACK,'x',6,bevel=0)
            foot.blade((side*1.44,-.35,1.2),3.7,8.86,2.6,DARK,(.37,side*.23,0),nose=.35)
            foot.strut((side*1.66,-1.48,.3),(side*2.42,-1.66,4.52),.68,BLACK,n=7)
        foot.blade((0,-1.17,-1.71),4,5.33,1.76,ARMOR,(.23,pi,0),nose=.54)


def body(m):
    m.loft([(0,18,-20,5.5,2.2),(0,18,-17,11,4.5),(0,17,-9,13,6.5),
            (0,18,6,15,7),(0,19,13,11,5),(0,17,19,6,3)],DARK,24,.64)
    m.blade((0,17.8,14.1),18.5,16,7.3,ARMOR,(.57,0,0),nose=.43,arch=.31)
    for i in range(-3,4):
        m.strut((1.49*i,13,18.1),(1.49*i,20.67,19.35),.51,GRAY,n=6)
    for s in (-1,1):
        m.blade((s*10.7,20.3,1),10.41,33,5.6,NAVY,(0,s*.16,-s*.44),sweep=-s*4.25,nose=.27)
        m.blade((s*8.2,20.34,14.5),6.3,13,3.1,GRAY,(.35,-s*.32,-s*.39),nose=.24)
        m.tube([(s*11.6,17,-12),(s*14.7,14,-2),(s*12.1,15,13)],.69,STEEL)
        m.tube([(s*12.2,17,-12),(s*15.5,13,-2),(s*12.1,16,13)],.47,BLACK)
        with frame(m,(s*5,18,-17.8),(0,pi,0)):
            flange(m,0,3.53,5,ARMOR)
            flange(m,2.1,3.06,1.1,BLACK)
            flange(m,2.59,2.25,.65,ARMOR)
            flange(m,2.93,1.63,.52,DARK)
    with frame(m,(0,22,0),(-pi/2,0,0)):
        flange(m,-.38,13.6,3,ARMOR,32)
        flange(m,1.65,12.66,1.44,STEEL,32)
        flange(m,2.63,12.29,1.53,ARMOR,32)
        flange(m,3.78,13.6,1.71,DARK,32)


def bolted_plate(m,x,y,z,w,d,h,c):
    """A removable plate on a dark gasket, with exposed hex fasteners."""
    m.box((x,y,z),(w,h,d),DARK,.12)
    m.box((x,y+.18,z),(w-.38,h,d-.38),c,.11)
    for i in (-1,1):
        for j in (-1,1):
            m.disc((x+i*(w*.5-.81),y+h*.5+.21,z+j*(d*.5-.81)),
                   .25,.23,STEEL,n=6,bevel=0)


def handle(m,origin,width,height,mat=ARMOR):
    with frame(m,origin):
        for s in (-1,1):
            m.strut((s*width,0,0),(s*width,height,0),.16,mat,n=6)
        m.strut((-width-.11,height,0),(width+.11,height,0),.17,mat,n=6)


def crown(t):
    """Asymmetric service deck, access cover, recessed vents and safety rails."""
    t.box((0,14.49,-4.81),(22.1,3.79,20.4),ARMOR,.17,slope=.88)
    bolted_plate(t,-4.82,16.17,-5.8,9.1,15.7,.93,GRAY)
    t.vents(-4.82,16.89,-7.91,6.9,9.16,10)
    t.box((-4.82,17.12,-7.91),(.53,.45,9.6),ARMOR,0)
    t.hatch(-4.82,16.96,-.86,5.33,2.81,NAVY)
    bolted_plate(t,4.62,16.43,-5.8,9.37,15.7,1.4,ARMOR)
    with frame(t,(4.37,17.3,-4),(-pi/2,0,0)):
        for z,r,h,c in [(0,3.96,.72,DARK),(.44,3.49,.46,STEEL),(.74,3.07,.53,GRAY)]:
            flange(t,z,r,h,c,n=16)
        for i in range(8):
            a=i*tau/8
            stud(t,(2.49*cos(a),2.49*sin(a),1.05),.21,.24,DARK)
    handle(t,(4.37,18.22,-3.61),1.15,.82)
    t.box((4.29,18,-7.17),(2.47,.73,.83),TEAM,.07)
    t.vents(4.61,17.36,-10.49,6.31,3.4,6)
    # Twin narrow stacks with blackened lips and slotted heat shields.
    for x in (-5.01,-.63):
        t.box((x,14.2,-15.83),(4.51,4.51,5),DARK,.17)
        for y,r,h,c in [(16,1.94,3.49,GRAY),(17.46,2.1,.71,ARMOR),(18.3,1.62,1.37,DARK),
                        (19.1,1.74,.54,STEEL),(19.37,1.43,.23,BLACK)]:
            t.disc((x,y,-15.82),r,h,c,n=14,bevel=0)
        for j in range(4):
            t.box((x,19.53,-16.68+j*.57),(2.11,.17,.22),DARK,0)


def carapace(t):
    t.box((0,6.7,-3),(29,13.49,32.7),ARMOR,.24,slope=.84,lean=-3.2)
    t.box((0,6.54,9.43),(23.28,10.89,19.36),DARK,.18,slope=.76,lean=-3.18)
    t.box((0,5.01,16),(16.33,7.82,11.7),GRAY,.19,slope=.75,lean=-1.28)
    t.grille(0,4.47,21.45,12.1,4.43,11)
    # The ladder crosses the forward sloping armour to the upper access deck.
    with frame(t,(0,11.68,11.66),(.48,0,0)):
        t.box((0,0,0),(15.77,3.26,18.2),ARMOR,.13,slope=.83)
        bolted_plate(t,1.17,1.42,0,9.75,16.46,1.21,GRAY)
        t.box((.16,2.26,-.06),(3.81,.14,16.03),TEAM,0)
        t.hatch(2.46,2.43,1.67,4.91,5.26,ARMOR)
        handle(t,(2.43,2.74,1.73),1.11,.73)
        for side in (-1,1):
            x=-4.54+1.61*side
            t.strut((x,2.86,-8.63),(x,2.86,8.14),.21,STEEL,n=6)
            for z in (-7,0,7):
                t.box((x,1.91,z),(.44,1.74,.46),DARK,0)
        for j in range(9):
            t.strut((-6.12,2.86,-7.7+j*1.92),(-2.92,2.86,-7.7+j*1.92),.19,
                    GOLD if j in (0,8) else ARMOR,n=6)
    for s in (-1,1):
        with frame(t,(s*9.08,8.02,9.82),(.34,-.19*s,-.28*s)):
            t.box((0,0,0),(8.8,6.4,23.91),TEAM,.2,slope=.67)
            bolted_plate(t,0,3.11,2.08,5.79,14.61,.87,GRAY)
            t.vents(0,3.81,.86,4.77,6.17,7)
            handle(t,(0,3.85,6.53),1.44,.69,GOLD)
        t.box((s*10.4,8,-12.41),(9.42,8.3,17.87),TEAM,.19,(-.12,-.23*s,-.24*s))
        t.tube([(s*13,5.4,-9),(s*15,5.8,-18),(s*9,4,-23),(s*4,3,-20)],1.63,BLACK)
        t.tube([(s*13.9,5.4,-9),(s*15.9,6.68,-18),(s*9,5.31,-23),(s*4,4,-20)],.58,GOLD)
        t.ram((s*9.9,4.7,-6),(s*17,8.22,-15),1.58)
        t.strut((s*7,7.6,0),(s*21,7.6,0),3.25,DARK)
    crown(t)
    # Asymmetric telemetry vanes.
    for i in range(2):
        a=(-8.2-i*2.17,11,-13.6)
        b=(-9.65-i*2.56,24.3-i*4.6,-20.6)
        t.strut(a,b,.44,ARMOR,.42,8,brace=True)
        tip=len(t.verts)
        t.ellipsoid(b,(.29,.49,.31),RED,n=8,rings=5)
        t.lod_anchors.extend(tip+i for i in (0,18,20,22,24,45))


def anchor_rim(slide):
    """Keep the moving tip centered on its marker as the mesh simplifies."""
    xyz=np.asarray(slide.verts)[:,:3]
    rim=np.flatnonzero(xyz[:,2] > xyz[:,2].max()-.002)
    for axis in (0,1):
        coords=xyz[rim,axis]
        slide.lod_anchors.extend((rim[coords.argmin()],rim[coords.argmax()]))


def emitter(p,s):
    with frame(p,(s*17.4,0,0)):
        p.loft([(s*1.37,3.5,-20,3.5,3),(s*1.44,2.74,-16,6.4,6.14),
                (0,.77,-6,7.8,8),(0,.36,4,6.85,6.11),(0,0,14.6,4.7,4.21)],DARK,20)
        shell=len(p.verts)
        p.blade((s*2,4.71,-3),14.71,33.45,6.67,GRAY,(.23,-s*.03,-s*.38),
                sweep=-s*3.8,nose=.28,arch=.34)
        with frame(p,(s*1.43,6.47,-4.56),(.16,-s*.045,-s*.13)):
            p.box((0,0,0),(14.14,7.14,31.37),DARK,.19,slope=.81)
            p.box((0,.41,-.21),(14.3,7.21,30.82),GRAY,.18,slope=.82)
            bolted_plate(p,0,4.03,-7.12,10.88,13.1,.79,ARMOR)
            p.vents(0,4.7,-7.03,8.6,10.41,11)
            p.box((0,4.98,-7.03),(.42,.66,10.42),GRAY,0)
            bolted_plate(p,0,4.06,5.14,10.88,10.71,.89,TEAM)
            p.serial(.21,4.81,4.47,'14',.71)
            handle(p,(0,4.81,8.74),1.93,.74)
            # Low guard rail around the maintenance walkway.
            x=s*5.22
            for z in (-11,-5,1,7):
                p.strut((x,3.78,z),(x,6.66,z),.21,ARMOR,n=6)
            p.strut((x,6.59,-11.12),(x,6.59,7.14),.24,GOLD,n=6)
            p.strut((x,5.49,-11.12),(x,5.49,7.14),.16,STEEL,n=6)
            p.grille(0,.91,15,8.2,3.1,7)
        with frame(p,(s*7.3,2.17,-4.8),(.12,-s*.05,-s*1.1)):
            p.box((0,0,0),(10.43,4.12,27.09),ARMOR,.14)
            bolted_plate(p,0,2.1,-6.61,8.94,10.94,.89,TEAM)
            bolted_plate(p,0,2.03,6.21,8.94,11.75,.73,WHITE)
            p.vents(0,2.77,6.27,6.88,6.93,7)
        bearing(p,(s*8.01,.79,-3.8),s*pi/2,4.15)
        with frame(p,(s*1.9,3.33,-19.77),(0,pi,0)):
            flange(p,0,4.57,3.8,GRAY,24)
            flange(p,1.64,4.72,1.42,STEEL,24)
            flange(p,2.3,4.23,.87,BLACK,24)
            flange(p,2.71,3.21,.34,DARK,24)
            for i in range(12):
                with frame(p,(0,0,0),(0,0,i*tau/12)):
                    p.strut((.19,1.34,3.24),(1.5,3.64,3.21),.27,ARMOR,n=6)
            flange(p,3.24,1.87,.68,DARK,16)
            flange(p,3.74,1.09,.43,GOLD,12)
        for d in (-1,1):
            p.tube([(d*3.44,-3.01,-11),(d*4.8,-5,1.84),(d*4.13,-2,14.21)],.94,BLACK)
            p.tube([(d*3.4,-2.84,-11),(d*5.68,-5.02,1.91),(d*5.3,-1.46,12.6)],.5,GOLD)
        # Armoured mantlet with recessed end cap and bolted wear collar.
        p.box((0,0,11.97),(12.7,12.33,9.01),ARMOR,.26)
        p.box((0,.16,15.57),(11.47,11.16,3.97),GRAY,.23)
        for x in (-4.1,4.1):
            for y in (-3.63,3.63):
                stud(p,(x,y,17.59),.48,.69,STEEL)
        flange(p,18.1,5.14,1.54,DARK,16)
        slide=p.child('slide' if s>0 else 'slide2',(0,0,0))
        for z,r,h,c in [(20.41,4.17,4.22,STEEL),
                        (23.46,4.43,3.7,ARMOR),(25.97,4.12,1.58,TEAM),
                        (28.1,4.65,3.11,DARK),(30.15,4.48,1.41,GRAY),
                        (31.03,3.71,.67,BLACK),(31.39,2.99,.24,ARMOR),
                        (31.54,2.64,.18,DARK),(31.67,1.49,.19,GOLD),
                        (31.78,1.24,.19,BLACK),(31.87,.47,.09,RED)]:
            flange(slide,z,r,h,c,16)
        for i in range(8):
            with frame(slide,(0,0,0),(0,0,tau*i/8)):
                slide.box((0,4.38,23.51),(1.82,.84,8.59),ARMOR,.12)
                stud(slide,(0,3.84,30.97),.26,.54,STEEL)
        anchor_rim(slide)
        slide.child('muzzle' if s>0 else 'muzzle2',(0,0,31.96))
        p.ram((s*6,-1,3.2),(s*4.61,-1,18.4),.91)
        hatch(p,s,shell)


def bastion():
    model=Walker()
    body(model)
    for index in range(6):
        leg(model,index+1,(-1,1)[index%2],1-index//2)
    turret=model.child('turret',(0,25.8,0))
    carapace(turret)
    pitch=turret.child('pitch',(0,7.63,0))
    for s in (-1,1):
        arm=pitch.swivel(s,(s*17.4,0,0))
        emitter(arm,s)
    return model


if __name__ == '__main__':
    bastion().save('bastion')
