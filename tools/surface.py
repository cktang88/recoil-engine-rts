"""Curved S3O surfaces, with continuous normals and longitudinal UVs.

Use Surface as the root piece. Its children inherit all the same mesh methods.
Dimensions are game units. Rotations are radians, applied around X, Y and Z.
"""
import numpy as np
if __package__:
    from .models import Piece, rotation
else:
    from models import Piece, rotation


def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)


def curve(rows, steps=3):
    """Monotone cubic Hermite interpolation keeps tapering tips from folding."""
    rows=np.asarray(rows,dtype=float)
    delta=np.diff(rows,axis=0)
    a,b=delta[:-1],delta[1:]
    tangents=np.zeros_like(rows)
    tangents[0],tangents[-1]=delta[0],delta[-1]
    np.divide(2*a*b,a+b,out=tangents[1:-1],where=(a*b>0))
    t=np.arange(steps)[:,None]/steps
    spans=[]
    for i,d in enumerate(delta):
        ma,mb=tangents[i:i+2]
        spans.append(rows[i]+t*(ma+t*((3*d-2*ma-mb)+t*(-2*d+ma+mb))))
    return np.vstack([*spans,rows[-1:]])


def xy(n,power=1):
    angles=np.arange(n)*np.pi*2/n
    c=np.stack([np.cos(angles),np.sin(angles)],axis=1)
    c[np.abs(c)<1e-10]=0
    c=np.sign(c)*np.abs(c)**power
    return c[:,0],c[:,1]


