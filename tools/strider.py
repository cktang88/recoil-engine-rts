"""Strider, heavy industrial chassis. Generate from repository root with python tools/strider.py."""
from math import cos, sin, tau, pi
import numpy as np
from models import (rotation, WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM,
                    GLOW, GOLD, RED, LIGHT, NAVY)
from surface import Surface

# All assemblies are in bind pose, positive Z forward. Each arm's emitter
# and both leg chains use separate pivots for the in-engine unit script.
class Carapace(Surface):
    """Imprint seams, stencils and inlays on the most recent curved shell."""
    def _skin(self,grid,mat,normals=None,caps=True):
        self.shell = len(self.verts),grid.shape[1],grid.shape[0]
        super()._skin(grid,mat,normals,caps)

    def mark(self, u0,u1,v0,v1,mat,relief=.075):
        # Coordinates use turns around the shell and fraction along spine.
        # Split the patch on every mesh edge so it hugs sharp changes in slope.
        first,n,m = self.shell
        def divisions(a,b,size):
            return [a]+[i/size for i in range(int(a*size)-1,int(b*size)+1)
                        if a+.0001<i/size<b-.0001]+[b]
        def point(u,v):
            index=int(u*n+1e-5)%n
            row=min(m-2,int(v*(m-1)))
            a,b=u*n-int(u*n+1e-5),v*(m-1)-row
            j=first+row*(n+1)+index
            k=j+n+1
            value=((1-a)*self.verts[j]+a*self.verts[j+1])*(1-b)
            value+=((1-a)*self.verts[k]+a*self.verts[k+1])*b
            value[3:6]/=np.linalg.norm(value[3:6])
            value[:3]+=value[3:6]*relief
            value[6]=(mat+.26+.48*(u-u0)/(u1-u0))/16
            value[7]=.26+.48*(v-v0)/(v1-v0)
            return value
        us,vs=divisions(u0,u1,n),divisions(v0,v1,m-1)
        start=len(self.verts)
        for v in vs:
            for u in us:
                self.verts.append(point(u,v))
        for i in range(len(vs)-1):
            for j in range(len(us)-1):
                a=start+i*len(us)+j
                b=a+len(us)
                self.tris.extend(((a,a+1,b),(a+1,b+1,b)))


def upright(p, rows, material, n=12, power=.65):
    """Vertical section, rows x,y,z,half-width,half-depth from bottom up."""
    frame = p.axes
    p.axes = frame @ rotation(-pi/2)
    p.loft([(x,-z,y,w,d) for x,y,z,w,d in rows],material,n,power)
    p.axes = frame


def axle(p,x,y,z,r,sign):
    for offset,rad,h,c in [(0,1,.49,BLACK),(.24,.89,.29,GRAY),(.43,.74,.13,DARK),
                           (.53,.49,.14,STEEL),(.63,.32,.1,ARMOR),(.69,.11,.08,GOLD)]:
        p.disc((x+sign*offset*r,y,z),rad*r,h*r,c,'x',14,bevel=0)
    for i in range(6):
        a=i*tau/6
        p.disc((x+sign*.5*r,y+r*.62*cos(a),z+r*.62*sin(a)),r*.072,r*.09,
               STEEL,'x',5,bevel=0)


