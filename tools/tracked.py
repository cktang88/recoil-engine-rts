"""Original tracked machines. Rebuild all three S3Os with python tools/tracked.py."""
from math import pi, sin, cos, tau
from bastion import anchor_rim, frame, flange, lathe
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from needle import shell
from surface import Surface

SIDES = (-1, 1)


def crawler(m, s, x, z, width, length, radius, count):
    """Continuous belt with individual grouser shoes over two end sprockets."""
    r=radius
    x*=s
    y=r*1.15
    half=length*.5-y
    m.box((x,y,z),(width*.8,1.37*r,2*half),BLACK)
    m.box((x,y*1.4,z),(width*.95,.51*r,1.96*half),DARK,.15)
    for i in range(count):
        pos=z+half*(2*i/(count-1)-1)
        end=i in (0,count-1)
        rad=.88*r if end else min(.62*r,half/(count-1)*.99)
        h=y if end else r*.27+rad
        for dx,rr,depth,finish in [(0,1,.92,BLACK),(.44,.86,.09,ARMOR),(.49,.68,.055,DARK),
                                   (.52,.49,.04,GRAY),(.55,.22,.04,STEEL)]:
            m.disc((x+s*width*dx,h,pos),rr*rad,depth*width,finish,'x',14,bevel=0)
        if end:
            for j in range(8):
                a=j*tau/8
                m.disc((x+s*width*.546,h+.63*r*sin(a),pos+.63*r*cos(a)),
                       r*.09,width*.14,BLACK,'x',6,bevel=0)
    # The offset in the lower run is the shoe thickness including its rib.
    span=int(round(half*4/r))
    for k in SIDES:
        for i in range(span+7):
            if i<span:
                a=0 if k==1 else pi
                p=z+(2*(i+.5)/span-1)*half
                step=2*half/span
            else:
                a=(i-span+.5)*pi*k/7
                p=z+k*half+r*sin(a)
                step=r*pi/7
            with frame(m,(x,y-r*cos(a),p),(-a,0,0)):
                m.box((0,0,0),(width,r*.23,.93*step),ARMOR,0)
                m.box((0,-r*.12,0),(width*.87,r*.06,.3*step),GRAY,0)
                m.disc((s*.505*width,0,0),r*.125,.07*width,DARK,'x',6,bevel=0)


def turntable(m,y,z,r):
    for h,rad,depth,c in [(-1,.94,1.56,ARMOR),(-.34,.89,.56,STEEL),
                          (.12,.96,.61,BLACK),(.5,1,.61,DARK)]:
        m.disc((0,y+h,z),r*rad,depth,c,n=32)
    return m.child("turret",(0,y,z))


def lamp(m,p,w):
    with frame(m,p):
        m.box((0,0,0),(w,w*.37,.68),BLACK,.18)
        m.box((0,0,.36),(.64*w,.146*w,.18),LIGHT,.08)
        for s in SIDES:
            m.box((s*w*.35,0,.4),(.097*w,.144*w,.26),GOLD,0)


def tip(slide,z,r,glow=False,suffix=""):
    """Anchor a recessed emitter lens and the visible lip at all three LODs."""
    # The retaining collar is open. A capped disc here would hide the
    # recessed face and reflect the sky as a solid bright plug.
    with frame(slide,(0,0,z-r*.48),(pi/2,0,0)):
        slide.ring((0,0,0),r,.25*r,.77*r,ARMOR,n=32)
        slide.ring((0,.25*r,0),r*.78,r*.074,r*.39,DARK,n=32)
        slide.ring((0,.405*r,0),r*.96,r*.2,r*.15,STEEL,n=32)
    slide.disc((0,0,z-r*.297),r*.76,.04*r,BLACK,'z',32,bevel=0)
    if glow:
        slide.disc((0,0,z-r*.262),r*.55,.036*r,GLOW,'z',24,bevel=0)
        slide.disc((0,0,z-r*.234),r*.23,.034*r,LIGHT,'z',16,bevel=0)
    anchor_rim(slide)
    slide.child("muzzle"+suffix,(0,0,z+.09))


