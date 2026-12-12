"""Caldera resource stations. Local +Y is up and +Z faces the access road."""
from math import cos, pi, sin, tau

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from .surface import Surface
    from .bastion import frame
    from .depots import caution, radiator
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from surface import Surface
    from bastion import frame
    from depots import caution, radiator


def pad(m):
    m.box((0, 1.6, 0), (74, 5, 74), DARK, .15)
    m.box((0, 4.16, 0), (72, 2.56, 72), ARMOR, .16, slope=.97)
    for i in range(4):
        with frame(m, (0, 0, 0), (0, i*pi/2, 0)):
            for x in (-22, 22):
                m.box((x, 2.21, 35), (11, 5.6, 5.4), NAVY, .13)
                m.box((x, 4.8, 35), (9.6, 1.2, 4.14), GRAY, .11)
                for u in (-3, 3):
                    m.disc((x+u, 5.54, 35), .67, .48, DARK, n=6, bevel=0)
            m.box((0, 2, 36.91), (17, 2.67, .92), TEAM, .13)


def guard(m, x, y, z, width):
    for sx in (-width*.5, 0, width*.5):
        m.box((x+sx, y+2.2, z), (.52, 5.15, .52), GRAY, 0)
    for h, mat in ((2.31, ARMOR), (4.74, GOLD)):
        m.box((x, y+h, z), (width+.52, .49, .49), mat, 0)


def conveyor(m):
    """Elevated belt, exposed return rolls and an asymmetric load of spoil."""
    for z, h in ((21, 9), (33, 14)):
        for s in (-1, 1):
            m.box((s*5.13, 5+h/2, z), (2.34, h, 3.26), ARMOR, .07)
            m.box((s*5.13, 7, z), (3.45, 4, 4.34), GRAY, .1)
    with frame(m, (0, 16.34, 23), (-.35, 0, 0)):
        m.box((0, 0, 0), (11.26, 3.7, 26), BLACK, .05)
        for z in (-12, -6, 0, 6, 12):
            m.disc((0, -.18, z), 1.97, 15.52, GRAY, 'x', n=10, bevel=0)
            for s in (-1, 1):
                m.disc((s*7.86, -.18, z), 1.29, .63, DARK, 'x', n=8, bevel=0)
        for s in (-1, 1):
            m.box((s*6.14, .18, 0), (1.57, 4.55, 28.9), TEAM, .07)
            m.box((s*6.14, 2.46, 0), (1.62, .68, 28.9), GOLD, 0)
        for k in range(11):
            m.box((0, 1.98, k*2.47-12.35), (10.93, .45, .66), GRAY, 0)
        for i, z in enumerate((-10, -7, -1.9, 1, 4, 9)):
            m.box(((-1)**i*1.76, 2.56, z), (4.76, 2.6+i%3*.4, 3.12),
                  ARMOR if i%3 else GRAY, .24, (.22, .38*i, -.14), slope=.58)
    m.box((0, 11.22, 33), (14.3, 13.21, 6.42), NAVY, .13)
    m.grille(0, 11, 36.2, 11.52, 6.84, 7)
    caution(m, 0, 16.31, 36.21, 11.52, 1.52, 7)


def auger(p):
    """Continuous helical flight around the drill shaft, with a rotating crown."""
    p.disc((0, 27, 0), 4.26, 59, DARK, n=16)
    rings = []
    for i in range(91):
        angle, h = i*tau/24, i*.49
        rings.append([(r*cos(angle), h+y, r*sin(angle)) for r, y in
                      ((4, -.94), (4, .94), (8, .51), (8, -.51))])
    p.hull((0, 0, 0), rings, STEEL)
    for y, r, h, mat in ((44, 5.75, 5, ARMOR), (48, 6.11, 3, GOLD), (52, 6, 5.2, TEAM),
                         (61, 7.25, 4, DARK), (64, 6.24, 3.21, GRAY), (66, 3.9, 2.11, TEAM)):
        p.disc((0, y, 0), r, h, mat, n=16)
    for i in range(6):
        with frame(p, (0, 0, 0), (0, i*tau/6, 0)):
            p.box((0, 64.72, 6.12), (2.31, 3.87, 2.48), GOLD if i == 0 else ARMOR, .13)
            p.box((0, 51.63, 5.95), (2.11, 4.42, 1.33), GRAY, .14)
    p.box((0, 67.24, 0), (6.51, .45, 1.35), WHITE, .08)


