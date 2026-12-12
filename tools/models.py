"""Build the S3Os, level-of-detail meshes and packed PBR atlases from project root.

Use Python 3.12 with a C++ compiler for the meshoptimizer extension.
CC=gcc CXX=g++ python -m pip install numpy Pillow meshoptimizer==0.2.30a0
python tools/models.py
"""
from math import cos, sin, pi, tau
import random
import struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path('games/CalderaCommand.sdd')
# Strip atlas for S3O. Each row here defines sRGB, team tint, emission, metal, roughness.
PALETTE = [
    (170,165,146,0,0,8,137),    # sand enamel
    (121,125,123,0,0,18,149),   # weathered field gray
    (83,88,92,0,0,177,121),     # graphite alloy
    (39,45,49,0,0,196,143),     # blackened steel
    (16,20,24,0,0,0,215),       # rubber
    (189,188,181,0,0,248,78),   # brushed metal
    (73,87,93,162,0,9,123),     # team enamel
    (21,46,56,0,81,22,51),      # smoked optical glass
    (221,143,36,0,4,13,125),    # safety
    (220,63,19,0,173,35,88),    # flare
    (235,232,201,0,211,0,51),   # white light
    (71,77,79,39,0,111,134),    # navy
    (40,63,59,0,0,0,250),       # spruce
    (68,93,74,0,0,0,233),
    (112,106,89,0,0,0,208),     # bark
    (84,88,97,0,0,14,198),      # basalt
]
WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY, LEAF, TIP, BARK, ROCK = range(16)


def field_finish():
    """Tileable masks in model space, shared across panels of different sizes."""
    from scipy.ndimage import gaussian_filter
    rng=np.random.default_rng(402)
    size=512

    def octave(sigma):
        layer=gaussian_filter(rng.standard_normal((size,size)),sigma,mode='wrap')
        return (layer-layer.mean())/layer.std()

    # Linear interpolation over triangles gives hard, angled paint boundaries.
    # All three channels wrap so moving panels can use arbitrary offsets.
    def splinter(freq):
        y,x=np.indices((size,size))*(freq/size)
        values=rng.standard_normal((freq,freq))
        b,a=np.int32(y),np.int32(x)
        v=values[b,a]
        u=values[b,(a+1)%freq]
        w=values[(b+1)%freq,a]
        t=values[(b+1)%freq,(a+1)%freq]
        return v+(u-v)*(x-a)+(w-v)*(y-b)+(v+t-w-u)*np.maximum(0,x-a+y-b-1)

    pattern=splinter(5)+.45*splinter(11)
    mask=np.clip((pattern-.23)*30+.5,0,1)
    oxide=octave(18)*.54+octave(5)*.38+octave(1.5)*.22
    grain=octave(.42)*.75+octave(1.7)*.63+octave(4)*.34
    # Scrapes run across panel boundaries at a consistent scale. Keep the
    # original three masks and pack the exposed primer into the spare channel.
    abrasion=Image.new('L',(size,size))
    draw=ImageDraw.Draw(abrasion)
    for start in rng.uniform(0,size,(84,2)):
        theta=rng.choice((0,pi/2))+rng.normal(0,.31)
        direction=np.array([cos(theta),sin(theta)])
        tangent=np.array([-direction[1],direction[0]])
        length=rng.uniform(10,66)
        for _ in range(rng.integers(1,5)):
            a=start+tangent*rng.normal(0,2.3)+direction*rng.normal(0,5)
            b=a+direction*length*rng.uniform(.24,1)+tangent*rng.normal(0,.64)
            opacity=int(rng.integers(100,256))
            for x in (-size,0,size):
                for y in (-size,0,size):
                    draw.line((*(a+[x,y]),*(b+[x,y])),opacity)
    # Break up the stroke along its length, with a few deeper chips.
    cuts=np.asarray(abrasion)/255 * np.clip(.72+.30*grain+.26*oxide,0,1)
    chips=np.clip((octave(2.7)+.6*grain-2.72)*2.1,0,1)
    data=np.stack([mask,.5+oxide*.29,.5+grain*.18,np.maximum(cuts,chips)],axis=2)
    Image.fromarray(np.uint8(np.clip(data*255,0,255))).save(ROOT/'unittextures/field.png')


