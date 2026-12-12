"""Skate surface-effect skirmisher and Osprey compound lift gunship.

Run python tools/hovercraft.py in the repository root. Each craft has
independent lift rotors and a complete azimuth, elevation and recoil hierarchy.
"""
from math import pi, cos, sin, tau
import numpy as np
from bastion import anchor_rim, frame
from models import WHITE, GRAY, ARMOR, DARK, BLACK, STEEL, TEAM, GLOW, GOLD, RED, LIGHT, NAVY
from surface import Surface
from needle import shell
from wisp import chine, foil, turbine


def swivel(m,pos,lift,w):
    """Drop or raise the trunnion clear of the body before adding its slide."""
    t=m.child('turret',pos)
    base=min(w,8.54)
    for k,r,h,col in [(0,1.12,.22,DARK),(.14,.99,.12,STEEL),(.28,1,.23,ARMOR)]:
        t.disc((0,k*lift,0),r*base,h*base,col,n=32)
    for s in (-1,1):
        x=s*.86*w
        t.box((x,lift*.66,0),(.33*w,abs(lift)*1.12,.99*w),GRAY,.24)
        t.pivot(x+.08*w*s,lift,0,.41*w,s)
    p=t.child('pitch',(0,lift,0))
    p.disc((0,0,0),.19*w,1.79*w,DARK,'x',16)
    return p


def round_model(p):
    """A row of three amber-banded ceramic bodies sits in hexagonal housings."""
    p.loft([(0,0,-10.23,1.91,1.91),(0,0,-8.64,2.27,2.27),
            (0,0,10.53,2.27,2.27),(0,0,12.14,2.14,2.14),
            (0,0,14.73,1.46,1.46)],WHITE,28,1)
    p.disc((0,0,-10.11),2.11,1.56,DARK,'z',24,taper=1.07)
    p.disc((0,0,-10.9),1.71,.23,BLACK,'z',20)
    p.disc((0,0,10.78),2.29,1.17,GOLD,'z',24,taper=.99)
    p.disc((0,0,9.94),2.31,.22,ARMOR,'z',24)
    p.loft([(0,0,13.49,1.87,1.87),(0,0,14.94,1.41,1.41),
            (0,0,16.68,.67,.67),(0,0,17.06,.29,.29)],DARK,24,1)
    p.disc((0,0,13.52),1.94,.28,STEEL,'z',24,taper=.93)


def launcher(m):
    # Two reserve cassettes flank the raised central guide. The yoke
    # carries a single center slide and staggered outboard housings.
    p=swivel(m,(0,18.84,-13.91),8.32,10.18)
    shell(p,[(0,-.81,-12.4,8.91,2.69,1.28),(0,-.83,-9.63,10.21,3.41,1.33),
             (0,-.84,2.68,10.63,3.31,1.87),(0,-1.67,8.38,9.83,1.74,1.01)],ARMOR)
    for s in (-1,0,1):
        with frame(p,(s*7.07,0 if not s else -.42,0 if not s else -1.21)):
            shell(p,[(0,0,-11.12,2.97,2.91,1.24),(0,0,-9.43,3.46,3.44,1.26),
                     (0,0,7.11,3.38,3.36,1.17),(0,0,9.22,3.12,3.06,1.17)],NAVY)
            for z in (-9.34,6.28):
                shell(p,[(0,0,z-.61,3.56,3.59,1.15),(0,0,z+.61,3.56,3.59,1.15)],DARK)
                p.box((0,3.63,z),(2.39,.29,1.32),GRAY,.09)
                for a in (-1,1):
                    p.disc((a*.74,3.82,z),.16,.19,STEEL,n=6,bevel=0)
            p.disc((0,0,9.15),3.17,1.36,ARMOR,'z',8,bevel=0)
            with frame(p,(0,0,9.88),(pi/2,0,0)):
                p.ring((0,0,0),3.24,.52,.71,WHITE,n=8,brace=True)
                p.disc((0,-.23,0),2.72,.51,BLACK,n=12,bevel=0)
            shell(p,[(0,3.16,-8.47,2.14,.37,.19),(0,3.32,-7.13,2.53,.71,.31),
                     (0,3.35,4.27,2.51,.71,.33),(0,3.2,5.43,2.19,.42,.21)],
                  WHITE if not s else TEAM)
            p.vents(0,4.04,-4.73,3.76,4.11,5)
            p.hatch(0,4.08,1.21,3.64,5.04,GRAY if not s else WHITE)
            if s:
                round_model(p)
                p.box((s*3.28,.07,2.76),(1.39,5.71,9.12),TEAM,.18)
                p.box((s*3.89,.06,4.28),(.43,4.76,4.83),WHITE,.18)
                p.box((s*4.18,.12,4.28),(.21,3.76,2.94),DARK,.15)
                for z in (-.87,1.21):
                    p.box((s*4.27,0,4.21+z),(.21,3.18,.33),STEEL,.12)
                p.pivot(s*3.45,.32,-3.94,3.05,s)
                p.strut((s*4.28,-2.27,-9.34),(s*4.28,-2.27,5.16),.26,DARK)
    d=p.child('slide',(0,0,0))
    round_model(d)
    anchor_rim(d)
    d.child('muzzle',(0,0,17.12))
    rescale(m.children[-1],.729)


