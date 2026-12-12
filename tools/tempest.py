"""Tempest heavy carrier. Y is vertical and Z points towards the cab."""
from math import cos, sin, pi, tau

if __package__:
    from .models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from .bastion import frame
    from .surface import Surface
    from .needle import wheel, shell
else:
    from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
    from bastion import frame
    from surface import Surface
    from needle import wheel, shell


def bogie(m,i,s,z):
    """Leave daylight under the full-width deck and inside each axle arch."""
    r=9.7
    wheel(m, i, s, z, r, span=23)
    m.strut((8*s,r,z),(23*s,r,z),1.89,DARK,n=14)
    m.disc((17.73*s,r,z),2.9,2.08,ARMOR,'x',16)
    for k in (-1,1):
        m.strut((11*s,r-2.1,z+k*6.72),(18.77*s,r-1.11,z),.89,ARMOR,n=8)
        m.strut((11*s,r+2.97,z+k*6.72),(18.34*s,r+.88,z),.68,GRAY,n=8)
        m.ram((13*s,16.81,z+5*k),(18*s,r+1.32,z+1.42*k),.76)
    with frame(m,(23*s,0,z)):
        shell(m,[(0,16.33,-10.48,5.2,.61,.43),(0,19.88,-6,5.89,.82,.66),
                 (0,20.32,-3.7,6,.79,.59),(0,20.32,3.7,6,.79,.59),
                 (0,19.88,6,5.89,.82,.66),(0,16.33,10.48,5.2,.61,.43)],DARK)
        if i>2:
            m.box((0,21,0),(11.73,1.53,14.48),ARMOR,.18)
            m.vents(0,21.82,0,8.54,11.88,9)


def cab(m):
    """Deep centerline windscreen stepped behind the armored radiator frame."""
    shell(m,[(0,12.7,14,13.8,5.2,2.4),(0,13.6,22,16.52,6.23,2.25),
             (0,12.23,38,16.52,6.48,2.81),(0,11.79,43,13.37,4.62,1.89)],ARMOR)
    shell(m,[(0,18.41,16.41,15.34,3.82,1.48),(0,19.66,22,18.1,5.78,2.6),
             (0,19.76,32.3,18.37,5.66,2.93),(0,18.06,40.42,15.32,3.91,1.56),
             (0,17.29,42,14.32,2.89,1.63)],TEAM)
    m.grille(0,12.69,43.14,20.33,7.11,17)
    shell(m,[(0,23.35,16.52,14.54,2.44,1.6),(0,24.12,21,16.73,2.88,1.78),
             (0,24.11,31.12,16.34,2.89,1.72),(0,22.89,39.18,15.86,1.98,1.38),
             (0,21.17,43.52,13.86,1.21,.94)],WHITE)
    with frame(m,(0,19.03,41.77),(.21,0,0)):
        m.box((0,0,0),(28.28,4.21,1.17),BLACK,.1)
        for i in (-1,0,1):
            m.box((i*8.54,0,.7),(7.81,2.45,.24),GLOW,.12)
            m.box((i*8.54,1.26,.86),(8.37,.38,.61),STEEL,0)
    with frame(m,(0,25.42,37),(.28,0,0)):
        m.vents(0,.08,0,17.73,7.21,6)
        for s in (-1,1):
            m.box((10.8*s,.19,0),(.81,.56,8.92),ARMOR,.11)
    m.hatch(-6.92,27.06,25.74,11.2,9.33,GRAY)
    m.serial(6.91,27.06,25.75,'11',.98)
    for s in (-1,1):
        m.box((s*16.62,12.73,39.81),(8.64,8.72,5.38),DARK,.14,slope=.9,lean=-1)
        m.box((s*16.33,13.81,42.44),(6.21,4.93,1.24),GRAY,.15)
        m.box((s*16.33,13.81,43.15),(5.36,3.32,.56),BLACK,.12)
        m.box((s*16.33,14.48,43.47),(4.33,.81,.42),LIGHT,.1)
        m.box((s*17.17,13.12,43.47),(2.29,.49,.42),GOLD,.05)
        m.tube([(s*11.14,8.41,42.11),(s*11.31,7.76,44),
                (s*12.84,7.76,44),(s*13,8.4,42.11)],.38,GOLD,8)
        shell(m,[(s*21,19.63,14.6,5.72,2.41,1.72),(s*22.72,22,21.4,6.14,2.54,1.85),
                 (s*22.74,21.72,29.61,6.14,2.35,1.71),(s*20.66,17.91,38,4.61,2.04,1.38),
                 (s*19.23,16.98,40.71,3.42,1.25,.79)],GRAY)
        m.box((s*22.36,24.48,25),(8.49,.81,9.53),NAVY,.11)
        m.vents(s*22.36,24.93,25,6.57,6.56,6)
        with frame(m,(s*27,21.58,25),(0,s*pi/2,0)):
            m.box((0,0,1.14),(13.74,4.96,1.31),TEAM,.18)
            m.box((0,0,1.85),(8.76,2.81,.34),BLACK,.16)
            m.box((0,0,2.08),(7.81,1.74,.24),GLOW,.09)
        m.tube([(s*24.13,23.31,30),(s*24.14,24.92,30.42),
                (s*22.54,21.62,37.48),(s*22.46,18.8,37.68)],.33,STEEL,8)