def atlas():
    field_finish()
    rng = np.random.default_rng(15)
    # Each panel has a chamfered border, a darkened join and chipped enamel.
    size=256
    base = np.repeat(np.array(PALETTE, dtype='f'), size, axis=0)
    data = np.tile(base[None,:,:], (size,1,1))
    def noise(k):
        im=Image.fromarray(rng.normal(0,1,(k,k*16)).astype('f'))
        return np.asarray(im.resize((size*16,size),Image.Resampling.BICUBIC))
    grain=noise(256)
    fleck=noise(72)
    grime=noise(11)
    uv=(np.arange(size)-size*.5)/(size*.3)
    edge=np.tile(np.maximum(abs(uv[:,None]),abs(uv[None,:])),(1,16))
    # Separate abrasion at exposed lips from dirt collected in the join.
    edge=np.clip((edge-.78)*4.8,0,1)
    rim=np.exp(-((edge-.75)/.15)**2)
    joint=np.clip((edge-.85)*7,0,1)
    scratch=Image.new('L',(size*16,size))
    draw=ImageDraw.Draw(scratch)
    for x,y in rng.uniform(0,1,(560,2)):
        dx,dy=rng.standard_normal(2)*11
        x*=16*size
        y*=size
        for _ in range(rng.integers(1,4)):
            length=rng.uniform(.3,1.)
            draw.line((x,y,x+dx*length,y+dy*length),int(rng.integers(45,205)))
            x+=rng.normal()
            y+=rng.normal()
    wear=grain*.46+fleck*.67+grime*.45+2.44*edge+rim*.41
    wear=np.clip((wear-2.68)*2.4,0,1)+np.asarray(scratch)/255
    weather=grain*2+fleck*2+grime*3-17*edge**2-26*joint+12*rim
    # Parallel polish lines on the steel follow each part's local UVs.
    brush=rng.standard_normal((size,1)).astype('f')
    for i in (WHITE,GRAY,ARMOR,DARK,STEEL,TEAM,GOLD,NAVY):
        region=np.s_[:,i*size:(i+1)*size]
        mat=data[region]
        mat[:,:,:3]+=weather[region][:,:,None]
        grit=np.clip(wear[region],0,1)*(1-joint[region]*.65)
        if i==STEEL:
            mat[:,:,:3]+=brush[:,:,None]*6
            mat[:,:,6]+=brush*14
        else:
            mat[:,:,:3]+=(156-mat[:,:,:3])*grit[:,:,None]
            mat[:,:,3]*=(1-grit*.9)*(1-.47*edge[region])
            mat[:,:,5]+=(238-mat[:,:,5])*grit
        mat[:,:,6]+=(grain[region]*4+fleck[region]*8+grime[region]*7+
                     joint[region]*38-rim[region]*28-grit*37)
    data = np.uint8(np.clip(data,0,255))
    Image.fromarray(data[:,:,:4]).save(ROOT/'unittextures/hull.png')
    Image.fromarray(data[:,:,4:]).convert('RGBA').save(ROOT/'unittextures/finish.png')


def rotation(ax=0, ay=0, az=0):
    x,y,z = ax,ay,az
    return (np.array(((cos(z),-sin(z),0),(sin(z),cos(z),0),(0,0,1))) @
            np.array(((cos(y),0,sin(y)),(0,1,0),(-sin(y),0,cos(y)))) @
            np.array(((1,0,0),(0,cos(x),-sin(x)),(0,sin(x),cos(x)))))