def rescale(piece,factor):
    """Reuse the complete joint assembly in a smaller vehicle envelope."""
    if piece.verts:
        verts=np.asarray(piece.verts).copy()
        verts[:,:3]*=factor
        piece.verts=list(verts)
    for child in piece.children:
        child.offset*=factor
        rescale(child,factor)


def duct(m,s,x,y,z,r,number):
    """Recessed, driven lift fan with ceramic service segments around the rim."""
    x*=s
    for height,rad,width,depth,mat in [
            (-.57,.85,.22,.63,BLACK),(-.29,.97,.29,.48,ARMOR),
            (-.06,1,.25,.19,TEAM),(.016,.97,.27,.12,DARK)]:
        m.ring((x,y+r*height,z),r*rad,width*r,depth*r,mat,36)
    m.disc((x,y-.64*r,z),.77*r,.11*r,BLACK,n=32)
    fan=m.child('fan'+str(number),(x,y-.24*r,z))
    turbine(fan,r*.66,11,.215*r,s*.43)
    for i in range(3):
        a=i*tau/3+.17
        m.strut((x,y,z),(x+.78*r*cos(a),y+.045*r,z+.78*r*sin(a)),.031*r,DARK,1.41,8)
    m.disc((x,y,z),.169*r,.11*r,DARK,n=16)
    m.disc((x,y+.064*r,z),.113*r,.041*r,STEEL,n=16)
    m.disc((x,y+.089*r,z),.069*r,.044*r,GOLD,n=8)
    for j in range(6):
        start=j*tau/6+.024
        stop=(j+1)*tau/6-.024
        sections=[]
        for angle in np.linspace(start,stop,8):
            sections.append([(x+r*u*cos(angle),y+r*v,z+r*u*sin(angle)) for u,v in
                              [(.72,.031),(.72,.081),(.75,.097),(.91,.097),(.96,.061),(.96,.031)]])
        m.hull((0,0,0),sections,TEAM if j in (0,3) else WHITE)
        for a in (start+.09,stop-.09):
            m.disc((x+.84*r*cos(a),y+.102*r,z+.84*r*sin(a)),.024*r,.02*r,ARMOR,n=6,bevel=0)