def derrick(m):
    m.box((0, 9.42, 0), (38, 10.74, 38), NAVY, .12, slope=.93)
    m.disc((0, 14.65, 0), 15, 2.26, ARMOR, n=24)
    m.disc((0, 15.84, 0), 11.2, .94, BLACK, n=24)
    m.ring((0, 16.34, 0), 12.55, 2, 2, GOLD, n=24)
    auger(m.child('rotor', (0, 13, 0)))
    # Four tapering lattice faces carry a common top drive. The bottom bays stay
    # open for the conveyors and to keep the moving helix visible at a distance.
    for i in range(4):
        with frame(m, (0, 0, 0), (0, i*pi/2, 0)):
            m.strut((-16, 11, 16), (-8, 69, 8), 2.01, TEAM, end=.78, n=8, brace=True)
            m.box((-15, 16, 15), (6.88, 9, 6.88), ARMOR, .14, slope=.78)
            m.box((-15, 20, 15), (5.87, 2.52, 5.87), WHITE, .12)
            m.ram((-18, 8, 18), (-12.55, 36, 12.55), 1.26)
            for j in range(4):
                y = 11+14.5*j
                a, b = 16-2*j, 14-2*j
                sign = (-1)**j
                m.box((0, y, a), (2*a, 1.58, 1.58), GRAY, 0)
                if j or i in (2, 3):
                    m.strut((sign*a, y, a), (-sign*b, y+14.5, b), .94, GRAY, n=6)
            m.box((0, 55, 10), (22.41, 3.12, 2.25), TEAM, .1)
            m.box((0, 55.2, 11.17), (10.66, .92, .63), WHITE, 0)
            m.box((0, 69.5, 10.09), (23.36, 4.71, 5.47), ARMOR, .12)
            m.box((0, 71.65, 10.09), (23.2, 1.56, 5.95), TEAM, .09)
            caution(m, 0, 69.4, 12.86, 14, 1.62, 7)
            guard(m, 0, 72.42, 12.56, 21.72)
            m.strut((-10.46, 72, 10.46), (-10.46, 77.02, 10.46), .85, DARK, n=8, brace=True)
            m.disc((-10.46, 77.1, 10.46), .76, 1.23, RED, n=8, bevel=0)


