"""Tempest heavy carrier. Y is vertical and Z points towards the cab."""
from math import cos, sin, pi, tau

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from .bastion import frame
    from .surface import Surface
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from bastion import frame
    from surface import Surface


def belt(m, side):
    """One continuous tread with pinned shoes and inset road wheels."""
    m.box((0, 7.4, 0), (10.5, 9.6, 64), BLACK, .1)
    for i, z in enumerate((-31, -22, -13.2, -4.4, 4.4, 13.2, 22, 31)):
        end = i in (0, 7)
        y, r = (7, 5.5) if end else (5.68, 4.24)
        for depth, radius, length, mat, n in [
                (0, 1, 11.4, BLACK, 16), (5.75, .86, .55, ARMOR, 16),
                (6, .7, .42, DARK, 12), (6.28, .46, .52, GRAY, 10),
                (6.59, .28, .38, ARMOR, 8)]:
            m.disc((side*depth, y, z), radius*r, length, mat, 'x', n, bevel=0)
        if end:
            for j in range(8):
                a = tau*j/8
                m.disc((side*6.05, y+3*sin(a), z+3*cos(a)), .52, .42, BLACK, 'x', 6, bevel=0)

    # Local -Y is the outside of the belt, including on each return.
    for direction in (-1, 1):
        for j in range(34):
            if j < 26:
                angle = 0 if direction == 1 else pi
                z = (j-12.5)*62/26
            else:
                angle = (j-25.5)*pi/8 + (pi if direction == -1 else 0)
                z = 31*direction + 6*sin(angle)
            y = 7 - 6*cos(angle)
            with frame(m, (0, y, z), (-angle, 0, 0)):
                m.box((0, 0, 0), (13, 1.14, 2.28), DARK, 0)
                m.box((0, -.69, 0), (10.8, .28, 1.74), ARMOR, 0)
                for s in (-1, 1):
                    m.box((2.72*s, -.89, 0), (5.09, .22, .47), GRAY, 0, (0, .13*s, 0))
                m.disc((side*6.49, 0, 0), .43, .54, GRAY, 'x', 6, bevel=0)


def fender(m, side):
    """Leave the last span of each track exposed past the short mudguards."""
    m.box((0, 14, -1), (13.8, 1.18, 61), ARMOR, .09)
    for i, z in enumerate((-24, -9, 6, 21)):
        mat = (GRAY, NAVY, NAVY, GRAY)[i]
        m.box((0, 14.73, z), (13.56, 1.62, 14.7), mat, .11)
        # Layered side skirts with a dark backing and two hinge covers.
        m.box((side*6.93, 11.55, z), (1.35, 6.7, 14.65), DARK, .13)
        with frame(m, (side*7.6, 11.55, z), (0, 0, -.12*side)):
            m.box((0, 0, 0), (1.04, 6.5, 14.2), TEAM if i == 2 else mat, .14)
            m.box((side*.58, -.18, -.65), (.32, 3.85, 10), ARMOR, .16)
            m.box((side*.75, -.18, -.65), (.16, 3.14, 9.35), mat, 0)
            for d in (-1, 1):
                m.box((side*.58, 2.45, d*4.85), (.71, .98, 1.62), DARK, 0)
                m.disc((side*.93, 2.45, d*4.85), .34, .22, STEEL, 'x', 6, bevel=0)

    # Walking surface, utility rails, and flush hatches.
    m.vents(0, 15.71, -24, 11.45, 12.14, 9)
    m.hatch(-side*.92, 15.62, -9, 8.5, 11.35, ARMOR)
    m.vents(-side*.92, 15.69, 6, 8.4, 11.85, 8)
    x = side*5.78
    for z in (-15, -3, 10):
        m.strut((x, 15, z), (x, 19.23, z), .22, GRAY, n=6)
        m.box((x, 15.78, z), (1.2, .68, 1.6), DARK, 0)
    m.strut((x, 19.23, -15), (x, 19.23, 10), .25, STEEL, n=6)
    m.box((x, 17.63, -2.5), (.39, .35, 25), ARMOR, 0)
    # The access covers rise into the bulkhead, with the track still visible below.
    with frame(m, (0, 16.22, 21.5), (.129, 0, 0)):
        m.box((0, 0, 0), (12.91, 2.44, 14.23), TEAM, .12, slope=.88, lean=-.72)
        m.box((0, 1.27, -1.12), (8.12, .42, 7.32), DARK, .13)
        m.box((0, 1.53, -1.12), (7.18, .28, 6.47), GRAY, .12)
        m.box((0, 1.32, 4.68), (10.44, .27, 1.18), WHITE, 0)
        for x in (-4.85, 4.85):
            for z in (-5.2, 2.49):
                m.disc((x, 1.31, z), .34, .24, STEEL, n=6, bevel=0)
        for x in (-1.88, 1.88):
            m.box((x, 1.78, -.2), (.58, .39, .77), DARK, 0)
        m.box((0, 2.01, -.2), (4.3, .32, .37), STEEL, 0)
    m.box((0, 14.43, 29.74), (13.7, 2.22, 5.05), ARMOR, .12, (.21, 0, 0))
    m.box((0, 14.5, 32.08), (9, 1.98, 1.86), BLACK, .14)
    for x in (-2.73, -.32):
        m.box((side*x, 14.5, 33.05), (1.88, .86, .2), LIGHT, 0)
    m.box((side*2.94, 14.5, 33.06), (1.6, .86, .2), GOLD, 0)
    # Grated tail step above the return sprocket.
    for i in range(3):
        m.box((0, 14.21, -32.1-i*1.25), (12, .68, .64), GRAY, 0)
    for x in (-5.34, 5.34):
        m.box((x, 13.8, -32), (.67, .64, 6.27), DARK, 0)