def deck(m):
    m.box((0,11.5,-1),(29.86,10.23,72.4),DARK,.15,slope=1.13)
    m.box((0,16,-2.06),(35.2,2.72,73.3),ARMOR,.09)
    for s in (-1,1):
        for j,z in enumerate((26,-6.2,-28.8)):
            bogie(m,j*2+(1 if s<0 else 2),s,z)
        with frame(m,(s*8.2,12.06,-38.12),(0,pi,0)):
            m.grille(0,0,0,13.3,5.52,10)
            m.box((0,-3.1,.16),(8.42,.55,.35),RED,0)
        m.vents(s*7.17,17.45,-31.57,11.5,9.11,7)
        m.hatch(s*8.12,17.41,10.62,12.44,7.88,NAVY)
        # Access locker tucked between the front and rear axles.
        with frame(m,(s*20,12.8,9.72),(0,s*pi/2,0)):
            m.box((0,0,0),(10.44,12.53,14.56),NAVY,.15)
            m.box((0,.11,7.33),(9.31,10.64,.69),TEAM,.12)
            m.box((0,.28,7.71),(8.16,9.19,.41),ARMOR,.1)
            for dy in (-2.4,0,2.4):
                m.box((0,dy,8.12),(6.41,.64,1.34),GRAY,.12)
            m.tube([(-4.31,-4,6.5),(-4.77,-6.27,8.18),(4.77,-6.27,8.18),
                    (4.31,-4,6.5)],.32,STEEL,8)
        for z in (-36.4,-17.1,2.63):
            m.box((s*21.94,18.26,z),(13.44,4.1,5.28),ARMOR,.08)
            m.box((s*21.94,20.36,z),(10.69,.36,2.66),GRAY,.08)
            for dx in (-3.65,3.65):
                m.disc((s*21.94+dx,20.67,z),.34,.39,GOLD,n=8,bevel=0)
    cab(m)
    for y,r,h,mat in [(16.25,14.84,1.98,ARMOR),(17.4,14.14,.83,BLACK),
                      (17.97,13.26,.54,GRAY)]:
        m.disc((0,y,-10),r,h,mat,n=32,bevel=0)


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