class Forging(Carapace):
    """Folded armor, with a short bevel either side of every plate crease."""
    def loft(self, sections, mat, n=16, power=.65):
        # Place vertices directly beside the folds. Long flat faces stay flat
        # and the narrow band around each ridge catches the directional light.
        corners=np.array([(1,.53),(.56,1),(-.56,1),(-1,.53),
                          (-1,-.53),(-.56,-1),(.56,-1),(1,-.53)],dtype=float)
        # A 24-point loop, 3 points per beveled corner, seam on the right.
        prev=np.roll(corners,1,axis=0)
        after=np.roll(corners,-1,axis=0)
        contour=np.stack([.94*corners+.06*prev,corners,.94*corners+.06*after],axis=1)
        contour=contour.reshape(-1,2)
        contour=np.roll(contour,1,axis=0)
        rows=np.asarray(sections,dtype=float)
        inner=rows[1:-1]
        bends=np.stack([.94*inner+.06*rows[:-2],inner,.94*inner+.06*rows[2:]],axis=1)
        rows=np.vstack((rows[0],bends.reshape(-1,5),rows[-1]))
        grid=np.repeat(rows[:,None,:3],24,axis=1)
        grid[:,:,:2]+=contour[None,:,:]*rows[:,None,3:5]
        self._skin(grid,mat)

    def blade(self,center,width,depth,thickness,mat,rot=(0,0,0),sweep=0,nose=.13,arch=.15):
        old=self.origin,self.axes
        self.origin=self.axes@center+self.origin
        self.axes=self.axes@rotation(*rot)
        w,d,h=width*.5,depth*.5,thickness*.5
        self.loft([(0,0,-d,.78*w,.68*h),(0,.1*h,-d*.77,w,h),
                   (.4*sweep,0,d*.29,w*(.78+nose*.18),.91*h),
                   (sweep,-arch*width*.21,d,w*max(.29,nose),.48*h)],mat)
        self.origin,self.axes=old