def access(m,w,d,paint=WHITE,handle=True):
    """Inset service door. Put the hinge barrels on the negative-Z edge."""
    u=min(w,d)
    m.box((0,0,0),(w,u*.082,d),BLACK,.11)
    m.box((0,u*.045,0),(w*.955,u*.083,d*.955),paint,.12)
    for k in SIDES:
        m.disc((k*w*.28,u*.071,-d*.46),u*.052,w*.21,ARMOR,'x',10)
        m.disc((k*w*.365,u*.086,d*.36),u*.037,u*.034,DARK,n=8,bevel=0)
    if handle:
        with frame(m,(0,u*.082,d*.16)):
            m.tube([(-u*.21,0,0),(-u*.17,u*.076,0),(u*.17,u*.076,0),
                    (u*.21,0,0)],u*.023,GOLD,8)


def louvres(m,w,d,count):
    """Radiator well with rolled perimeter and deep vertical vanes."""
    m.box((0,0,0),(w,.66,d),ARMOR,.116)
    m.box((0,.29,0),(w*.914,.28,d*.903),BLACK,.076)
    for i in range(count):
        v=.86*d/count
        m.box((0,.51,(i+.5-count*.5)*v),(.84*w,.29,.47*v),GRAY,0,(.29,0,0))


def journal(m,z,r,w,mat=GRAY):
    """Split rings on a dark undercut with retaining bolts around the rim."""
    flange(m,z,r,w,DARK,28)
    flange(m,z,w*.08+r,w*.67,mat,28)
    for j in range(8):
        a=tau*j/8
        m.disc((.89*r*cos(a),.89*r*sin(a),z+w*.48),
               .057*r,.11*w,STEEL,'z',6,bevel=0)


def shoulder(m,x,z,width,length,rise,paint):
    """Displace a single ceramic shield along the arc of a drive housing."""
    with frame(m,(x,rise,z)):
        m.box((0,-.13,0),(width,.56,length),BLACK,.12)
        m.box((0,.12,0),(width*.975,.5,length*.97),paint,.11)
        for k in SIDES:
            m.disc((k*width*.39,.39,length*.37),width*.027,.15,ARMOR,n=8,bevel=0)


def paired(p,spacing,front,length,bore,laser=False):
    """A pair of independent animated emitters, each with a centered local rim."""
    for i,k in enumerate(SIDES):
        suffix=str(i+1) if i else ""
        root=(k*spacing,0,0)
        with frame(p,root):
            flange(p,front*.5,1.32*bore,front,DARK,24)
            journal(p,front-1.12*bore,1.57*bore,bore,GRAY)
            flange(p,front-.33*bore,1.37*bore,.54*bore,STEEL,24)
        tube=p.child("slide"+suffix,root)
        lathe(tube,[(bore*1.09,front-2*bore),(bore*1.07,front+2*bore),
                    (bore*.96,length-2*bore),(bore*.96,length-.67*bore)],ARMOR,28)
        # Machined flats and the longer rail reinforcement on the beam chassis.
        for j in range(8):
            a=tau*j/8
            tube.strut((1.06*bore*sin(a),1.06*bore*cos(a),front+.26*bore),
                       (.99*bore*sin(a),.99*bore*cos(a),length-3.68*bore),.11*bore,DARK,n=8)
        journal(tube,front+2.07*bore,1.19*bore,.84*bore,STEEL)
        journal(tube,length-3.56*bore,1.22*bore,.74*bore,GRAY)
        with frame(tube,(0,0,length-2.03*bore)):
            tube.box((0,0,0),(2.58*bore,2.34*bore,2.89*bore),ARMOR,.19)
            for side in SIDES:
                with frame(tube,(side*bore*1.28,0,0),(0,0,-side*pi/2)):
                    tube.box((0,0,0),(1.51*bore,.16*bore,2.25*bore),GRAY,.1)
                    for z in (-.71,0,.71):
                        tube.box((0,bore*.09,z*bore),(1.24*bore,.13*bore,.42*bore),
                                 BLACK,0,(0,.21,0))
        tip(tube,length,bore*1.13,laser,suffix)