def extractor():
    m = Surface()
    pad(m)
    with frame(m, (-6, 0, -6)):
        derrick(m)
    for angle in (0, pi/2):
        with frame(m, (0, 0, 0), (0, angle, 0)):
            with frame(m, (-6 if angle == 0 else 6, 0, 0)):
                conveyor(m)

    # Assay booth, cooling cabinet and a pair of screened slurry reservoirs.
    with frame(m, (20, 0, 20)):
        m.box((0, 14, 0), (22, 19, 22), NAVY, .15, slope=.93)
        m.box((0, 21.69, 0), (23, 4.1, 23), TEAM, .12)
        m.box((0, 25.2, 0), (20.2, 4.4, 20.2), GLOW, .13, slope=1.1)
        m.box((0, 28.64, 0), (23.78, 3.71, 23.78), WHITE, .13)
        m.box((0, 30.55, 0), (20.31, 1.07, 20.31), TEAM, .11)
        m.vents(-4.22, 31.2, 0, 7.98, 14.75, 9)
        m.hatch(4.81, 31.2, 1, 7.11, 10.76, GRAY)
        for i in range(4):
            with frame(m, (0, 0, 0), (0, i*pi/2, 0)):
                for x in (-5.47, 0, 5.47):
                    m.box((x, 25, 10.63), (.71, 4.21, 1.11), DARK, 0)
                m.grille(0, 13, 11, 12.46, 10.14, 7)
                m.box((0, 21.87, 11.63), (8, .94, .42), LIGHT, 0)
    for x in (13, 26):
        m.disc((x, 18, -25), 6.47, 27.95, ARMOR, n=16)
        for y, h, mat in ((9, 6, ARMOR), (19, 8, TEAM), (30, 2, GRAY)):
            m.disc((x, y, -25), 6.79, h, mat, n=16)
        m.disc((x, 32, -25), 5.9, 2.1, WHITE, n=16)
        m.disc((x, 33, -25), 3.76, 1.24, DARK, n=12)
        offset = 4 if x == 26 else 0
        m.tube([(x, 33, -25), (x, 37+offset, -25), (x-3, 38+offset, -25),
                (-4, 38+offset, -25-offset), (-7, 35, -25-offset), (-7, 5, -25-offset)],
               .98, GRAY, n=8)
    m.box((-27, 10.44, 10), (13.77, 12, 36), ARMOR, .1)
    m.box((-27, 17.13, 10), (14.17, 3, 37), TEAM, .1)
    m.vents(-27, 18.79, 11, 10.54, 24, 13)
    m.grille(-27, 11, 28, 9.37, 7.39, 6)
    return m


def stack(m, h):
    m.box((0, 17, 0), (18, 25, 18), ARMOR, .13)
    m.disc((0, 32, 0), 8.62, 21, NAVY, n=16, taper=.87)
    m.disc((0, (h+40)/2, 0), 6.83, h-40, GRAY, n=16, taper=.76)
    for y, r, thickness, mat in ((29, 8.8, 4, TEAM), (41, 7.86, 6, ARMOR),
                                 (47, 7.18, 2, DARK), (h-9, 6.34, 8, TEAM),
                                 (h-2, 6.19, 4, ARMOR)):
        m.disc((0, y, 0), r, thickness, mat, n=16)
    m.disc((0, h, 0), 5.92, .77, BLACK, n=20)
    m.ring((0, h+.41, 0), 6.27, 1.31, 2.32, STEEL, n=20)
    for z in (-3.1, 0, 3.1):
        m.strut((-5.13, h+1, z), (5.13, h+1, z), .47, ARMOR, n=6)
    for x in (-2.21, 2.21):
        m.tube([(x, 5, -10), (x, 41, -10), (x, 44, -9), (x, 45, -5)], .81, DARK, n=8)
    for y in (12, 26, 39):
        m.box((0, y, -9.85), (7, 1.44, 3.1), GRAY, .1)


def turbine(m):
    """Wide flanged cooling tower. The roof fan is the station's animation pivot."""
    for y, r, h, mat, top in ((14, 23.32, 19, ARMOR, .94), (24, 22.2, 3, DARK, .98),
                             (28, 21, 6, TEAM, .94), (37, 20, 14, GRAY, .84),
                             (44, 17.3, 6, DARK, 1), (49, 17.63, 8, NAVY, 1.18),
                             (54, 21.71, 5, TEAM, 1.05), (57.13, 22.98, 2.14, WHITE, .97)):
        m.disc((0, y, 0), r, h, mat, n=24, taper=top)
    radiator(m, (0, 58.39, 0), 20.51)
    for i in range(12):
        with frame(m, (0, 0, 0), (0, i*pi/6, 0)):
            m.box((0, 14, 21.98), (9.67, 17.73, 2.01), NAVY, .12)
            m.grille(0, 15, 23, 8.66, 11.25, 5)
            m.box((0, 22, 23), (7.9, 1.41, 1.34), TEAM, .11)
            m.box((0, 36.5, 18.74), (7.49, 12.52, 2.08), ARMOR, .11, (.209, 0, 0))
            m.box((0, 36.5, 19.82), (5.69, 10, .75), NAVY, .1, (.209, 0, 0))
            with frame(m, (0, 0, 0), (0, pi/12, 0)):
                m.strut((0, 23, 22), (0, 44, 17.9), 1.21, STEEL, n=8)
                m.strut((0, 44, 17.9), (0, 54, 22), 1.29, ARMOR, n=8)
                m.box((0, 44, 17.9), (3.69, 3.76, 3.38), GRAY, .12)
            m.box((0, 55, 22.17), (6.27, .82, .91), WHITE if i%3 else LIGHT, 0)
    for i in (0, 3, 6, 9):
        with frame(m, (0, 0, 0), (0, i*pi/6, 0)):
            caution(m, 0, 26.9, 20.91, 9.23, 1.54, 6)


