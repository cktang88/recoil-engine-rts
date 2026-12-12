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


def tip(slide,z,r,glow=False):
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
    # The simplifier needs the inner circumference too on the widest emitters.
    if r*.96>4:
        ring=[i for i,v in enumerate(slide.verts)
              if v[2]>z-.002 and v[0]*v[0]+v[1]*v[1]<16]
        for axis in (0,1):
            slide.lod_anchors.extend((min(ring,key=lambda i:slide.verts[i][axis]),
                                      max(ring,key=lambda i:slide.verts[i][axis])))
    anchor_rim(slide)
    slide.child("muzzle",(0,0,z+.09))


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


def anvil():
    """Low chevron armor. The shallow gun slot divides two continuous cheek plates."""
    m=Surface()
    shell(m,[(0,10,-30,15,4,2),(0,10,-24,22,7,4),
             (0,10,19,23,7,4),(0,10,34,10,3,1.6)],DARK)
    shell(m,[(0,15,-32,20,1.7,1),(0,15,-22,26,2.6,1.4),
             (0,15,17,26,2.6,1.8),(0,13,29,22,2.3,1.8),
             (0,11,35,11,1.8,1.2)],ARMOR)
    # Side skirts taper at both ends over the continuous running gear.
    for s in SIDES:
        crawler(m,s,19.6,0,11,61,5.65,8)
        shell(m,[(s*24,11,-30,1,2,.71),(s*25,11,-22,4.61,7,2.75),
                 (s*25,11,16,4.61,7,2.75),(s*24,11,26,2.73,5,1.71)],BLACK)
        for z1,z2 in [(-26,-10),(-9.66,5.66),(6,22)]:
            shell(m,[(s*27.12,10.92,z1,2.61,5.21,1.1),
                     (s*27.23,10.81,z1+2,3.32,6.47,2.39),
                     (s*27.23,10.81,z2-1.1,3.32,6.47,2.39),
                     (s*27.12,10.92,z2,2.61,5.21,1.1)],NAVY)
            with frame(m,(s*30.39,10.81,(z1+z2)*.5),(0,0,-s*pi/2)):
                if z1<0 and z2>0:
                    louvres(m,7.12,12.41,10)
                else:
                    access(m,7.48,11.81,GRAY,False)
            m.disc((s*30.51,11,z1+1.41),.89,.56,DARK,'x',12,bevel=0)
            m.disc((s*30.74,11,z1+1.41),.61,.37,STEEL,'x',6,bevel=0)
        # Glacis overhangs both tracks, presenting a broad armored beak.
        shell(m,[(s*19,15,-30,6,1.61,.74),(s*20,15.86,-18,7.55,2.65,1.21),
                 (s*20,15.86,13,7.55,2.65,1.21),(s*19,13.36,28,7.6,2.61,1.37),
                 (s*18.1,12.41,32,6.28,2.39,1.22)],TEAM)
        with frame(m,(s*20.01,18.63,2.91)):
            access(m,11.77,19.04,GRAY,False)
        with frame(m,(s*19.85,17.16,20.86),(.167,-s*.062,0)):
            access(m,11.8,14.67,WHITE,False)
            if s==1:
                m.serial(0,1.16,-1.54,'17',.78)
            else:
                with frame(m,(0,1.03,-1.54)):
                    louvres(m,8.41,6.96,8)
            for z in (3.46,4.73):
                m.box((0,1.04,z),(9.71,.14,.68),TEAM,0)
        with frame(m,(s*19.17,11.67,32.03),(.03,-s*.09,0)):
            lamp(m,(0,0,0),8.13)
        # Two wide intersecting planes leave an optically dark recess between them.
        shell(m,[(s*7.36,16.46,13,7.33,2.52,1.12),
                 (s*7.36,15.08,23,7.33,2.51,1.12),
                 (s*7.2,11.77,34,7.17,2.29,1.21),
                 (s*5.86,10.6,36.21,5.71,1.49,.79)],NAVY)
        with frame(m,(s*6.01,18.41,18.82),(.134,0,0)):
            louvres(m,10.87,8.71,8)
        with frame(m,(s*9.91,16.02,27.96),(.306,-s*.19,0)):
            m.box((0,0,0),(5.81,1.25,7.61),ARMOR,.15)
            m.box((0,.52,1.93),(4.45,1,2.71),BLACK,.16)
            m.box((0,1,2.24),(3.72,.41,1.82),GLOW,.09)
        with frame(m,(s*6.16,9.13,36.12)):
            m.tube([(-1.4,0,-1),(-1.4,-.2,1.16),(-.96,-1.92,1.16),
                    (.96,-1.92,1.16),(1.4,-.2,1.16),(1.4,0,-1)],.39,GOLD,10)
        with frame(m,(s*17.52,18,-25.7),(-.13,0,0)):
            m.vents(0,0,0,12.57,8.69,8)
        with frame(m,(s*11,12,-30),(0,pi,0)):
            m.grille(0,0,.25,15,5.33,11)
            m.box((3,2.77,.91),(6,.65,.65),RED,.11)
    t=turntable(m,19.9,-3,16.82)
    t.box((0,3.8,-5),(40,6.71,31),DARK,.21,slope=.85)
    t.box((0,5.74,-16.07),(35.81,6.82,13.76),NAVY,.17,lean=.8)
    # Secondary castings sit under the turret perimeter to expose a shadow seam.
    for s in SIDES:
        shell(t,[(s*14,5,-20,4.8,2,1.47),(s*14.76,5,-11,10.21,4.72,3.4),
                 (s*13.23,5,3,9.59,4.33,3.24),(s*8.72,3.77,19,3.68,1.56,.71)],DARK)
        shell(t,[(s*13,7.45,-18,6.84,3.23,1.45),(s*14.71,7.42,-11,11.46,4.36,3.5),
                 (s*13.71,6.61,3,10.93,4.51,3.63),
                 (s*9.32,4.92,17,4.21,2.46,1.68),(s*8,4.12,21,2.81,1.24,.74)],TEAM)
        # A solid sloped shoulder, heavy recessed applique and single recovery eye.
        shell(t,[(s*10.81,10.21,-12,6.12,1.66,1.2),
                 (s*12.62,9.12,1,7.04,2.49,1.84),
                 (s*8.71,6.79,14,2.64,1.37,.78)],GRAY)
        with frame(t,(s*11.86,10.6,6.14),(.23,-s*.266,0)):
            access(t,9.46,13.41)
            for x in SIDES:
                t.box((x*2.96,.94,-2.06),(.36,.26,4.13),ARMOR,.055)
            t.box((0,.92,4.53),(6.81,.18,.54),TEAM,.04)
        with frame(t,(s*19.66,11.05,-5.92),(.031,s*.14,-s*.22)):
            louvres(t,5.42,10.34,10)
        with frame(t,(s*19.78,8.39,7.5),(.02,-s*.54,-s*.36)):
            t.box((0,0,0),(1.4,2.04,6.22),ARMOR,.11)
            t.tube([(0,.16,-2),(0,1.84,-1.61),(0,1.84,1.61),(0,.16,2)],.31,STEEL,10)
        with frame(t,(s*8.67,5.58,-22.41),(0,pi,0)):
            t.grille(0,0,.54,13.76,3.36,11)
        t.tube([(s*13.5,7,-21.65),(s*13.5,7,-25.58),
                (s*13.5,3.1,-25.58),(s*13.5,3.1,-21.65)],.24,ARMOR,8)
    # Crew hatch, panoramic sight and offset radio whip indicate crew scale.
    t.disc((-9.92,11.6,-5.88),4.48,.85,DARK,n=32)
    t.disc((-9.92,12.09,-5.88),3.96,.52,WHITE,n=32)
    t.tube([(-11,12.25,-5),(-11,12.96,-5),(-8.74,12.96,-5),
            (-8.74,12.25,-5)],.2,STEEL,8)
    t.disc((10,11.44,-6.15),3.44,.94,DARK,n=24)
    t.box((10,12.42,-5.42),(6.64,2.85,5.46),BLACK,.18)
    t.box((10,12.7,-3.01),(5.81,1.52,1.33),GLOW,.15)
    t.box((10,13.66,-5.46),(6.95,1.14,6.34),WHITE,.16)
    t.strut((-14.21,8,-16.62),(-14.81,17.1,-18.26),.29,STEEL,.32,10,brace=True)
    p=t.child("pitch",(0,5.36,8))
    p.loft([(0,0,-4,4,4),(0,0,3,6.35,6.17),(0,0,12,5.72,5.51),
            (0,0,19,5.65,4.55),(0,0,27,4.22,4.35)],ARMOR,28,.44)
    with frame(p,(0,5.59,11),(.11,0,0)):
        louvres(p,7.74,11.52,9)
    for k in SIDES:
        with frame(p,(5.27*k,.38,18.33),(0,-k*.092,-k*pi/2)):
            access(p,5.21,14,WHITE,False)
        p.strut((2.31*k,4.46,15),(2.12*k,3.87,26.4),.26,STEEL,n=10)
    journal(p,27.06,5.03,3.24)
    flange(p,29.56,4.51,2.35,BLACK,28)
    slide=p.child("slide",(0,0,0))
    lathe(slide,[(3.89,27),(3.76,33),(3.64,44),(3.58,53)],DARK,32)
    for j in range(12):
        a=tau*j/12
        slide.strut((3.78*cos(a),3.78*sin(a),31),(3.56*cos(a),3.56*sin(a),49),.25,ARMOR,n=8)
    journal(slide,34.11,4.21,2.25,STEEL)
    journal(slide,47.76,4.24,2.43)
    shell(slide,[(0,0,48,4.11,4.12,1.67),(0,0,51,6.21,5.84,1.59),
                 (0,0,61,5.56,5.47,1.54)],ARMOR)
    for k in SIDES:
        with frame(slide,(k*5.89,0,55.61),(0,-k*.064,-k*pi/2)):
            slide.box((0,0,0),(7.71,.5,9.61),GRAY,.11)
            for z in (-2.91,0,2.91):
                slide.box((0,.24,z),(6.56,.31,1.86),BLACK,.06,(0,.21,0))
    flange(slide,61.73,5.49,2.22,BLACK,28)
    tip(slide,64.46,4.98)
    return m


