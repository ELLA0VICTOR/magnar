# Shells, straps, boots and hair made as grids: every part is a (rows, cols) sheet of points with its own drawing for colour and relief.
import bpy, numpy as np, cv2, math; from mathutils.bvhtree import BVHTree; from mathutils import Vector; from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates, zoom
from mh import *; from bakelib import smooth, fbm, noise, vnormals
TAU=math.tau
class Body:
    def __init__(s,name):
        z=np.load(f'/tmp/{name}_cl.npz'); h=np.load(f'/tmp/{name}_hi.npz',allow_pickle=True); s.v=z['low']; s.raw=h['low'].astype('f8'); s.W=h['W']; s.H=dict(zip(h['hk'],h['heads'])); V,VT,G=base(); s.f,s.uf=G['body']; s.used=np.unique(s.f); s.hi=h['P'].astype('f8')[np.unique(h['T'])]
        t=np.concatenate([s.f[:,[0,1,2]],s.f[:,[0,2,3]]]); s.tree=BVHTree.FromPolygons(s.v.tolist(),t.tolist()); s.bare=BVHTree.FromPolygons(s.raw.tolist(),t.tolist()); s.kd=cKDTree(s.v[s.used]); s.waist=float(z['waist']); s.boot=float(z['boot'])
        arm=s.W[:,[BONES.index(b+q) for q in'LR' for b in('armA','armB','foreA','foreB','hand')]].sum(1); keep=[q for q in s.f if arm[q].max()<.35]; tt=np.array(keep); tt=np.concatenate([tt[:,[0,1,2]],tt[:,[0,2,3]]]); s.trunk=BVHTree.FromPolygons(s.v.tolist(),tt.tolist())
        hd=s.W[:,BONES.index('head')]; keep=np.array([q for q in s.f if hd[q].min()>.5]); tt=np.concatenate([keep[:,[0,1,2]],keep[:,[0,2,3]]]); s.head=BVHTree.FromPolygons(s.v.tolist(),tt.tolist())
    def outer(s,o,d,far=.6,tree=None):
        """Distance from o along d to the outermost skin."""
        t=tree or s.tree; o=np.array(o,float); d=np.asarray(d,float); o[0]+=.0007 if abs(o[0])<1e-6 and abs(d[0])<1e-3 else 0; hit=t.ray_cast(Vector(o+d*far),Vector(-d),far); return far-hit[3] if hit[0] is not None else np.nan
    def weights(s,P,k=6):
        d,i=s.kd.query(P.reshape(-1,3),k=k); w=1/(d+.004)**2; w/=w.sum(1,keepdims=True); return (s.W[s.used[i]]*w[...,None]).sum(1).reshape(P.shape[:-1]+(-1,))
def frame(a,b,front):
    ax=(b-a)/np.linalg.norm(b-a); f=np.asarray(front,float); f=f-ax*f.dot(ax); f/=np.linalg.norm(f); s=np.cross(ax,f); return ax,f,s
def fixnan(R):
    R=R.copy(); bad=np.isnan(R)
    if bad.any(): i=np.indices(R.shape); from scipy.interpolate import griddata; R[bad]=griddata(np.argwhere(~bad),R[~bad],np.argwhere(bad),method='nearest')
    return R
def limb(body,a,b,front,ang,lo=0,hi=1,rows=48,cols=96,tree=None,blur=2,far=.3,rmax=None):
    """Sheet around a limb. ang=(from,to) in degrees, 0 is the front. Returns smooth skin points and outward directions."""
    a,b=np.asarray(a,float),np.asarray(b,float); ax,f,s=frame(a,b,front); closed=ang[1]-ang[0]>=359.9; th=np.radians(np.linspace(ang[0],ang[1],cols,endpoint=not closed)); t=np.linspace(lo,hi,rows); R=np.empty((rows,cols)); D=np.cos(th)[:,None]*f+np.sin(th)[:,None]*s
    for i,x in enumerate(t):
        o=a+(b-a)*x
        for j in range(cols): R[i,j]=body.outer(o,D[j],far,tree)
    R=fixnan(R)
    if rmax: R=np.minimum(R,rmax)
    R=gaussian_filter(R,(blur,blur),mode=('nearest','wrap' if closed else 'nearest')); O=a+(b-a)*t[:,None]; return O[:,None]+R[...,None]*D[None],np.broadcast_to(D[None],(rows,cols,3)).copy(),closed
