"""Bake 24x24 Spring maps from checked-in community elevation fields.

Run python tools/terrain/frontiers.py [rimeshelf|copperdivide] at the repo root.
See maps/{RimeShelf,CopperDivide}.sdd/ATTRIBUTION.md for input provenance.
"""
import argparse
from io import BytesIO
from pathlib import Path
from struct import pack

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, distance_transform_edt
from scipy.spatial import cKDTree

N = 12288
GRID = N // 8 + 1
TILES = N // 32
SIZE = N // 4  # 4-world-unit albedo samples before adding close-up detail
ROOT = Path(__file__).resolve().parents[2]
FIELDS = Path(__file__).parent
UI = ROOT / 'games/CalderaCommand.sdd/ui'
BASES = [(1920, 6144), (10368, 6144)]
NODES = [(3552, 3744), (8736, 3744), (6144, 6144), (3552, 8544), (8736, 8544)]
MAPS = {'rimeshelf': ('RimeShelf', 'icy-run', 708156),
        'copperdivide': ('CopperDivide', 'springen', 708157)}


def resize(a, size):
    return np.asarray(Image.fromarray(a).resize((size, size), Image.Resampling.BICUBIC))


def smooth(a):
    t = np.clip(a, 0, 1)
    return t*t*(3-2*t)


def noise(rng, cells, size=SIZE):
    return resize(rng.standard_normal((cells, cells), dtype='f'), size)


def tracks(ice):
    """One main crossing and two different western passes, rotated for fair starts."""
    routes = Image.new('1', (SIZE, SIZE), 1)
    pen = ImageDraw.Draw(routes)
    for i, j, bend in [(0, 2, 370), (0, 5, -260), (2, 4, 170), (5, 4, -180),
                       (0, 4, -210 if ice else 380)]:
        a, b = (BASES + NODES)[i]
        c, d = (BASES + NODES)[j]
        t = np.linspace(0, 1, 200)
        k = np.sin(t*np.pi)*(1-.34*np.sin(2*np.pi*t))*bend/np.hypot(c-a, d-b)
        x, z = a+(c-a)*t+(b-d)*k, b+(d-b)*t+(c-a)*k
        for sign in (-1, 1):
            pen.line(list(zip((SIZE/2+sign*(x-N/2)/4).astype(int).tolist(),
                              (SIZE/2+sign*(z-N/2)/4).astype(int).tolist())), fill=0)
    return distance_transform_edt(np.asarray(routes)).astype('f')*4