def bow(m,s):
    # Bow rails have a sprung core with three independent fairings. The
    # open foredeck gives a clear view beneath the elevated cassette.
    m.loft([(s*12.14,10.33,-10.07,2.67,1.23),(s*13.71,10.09,-6.03,2.27,2.42),
            (s*10.33,8.31,7.39,1.76,1.71),(s*7.62,7.86,14.61,2.16,1.72),
            (s*4.46,7.43,18.44,2.36,1.98),(s*2.92,7.27,19.61,1.27,1.46)],DARK,20,.54)
    shell(m,[(s*12.88,11.34,-10.18,1.98,1.68,.72),(s*13.71,11.63,-6.82,2.5,2.27,.84),
             (s*12.07,10.74,-1.66,1.98,1.39,.71)],TEAM)
    shell(m,[(s*11.93,10.21,-1.44,1.79,1.74,.88),(s*10.39,9.32,6.74,1.68,1.15,.63),
             (s*9.08,8.82,10.26,1.68,.92,.41)],WHITE)
    shell(m,[(s*8.92,8.61,10.34,1.88,.97,.48),(s*7.37,8.26,14.82,2.73,1.54,.71),
             (s*4.29,7.96,18.91,2.82,1.89,.92),(s*2.81,7.41,19.91,1.46,1.21,.49)],TEAM)
    m.tube([(s*14.52,10.18,-7.13),(s*13.62,10.21,-1.46),(s*11.61,8.46,7.48),
            (s*9.36,7.99,14.42),(s*5.81,7.27,18.16)],.29,STEEL)
    with frame(m,(s*10.56,10.86,4.61),(.19,-s*.24,0)):
        m.box((0,0,0),(.76,.24,7.34),ARMOR,.12)
        m.box((0,.14,0),(.42,.14,6.69),TEAM,.12)
    with frame(m,(s*6.86,9.74,15.71),(.04,-s*.59,0)):
        m.hatch(0,0,0,3.16,4.35,GRAY)
    with frame(m,(s*13.57,13.59,-6.43),(.23,-s*.25,0)):
        m.vents(0,.06,0,3.04,3.69,5)
    m.box((s*4.06,7.43,19.38),(2.16,.94,.91),DARK,.18,(0,-s*.31,0))
    m.box((s*4.07,7.53,19.86),(1.67,.37,.24),LIGHT,.12,(0,-s*.31,0))
    duct(m,s,11.8,14.1,-13.74,4.42,1 if s<0 else 2)
    # Exhaust baffles behind each aft fan.
    shell(m,[(s*10.2,10.01,-20.42,2.51,1.92,.74),(s*11.74,10.93,-17.01,3.21,2.21,.69),
             (s*11.82,10.88,-16.39,3.91,2.11,.71)],NAVY)
    with frame(m,(s*10.26,10.13,-20.42),(0,pi,0)):
        m.grille(0,0,0,4.72,3.49,5)
    m.strut((s*5.48,9.56,-9.33),(s*11.38,10.32,-9.18),.83,ARMOR)
    m.strut((s*5.31,10.41,-16.11),(s*10.46,10.53,-17.57),1.12,DARK)


def skate():
    m=Surface()
    # Low, isolated power raft and swept central turret pedestal.
    m.loft([(0,9.34,-22.61,3.89,1.71),(0,9.48,-18.11,7.71,2.79),
            (0,9.34,-9.73,8.27,2.64),(0,9.13,-3.86,6.91,2.46),
            (0,8.68,-1.72,4.14,1.37)],ARMOR,24,.47)
    shell(m,[(0,10.22,-21.33,5.32,1.42,.87),(0,11.23,-16.2,7.61,1.52,.92),
             (0,11.18,-7.51,7.57,1.64,.89),(0,9.47,-1.28,4.51,.84,.52)],TEAM)
    with frame(m,(0,11.71,-4.31),(.37,0,0)):
        m.box((0,0,0),(9.,1.09,5.57),WHITE,.19)
        m.vents(0,.61,0,7.23,4.23,6)
    m.disc((0,7.59,17.64),1.71,6.79,ARMOR,'x',24)
    m.disc((0,7.59,17.64),1.89,3.31,GRAY,'x',24)
    m.box((0,7.66,19.38),(2.49,.91,.51),GLOW,.18)
    m.strut((0,8.78,-20.4),(0,18.82,-14.52),3.37,DARK,.76,12)
    for s in (-1,1):
        bow(m,s)
        m.ram((s*3.76,11.42,-9.84),(s*3.11,17.32,-12.64),.87)
        m.strut((s*2.23,9.76,-21.73),(s*2.29,17.68,-15.74),1.16,WHITE,.79,8)
        m.disc((s*3.18,12.25,-20.11),1.11,.62,ARMOR,'x',12)
    m.disc((0,17.46,-13.48),5.42,1.16,ARMOR,n=32)
    m.disc((0,18.29,-13.48),5.11,.74,STEEL,n=32)
    launcher(m)
    return m




