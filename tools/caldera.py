"""Bake the Caldera field into Recoil SMF/SMT. Run from the project root."""
from io import BytesIO
from pathlib import Path
from struct import pack
import math
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

rng = np.random.default_rng(78)
game = Path('games/CalderaCommand.sdd')
needle = '--needle' in sys.argv
out = Path('maps/NeedlePass.sdd/maps' if needle else 'maps/Caldera.sdd/maps')
out.mkdir(parents=True, exist_ok=True)
stem = 'needlepass' if needle else 'caldera'


def aggregate():
    """Low-contrast fine aggregate for the Recoil close-range detail layer."""
    from scipy.ndimage import gaussian_filter
    grain=np.random.default_rng(109).standard_normal((512,512))
    fine=gaussian_filter(grain,.7,mode='wrap')
    broad=gaussian_filter(grain,6,mode='wrap')
    # Recoil multiplies the diffuse map by twice the detail value.
    a=127.5+grain*4+fine*11+broad*39-10*(fine<-.79)
    Image.fromarray(np.uint8(np.clip(a,0,255))).convert('RGB').save(out/'aggregate.png')


aggregate()
if '--detail-only' in sys.argv:
    sys.exit(0)

# One diffuse texel per world unit, eight world units per terrain square.
# SMF stores corner heights and half-resolution type and metal grids.
N = 6144
squares = N // 8
vertices = squares + 1
tiles_per_side = N // 32
assert N % 512 == 0
z,x = np.ogrid[:N,:N]
z,x = z.astype('f'),x.astype('f')

def noise(k):
    cells = rng.standard_normal((k,k), dtype='f')
    return np.asarray(Image.fromarray(cells).resize((N,N), Image.Resampling.BICUBIC))

def clamp(a):
    return np.clip(a,0,1)

bases = [(960,3072), (5184,3072)]
nodes = [(1776,1872),(4368,1872),(3072,3072),(1776,4272),(4368,4272)]
# Keep both deployment bays and every production footprint level. Factories
# have a wider apron than generators and extractors. These are world units,
# so the width of a road still matches the same number of vehicles.
home_pads = [(x,z,r) for z in (2220,3924) for x,r in ((1020,86),(1212,86),(1428,110))]
home_pads += [(N-x,z,r) for x,z,r in home_pads]
forward_pads = [(a+dx,b+(-336 if i<3 else 336),r)
                for i,(a,b) in enumerate(nodes) for dx,r in ((-228,86),(216,110))]
sites = home_pads + forward_pads

broad, medium, fine = noise(9),noise(37),noise(141)
stone = abs(medium)*0.52 + abs(fine)*0.28 + abs(noise(307))*0.16 + abs(noise(612))*0.08
edge = np.minimum(np.minimum(x,N-x),np.minimum(z,N-z))
peaks = clamp((843-edge + 186*broad)/825)
for a,b in [(3015,1500),(3129,4644),(1920,3072),(4224,3072)]:
    peaks += .56*clamp(1-np.hypot(x-a,z-b)/532.5 + medium*.08)
paths = np.full((N,N),10000,'f')
lanes = [(0,2),(0,5),(1,3),(1,6),(2,4),(3,4),(4,5),(4,6),(2,5),(3,6),(0,1)]
for i,j in lanes:
    a,b = (bases+nodes)[i]
    c,d = (bases+nodes)[j]
    t = clamp(((x-a)*(c-a)+(z-b)*(d-b))/((a-c)**2+(b-d)**2))
    paths = np.minimum(paths,np.hypot(x-a-(c-a)*t,z-b-(d-b)*t))