def up(A,shape,closed=False,order=3):
    """Resample a sheet to a finer or coarser one."""
    r,c=A.shape[:2]; R,C=shape; y=np.linspace(0,r-1,R); x=np.arange(C)*c/C if closed else np.linspace(0,c-1,C); Y,X=np.meshgrid(y,x,indexing='ij')
    if A.ndim==2: A=A[...,None]; sq=True
    else: sq=False
    if closed: P=6; A=np.concatenate([A[:,-P:],A,A[:,:P]],1); X=X+P
    o=np.stack([map_coordinates(A[...,k],[Y,X],order=order,mode='nearest') for k in range(A.shape[2])],-1); return o[...,0] if sq else o
def gridn(P,closed):
    du=(np.roll(P,-1,1)-np.roll(P,1,1)); dv=np.empty_like(P); dv[1:-1]=P[2:]-P[:-2]; dv[0]=P[1]-P[0]; dv[-1]=P[-1]-P[-2]
    if not closed: du[:,0]=P[:,1]-P[:,0]; du[:,-1]=P[:,-1]-P[:,-2]
    n=np.cross(du,dv); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-12); return n,du,dv
# ---- drawing relief. All pictures: rows go along the part, columns around it.
def canvas(w,h): return np.zeros((h,w),'f4')
def line(im,pts,w,val=1.): cv2.polylines(im,[np.round(np.array(pts)*8).astype(np.int32)],False,float(val),max(1,int(round(w))),cv2.LINE_AA,3); return im
def dot(im,x,y,r,val=1.): cv2.circle(im,(int(x*8),int(y*8)),int(r*8),float(val),-1,cv2.LINE_AA,3); return im
def dome(im,x,y,r,h):
    y0,y1,x0,x1=int(max(0,y-r-1)),int(min(im.shape[0],y+r+2)),int(max(0,x-r-1)),int(min(im.shape[1],x+r+2)); Y,X=np.mgrid[y0:y1,x0:x1]; d=np.hypot(X-x,Y-y)/r; b=np.where(d<1,h*np.sqrt(np.clip(1-d*d,0,1)),0); im[y0:y1,x0:x1]=np.maximum(im[y0:y1,x0:x1],b); return im
def border(w,h,m,closed=False):
    """Distance in pixels from the edge of the sheet."""
    Y,X=np.mgrid[0:h,0:w].astype('f4'); d=np.minimum(Y,h-1-Y); 
    if not closed: d=np.minimum(d,np.minimum(X,w-1-X))
    return d
def rim(d,w,s=2): return smooth(w+s,w-s,d)
def bevel(im,s): return gaussian_filter(im,s)
def warp(P,closed,lo,hi,shape=None):
    """Re-cuts a sheet so its two ends follow curves. lo(u), hi(u) in 0..1 of the rows, u in 0..1 around."""
    r,c=P.shape[:2]; R,C=shape or (r,c); u=np.arange(C)/C if closed else np.linspace(0,1,C); v=np.linspace(0,1,R)[:,None]; l=lo(u)[None] if callable(lo) else np.full((1,C),lo); h=hi(u)[None] if callable(hi) else np.full((1,C),hi); Y=(l+(h-l)*v)*(r-1); X=np.broadcast_to(u*(c if closed else c-1),Y.shape); A=P
    if closed: Q=6; A=np.concatenate([P[:,-Q:],P,P[:,:Q]],1); X=X+Q
    return np.stack([map_coordinates(A[...,k],[Y,X],order=3,mode='nearest') for k in range(3)],-1)
def curve(pts,closed=True):
    """Smooth function through (u, value) points; u in degrees/360 when closed."""
    from scipy.interpolate import PchipInterpolator; p=sorted(pts); x=np.array([q[0] for q in p],float); y=np.array([q[1] for q in p],float)
    if closed: x=np.r_[x[-2:]-1,x,x[:2]+1]; y=np.r_[y[-2:],y,y[:2]]
    f=PchipInterpolator(x,y); return lambda u: f(np.asarray(u))