def leg(root,i,s):
    a=root.child('thigh'+str(i),(5.35*s,24.6,-1.8))
    knee=np.array([2.15*s,-10.7,7.1])
    a.strut((0,0,0),knee,2.18,BLACK,.8)
    axle(a,1.3*s,0,0,3.09,s)
    a.ram((2.2*s,-1.1,-1.7),knee+[1.6*s,-.2,-2.4],.74)
    a.tube([(-1.18*s,0,-1),(-1.24*s,-4,-.26),(-.6*s,-9,1.3),
            (1.6*s,-11,4.4)],.37,DARK,7)
    upright(a,[(2*s,-9.8,7.9,1.3,1.1),(2*s,-8.5,7.25,2.43,2.05),
               (s,-4.7,4.5,3.28,2.8),(.7*s,-2.6,3.3,3.36,2.3),
               (.46*s,-1.1,3.16,2.9,1.1)],ARMOR)
    upright(a,[(2*s,-9.7,8.76,.63,.45),(2.17*s,-8.1,8.5,2.29,1.1),
               (1.4*s,-4.6,5.66,3.14,2.12),(1*s,-1.8,4.19,3.26,1.83),
               (.91*s,-.81,4.15,2.52,1.12)],WHITE,16)
    a.mark(.52,.98,.31,.34,ARMOR)
    a.mark(.52,.98,.36,.4,GOLD)
    for j in range(3):
        a.mark(.59,.91,.73+.06*j,.756+.06*j,DARK)
    a.mark(.71,.79,.43,.72,NAVY)
    a.mark(.74,.76,.45,.67,STEEL,.13)
    upright(a,[(4.3*s,-8.53,6.39,.49,.98),(4.51*s,-5.6,4.17,.9,2.15),
               (4.11*s,-3.64,2.86,1.03,2.36),(3.76*s,-1.66,2.67,.47,1.32)],TEAM)
    a.mark(0,.99,.23,.29,ARMOR)
    a.mark(.01,.99,.61,.65,WHITE)
    a.blade((1.5*s,-4.61,7.24),1.95,7.7,.51,NAVY,(.94,0,.12*s))

    b=a.child('shin'+str(i),knee)
    heel=np.array([1.14*s,-10.8,-9.18])
    b.strut((0,0,0),heel,2.31,DARK,.64)
    axle(b,1.68*s,0,0,2.65,s)
    b.strut(heel,heel+[1.6*s,1.15,-2.39],.72,ARMOR,n=8,brace=True)
    b.ram((1.4*s,.3,-2.74),heel+[1.6*s,1.15,-2.39],.89)
    b.ram((-1.53*s,-.1,-2.1),heel+[-1.25*s,.3,-.9],.74)
    b.tube([(0,1,-2.75),(.38*s,-1.3,-6.8),(.44*s,-5.1,-10),heel],
           [.37,.51,.38,.31],GOLD,8)
    # Patellar cup shields the knee through the entire gait.
    upright(b,[(0,-3.4,.17,.67,.59),(0,-1.76,1.43,1.79,1.36),
               (0,.11,2.28,2.58,1.46),(0,2.6,2.36,2.35,.97),
               (0,3.49,2.69,1.76,.5)],TEAM)
    b.mark(.5,.98,.76,.8,WHITE)
    b.mark(.55,.95,.84,.86,STEEL)
    b.blade((0,.62,3.46),2.99,5.6,1.11,ARMOR,(1.12,0,0))
    b.disc((0,.14,4.02),.74,.5,DARK,'z',12)
    b.disc((0,.14,4.31),.53,.18,GOLD,'z',12,bevel=0)
    # Separated tibia shields leave the rear piston visible in profile.
    upright(b,[(1.67*s,-10.62,-7.1,.84,.45),(1.41*s,-9.71,-6.6,1.98,.92),
               (1.24*s,-7.12,-4.73,2.6,1.89),(1.04*s,-4.41,-1.67,2.71,1.69),
               (.56*s,-2.76,-.67,1.83,.84)],GRAY)
    b.blade((1.6*s,-6.2,-2.86),3.55,11,1.2,WHITE,(2.17,.07*s,-.06*s))
    b.mark(.06,.44,.22,.35,DARK)
    b.mark(.16,.34,.4,.46,TEAM)
    upright(b,[(3*s,-10.1,-7.86,.44,.98),(3.61*s,-7.93,-5.73,.91,1.79),
               (3.96*s,-5.61,-3.39,.82,1.76),(3.14*s,-3.87,-1.98,.4,.92)],NAVY)
    b.mark(.02,.98,.31,.38,WHITE)
    b.mark(.02,.98,.44,.47,GRAY)
    b.strut((2.52*s,-7.4,-5.86),(3.18*s,-5.42,-4.11),.24,GOLD)

    # Twin exposed return rods and rear hydraulic manifold.
    for j in (-1,1):
        b.strut((s+j*1.6,-3.34,-6.48),(1.1*s+j*1.6,-9.61,-10.17),.38,STEEL,n=8,brace=True)
        b.strut((s+j*1.6,-3.34,-6.48),(1.1*s+j*1.6,-5.71,-7.88),.69,ARMOR,n=10)
    b.disc((s,-3.4,-6.5),1.11,5.86,ARMOR,'x',10)
    b.strut((s,-3.47,-6.59),(0,0,-1),1.16,DARK,n=8)
    b.disc((3.98*s,-3.4,-6.5),.7,.4,STEEL,'x',8,bevel=0)
    a.tube([(2.49*s,-1.87,-1.66),(4.2*s,-3.6,-1.97),(4.86*s,-7.41,2.21),
            (3.1*s,-9.27,5.93)],.38,BLACK,8)
    f=b.child('foot'+str(i),heel)
    f.disc((0,0,0),1.86,4.04,DARK,'x',14)
    axle(f,s*1.58,0,0,1.72,s)
    # Rear spur and two articulated-looking splayed front talons.
    f.loft([(0,-2.52,-5.29,.81,.48),(0,-1.98,-4.38,1.62,1.06),
            (0,-1.53,-1.32,2.11,1.52),(0,-1.57,2.1,1.97,1.41)],
           DARK,12,.53)
    for side in (-1,1):
        f.strut((1.1*side,-.09,0),(2.1*side,-1.65,4.54),1.18,ARMOR)
        f.loft([(side*1.2,-1.95,.86,1.2,1.),(side*1.73,-1.72,3,1.48,1.36),
                (side*2.4,-1.97,7,1.36,1.03),(side*2.46,-2.04,9.63,1.32,1.04)],
               BLACK,12,.45)
        f.loft([(side*1.44,-.71,1.33,.94,.59),(side*1.95,-.65,3.7,1.46,.86),
                (side*2.43,-.99,6.41,1.3,.63),(side*2.42,-1.46,9.27,1.24,.48)],
               WHITE,12)
        f.mark(.02,.48,.54,.61,ARMOR)
        f.mark(.1,.4,.64,.7,TEAM)
        f.disc((side*1.73,-1.39,3.2),1.46,.55,ARMOR,'z',10,bevel=0)
        f.box((side*2.48,-1.74,8.61),(2.73,1.13,1.28),ARMOR,.13,(.27,0,0))
        for j in range(3):
            f.box((side*2.32,-2.78,4.41+j*1.83),(3.08,.69,1.02),DARK,.08)