def cab(m):
    """Asymmetric glacis. A raised cab on one side and an inset radiator opposite."""
    m.box((0, 9.92, 28), (28.76, 10.21, 18), ARMOR, .14, slope=.89, lean=-2.4)
    m.box((0, 7.69, 36.4), (28.15, 3.15, 3.91), DARK, .14)
    m.grille(-6.41, 11.63, 35.28, 10.2, 3.84, 8)
    for side in (-1, 1):
        with frame(m, (side*10, 7.83, 38.28)):
            m.box((0, 0, 0), (3.62, 2.66, 1.18), ARMOR, .13)
            for x in (-1.21, 1.21):
                m.box((x, 0, .71), (.63, 1.94, 2.37), GRAY, .09)
            m.disc((0, 0, 1.51), .36, 3.53, GOLD, 'x', 8, bevel=0)

    with frame(m, (6, 0, 25)):
        m.box((0, 13.3, 0), (16, 7.85, 21), NAVY, .16, slope=.87, lean=-2.74)
        m.box((0, 15.82, 1.6), (14.81, 3.4, 15), TEAM, .11, slope=.91, lean=-2.21)
        m.box((0, 18.05, -.12), (13.18, 3.1, 14.4), BLACK, .12, slope=.91, lean=-1.4)
        m.box((0, 19.57, -.56), (14.12, 1.35, 15.33), GRAY, .12, slope=.92, lean=-.85)
        m.hatch(0, 20.26, -.68, 9.56, 9.85, WHITE)
        m.box((0, 18.19, 6.41), (10.47, 1.23, .58), DARK, .08, (.42, 0, 0))
        for x in (-3.05, 0, 3.05):
            m.box((x, 18.19, 6.71), (2.63, .67, .42), GLOW, 0, (.42, 0, 0))
        with frame(m, (0, 12.48, 10.01), (.38, 0, 0)):
            m.box((0, 0, 0), (11.56, 5.55, 1.78), ARMOR, .1)
            m.box((0, .1, .89), (9.86, 4.08, .29), DARK, 0)
            for i in range(4):
                m.box((0, -1.35+i, 1.12), (9.59, .46, .6), GRAY, 0, (.25, 0, 0))
        m.box((0, 15.3, 9.14), (12, 1.79, 1.06), WHITE, .12, (.5, 0, 0))
        m.box((0, 10.21, 11.51), (11.3, 1.34, 1.45), DARK, .08)
    m.box((-8.16, 15.24, 23.34), (11.66, 3.14, 19.5), ARMOR, .14, lean=-1.5)
    m.vents(-8.11, 16.97, 22.71, 10.04, 15.5, 12)
    for x in (-11.14, -5.13):
        m.box((x, 17.48, 22.46), (.38, .48, 16.42), GRAY, 0)
    for i in range(3):
        m.box((-8.1, 14.92-i*.46, 32.42+i*.85), (10.8, .34, .8), TEAM, 0, (.39, 0, 0))


def deck(m):
    m.box((0, 8.7, -1.8), (34.5, 12.55, 69.2), DARK, .13, slope=1.07)
    m.box((0, 13, -1.21), (30.44, 5.76, 69.62), NAVY, .12)
    for side in (-1, 1):
        with frame(m, (side*21.7, 0, 0)):
            belt(m, side)
            fender(m, side)
        m.box((side*8.2, 10.72, -35.98), (11.9, 8.3, 4.64), ARMOR, .13)
        with frame(m, (side*8.2, 11.22, -38.33), (0, pi, 0)):
            m.grille(0, 0, 0, 10.65, 4.31, 9)
            m.box((0, -3.66, .16), (8.42, .55, .35), RED, 0)
        m.vents(side*7.17, 16, -29.44, 11.5, 9.11, 7)
        m.box((side*6.95, 16.19, 9.24), (12.9, 1.35, 7.9), DARK, .12)
        m.hatch(side*6.95, 16.93, 9.24, 10.27, 6.29, GRAY)
    cab(m)
    for y, r, h, mat in [(16.25, 14.84, 1.98, ARMOR), (17.4, 14.14, .83, BLACK),
                         (17.97, 13.26, .54, GRAY)]:
        m.disc((0, y, -10), r, h, mat, n=32, bevel=0)