def chin_mount(m):
    # Vented armored chin with a long, independent axial slide.
    p=swivel(m,(0,6.96,13.97),-4.31,6.24)
    shell(p,[(0,0,-7.36,3.24,2.71,1.01),(0,0,-3.81,4.66,3.71,1.31),
             (0,0,4.72,4.48,3.48,1.42),(0,0,9.87,3.09,2.77,1.03)],NAVY)
    for s in (-1,1):
        shell(p,[(4.08*s,0,-2.48,.61,2.77,.29),(4.23*s,.18,-1.16,1.26,3.24,.72),
                 (4.11*s,.21,5.43,1.08,3.11,.54),(3.21*s,.28,9.73,.72,2.16,.38)],TEAM)
        p.box((4.37*s,.21,4.82),(1.21,4.97,8.83),DARK,.19,rot=(0,-s*.16,0))
        for z in range(6):
            p.box((s*(5.37-.18*z),.38,1.78+z*1.07),(.39,3.77,.57),GRAY,.09,
                  rot=(.19,-s*.16,0))
        p.tube([(s*3.,-1.94,-7.41),(s*5.7,-2.33,-5.51),
                (s*5.72,-2.43,1.46),(s*4.42,-2.41,5.91)],.39,DARK)
        p.box((s*3.11,2.78,5.73),(2.11,.73,7.85),WHITE,.14,(.09,-s*.16,0))
    for z,r,h,c in [(9.46,3.09,2.71,ARMOR),(10.54,3.24,.92,WHITE),(11.16,2.97,.44,DARK)]:
        p.disc((0,0,z),r,h,c,'z',20)
    d=p.child('slide',(0,0,0))
    d.disc((0,0,16.71),1.97,14.53,DARK,'z',24)
    for z,r,h,c in [(11.96,2.32,2.49,STEEL),(13.71,2.62,1.02,ARMOR),
                    (19.13,2.7,1.41,TEAM),(20.04,2.53,.56,STEEL),
                    (22.21,2.26,3.97,ARMOR),(23.83,2.57,1.15,WHITE),
                    (24.64,2.41,.73,DARK),(25.16,2.24,.41,GRAY),
                    (25.39,1.86,.19,BLACK)]:
        d.disc((0,0,z),r,h,c,'z',24)
    for j in range(10):
        x=2.11*cos(tau*j/10)
        y=2.11*sin(tau*j/10)
        d.strut((x,y,13.75),(x,y,18.96),.37,ARMOR,n=8)
    anchor_rim(d)
    d.child('muzzle',(0,0,25.54))
    rescale(m.children[-1],.729)