def part(name,slot,P,closed,h,paint,low,off=.012,w=None,rigid=None,mirror=False,thick=.006,flat=0,skirt=True,double=False):
    """P: smooth sheet on the skin. h: relief in metres at drawing size. off: clearance (number or drawing-size array)."""
    H,W=h.shape; hi=up(P,(H,W),closed); n,_,_=gridn(up(P,(max(24,H//12),max(24,W//12)),closed),closed); n=up(n,(H,W),closed); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    # outward sign: away from the part's own middle line
    mid=hi.mean(1,keepdims=True) if closed else hi.mean((0,1),keepdims=True)
    s=np.sign((n*(hi-mid)).sum(-1).mean()) if closed or not flat else flat; n=n*s; o=np.broadcast_to(off,(H,W)); base_=hi+n*o[...,None]
    col,rough,metal=paint(h,base_); return dict(name=name,slot=slot,closed=closed,P=base_,n=n,h=h,col=col,rough=rough,metal=metal,low=low,w=w,rigid=rigid,mirror=mirror,thick=thick,skirt=skirt,double=double)
def srgb(c): return np.array(c,float)/255
def mix(a,b,t): t=np.asarray(t)[...,None]; return a*(1-t)+b*t
def metalpaint(base,dark,light,rough=.34,wear=1.,seed=0,tint=None,scratch=1.):
    base,dark,light=map(srgb,(base,dark,light))
    def f(h,P):
        S=P+seed*3.1; hh=h*1000; cav=hh-gaussian_filter(hh,14); fine=hh-gaussian_filter(hh,4); n1=fbm(S,9,4); n2=fbm(S,60,3); n3=fbm(S*np.array([1,6,1]),70,2)
        c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.10*n1[...,None]+.05*n2[...,None])
        if tint is not None: c=c*tint(h,P)
        rec=np.clip(-cav*.75-fine*.5+.18*n1,0,1); edge=np.clip(cav*.55+fine*1.1-.12+.22*n2,0,1)*wear
        c=mix(c,dark,rec*.85); c=mix(c,light,np.clip(edge,0,1)*.7); sc=smooth(.52,.62,n3)*.35*scratch; c=mix(c,light,sc*.6)
        r=np.clip(rough+.22*rec-.10*edge+.10*n1+.08*n2+sc*.15,.12,.95); m=np.clip(1-.35*rec,0,1); return c,r,m
    return f
def enamel(base,dark,light,rough=.28,seed=0,edge=None,trimmask=None,trim=None):
    """Lacquered plate with bare metal where 'trimmask' says and on worn edges."""
    base,dark,light=map(srgb,(base,dark,light))
    def f(h,P):
        S=P+seed*2.3; hh=h*1000; cav=hh-gaussian_filter(hh,12); fine=hh-gaussian_filter(hh,3); n1=fbm(S,8,4); n2=fbm(S,55,3); c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.12*n1[...,None]); rec=np.clip(-cav*.7-fine*.4+.12*n1,0,1); c=mix(c,dark,rec*.8)
        w=np.clip(cav*.4+fine*1.2-.35+.35*n2,0,1); r=rough+.1*n1+.2*rec; m=np.full(h.shape,.35); c=mix(c,light,w*.8); m=m+(1-m)*w; r=r+(.3-r)*w
        if trimmask is not None: tc,tr,tm=trim(h,P); t=trimmask; c=mix(c,tc,t); r=r*(1-t)+tr*t; m=m*(1-t)+tm*t
        return c,np.clip(r,.1,.95),np.clip(m,0,1)
    return f
def leather(base,dark,light,rough=.62,seed=0):
    base,dark,light=map(srgb,(base,dark,light))
    def f(h,P):
        S=P+seed*1.7; hh=h*1000; cav=hh-gaussian_filter(hh,10); n1=fbm(S,10,4); n2=fbm(S,140,2); n3=fbm(S,35,3); c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.22*n1[...,None]+.10*n2[...,None]); c=mix(c,dark,np.clip(-cav*.9+.15*n3,0,1)*.8); c=mix(c,light,np.clip(cav*.6-.15+.35*n3,0,1)*.55); return c,np.clip(rough+.12*n1-.1*np.clip(cav,0,1),.3,.95),np.zeros(h.shape)
    return f
def cloth(base,dark,light,seed=0,pattern=None,soil=1.):
    base,dark,light=map(srgb,(base,dark,light))
    def f(h,P):
        S=P+seed*1.3; hh=h*1000; cav=hh-gaussian_filter(hh,16); n1=fbm(S,7,4); n2=fbm(S,220,2); c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.10*soil*n1[...,None]+.09*n2[...,None])
        if pattern is not None: c=pattern(c)
        c=mix(c,dark,np.clip(-cav*.30*(.4+.6*soil)+.06*n1*soil,0,1)*.7); c=mix(c,light,np.clip(cav*.18,0,1)*.4); return c,np.clip(.82+.05*n1,0,1),np.zeros(h.shape)
    return f