def cradle(t):
    t.disc((0, 1.15, 0), 13.56, 2.41, DARK, n=28)
    t.box((0, 3, 0), (20.52, 3.05, 18.72), NAVY, .19, slope=.83)
    t.box((0, 9, 0), (10.47, 13.9, 20.31), ARMOR, .17, slope=.76, lean=-2.72)
    t.disc((0, 13.21, 0), 3.99, 23, BLACK, 'x', 16)
    for side in (-1, 1):
        t.ram((side*6.16, 3.21, 6), (side*5.96, 12.61, .81), 1.31)
        for i in range(2):
            x = side*(2+i*1.44)
            t.tube([(x, 5, -6), (x, 5.67, -12.16), (x, 12.8, -14.7), (x, 13.7, -9)],
                   .53, DARK if i else GRAY, 7)
    t.grille(0, 8.81, 8.41, 7.21, 5.46, 6)
    t.box((0, 16.4, -.85), (8.73, 3.46, 17.31), NAVY, .12)
    t.vents(0, 18.18, 2.47, 6.6, 8.82, 7)
    t.box((0, 18.94, -5.82), (6.42, 5.92, 7.39), DARK, .14)
    t.box((0, 21.21, -5.2), (7.24, 2.13, 7.62), WHITE, .12)
    t.box((0, 20.33, -1.52), (5.52, 1.68, 1.72), BLACK, .11)
    t.box((0, 20.33, -.55), (4.58, .6, .28), GLOW, 0)
    for x, height in ((-2.19, 27.7), (2.19, 25.3)):
        t.disc((x, 22.59, -7), .69, 1.4, ARMOR, n=8, bevel=0)
        t.strut((x, 23, -7), (x, height, -8), .19, STEEL, end=.52, n=6, brace=True)


def ports(p):
    """An open frame casts a shadow across the six recessed octagonal wells."""
    p.box((0, 0, 15.07), (19.42, 2.38, 13.5), BLACK, .07, (pi/2, 0, 0))
    for x in (-6.1, 0, 6.1):
        for y in (-3.14, 3.14):
            with frame(p, (x, y, 16.23), (pi/2, 0, 0)):
                p.disc((0, .39, 0), 3.01, 1.1, ARMOR, n=8, bevel=0)
                p.ring((0, .97, 0), 2.9, .53, 1.25, GRAY, n=8)
                p.disc((0, 1.03, 0), 2.37, .25, BLACK, n=8, bevel=0)
                p.ring((0, 1.22, 0), 1.77, .25, .23, ARMOR, n=8)
                p.disc((0, 1.26, 0), .92, .25, DARK, n=8, bevel=0)
    for side in (-1, 1):
        p.box((side*9.91, 0, 16.62), (1.47, 14.62, 3.88), ARMOR, .11)
        p.box((0, side*7.13, 16.62), (20.22, 1.28, 4.55), GRAY, .06)
        p.box((0, side*6.24, 17.94), (18, .39, .46), DARK, 0)
        for x in (-7.91, 7.91):
            p.box((x, side*7.16, 18.92), (2.91, .65, .21), GOLD, 0)
        for y in (-5.82, 0, 5.82):
            p.disc((side*9.91, y, 18.67), .37, .34, STEEL, 'z', 6, bevel=0)
    p.box((0, 0, 17.61), (19.7, .41, .53), ARMOR, 0)


