"""Strider, forward-raked line walker. Generate from repository root with python tools/strider.py."""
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
    a=root.child('thigh'+str(i),(6.44*s,24.6,-1.8))
    knee=np.array([2.69*s,-10.7,7.1])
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
    heel=np.array([2.23*s,-10.8,-9.18])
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
    upright(b,[(2.23*s,-10.62,-7.1,.64,.45),(1.91*s,-9.71,-6.6,1.29,.92),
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
    # Narrow central bearing. Pistons tie the upper fork back to a reinforced
    # waist, leaving open daylight between the flanks and the torso.
    root.strut((-6.73,24.6,-1.8),(6.73,24.6,-1.8),2.77,DARK)
    upright(root,[(0,21.4,.9,2.21,1.01),(0,23.9,-1,4.54,4.07),
                  (0,26,-1.49,4.73,3.51),(0,27,-1.49,3.6,3.)],ARMOR)
    for y,r,w,c in [(26.51,4.68,.68,DARK),(27.08,4.42,.34,GOLD),
                    (27.47,4.19,.52,STEEL)]:
        root.disc((0,y,-1.51),r,w,c,n=20,bevel=0)
    t=root.child('turret',(0,27.5,-1.51))
    upright(t,[(0,-.2,0,3.68,3.53),(0,1.36,.3,3.54,3.58),
               (0,5,1.6,5.13,5.17),(0,9,1.4,7.36,6.36),
               (0,12,1,7.22,6.54),(0,13.7,.5,4.36,4.45)],DARK)
    for s in (-1,1):
        t.ram((2.59*s,.43,-.6),(10.12*s,10.7,1.08),1)
        t.ram((2*s,.65,-2),(6.42*s,11.8,-6.1),.95)
        t.tube([(2*s,0,-2),(4*s,1.28,-5),(5.36*s,6,-6.48),
                (5.52*s,10,-5)],.66,BLACK,9)
        t.strut((4*s,9,0),(14.74*s,9,-.61),3.03,DARK)
        # Twin aft radiator packs sit below the raised sensor boom.
        t.loft([(4.12*s,9.58,-15.57,2.98,2.71),(4.38*s,9.82,-12.74,3.62,4.19),
                (4.33*s,9,-4.8,4.09,4.87),(4.13*s,7.17,.31,2.9,2.99)],ARMOR)
        t.mark(.03,.47,.36,.43,TEAM)
        t.mark(.03,.47,.55,.59,DARK)
        for z,r,mat in [(-15.54,2.67,DARK),(-15.86,2.34,GRAY),(-16.21,2.07,BLACK),
                        (-16.39,1.61,GOLD),(-16.52,1.29,ARMOR)]:
            t.disc((4.22*s,9.46,z),r,.48,mat,'z',16,bevel=0)
        for j in (-1,0,1):
            t.strut((s*4.24+j*.83,7.66,-16.88),(s*4.24+j*.83,11.26,-16.88),.23,DARK,n=6)
        t.tube([(s*1.95,4.11,-4.81),(s*1.22,5.23,-10.68),(s*1.16,7,-12.41),
                (s*4.22,10.41,-13.86)],.46,STEEL,8)
    return t


def prow(t):
    # Long downturned inspection wedge suspended over the knee line.
    t.loft([(0,12.08,-9.16,4.38,2.44),(0,10.17,2.46,7.25,5.27),
            (0,8.76,10.39,6.16,4.54),(0,6.71,17.42,3.62,2.93),
            (0,4.91,22.67,1.79,1.28)],BLACK)
    t.loft([(0,13.08,-10.91,3.62,1.29),(0,14.47,-3.86,5.47,2.68),
            (0,13.21,7.11,5.05,1.81),(0,9.22,16.21,3.32,1.54),
            (0,6.63,22.46,1.92,.67)],WHITE)
    t.mark(.04,.46,.236,.259,DARK)
    t.mark(.04,.46,.532,.55,ARMOR)
    t.mark(.04,.46,.78,.81,GRAY)
    t.mark(.18,.32,.56,.77,ARMOR)
    t.mark(.17,.33,.28,.515,DARK)
    for j in range(6):
        t.mark(.192,.308,.311+j*.029,.324+j*.029,STEEL,.136)
    for s in (-1,1):
        t.loft([(4.86*s,12.16,-5.3,1.53,1.11),(6.51*s,10.66,1.9,1.96,3.68),
                (6.01*s,9.78,8.56,2.11,3.44),(3.64*s,8.15,15.91,1.45,2.29),
                (1.93*s,5.82,21.74,.71,1.11)],WHITE)
        t.mark(.02,.98,.27,.46,TEAM)
        t.mark(.02,.98,.47,.49,DARK)
        t.mark(.02,.98,.71,.734,ARMOR)
        t.strut((5.62*s,6.06,8.56),(3.17*s,5.39,15.86),.49,STEEL,n=9)
        axle(t,6.81*s,6.71,8.03,1.47,s)
        for j in (-1,0,1):
            t.strut(((7.74-j*.32)*s,8.76-.32*j,9.97+j*1.11),
                    ((7.36-j*.32)*s,10.63-.3*j,10.82+j*1.11),.19,DARK,n=7)
    t.box((0,5.13,22.76),(3.54,2.68,1.07),ARMOR,.13,(.16,0,0))
    t.box((0,5.21,23.31),(3.09,1.58,.52),BLACK,.19)
    for x,r,c in ((-.74,.41,GOLD),(.14,.24,RED),(.94,.29,GLOW)):
        t.disc((x,5.19,23.59),r,.43,c,'z',10,bevel=0)
    # A narrow, offset observation boom gives the hull a recognizable rear
    # overhang without concealing the split radiator in the top view.
    t.box((.63,16.95,-4.61),(6.17,3.56,6.11),ARMOR,.16)
    t.disc((.84,18.78,-4.94),2.72,1.14,DARK,n=16)
    t.loft([(.84,20.28,-23.21,1.54,.95),(.84,20.06,-17.61,2.23,1.36),
            (.84,19.62,-7.41,1.86,1.48),(.84,17.63,-2.86,2.43,1.56),
            (.84,16.11,1.44,1.67,.85)],GRAY)
    t.mark(.01,.99,.33,.38,BLACK)
    t.mark(.01,.99,.42,.46,TEAM)
    t.box((.84,20.32,-22.87),(6.01,4.33,4.78),ARMOR,.17)
    t.box((.84,20.42,-25.14),(5.02,3.11,.75),BLACK,.12)
    for x in (-.43,2.11):
        t.disc((x,20.41,-25.57),.89,.68,GOLD,'z',12)
        t.disc((x,20.41,-25.81),.69,.33,GLOW,'z',12)
    t.tube([(-1.27,18.31,-6.21),(-1.53,17.56,-14.26),
            (-1.01,18.36,-20.86)],.31,BLACK)
    for j in (-1,1):
        t.strut((.84+j*1.86,19.47,-5),(.84+j*1.86,25.54+j,-6.96),.142,STEEL,.55,n=7,brace=True)


def mantle(t,s):
    # Separated armored knuckles, chamfered to reveal the turning bearings.
    # Their leading edges are kept aft of the tapered glass-and-armor prow.
    axle(t,14.03*s,9,-.47,3.22,s)
    t.loft([(12.66*s,10.55,-8.76,2.86,2.19),(12.32*s,10.14,-4,4.21,4.01),
            (12.36*s,9.16,3.96,3.96,3.73),(11.71*s,8.96,6.58,2.89,2.96)],DARK)
    t.loft([(12.89*s,13.63,-10.91,2.16,1.07),(12.7*s,13.27,-6.97,4.49,2.51),
            (12.38*s,12.31,.39,4.78,3.19),(11.64*s,11.08,6.17,3.61,2.45),
            (11.46*s,10.97,7.19,3.18,1.83)],WHITE)
    t.mark(.01,.49,.392,.415,ARMOR)
    t.mark(.01,.49,.52,.699,TEAM)
    t.mark(.02,.48,.728,.76,ARMOR)
    t.vents(12.72*s,15.84,-5.7,4.86,5.87,6)
    t.grille(11.47*s,9.71,7.43,5.56,4.85,7)
    for j in (-1,1):
        t.disc(((11.47+j*2.46)*s,12.41,7.53),.24,.51,GOLD,'z',8,bevel=0)
    t.tube([(16.19*s,10,-4.12),(16.38*s,7,-8.43),(11.45*s,6.87,-9.91),
            (7.1*s,8.17,-7.21)],.51,BLACK)
    if s<0:
        t.box((-11.14,15.62,.86),(4.77,2.16,3.47),ARMOR,.13)
        t.box((-11.14,15.6,2.62),(4.1,1.46,.54),BLACK,.12)
        t.box((-11.14,15.63,2.92),(2.84,.61,.42),GLOW,.09)


def arm(p,s):
    p.strut((12*s,6,1),(15*s,-.4,-3.71),2.17,ARMOR)
    p.ram((13.45*s,5.82,3.44),(15.81*s,-.41,-.13),1.14)
    p.tube([(10.97*s,6.12,-1),(12.52*s,4.3,-5.69),
            (13.89*s,-.28,-6.14),(15*s,-2,-2)],.81,DARK)
    axle(p,16.61*s,-.62,-3.11,2.53,s)
    x,y=14*s,-1.66
    p.loft([(15.01*s,-.84,-7.44,2.11,1.39),(15*s,-1.37,-3,3.43,3.77),
            (14.17*s,-1.47,3.16,3.38,3.42),(x,y,9.46,2.15,2.36)],DARK)
    p.loft([(16*s,1.86,-6,1.41,.82),(16.31*s,1.03,-2.6,2.78,1.56),
            (15.63*s,.69,4.01,3.21,2.03),(14.74*s,-.61,10.84,2.61,1.53),
            (14.67*s,-1.07,13.71,1.92,1.14)],WHITE)
    p.mark(.02,.48,.28,.32,ARMOR)
    p.mark(.02,.48,.57,.79,TEAM)
    p.mark(.03,.47,.83,.85,GRAY)
    p.loft([(17.52*s,-1.67,-1.11,.72,2.31),(18.05*s,-1.72,2.41,1.38,3.08),
            (17.56*s,-1.81,7.7,1.32,2.79),(16.43*s,-1.36,13.71,.71,1.22)],TEAM)
    p.mark(.01,.99,.42,.47,NAVY)
    p.mark(.01,.99,.48,.51,WHITE)
    for j in (-1,1):
        p.strut((x+1.09*j,y-2.96,3),(x+.91*j,y-2.18,16.4),.48,STEEL,n=9)
    for z,r,d,c in [(9.4,2.6,3.76,ARMOR),(11,2.36,.81,GRAY),(14.8,1.75,8.8,BLACK),
                    (17.46,2.04,3.41,ARMOR),(19.75,1.83,2.51,GRAY),
                    (20.94,1.48,.34,BLACK),(21.09,.89,.19,GLOW)]:
        p.disc((x,y,z),r,d,c,'z',18,bevel=.08)
    for j in range(3):
        p.disc((x,y,12.82+j*1.28),1.93,.46,STEEL,'z',14,bevel=0)
    p.child('muzzle' if s==1 else 'muzzle2',(x,y,21.26))


def strider():
    root=Forging()
    t=spine(root)
    prow(t)
    p=t.child('pitch',(0,3,0))
    for i,s in enumerate((-1,1),1):
        leg(root,i,s)
        mantle(t,s)
        arm(p.swivel(s,(14*s,-1.66,0)),s)
    return root


if __name__=='__main__':
    strider().save('strider')