def anvil():
    """Raised glacis and widely spaced twin slides above deep side skirts."""
    m=Surface()
    # The center of the hull slopes from the turret ring to a narrow bumper.
    shell(m,[(0,7.14,-24.4,9.52,4.77,2.78),(0,8.33,-20,13.11,6.11,3.21),
             (0,8.7,8,12.73,5.75,2.36),(0,8.21,18,11.94,4.11,2.12),
             (0,9.36,26,9.12,1.05,.66)],DARK)
    shell(m,[(0,12.5,-22.81,9.34,1.71,.81),(0,13.18,-17,11.64,2.77,1.63),
             (0,13.32,4,11.27,2.46,1.61),(0,11.22,20.63,9.16,1.71,.96),
             (0,10.79,25.74,6.1,.71,.41)],NAVY)
    with frame(m,(0,13.84,14.27),(.192,0,0)):
        louvres(m,13.81,10.41,10)
        m.box((0,.82,0),(.66,.54,10.63),DARK,0)
    with frame(m,(0,0,-24.38),(0,pi,0)):
        m.grille(0,8,.14,13.42,5.61,11)
    for s in SIDES:
        x=s*16.5
        crawler(m,s,16.5,-1,8.5,45.52,4.24,8)
        # Floating side shields are articulated visually by dark expansion joints.
        shell(m,[(x,10.23,-24.96,3.67,1.44,.72),(x,10.41,-19,5.31,2.36,1.4),
                 (x,10.41,16,5.31,2.36,1.4),(x,9.34,23.26,4.47,1.45,.91)],TEAM)
        with frame(m,(x,12.81,-13.17)):
            louvres(m,7.61,10.77,10)
        shoulder(m,x,1.31,7.87,15.13,12.82,GRAY)
        with frame(m,(x,12.88,13.51)):
            access(m,8.1,8.51,WHITE,False)
            if s>0:
                m.serial(0,.91,0,'17',.69)
            else:
                m.vents(0,.91,0,5.84,5.16,6)
        lamp(m,(x,9.36,23.14),6.38)
        for z in (-13.11,-.62,11.87):
            with frame(m,(s*20.12,7.47,z),(0,s*pi/2,0)):
                m.box((0,0,0),(12.39,7.46,1.31),BLACK,.09)
                m.box((0,.22,.59),(12.13,6.81,1.24),ARMOR,.13)
                if z<0 and z>-10:
                    m.grille(0,.18,1.29,10.21,4.37,8)
                else:
                    m.box((0,.52,1.31),(10.34,4.27,.32),GRAY,.11)
                    for k in SIDES:
                        m.disc((k*4.16,.29,1.54),.35,.32,STEEL,'z',8,bevel=0)
        # The angled shoulders converge on the prow while leaving the
        # darker center well exposed beneath the paired emitters.
        shell(m,[(s*10.71,12.17,-18,2.36,1.82,.66),
                 (s*10.44,13.2,-8,3.32,2.74,1.51),
                 (s*9.41,12.6,7,3.74,2.46,1.54),
                 (s*8.34,10.22,22.58,3.62,1.84,.76),
                 (s*7.68,9.84,25.13,2.81,.78,.41)],TEAM)
        with frame(m,(9.18*s,14.14,11.32),(.19,-s*.11,0)):
            access(m,4.82,12.73)
        m.tube([(5.63*s,8.71,23),(5.63*s,7.26,25.74),
                (7.17*s,7.26,25.74),(7.17*s,8.71,23)],.28,GOLD,8)
        m.box((x,10.51,-24.81),(4.4,.41,.61),RED,.04)
    t=turntable(m,16,-10,8.47)
    t.disc((0,1.16,0),8.86,1.99,ARMOR,n=30)
    t.loft([(0,3.21,-10.11,4.71,2.44),(0,3.88,-7.11,8.46,3.94),
            (0,4.14,-1.1,9.28,3.77),(0,3.51,3.67,8.16,2.39)],TEAM,28,.51)
    t.box((0,4.5,4.52),(3.41,7.24,14.34),NAVY,.14,lean=-1.27)
    t.disc((0,7.82,-3.54),3.45,.86,DARK,n=24)
    t.disc((0,8.33,-3.54),3.22,.56,WHITE,n=24)
    t.tube([(-1.13,8.52,-4.1),(-.81,9.11,-4.1),
            (.81,9.11,-4.1),(1.13,8.52,-4.1)],.17,STEEL,8)
    for s in SIDES:
        with frame(t,(s*8.85,4.4,0),(0,s*pi/2,0)):
            flange(t,.1,3.72,1.77,ARMOR,24)
            journal(t,1.01,3.16,.76,GRAY)
            flange(t,1.41,2.23,.61,NAVY,20)
        with frame(t,(s*5.14,7.41,-4.63)):
            louvres(t,3.22,6.07,8)
    p=t.child("pitch",(0,4.4,0))
    for s in SIDES:
        with frame(p,(s*4.3,0,0)):
            p.loft([(0,0,-2.23,3.61,3.16),(s*.33,0,3.11,3.92,3.6),
                    (s*.16,0,7.67,3.43,3.23),(0,0,14.26,2.72,2.71)],ARMOR,24,.61)
            with frame(p,(s*.24,3.21,7.33),(.086,0,0)):
                access(p,4.67,9.36,WHITE,False)
                for z,w in [(1.44,.76),(2.73,.38)]:
                    p.box((0,.45,z),(3.94,.16,w),TEAM,0)
            with frame(p,(s*3.52,0,7.1),(0,-s*.087,-s*pi/2)):
                louvres(p,3.66,7.45,7)
    paired(p,4.3,15.4,38.31,1.71)
    return m