def cockpit(m):
    # A single panoramic visor with armored posts. The broad overhanging
    # sill shades the lower glass and doubles as a fairing for the sensor.
    m.loft([(0,13.74,-18.78,5.44,3.29),(0,13.81,-13.11,8.72,5.61),
            (0,13.43,-6.98,10.36,8.31),(0,13.6,6.47,10.21,8.84),
            (0,13.66,15.21,8.84,6.34),(0,13.06,23.17,7.51,4.51),
            (0,12.71,26.21,5.14,2.61)],NAVY,36,.64)
    m.loft([(0,16.71,-17.21,6.16,2.61),(0,16.89,-12.46,9.16,4.21),
            (0,17.67,-4.81,10.01,5.36),(0,17.78,5.91,10.04,6.01),
            (0,17.83,13.77,10.15,5.51),(0,17.91,15.21,9.74,5.26)],WHITE,32,.59)
    glass=[(14.4,0,9.73,13.81,22.96),(19.66,0,9.07,13.53,22.4),
           (24.11,0,7.81,13.44,19.72),(27.68,0,6.54,13.43,15.61)]
    chine(m,BLACK,glass,.36,.58)
    # Straight sections follow the glazing facets from quarter lights to nose.
    for a,b in zip(glass,glass[1:]):
        m.strut((0,a[4],a[0]),(0,b[4],b[0]),.24,GRAY)
    for s in (-1,1):
        for a,b in zip(glass,glass[1:]):
            m.strut((s*.64*a[2],a[4],a[0]),(s*.64*b[2],b[4],b[0]),.21,ARMOR)
        for z,_,w,lo,hi in glass[:2]:
            h=hi-.58*(hi-lo)
            m.strut((0,hi,z),(s*.64*w,hi,z),.32,WHITE)
            m.strut((s*.64*w,hi,z),(s*w,h,z),.32,WHITE)
            m.strut((s*w,h,z),(s*w,lo,z),.32,WHITE)
        chine(m,WHITE,[(7.03,s*9.12,1.11,10.69,15.34),(16.17,s*8.44,1.54,11.28,15.16),
                       (23.12,s*7.18,1.17,10.38,14.71),(27.78,s*5.64,1.01,11.21,14.15)])
        m.box((s*8.37,13.71,22.24),(.74,1.17,3.31),DARK,.18,(.13,-.23*s,0))
        m.box((s*8.57,13.89,22.31),(.56,.53,2.79),LIGHT,.17,(.13,-.23*s,0))
    m.loft([(0,11.63,18.43,8.51,2.89),(0,12.11,24.41,7.74,3.02),
            (0,12.39,27.92,6.56,2.98),(0,12.66,29.42,4.97,2.49),
            (0,12.71,30.04,3.72,2.14)],WHITE,24,.57)
    m.loft([(0,12.64,28.77,4.56,1.82),(0,12.72,30.37,3.54,1.91),
            (0,12.79,31.16,2.99,1.29)],DARK,20,.48)
    for s in (-1,1):
        m.disc((s*1.4,12.82,31.17),.94,.39,ARMOR,'z',24)
        m.disc((s*1.4,12.82,31.39),.72,.21,GLOW,'z',24)
    # One large access plate defines the shoulder behind the glazing.
    m.loft([(0,20.8,-8.36,5.96,1.58),(0,21.86,-2.36,6.18,2.09),
            (0,22.26,8.84,6.34,1.99),(0,21.93,14.31,6.18,1.98)],TEAM,24,.48)
    m.box((0,23.96,4.41),(9.67,.59,11.66),DARK,.27)
    m.box((0,24.23,4.41),(8.96,.31,10.92),TEAM,.28)
    m.hatch(0,24.42,6.19,7.06,5.41,WHITE)
    for s in (-1,1):
        m.tube([(s*5.57,23.56,-.41),(s*5.57,24.51,.17),
                (s*5.57,24.81,7.76),(s*5.57,23.59,8.51)],.21,STEEL,8)
    with frame(m,(0,22.64,-8.81),(-.21,0,0)):
        m.box((0,0,0),(11.32,1.47,9.61),ARMOR,.18)
        m.vents(0,.77,0,9.51,8.47,10)
    m.box((0,24.49,.87),(3.43,.36,.83),ARMOR,.24)
    m.box((0,24.66,.87),(2.1,.21,.46),BLACK,.17)