class Piece:
    def __init__(self, name='root', offset=(0,0,0)):
        self.name, self.offset = name, offset
        self.verts, self.tris, self.children = [], [], []
        self.lod_anchors = []
        self.origin, self.axes = np.zeros(3), rotation()

    def child(self, name, pos):
        p = type(self)(name, self.axes @ pos + self.origin)
        self.children.append(p)
        return p

    def swivel(self, side, offset):
        """Give a bind-pose assembly its own pivot without shifting the mesh."""
        joint = self.child('port' if side < 0 else 'starboard', offset)
        joint.origin = -joint.offset
        return joint

    def face(self, pts, color):
        a, b = pts[1]-pts[0], pts[2]-pts[0]
        n = np.cross(a,b)
        n /= np.linalg.norm(n)
        # Planar UV per surface, inset to protect the mipmap borders.
        u = a / np.linalg.norm(a)
        uv = pts @ np.column_stack([u, np.cross(n,u)])
        uv -= uv.min(axis=0)
        uv = uv / np.maximum(uv.max(axis=0), 1e-6) * .6 + .2
        uv[:,0] = (color + uv[:,0])/16
        start = len(self.verts)
        self.verts.extend(np.column_stack((pts,np.tile(n,(len(pts),1)),uv)))
        self.tris.extend((start,start+i-1,start+i) for i in range(2,len(pts)))

    def hull(self, center, layers, mat, rot=(0,0,0), caps=True):
        # Clockwise rings viewed from above, ranked from bottom to top.
        rings = np.asarray(layers) @ (self.axes @ rotation(*rot)).T + self.axes @ center + self.origin
        if caps:
            self.face(rings[0],mat)
            self.face(rings[-1,::-1],mat)
        for low, high in zip(rings,rings[1:]):
            for i in range(len(low)):
                self.face(np.array([low[i-1],high[i-1],high[i],low[i]]),mat)

    def box(self, p, size, mat, bevel=.13, rot=(0,0,0), slope=1, lean=0):
        w,h,d = np.array(size)/2
        c = min(w,d)*min(.85,bevel*2.1)
        r = min(w,d,h)*bevel
        layers=[]
        for y,edge in [(-h,r),(-h+r,0),(h-r,0),(h,r)] if r else [(-h,0),(h,0)]:
            s = (y/h+1)/2
            a,b = w*(1+s*(slope-1))-edge,d-edge
            k = min(a*.85,b*.85,c)
            outline = [(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k),
                       (-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k)] if c else [(a,b),(-a,b),(-a,-b),(a,-b)]
            layers.append([(x,y,z+lean*s) for x,z in outline])
        self.hull(p,layers,mat,rot)

    def disc(self, p, r, h, mat, axis='y', n=20, taper=1, bevel=.11):
        orient = {'x':(0,0,-pi/2), 'y':(0,0,0), 'z':(pi/2,0,0)}[axis]
        rim = min(r,h*.45)*bevel
        heights=[(-h/2,r-rim),(-h/2+rim,r),(h/2-rim,r*taper),(h/2,r*taper-rim)] if rim else [(-h/2,r),(h/2,r*taper)]
        self.hull(p,[[(rad*cos(i*tau/n),y,rad*sin(i*tau/n)) for i in range(n)] for y,rad in heights],mat,orient)

    def ring(self,p,r,width,h,mat,n=48,brace=False):
        e = min(width,h)*.18
        layers=[]
        for a,b in [(r,-h/2+e),(r,h/2-e),(r-e,h/2),(r-width,h/2),
                    (r-width,-h/2),(r-e,-h/2),(r,-h/2+e)]:
            layers.append([(a*cos(tau*i/n),b,a*sin(tau*i/n)) for i in range(n)])
        start = len(self.verts)
        self.hull(p,layers,mat,caps=False)
        if brace:
            # Retain the first, second and fourth cross section corners every
            # third segment so reduced versions stay connected between pylons.
            for j in range(0,n,3):
                self.lod_anchors.extend((start+4*j+3, start+4*j+2, start+4*(2*n+j)+2))

    def vents(self,x,y,z,width,length,count):
        self.box((x,y,z),(width,.35,length),BLACK,0)
        for i in range(count):
            self.box((x,y+.24,z+length*((i+.5)/count-.5)),(.89*width,.25,.47*length/count),GRAY,0,(.23,0,0))

    def pivot(self,x,y,z,r,s):
        for dt,rad,h,c in [(0,1,r*.55,DARK),(.3,.87,r*.24,STEEL),(.46,.7,r*.2,ARMOR),
                           (.6,.41,r*.18,TEAM),(.72,.15,r*.16,GLOW)]:
            self.disc((x+s*r*dt,y,z),r*rad,h,c,'x',14)
        for i in range(6):
            a=i*tau/6
            self.disc((x+s*r*.58,y+r*.55*sin(a),z+r*.55*cos(a)),.075*r,.1*r,STEEL,'x',6,bevel=0)

    def grille(self,x,y,z,w,h,bars,light=False):
        self.box((x,y,z),(w,h,.62),ARMOR,.17)
        self.box((x,y,z+.36),(.89*w,.86*h,.35),BLACK,.18)
        if light:
            self.box((x,y,z+.56),(.81*w,.53*h,.22),GLOW,.08)
        for i in range(bars):
            self.box((x+w*.77*((i+.5)/bars-.5),y,z+.69),
                     (w*.35/bars,h*.79,.44),GRAY,0,rot=(0,0,-.19))
        for side in (-1,1):
            self.disc((x+side*w*.46,y,z+.36),h*.09,.15,STEEL,'z',6,bevel=0)

    def hatch(self,x,y,z,w,h,mat=TEAM):
        self.box((x,y,z),(w,.32,h),ARMOR,.2)
        self.box((x,y+.18,z),(w*.88,.21,h*.88),mat,.22)
        for a in (-1,1):
            for b in (-1,1):
                self.disc((x+a*w*.38,y+.28,z+b*h*.38),min(w,h)*.045,.08,STEEL,n=8,bevel=0)
        self.box((x,y+.34,z),(.39*w,.1,.09*h),WHITE,0)
        self.box((x,y+.34,z-h*.16),(.23*w,.1,.05*h),WHITE,0)

    def serial(self,x,y,z,code,unit):
        # Inlaid serial number, raised over the upper surface.
        glyphs = {'0':['111','101','101','101','111'],
                  '1':['010','110','010','010','111'],
                  '4':['101','101','111','001','001'],
                  '7':['111','001','001','010','010']}
        width=4*len(code)
        self.box((x,y,z),((width+1)*unit,.34,7*unit),ARMOR,.13)
        for i,glyph in enumerate(code):
            for j,row in enumerate(glyphs[glyph]):
                for k,bit in enumerate(row):
                    if bit=='1':
                        self.box((x+(i*4+k-width/2+1)*unit,y+.21,z+(j-2)*unit),
                                 (unit,.12,unit),WHITE,0)

    def write(self, data, offset, positions):
        def append(b):
            address = len(data)
            data.extend(b)
            data.extend(bytes(-len(data)%4))
            return address
        pos = offset+self.offset
        children = [ch.write(data,pos,positions) for ch in self.children]
        name = append(self.name.encode()+b'\0')
        verts = np.asarray(self.verts,dtype='<f4').reshape(-1,8)
        triangles = np.asarray(self.tris,dtype='<i4').reshape(-1,3)
        if not np.isfinite(verts).all() or not np.allclose(np.linalg.norm(verts[:,3:6],axis=1),1,atol=1e-4):
            raise ValueError(f'Invalid vertex data on {self.name}')
        if (triangles<0).any() or (triangles>=len(verts)).any():
            raise ValueError(f'Invalid vertex index on {self.name}')
        positions.append(verts[:,:3]+pos)
        if hasattr(self,'access'):
            # S3O has only one UV set. Keep twelve fractional bits for V
            # and store accessibility in the next seven. Native fallback
            # UVs move by at most a sixteenth of a texel in the atlas.
            verts=verts.copy()
            verts[:,7]=(np.floor(verts[:,7]*4096)+
                        (np.rint(self.access*127)+.5)/128)/4096
        vertex = append(verts.tobytes())
        indices = append(triangles.tobytes())
        table = append(np.array(children,dtype='<i4').tobytes())
        return append(struct.pack('<10i3f', name,len(children),table,len(verts),vertex,0,0,
                                  3*len(self.tris),indices,0,*self.offset))

    def triangle_count(self):
        return len(self.tris) + sum(ch.triangle_count() for ch in self.children)

    def save(self,name):
        counts = [self.triangle_count()]
        if name not in ('pine','basalt'):
            if __package__:
                from .lod import build_lods
            else:
                from lod import build_lods
            counts = build_lods(self)
            if __package__:
                from .surface import bake_ambient
            else:
                from surface import bake_ambient
            bake_ambient(self)
        data = bytearray(52) + b'hull.png\0finish.png\0'
        positions=[]
        root = self.write(data,np.zeros(3),positions)
        verts=np.concatenate(positions)
        assert np.isfinite(verts).all()
        height = verts[:,1].max()
        radius = np.max(np.linalg.norm(verts-[0,height/2,0],axis=1))
        struct.pack_into('<12si5f4i', data,0,b'Spring unit',0,radius,height,0,height/2,0,root,0,52,61)
        dest=ROOT/'objects3d'/f'{name}.s3o'
        dest.write_bytes(data)
        print(name, 'dimensions:',np.round(np.ptp(verts,axis=0),1), 'triangles:',counts,flush=True)


    def strut(self,a,b,r,mat,end=1,n=12,brace=False):
        # Build a sleeved rod between arbitrary points.
        p,q=np.array(a),np.array(b)
        axis=(q-p)/np.linalg.norm(q-p)
        aux=(0,1,0) if abs(axis[1])<.87 else (1,0,0)
        side=np.cross(axis,aux)
        side/=np.linalg.norm(side)
        normal=np.cross(side,axis)
        ring=np.array([side*cos(i*tau/n)+normal*sin(i*tau/n) for i in range(n)])
        first=len(self.verts)
        self.hull((0,0,0), [ring*r+p,ring*r*end+q],mat)
        if brace:
            # Preserve a closed cross-section at each end, even if the strut
            # is too thin for the simplifier to retain as a separate island.
            for i in range(0,n,max(1,n//4)):
                self.lod_anchors.extend((first+i,first+2*n-1-i))

    def ram(self,a,b,r):
        start=np.array(a)
        vec=np.array(b)-start
        self.strut(a,b,.64*r,STEEL)
        self.strut(a,start+.59*vec,r,ARMOR)
        for lo,hi,mat in [(.06,.19,DARK),(.43,.49,GOLD),(.55,.64,DARK),(.92,1,ARMOR)]:
            self.strut(start+lo*vec,start+hi*vec,1.13*r,mat)

def decor(tree):
    m=Piece()
    rng=random.Random(17)
    if tree:
        m.disc((0,24,0),2.68,59,BARK,n=7,taper=.21,bevel=0)
        for level in range(11):
            radius=15-level*1.24
            height=13+level*4.2
            for branch in range(7):
                a=tau*branch/7+level*2.11+rng.uniform(-.1,.1)
                length=radius*rng.uniform(.77,1.09)
                w=length*.47
                y=height+rng.uniform(-1,1)
                m.axes=rotation(0,a,0)
                mat=LEAF if (level+branch)%3 else TIP
                rings=[]
                for dy,width,depth,z in [(-6,.44,.18,.81),(-3,1,.55,.51),(6,.12,.09,.12)]:
                    rings.append([(x*w*width,y+dy,length*(t*depth+z))
                                  for x,t in [(0,1),(-1,0),(0,-1),(1,0)]])
                m.hull((0,0,0),rings,mat)
        m.disc((0,59,0),3.1,14,LEAF,n=7,taper=.025,bevel=0)
    else:
        # Split columns with irregular broken caps, partly buried in the slope.
        for j in range(8):
            m.axes=rotation(0,j*2.4,0)
            radius=17-1.38*j
            height=33-3.77*j
            offset=17+j*.91 if j else 0
            sides=rng.randint(5,8)
            angles=[tau*(i+rng.uniform(-.16,.16))/sides for i in range(sides)]
            rings=[]
            for dy,scale in [(-11,1.27),(height*.66,.96),(height,.74),(height+1,.46)]:
                points=[]
                for a in angles:
                    r=radius*scale*rng.uniform(.92,1.06)
                    h=dy+cos(a)*scale*radius*.26
                    points.append((r*cos(a)+.12*h,h,r*sin(a)-.17*h))
                rings.append(points)
            m.hull((0,0,offset),rings,ROCK)
    return m


if __name__=='__main__':
    import subprocess
    import sys
    atlas()
    subprocess.run([sys.executable, str(Path(__file__).with_name('depots.py'))], check=True)
    decor(True).save('pine')
    decor(False).save('basalt')
    # Each moving unit can also be regenerated independently.
    for name in ('factory', 'utilities', 'wisp', 'strider', 'bastion', 'lance', 'mite', 'kiln', 'needle', 'arc',
          'mender', 'aegis', 'tempest', 'titan', 'motorpool', 'tracked', 'outriders', 'hovercraft'):
        subprocess.run([sys.executable, str(Path(__file__).with_name(name+'.py'))], check=True)