del t, edge
# Blend into the original surface with zero slope at both ends. Update
# local rectangles for each industrial pad instead of a full-map array.
pad = np.maximum(np.abs(z-N//2)-600, np.abs(np.minimum(x,N-x)-1100)-440)
for a,b,r in [(a,b,200) for a,b in nodes] + sites:
    box = np.s_[b-r-160:b+r+161, a-r-160:a+r+161]
    v,u = np.ogrid[-r-160:r+161,-r-160:r+161]
    np.minimum(pad[box], np.hypot(u,v)-r, out=pad[box])
wt = clamp(pad/144)
wt = wt*wt*(3-2*wt)
if needle:
    # Original Spring terrain from qray and eronoobos. See the map credits.
    # Resample the 14x12 source to 12x12 with the prior vertical
    # scale, keeping the two mesas and asymmetric routes around them.
    source = Image.open('tools/terrain/needle-height.png').convert('F')
    field = np.asarray(source.resize((N,N), Image.Resampling.BICUBIC))
    relief = np.maximum(0, field*(550+120)/65535 - 120)
    height = 38+(relief*.58+fine*.52+medium*1.7-5)*wt
    del field, relief
else:
    height = 38+(peaks**1.8*360*(1.15-stone*.41)+broad*8+medium*3+fine*.8)*wt*(.37+.63*clamp(paths/160))
del wt
# Work in Recoil's height grid for slope and horizon lighting.
hmap = np.array(Image.fromarray(height).resize((vertices,vertices)))
def expand(field):
    return np.asarray(Image.fromarray(field).resize((N,N),Image.Resampling.BICUBIC))

dz,dx = np.gradient(hmap,8)
slope = expand(np.hypot(dz,dx))
horizon = np.zeros_like(hmap)
h = np.pad(hmap,40,mode="edge")
for d in [1,2,4,8,16,24,36]:
    u,v = 40-d,40-round(d*.74)
    horizon = np.maximum(horizon,(h[v:v+vertices,u:u+vertices]-hmap)/d)
shade = expand(np.clip((dx*.65+dz*.48)*38,-36,36) - clamp((horizon-7)/6)*28)

def blend(a,b,t):
    a,b=np.asarray(a,'f'),np.asarray(b,'f')
    return a+(b-a)*clamp(t)[:,:,None]

# The valley changes from blue-green pine litter to dry amber alpine grass.
# Broken bands of dark strata emerge through the snow on steeper ridges.
grit, grain = noise(N//4),noise(N)
turf = noise(468)
rock = clamp((height-68)/45+slope*1.55+stone*.54+grit*.10-.39)
if needle:
    # Preserve the original sand, rock and dune details. Cool and darken
    # the sand so team markings remain readable against the brighter floor.
    desert=np.asarray(Image.open('tools/terrain/needle-color.jpg').resize((N,N),Image.Resampling.LANCZOS),dtype='f')
    color=desert*np.array([.61,.65,.7],dtype='f')
    color+=(shade*.85+grain*3+fine*2)[:,:,None]
    frost=np.zeros_like(height)
    del desert
else:
    meadow = .36*broad+.18*medium+.19*fine+.09*turf+.04*grit
    color = blend([40,76,65],[102,127,72],.69+meadow)
    color = blend(color,[176,149,87],(meadow-.06)*2.25)
    del meadow
    color = blend(color,[171,121,63],(turf-.84)*.47+fine*.15)
    strata = np.sin(height*.25+x*.055+z*.026+fine*.53+grit*.17)
    slate = blend([51,58,68],[134,139,141],.44+strata*.23+medium*.13+fine*.16+grit*.10)
    color = blend(color,slate,rock)
    del slate
    frost = clamp((height-97)/43 - slope*.73 + fine*.25+strata*.13+grit*.09+medium*.23)
    del strata
    color = blend(color,[214,224,232],frost)
    color += ((grit*7 + grain*7 + fine*4 + medium*5 - stone*12 + 6)*(1-frost*.65) + shade)[:,:,None]
del broad, stone, shade
# Windblown shale on the verges; the paved section is painted later.
road = paths+medium*5+fine*1.8+grit*.45
width = clamp((155-road+turf*7+grain*2)/89)
del road
color = blend(color,[89,92,96],width*.76)
color += (width*(grit*5+grain*5+fine*4+medium*5))[:,:,None]
# Tame saturated ground cover around the battle area.
color = blend(color,[76,88,97],clamp((485-paths)/330)*.32*(1-frost))

# Cast short contact shadows beneath clusters and store their coordinates and
# orientations in the map. Model, collision and destruction live in featuredefs.
decor = np.random.default_rng(482)
instances = []
occupied = np.zeros((N,N),bool)
shadow = np.zeros((N,N),'f')

def scatter(kind,cx,cz,count,spread):
    if needle and kind==0: return
    for px,pz in decor.normal([cx,cz],spread,(count,2)).astype(int):
        if not (65<px<N-65 and 65<pz<N-65): continue
        if needle and (height[pz,px]<50 or any(math.hypot(px-a,pz-b)<360 for a,b in nodes)): continue
        if occupied[pz,px] or paths[pz,px]<104 or pad[pz,px]<142: continue
        if kind==0 and (slope[pz,px]>.73 or height[pz,px]>100): continue
        if kind==1 and (slope[pz,px]>1.45 or height[pz,px]>185): continue
        r = 21 if kind==0 else 32
        occupied[pz-r:pz+r,px-r:px+r] = True
        heading = decor.integers(-32768,32768)
        instances.append(pack('<i5f',kind,px,height[pz,px],pz,heading,1))
        shadow[pz-44:pz+45,px-44:px+45] += kernel[kind]

dz,dx = np.ogrid[-44:45,-44:45]
kernel = [.45*np.exp(-(dx**2+dz**2)/600),.60*np.exp(-(dx**2+dz**2)/820)]
# Islands of foliage follow the foot of the outer walls. Interior outcrops
# leave the diagonal routes between the five relays open.
for center in [(645,1610),(705,2470),(3451,2486),(3391,1626),
               (2000,1090),(2096,3006),(1700,1710),(2396,2386),
               (1440,2490),(2656,1606),(2110,860),(1986,3236)]:
    center = tuple(round(c*1.5) for c in center)
    scatter(1,*center,6,67)
    scatter(0,*center,17,88)
for cx,cz in decor.integers(100,N-100,(490,2)):
    if min(cx,cz,N-cx,N-cz)<1230 or peaks[cz,cx]>.05:
        scatter(1,cx,cz,4,72)
        scatter(0,cx,cz,11,77)
del peaks, paths, pad, occupied
color *= (1-.74*clamp(shadow))[:,:,None]
features = pack('<2i',2,len(instances))+b'pine\0basalt\0'+b''.join(instances)
print("Scenery:",sum(i[0]==0 for i in instances),"pines,",sum(i[0]==1 for i in instances),"basalt groups")

# Painted, prefabricated military roads. All art is baked into the map texture
# so no extra geometry is needed even at very distant camera settings.
mask = Image.new('L',(N,N))
cover = ImageDraw.Draw(mask)
surface = Image.new('RGB',(N,N),(85,91,104))
ink = ImageDraw.Draw(surface,'RGBA')
bevel = (193,206,215,71)
joint = (12,19,26,128)
paint = (208,218,220,127)
ochre = (236,182,85,158)
metal = (52,63,76,240)

def cross_section(a,b,c,d):
    """Local drawing plane with longitudinal and lateral coordinates."""
    length=math.hypot(c-a,d-b)
    def project(u,v):
        return (round(a+((c-a)*u-(d-b)*v)/length), round(b+((d-b)*u+(c-a)*v)/length))
    return project,length

def line(p,points,tint,w=1):
    ink.line([p(*q) for q in points],fill=tint,width=w)

def rect(p,u,v,w,h,tint):
    ink.polygon([p(u,v),p(u+w,v),p(u+w,v+h),p(u,v+h)],fill=tint)

def grate(p,u,v,w,h):
    rect(p,u-2,v-2,w+4,h+4,bevel)
    rect(p,u-1,v-1,w+2,h+2,metal)
    for i in range(3,w-2,5):
        rect(p,u+i,v+2,2,h-4,joint)
        line(p,[(u+i+2,v+2),(u+i+2,v+h-2)],bevel)

def chevrons(p,u,v,n):
    for i in range(n):
        offset = u+10*i
        line(p,[(offset,v-10),(offset+6,v),(offset,v+10)],paint,3)

# Recessed utility conduits in each shoulder. Short markings and service
# covers give a scale cue without competing with moving units.
for i,j in lanes:
    p,length = cross_section(*(bases+nodes)[i],*(bases+nodes)[j])
    L=round(length)
    w=93 if (i,j)==(0,1) else 76
    cover.polygon([p(0,-w),p(0,w),p(L,w),p(L,-w)],fill=255)
    rect(p,0,-w,L,2*w,(84,91,103,255))
    for side in (-1,1):
        rect(p,0,side*(w-19),L,side*19,metal)
        rect(p,0,side*(w-6),L,side*4,joint)
        line(p,[(0,side*(w-2)),(L,side*(w-2))],bevel,2)
        line(p,[(0,side*(w-22)),(L,side*(w-22))],paint,2)
        rect(p,0,side*23,L,side*11,(32,35,42,44))
        for u in range(0,L,72):
            line(p,[(u,side*w),(u,side*(w-12)),(u+7,side*(w-19))],joint,2)
            line(p,[(u+1,side*w),(u+1,side*(w-12)),(u+8,side*(w-19))],bevel)
            if u%288==0:
                grate(p,u+12,side*(w-12)-5,42,10)
            if u%288==144:
                for k in range(4):
                    line(p,[(u+k*11,side*(w-6)),(u+k*11+7,side*(w-17))],ochre,4)
    for u in range(0,L,96):
        rect(p,u,-w+24,95,2*w-48,(221,228,234,int(decor.integers(0,15))))
        seam = [(u,-w+20),(u,-20),(u+8,-12),(u+8,12),(u,20),(u,w-20)]
        line(p,seam,joint,2)
        line(p,[(a+2,b) for a,b in seam],bevel)
        for side in (-1,1):
            rect(p,u+5,side*(w-29),3,side*3,joint)
            rect(p,u+87,side*(w-29),3,side*3,joint)
        if u%384==96:
            chevrons(p,u+35,0,2)
        else:
            rect(p,u+36,-1,27,2,paint)

# Large clipped deployment aprons fit between the existing grove and the
# junction. Mirrored panels keep both deployment areas legible.
for side in (1,-1):
    def p(u,v):
        return (u+320 if side==1 else N-u-320, N//2+v)
    perimeter = [(425,-134),(535,-244),(535,-374),(645,-484),(880,-484),
                 (938,-536),(1065,-536),(1110,-491),(1110,397),(1010,497),
                 (662,497),(535,370),(535,244),(425,134)]
    poly=[p(*q) for q in perimeter]
    cover.polygon(poly,fill=255)
    ink.polygon(poly,fill=(83,91,103,255))
    line(p,perimeter+perimeter[:1],joint,15)
    line(p,perimeter+perimeter[:1],bevel,3)
    for v in range(-480,481,96):
        for u in (544,640,736,832,928,1024):
            rect(p,u,v-48,96,96,(20,28,37,int(decor.integers(0,23))))
            line(p,[(u,v-48),(u+96,v-48),(u+96,v+48)],joint,2)
            line(p,[(u+2,v-46),(u+94,v-46),(u+94,v+46)],bevel)
            rect(p,u+86,v-42,4,3,joint)
    for sign in (-1,1):
        line(p,[(565,233*sign),(565,350*sign),(670,455*sign),(994,455*sign),
                (1080,369*sign),(1080,102*sign),(1096,86*sign),(1110,86*sign)],paint,3)
        grate(p,720,469*sign-9,88,14)
        grate(p,705,231*sign-5,56,10)
        for v in (115,230):
            for i in range(5):
                line(p,[(1086,(v+10*i)*sign),(1100,(v+8+10*i)*sign)],ochre,4)
        for v in (120,240):
            for corner in (-1,1):
                line(p,[(884,sign*v+corner*26),(884,sign*v+corner*40),
                        (904,sign*v+corner*40)],paint,3)
                line(p,[(994,sign*v+corner*26),(994,sign*v+corner*40),
                        (974,sign*v+corner*40)],paint,3)
            rect(p,933,sign*v-2,14,4,paint)
            rect(p,938,sign*v-7,4,14,paint)
        for u in (593,750,881):
            grate(p,u,sign*302-8,79,16)
        for u in (623,807,975):
            for xsign in (-1,1):
                line(p,[(u+52*xsign,sign*364),(u+52*xsign,sign*413),
                        (u+29*xsign,sign*413)],paint,3)
    for u in (864,1056):
        chevrons(p,u,0,3)

# Octagonal foundations and jointed paving around each uplink.
def point(cx,cz,r,angle):
    return round(cx+r*math.cos(angle)),round(cz+r*math.sin(angle))

for a,b in nodes:
    reach = 254 if a==N//2 else 194
    angles = [(i+.5)*math.pi/4 for i in range(8)]
    poly = [point(a,b,reach,theta) for theta in angles]
    cover.polygon(poly,fill=255)
    ink.polygon(poly,fill=(77,84,96,255))
    for radius,w,tint in [(reach,12,metal),(reach-4,2,bevel),(reach-18,2,paint)]:
        border=[point(a,b,radius,t) for t in angles]
        ink.line(border+border[:1],fill=tint,width=w)
    for k in range(8):
        angle = k*math.pi/4
        p,_ = cross_section(a,b,a+math.cos(angle),b+math.sin(angle))
        line(p,[(0,0),(reach,0)],joint,2)
        line(p,[(0,2),(reach,2)],bevel)
        line(p,[(0,0),(reach,round(reach*.414))],joint,2)
        for step in (1,-1):
            rect(p,reach-56,step*26,11,step*3,paint)
        if k%2:
            grate(p,reach-82,-11,37,22)
        else:
            for i in range(7):
                line(p,[(reach-32,-30+i*9),(reach-18,-24+i*9)],ochre,4)

# Erosion, panel grain, tire dust, and partial paint loss along edges.
coverage=np.asarray(mask,dtype='f')/255
edgefade=np.asarray(mask.filter(ImageFilter.GaussianBlur(7)),dtype='f')/255
stain=clamp(.12+.1*turf+.095*grain+.07*grit)
paved=blend(np.asarray(surface),[76,82,94],stain)
paved+= (grain*5+grit*3.6+turf*2.7+medium*3+fine*3-34*(1-edgefade))[:,:,None]
coverage*=clamp(edgefade*1.72+.17*grain+.07*turf)
coverage*=clamp(1.19-1.75*shadow)
if needle:
    # Allow the road to disappear under steep rock, keeping the industrial
    # launch pads and approach roads distinct from the desert surface.
    coverage*=clamp((68-height)/24)*clamp((.5-slope)*4)
del shadow, height, slope, stain, grain, grit, fine, medium
color=blend(color,paved,coverage)
del paved, surface, ink, edgefade
im = Image.fromarray(np.uint8(np.clip(color,0,255)))
draw = ImageDraw.Draw(im,'RGBA')
del color

# Sparse bent alpine grass. Each tuft shares a local wind direction.
for px,pz in decor.integers(2,N-2,(0 if needle else 211500,2)).tolist():
    if coverage[pz,px]>.34 or width[pz,px]>.63 or rock[pz,px]>.32: continue
    wind = int(turf[pz,px]*2)
    for j in range(4):
        sx,sz = px+j-2,pz+int(decor.integers(-2,3))
        tx,tz = sx+wind+j-1,sz-int(decor.integers(2,7))
        draw.line((sx+1,sz+1,tx+1,tz+1),fill=(24,34,25,71))
        draw.line((sx,sz,tx,tz),fill=(181,182,91,90))

# Gravel fans. Vary the silhouette of each stone. Scree accumulates at
# the verge, while the wheel tracks stay clear.
for px,pz in decor.integers(1,N-1,(274500,2)).tolist():
    if coverage[pz,px]>.62 or frost[pz,px]>.4: continue
    density = max(rock[pz,px],width[pz,px]*.38)
    if decor.random()>.16+density*.64: continue
    r = 1+decor.random()**1.8*(2+5*density)
    rx,rz = r*decor.uniform(.66,1.5),r*decor.uniform(.61,1.13)
    shade = int(decor.integers(90,185))
    phase = decor.uniform(0,math.tau)
    rim = []
    for i in range(5):
        a = phase+i*math.tau/5
        s = decor.uniform(.7,1.2)
        rim.append((round(px+s*rx*math.cos(a)),round(pz+s*rz*math.sin(a))))
    draw.polygon([(a+1,b+1) for a,b in rim],fill=(25,33,35,123))
    draw.polygon(rim,fill=(shade,shade-4,shade-15,165))
    if r>3:
        for i,(a,b) in enumerate(rim):
            c,d = rim[i-1]
            face = (235,226,199,68) if a+b+c+d < (px+pz)*2 else (23,30,39,93)
            draw.polygon([(px+1,pz),(a,b),(c,d)],fill=face)

# Recessed sockets for the factories and resource buildings. Leave the center
# quiet for the placement icon and the perimeter visible after construction.
for a,b,r in sites:
    outer=r-7
    for radius,tint,w in ((outer,(23,28,34,180),7),(outer-1,(163,177,187,133),2),
                          (outer-10,(22,31,42,170),4)):
        draw.ellipse((a-radius,b-radius,a+radius,b+radius),outline=tint,width=w)
    for angle in range(0,360,45):
        draw.arc((a-outer,b-outer,a+outer,b+outer),angle-5,angle+5,fill=(226,174,84,180),width=5)

for a,b in nodes+bases:
    r = 200 if (a,b) in bases else 100
    for rad,w,c in [(r+3,8,(19,27,34,180)),(r,2,(202,211,209,175)),
                    (r-9,3,(222,163,71,202)),(r-19,13,(23,30,39,155)),
                    (r-34,2,(185,200,202,182)),(r//2,7,(29,36,42,200)),
                    (r//2-7,2,(180,197,201,151))]:
        draw.ellipse((a-rad,b-rad,a+rad,b+rad),outline=c,width=w)
    # Segmented, shadowed metal tracks and alternating hazard stripes.
    for i in range(48):
        theta = i*math.tau/48
        draw.line((point(a,b,r-19,theta),point(a,b,r-32,theta)),fill=(8,10,14,220),width=2)
        if i%3==0:
            draw.arc((a-r+21,b-r+21,a+r-21,b+r-21),i*7.5+1,i*7.5+5,
                     fill=(255,223,163,207),width=7)
    for i in range(4):
        theta = i*math.pi/2
        for sign in [-1,1]:
            start = theta+.33*sign
            draw.line((point(a,b,r-39,start),point(a,b,r*.56,start)),
                      fill=(216,222,212,173),width=3)
        for j in range(2 if r==200 else 1):
            size = r*.60+18*j
            draw.line([point(a,b,size,theta-.15),point(a,b,size+10,theta),point(a,b,size,theta+.15)],
                      fill=(255,192,89,187),width=5)
    for _ in range(r):
        px,pz = point(a,b,decor.uniform(r*.35,r),decor.uniform(0,math.tau))
        draw.line((px,pz,px+decor.integers(1,7),pz+2),fill=(38,41,47,89),width=1)
im.resize((512,512),Image.Resampling.LANCZOS).save(game/('ui/needlepass.jpg' if needle else 'ui/field.jpg'),quality=94)

def dxt(n):
    f=BytesIO()
    im.resize((n,n),Image.Resampling.LANCZOS).save(f,format="DDS",pixel_format="DXT1")
    return f.getvalue()[128:]

tiles = []
count=tiles_per_side**2
for k in [8,4,2,1]:
    blocks=np.frombuffer(dxt(tiles_per_side*4*k),dtype='u1').reshape(tiles_per_side,k,tiles_per_side,k,8)
    tiles.append(blocks.transpose(0,2,1,3,4).reshape(count,-1))
(out/(stem+'.smt')).write_bytes(pack('<16s4i',b'spring tilefile',1,count,32,1)+np.hstack(tiles).tobytes())
mini = b''.join(dxt(1024>>i) for i in range(9))
assert len(mini)==699048
sections = [np.uint16(np.clip(hmap*128,0,65535)).astype('<u2').tobytes(), bytes((squares//2)**2),
            pack('<3i',1,count,count)+(stem+'.smt\0').encode()+np.arange(count,dtype='<i4').tobytes(),
            mini,bytes((squares//2)**2),features]
offsets = np.cumsum([80]+[len(i) for i in sections[:-1]])
(out/(stem+'.smf')).write_bytes(pack('<16s7i2f7i',b'spring map file',1,708155 if needle else 708154,squares,squares,8,8,32,0,512,*offsets,0)+b''.join(sections))