def forward_lift(m,s):
    # A continuous leading edge aligns the duct, spar and quarter fairing.
    # Leave the intakes open. The wing closes only below the impellers.
    x=s*14.84
    duct(m,s,14.84,15.63,11.94,9.17,1 if s<0 else 2)
    m.loft([(s*9.64,10.82,-.24,3.16,1.92),(s*13.46,10.08,3.92,7.26,3.91),
            (s*14.61,7.19,10.51,8.16,3.12),(s*14.11,7.32,16.96,7.42,2.81),
            (s*12.09,10.63,21.51,5.03,3.75)],NAVY,24,.67)
    # The outboard cheek is cut away around the starboard or port duct.
    shell(m,[(s*17.81,11.36,2.94,2.56,2.26,1.12),(s*21.34,11.57,7.74,2.33,3.49,1.24),
             (s*22.11,11.87,12.4,2.39,3.39,.93),(s*21.01,11.46,17.38,2.48,3.16,1.41),
             (s*17.74,11.26,21.06,2.24,2.53,1.21)],TEAM)
    m.loft([(s*19.38,12.12,3.64,.51,.61),(s*23.64,12.38,8.41,.49,.91),
            (s*24.09,12.66,13.39,.56,.89),(s*23.11,12.07,17.31,.71,.79),
            (s*19.86,11.73,20.13,.48,.47)],WHITE,12,.61)
    m.box((s*24.41,12.6,11.87),(.63,1.21,2.46),ARMOR,.21)
    m.box((s*24.76,12.62,11.87),(.33,.64,1.87),LIGHT if s>0 else RED,.18)
    # Forward armored brow. Sensor windows sit under its projecting edge.
    shell(m,[(s*12.53,10.61,18.76,7.61,2.15,1.34),(s*12.06,11.27,21.51,7.42,3.18,1.26),
             (s*10.21,10.88,24.13,5.31,2.71,.91),(s*9.72,10.53,25.67,3.93,1.86,.63)],ARMOR)
    shell(m,[(s*12.43,13.16,19.84,6.94,1.21,.61),(s*11.73,14.36,21.53,7.01,1.06,.74),
             (s*9.32,12.54,25.91,4.83,.61,.43)],WHITE)
    with frame(m,(s*11.12,14.89,22.58),(.46,-.21*s,0)):
        m.box((0,0,0),(6.23,.34,3.09),DARK,.11)
        m.box((0,.24,0),(5.97,.28,2.69),TEAM,.11)
        for dx in (-2.38,2.38):
            m.disc((dx,.41,0),.23,.21,STEEL,n=6,bevel=0)
    m.box((s*10.64,10.83,25.36),(5.72,2.52,1.08),DARK,.18)
    m.box((s*10.64,10.97,25.95),(4.81,1.32,.33),BLACK,.14)
    m.box((s*10.67,11.06,26.14),(3.16,.71,.23),GLOW,.14)
    # Underslung runners and landing legs clear the rotating chin mount.
    for z in (7.69,17.24):
        m.ram((s*10.61,2.08,z),(s*12.34,6.42,z-1.71),.58)
    m.box((s*10.58,1.64,12.36),(2.93,1.61,15.21),ARMOR,.18)
    m.box((s*10.54,.66,12.36),(2.41,.99,14.26),BLACK,.14)
    # Sweep the trailing edge into the tail's structural spine.
    foil(m,s,ARMOR,[(4.67,12.6,7.28,-11.64,5.87),(11.79,12.73,4.27,-3.11,4.74),
                    (19.71,12.7,5.41,.36,2.49)])
    foil(m,s,TEAM,[(5.12,14.19,7.45,-9.01,4.26),(11.92,14.06,4.26,-3.27,2.81),
                   (20.37,13.62,5.23,.19,1.44)])
    with frame(m,(s*11.94,15.43,.73),(.08,-.38*s,-.08*s)):
        m.vents(0,.23,0,5.92,4.19,6)