def transformer(m):
    m.box((0, 16.81, 0), (19, 24, 42), NAVY, .14, slope=.91)
    m.box((0, 27.26, 0), (20, 5, 43), TEAM, .12)
    m.box((0, 30.39, 0), (18, 2, 41), GRAY, .09)
    for z in (10.17, -10.17):
        radiator(m, (0, 32.13, z), 8.12, rotating=False)
        # Cooling fins with horizontal retainers and terminal posts.
        for i in range(8):
            m.box((9.49, 15.91, z+(i-3.5)*2.11), (4.81, 16.8, 1.01), GRAY, .11)
        for y in (10, 21.36):
            m.box((11.79, y, z), (1.23, 1.33, 17.64), DARK, .08)
        m.box((10.16, 27.68, z), (1.12, 2.65, 14.24), ARMOR, .14)
    for x in (-5.26, 0, 5.26):
        m.disc((x, 35.81, 0), 1.18, 11, DARK, n=8, bevel=0)
        for y in (33, 34.91, 36.82, 38.73):
            m.disc((x, y, 0), 1.92, 1.1, WHITE, n=10, bevel=0)
        m.disc((x, 41.31, 0), 1.3, 1.22, GOLD, n=10, bevel=0)
    m.grille(0, 16, 21, 14, 13, 7)
    caution(m, 0, 27.6, 21.66, 12.14, 1.91, 7)


def generator():
    m = Surface()
    pad(m)
    with frame(m, (-9, 0, 7)):
        turbine(m)
    for x, height in ((-23, 69), (-3, 77)):
        with frame(m, (x, 0, -25)):
            stack(m, height)
            m.tube([(0, 36, 4), (0, 36, 9), (0, 34, 13), (0, 28, 20)], 2.27, ARMOR, n=10)
    with frame(m, (23, 0, 10)):
        transformer(m)
    m.box((21.08, 14.1, -23.34), (24, 20, 20.77), DARK, .12)
    m.box((21.08, 24.41, -23.34), (24.77, 3.67, 21.87), TEAM, .13)
    m.vents(21.08, 26.32, -23.34, 16.12, 14.59, 8)
    with frame(m, (21.08, 14.1, -34), (0, pi, 0)):
        m.grille(0, 0, 0, 16.5, 14, 8)
    for i in range(3):
        z = 1+5.35*i
        m.tube([(8, 36.1, z), (13, 36.1, z), (15.22, 33, z), (15.22, 27, z)],
               1.44, GOLD if i == 0 else STEEL, n=8)
    # A service gantry spans the intake on the road side.
    m.box((-9, 9.33, 31), (23, 9.11, 7), ARMOR, .09)
    m.box((-9, 14.04, 31), (24, 1.39, 8), GRAY, .09)
    m.grille(-9, 9.76, 34.52, 16.85, 6.1, 10)
    guard(m, -9, 14.73, 34.14, 21.34)
    return m


if __name__ == '__main__':
    extractor().save('extractor')
    generator().save('generator')