def boot(b,side='L',front=(0,0,1),cols=96,rows=(26,30,26),puff=.010,width=1.06):
    """Shin, heel turn, foot: loops around the leg that tip forward into a shoe."""
    H=b.H; k,a,t,tip=[np.array(H[n+side]) for n in('shin','foot','toe','tip')]; F=b.hi; sg=1 if side=='L' else -1; F=F[(F[:,0]*sg>0)&(F[:,1]<b.boot+.05)]; fwd=(t-a)*[1,0,1]; fwd/=np.linalg.norm(fwd); X=np.cross([0,1,0],fwd); loops=[]
    def loop(o,d1,d2,sel):
        p=F[sel]; q=np.c_[(p-o)@d1,(p-o)@d2]; c=(q.max(0)+q.min(0))/2; th=np.linspace(0,TAU,cols,endpoint=False); dirs=np.c_[np.cos(th),np.sin(th)]; sup=((q-c)@dirs.T).max(0); K=np.cos(th[:,None]-th[None]); r=np.where(K>.02,sup[None]/np.maximum(K,.02),9).min(1); return o+(c[0]+np.outer(r,[1])*dirs[:,:1])*d1+(c[1]+np.outer(r,[1])*dirs[:,1:])*d2
    piv=a+fwd*.055+np.array([0,.055,0])
    th=np.linspace(0,TAU,cols,endpoint=False); D=np.cos(th)[:,None]*fwd+np.sin(th)[:,None]*X; ys=np.linspace(b.boot,piv[1]+.012,rows[0]); R=np.empty((rows[0],cols)); O=[]
    for i,y in enumerate(ys):
        q=(y-a[1])/(k[1]-a[1]); o=a+(k-a)*q; o[1]=y; O.append(o); R[i]=[b.outer(o,D[j],.125,b.bare) for j in range(cols)]
    R=gaussian_filter(fixnan(R),(1.2,2),mode=('nearest','wrap'))
    for i in range(rows[0]):
        L=O[i]+R[i][:,None]*D; q=smooth(piv[1]+.05,piv[1]+.012,ys[i])
        if q>0: f=(L-piv)@fwd; L=L-np.clip(f-.004,0,1)[:,None]*fwd*q
        loops.append(L)
    for al in np.linspace(0,math.pi/2,rows[1])[1:]:
        d=-fwd*math.cos(al)+np.array([0,-math.sin(al),0]); nn=np.cross(d,X); rel=F-piv; sel=(np.abs(rel@nn)<.014)&(rel@d>-.004)&(F[:,1]<piv[1]+.012); loops.append(loop(piv,-d,X,sel))
    e=(tip-piv)@fwd+.012
    for x in np.linspace(0,1,rows[2])[1:]:
        z=e*x; o=piv+fwd*z; sel=(np.abs((F-o)@fwd)<.014+.02*(x>.8))&(F[:,1]<piv[1]+.004-.02*x); L=loop(o,np.array([0,1.,0]),X,sel); 
        if x>.72: q=(x-.72)/.28; c=L.mean(0); s_=math.sqrt(max(0,1-q**2.6)); L=c+(L-c)*(s_*.94+.02); L[:,1]=np.minimum(L[:,1],.075-.035*q)
        loops.append(L)
    P=np.array(loops); P=gaussian_filter1d(gaussian_filter1d(P,2.8,axis=0,mode='nearest'),1.5,axis=1,mode='wrap'); n,_,_=gridn(P,True); c=P.mean(1,keepdims=True); n*=np.sign((n*(P-c)).sum()); P=P+n*puff; P[...,1]=np.maximum(P[...,1],-.004); return np.concatenate([P,np.broadcast_to(P[-1].mean(0)+fwd*.004,(1,cols,3))])

def around(body,C,el_lo,el_hi,az,rows=60,tree=None,far=.4,blur=1.5):
    """Sheet over a head. az: list of azimuths in degrees (0 front, + to its left). el_lo/el_hi: functions of azimuth."""
    az=np.asarray(az,float); R=np.empty((rows,len(az))); D=np.empty((rows,len(az),3))
    for j,a in enumerate(az):
        e=np.radians(np.linspace(el_lo(a),el_hi(a) if callable(el_hi) else el_hi,rows)); q=np.radians(a); D[:,j]=np.c_[np.cos(e)*np.sin(q),np.sin(e),np.cos(e)*np.cos(q)]
        for i in range(rows): R[i,j]=body.outer(C,D[i,j],far,tree)
    R=fixnan(R); R=gaussian_filter(R,(blur,blur),mode='nearest'); return np.asarray(C)+R[...,None]*D
def lerpf(pts): 
    x,y=zip(*pts); return lambda a: float(np.interp(a,x,y))
def rivets(h,xs,ys,r,ht):
    for x,y in zip(xs,ys): dome(h,x,y,r,ht)
    return h
def lames(H,W,n,step,curve_=0,round_=.0):
    """Overlapping bands: height climbs along the part then drops at each edge. Returns (relief, distance to the nearest band edge in rows)."""
    Y,X=np.mgrid[0:H,0:W].astype('f4'); c=curve_*np.cos((X/W-.5)*TAU*.5); t=(Y+c*H/n)/(H/n); f=t-np.floor(t); return step*f, np.minimum(f,1-f)*(H/n), f