def rear_lift(m,s):
    # A second bank in the tail trims the heavy nose. Its two miniature
    # cassettes share the forward intake liner and counter-rotate in pairs.
    x=s*8.72
    duct(m,s,8.72,12.93,-34.54,5.21,3 if s<0 else 4)
    m.loft([(x,7.26,-39.16,1.48,1.66),(x,6.36,-35.93,4.71,2.98),
            (x,6.16,-33.77,4.83,3.06),(x,7.81,-29.67,3.24,1.77)],DARK,20,.77)
    m.ring((x,4.67,-34.54),4.23,.87,1.53,GRAY,32)
    m.ring((x,4.14,-34.54),3.59,.46,1.61,DARK,32)
    m.disc((x,3.54,-34.54),2.99,.36,BLACK,n=24)
    foil(m,s,ARMOR,[(2.71,9.24,-27.64,-41.97,5.43),(6.71,8.86,-29.41,-39.68,3.14),
                    (14.11,8.61,-31.61,-37.78,1.67),(17.55,8.81,-32.87,-36.86,.71)])
    foil(m,s,TEAM,[(12.49,9.24,-31.11,-37.87,1.81),(17.73,9.01,-32.76,-36.82,.84)])
    foil(m,s,WHITE,[(16.27,9.38,-32.42,-37.13,.89),(17.01,9.3,-32.78,-36.96,.79)])
    m.strut((s*5.21,9.91,-25.45),(x,10.13,-30.91),1.09,GRAY,.81,10)
    m.strut((s*3.41,10.18,-40.61),(x,10.41,-38.7),.83,ARMOR,.91,8)


def fuselage(m):
    # Deep tapering torque box linking the two lift stations. The white
    # top and continuous blue shoulders are legible from either side.
    m.loft([(0,9.11,-42.79,1.42,1.72),(0,9.47,-38.91,4.36,3.68),
            (0,9.47,-31.63,4.68,3.47),(0,10.33,-19.46,6.56,4.43),
            (0,10.62,-6.32,8.26,5.84),(0,10.56,5.31,8.07,6.81)],ARMOR,28,.46)
    shell(m,[(0,11.86,-40.12,3.13,1.13,.53),(0,12.36,-29.27,4.91,1.52,.83),
             (0,13.74,-18.08,6.44,2.26,1.43),(0,14.76,-6.27,7.82,2.61,1.39),
             (0,15.01,4.41,7.14,2.46,1.08)],WHITE)
    for s in (-1,1):
        shell(m,[(s*4.26,10.91,-28.71,1.08,1.66,.67),
                 (s*6.33,11.67,-20.04,1.32,2.31,.69),
                 (s*7.34,12.12,-7.22,1.73,2.91,.89),
                 (s*8.09,12.47,-4.16,1.33,2.21,.72)],TEAM)
        m.tube([(s*5.04,8.87,-25.42),(s*5.87,8.23,-20.66),
                (s*7.14,8.11,-11.49),(s*7.86,9.66,-5.23)],.41,DARK,8)
        with frame(m,(s*7.74,11.66,-14.96),(.12,.09*s,-s*pi/2)):
            m.hatch(0,.12,0,3.68,6.31,GRAY)
    with frame(m,(0,16.36,-13.71),(-.11,0,0)):
        m.box((0,.14,0),(9.93,.48,9.13),ARMOR,.17)
        m.vents(0,.43,0,8.91,7.81,10)
    with frame(m,(0,15.41,-21.96),(-.18,0,0)):
        m.hatch(0,.07,0,7.81,5.53,TEAM)
    # Vertical rudder on the common spine.
    foil(m,1,ARMOR,[(11.73,0,-24.53,-41.41,3.43),(16.31,0,-29.41,-40.82,2.46),
                    (24.43,0,-35.43,-41.86,1.17)],True)
    foil(m,1,TEAM,[(13.91,0,-27.68,-37.98,3.14),(19.37,0,-31.86,-38.61,2.52),
                   (24.53,0,-35.41,-39.84,1.46)],True)
    foil(m,1,WHITE,[(21.31,0,-33.36,-41.36,2.21),(22.33,0,-34.08,-41.39,2.02)],True)
    m.box((0,24.22,-41.16),(1.18,.77,1.71),RED,.16)


def osprey():
    m=Surface()
    # The two flight decks share their pressurized crew module. Seat
    # it between the forward lift wells with clearance beneath the sill.
    cockpit(m)
    rescale(m,.709)
    for v in m.verts:
        v[:3]+=(0,3.42,8.64)
    fuselage(m)
    for s in (-1,1):
        forward_lift(m,s)
        rear_lift(m,s)
    chin_mount(m)
    return m


if __name__=='__main__':
    skate().save('skate')
    osprey().save('osprey')