def pod(p,side):
    """Six exposed cassette mouths on each trunnion. Their dark wells
    terminate on the same centers as the animated effect markers."""
    for x in (-6.1,0,6.1):
        for y in (-3.14,3.14):
            with frame(p,(x,y,0)):
                shell(p,[(0,0,-21,2.42,2.42,1.13),(0,0,-18,2.93,2.97,1.18),
                         (0,0,16.91,2.93,2.97,1.18),(0,0,17.33,2.69,2.69,1)],ARMOR)
                p.disc((0,0,17.12),2.72,1.28,DARK,'z',8,bevel=0)
                with frame(p,(0,0,17.36),(pi/2,0,0)):
                    p.ring((0,0,0),2.89,.38,1,WHITE,n=8)
                    p.disc((0,.11,0),2.55,.29,BLACK,n=8,bevel=0)
                    p.ring((0,.15,0),1.84,.17,.12,ARMOR,n=8)
                p.disc((0,0,-21.14),2.45,.66,BLACK,'z',8,bevel=0)
                p.disc((0,0,-21.56),1.87,.46,GRAY,'z',8,bevel=0)
                p.box((0,0,-21.82),(2.17,.77,.31),ARMOR,.06)
    # Narrow spine and small maintenance walkways, swept away from the tips.
    for z in (-16.52,8.12):
        shell(p,[(0,0,z-1.34,10.16,7.09,2.44),(0,0,z-.87,10.52,7.43,2.61),
                 (0,0,z+.84,10.52,7.43,2.61),(0,0,z+1.31,10.16,7.09,2.44)],DARK)
        for s in (-1,1):
            p.box((s*6.08,7.56,z),(2.57,.77,2.21),GRAY,.08)
            p.disc((s*6.08,8,z),.51,.34,STEEL,n=8,bevel=0)
    shell(p,[(0,0,-15.5,9.78,6.79,1.94),(0,.21,-11.8,10.42,7.11,2.13),
             (0,.21,3.54,10.42,7.11,2.13),(0,0,6.82,9.83,6.87,1.85)],NAVY)
    shell(p,[(0,7.04,-15,6.76,.71,.55),(0,7.47,-11.9,8.09,1.22,.84),
             (0,7.43,4.54,8.09,1.16,.88),(0,7.08,6.82,6.77,.69,.53)],TEAM)
    p.vents(0,8.76,-8.89,12.6,7.51,8)
    if side>0:
        p.serial(0,8.71,.56,'11',.92)
    else:
        for i in (-1,0,1):
            p.box((0,8.66,.42+2.21*i),(9.71,.3,1.19),WHITE,.05,(0,.24,0))
    for s in (-1,1):
        p.strut((s*7.49,8.51,-12.36),(s*7.49,8.46,4.44),.37,GRAY,n=8)
        p.box((s*8.87,0,11.69),(1.88,10.7,5.29),WHITE,.17,lean=-.89)
        p.box((s*9.73,0,11.74),(.4,4.41,2.79),ARMOR,.07)
        for h in (-1.22,1.22):
            p.disc((s*9.93,h,11.54),.36,.39,STEEL,'x',8,bevel=0)
        p.box((0,s*6.27,11.97),(15.62,1.09,4.74),GRAY,.15)
        p.box((s*6.05,6.93,12.38),(2.27,.25,2.25),GOLD,.07)
    # Load-bearing yoke and exposed outer ring.
    with frame(p,(side*10.16,0,-.4)):
        for x,r,depth,mat in ((.42,6.19,1.57,DARK),(1.36,5.44,.56,GRAY),
                             (1.71,4.53,.52,TEAM),(2.22,2.89,.49,ARMOR),
                             (2.47,1.52,.46,STEEL)):
            p.disc((side*x,0,0),r,depth,mat,'x',18,bevel=0)
        for i in range(8):
            a=tau*i/8
            p.disc((side*2.16,3.56*sin(a),3.56*cos(a)),.33,.48,DARK,'x',8,bevel=0)
        p.box((side*.51,0,-10.56),(1.19,9.52,7.53),GRAY,.14)
        p.box((side*1.14,0,-10.56),(.51,6.89,4.89),DARK,.17)
        for y in (-1.04,1.04):
            p.box((side*1.42,y,-10.56),(.25,.88,3.93),GRAY,0)
        p.tube([(side*.41,-3.11,-13.7),(side*2.11,-5.42,-11),
                (side*2.25,-5.66,-.21),(side*.27,-3.33,6.11)],.39,BLACK,8)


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