def spine(root):
    root.strut((-5.85,24.6,-1.8),(5.85,24.6,-1.8),2.77,DARK)
    upright(root,[(0,21.4,.9,2.21,1.01),(0,23.9,-1,4.54,4.07),
                  (0,26,-1.49,4.73,3.51),(0,27,-1.49,3.6,3.)],ARMOR)
    root.blade((0,24,2.3),6.76,8.1,1.9,TEAM,(1.21,0,0))
    for y,r,w,c in [(26.51,4.68,.68,DARK),(27.08,4.42,.34,GOLD),
                    (27.47,4.19,.52,STEEL)]:
        root.disc((0,y,-1.51),r,w,c,n=20,bevel=0)
    t=root.child('turret',(0,27.5,-1.51))
    upright(t,[(0,-.2,0,3.68,3.53),(0,1.36,.3,3.54,3.58),
               (0,5,1.6,5.13,5.17),(0,9,1.4,7.84,6.36),
               (0,12,1,7.54,6.54),(0,14.67,.5,4.36,4.45)],DARK,16)
    for i in range(4):
        t.box((0,1.65+i*1.28,4.24+i*.99),(6.6+i*.59,1.38,1.67),
              ARMOR if i%2==0 else GRAY,.15,(.32,0,0),.91)
    t.loft([(0,8,4,4.62,4.36),(0,8.32,8.48,5.13,4.63),
            (0,8.41,11.41,3.39,3.55),(0,7.74,13.61,2.13,1.82)],NAVY)
    t.mark(.57,.93,.62,.67,GRAY)
    t.box((0,7.91,13.66),(3.6,2.19,.52),DARK,.12)
    for j in range(5):
        t.box(((j-2)*.62,7.93,13.99),(.26,1.68,.31),GRAY,.04,(.11,0,0))
    for s in (-1,1):
        t.ram((2.59*s,.43,-.6),(9.12*s,10.7,1.08),1)
        t.ram((2*s,.65,-2),(5.42*s,11.8,-6.1),.95)
        t.tube([(2*s,0,-2),(4*s,1.28,-5),(5.36*s,6,-6.48),
                (5.52*s,10,-5)],.66,BLACK,9)
        t.strut((4*s,10,0),(13*s,10,-.61),3.11,DARK)
        # Splayed chest plates with lower cutouts around the waist actuators.
        t.loft([(6.47*s,10.7,-3,2.62,3),(6.17*s,10.44,4.01,3.16,4.19),
                (5.17*s,9.54,9.27,2.66,3.74),(3.31*s,8.95,13.08,1.09,1.56)],GRAY)
        t.mark(.08,.42,.48,.57,TEAM)
        t.mark(.07,.43,.61,.63,DARK)
        t.mark(.03,.47,.77,.81,ARMOR)
        t.blade((6.48*s,9.49,8.96),4.81,9.86,1.46,TEAM,(.16,-s*.41,-s*.82),nose=.58)
        t.mark(.05,.45,.27,.316,DARK)
        t.mark(.08,.42,.34,.38,WHITE)
        t.mark(.19,.31,.49,.79,ARMOR)
        for i in range(3):
            t.box((s*(5.88+i*.49),7.91+i*.04,10.64-i*1.12),
                  (1.01,1.73,.52),DARK,.13,(.18,-.44*s,-s*.58))
        # Rear heat exchangers and exposed service pipes.
        upright(t,[(4.66*s,4.27,-7.02,1.89,1.62),(4.92*s,8.12,-7.6,3.46,3.74),
                   (4.69*s,13.77,-6.72,3.27,4.19),(4.61*s,17.13,-6.1,2.88,3.12)],ARMOR)
        t.mark(.01,.49,.35,.39,TEAM)
        t.mark(.03,.47,.72,.79,GRAY)
        t.vents(4.68*s,17.22,-6.21,3.66,4.41,5)
        for z,r,mat in [(-10.4,2.67,DARK),(-10.74,2.34,GRAY),(-11.06,2.07,BLACK),
                        (-11.33,1.61,RED),(-11.46,1.29,ARMOR)]:
            t.disc((4.68*s,10,z),r,.48,mat,'z',16,bevel=0)
        for j in (-1,0,1):
            t.strut((s*4.7+j*.83,8.21,-11.72),(s*4.7+j*.83,11.76,-11.72),.23,DARK,n=6)
        t.tube([(s*2.41,4.83,-4.81),(s*1.1,7.61,-9.44),(s*1.3,12,-10.3),
                (s*4.22,14.36,-8.7)],.42,STEEL,8)
    return t


