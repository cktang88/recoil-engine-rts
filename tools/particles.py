"""Bake original Recoil particle textures using NumPy and Pillow.

Run from the repo root. Recoil's particle pass uses ONE, ONE_MINUS_SRC_ALPHA.
Store RGB multiplied by coverage. Small alpha in a CEG ramp makes light additive.
"""
from pathlib import Path
import numpy as np
from PIL import Image

out = Path("games/CalderaCommand.sdd/bitmaps/caldera")
out.mkdir(exist_ok=True, parents=True)
rng = np.random.default_rng(2603)


def saturate(x):
    return np.clip(x, 0, 1)


def rgba(light, coverage):
    return np.uint8(255 * saturate(np.stack([light, light, light, coverage], axis=-1)))


def save(name, pixels):
    Image.fromarray(pixels).save(out / f"{name}.png")


def field(k, n):
    grid = rng.standard_normal((k,k), dtype='f')
    return np.asarray(Image.fromarray(grid).resize((n,n), Image.Resampling.BICUBIC))


def sprites():
    # X follows the projected velocity vector for directional particles.
    n = 128
    y,x = np.mgrid[-1:1:n*1j, -1:1:n*1j]
    r = np.hypot(x,y)
    falloff = saturate(6*(1-r))
    halo = np.exp(-r*r*5) * falloff
    lobe = .58*np.exp(-abs(y)*43-x*x*3) + .35*np.exp(-abs(x)*76-y*y*9)
    core = np.exp(-r*r*46)
    nova = saturate((core + .49*halo + lobe)*falloff)
    save('nova', rgba(nova,nova))
    save('aura', rgba(halo**.85, halo**.85))
    head = np.exp(-((x-.47)**2*20 + y*y*116))
    tail = np.exp(-abs(y)*36 - (x-.19)**2*2.1)
    streak = saturate(head + 1.85*tail) * falloff
    save("streak", rgba(streak, streak))
    jet = np.exp(-(x+.39)**2*2.3 - (y*3.4/(1-x*.5))**2)
    jet = saturate((1+.09*field(21,n))*jet*1.65) * falloff
    save('jet', rgba(jet,jet))
    # Slivers alternate a light face and a dark edge as the billboard spins.
    shard = saturate(42*(.78-abs(x)-abs(2.6*y+x*.6)-field(11,n)*.045))
    save("shard", rgba((.28 + .66*(x*.35+y>0))*shard, shard))
    n = 256
    y,x = np.mgrid[-1:1:n*1j, -1:1:n*1j]
    r = np.hypot(x,y) + .006*field(16,n) + .004*field(53,n)
    band = .65*np.exp(-abs(r-.77)*17) + .77*np.exp(-abs(r-.80)*120)
    band += .23*np.exp(-abs(r-.69)*112)
    band = saturate(band*(1+field(37,n)*.24)) * saturate(10*(1-r))
    save('pressure', rgba(band, band))


def discharge():
    """Side view of a short expanding gas jet, lit from inside."""
    n = 256
    y,u = np.mgrid[-1:1:n*1j,0:1:n*1j]
    noise = field(9,n)*.54 + field(24,n)*.29 + field(57,n)*.17
    width = .027 + .24*np.sin(np.pi*u)**1.5 + .022*u
    ray = np.abs(y + noise*.035*u)/width
    core = np.exp(-ray*ray*6)*saturate(1.45-u*1.5)
    gas = np.exp(-ray**2*.63)*saturate(.92+.53*noise-u*.8)
    # Separate tongues of flame break up the tapered muzzle silhouette.
    for slope in (-1.92,-.92,.71,1.44):
        v = abs(y - slope*u + .022*noise)
        gas += .8*np.exp(-v*18)*saturate(1.1-1.87*u+noise*.26)
    edge = saturate((1-u)*8)*saturate((1-abs(y))*15)
    plume = saturate(core+gas)*edge
    save('discharge', rgba(plume,plume))


def clouds():
    """Project lit volumes with overlapping puffs and time-varying vortex flow."""
    n = 128
    yy,xx = np.mgrid[-1:1:n*1j, -1:1:n*1j].astype('f')
    z = np.linspace(-1,1,44,dtype='f')[:,None,None]
    radius = np.hypot(xx,yy)
    mask = saturate(9*(.98-radius))
    smoke,fire = (np.zeros((4*n,4*n,4),dtype=np.uint8) for _ in range(2))
    # Fields remain correlated across the 16 frames so motion reads as rolling
    # vapor instead of a succession of independent noise samples.
    ux = field(6,n)*.082 + field(16,n)*.038 + field(46,n)*.021
    uy = field(7,n)*.082 + field(17,n)*.036 + field(46,n)*.019
    fine = field(43,n)*.031 + field(87,n)*.018
    puffs = [(0,0,.1,.42)] + [
        (np.cos(t)*d,np.sin(t)*d,rng.uniform(-.28,.32),rng.uniform(.19,.34))
        for t,d in zip(np.arange(15)*2.4, rng.uniform(.17,.51,15))
    ]
    for i in range(16):
        t = i/15
        theta = (.38+.53*t)*np.sin(6*radius-2.5*t) + 2.15*t*radius
        u = xx*np.cos(theta) - yy*np.sin(theta)
        v = xx*np.sin(theta) + yy*np.cos(theta)
        x = (u+ux*.49+uy*t*.35)/(1+.23*t)
        y = (v+uy*.49-ux*t*.35)/(1+.23*t)
        distance = np.full((len(z),n,n),-2,'f')
        for cx,cy,cz,r in puffs:
            d = r-np.sqrt((x-cx)**2+(y-cy)**2+(z-cz)**2)
            distance = np.maximum(distance,d)
        # Turbulence increases at the expanding surface.
        density = saturate(11*(distance + .048*np.sin(19*(x+y*.27+ux)+3*t+z*14)
                               + .031*np.sin(y*35+x*12+z*32-4*t) + fine))
        transmittance = np.exp(-np.cumsum(density,axis=0)*.23)
        sun = np.exp(-np.cumsum(density,axis=2)*.057 - np.cumsum(density,axis=1)*.038)
        scattered = np.sum(transmittance*density*(.30+.95*sun),axis=0)*.24
        opacity = (1-transmittance[-1])*mask
        # Hot fissures at the flame front subside as hot gases expand.
        folds = np.sin(15*(x+y*.43)+ux*12+2*t) * np.sin(19*(y-x*.39)+uy*9-3*t)
        lobes = np.cos(9*x-uy*7+2*t) * np.sin(8*y-ux*6)
        hot = saturate(.62*scattered + .24*opacity + .31*folds + .19*lobes
                       + 1.82*fine + .53*np.exp(-radius**2*12) - t*.15)
        region = np.s_[(i//4)*n:(i//4+1)*n,(i%4)*n:(i%4+1)*n]
        smoke[region] = rgba(scattered*mask,opacity)
        # Retain orange in the turbulent edges while the interior burns
        # through yellow to white. Cool lobe edges before the dense core.
        heat = saturate(hot + .13 - .15*t)
        emission = np.stack([.21+.99*heat, .055+1.12*heat**1.65,
                             .012+.94*heat**3.4, np.ones_like(heat)],axis=-1)
        fire[region] = np.uint8(255*saturate(emission)*opacity[..., None])
    save("vortex",smoke)
    save("fireball",fire)


if __name__=="__main__":
    sprites()
    clouds()
    discharge()