def breaker():
    """Rear-pivot siege carriage with an open cradle and paired recuperators."""
    m=Surface()
    # The drive runs under a long flat service deck. Keep the top of the deck
    # below the swing of the breech even as the mount traverses a full circle.
    shell(m,[(0,11,-39,16,4,2),(0,11,-29,21,7,3),
             (0,11,17,22,6,3),(0,9.5,35,14,4,2)],DARK)
    shell(m,[(0,16,-39,17,2,1),(0,17,-29,23,2,1),
             (0,17,18,23,2,1),(0,13,35,14,2,1)],ARMOR)
    for s in SIDES:
        x=s*25
        for k in SIDES:
            # Short bogies allow a cut-through between the drive modules.
            z=20*k
            crawler(m,s,25,z,14,37,6.13,5)
            with frame(m,(x,0,z),(0,pi if k<0 else 0,0)):
                shell(m,[(0,15.2,-17,7.33,1.14,.75),(0,16,-12,8.38,2.12,.93),
                         (0,16,12,8.31,2.12,.93),(0,13.61,19,7.51,1.11,.65)],NAVY)
                if k<0:
                    m.vents(0,18.13,4,10.74,12,13)
                    m.box((0,14.23,18.92),(9.74,.62,.49),RED,.09)
                else:
                    lamp(m,(0,13.56,19),9)
            with frame(m,(s*32,8.47,z),(0,s*pi/2,0)):
                m.box((0,0,0),(26,9.27,2.41),ARMOR,.13)
                m.box((0,0,1.21),(23.38,7.63,1.03),DARK,.12)
                m.ram((-8,1.73,1.72),(8,-1.73,1.72),1.26)
                for dx in SIDES:
                    m.disc((8*dx,-1.73*dx,2.32),2.11,1.73,GRAY,'z',16)
                    m.disc((8*dx,-1.73*dx,3.18),1.12,.81,STEEL,'z',12)
        with frame(m,(s*28.3,18.33,20)):
            access(m,8.12,20,WHITE)
            m.box((0,.77,5.81),(6.74,.23,1.61),TEAM,0)
        with frame(m,(s*27.51,18.21,5.86)):
            louvres(m,9.75,6.85,7)
        # Stowed arm and anchor shoe fold rearward clear of the tracks.
        with frame(m,(s*32,11,-1),(0,-s*.16,0)):
            m.box((0,1,-12),(6.52,5.6,29),ARMOR,.19)
            with frame(m,(0,3.91,-13.66)):
                access(m,5.21,18,GRAY,False)
                m.box((0,.51,6.61),(4.11,.15,1.62),GOLD,0)
            m.disc((.9*s,1,0),4.82,7,GRAY,'x',22)
            m.disc((4.53*s,1,0),3.36,.9,NAVY,'x',18)
            m.disc((5.05*s,1,0),1.63,.54,STEEL,'x',16)
            m.ram((3.37*s,1.41,-4),(3.37*s,-1.33,-27),1.29)
            shell(m,[(0,-3,-42,4.39,3.44,1.41),(0,-2,-38,4.29,3.44,1.41),
                     (0,1,-28,3.21,3.42,1.41),(0,1,-25,3.21,3.42,1.41)],NAVY)
            with frame(m,(0,-1.61,-41),(.31,0,0)):
                m.box((0,0,0),(11.62,14.72,2.29),DARK,.12)
                for dx in (-4.2,0,4.2):
                    m.box((dx,0,.84),(1.12,14.14,2.14),GRAY,.07)
        with frame(m,(9.42*s,10.61,-39),(0,pi,0)):
            m.grille(0,0,0,12.1,6.11,11)
    # Offset operator compartment on the starboard bow opposite the power unit.
    with frame(m,(12.74,17,24)):
        shell(m,[(0,4,-14,8.32,5.93,2),(0,5,-9,10.39,7.22,2.83),
                 (0,4.21,5,10.39,6.91,2),(0,2,12,9.32,5,2)],TEAM)
        with frame(m,(0,7.51,8.61),(-.52,0,0)):
            m.box((0,0,0),(19,4.37,5.83),BLACK,.14)
            m.box((0,.12,2.91),(17.4,3.19,.77),GLOW,.19)
            for i in SIDES:
                m.box((4.82*i,0,3.45),(.54,4.21,.47),ARMOR,0)
        m.box((0,11.95,-3),(19,1.21,18),WHITE,.14,(.079,0,0))
        m.disc((1.67,12.54,-4.72),4.23,1.01,ARMOR,n=24)
        m.disc((1.67,13.11,-4.72),3.51,.35,NAVY,n=20)
        m.serial(1.67,13.4,-4.72,'04',.58)
        with frame(m,(-4.52,12.72,-4.72),(.06,0,0)):
            louvres(m,3.89,8.66,8)
        with frame(m,(0,1.92,11.83)):
            m.grille(0,0,0,16.86,4,13)
        m.strut((-6,12.51,-8),(-6,19.12,-10),.23,STEEL,.46,8,brace=True)
        with frame(m,(10,4,0),(0,pi/2,0)):
            for dz in (-4,4):
                m.strut((dz,-3.41,1.74),(dz,8.1,1.74),.27,GOLD,n=8)
            for dy in (-3,-.4,2.2,4.8,7.4):
                m.strut((-4,dy,1.74),(4,dy,1.74),.25,GRAY,n=8)
    with frame(m,(-14.61,17.89,22.5)):
        m.box((0,1,0),(22.44,7.51,28.67),NAVY,.1)
        m.vents(0,4.92,.11,18.24,22,13)
        m.grille(0,.72,14.36,16.61,4.22,14)
        for s in SIDES:
            m.strut((s*8.41,4.9,-11.78),(s*8.41,4.9,11.78),.33,GRAY,n=10)
    t=turntable(m,20.5,-14,19.64)
    t.disc((0,1.5,0),18.21,3.1,GRAY,n=40)
    t.disc((0,3,0),16.81,1.8,ARMOR,n=40)
    for s in SIDES:
        # Rear journals, modeled as one large rotating drum between elevated
        # cheeks. The exposed axles read even with the gun viewed in profile.
        x=s*14
        shell(t,[(x,6,-16,4,3,2),(x,11,-9,6.44,8.54,2.36),
                 (x,11,7,6.44,8.54,2.36),(x,6,15,4.22,3.24,1.81)],DARK)
        with frame(t,(x,17,0),(0,s*pi/2,0)):
            flange(t,-2,9.74,11,ARMOR,36)
            flange(t,2.3,13.4,7.96,TEAM,40)
            flange(t,5.76,13.56,1.13,DARK,40)
            flange(t,-1.59,13.51,.76,GRAY,40)
            lathe(t,[(12.77,6.26),(12.48,7.19),(10.84,8.71),(8,9.96),
                     (4.86,10.24)],WHITE,40)
            with frame(t,(0,0,9.87),(pi/2,0,0)):
                t.ring((0,0,0),8.49,1.63,.42,DARK,n=32)
                t.ring((0,.22,0),8.22,.71,.36,TEAM,n=32)
            flange(t,10.36,5.1,.76,BLACK,28)
            flange(t,10.92,4.35,.71,GRAY,28)
            flange(t,11.43,2.63,.43,ARMOR,24)
            for j in range(12):
                a=tau*j/12
                t.disc((6.25*cos(a),6.25*sin(a),10.31),.32,.49,ARMOR,'z',8,bevel=0)
                t.disc((11*cos(a),11*sin(a),8.64),.44,.52,STEEL,'z',6,bevel=0)
            t.tube([(-8,7,6.36),(-5,9,8.18),(5,9,8.18),(8,7,6.36)],.44,ARMOR,12)
        t.ram((s*18,5,13.36),(s*18,13.7,7.23),1.94)
    p=t.child('pitch',(0,17,0))
    # Open saddle behind the journals and a circular breech with two hinge lugs.
    lathe(p,[(6.82,-18),(7.26,-12),(7.26,1),(6.84,11),(6.11,23)],ARMOR,32)
    flange(p,-17.23,7.9,4.52,GRAY,32)
    flange(p,-19.52,6.95,.83,DARK,32)
    flange(p,-20.17,5.53,.74,BLACK,32)
    for s in SIDES:
        p.box((s*6.22,0,-17.32),(2.79,8.36,6.79),ARMOR,.12)
        # Hydraulic recuperators with the polished length carried by the slide.
        with frame(p,(s*7.1,3.47,0)):
            flange(p,11.5,2.67,32.76,DARK,24)
            flange(p,10,2.81,26.52,GRAY,24)
            for q in (1.52,17.62):
                journal(p,q,3,1.68,ARMOR)
            flange(p,24.44,2.73,2.74,GOLD,24)
        p.tube([(s*6.37,3.26,-3.81),(s*6.17,6.67,-4.72),
                (s*3.94,8,-1.4),(s*3.62,6.41,9)],.62,BLACK,12)
    with frame(p,(0,7.11,8.21),(.041,0,0)):
        access(p,9.21,19.41,WHITE,False)
        louvres(p,6.82,14.84,12)
    flange(p,15,7.12,17.4,NAVY,32)
    journal(p,23.47,7.43,2.82)
    flange(p,25.11,6.93,1.72,BLACK,32)
    slide=p.child('slide',(0,0,0))
    for s in SIDES:
        with frame(slide,(s*7.1,3.47,0)):
            flange(slide,30,1.53,17.42,STEEL,24)
            flange(slide,38,2.04,3.71,ARMOR,24)
        slide.strut((s*7.1,3.47,38),(s*3.47,1.61,38),1.78,NAVY,n=12)
    lathe(slide,[(5.97,21),(5.97,38),(5.81,45),(4.91,76)],BLACK,32)
    lathe(slide,[(6.14,41),(6.32,43),(5.79,59),(5.41,61)],ARMOR,32)
    for i in range(10):
        a=tau*i/10
        with frame(slide,(0,0,0),(0,0,a)):
            slide.box((0,6.01,51.1),(3.42,.82,17.76),GRAY,.16,(.034,0,0))
            slide.box((0,6.43,51.1),(1.04,.16,13.71),DARK,.12,(.034,0,0))
    for i in range(16):
        a=tau*i/16
        slide.strut((5.19*cos(a),5.19*sin(a),63),(4.98*cos(a),4.98*sin(a),74),
                    .31,ARMOR,n=8)
    journal(slide,38,6.56,4.61,ARMOR)
    journal(slide,62,6.21,3.71,NAVY)
    flange(slide,74,5.71,3.28,DARK,28)
    # Wide interrupted muzzle shroud on the long tapered tube.
    flange(slide,79.66,5.62,10.22,BLACK,32)
    for j in range(3):
        flange(slide,76.71+j*3.43,6.82,1.62,ARMOR,32)
    for s in SIDES:
        slide.box((0,s*5.71,80.11),(6.55,1.43,8.16),ARMOR,.14)
    tip(slide,87.41,4.98)
    return m