def cab(t):
    # The cab sits behind the sloped glacis, with a continuous inset glass slit.
    t.loft([(0,14.8,-6.41,2.71,2.19),(0,15.63,-1.81,4.31,3.03),
            (0,14.53,5.83,4.12,3.39),(0,13.08,10.19,2.88,2.41),
            (0,12.07,12.32,1.85,1.37)],BLACK)
    t.loft([(0,15.13,4.01,3.96,1.86),(0,14.73,8.61,3.82,1.6),
            (0,13.89,11.64,2.71,1.18),(0,13.61,12.33,2.11,.76)],GLOW)
    t.loft([(0,17.61,-4.31,2.44,1.29),(0,18.21,1.83,3.86,1.28),
            (0,17.53,6.78,4.13,1.07),(0,14.96,12.96,2.74,.51)],ARMOR)
    t.mark(.01,.49,.29,.33,GRAY)
    t.mark(.04,.46,.684,.717,DARK)
    t.mark(.15,.35,.34,.57,NAVY)
    t.vents(0,19.57,1.16,3.71,3.42,4)
    t.loft([(0,10.52,9.11,3.6,1.41),(0,11.11,12.91,3.22,1.68),
            (0,10.17,16.44,1.76,1.16)],WHITE)
    t.mark(.04,.46,.44,.54,ARMOR)
    t.mark(.17,.33,.58,.703,TEAM)
    for s in (-1,1):
        t.strut((s*2.73,12,12.68),(s*3.09,15.12,11.19),.46,DARK,n=6)
        t.strut((s*.97,12.77,12.38),(s*1.42,14.96,12.42),.14,ARMOR,n=6)
        t.loft([(4.8*s,14.97,-1.6,1.25,1.39),(4.92*s,15.46,3.21,1.54,2.82),
                (4.46*s,14.19,9.87,1.37,1.72),(3.12*s,12.58,13.47,.68,.83)],GRAY)
        t.mark(.03,.47,.36,.41,DARK)
        t.mark(.1,.4,.47,.78,TEAM)
    t.box((0,10.18,16.42),(2.89,1.72,.4),DARK,.13)
    for j in range(4):
        t.box((0,9.64+.34*j,16.66),(2.41,.18,.23),GRAY,.08,(.42,0,0))
    t.box((1.76,11.26,14.08),(1.76,.97,3.37),ARMOR,.14,(.17,0,0))
    for x,c in ((1.34,GLOW),(2.07,RED)):
        t.disc((x,11.08,15.77),.38,.55,DARK,'z',8)
        t.disc((x,11.08,16.1),.24,.19,c,'z',10,bevel=0)