def pod(p, side):
    """Each cassette has a ribbed spine, a removable shroud and two steel clamps."""
    p.box((0, 0, -.85), (19.92, 32.49, 14.39), DARK, .12, (pi/2, 0, 0))
    p.box((0, 0, -16.66), (19.63, 4.46, 13.85), ARMOR, .12, (pi/2, 0, 0))
    ports(p)
    # Split the shroud into broad plates, leaving the black casing visible in the seams.
    for z, depth, mat in ((-10.92, 11.12, ARMOR), (-2.61, 5, TEAM),
                          (6.73, 12.96, GRAY), (14.62, 2.34, TEAM)):
        p.box((0, 0, z), (20.77, depth, 15.08), mat, .1, (pi/2, 0, 0))
    for z in (-5.36, 13.18):
        p.box((0, 0, z), (21.46, 1.23, 15.83), DARK, .1, (pi/2, 0, 0))
        for x in (-7.6, 7.6):
            p.box((x, 8, z), (2.65, .67, 2.14), ARMOR, .13)
            p.disc((x, 8.4, z), .51, .3, STEEL, n=6, bevel=0)
    for s in (-1, 1):
        p.box((s*7.68, 7.58, -1.34), (1.83, .75, 32.09), NAVY, .11)
        p.box((s*7.68, 7.99, 5.6), (.75, .26, 11.32), WHITE, 0)
        p.box((s*7.68, 7.99, -10.7), (.73, .24, 8.5), GRAY, 0)
        p.box((s*7.68, -7.41, -1), (1.46, .95, 34.61), ARMOR, .1)
        # Upper and lower rails over the outside face.
        p.box((side*10.49, s*5.69, -.22), (1.11, 1.12, 31.67), GRAY, .12)
        p.box((side*10.58, s*5.67, -9), (1.14, 1.27, 6.45), ARMOR, 0)
    p.box((0, 7.64, -10.96), (12.56, 1.02, 10.5), NAVY, .12)
    p.vents(0, 8.3, -10.96, 10.64, 8.92, 8)
    p.box((0, 7.69, 6.33), (12.55, .98, 11.79), DARK, .11)
    p.box((0, 8.23, 6.33), (11.67, .54, 10.98), TEAM, .12)
    if side > 0:
        p.serial(0, 8.67, 6.64, '14', .78)
    else:
        # Interrupted unit recognition bars.
        for i in range(3):
            p.box((0, 8.58, 4.09+i*2.22), (8.79, .21, .91), WHITE, 0, (0, .22, 0))
    with frame(p, (0, 7.89, 16.5), (.18, 0, 0)):
        p.box((0, 0, 0), (19.04, 1.29, 4.1), WHITE, .12, slope=.9)
        p.box((0, .69, 0), (9.33, .23, 2.57), ARMOR, .1)
        for x in (-5.21, 5.21, -7.12, 7.12):
            p.disc((x, .66, 0), .33, .25, DARK, n=6, bevel=0)

    with frame(p, (side*10.16, 0, -.4)):
        p.box((side*.53, 0, 0), (1.34, 10.8, 14.6), NAVY, .15)
        for x, r, depth, mat in ((1.14, 4.96, 1.57, DARK), (2, 4.22, .56, GRAY),
                                 (2.37, 3.33, .52, ARMOR), (2.78, 1.71, .49, BLACK),
                                 (3.05, 1.17, .46, STEEL)):
            p.disc((side*x, 0, 0), r, depth, mat, 'x', 12, bevel=0)
        for i in range(6):
            a = tau*i/6
            p.disc((side*2.84, 2.63*sin(a), 2.63*cos(a)), .32, .46, GRAY, 'x', 6, bevel=0)
        p.box((side*.61, 0, 10.52), (.85, 8.22, 6.06), ARMOR, .1)
        p.box((side*1.04, 0, 10.52), (.34, 7.55, 5.26), BLACK, 0)
        for i in range(4):
            p.box((side*1.26, 0, 8.68+i*1.25), (.42, 6.68, .69), GRAY, 0, (.12, 0, 0))
        p.box((side*.5, 0, -10.56), (1.19, 9.52, 7.53), TEAM, .14)
        p.box((side*1.14, 0, -10.56), (.51, 6.89, 4.89), DARK, .17)
        for y in (-1.04, 1.04):
            p.box((side*1.42, y, -10.56), (.25, .88, 3.93), GRAY, 0)
        p.tube([(side*.41, -3.11, -13.7), (side*2.11, -5.42, -11),
                (side*2.25, -5.66, -.21), (side*.27, -3.33, 6.11)], .39, BLACK, 8)
    with frame(p, (0, 0, -18.89), (0, pi, 0)):
        for x in (-4.51, 4.51):
            p.grille(x, 0, 0, 8, 10.14, 6)
            p.box((x, 5.84, 0), (4.73, .41, .28), GOLD, 0)


def tempest():
    root = Surface()
    deck(root)
    turret = root.child('turret', (0, 18, -10))
    cradle(turret)
    pitch = turret.child('pitch', (0, 13.21, 0))
    for side in (-1, 1):
        # Elevation belongs to the animated joint so the wells and the
        # emission axes track together. Alternate banks, then rows.
        with frame(pitch, (16.1*side, 0, 0)):
            pod(pitch, side)
            for row, y in enumerate((3.14, -3.14)):
                for col, x in enumerate((-6.1, 0, 6.1)):
                    index = 6*row + 2*col + (1 if side > 0 else 2)
                    pitch.child('muzzle' if index == 1 else f'muzzle{index}', (x, y, 17.91))
    return root


if __name__ == '__main__':
    tempest().save('tempest')
