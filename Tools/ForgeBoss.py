"""High-detail forge for the final boss (Atlas / Oryx).

Mesh space matches Forge.py: +X right, +Y up, +Z toward the player.
Run directly with Blender's bundled Python, or via Tools/Forge.py.
"""
from pathlib import Path
from math import sin, cos, pi, sqrt
import numpy as np

root = Path(__file__).resolve().parents[1] / 'Content' / 'Spire'

dark=(.085,.114,.165); iron=(.205,.285,.36); steel=(.36,.46,.53)
brass=(.76,.455,.225); gold=(1,.77,.43); rim=(1.18,.942,.64)
bone=(.87,.836,.735); pearl=(1.,.953,.82); silk=(.32,.035,.075)
cold=(.24,1.15,1.56); ember=(1.68,.31,.105); opal=(.64,1.12,1.35)
obsidian=(.04,.055,.08); ash=(.52,.56,.60); deep=(.42,.25,.10); blood=(.30,.04,.055)
leather=(.20,.12,.075)

def _n(a):
    a=np.asarray(a,float)
    return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))

def mixc(a,b,w):
    a=np.asarray(a,float); b=np.asarray(b,float)
    w=np.asarray(w,float)[...,None]
    return a*(1-w)+b*w

def cr(points, per=8):
    P=np.asarray(points,float)
    if len(P)==1: return P.copy()
    if len(P)==2:
        t=np.linspace(0,1,per+1)[:,None]
        return P[0]*(1-t)+P[1]*t
    E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    out=[]
    for i in range(len(P)-1):
        a,b,c,d=E[i],E[i+1],E[i+2],E[i+3]
        for t in np.linspace(0,1,per,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    out.append(P[-1])
    return np.array(out)

def frames(path):
    T=_n(np.gradient(path,axis=0))
    X=np.zeros_like(path)
    a=np.array([0.,0.,1.]) if abs(T[0,2])<.9 else np.array([1.,0.,0.])
    X[0]=_n(a-T[0]*np.dot(a,T[0]))
    for i in range(1,len(path)):
        v=X[i-1]-T[i]*np.dot(X[i-1],T[i])
        l=np.linalg.norm(v)
        X[i]=v/l if l>1e-9 else X[i-1]
    Y=np.cross(T,X)
    return T,X,Y

def ellipse(cx,cy,a,b,n=48,rot=0.0):
    t=np.linspace(0,2*pi,n,endpoint=False)
    x=a*np.cos(t); y=b*np.sin(t)
    c,s=cos(rot),sin(rot)
    return np.column_stack([cx+x*c-y*s, cy+x*s+y*c])

def polar_outline(outline,n=72):
    a=np.asarray(outline,float)
    if np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))<0: a=a[::-1]
    c=a.mean(0)
    ang=np.arctan2(a[:,1]-c[1],a[:,0]-c[0]); rad=np.linalg.norm(a-c,axis=1)
    o=np.argsort(ang); ang=ang[o]; rad=rad[o]
    th=np.linspace(-pi,pi,n,endpoint=False)
    ang2=np.concatenate([[ang[-1]-2*pi],ang,[ang[0]+2*pi]])
    rad2=np.concatenate([[rad[-1]],rad,[rad[0]]])
    return c,th,np.interp(th,ang2,rad2)

def wrap_y(R,zc,a0=0.0):
    def f(Pg):
        x=Pg[...,0]; y=Pg[...,1]; z=Pg[...,2]
        ang=a0+x/R
        return np.stack([(R+z)*np.sin(ang),y,zc+(R+z)*np.cos(ang)],axis=-1)
    return f

def flip_z(zc):
    def f(Pg):
        Q=np.array(Pg,float); Q[...,2]=zc-Q[...,2]; return Q
    return f

def arc_path(center,normal,up,a,b,start,span,n=32):
    c=np.asarray(center,float); nn=_n(normal); u=_n(up)
    right=_n(np.cross(u,nn)); u=_n(np.cross(nn,right))
    ph=start+np.linspace(0,span,n)
    return c+right[None,:]*(a*np.cos(ph))[:,None]+u[None,:]*(b*np.sin(ph))[:,None]