def terrain(source, ice, road, rng):
    a = np.asarray(Image.open(source), dtype='f') / 65535
    # Retain the source's main ridgelines. Give both players the same approach
    # slopes and remove the narrow equatorial discontinuity in Springen.
    a = resize(a, GRID)
    a = (a+a[::-1, ::-1])*.5
    a = gaussian_filter(a, 2 if ice else 3)
    if not ice:
        z = np.arange(GRID, dtype='f')[:, None]
        a += (gaussian_filter(a, 23)-a)*smooth(1-abs(z-GRID//2)/65)
    fleck, spur, ridges = [noise(rng, k, GRID) for k in (330, 79, 25)]
    if ice:
        # Lower the centre peak into a saddle. Keep the two ice walls on
        # each side and their gaps as flanking paths.
        crag = smooth((a-.055)/.12)
        relief = a*482 + crag*(49+spur*12+fleck*5+ridges*24)
        grade = 40
    else:
        # Rain cut benches in the high layers of the dry river valley.
        crag = smooth((a-.26)/.27)
        levels = 4.3*a + .052*spur + .018*fleck + .08*ridges
        benches = (np.floor(levels)+smooth((levels % 1-.42)/.16))*88
        relief = a*135 + .9*benches + crag*(6*spur+2*fleck)
        grade = 78
    h = 33 + relief + .5*fleck + spur*1.6 + ridges*2
    # Cut passes through the high ground, with enough shoulder for a column.
    # In the open desert the crests still interrupt lines of sight.
    lane = resize(road, GRID)
    h = grade + (h-grade)*smooth((lane-118)/(590 if ice else 760))
    z, x = np.ogrid[0:N+1:8, 0:N+1:8]
    pads = np.full_like(h, N)
    for a, b in BASES:
        # The level apron extends past both construction lines.
        pads = np.minimum(pads, np.hypot(np.maximum(abs(x-a)-400, 0),
                                         np.maximum(abs(z-b)-650, 0))-400)
    for a, b in NODES:
        pads = np.minimum(pads, np.hypot(x-a, z-b)-526)
    h = grade + (h-grade)*smooth(pads/670)
    h = np.clip((h+h[::-1, ::-1])*.5, 10, 498).astype('f')
    return h, resize(pads.astype('f'), SIZE)


def blend(color, material, weight):
    return color+(np.asarray(material, dtype='f')-color)*np.clip(weight, 0, 1)[:, :, None]


def shade(h):
    dz, dx = np.gradient(h, 8)
    slope = np.hypot(dx, dz)
    # Ambient occlusion of the talus and a broad penumbra on lee slopes.
    horizon = np.zeros_like(h)
    padded = np.pad(h, 140, mode='edge')
    for d in (2, 5, 10, 18, 27, 40, 60, 85, 112, 138):
        i, j = 140-round(d*.49), 140-d
        horizon = np.maximum(horizon, (padded[i:i+GRID, j:j+GRID]-h)/(8*d))
    light = (dx*.74+dz*.36)/np.sqrt(1+slope*slope)
    ao = np.clip((h-gaussian_filter(h, 11))*.68, -19, 12)
    return resize(slope, SIZE), resize(light*66 - 36*smooth((horizon-.38)/.56) + ao, SIZE)


def surface(h, ice, road, rng):
    slope, light = shade(h)
    height = resize(h, SIZE)
    major, minor, streak, sand = [noise(rng, k) for k in (19, 75, 327, 1112)]
    z, x = np.ogrid[:SIZE, :SIZE]
    x, z = x.astype('f'), z.astype('f')
    dust = major*.21 + minor*.19 + streak*.09 + sand*.035
    strata = np.sin(height*.29+x*.012+z*.016 + .69*minor + .15*streak)
    if ice:
        # Frozen blue meltwater, overlying wind streaks and a fractured
        # network of fine cracks. Warp the boundaries with drifting snow.
        mosaic = np.ones((SIZE, SIZE), 'u1')
        xx, zz = rng.integers(0, SIZE, (2, 1450))
        mosaic[zz, xx] = 0
        dist = distance_transform_edt(mosaic).astype('f')
        edge = smooth((dist-gaussian_filter(dist, 3)-.84)/1.4)
        ii = np.clip((z+minor*7+streak*.9).astype(int), 0, SIZE-1)
        jj = np.clip((x+major*13+streak*.9).astype(int), 0, SIZE-1)
        fractures = edge[ii, jj]
        snow = smooth(.52+dust*1.65 + .14*np.sin(x*.076+z*.02+minor*1.3))
        color = blend([47, 77, 94], [124, 147, 162], snow)
        color += ((7*streak + 4*sand - fractures*31)*(1-.78*snow))[:, :, None]
        powder = smooth((height-54)/74+dust+.48*minor)
        color = blend(color, [183, 200, 209], powder)
        exposed = smooth(.04 + slope*1.51 + .17*strata + .17*streak + .13*sand)
        cliffs = blend([42, 50, 59], [123, 129, 134], .41+.28*strata+.22*minor+.15*streak)
        color = blend(color, cliffs, exposed)
        color += (light+5*streak+4*sand)[:, :, None]
    else:
        # Alluvial channels, sage scrub, bands of weathered ochre and
        # projecting pale strata on the steeper edges of the benches.
        stream = np.abs(height-49+major*7 + minor*2.5 + streak*.84)
        silt = smooth(1-stream/12)
        color = blend([83, 70, 59], [145, 111, 83], .48+dust+strata*.08)
        color = blend(color, [78, 93, 70], smooth((100-height)/34 + dust*2 - .13))
        color = blend(color, [154, 143, 114], silt*.79)
        color = blend(color, [54, 66, 50], smooth((12-abs(stream-14))/9+streak*.25)*.89)
        oxide = smooth((height-96)/80+dust)
        clay = blend([104, 59, 48], [175, 106, 70], .49+.22*minor+.18*strata+.13*streak)
        color = blend(color, clay, oxide)
        cliffs = blend([68, 49, 44], [189, 138, 104], .62+.29*strata+.14*streak)
        color = blend(color, cliffs, smooth(slope*1.3+.13*streak+.07*sand))
        color += (light+6*streak+5*sand+minor*3)[:, :, None]
    verge = smooth((111-road+8*streak+4*sand)/84)
    route = [88, 103, 110] if ice else [109, 91, 74]
    color = blend(color, route, verge*.68)
    # Compacted strips and irregular paired wheel marks, broken by weather.
    rut = np.minimum(abs(road-15), abs(road-38))
    scuff = smooth(.65+minor*.3+sand*.22)*smooth((7-rut)/6)
    color += ((-16*scuff+verge*(3*streak+5*sand)))[:, :, None]
    return color, slope


def scatter(h, color, slope, ice, road, pads, rng):
    """Scatter non-blocking formations away from the main routes and aprons."""
    features = []
    busy = np.zeros((SIZE, SIZE), dtype=bool)
    zz, xx = np.ogrid[-12:13, -12:13]
    dark = (1-.37*np.exp(-((zz-1)**2+(xx-1)**2)/55))[:, :, None]
    for cx, cz in rng.integers(40, SIZE-40, (1260, 2)):
        high = h[cz//2, cx//2]
        pine = (ice and 65<high<187) or (not ice and 42<high<64)
        if not pine and high<80 and rng.random()<.68:
            continue
        for x, z in rng.normal([cx, cz], 32, (12 if pine else 5, 2)).astype(int):
            if not (14<x<SIZE-14 and 14<z<SIZE-14):
                continue
            if busy[z, x] or pads[z, x]<24 or road[z, x]<128 or slope[z, x]>.66:
                continue
            kind = int(not pine or rng.random()<.13)
            r = 5 if kind==0 else 8
            busy[z-r:z+r+1, x-r:x+r+1] = True
            color[z-12:z+13, x-12:x+13] *= dark
            features.append(pack('<i5f', kind, x*4, h[z//2,x//2], z*4,
                                 int(rng.integers(-32768,32768)), 1))
    return pack('<2i', 2, len(features))+b'pine\0basalt\0'+b''.join(features)


def dxt(im):
    stream = BytesIO()
    im.save(stream, format='DDS', pixel_format='DXT1')
    return stream.getvalue()[128:]


def tile_atlas(texture, rng):
    # Keep steep edges and the most unusual patches verbatim. Group smooth
    # tiles by color and four luminance samples to avoid visible tile seams.
    # Only the chosen atlas entries need full 32x32-pixel close-range detail.
    n = TILES*TILES
    patches = texture.reshape(TILES,8,TILES,8,3).transpose(0,2,1,3,4).reshape(n,8,8,3)
    rgb = patches.mean(axis=(1,2))
    luma = patches[:,:,:,1].astype('f')
    quadrants = luma.reshape(n,2,4,2,4).mean(axis=(2,4)).reshape(n,4)
    features = np.hstack([rgb, quadrants-rgb[:,1:2]])
    # Use a fixed-size representative sample of ordinary material, then
    # insert the largest approximation errors, including all sharp edges.
    pilot = rng.choice(n, 24576, replace=False)
    tree = cKDTree(features[pilot])
    distance, nearest = tree.query(features)
    error = distance + .45*luma.std(axis=(1,2))
    error[pilot] = -1
    special = np.argsort(-error, kind='stable')[:12288]
    representatives = np.concatenate([pilot, special])
    nearest[special] = len(pilot) + np.arange(len(special))
    lookup = nearest.astype('<u4')
    chosen = patches[representatives]
    # Expand the continuous source before slicing to avoid edge darkening.
    full = np.asarray(Image.fromarray(texture).resize((N, N), Image.Resampling.BICUBIC))
    rows, cols = np.divmod(representatives, TILES)
    tiles = full.reshape(TILES,32,TILES,32,3).transpose(0,2,1,3,4)[rows, cols].astype('f')
    del full
    grit = rng.standard_normal(tiles.shape[:3],dtype='f')
    tiles += (grit*4 + 19*(grit>2.16) - 20*(grit< -2.12))[:, :, :, None]
    # Rotate into a compact 192×192-tile sheet. Reduce individual tiles
    # with BOX so mip filtering never bleeds across packed tile boundaries.
    count = len(representatives)
    side = 192
    assert count == side*side
    sheet = np.uint8(np.clip(tiles,0,255)).reshape(side,side,32,32,3)
    sheet = Image.fromarray(sheet.transpose(0,2,1,3,4).reshape(side*32,side*32,3))
    encoded = []
    for k in (8,4,2,1):
        mip = sheet.resize((side*4*k,)*2, Image.Resampling.BOX)
        blocks = np.frombuffer(dxt(mip), 'u1').reshape(side,k,side,k,8)
        encoded.append(blocks.transpose(0,2,1,3,4).reshape(count,-1))
    atlas = pack('<16s4i', b'spring tilefile',1,count,32,1) + np.hstack(encoded).tobytes()
    actual = chosen[lookup].reshape(TILES,TILES,8,8,3).transpose(0,2,1,3,4)
    return atlas, lookup, Image.fromarray(actual.reshape(SIZE,SIZE,3))


def bake(stem):
    folder, source, mapid = MAPS[stem]
    path = ROOT/'maps'/(folder+'.sdd')/'maps'
    path.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(mapid)
    ice = stem == 'rimeshelf'
    road = tracks(ice)
    h, pads = terrain(FIELDS/(source+'-height.png'), ice, road, rng)
    print(stem, 'elevation', h.min(), h.max(), flush=True)
    color, slope = surface(h, ice, road, rng)
    features = scatter(h, color, slope, ice, road, pads, rng)
    print(stem, 'features', (len(features)-20)//24, flush=True)
    atlas, lookup, view = tile_atlas(np.uint8(np.clip(color,0,255)), rng)
    (path/(stem+'.smt')).write_bytes(atlas)
    view.resize((512,512),Image.Resampling.LANCZOS).save(UI/(stem+'.jpg'),quality=94)
    grain = rng.standard_normal((512,512),dtype='f')
    detail = 127.5+grain*5+gaussian_filter(grain,.8,mode='wrap')*12
    detail += gaussian_filter(grain,4,mode='wrap')*32
    Image.fromarray(np.uint8(np.clip(detail,0,255))).convert('RGB').save(path/'aggregate.png')
    mini = b''.join(dxt(view.resize((1024>>i,)*2,Image.Resampling.LANCZOS)) for i in range(9))
    assert len(mini)==699048
    count = (len(atlas)-32)//680
    indexes = pack('<3i',1,count,count)+(stem+'.smt\0').encode()+lookup.tobytes()
    half = bytes(((GRID-1)//2)**2)
    sections = [(h*128).astype('<u2').tobytes(), half, indexes, mini, half, features]
    offsets = np.cumsum([80]+[len(i) for i in sections[:-1]])
    header = pack('<16s7i2f7i', b'spring map file',1,mapid,GRID-1,GRID-1,8,8,32,0,512,*offsets,0)
    (path/(stem+'.smf')).write_bytes(header+b''.join(sections))
    print('Baked', stem, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('map', nargs='?', choices=MAPS)
    args = parser.parse_args()
    for name in [args.map] if args.map else MAPS:
        bake(name)