def pike():
    """A broad, low pursuit sled with two continuous shoulder heatsinks."""
    m=Surface()
    m.loft([(0,4.45,-17.41,5.71,1.71),(0,4.68,-14.21,10.43,2.41),
            (0,4.76,-6,11.44,2.83),(0,4.42,7,11.41,2.57),
            (0,4.8,10.41,8.31,2.19),(0,4.86,13.17,5.92,1.12)],ARMOR,24,.4)
    shell(m,[(0,6.35,-15.43,5.17,1.02,.51),(0,6.38,-11.31,6.54,1.51,.87),
             (0,6.37,1,6.32,1.18,.78),(0,5.87,10,5.43,.87,.56),
             (0,5.22,13.17,4.21,.61,.32)],NAVY)
    with frame(m,(0,6.76,6.31),(.071,0,0)):
        # Recess a dark herringbone cooling intake into the bonnet.
        m.box((0,.38,-1.13),(8.91,.57,10.37),BLACK,.13)
        for s in SIDES:
            for j in range(8):
                m.box((2.21*s,.69,-4.76+j*1.14),(4.33,.29,.52),
                      GRAY,0,(.14,s*.23,0))
    with frame(m,(0,4.47,-17.14),(0,pi,0)):
        m.grille(0,0,0,9.73,3.28,8)
    for s in SIDES:
        x=s*12
        crawler(m,s,12,-2,6.3,27.99,2.42,7)
        shell(m,[(x,5.91,-17.11,3.62,.84,.44),(x,6.33,-13,4.21,1.44,.63),
                 (x,6.27,8,4.11,1.48,.73),(x,5.74,12.79,3.74,.88,.51)],TEAM)
        with frame(m,(x,7.72,-3.71)):
            louvres(m,6.31,14.22,13)
            m.box((0,.67,0),(.32,.51,14.41),DARK,.04)
        with frame(m,(x,7.65,6.57),(.074,0,0)):
            access(m,6.43,6.8,WHITE,False)
            m.box((0,.61,.37),(4.83,.17,.77),TEAM,0)
            m.box((0,.61,1.46),(4.83,.18,.37),TEAM,0)
        with frame(m,(x,7.51,-13.61),(-.16,0,0)):
            access(m,5.81,4.36,GRAY,False)
        lamp(m,(x,5.83,12.78),4.18)
        # Two low conductors separate the central chassis from the tread decks.
        m.loft([(7.61*s,6.42,-14,1.42,.68),(7.24*s,6.62,-9,1.96,1.43),
                (7.21*s,6.61,6,2.02,1.44),(7.68*s,5.81,11,1.38,.61)],WHITE,16,.43)
        for z in (-10.33,-4.81,.73,6.21):
            m.disc((s*7.21,7.91,z),1.21,.42,ARMOR,n=8)
            m.disc((s*7.21,8.14,z),.81,.32,GRAY,n=8)
        m.disc((s*4.12,4.57,-16.31),1.58,1.92,DARK,'z',16)
        m.disc((s*4.12,4.57,-17.31),1.19,.42,STEEL,'z',16)
        m.disc((s*4.12,4.57,-17.52),.94,.17,BLACK,'z',16)
    t=turntable(m,7.95,-5.7,4.34)
    t.loft([(0,1.26,-9.53,3.21,.71),(0,2.11,-6.21,4.51,1.9),
            (0,2.1,-2.21,4.84,2.31),(0,1.41,1.12,4.12,1.31)],NAVY,24,.4)
    with frame(t,(0,4.01,-4.33),(-.104,0,0)):
        access(t,6.41,5.18,TEAM,False)
        t.serial(0,.51,0,'01',.38)
    for s in SIDES:
        with frame(t,(s*4.26,1.85,0),(0,s*pi/2,0)):
            flange(t,0,1.75,.86,DARK,20)
            flange(t,.57,1.32,.67,GRAY,20)
            flange(t,.94,.87,.37,GLOW,16)
    p=t.child('pitch',(0,1.85,0))
    p.box((0,0,1.11),(7.67,3.27,5.47),TEAM,.16,slope=.88)
    paired(p,2.1,5.54,15.81,.84,laser=True)
    return m