class Geo:
    def __init__(self):
        self.tris=[]

    def add(self,P,T,C,auto=True,flip=False):
        P=np.asarray(P,float).reshape(-1,3)
        T=np.asarray(T,int).reshape(-1,3)
        C=np.asarray(C,float)
        if len(T)==0: return
        if C.ndim==1: C=np.broadcast_to(C,(len(P),3)).copy()
        p0=P[T]
        crs=np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0])
        area=np.linalg.norm(crs,axis=1)
        keep=area>1e-11
        T=T[keep]; crs=crs[keep]; area=area[keep]
        if len(T)==0: return
        fn=crs/area[:,None]
        N=np.zeros_like(P)
        for k in range(3): np.add.at(N,T[:,k],fn)
        l=np.linalg.norm(N,axis=1,keepdims=True)
        N=N/np.maximum(l,1e-12)
        if auto:
            c=P.mean(0)
            if np.sum(N*(P-c))<0:
                T=T[:,[0,2,1]]; N=-N
        if flip:
            T=T[:,[0,2,1]]; N=-N
        p=P[T]; n=N[T]; c=C[T]
        # Opposite faces can cancel the averaged normal on the crown's flat fins.
        missing=np.linalg.norm(n,axis=2)<1e-6
        if missing.any():
            face=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            face/=np.linalg.norm(face,axis=1,keepdims=True)
            n[missing]=face[np.nonzero(missing)[0]]
        self.tris.append(np.concatenate([p,n,c],axis=2))

    def add_grid(self,Pg,C,cu=False,cv=False,auto=True,flip=False,mask=None):
        Pg=np.asarray(Pg,float); nu,nv,_=Pg.shape
        Cc=np.asarray(C,float)
        if Cc.ndim==1: Cc=np.broadcast_to(Cc,(nu,nv,3))
        if Cc.shape[:2]!=(nu,nv): raise ValueError('colour grid mismatch')
        coll=np.array([np.ptp(Pg[:,j,:],axis=0).max()<1e-9 for j in range(nv)])
        idx=-np.ones((nu,nv),int); verts=[]; cols=[]
        for j in range(nv):
            if coll[j]:
                k=len(verts); verts.append(Pg[0,j]); cols.append(Cc[0,j]); idx[:,j]=k
            else:
                for i in range(nu):
                    idx[i,j]=len(verts); verts.append(Pg[i,j]); cols.append(Cc[i,j])
        V=np.array(verts); CC=np.array(cols)
        I=nu if cu else nu-1; J=nv if cv else nv-1
        T=[]
        for i in range(I):
            i2=(i+1)%nu
            for j in range(J):
                j2=(j+1)%nv
                if mask is not None and not (mask[i,j] and mask[i2,j] and mask[i2,j2] and mask[i,j2]): continue
                a,b,c,d=idx[i,j],idx[i2,j],idx[i2,j2],idx[i,j2]
                if a!=b and b!=c and a!=c: T.append((a,b,c))
                if a!=c and c!=d and a!=d: T.append((a,c,d))
        if T: self.add(V,np.array(T),CC,auto=auto,flip=flip)

    def add_tube(self,path,radius,col,sides=12,color_fn=None,caps=True,auto=True,profile=None):
        path=np.asarray(path,float)
        if len(path)<2: return
        T,X,Y=frames(path)
        n=len(path); t=np.linspace(0,1,n)
        r=np.asarray(radius,float)
        if r.ndim==0: r=np.full(n,float(r))
        elif len(r)!=n: r=np.interp(t,np.linspace(0,1,len(r)),r)
        if profile is None:
            ang=np.linspace(0,2*pi,sides,endpoint=False)
            prof=np.column_stack([np.cos(ang),np.sin(ang)])
        else:
            prof=np.asarray(profile,float)
        ns=len(prof)
        px=prof[:,0,None]*r[None,:]; py=prof[:,1,None]*r[None,:]
        Pg=path[None,:,:]+X[None,:,:]*px[:,:,None]+Y[None,:,:]*py[:,:,None]
        if color_fn is not None:
            tg=np.broadcast_to(t,(ns,n))
            C=color_fn(tg)
        else:
            C=col
        self.add_grid(Pg,C,cu=True,auto=auto)
        if caps:
            for end,flip in ((0,True),(n-1,False)):
                if r[end]>1e-4:
                    ring=Pg[:,end,:]; cen=path[end]
                    V=np.vstack([cen,ring])
                    Tt=np.array([[0,1+i,1+(i+1)%ns] for i in range(ns)])
                    cc=color_fn(np.array([0.,1.]))[0] if color_fn is not None else col
                    self.add(V,Tt,cc,auto=False,flip=flip)

    def add_loop(self,center,normal,up,a,b,radius,col,n=48,sides=10,color_fn=None,start=0.0,span=2*pi):
        c=np.asarray(center,float); nn=_n(normal); u=_n(up)
        right=_n(np.cross(u,nn)); u=_n(np.cross(nn,right))
        closed=abs(span-2*pi)<1e-6
        m=n if closed else n
        ph=start+np.linspace(0,span,m,endpoint=not closed)
        ring=c[None,:]+right[None,:]*(a*np.cos(ph))[:,None]+u[None,:]*(b*np.sin(ph))[:,None]
        radial=_n(np.cos(ph)[:,None]*right[None,:]+np.sin(ph)[:,None]*u[None,:])
        al=np.linspace(0,2*pi,sides,endpoint=False)
        Pg=np.zeros((sides,m,3))
        for i,av in enumerate(al):
            Pg[i]=ring+radius*(np.cos(av)*nn[None,:]+np.sin(av)*radial)
        tg=np.broadcast_to(np.linspace(0,1,m)[None,:],(sides,m))
        C=color_fn(tg) if color_fn is not None else col
        self.add_grid(Pg,C,cu=True,cv=closed)

    def add_blob(self,center,radii,col,nu=28,nv=16,deform=None,color_fn=None,R=None,auto=True):
        c=np.asarray(center,float); r=np.asarray(radii,float)
        u=np.linspace(0,2*pi,nu,endpoint=False); v=np.linspace(-pi/2,pi/2,nv+1)
        U,V=np.meshgrid(u,v,indexing='ij')
        dirs=np.stack([np.cos(V)*np.cos(U),np.sin(V),np.cos(V)*np.sin(U)],axis=2)
        if deform is not None: dirs=deform(dirs)
        Pg=dirs*r
        if R is not None: Pg=Pg@np.asarray(R).T
        Pg=Pg+c
        C=color_fn(dirs) if color_fn is not None else col
        self.add_grid(Pg,C,cu=True,auto=auto)

    def add_plate(self,outline,z=0.0,depth=0.14,bulge=0.12,col=bone,edge=gold,back=None,n=64,tf=None,back_bulge=0.0,bevel=0.05,auto=True):
        back=dark if back is None else np.asarray(back,float)
        c2,th,rr=polar_outline(outline,n)
        rows=[]
        for s in [0.0,0.14,0.28,0.43,0.58,0.72,0.84,0.93,0.985]:
            rows.append((s,z+bulge*sqrt(max(0.0,1.0-s*s)),col))
        rows.append((1.0,z,edge))
        rows.append((1.0,z-bevel,edge))
        rows.append((1.0,z-depth+bevel,edge))
        rows.append((1.0,z-depth,back))
        for s in [0.985,0.93,0.84,0.72,0.58,0.43,0.28,0.14,0.0]:
            rows.append((s,z-depth-back_bulge*sqrt(max(0.0,1.0-s*s)),back))
        ns=len(rows)
        Pg=np.zeros((n,ns,3))
        C=np.zeros((n,ns,3))
        for j,(s,zr,cc) in enumerate(rows):
            rad=rr*s
            Pg[:,j,0]=c2[0]+rad*np.cos(th)
            Pg[:,j,1]=c2[1]+rad*np.sin(th)
            Pg[:,j,2]=zr
            C[:,j,:]=cc
        if tf is not None: Pg=tf(Pg)
        self.add_grid(Pg,C,cu=True,auto=auto)

    def add_relief(self,curve,z=0.0,width=.12,height=.08,col=bone,trim=gold,inlay=brass,n=28,ns=9,tf=None,periodic=False):
        P=np.asarray(curve,float)
        if P.shape[1]==2: P=np.column_stack([P,np.full(len(P),z)])
        per=max(4,n//max(1,len(P)-1)+1)
        path=cr(P,per)
        ta=np.linspace(0,1,len(path))
        ts=np.linspace(0,1,n)
        path=np.column_stack([np.interp(ts,ta,path[:,k]) for k in range(3)])
        tan=_n(np.gradient(path,axis=0))
        lat=_n(np.cross(tan,np.array([0.,0.,1.])[None,:]))
        s=np.linspace(-1,1,ns)
        Pg=path[None,:,:]+lat[None,:,:]*(s[:,None,None]*width*.5)+np.array([0,0,1.])[None,None,:]*(height*(np.maximum(0,1-s*s)**.8)[:,None,None])
        C=np.zeros((ns,n,3))
        for i,sv in enumerate(s):
            if abs(sv)>.86: C[i]=trim
            elif abs(sv)<.2: C[i]=inlay
            else: C[i]=col
        if tf is not None: Pg=tf(Pg)
        self.add_grid(Pg,C,cu=False,auto=False)

    def add_sheet(self,Pg,C,thick=.04,flip=False,mask=None):
        Pg=np.asarray(Pg,float)
        du=np.gradient(Pg,axis=0); dv=np.gradient(Pg,axis=1)
        N=_n(np.cross(du,dv))
        if flip: N=-N
        self.add_grid(Pg+N*thick*.5,C,auto=False,flip=flip,mask=mask)
        self.add_grid(Pg-N*thick*.5,C,auto=False,flip=not flip,mask=mask)

    def add_closed_ring(self,path,radius,col,normal_hint,n=48,sides=10,color_fn=None):
        path=np.asarray(path,float)
        T=_n(np.roll(path,-1,axis=0)-np.roll(path,1,axis=0))
        nrm=_n(np.asarray(normal_hint,float))
        X=nrm[None,:]-T*(np.einsum('ij,j->i',T,nrm)[:,None])
        X=_n(X)
        Y=np.cross(T,X)
        al=np.linspace(0,2*pi,sides,endpoint=False)
        Pg=np.zeros((sides,n,3))
        for i,av in enumerate(al):
            Pg[i]=path+X*cos(av)*radius+Y*sin(av)*radius
        tg=np.broadcast_to(np.linspace(0,1,n)[None,:],(sides,n))
        C=color_fn(tg) if color_fn is not None else col
        self.add_grid(Pg,C,cu=True,cv=True)

    def write(self,name,mirror=False):
        if not self.tris: raise RuntimeError('empty '+name)
        a=np.concatenate(self.tris)
        if mirror:
            a=a.copy(); a[:,:,[0,3]]*=-1; a=a[:,[0,2,1],:]
        assert np.isfinite(a).all()
        p=a[:,:,:3].reshape(-1,3)
        print(f'{name:12s} {len(a):7d} tris  X[{p[:,0].min():.2f},{p[:,0].max():.2f}] Y[{p[:,1].min():.2f},{p[:,1].max():.2f}] Z[{p[:,2].min():.2f},{p[:,2].max():.2f}]')
        a.astype('<f4').tofile(root/(name+'.spm'))


def add_gem(g,c,normal,up,r,glow=cold,ringcol=gold):
    c=np.asarray(c,float); n=_n(normal); u=_n(up); right=_n(np.cross(u,n)); u=_n(np.cross(n,right))
    R=np.column_stack([right,u,n])
    g.add_blob(c+n*(r*.22),(r*.66,r*.66,r*.56),glow,18,10,R=R)
    g.add_loop(c,n,u,r,r,r*.24,ringcol,n=28,sides=8)

def add_eye(g,c,normal,up,size,glow=cold,core=opal,lid=bone,ring=gold,socket=obsidian,lashes=False):
    c=np.asarray(c,float); n=_n(normal); u=_n(up)
    right=_n(np.cross(u,n)); u=_n(np.cross(n,right))
    R=np.column_stack([right,u,n])
    def W(x,y,z): return c+right*x+u*y+n*z
    # recessed socket: sits behind the glowing orb so the eye always reads from the front
    g.add_blob(W(0,0,-.16*size),(1.22*size,1.22*size,.42*size),socket,22,11,R=R)
    g.add_blob(W(0,0,.03*size),(.58*size,.58*size,.40*size),glow,26,14,R=R)
    g.add_blob(W(0,0,.29*size),(.23*size,.23*size,.15*size),core,18,10,R=R)
    g.add_loop(W(0,0,.20*size),n,u,size,size,.08*size,ring,n=36,sides=8)
    g.add_loop(W(0,0,.20*size),n,u,.78*size,.78*size,.04*size,iron,n=32,sides=8)
    # upper and lower lids, tapered arcs
    for sgn in (1.0,-1.0):
        a0,a1=(0.22,0.78) if sgn>0 else (1.22,1.78)
        ph=np.linspace(a0*pi,a1*pi,15)
        pp=np.column_stack([np.cos(ph)*1.20*size,np.sin(ph)*1.26*size,np.full(len(ph),.10*size)])
        pp=pp@R.T+c
        rr=np.array([.04,.062,.078,.086,.09,.09,.086,.082,.078,.072,.065,.055,.045,.032,.016])
        rr=rr*size
        g.add_tube(pp, rr, lid, sides=10)
        if lashes:
            for k in (2,12):
                p0=pp[k]; d=W(0,0,0)+right*(np.cos(ph[k])*1.2*size)+u*(np.sin(ph[k])*1.26*size)
                d=_n(d-c)
                g.add_tube(np.array([p0,p0+d*size*.45+n*size*.1,p0+d*size*.8+n*size*.22]),[size*.045,size*.026,size*.003],bone,sides=8)

def add_cap(g,center,radii,col,edge=gold,u=(0.0,2*pi),v=(0.0,1.5),n=48,m=16,color_fn=None,R=None,rim_lo=True,rim_hi=True,rim_r=.045):
    """A domed armour shell around +Y (theta from +Y, phi around Y), with gold rim."""
    c=np.asarray(center,float); r=np.asarray(radii,float)
    us=np.linspace(u[0],u[1],n); vs=np.linspace(v[0],v[1],m)
    U,V=np.meshgrid(us,vs,indexing='ij')
    D=np.stack([np.sin(V)*np.cos(U),np.cos(V),np.sin(V)*np.sin(U)],axis=2)
    if R is not None: D=D@np.asarray(R).T
    Pg=c+D*r
    C=color_fn(D) if color_fn else col
    g.add_grid(Pg,C,cu=False,auto=True)
    g.add_grid(c+D*(r*.965),C*.55,cu=False,auto=True,flip=True)
    if rim_hi: g.add_tube(Pg[:,-1,:],rim_r,edge,sides=8)
    if rim_lo: g.add_tube(Pg[:,0,:],rim_r*1.2,edge,sides=8)

def add_feather(g,root,tip,width=.34,bow=.16,zbow=.0,thick=.035,cols=(dark,iron,steel),edge=gold,rachis=gold,n=26,nu=13,tip_col=None,bands=(),normal=(0,0,1)):
    root=np.asarray(root,float); tip=np.asarray(tip,float)
    d=tip-root; L=np.linalg.norm(d)
    if L<1e-4: return
    nrm=_n(normal); axis=_n(d)
    side=_n(np.cross(nrm,axis)); nrm=_n(np.cross(axis,side))
    t=np.linspace(0,1,n)
    ctrl=root[None,:]+d[None,:]*t[:,None]+side[None,:]*(bow*np.sin(pi*t))[:,None]+nrm[None,:]*(zbow*np.sin(pi*t))[:,None]
    path=cr(ctrl,1) if n<3 else ctrl
    w=width*np.clip(np.sin(pi*np.clip(t,0,1)),0,1)**.62*(.55+.65*t)+.004
    uu=np.linspace(-1,1,nu)
    bump=(thick*np.sqrt(np.clip(1-uu**2,0,1))[None,:]*w[:,None]/max(width,.02))[:,:,None]
    Pg=path[:,None,:]+side[None,None,:]*(uu[None,:]*w[:,None])[:,:,None]+nrm[None,None,:]*bump
    # colour: mid vane, dark edges, hot tip, gold rachis
    C=np.empty((n,nu,3))
    for i,tt in enumerate(t):
        mid=mixc(cols[0],cols[1],min(1.0,tt*1.3))
        mid=mixc(mid,cols[2],max(0.0,tt-.75)*2.4)
        if tip_col is not None: mid=mixc(mid,tip_col,max(0.0,(tt-.86)/.14)**2)
        for j,uv in enumerate(uu):
            cc=mid
            if abs(uv)>.82: cc=mixc(mid,edge,min(1.0,(abs(uv)-.82)/.18))
            elif abs(uv)<.11: cc=mixc(mid,rachis,.85)
            C[i,j]=cc
    for b0,bl in bands:
        C[(t>=b0)&(t<b0+bl)]=mixc(C[(t>=b0)&(t<b0+bl)],gold,.55)
    g.add_sheet(Pg,C,thick=thick*.55,flip=False)
    g.add_tube(path,np.linspace(.026,.006,n)*(width/.34),rachis,sides=7)
    return path

# ============================================================ Crown
def crown(g):
    def add_horn(ctrl,base_r,per=12,growth=10,col=bone,groove=deep,bands=(),sides=14,tip=.010,taper=1.0,groove_w=.26):
        path=cr(ctrl,per); t=np.linspace(0,1,len(path))
        rr=(base_r*np.maximum(0,1-t)**taper+tip)*(1+.07*np.abs(np.sin(pi*t*growth)))
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=col
            c[np.abs(np.sin(pi*tg*growth))<groove_w]=groove
            return c
        g.add_tube(path,rr,col,sides=sides,color_fn=cf)
        for bt,bl,bc in bands:
            m=(t>=bt)&(t<=bt+bl)
            if m.sum()>1:
                g.add_tube(path[m],rr[m]*1.10,bc,sides=sides+2)
    # tall side blade-fins filling the crown silhouette behind the horns
    for s in (-1,1):
        for j,(tx,ty,tz,wd) in enumerate([(2.95,2.55,-.30,.30),(2.45,3.05,-.26,.30),(1.85,3.55,-.22,.28),(3.25,1.85,-.34,.26)]):
            add_feather(g,(s*.55,.70,-.30),(s*tx,ty,tz),width=wd,bow=s*.22,zbow=.36,thick=.05,
                        cols=(obsidian,iron,steel),edge=gold,rachis=gold,n=22,tip_col=ash)
    for s in (-1,1):
        add_horn([(s*.48,.44,-.02),(s*.86,1.05,-.12),(s*1.42,1.72,-.22),(s*2.08,2.40,-.26),(s*2.76,2.96,-.20),(s*3.28,3.30,-.08),(s*3.46,3.44,.02)],
                 .255,per=18,growth=12,taper=1.05,sides=16,bands=[(.08,.035,gold),(.19,.025,brass),(.33,.022,gold),(.55,.018,brass)],groove_w=.22)
        add_horn([(s*.30,.80,-.12),(s*.54,1.42,-.20),(s*.92,2.08,-.22),(s*1.30,2.72,-.16),(s*1.56,3.24,0)],
                 .145,per=14,growth=9,col=iron,groove=dark,bands=[(.12,.04,gold),(.5,.03,brass)],sides=12,taper=1.1)
        add_horn([(s*.90,.48,-.20),(s*1.48,.98,-.34),(s*2.14,1.36,-.38),(s*2.78,1.62,-.32),(s*3.22,1.78,-.22)],
                 .115,per=12,growth=8,col=steel,groove=iron,bands=[(.16,.05,gold)],sides=10,tip=.007,taper=1.2)
        g.add_loop((s*.58,.50,-.04),(0,0,1),(1,0,0),.34,.32,.045,gold,n=28,sides=8)
        g.add_plate(ellipse(s*.58,.48,.34,.30,36,rot=s*.3),z=.18,depth=.12,bulge=.14,col=iron,edge=gold,n=40)
        g.add_plate(ellipse(s*.58,.48,.20,.17,32,rot=s*.3),z=.28,depth=.08,bulge=.08,col=brass,edge=rim,n=32,bevel=.03)
    # central layered crest
    g.add_plate([(0,1.02),(.28,1.34),(.19,1.86),(.34,2.44),(.14,2.86),(0,3.28),(-.14,2.86),(-.34,2.44),(-.19,1.86),(-.28,1.34)],
                z=.02,depth=.18,bulge=.16,col=iron,edge=gold,n=64,bevel=.05)
    g.add_plate([(0,1.34),(.15,1.66),(.10,2.10),(.19,2.56),(0,3.02),(-.19,2.56),(-.10,2.10),(-.15,1.66)],
                z=.14,depth=.10,bulge=.11,col=bone,edge=gold,n=48,bevel=.04)
    g.add_plate([(0,1.62),(.075,1.86),(.05,2.20),(.09,2.50),(0,2.78),(-.09,2.50),(-.05,2.20),(-.075,1.86)],
                z=.22,depth=.06,bulge=.06,col=pearl,edge=gold,n=40,bevel=.025)
    for s in (-1,1):
        g.add_plate(ellipse(s*.32,1.60,.13,.62,36,rot=s*.28),z=-.02,depth=.12,bulge=.13,col=brass,edge=gold,n=44)
        g.add_plate(ellipse(s*.66,1.22,.10,.42,32,rot=s*.62),z=-.14,depth=.10,bulge=.10,col=iron,edge=gold,n=36)
        for j in range(3):
            x=s*(.88+j*.40); y=.48+j*.14
            path=cr([(x,y,-.24),(x+s*.14,y+.40,-.36),(x+s*.22,y+.80,-.42)],6)
            g.add_tube(path,np.linspace(.06,.007,len(path)),bone,sides=8)
    # diadem band with gems
    g.add_tube(cr([(-1.30,.72,.06),(-.92,.60,.32),(-.44,.52,.44),(0,.50,.47),(.44,.52,.44),(.92,.60,.32),(1.30,.72,.06)],8),.048,gold,sides=12)
    g.add_tube(cr([(-1.16,.68,.12),(-.82,.58,.34),(-.40,.52,.46),(0,.50,.49),(.40,.52,.46),(.82,.58,.34),(1.16,.68,.12)],8),.016,cold,sides=8)
    add_gem(g,(0,.66,.50),(0,0,1),(0,1,0),.10,cold)
    add_gem(g,(.62,.60,.44),(s*0+0,.2,1),(0,1,0),.055,cold)
    add_gem(g,(-.62,.60,.44),(0,.2,1),(0,1,0),.055,cold)
    for s in (-1,1):
        g.add_relief([(s*.10,.82,.42),(s*.34,.94,.34),(s*.58,.86,.26)],width=.06,height=.05,col=gold,trim=gold,inlay=cold,n=22)

def loft_sections(g,secs,col,n=20,p=2.6,color_fn=None):
    a=np.linspace(0,2*pi,n,endpoint=False)
    secs=np.asarray(secs,float); m=len(secs)
    Pg=np.zeros((n,m,3))
    for j,sec in enumerate(secs):
        y,rx,rz=sec[0],sec[1],sec[2]
        cx=sec[3] if len(sec)>3 else 0.0
        cz=sec[4] if len(sec)>4 else 0.0
        x=rx*np.sign(np.cos(a))*np.abs(np.cos(a))**(2/p)
        z=rz*np.sign(np.sin(a))*np.abs(np.sin(a))**(2/p)
        Pg[:,j,0]=cx+x; Pg[:,j,1]=y; Pg[:,j,2]=cz+z
    C=col
    if color_fn is not None:
        C=color_fn(np.broadcast_to(np.linspace(0,1,m)[None,:],(n,m)))
    g.add_grid(Pg,C,cu=True,auto=True)

# ============================================================ Mask
def mask(g):
    def hdef(d):
        p=d.copy()
        p[...,0]*=.82+.18*np.clip((d[...,1]+.35)/.75,0,1)
        return p
    def hcol(d):
        w=np.clip((d[...,2]+.45)/.55,0,1)
        c=mixc(iron,bone,w)
        u=np.clip((-d[...,1]-.35)/.5,0,1)
        return mixc(c,dark,u*.55)
    g.add_blob((0,.38,0),(.74,.80,.62),bone,40,22,deform=hdef,color_fn=hcol)
    # forehead crest plate
    g.add_plate([(0,.60),(.22,.78),(.31,1.02),(.17,1.10),(0,1.16),(-.17,1.10),(-.31,1.02),(-.22,.78)],z=.47,depth=.12,bulge=.14,col=pearl,edge=gold,n=48,bevel=.04)
    # brow ridges
    for s in (-1,1):
        g.add_relief([(s*.03,.58,.60),(s*.30,.73,.58),(s*.63,.65,.47),(s*.92,.40,.31)],width=.16,height=.12,col=pearl,trim=gold,inlay=brass,n=24)
    # eyes
    add_eye(g,(.48,.19,.57),(.33,.02,1),(0,1,0),.215,glow=cold,core=opal,lid=pearl,lashes=True)
    add_eye(g,(-.48,.19,.57),(-.33,.02,1),(0,1,0),.215,glow=cold,core=opal,lid=pearl,lashes=True)
    for s in (-1,1):
        add_eye(g,(s*.25,.48,.60),(s*.18,.10,1),(0,1,0),.10,glow=cold,core=opal,lid=bone)
        add_eye(g,(s*.50,-.19,.56),(s*.3,-.08,1),(0,1,0),.105,glow=cold,core=opal,lid=bone)
    add_eye(g,(0,.90,.60),(0,.12,1),(0,1,0),.085,glow=cold,core=opal,lid=gold)
    # cheek plates
    for s in (-1,1):
        g.add_plate([(s*.28,-.04),(s*.56,.08),(s*.90,.02),(s*1.06,-.26),(s*.92,-.58),(s*.60,-.52),(s*.36,-.28)],z=.48,depth=.14,bulge=.15,col=bone,edge=gold,n=48,bevel=.04)
        g.add_plate([(s*.40,-.10),(s*.60,0),(s*.80,-.08),(s*.80,-.36),(s*.60,-.38),(s*.44,-.26)],z=.60,depth=.08,bulge=.09,col=pearl,edge=gold,n=40,bevel=.03)
    # nose bridge
    g.add_tube(cr([(0,.60,.60),(0,.30,.70),(0,0,.78),(0,-.34,.84),(0,-.52,.86)],8),np.interp(np.linspace(0,1,33),[0,.25,.55,.85,1],[.095,.11,.14,.165,.15]),bone,sides=14)
    for s in (-1,1):
        g.add_tube(cr([(s*.075,.46,.645),(s*.09,.12,.76),(s*.11,-.22,.84)],6),.028,obsidian,sides=8)
    g.add_tube(cr([(0,.45,.70),(0,.1,.79),(0,-.28,.88),(0,-.42,.90)],8),.014,brass,sides=6)
    g.add_blob((0,-.56,.80),(.13,.17,.08),obsidian,18,10)
    # muzzle
    g.add_blob((0,-.64,.52),(.40,.44,.42),bone,30,16)
    g.add_blob((0,-1.02,.42),(.30,.34,.32),obsidian,24,14)
    # upper fangs
    xs=[-.32,-.215,-.105,0,.105,.215,.32]
    for i,x in enumerate(xs):
        ln=.18+.14*(abs(x)/.32)**1.4
        z0=.80-.24*abs(x)/.32
        g.add_tube(np.array([(x,-.80,z0),(x*.97,-.80-ln*.5,z0+.02),(x*.92,-.80-ln,z0+.05)]),[.06,.045,.006],pearl if i%2 else bone,sides=9)
    # lower jaw rami
    for s in (-1,1):
        path=cr([(s*.58,-.10,.22),(s*.56,-.62,.38),(s*.44,-1.16,.55),(s*.26,-1.56,.62),(s*.06,-1.82,.58)],8)
        t=np.linspace(0,1,len(path))
        rr=np.interp(t,[0,.3,.65,1],[.15,.14,.12,.075])
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=bone
            c[np.abs(np.sin(tg*pi*6))<.24]=deep
            return c
        g.add_tube(path,rr,bone,sides=14,color_fn=cf)
        g.add_loop((s*.56,-.62,.38),(s*.4,.9,0),(1,0,0),.155,.15,.03,gold,n=22,sides=7)
    # lower fangs
    for i,x in enumerate(xs):
        ln=.15+.10*(abs(x)/.32)
        z0=.60-.07*abs(x)/.32
        g.add_tube(np.array([(x,-1.42,z0+.02),(x,-1.42+ln*.5,z0+.05),(x*.96,-1.42+ln,z0+.08)]),[.05,.036,.005],bone if i%2 else pearl,sides=8)
    # chin spikes
    for x0 in (-.16,0,.16):
        g.add_tube(cr([(x0,-1.84,.55),(x0*.9,-1.98,.62),(x0*.7,-2.10,.54)],6),np.array([.07,.05,.004]),bone,sides=9)
    # cheek tendrils
    tend=[
        ([(.70,.10,-.05),(1.02,-.18,-.2),(1.28,-.82,-.32),(1.42,-1.42,-.30),(1.50,-1.90,-.2)],.085),
        ([(.70,.40,-.08),(1.08,.24,-.28),(1.34,-.30,-.44),(1.48,-.86,-.42),(1.56,-1.3,-.35)],.075),
        ([(.62,.62,-.16),(.96,.58,-.38),(1.16,.14,-.54),(1.28,-.4,-.62),(1.34,-.86,-.6)],.06),
    ]
    for base,rad in tend:
        for s in (-1,1):
            ctrl=[(s*x,y,z) for x,y,z in base]
            path=cr(ctrl,8); t=np.linspace(0,1,len(path))
            rr=np.interp(t,[0,.3,.6,.85,1],[rad,rad*.9,rad*.7,rad*.4,.006])
            def cf(tg):
                c=np.empty(tg.shape+(3,)); c[:]=bone
                c[(tg>.08)&(tg<.14)]=gold
                c[(tg>.5)&(tg<.56)]=gold
                c[np.abs(np.sin(tg*pi*9))<.22]=deep
                return c
            g.add_tube(path,rr,bone,sides=10,color_fn=cf)
    # gold filigree
    for s in (-1,1):
        g.add_relief([(s*.04,.78,.71),(s*.20,.95,.63),(s*.42,.95,.55),(s*.62,.82,.45)],width=.035,height=.03,col=gold,trim=gold,inlay=cold,n=20)
        g.add_relief([(s*.40,-.10,.71),(s*.56,-.30,.66),(s*.62,-.56,.56)],width=.03,height=.03,col=gold,trim=gold,inlay=opal,n=18)
        g.add_relief([(s*.78,.48,.44),(s*.95,.28,.35),(s*1.0,.02,.3)],width=.035,height=.03,col=gold,trim=gold,inlay=brass,n=18)

# ============================================================ Warden
def warden(g):
    def tdef(d):
        p=d.copy()
        w=np.clip((d[...,1]+.2)/.8,0,1)
        p[...,0]*=.78+.22*w
        p[...,2]*=.85+.15*w
        return p
    def tcol(d):
        b=np.clip((d[...,1]+1)/2,0,1)
        return mixc(dark,iron,b*.7)
    g.add_blob((0,-.7,-.42),(2.3,2.35,1.28),iron,36,20,deform=tdef,color_fn=tcol)
    # upper chest plate above the core
    g.add_plate([(-1.05,1.0),(-.55,.95),(0,.98),(.55,.95),(1.05,1.0),(.98,1.45),(.6,1.72),(0,1.88),(-.6,1.72),(-.98,1.45)],z=.06,depth=.16,bulge=.20,col=iron,edge=gold,n=56,tf=wrap_y(1.58,-.92,0.0))
    g.add_plate([(-.72,1.08),(-.32,1.12),(0,1.2),(.32,1.12),(.72,1.08),(.62,1.5),(.34,1.68),(0,1.78),(-.34,1.68),(-.62,1.5)],z=.16,depth=.10,bulge=.10,col=bone,edge=gold,n=48,tf=wrap_y(1.58,-.92,0.0))
    # side breast plates
    sidept=[(-.55,-.72),(-.12,-.96),(.4,-.82),(.58,-.3),(.55,.45),(.3,1.0),(0,1.28),(-.34,1.05),(-.56,.45)]
    mini=[(-.34,-.4),(0,-.6),(.34,-.4),(.36,.35),(.15,.85),(-.1,.98),(-.34,.6)]
    for s in (-1,1):
        out=[(s*x,y) for x,y in sidept]
        g.add_plate(out,z=.05,depth=.16,bulge=.2,col=iron,edge=gold,n=52,tf=wrap_y(1.60,-.92,s*1.02))
        out2=[(s*x,y) for x,y in mini]
        g.add_plate(out2,z=.18,depth=.10,bulge=.12,col=bone,edge=gold,n=44,tf=wrap_y(1.60,-.92,s*1.02))
    # core rim
    g.add_loop((0,-.1,.66),(0,0,1),(0,1,0),.98,.98,.16,obsidian,n=56,sides=12)
    g.add_loop((0,-.1,.72),(0,0,1),(0,1,0),1.06,1.06,.11,gold,n=64,sides=12)
    g.add_loop((0,-.1,.60),(0,0,1),(0,1,0),1.30,1.30,.055,brass,n=64,sides=10)
    # rim teeth
    for k in range(18):
        a=k*2*pi/18+.09
        p0=np.array([np.cos(a)*1.16,-.1+np.sin(a)*1.16,.72])
        p1=np.array([np.cos(a)*1.32,-.1+np.sin(a)*1.32,.68])
        p2=np.array([np.cos(a)*1.46,-.1+np.sin(a)*1.46,.60])
        g.add_tube(np.array([p0,p1,p2]),[.075,.05,.006],(gold if k%2 else brass),sides=8)
    # rib arcs
    for s in (-1,1):
        for k in range(3):
            y0=-.5+k*.46
            ctrl=[(s*1.86,y0+.34,.25),(s*1.70,y0+.38,.62),(s*1.38,y0+.22,.80),(s*1.16,y0-.15,.78)]
            path=cr(ctrl,7); t=np.linspace(0,1,len(path))
            rr=np.interp(t,[0,.5,1],[.12,.11,.055])
            def cf(tg):
                c=np.empty(tg.shape+(3,)); c[:]=bone
                c[(tg>.42)&(tg<.52)]=gold
                return c
            g.add_tube(path,rr,bone,sides=12,color_fn=cf)
    # abdomen banded plates
    bands=[(-1.12,-1.74,1.18,1.70,-.92,iron,gold),(-1.62,-2.24,1.22,1.58,-.86,dark,brass),
           (-2.12,-2.74,1.28,1.44,-.80,iron,brass),(-2.62,-3.22,1.32,1.28,-.74,dark,gold),
           (-3.10,-3.70,1.38,1.10,-.68,iron,brass),(-3.58,-4.14,1.42,.92,-.62,dark,gold)]
    for yt,yb,ha,R,zc,c,e in bands:
        A=R*ha
        out=[(-A,yt),(-A*.75,yt+.05),(0,yt+.12),(A*.75,yt+.05),(A,yt),(A*.86,yb+.15),(A*.5,yb),(0,yb-.22),(-A*.5,yb),(-A*.86,yb+.15)]
        g.add_plate(out,z=.03,depth=.16,bulge=.14,col=c,edge=e,n=56,tf=wrap_y(R,zc,0.0),bevel=.04)
    # central tasset
    g.add_plate([(-.38,-1.18),(.38,-1.18),(.34,-2.4),(.24,-3.3),(0,-4.55),(-.24,-3.3),(-.34,-2.4)],z=.80,depth=.14,bulge=.12,col=iron,edge=gold,n=48,bevel=.04)
    g.add_plate([(-.2,-1.3),(.2,-1.3),(.18,-2.4),(.1,-3.2),(0,-3.9),(-.1,-3.2),(-.18,-2.4)],z=.90,depth=.08,bulge=.08,col=bone,edge=gold,n=40,bevel=.03)
    add_gem(g,(0,-2.0,1.0),(0,0,1),(0,1,0),.1,cold)
    g.add_relief([(0,-2.3,.99),(0,-3.0,.94),(0,-3.7,.86)],width=.035,height=.025,col=gold,trim=gold,inlay=cold,n=18)
    # back plates
    for cy,a,b,zz in [(.9,1.05,.66,.0),(0,1.3,.86,-.08),(-1.0,1.25,.86,-.05),(-2.0,1.05,.78,.0),(-2.95,.82,.66,.0)]:
        g.add_plate(ellipse(0,cy,a,b,48),z=zz,depth=.14,bulge=.16,col=iron,edge=gold,n=48,tf=flip_z(-1.0),bevel=.04)
    # shoulder sockets
    for s in (-1,1):
        g.add_blob((s*2.05,1.0,-.2),(.9,.85,.85),iron,28,16)
        g.add_loop((s*2.05,1.0,-.2),(s*.35,0,1),(0,1,0),.78,.78,.055,gold,n=32,sides=8)
    # neck
    npath=cr([(0,1.5,-.07),(0,1.9,-.07),(0,2.3,-.07),(0,2.8,-.07)],6)
    def ncf(tg):
        c=np.empty(tg.shape+(3,)); c[:]=iron
        c[(tg>.12)&(tg<.22)]=dark
        c[(tg>.5)&(tg<.6)]=dark
        c[(tg>.8)&(tg<.9)]=dark
        return c
    g.add_tube(npath,[.62,.56,.52,.5],iron,sides=20,color_fn=ncf)
    for y in (1.95,2.38):
        g.add_loop((0,y,-.07),(0,1,0),(1,0,0),.585,.585,.045,gold,n=30,sides=8)
    # collar petals behind the head
    for i in range(-3,4):
        cx=i*.46; top=2.98-.12*abs(i); base=1.4; z0=-.30-.05*abs(i)
        out=[(cx-.17,base),(cx+.17,base),(cx+.33,1.95),(cx+.22,top-.32),(cx,top),(cx-.22,top-.32),(cx-.33,1.95)]
        g.add_plate(out,z=z0,depth=.12,bulge=.10,col=(bone if i%2 else iron),edge=gold,n=40,bevel=.04)
    # shoulder fangs
    for s in (-1,1):
        out=[(s*1.1,1.25),(s*1.9,1.35),(s*2.35,1.95),(s*2.05,2.05),(s*1.6,1.72),(s*1.25,1.6)]
        g.add_plate(out,z=-.45,depth=.12,bulge=.10,col=iron,edge=gold,n=44,bevel=.04)
        g.add_tube(cr([(s*1.85,1.6,-.4),(s*2.15,2.2,-.45),(s*2.25,2.65,-.40),(s*2.05,2.9,-.3)],7),np.linspace(.16,.012,22),bone,sides=12)
    # mantle cloth
    nu,nv=65,29
    u=np.linspace(-1,1,nu); v=np.linspace(0,1,nv)
    U,Vv=np.meshgrid(u,v,indexing='ij')
    halfw=2.15+.55*Vv
    x=U*halfw
    tear=(np.abs(np.sin(U*5.2+1.3))**.8*.18+np.abs(np.sin(U*11.7+2.1))**.8*.10+np.abs(np.sin(U*21.3+.4))**.8*.04)
    yb=-4.95+.6*np.abs(U)**1.4+tear
    yt=1.30-.25*np.abs(U)
    y=yt+(yb-yt)*Vv
    fold=(np.sin(U*8.0+Vv*4.0)*.20+np.sin(U*18.0-Vv*6.0)*.06)*(.25+Vv*.75)
    z=-1.22-.85*Vv**1.15-.30*U*U+fold
    Pg=np.stack([x,y,z],axis=2)
    c=mixc(blood,np.array(dark)*.6,Vv*.7)
    c=mixc(c,obsidian,(np.abs(U)**3)*.4)
    g.add_sheet(Pg,c,thick=.07,flip=True)
    g.add_tube(Pg[0,:,:],.04,brass,sides=8)
    g.add_tube(Pg[-1,:,:],.04,brass,sides=8)
    g.add_tube(Pg[:,-1,:],.035,gold,sides=8)
    g.add_tube(Pg[:,0,:],.055,gold,sides=10)
    # dangling strips
    for u0,ln,zc in [(-.76,2.6,-1.5),(-.36,3.1,-1.65),(.05,2.7,-1.6),(.47,3.0,-1.62),(.82,2.4,-1.45)]:
        q=np.linspace(0,1,12); r=np.linspace(-1,1,5)
        Q,Rr=np.meshgrid(q,r,indexing='ij')
        xs=u0*2.2+Rr*(.09+.05*Q)*(1-.4*Q)+np.sin(Q*5+u0*4)*.05
        ys=1.25-ln*Q-Q*Q*.4
        zs=zc-.12*Q+np.sin(Rr*3+Q*8)*.04
        Pg2=np.stack([xs,ys,zs],axis=2)
        c2=mixc(blood,obsidian,Q*.6)
        g.add_sheet(Pg2,c2,thick=.04,flip=True)

# ============================================================ Arm (right hand authored)
def arm(g):
    g.add_blob((0,0,0),(.88,.86,.86),iron,28,16,color_fn=lambda d: mixc(dark,iron,np.clip((d[...,2]+1)/2,0,1)))
    # upper arm core
    path=cr([(0,.25,0),(0,-.35,.02),(0,-.95,.03),(0,-1.5,.01),(0,-1.84,0)],8)
    t=np.linspace(0,1,len(path)); rr=np.interp(t,[0,.2,.55,.85,1],[.62,.64,.55,.47,.42])
    def cf(tg):
        c=np.empty(tg.shape+(3,)); c[:]=iron
        c[np.sin(tg*pi*7)>.55]=dark
        c[np.abs(tg-.62)<.025]=gold
        return c
    g.add_tube(path,rr,iron,sides=20,color_fn=cf)
    for y,r_ in [(-.32,.62),(-.92,.55),(-1.45,.47)]:
        g.add_loop((0,y,.02),(0,1,0),(1,0,0),r_,r_,.04,gold,n=28,sides=8)
    # pauldron shell
    def sc(d):
        w=np.clip((d[...,2]+.4)/.9,0,1)
        return mixc(iron,steel,w*.6)
    g.add_blob((.58,.60,.10),(1.12,1.02,.92),iron,34,18,color_fn=sc)
    # layered pauldron plates
    for out,zz,dd,bb,cc,ee in [
        (ellipse(.55,1.25,.80,.42,44,rot=.05),.30,.14,.26,iron,gold),
        (ellipse(1.36,.38,.44,.60,44,rot=-.1),.16,.12,.22,bone,gold),
        (ellipse(.76,-.26,.52,.40,44,rot=.35),.26,.12,.22,iron,gold),
        (ellipse(1.58,1.02,.28,.72,40,rot=-.45),.0,.10,.08,steel,gold),
        (ellipse(.92,.08,.30,.34,32),.72,.08,.14,brass,rim),
    ]:
        g.add_plate(out,z=zz,depth=dd,bulge=bb,col=cc,edge=ee,n=48,bevel=.04)
    # shoulder eye
    add_eye(g,(.52,.46,1.0),(.1,.02,1),(0,1,0),.35,glow=cold,core=opal,lid=pearl,lashes=False)
    # horns on the pauldron
    def horn(ctrl,r0,r1,col,sides=12,per=7,bands=((.2,.06),)):
        path=cr(ctrl,per); tt=np.linspace(0,1,len(path))
        rr_=np.interp(tt,[0,.5,1],[r0,(r0+r1)*.5,r1])
        def cf2(tg):
            c=np.empty(tg.shape+(3,)); c[:]=col
            c[np.abs(np.sin(tg*pi*9))<.25]=deep
            for b0,bl in bands: c[(tg>=b0)&(tg<=b0+bl)]=gold
            return c
        g.add_tube(path,rr_,col,sides=sides,color_fn=cf2)
    horn([(1.05,.95,.2),(1.45,1.25,.25),(1.85,1.42,.15),(2.02,1.55,0)],.2,.012,bone)
    horn([(1.25,.2,.1),(1.6,.25,-.05),(1.95,.12,-.18)],.14,.01,iron,sides=10,bands=((.15,.08),))
    horn([(1.0,.8,-.45),(1.35,1.05,-.65),(1.65,1.05,-.78)],.13,.01,steel,sides=10,bands=())
    # lower small scales
    g.add_plate(ellipse(.78,-.42,.36,.42,36,rot=.25),z=.3,depth=.1,bulge=.12,col=iron,edge=gold,n=36,bevel=.03)
    g.add_plate(ellipse(.66,-.85,.28,.34,32,rot=.35),z=.2,depth=.08,bulge=.1,col=brass,edge=gold,n=32,bevel=.03)
    # drape behind the shoulder
    nu,nv=17,17
    u=np.linspace(0,1,nu); v=np.linspace(0,1,nv)
    U,Vv=np.meshgrid(u,v,indexing='ij')
    xs=.45+.95*U+.12*np.sin(Vv*3)
    ys=.45-1.95*Vv-.15*U*Vv
    zs=-.55-.22*Vv+np.sin(U*7+Vv*5)*.10+np.sin(U*15)*.04
    Pg=np.stack([xs,ys,zs],axis=2)
    c=mixc(blood,np.array(dark)*.6,Vv)
    g.add_sheet(Pg,c,thick=.05,flip=True)
    # elbow
    g.add_blob((0,-1.84,0),(.44,.44,.44),iron,24,14)
    g.add_loop((0,-1.84,0),(0,1,0),(1,0,0),.43,.43,.04,gold,n=24,sides=8)

# ============================================================ Gauntlet
def gauntlet(g):
    path=cr([(0,.10,0),(0,-.4,.02),(0,-1.0,.02),(0,-1.6,0)],8)
    t=np.linspace(0,1,len(path))
    rr=np.interp(t,[0,.2,.6,1],[.48,.44,.38,.34])
    def cf(tg):
        c=np.empty(tg.shape+(3,)); c[:]=iron
        c[np.sin(tg*pi*9)>.5]=dark
        return c
    g.add_tube(path,rr,iron,sides=20,color_fn=cf)
    # big bone vambrace wrap
    out=[(-.56,.25),(-.2,.32),(.2,.32),(.56,.25),(.60,-.35),(.5,-1.05),(.28,-1.45),(0,-1.62),(-.28,-1.45),(-.5,-1.05),(-.60,-.35)]
    g.add_plate(out,z=.12,depth=.10,bulge=.14,col=bone,edge=gold,n=56,tf=wrap_y(.50,0,0),bevel=.035)
    for s in (-1,1):
        g.add_plate([(s*-.2,.15),(s*.34,.15),(s*.36,-.7),(s*.18,-1.35),(-s*.1,-1.35),(-s*.3,-.8),(-s*.34,-.2)],z=.06,depth=.1,bulge=.12,col=iron,edge=gold,n=40,tf=wrap_y(.50,0,s*1.05),bevel=.035)
    # overlay plates
    g.add_plate([(-.28,.22),(0,.36),(.28,.22),(.26,-.42),(0,-.55),(-.26,-.42)],z=.26,depth=.08,bulge=.08,col=brass,edge=rim,n=36,bevel=.025,tf=wrap_y(.50,0,0))
    g.add_plate([(-.22,-.85),(0,-.76),(.22,-.85),(.2,-1.3),(0,-1.5),(-.2,-1.3)],z=.2,depth=.08,bulge=.08,col=iron,edge=gold,n=36,bevel=.025,tf=wrap_y(.50,0,0))
    # glowing inlay & filigree
    g.add_relief([(0,-.2,.79),(0,-.75,.80),(0,-1.3,.75)],width=.05,height=.035,col=steel,trim=gold,inlay=cold,n=24)
    for s in (-1,1):
        g.add_relief([(s*.12,-.35,.80),(s*.3,-.55,.76),(s*.2,-.85,.74),(s*.08,-1.05,.73)],width=.045,height=.03,col=gold,trim=gold,inlay=brass,n=20)
    # elbow cap & spur
    g.add_blob((0,.06,0),(.5,.5,.5),iron,24,14)
    g.add_tube(cr([(0,.2,-.3),(0,.42,-.5),(0,.5,-.63),(0,.42,-.72)],6),np.interp(np.linspace(0,1,19),[0,.4,.75,1],[.15,.11,.06,.008]),bone,sides=12)
    for s in (-1,1):
        g.add_tube(cr([(s*.45,-.75,.05),(s*.72,-.85,0),(s*.82,-.95,-.05)],6),np.linspace(.09,.006,13),bone,sides=10)
    for y,r_ in [(-1.52,.42),(-1.60,.44)]:
        g.add_loop((0,y,0),(0,1,0),(1,0,0),r_,r_,.035,gold if y>-1.55 else iron,n=26,sides=8)

# ============================================================ Palm
def palm(g):
    # wrist cuff
    g.add_tube(cr([(0,.12,0),(0,-.04,0),(0,-.14,0)],4),[.41,.43,.42],iron,sides=20)
    for y,r_ in [(.06,.43),(-.1,.44)]:
        g.add_loop((0,y,0),(0,1,0),(1,0,0),r_,r_,.035,gold,n=28,sides=8)
    # hand block
    loft_sections(g,[(.10,0,0),(.06,.34,.24),(-.1,.43,.28),(-.28,.46,.30),(-.46,.48,.27),(-.58,.45,.22),(-.65,.36,.14),(-.68,0,0)],iron,n=24,p=2.5)
    # dorsal plates
    g.add_plate(ellipse(0,-.33,.44,.36,52),z=.30,depth=.12,bulge=.14,col=iron,edge=gold,n=52,bevel=.04)
    g.add_plate(ellipse(0,-.34,.30,.24,40),z=.40,depth=.08,bulge=.10,col=bone,edge=gold,n=44,bevel=.03)
    add_gem(g,(0,-.34,.54),(0,0,1),(0,1,0),.085,cold)
    # knuckle bar
    g.add_tube(cr([(-.5,-.43,.28),(0,-.45,.33),(.5,-.43,.28)],6),.04,gold,sides=10)
    kxs=[-.4065,-.1355,.1355,.4065]
    for kx in kxs:
        g.add_blob((kx,-.43,.30),(.11,.12,.12),brass,16,8)
        g.add_plate(ellipse(kx,-.34,.09,.11,20),z=.43,depth=.05,bulge=.05,col=gold,edge=rim,n=20,bevel=.02)
    # thumb
    g.add_blob((-.37,-.12,.02),(.15,.15,.15),iron,18,10)
    g.add_tube(cr([(-.38,-.12,.02),(-.50,-.30,.08),(-.62,-.43,.13)],5),np.interp(np.linspace(0,1,15),[0,.5,1],[.15,.13,.12]),iron,sides=14)
    g.add_plate(ellipse(-.52,-.27,.15,.17,28,rot=.6),z=.13,depth=.06,bulge=.06,col=bone,edge=gold,n=28,bevel=.025)
    g.add_blob((-.63,-.45,.14),(.12,.12,.12),steel,16,8)
    g.add_tube(cr([(-.63,-.45,.14),(-.74,-.64,.22),(-.83,-.82,.31)],6),np.interp(np.linspace(0,1,17),[0,.4,.8,1],[.12,.105,.06,.02]),bone,sides=12)
    g.add_tube(np.array([(-.83,-.82,.31),(-.85,-.90,.36)]),[.03,.004],pearl,sides=8)
    # palm pad and gold lines
    g.add_blob((0,-.36,-.26),(.40,.30,.12),dark,20,10)
    for s in (-1,1):
        g.add_tube(cr([(s*.12,-.04,.33),(s*.2,-.3,.42),(s*.34,-.5,.36)],6),.018,gold,sides=6)

# ============================================================ Digits
def digits(g):
    for q in [-.4065,-.1355,.1355,.4065]:
        g.add_blob((q,0,0),(.13,.145,.13),iron,18,10)
        g.add_plate(ellipse(q,-.02,.105,.09,24),z=.09,depth=.05,bulge=.06,col=gold,edge=rim,n=24,bevel=.02)
        path=cr([(q,.02,0),(q,-.16,0),(q,-.32,0),(q,-.43,0)],6)
        tt=np.linspace(0,1,len(path)); rr=np.interp(tt,[0,.3,.8,1],[.105,.10,.085,.08])
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=dark
            c[np.sin(tg*pi*4+1)>.4]=iron
            return c
        g.add_tube(path,rr,dark,sides=14,color_fn=cf)
        g.add_plate([(q-.095,-.04),(q+.095,-.04),(q+.105,-.16),(q+.075,-.36),(q,-.43),(q-.075,-.36),(q-.105,-.16)],z=.115,depth=.07,bulge=.10,col=bone,edge=gold,n=28,bevel=.025)
        g.add_relief([(q,-.09,.19),(q,-.24,.205),(q,-.37,.14)],width=.03,height=.02,col=brass,trim=gold,inlay=cold,n=12)
        g.add_loop((q,-.38,0),(0,1,0),(1,0,0),.088,.088,.028,gold,n=18,sides=6)
        g.add_tube(np.array([(q,0,.07),(q*1.12,.10,.13),(q*1.18,.16,.15)]),[.04,.026,.004],bone,sides=8)

# ============================================================ Claws
def claws(g):
    for q in [-.4065,-.1355,.1355,.4065]:
        g.add_blob((q,0,0),(.115,.12,.115),iron,18,10)
        g.add_plate(ellipse(q,-.02,.09,.075,22),z=.08,depth=.05,bulge=.05,col=gold,edge=rim,n=24,bevel=.02)
        splay=q/.4065
        ctrl=[(q*.98,0,0),(q*1.02+splay*.02,-.16,-.025),(q*1.10+splay*.05,-.32,-.07),(q*1.22+splay*.09,-.47,-.14),(q*1.36+splay*.12,-.60,-.23),(q*1.46+splay*.13,-.66,-.30)]
        path=cr(ctrl,8); tt=np.linspace(0,1,len(path))
        rr=np.interp(tt,[0,.22,.5,.8,1],[.105,.10,.075,.048,.003])
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=bone
            c[(tg>.30)&(tg<.38)]=deep
            c[(tg>.62)&(tg<.70)]=ash
            c[(tg>.08)&(tg<.15)]=gold
            c[tg>.9]=pearl
            return c
        prof=np.column_stack([np.cos(np.linspace(0,2*pi,14,endpoint=False)),.62*np.sin(np.linspace(0,2*pi,14,endpoint=False))])
        g.add_tube(path,rr,bone,sides=14,color_fn=cf,profile=prof)
        g.add_plate(ellipse(q*1.06+splay*.02,-.13,.095,.13,24,rot=.12*splay),z=.07,depth=.05,bulge=.07,col=bone,edge=gold,n=26,bevel=.02)
        g.add_tube(np.array([(q,0,.06),(q*1.05,.08,.11),(q*1.08,.13,.13)]),[.035,.022,.003],bone,sides=8)

# ============================================================ Fan (wing)
def fan(g):
    def bone_tube(ctrl,r0,r1,col=bone,sides=10,per=10,bands=()):
        path=cr(ctrl,per); t=np.linspace(0,1,len(path))
        rr=np.interp(t,[0,.55,1],[r0,(r0+r1)*.55,r1])
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=col
            c[np.abs(np.sin(tg*pi*10))<.22]=deep
            for b0,bl in bands: c[(tg>=b0)&(tg<=b0+bl)]=gold
            return c
        g.add_tube(path,rr,col,sides=sides,color_fn=cf)
        return path
    g.add_blob((.1,.35,-.05),(.38,.36,.34),iron,24,14)
    arm_path=bone_tube([(.12,.32,-.05),(.55,1.0,-.06),(1.1,1.8,-.10),(1.7,2.75,-.14),(2.25,3.45,-.12),(2.58,3.78,-.10)],.25,.12,bone,12,10,bands=[(.12,.04),(.32,.04),(.55,.035)])
    g.add_blob((2.58,3.78,-.10),(.28,.28,.26),iron,22,12)
    root=np.array([2.58,3.78,-.10])
    tips=[np.array([4.78,8.70,.02]),np.array([5.18,6.38,-.15]),np.array([4.92,4.16,-.20]),np.array([3.55,2.05,-.15])]
    fingers=[]
    for tip in tips:
        d=tip-root
        out=_n(np.array([d[1],-d[0],0.0]))
        ctrl=[root,root+d*.28+out*.24,root+d*.62+out*.20,tip]
        fingers.append(bone_tube(ctrl,.12,.022,bone,9,10,bands=[(.10,.045),(.42,.04)]))
    trail=bone_tube([(.3,.5,0),(.9,.75,-.05),(1.6,1.1,-.1),(2.4,1.6,-.12),(3.4,2.0,-.15)],.11,.02,bone,8,10,bands=[(.2,.05)])
    def resample(path,n):
        ta=np.linspace(0,1,len(path)); ts=np.linspace(0,1,n)
        return np.column_stack([np.interp(ts,ta,path[:,k]) for k in range(3)])
    n=26; nr=13
    rline=np.linspace(0,1,nr)
    tline=np.linspace(0,1,n)
    def membrane(A,B,sag,notches,col_a=blood,col_b=dark,thick=.05,zbow=.22):
        A=resample(A,n); B=resample(B,n)
        se=1-sag*np.sin(pi*rline)**1.2
        for r0,w,dep in notches:
            se-=dep*np.exp(-((rline-r0)/w)**2)
        se=np.clip(se,.4,1.0)
        Pg=np.zeros((nr,n,3))
        for i,r in enumerate(rline):
            tt=se[i]*tline
            idx=np.clip((tt*(n-1)).astype(int),0,n-2)
            fr=tt*(n-1)-idx
            pa=A[idx]*(1-fr[:,None])+A[idx+1]*fr[:,None]
            pb=B[idx]*(1-fr[:,None])+B[idx+1]*fr[:,None]
            p=pa*(1-r)+pb*r
            p[:,2]+=-zbow*np.sin(pi*r)*(tt**.7)+.05*np.sin((r*5+tt*9)*pi)*np.sin(pi*r)
            Pg[i]=p
        C=mixc(col_a,col_b,np.clip(rline[:,None]*.3+tline[None,:]*.5,0,1))
        g.add_sheet(Pg,C,thick=thick,flip=False)
        ep=[]
        for i,r in enumerate(rline):
            tt=se[i]*np.linspace(0,1,n)
            idx=np.clip((tt*(n-1)).astype(int),0,n-2)
            fr=tt*(n-1)-idx
            pa=A[idx]*(1-fr[:,None])+A[idx+1]*fr[:,None]
            pb=B[idx]*(1-fr[:,None])+B[idx+1]*fr[:,None]
            p=pa*(1-r)+pb*r
            p[-1,2]+=-zbow*np.sin(pi*r)
            ep.append(p[-1])
        g.add_tube(np.array(ep),.035,gold,sides=7)
    membrane(arm_path,fingers[0],.30,[(.12,.06,.10),(.85,.05,.12)])
    membrane(fingers[0],fingers[1],.30,[(.35,.05,.15),(.7,.045,.10)],col_a=mixc(blood,iron,.15),col_b=dark)
    membrane(fingers[1],fingers[2],.28,[(.25,.06,.12),(.68,.05,.16)],col_a=blood,col_b=obsidian)
    membrane(fingers[2],fingers[3],.26,[(.5,.055,.14)],col_a=mixc(blood,obsidian,.2),col_b=dark)
    membrane(fingers[3],trail,.24,[(.3,.06,.10),(.72,.05,.12)],col_a=blood,col_b=dark)
    for pt in [fingers[0][-3],fingers[1][-3],arm_path[10],fingers[2][-4]]:
        g.add_blob(pt+np.array([0,0,.08]),(.05,.05,.05),cold,12,6)
    for ctrl in [[(.1,.4,-.05),(-.02,.9,-.12),(-.08,1.35,-.1)],[(.15,.35,.0),(.35,-.02,.02),(.62,-.18,0)]]:
        g.add_tube(cr(ctrl,6),np.linspace(.1,.008,13),bone,sides=9)

# ============================================================ Willbreaker
def willbreaker(g):
    path=cr([(0,.58,0),(0,0,0),(0,-.55,0)],8); tt=np.linspace(0,1,len(path))
    rr=np.interp(tt,[0,.2,.8,1],[.16,.14,.14,.15])
    g.add_tube(path,rr,leather,sides=20)
    ts=np.linspace(0,1,220)
    sp=np.stack([.166*np.cos(ts*2*pi*7),.52-1.02*ts,.166*np.sin(ts*2*pi*7)],axis=1)
    g.add_tube(sp,.018,brass,sides=6)
    for y in (.5,-.5): g.add_loop((0,y,0),(0,1,0),(1,0,0),.185,.17,.035,gold,n=28,sides=8)
    g.add_loop((0,.62,0),(0,1,0),(1,0,0),.22,.2,.045,gold,n=28,sides=8)
    add_gem(g,(0,.98,0),(0,0,1),(0,1,0),.21,cold)
    for s in (-1,1):
        for zs in (-1,1):
            ctrl=[(s*.12,.63,zs*.1),(s*.28,.80,zs*.16),(s*.31,1.02,zs*.1),(s*.2,1.16,zs*.04),(s*.04,1.19,0)]
            g.add_tube(cr(ctrl,6),np.linspace(.07,.015,19),bone,sides=8)
    g.add_blob((0,-.56,0),(.36,.26,.24),iron,26,14)
    add_eye(g,(0,-.60,.20),(0,0,1),(0,1,0),.155,glow=cold,core=opal,ring=gold)
    for s in (-1,1):
        ctrl=[(s*.18,-.58,0),(s*.55,-.50,.03),(s*.95,-.36,.05),(s*1.16,-.12,.02),(s*1.24,.14,-.02)]
        path=cr(ctrl,10); tt=np.linspace(0,1,len(path))
        rr=np.interp(tt,[0,.4,.75,1],[.17,.13,.075,.012])
        def cf(tg):
            c=np.empty(tg.shape+(3,)); c[:]=bone
            c[(tg>.15)&(tg<.25)]=gold
            c[(tg>.5)&(tg<.58)]=gold
            c[tg>.85]=steel
            return c
        g.add_tube(path,rr,bone,sides=14,color_fn=cf)
        ctrl2=[(s*.25,-.68,0),(s*.52,-.86,-.03),(s*.74,-1.06,-.05)]
        g.add_tube(cr(ctrl2,6),np.linspace(.09,.008,13),iron,sides=10)
    # blade
    ts=np.linspace(0,1,80)
    yb=-.78; yr=-5.45
    ys=yb+(yr-yb)*ts
    base=np.interp(ts,[0,.05,.12,.24,.42,.58,.74,.88,.96,1.0],[.32,.58,.84,.93,.90,.82,.70,.54,.34,0.0])
    wr=base*(1+.035*np.sin(ts*37+1.0)); wl=base*(1+.035*np.sin(ts*33+2.2))
    for b0,dep,wid,side in [(.34,.16,.022,1),(.33,.12,.018,-1),(.62,.14,.02,1),(.70,.12,.022,-1)]:
        e=np.exp(-((ts-b0)/wid)**2)
        if side>0: wr=wr-dep*e
        else: wl=wl-dep*e
    th=np.interp(ts,[0,.3,.7,1],[.125,.11,.08,0.0])
    xc=.025*np.sin(ts*3.0)
    beta=np.linspace(0,2*pi,18,endpoint=False)
    u=np.cos(beta); sb=np.sin(beta)
    Pg=np.zeros((len(beta),len(ts),3))
    Pg[:,:,0]=xc[None,:]+u[:,None]*np.where(u[:,None]>0,wr[None,:],wl[None,:])
    Pg[:,:,1]=ys[None,:]
    Pg[:,:,2]=sb[:,None]*th[None,:]
    Cb=np.empty((len(beta),len(ts),3)); Cb[:]=iron
    edge=np.abs(u)>.86; next_=np.abs(u)>.6
    Cb[edge]=steel; Cb[next_&~edge]=ash; Cb[np.abs(u)<.36]=dark
    g.add_grid(Pg,Cb,cu=True,auto=True)
    er=np.stack([xc+wr,ys,np.zeros_like(ys)],axis=1)
    el=np.stack([xc-wl,ys,np.zeros_like(ys)],axis=1)
    g.add_tube(er,.03,gold,sides=8)
    g.add_tube(el,.03,gold,sides=8)
    sel=slice(2,len(ts)-4)
    for sgn in (1,-1):
        g.add_tube(np.stack([xc[sel],ys[sel],sgn*(th[sel]*.98+.012)],axis=1),.018,cold,sides=7)
        for dx in (-.15,.15):
            zz=th*np.sqrt(np.maximum(0,1-(dx/np.maximum(wr,.01))**2))+.008
            g.add_tube(np.stack([xc[sel]+dx,ys[sel],sgn*zz[sel]],axis=1),.012,gold,sides=6)
    for i0,dx in [(12,.0),(22,.2),(30,-.16),(38,.12),(48,-.1),(56,.06)]:
        y0=ys[i0]; w0=wr[i0]
        zfront=th[i0]*np.sqrt(max(0.0,1-(dx/max(w0,.02))**2))
        out=[(dx,y0+.12),(dx+.055,y0),(dx,y0-.12),(dx-.055,y0)]
        g.add_plate(out,z=zfront+.005,depth=.015,bulge=.02,col=gold,edge=cold,n=12,bevel=.01)
        g.add_plate(out,z=.0,depth=.015,bulge=.02,col=gold,edge=cold,n=12,bevel=.01,tf=flip_z(-zfront-.03))
    g.add_blob((0,-.80,0),(.42,.16,.14),iron,24,12)
    g.add_loop((0,-.80,0),(0,1,0),(1,0,0),.43,.15,.035,gold,n=26,sides=8)
    for side,t0 in [(1,.20),(-1,.44),(1,.70)]:
        i0=int(t0*(len(ts)-1)); x0=(xc[i0]+(wr[i0] if side>0 else -wl[i0])); y0=ys[i0]
        ctrl=[(x0,y0,0),(x0+side*.10,y0+.14,0),(x0+side*.15,y0+.30,0)]
        g.add_tube(cr(ctrl,5),np.linspace(.06,.004,11),steel,sides=8)
    q=np.linspace(0,1,12); r=np.linspace(-1,1,5)
    Q,Rr=np.meshgrid(q,r,indexing='ij')
    xs=.72+.05*np.sin(Q*5)+Rr*.07*(1-.4*Q)
    ys2=-.42-1.15*Q
    zs=-.12+np.sin(Q*7+Rr*2)*.06
    Pg2=np.stack([xs,ys2,zs],axis=2)
    g.add_sheet(Pg2,mixc(blood,obsidian,Q),thick=.04,flip=False)

# ============================================================ Heart and Orrery
def heart(g):
    u=np.linspace(0,2*pi,64,endpoint=False); v=np.linspace(-pi/2,pi/2,33)
    U,V=np.meshgrid(u,v,indexing='ij')
    dirs=np.stack([np.cos(V)*np.cos(U),np.sin(V),np.cos(V)*np.sin(U)],axis=2)
    g.add_grid(dirs*.99,(1.,1.,1.),cu=True)

def orrery(g):
    for i in range(12):
        a0=i*pi/6+.04
        path=arc_path((0,0,0),(0,0,1),(0,1,0),1.15,1.15,a0,pi/6-.12,18)
        g.add_tube(path,.055,gold,sides=10)
        ang=a0-.04
        g.add_plate(ellipse(1.19*np.cos(ang),1.19*np.sin(ang),.18,.055,16,rot=ang),z=.0,depth=.05,bulge=.035,col=brass,edge=rim,n=18,bevel=.02)
        am=a0+(pi/6-.12)/2
        g.add_blob((1.15*np.cos(am),1.15*np.sin(am),.02),(.06,.06,.06),cold,12,6)
    for i in range(8):
        a0=i*pi/4+.02
        path=arc_path((0,0,0),(0,0,1),(0,1,0),.82,.82,a0,pi/4-.16,16)
        g.add_tube(path,.04,brass,sides=9)
        ang=a0-.08
        g.add_plate(ellipse(.84*np.cos(ang),.84*np.sin(ang),.12,.045,14,rot=ang),z=.02,depth=.05,bulge=.04,col=gold,edge=rim,n=16,bevel=.02)
        if i%2==0: add_gem(g,(.82*np.cos(a0+.2),.82*np.sin(a0+.2),.06),(0,0,1),(0,1,0),.05,cold)
    g.add_loop((0,0,0),(0,0,1),(0,1,0),.52,.52,.035,gold,n=48,sides=9)
    for i in range(8):
        a=i*pi/4
        g.add_tube(np.array([(.52*np.cos(a),.52*np.sin(a),0),(.40*np.cos(a+.1),.40*np.sin(a+.1),.01),(.25*np.cos(a+.18),.25*np.sin(a+.18),.02)]),np.linspace(.04,.008,9),brass,sides=8)
        g.add_blob((.52*np.cos(a),.52*np.sin(a),.02),(.05,.05,.05),cold,10,5)
    g.add_plate(ellipse(0,0,.30,.30,24),z=-.08,depth=.05,bulge=.04,col=iron,edge=gold,n=24,bevel=.02)
    add_gem(g,(0,0,.02),(0,0,1),(0,1,0),.19,cold)

# ============================================================ Chains
def chain(g,length):
    a=.15; b=.36; r=.045
    y0=-.42+b+r; y1=length-.42-b-r
    n=max(4,int(round((y1-y0)/.6))+1)
    sp=(y1-y0)/(n-1)
    ph=np.linspace(0,2*pi,40,endpoint=False)
    for k in range(n):
        cy=y0+k*sp
        if k%2==0:
            path=np.stack([a*np.cos(ph),cy+b*np.sin(ph),np.zeros_like(ph)],axis=1)
            nrm=np.array([0,0,1.])
        else:
            path=np.stack([np.zeros_like(ph),cy+b*np.sin(ph),a*np.cos(ph)],axis=1)
            nrm=np.array([1.,0,0])
        linkcol=steel if k%2==0 else iron
        def cf(tg,linkcol=linkcol):
            c=np.empty(tg.shape+(3,)); c[:]=linkcol
            c[(np.abs(tg-.25)<.06)|(np.abs(tg-.75)<.06)]=gold
            return c
        g.add_closed_ring(path,r,linkcol,nrm,n=40,sides=8,color_fn=cf)

# ============================================================ Ambient visibility (.ao)
def visibility(name):
    a=np.fromfile(root/(name+'.spm'),'<f4').reshape(-1,3,9)
    v=a[:,:,:3].reshape(-1,3)
    v=(v-(v.min(0)+v.max(0))*.5)/np.ptp(v,axis=0).max()
    n=a[:,:,3:6].reshape(-1,3)
    p=v.reshape(-1,3,3)
    steps=np.clip(np.ceil(np.linalg.norm(np.ptp(p,axis=1),axis=1)*61),1,20)
    cloud=[v,p.mean(1)]
    for count in [3,6,12,20]:
        mask=(steps>({3:1,6:3,12:6,20:12}[count]))&(steps<=count)
        cell=p[mask]
        b,c=np.triu_indices(count+1)
        weights=np.stack([b,c-b,count-c],1).astype('f')/count
        cloud.append(np.einsum('ki,nij->nkj',weights,cell).reshape(-1,3))
    points=np.concatenate(cloud)
    lit=np.zeros(len(v)); weight=np.zeros(len(v))
    for j in range(32):
        f=(j+.5)/16-1
        angle=j*2.39996323
        right=np.array([cos(angle),sin(angle),0],'f')
        front=np.array([-sin(angle)*np.sqrt(1-f*f),cos(angle)*np.sqrt(1-f*f),f],'f')
        up=np.cross(front,right)
        def dotprod(q,b): return np.einsum('ij,j->i',q,b)
        z=dotprod(points,front)
        pixel=(dotprod(points,right)*88+96).astype(int)+192*(dotprod(points,up)*88+96).astype(int)
        depth=np.full(192*192,-1.,'f')
        np.maximum.at(depth,pixel,z)
        delta=depth[pixel[:len(v)]]-z[:len(v)]
        w=np.maximum(0,dotprod(n,front))
        lit+=w*np.clip(1.7-delta*71,0,1)
        weight+=w
    values=np.rint(255*lit/np.maximum(weight,.001)).astype('u1')
    assert values.size==len(v) and values.max()>160
    values.tofile(root/(name+'.ao'))

def build():
    # Apply the Oryx-faithful forms in BossForms.py for every entry point
    # (both `python ForgeBoss.py` and `Forge.py`).
    import BossForms
    BossForms.apply(globals())
    jobs=[('Crown',crown,False),('Mask',mask,False),('Warden',warden,False),('Arm1',arm,False),('Arm0',arm,True),
          ('Gauntlet',gauntlet,False),('Palm',palm,False),('Digits',digits,False),('Claws',claws,False),
          ('Fan',fan,False),('Willbreaker',willbreaker,False),('Heart',heart,False),('Orrery',orrery,False)]
    for name,fn,mirror in jobs:
        g=Geo(); fn(g); g.write(name,mirror=mirror)
    for nm,L in (('Chain0',12.57),('Chain1',8.07),('Chain2',12.57)):
        g=Geo(); chain(g,L); g.write(nm)
    for name in 'Warden Mask Arm0 Arm1 Crown Fan Gauntlet Orrery Palm Digits Claws Willbreaker'.split():
        visibility(name)

if __name__=='__main__':
    import BossForms
    BossForms.apply(globals())
    build()