class Surface(Piece):
    def _skin(self,grid,mat,normals=None,caps=True):
        """Stitch loops in counter-clockwise order looking back along the path."""
        rings,n,_=grid.shape
        if normals is None:
            around=np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1)
            along=np.gradient(grid,axis=0)
            normals=unit(np.cross(around,along))
        grid=grid @ self.axes.T + self.origin
        normals=normals @ self.axes.T
        # Duplicate just the seam. The UVs span one stripe of the common atlas.
        u,v=np.meshgrid((mat+np.linspace(.2,.8,n+1))/16,np.linspace(.2,.8,rings))
        values=np.concatenate((grid,normals),axis=2)
        vertices=np.dstack((np.concatenate((values,values[:,:1]),axis=1),u,v))
        first=len(self.verts)
        self.verts.extend(vertices.reshape(-1,8))
        for row in range(rings-1):
            start=first+row*(n+1)
            for j in range(n):
                a=start+j
                b=a+n+1
                self.tris.extend(((a,a+1,b),(a+1,b+1,b)))
        if caps:
            # Concave wing profiles need a center fan. A fan rooted at the
            # boundary can run outside a thin trailing edge.
            for rim in (grid[0,::-1],grid[-1]):
                center=rim.mean(axis=0)
                rays=rim-center
                normal=unit(np.cross(rays,np.roll(rays,-1,axis=0)).sum(axis=0))
                horizontal=unit(rays[0])
                uv=rays @ np.column_stack((horizontal,np.cross(normal,horizontal)))
                uv=uv/np.maximum(np.abs(uv).max(axis=0),1e-9)*.3+.5
                uv[:,0]=(mat+uv[:,0])/16
                offset=len(self.verts)
                self.verts.extend(np.column_stack((rim,np.tile(normal,(n,1)),uv)))
                self.verts.append((*center,*normal,(mat+.5)/16,.5))
                for i in range(n):
                    self.tris.append((offset+n,offset+i,offset+(i+1)%n))

    def ellipsoid(self,center,radii,mat,rot=(0,0,0),n=24,rings=12):
        """Smooth ellipsoid, with half-extents (rx, ry, rz)."""
        radii=np.broadcast_to(np.asarray(radii,dtype=float),(3,))
        if np.any(radii<=0):
            raise ValueError('Ellipsoid radii must be positive')
        x,y=xy(n)
        # Cap a minuscule polar loop, avoiding zero-area triangles at the poles.
        latitude=np.linspace(-np.pi/2+.004,np.pi/2-.004,rings+1)[:,None]
        coords=np.stack([x*np.cos(latitude),y*np.cos(latitude),
                         np.broadcast_to(np.sin(latitude),(rings+1,n))],axis=2)
        axes=rotation(*rot)
        self._skin((coords*radii)@axes.T+center,mat,unit(coords/radii)@axes.T)

    def loft(self,sections,mat,n=20,power=.72):
        """Sweep (x,y,z,rx,ry) sections, ordered rear to front in increasing Z.

        Use power=1 for elliptical profiles, .4 for rounded rectangular panels.
        """
        rows=np.array(sections,dtype=float)
        if rows.ndim!=2 or rows.shape[1]!=5 or len(rows)<2:
            raise ValueError('Expected at least two (x,y,z,rx,ry) rows')
        if np.any(np.diff(rows[:,2])<=0):
            raise ValueError('Loft sections must have increasing Z')
        samples=curve(rows)
        # Monotone section spacing avoids pinches on closely spaced end caps.
        samples[:,2]=np.interp(np.arange(len(samples))/3,np.arange(len(rows)),rows[:,2])
        x,y=xy(n,power)
        grid=np.repeat(samples[:,None,:3],n,axis=1)
        grid[:,:,0]+=x*np.maximum(samples[:,3:4],.006)
        grid[:,:,1]+=y*np.maximum(samples[:,4:5],.006)
        self._skin(grid,mat)

    def blade(self,center,width,depth,thickness,mat,rot=(0,0,0),sweep=0,nose=.13,arch=.15):
        """Cambered panel pointing +Z. Sweep offsets its nose in X by game units.

        Nose sets tip width relative to maximum. Arch is the crown rise / width.
        """
        x,y=xy(16,.72)
        layers=[]
        for t,span,thick in [(-1,.48,.42),(-.95,.76,.73),(-.73,.95,.95),(-.45,1,1),
                             (-.14,.93,.98),(.14,.78,.91),(.44,.56,.76),(.72,.35,.61),
                             (.9,.19,.41),(1,0,.16)]:
            half=width*.5*(span+max(.005,nose)*(1-span))
            xx=x*half+sweep*t*(1+t)*.5
            # Flatten the cross-section crown at each cap. This keeps both end
            # loops convex even on a thin, highly cambered shell.
            crown=x*x*min(half,thickness*thick)*min(1.,(1-abs(t))*8.)
            yy=y*thick*thickness*.5+arch*(width*(.28-.46*(t+.26)**2)-crown)
            layers.append(np.stack((xx,yy,np.full_like(x,t*depth*.5)),axis=1))
        self._skin(np.asarray(layers)@rotation(*rot).T+center,mat)

    def tube(self,points,radius,mat,n=10):
        """Smooth tube along 3D control points, with scalar or per-point radius."""
        points=np.asarray(points,dtype=float)
        if len(points)<2:
            raise ValueError('A tube needs at least two points')
        sizes=np.broadcast_to(np.asarray(radius,dtype=float),(len(points),))
        rows=curve(np.column_stack((points,sizes))) if len(points)>2 else np.column_stack((points,sizes))
        tangent=unit(np.gradient(rows[:,:3],axis=0))
        # Transport a reference vector so the mesh does not roll at bends.
        side=np.eye(3)[np.argmin(abs(tangent[0]))]
        x,y=xy(n)
        layers=[]
        for row,direction in zip(rows,tangent):
            side=unit(side-direction*np.dot(direction,side))
            if np.linalg.norm(side)<.9:
                side=unit(np.cross(direction,np.eye(3)[np.argmin(abs(direction))]))
            up=np.cross(direction,side)
            radial=x[:,None]*side+y[:,None]*up
            layers.append(row[:3]+max(.006,row[3])*radial)
        self._skin(np.array(layers),mat)