def pike():
    """Single-seat pursuit dart. The rail carriage sits aft of a tapered prow."""
    m=Surface()
    m.loft([(0,5,-19,4.12,2),(0,5.6,-15,6.61,3.22),(0,5.4,-2,6.74,3.12),
            (0,4.41,11,5.21,2.93),(0,4.62,20,1.56,1.64)],DARK,28,.47)
    for s in SIDES:
        crawler(m,s,6.8,-1,4.2,33,2.9,7)
        # The shortened track guards lift towards the exposed tail pipes.
        shell(m,[(s*6.92,8.1,-19.1,2.23,1,.52),(s*6.92,8.1,-14,2.42,1.67,.92),
                 (s*6.8,7.3,3,2.42,1.04,.51),(s*6.8,6.89,14.77,2.34,.47,.31)],ARMOR)
        m.loft([(s*6.92,9,-19.71,1.93,1.41),(s*7.39,9.11,-13.61,2.47,2.2),
                (s*7.32,8.67,-7,2.59,1.83),(s*7.1,8.01,4,2.27,1.24),
                (s*6.11,7.11,13,1.67,.46)],TEAM,24,.71)
        # Radiators swept into the tail. Match the leading shoulders with a
        # darker protective border on the aft half of each nacelle.
        with frame(m,(s*7.12,10.99,-12.36),(.063,0,0)):
            louvres(m,3.47,7.29,8)
        with frame(m,(s*7.18,9.78,-.46),(.13,-s*.043,0)):
            access(m,3.59,9.84,GRAY,False)
            m.box((0,.32,1.81),(2.66,.14,.64),TEAM,0)
            m.box((0,.32,2.62),(2.66,.14,.29),TEAM,0)
        with frame(m,(s*6.8,8.56,8.45),(.19,-s*.115,0)):
            access(m,3.61,7.91,WHITE,False)
            m.box((0,.39,0),(.72,.43,5.13),ARMOR,.11)
        with frame(m,(s*6.92,8.53,-18.91),(0,pi,0)):
            flange(m,.48,2.15,2.11,DARK,22)
            flange(m,1.46,1.95,1.87,STEEL,22)
            flange(m,2.32,1.67,.52,BLACK,22)
            flange(m,2.59,1.21,.36,ARMOR,22)
        # Rear stabilizers give a very different side profile from the Anvil.
        m.loft([(s*9.41,11.37,-19.32,.29,1.84),(s*9.21,10.26,-16,.43,2.98),
                (s*8.84,10.41,-12,.55,2.11),(s*8.68,9.82,-6,.48,.75)],NAVY,16,.47)
        m.tube([(s*8.55,9.6,-16),(s*8.67,8.87,-10),
                (s*9.43,7.31,-5),(s*9.13,6.33,3)],.29,STEEL,10)
        with frame(m,(s*9.14,6.74,.14),(.02,0,-s*pi/2)):
            louvres(m,3.71,9.71,10)
        with frame(m,(s*6.8,7.05,14.31),(.2,-s*.18,0)):
            lamp(m,(0,0,0),3.63)
    # Continuous nose skin over the centre in a contrasting ceramic.
    m.loft([(0,8.21,-9,4.75,1.4),(0,8.72,-1,5.76,2.29),
            (0,7.71,10,4.25,2.85),(0,6.38,17,2.83,2.01),
            (0,5.95,22,1.18,.72)],WHITE,32,.63)
    m.loft([(0,5.74,15,3.63,1.86),(0,5.44,20,2.01,1.31),
            (0,5.55,23,1.04,.71)],ARMOR,24,.57)
    m.loft([(0,10,-1,2.42,1.26),(0,10.21,3,2.59,1.81),
            (0,9.11,10.31,1.98,1.81),(0,8.74,12.87,1.08,.65)],DARK,28,.7)
    m.loft([(0,10.7,.53,1.82,1.08),(0,10.74,4.11,2.11,1.44),
            (0,9.71,9.36,1.71,1.37),(0,9.33,11.1,.87,.52)],GLOW,28,.7)
    with frame(m,(0,8.91,15.97),(.343,0,0)):
        access(m,4.61,6.21,TEAM,False)
        m.box((0,.51,-.37),(2.91,.41,2.41),ARMOR,.14)
        m.box((0,.79,-.31),(1.84,.16,1.41),GLOW,.13)
        m.box((0,.48,1.32),(2.77,.19,.48),WHITE,0)
    for k in SIDES:
        m.tube([(k*3.42,10.21,1.63),(k*3.86,10.77,3.71),
                (k*3.36,10.42,8.61),(k*2.65,9.36,12.41)],.16,ARMOR,8)
    m.vents(0,8.65,-15.31,6.37,5.94,7)
    m.disc((0,9.43,-6.92),4.74,3.12,ARMOR,n=28)
    t=turntable(m,11.63,-6.92,5.04)
    t.disc((0,.94,0),5.26,1.26,DARK,n=28)
    # A cantilevered emitter on one side, a thin tracking camera on the other.
    t.loft([(-2.63,2.69,-6.32,1.49,1.31),(-3.13,3.13,-3.81,2.31,2.56),
            (-3.16,3.42,0,2.47,2.87),(-2.9,3.53,3.68,1.68,1.38)],TEAM,24,.52)
    with frame(t,(-3.42,5.92,-.87)):
        access(t,3.74,6.13,WHITE,False)
        t.serial(0,.45,-.24,'01',.32)
    t.disc((-5.21,3.41,0),2.37,1.04,ARMOR,'x',24)
    t.disc((-5.81,3.41,0),1.67,.42,GRAY,'x',18)
    t.disc((-6.1,3.41,0),1.13,.31,DARK,'x',16)
    t.loft([(3.51,1.41,-5.71,1.26,.71),(3.82,2.11,-3.61,1.42,1.81),
            (4.38,3.41,0,1.32,2.81),(4.38,4.81,1.81,1.21,1.44)],NAVY,20,.42)
    with frame(t,(4.37,5.21,1.12)):
        flange(t,0,1.43,3.48,WHITE,18)
        flange(t,1.96,1.46,.93,ARMOR,18)
        flange(t,2.42,1.25,.34,BLACK,18)
        flange(t,2.61,.98,.26,GLOW,18)
        t.ellipsoid((0,0,2.68),(.82,.82,.28),GLOW,n=16,rings=8)
    p=t.child('pitch',(.73,5.11,0))
    # Twin ceramic rails framed by a darker core. Leave daylight around the
    # suspended lower return cable instead of filling the entire silhouette.
    p.loft([(0,0,-9,1.61,1.51),(0,0,-6,2.64,2.27),(0,0,1,2.71,2.62),
            (0,0,8,2.44,2.31),(0,0,13,2,1.87)],ARMOR,24,.41)
    with frame(p,(0,2.48,-1.73)):
        louvres(p,3.62,7.71,7)
    with frame(p,(0,2.33,7.14),(.061,0,0)):
        access(p,4.71,8,TEAM,False)
        for z in (1.16,2.29):
            p.box((0,.49,z),(3.62,.16,.63),WHITE,0)
    for k in SIDES:
        shell(p,[(k*2.57,0,5,.68,1.61,.39),(k*2.81,0,11,1.14,2.06,.58),
                 (k*2.39,0,26,.81,1.69,.41),(k*2.05,0,30,.67,1.41,.33)],DARK)
        shell(p,[(k*2.77,0,7,.51,1.32,.31),(k*3.26,0,12,1.09,1.92,.47),
                 (k*2.84,0,22,.84,1.56,.41),(k*2.81,0,25,.54,1.26,.33)],WHITE)
        with frame(p,(k*3.62,0,10.82),(0,k*.14,-k*pi/2)):
            louvres(p,3.18,6.67,6)
        p.strut((k*3.08,1.87,13.21),(k*2.83,1.44,23.48),.22,STEEL,n=10)
        p.tube([(k*1.36,-1.41,8.72),(k*1.6,-2.69,13.24),
                (k*1.52,-2.96,21.83),(k*1.51,-1.67,27.54)],.29,BLACK,10)
        p.box((k*2.56,0,26.42),(.94,2.81,1.23),GOLD,.09)
    flange(p,16.39,1.77,12.51,DARK,24)
    for j in range(5):
        flange(p,13.42+j*2.12,1.96,.91,GRAY,20)
    slide=p.child("slide",(0,0,0))
    flange(slide,26.11,1.77,12.93,BLACK,24)
    journal(slide,30.13,2.42,1.81,STEEL)
    slide.box((0,0,34.31),(5.22,4.81,8.51),ARMOR,.19)
    for k in SIDES:
        with frame(slide,(k*2.47,0,34.33),(0,0,-k*pi/2)):
            louvres(slide,2.73,5.56,4)
    flange(slide,38.86,2.42,1.72,DARK,24)
    tip(slide,40.77,2.36,True)
    return m


if __name__=='__main__':
    for design in (anvil, breaker, pike):
        design().save(design.__name__)