def mantle(t,s):
    # Raised load-bearing rail. The outer skirt leaves the bearing exposed.
    axle(t,s*14.03,10,-.47,3.52,s)
    t.loft([(12.39*s,12.39,-9.77,3.31,2.74),(12.26*s,12.97,-2.21,4.77,4.09),
            (12.71*s,12.01,4.76,4.14,3.42),(11.19*s,11.21,8.52,2.77,2.07)],DARK)
    t.loft([(13.79*s,16.44,-10.46,3.29,1.59),(13.74*s,16.59,-3.87,5.32,3.36),
            (13.17*s,15.39,3.25,5.11,2.76),(12.55*s,13.72,7.61,4.26,1.79),
            (11.98*s,12.59,9.12,3.39,1.04)],TEAM if s<0 else WHITE)
    t.mark(.01,.49,.31,.33,ARMOR)
    t.mark(.02,.48,.52,.583,NAVY)
    t.mark(.04,.46,.593,.63,GOLD)
    t.mark(.03,.47,.75,.78,DARK)
    t.box((s*14.2,19.45,-3.96),(4.76,.81,5.42),ARMOR,.13)
    t.vents(s*14.2,19.96,-3.96,4.26,4.7,6)
    t.box((s*12.02,12.52,9.08),(5.26,1.21,.44),ARMOR,.13)
    for j in range(3):
        t.box((s*(10.95+j*1.06),12.58,9.39),(.64,.67,.31),GRAY,.05,(0,0,.22*s))
    t.blade((s*13.03,16.19,6.04),5.93,6.53,.58,ARMOR,(.53,-.06*s,0),nose=.59)
    t.mark(.11,.39,.21,.6,NAVY)
    t.mark(.19,.31,.36,.49,WHITE,.14)
    for j in (-1,1):
        t.strut((s*(12.67+j*2.14),14.29,8.24),(s*(13.12+j*2.39),17.18,3.18),.19,STEEL,n=6)
    # Pylon with swept-back spine and descending skirt armor.
    upright(t,[(10.27*s,13.62,-2.2,1.76,4.46),(10.44*s,17.74,-2.84,1.93,5.43),
               (10.32*s,20.94,-5.23,1.78,3.69),(10.19*s,22.64,-7.37,1.54,2.18)],NAVY)
    t.mark(.52,.98,.45,.61,GRAY)
    t.mark(.08,.42,.72,.76,GOLD)
    t.vents(s*10.13,22.72,-7.37,2,2.74,3)
    upright(t,[(18.42*s,7.11,1.71,.64,2.93),(18.84*s,10.97,.48,1.81,5.78),
               (18.71*s,14.74,-.04,2.35,7.42),(17.35*s,17.62,-1.32,1.92,5.89),
               (16.81*s,18.41,-3.46,1.42,3.16)],TEAM)
    t.mark(.03,.97,.37,.4,ARMOR)
    t.mark(.03,.97,.414,.47,GRAY)
    t.mark(.03,.97,.59,.61,DARK)
    t.mark(.04,.96,.71,.77,NAVY)
    t.box((s*20.81,13.27,-1.36),(.61,3.08,7.46),DARK,.14,(.18,0,0))
    for i in range(5):
        t.box((s*21.19,13.66-i*.207,-3.74+i*1.22),(.47,2.26,.39),GRAY,.08,(.39,0,0))
    for j in (-1,0,1):
        t.disc(((11.49+j*1.57)*s,11.45,8.71),.74,.78,ARMOR,'z',8)
        t.disc(((11.49+j*1.57)*s,11.45,9.18),.5,.32,BLACK,'z',10,bevel=0)
    t.tube([(s*16.02,12,-6.12),(s*16.19,9.72,-9),(s*10.07,8.47,-8.31),
            (s*7.1,9.17,-7.21)],.56,BLACK)
    if s<0:
        for i in range(2):
            t.strut((-14.23-i*1.29,16,-7.32),(-14.69-i*1.29,24.39-i*2.42,-8.34),
                    .23,ARMOR,.48,8,brace=True)
    else:
        t.box((13.89,18.63,2.04),(3.51,2.11,4.13),ARMOR,.24,(.14,0,0))
        for x,r,c in [(13.17,.58,RED),(14.54,.38,GLOW)]:
            t.disc((x,18.36,4.07),r+.22,.74,DARK,'z',12)
            t.disc((x,18.36,4.49),r,.18,c,'z',12,bevel=0)