def breaker():
    """Four split bogies, recessed loading trench and telescoping triple head."""
    m=Surface()
    # Clearance around the turntable is cylindrical. The front of the well
    # continues into an open slot between the two longitudinal deck spars.
    shell(m,[(0,7,-27.21,7.22,3.46,1.81),(0,7.61,-23,8.11,4.42,2.14),
             (0,7.61,18,8.11,4.42,2.14),(0,8.33,31.36,4.61,3.21,1.33)],DARK)
    m.disc((0,11.67,-16.5),7.87,.92,ARMOR,n=32)
    m.disc((0,12.31,-16.5),7.19,.76,BLACK,n=32)
    with frame(m,(0,12.16,-.41)):
        louvres(m,8.61,14.71,13)
    for s in SIDES:
        x=s*15
        for k,z in ((-1,-17.31),(1,14.67)):
            crawler(m,s,15,z,8,20.13 if k<0 else 16.72,3.79,4)
            # Deep torsion arms bridge the raised chassis and the low tracks.
            m.box((s*10.38,7.62,z),(10.72,6.7,12.16),ARMOR,.13)
            with frame(m,(x,0,z),(0,pi if k<0 else 0,0)):
                shell(m,[(0,10.24,-8,4.66,1.33,.84),(0,11.77,-6.11,6.62,2.73,1.14),
                         (0,11.77,5.38,6.62,2.73,1.14),
                         (0,9.42,9.66,4.81,1.31,.77)],TEAM)
                if k<0:
                    with frame(m,(0,14.49,-.21)):
                        louvres(m,9.41,9.74,10)
                    m.box((0,9.58,9.71),(5.32,.41,.23),RED,.06)
                else:
                    with frame(m,(0,14.46,-.16)):
                        access(m,10.28,10.63,WHITE,False)
                        if s>0:
                            m.serial(0,.93,-1.04,'04',.81)
                        else:
                            with frame(m,(0,.93,-1.04)):
                                louvres(m,7.27,5.46,6)
                        m.box((0,.96,2.71),(8.11,.21,.76),TEAM,0)
                    lamp(m,(0,9.52,9.57),6.71)
            with frame(m,(s*20.14,8.6,z),(0,s*pi/2,0)):
                m.box((0,0,0),(13.75,6.94,1.61),DARK,.16)
                m.ram((-4.63,1.37,1.37),(4.63,-1.37,1.37),.86)
                for i in SIDES:
                    m.disc((i*4.63,-i*1.37,1.47),1.74,1.08,GRAY,'z',16)
                    m.disc((i*4.63,-i*1.37,2.11),1.09,.63,ARMOR,'z',12)
        # Narrow segmented rails frame the recessed return path.
        shell(m,[(s*6.37,11.63,-9.11,1.42,2.81,1.14),
                 (s*6.37,13.71,-6.41,1.91,5.94,1.51),
                 (s*6.17,13.71,9.16,2.11,5.94,1.51),
                 (s*6.13,13.41,19.62,2.21,5.46,1.52)],TEAM)
        with frame(m,(s*6.34,19.63,3.26)):
            access(m,3.21,17.16,GRAY,False)
        with frame(m,(s*8.12,14.11,1.31),(0,s*pi/2,0)):
            m.grille(0,0,0,14.41,6.42,11)
        m.tube([(s*9.83,10.74,-11.41),(s*10.41,10,-8.61),
                (s*10.41,9.64,6.31),(s*9.77,10.13,9.27)],.54,GRAY,10)
        m.tube([(s*8.33,11,-10.62),(s*9.71,10.96,-9.42),
                (s*9.71,10.82,6.71),(s*8.22,11.21,8.43)],.36,BLACK,10)
    # Faceted prow with a wide recessed service panel and thin observation slit.
    shell(m,[(0,14.52,8.41,6.21,4.98,1.67),(0,14.76,11.21,8.11,5.17,1.64),
             (0,14.76,23.11,8.11,5.17,1.64),(0,11.23,31.81,5.33,2.61,1.38)],ARMOR)
    with frame(m,(0,19.94,16.47)):
        access(m,12.36,11.4)
    with frame(m,(0,16.67,27.41),(.622,0,0)):
        m.box((0,0,0),(11.56,.84,7.13),TEAM,.18)
        m.box((0,.48,.41),(9.34,.81,2.61),BLACK,.18)
        m.box((0,.92,.41),(7.71,.23,1.18),GLOW,.12)
    # The entire rotating pedestal drops eight units into the open well.
    t=m.child('turret',(0,12,-16.5))
    t.disc((0,2.51,0),6.81,4.22,NAVY,n=32)
    t.disc((0,4.86,0),6.71,.89,STEEL,n=32)
    t.disc((0,5.76,0),7.16,1.14,DARK,n=32)
    for s in SIDES:
        x=s*5.73
        t.loft([(x,9,-5.73,1.21,3.61),(x,10.11,-4.11,1.83,5.62),
                (x,10.64,.16,1.91,6.54),(x,9.41,4.46,1.61,4.26),
                (x,7.77,6.12,1.15,2.12)],TEAM,22,.37)
        with frame(t,(x,13,0),(0,s*pi/2,0)):
            flange(t,0,4.24,3.57,ARMOR,28)
            flange(t,1.77,4.03,.84,WHITE,28)
            journal(t,2.18,2.91,1.14,NAVY)
            flange(t,2.86,1.62,.54,DARK,24)
        t.ram((s*5.42,5.61,4.21),(s*5.42,10.61,3.81),.71)
    p=t.child('pitch',(0,13,0))
    p.loft([(0,0,-5.61,3.17,3.11),(0,0,-3.82,4.21,4.15),
            (0,0,1.41,4.24,4.31),(0,0,5.81,3.84,3.87)],ARMOR,28,.46)
    with frame(p,(0,4.26,-.43)):
        louvres(p,5.12,6.21,7)
    # Three visible rails telescope through an open collar. Their rear ends
    # stay inside the pivot housing even with the full transport retraction.
    with frame(p,(0,0,6.31),(pi/2,0,0)):
        p.ring((0,0,0),4.33,.58,1.61,GRAY,n=28)
    for suffix,x,y in (('',0,2.25),('2',-2,-1.2),('3',2,-1.2)):
        with frame(p,(x,y,0)):
            flange(p,7.52,1.82,5.11,NAVY,20)
            journal(p,9.86,1.93,1.23,GRAY)
            flange(p,12.26,1.61,4.42,STEEL,20)
            flange(p,15.13,1.56,2.53,BLACK,20)
        slide=p.child('slide'+suffix,(x,y,0))
        lathe(slide,[(1.33,11),(1.34,22.42),(1.27,29.11),(1.21,36.94)],DARK,24)
        for i in range(6):
            a=tau*i/6
            slide.strut((1.38*cos(a),1.38*sin(a),17.31),
                        (1.29*cos(a),1.29*sin(a),32.46),.22,GRAY,n=10)
        for z in (17.11,28.21):
            flange(slide,z,1.69,1.21,ARMOR,24)
        flange(slide,33.43,1.59,2.53,TEAM,24)
        journal(slide,35.71,1.62,2.22)
        tip(slide,37.71,1.43,suffix=suffix)
    return m


if __name__=='__main__':
    for design in (anvil, breaker, pike):
        design().save(design.__name__)