def arm(p,s):
    # Shoulder brace and over-centre elbow.
    p.strut((12*s,7,1),(15*s,-.4,-3.71),2.17,ARMOR)
    p.ram((13.45*s,6.82,3.44),(15.81*s,-.41,-.13),1.14)
    p.tube([(10.97*s,7.12,-1),(12.52*s,4.3,-5.69),
            (13.89*s,-.28,-6.14),(15*s,-2,-2)],.81,DARK)
    axle(p,16.61*s,-.62,-3.11,2.53,s)
    upright(p,[(17.3*s,1,-1,.37,1.31),(17.01*s,2.75,-.24,1.18,2.01),
               (15.93*s,4.64,.96,1.37,2.47),(14.91*s,6.28,1.27,.84,1.81)],WHITE)
    p.mark(.03,.97,.15,.32,ARMOR)
    p.mark(.03,.97,.59,.66,GOLD)
    p.loft([(14.57*s,-1.04,-5.61,1.79,2.03),(14.98*s,-1.27,-2.1,3.11,3.19),
            (14.31*s,-1.57,3.06,3.31,3.68),(14*s,-1.71,6.42,2.06,2.33)],
           BLACK,16)
    p.loft([(15.65*s,.76,-3.64,1.28,.83),(15.81*s,.43,.86,3.12,2.08),
            (14.91*s,.24,4.24,3.43,1.7),(14.28*s,-.56,8.84,1.94,.78)],
           TEAM,16,.63)
    p.mark(.02,.48,.73,.78,DARK)
    p.mark(.02,.48,.8,.86,WHITE)
    p.blade((17.26*s,-1.67,3.33),5.87,13.8,2.22,WHITE,
            (.08,-.18*s,-1.42*s),nose=.28,arch=.13)
    p.mark(.05,.45,.21,.35,NAVY)
    p.mark(.05,.45,.7,.73,DARK)
    p.blade((18.21*s,-1.71,2.16),2.76,10.5,1.59,ARMOR,
            (.08,-.14*s,-1.42*s),nose=.19,arch=.21)
    p.tube([(19*s,-1.46,.13),(18.82*s,-1.73,2.21),(18.34*s,-2,4.29)],
           [.18,.43,.14],GLOW,8)
    for j in range(5):
        p.strut(((13.54-.11*j)*s,2.58-.24*j,.48+j*1.12),
                ((16.68-.22*j)*s,2.61-.23*j,1.12+j*1.12),
                .33,GRAY,1.1,8)
    # Coil between paired blade-shaped focus vanes.
    x,y=14*s,-1.66
    for z,r,d,c in [(6.77,2.6,2.69,GRAY),(7.67,2.79,.58,ARMOR),
                    (8.24,2.56,.53,GOLD),(10.39,2.18,4.66,BLACK),
                    (11.8,1.24,5.72,GLOW),(14.37,.73,.99,LIGHT)]:
        p.disc((x,y,z),r,d,c,'z',16,bevel=0)
    for j in range(4):
        p.disc((x,y,9.12+.93*j),2.35-j*.07,.32,STEEL,'z',16,bevel=0)
    for i in range(4):
        p.box((x+s*2.47,y-.08,8.03+i*1.36),(.98,3.51,.73),ARMOR,.14,(.13,0,0))
        p.disc((x+s*3.01,y+.57,8.03+i*1.36),.24,.26,STEEL,'x',6,bevel=0)
    for h in (-1,1):
        p.loft([(x,y+2.37*h,7.44,1.54,1.06),(x,y+2.91*h,10.4,2.34,1.28),
                (x,y+2.63*h,15.52,2.09,1.04),(x,y+1.62*h,20.16,1.39,.71),
                (x,y+1.34*h,21.22,1.24,.6)],ARMOR,12,.54)
        p.loft([(x,y+3.71*h,9.71,1.37,.39),(x,y+3.64*h,13.29,1.76,.7),
                (x,y+2.78*h,17.36,1.39,.6),(x,y+1.77*h,21,1,.37)],
               GRAY,12,.58)
        p.mark(.01,.99,.47,.49,ARMOR)
        p.mark(.01,.99,.51,.6,TEAM)
        p.mark(.01,.99,.65,.67,GOLD)
        p.tube([(x+s*1.82,y+h*2.27,11.3),(x+s*1.89,y+h*1.92,15),
                (x+s*1.14,y+h*1.01,20.4)], [.14,.39,.18],GLOW,8)
    p.child('muzzle' if s==1 else 'muzzle2',(x,y,21.26))


def strider():
    root=Forging()
    t=spine(root)
    cab(t)
    p=t.child('pitch',(0,3,0))
    for i,s in enumerate((-1,1),1):
        leg(root,i,s)
        mantle(t,s)
        arm(p.swivel(s,(14*s,-1.66,0)),s)
    return root


if __name__=='__main__':
    strider().save('strider')
