# Costume maker: sheets that fit a body, and a drawing board for straps, stitches, buckles, rivets, chains and cracks on them.
from parts import *
class Fit:
    """Knows one body and gives sheets that follow it."""
    def __init__(s,name):
        s.b=Body(name); s.H=s.b.H; s.name=name; s.y0=s.H['hips'][1]; s.y1=s.H['neck'][1]; s.zc=-.02 if s.b.H['armAL'][0]>.2 else -.005; s.out=[]
    def y(s,t): return s.y0+t*(s.y1-s.y0)
    def torso(s,lo,hi,top=1.02,bot=.05,rows=72,blur=2.4):
        """lo, hi: height (0 hips, 1 neck) of the upper and lower edge at places around: 0 back, .25 her left, .5 front, .75 her right."""
        P,_,_=limb(s.b,(0,s.y(top),s.zc),(0,s.y(bot),s.zc),(0,0,1),(-180,180),rows=rows,cols=144,tree=s.b.trunk,blur=blur); f=lambda t:(top-t)/(top-bot); return warp(P,True,curve([(u,f(t)) for u,t in lo]),curve([(u,f(t)) for u,t in hi]),(rows,144))
    def ring(s,t0,t1,rows=20,blur=2.2,tree=None,**k): P,_,_=limb(s.b,(0,s.y(t0),s.zc),(0,s.y(t1),s.zc),(0,0,1),(-180,180),rows=rows,cols=120,tree=tree or s.b.trunk,blur=blur,**k); return P
    def strap(s,sd,x0,x1,t,wide=196):
        sg=1 if sd=='L' else -1; P,_,_=limb(s.b,(sg*x0,s.y(t),s.zc),(sg*x1,s.y(t),s.zc),(0,0,1),(-wide,2) if sg>0 else (-2,wide),rows=14,cols=60,tree=s.b.trunk,blur=1.5,far=.27*(s.y1-s.y0)); return P
    def shoulder(s,sd,lo,hi,ang=(-118,118),up=.075,rows=30,blur=1.6,f=(.55,.85,0)):
        sg=1 if sd=='L' else -1; a,e=s.H['armA'+sd],s.H['foreA'+sd]; ax=(e-a)/np.linalg.norm(e-a); P,_,_=limb(s.b,a-ax*up,e,np.array([sg*f[0],f[1],f[2]]),ang,lo,hi,rows=rows,cols=70,tree=s.b.tree,blur=blur); return P
    def forearm(s,lo=-.10,hi=1.0,ang=(-180,180),cut=None,end=None,rows=44,blur=1.6,far=.13):
        a,w=s.H['foreAL'],s.H['handL']; P,_,cl=limb(s.b,a,w,np.array([1,.55,-.15]),ang,lo,hi,rows=rows,cols=90,tree=s.b.tree,blur=blur,far=far); return warp(P,cl,curve(cut,cl) if cut else 0,curve(end,cl) if end else 1,(rows,90))
    def hand(s,lo=.02,hi=1.1,ang=(-75,75)): return limb(s.b,s.H['handL'],s.H['knuckleL'],np.array([.75,.62,.2]),ang,lo,hi,rows=18,cols=36,tree=s.b.tree,blur=1.2)[0]
    def shin(s,lo=.02,hi=.9,ang=(-128,128),cut=None,end=None,rows=48,cols=70,blur=2.2):
        P,_,cl=limb(s.b,s.H['shinL'],s.H['footL'],(.12,0,1),ang,lo,hi,rows=rows,cols=cols,tree=s.b.tree,blur=blur,far=.17); return warp(P,cl,curve(cut,cl) if cut else 0,curve(end,cl) if end else 1,(rows,cols))
    def knee(s,up=.10,dn=.085,ang=(-100,100),cut=((0,.3),(.5,0),(1,.3)),end=((0,.7),(.5,1),(1,.7))):
        k=s.H['shinL']; u=s.H['thighL']-k; u=u/np.linalg.norm(u); P,_,_=limb(s.b,k+u*up,k-u*dn,(.12,0,1),ang,0,1,rows=30,cols=46,tree=s.b.tree,blur=2.5,far=.2); return warp(P,False,curve(cut,False),curve(end,False),(30,46))
    def thigh(s,lo,hi,ang=(-60,60),f=(1,0,.18),cut=None,end=None,rows=24): P,_,_=limb(s.b,s.H['thighL']+np.array([0,.03,0]),s.H['shinL'],f,ang,lo,hi,rows=rows,cols=44,tree=s.b.tree,blur=2.4,far=.22); return warp(P,False,curve(cut,False) if cut else 0,curve(end,False) if end else 1,(rows,44))
    def eye(s): return joints(s.b.raw)['eye.L'][0]
    def head(s,el,eh,az,up=.035,back=.085,rows=64,blur=1.5): e=s.eye(); C=np.array([0,e[1]+up,e[2]-back]); return around(s.b,C,el,eh,az,rows=rows,tree=s.b.head,blur=blur),C
    def hang(s,x0,z,sg,y0,wd,L,flare=.22,r=24,c=16,curl=.028,side=None):
        """A hanging panel. sg +1 front, -1 back; side: +1/-1 hangs at the hip instead."""
        v=np.linspace(0,1,r)[:,None]; x=np.linspace(-1,1,c)[None]
        if side: P=np.stack([np.broadcast_to(side*(z+.02*v-curl*x**2*(1-.3*v)),(r,c)),np.broadcast_to(y0-v*L,(r,c)),-side*x*(wd*(1+flare*v))+x0],-1)
        else:
            P=np.stack([x0+x*(wd*(1+flare*v)),np.broadcast_to(y0-v*L,(r,c)),sg*(z+.012*v-curl*x**2*(1-.4*v))],-1)
            if sg<0: P=P[:,::-1]
        return P
    def front(s,x,ys,sg=1): return max(s.b.outer((x,yy,0),(0,0,sg),.4,s.b.tree) for yy in ys)
    def add(s,p): s.out.append(p); return p
class Sheet:
    """Relief in metres plus named colour masks."""
    def __init__(s,W,H,closed=False): s.W,s.H=W,H; s.h=canvas(W,H); s.d=border(W,H,0,closed); s.Y,s.X=np.mgrid[0:H,0:W].astype('f4'); s.m={}; s.glow=np.zeros((H,W),'f4'); s.closed=closed
    def M(s,n):
        if n not in s.m: s.m[n]=np.zeros((s.H,s.W),'f4')
        return s.m[n]
    def mark(s,n,a): s.m[n]=np.maximum(s.M(n),np.clip(a,0,1)); return s
    def clear(s,a,names=None):
        for k in names or s.m: s.m[k]=s.m[k]*(1-a)
    def edge(s,w=16,ht=.0035,mat='trim',groove=True):
        t=rim(s.d,w,3); s.h+=ht*t; 
        if groove: s.h-=ht*.55*rim(np.abs(s.d-w-7),3.5,2)
        if mat: s.mark(mat,t)
        return s
    def stroke(s,pts,w,ht,bev=1.6,mat=None,groove=False):
        g=line(canvas(s.W,s.H),pts,w,1); q=bevel(g,bev); s.h+=(-ht if groove else ht)*q
        if mat: s.mark(mat,bevel(g,.8))
        return s
    def seam(s,pts,ht=.0022,w=4): return s.stroke(pts,w,ht,1.4,'dark',True)
    def rivet(s,pts,r=9,ht=.0045,mat='metal'):
        g=canvas(s.W,s.H)
        for x,y in pts: dome(s.h,x,y,r,ht+float(s.h[int(np.clip(y,0,s.H-1)),int(np.clip(x,0,s.W-1))])); cv2.circle(g,(int(x),int(y)),int(r),1.,-1,cv2.LINE_AA)
        if mat: s.mark(mat,g)
        return s
    def along(s,pts,gap):
        p=np.array(pts,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; n=max(2,int(L[-1]/gap)); t=np.linspace(0,L[-1],n+1); return np.c_[np.interp(t,L,p[:,0]),np.interp(t,L,p[:,1])]
    def stitch(s,pts,gap=17,ln=10,w=3.4,ht=.0013,mat='thread'):
        q=s.along(pts,gap); d=np.gradient(q,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); g=canvas(s.W,s.H)
        for a,b_ in zip(q,d): line(g,[a-b_*ln/2,a+b_*ln/2],w,1)
        s.h+=ht*bevel(g,.9)-.0006*bevel(line(canvas(s.W,s.H),pts,w+3,1),1.5); s.mark(mat,bevel(g,.5)); return s
    def strap(s,pts,w=40,ht=.0035,mat='strap',st=True,buckle=None,holes=False):
        g=line(canvas(s.W,s.H),pts,w,1); q=bevel(g,1.6); s.clear(np.clip(q*1.2-.1,0,1)); s.h=s.h*(1-q*.55)+ht*q; s.mark(mat,bevel(g,.7)); p=np.array(pts,float); d=np.gradient(p,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); nn=np.c_[-d[:,1],d[:,0]]
        if st: [s.stitch((p+nn*k*(w/2-6)).tolist(),13,7,2.4,.0009) for k in(-1,1)]
        if holes:
            for x,y in s.along(pts,34)[1:-1]: cv2.circle(g:=canvas(s.W,s.H),(int(x),int(y)),4,1.,-1,cv2.LINE_AA); s.h-=.002*bevel(g,1); s.mark('dark',g)
        if buckle is not None:
            for t in np.atleast_1d(buckle): q=s.along(pts,4); i=int(np.clip(t*(len(q)-1),1,len(q)-2)); s.buckle(*q[i],w*.95,w*1.28,math.atan2(*(q[i+1]-q[i-1])[::-1]))
        return s
    def buckle(s,x,y,a,b_,ang=0,mat='metal'):
        c,q=math.cos(ang),math.sin(ang); u=(s.X-x)*c+(s.Y-y)*q; v=-(s.X-x)*q+(s.Y-y)*c; r=np.maximum(np.abs(u)-a/2,np.abs(v)-b_/2); fr=smooth(1.5,-1,np.abs(r+4)-4.5); pr=smooth(3.4,1.6,np.abs(v))*smooth(1,-1,np.abs(u-a*.1)-a*.55); g=np.clip(fr+pr,0,1); s.clear(g); s.h+=.0050*bevel(g,1.4); s.mark(mat,g); return s
    def chain(s,pts,size=26,mat='metal',ht=.006):
        q=s.along(pts,size*.72); d=np.gradient(q,axis=0); hh=np.zeros_like(s.h); g=np.zeros_like(s.h)
        for i,(a,b_) in enumerate(zip(q,d)):
            an=math.atan2(b_[1],b_[0]); c,k=math.cos(an),math.sin(an); x0,x1,y0,y1=[int(v) for v in(max(0,a[0]-size),min(s.W,a[0]+size),max(0,a[1]-size),min(s.H,a[1]+size))]
            if x1<=x0 or y1<=y0: continue
            X,Y=s.X[y0:y1,x0:x1]-a[0],s.Y[y0:y1,x0:x1]-a[1]; u=X*c+Y*k; v=-X*k+Y*c; flat=i%2==0; r=np.hypot(np.maximum(np.abs(u)-size*.26,0),v*(1 if flat else 2.6)); w=size*.115 if flat else size*.16; R=size*.30 if flat else size*.16; t=np.clip(1-((r-R)/w)**2,0,1); t=np.sqrt(t); hh[y0:y1,x0:x1]=np.maximum(hh[y0:y1,x0:x1],t*(1 if flat else 1.25)); g[y0:y1,x0:x1]=np.maximum(g[y0:y1,x0:x1],(t>.15))
        g=bevel(g,.6); s.clear(np.clip(g,0,1)); sh=bevel(line(canvas(s.W,s.H),pts,size*.9,1),3); s.mark('dark',sh*.75*(1-g)); s.h=s.h*(1-g*.4)+ht*hh; s.mark(mat,g); return s
    def crackle(s,cell=120,w=3.2,seed=0,ht=.0016,mat='gold',keep=.75,warp_=.35,region=None,shift=.0012):
        """A broken pot mended with metal: a few big shards with bright seams between them."""
        from scipy.spatial import cKDTree; rng=np.random.default_rng(seed); n=max(5,int(s.W*s.H/cell**2)); p=np.c_[rng.uniform(0,s.W,n),rng.uniform(0,s.H,n)]; w1=noise(np.stack([s.X/cell*1.7+seed,s.Y/cell*1.7,s.X*0+1.5],-1).reshape(-1,3).astype('f8')).reshape(s.H,s.W); w2=noise(np.stack([s.X/cell*1.7,s.Y/cell*1.7+seed,s.X*0+7.5],-1).reshape(-1,3).astype('f8')).reshape(s.H,s.W); w3=noise(np.stack([s.X/9,s.Y/9,s.X*0+3.],-1).reshape(-1,3).astype('f8')).reshape(s.H,s.W)
        q=np.c_[(s.X+(w1*warp_*cell+w3*2.)).ravel(),(s.Y+(w2*warp_*cell+w3*2.)).ravel()]; P=np.r_[p,p+[s.W,0],p-[s.W,0]] if s.closed else p; idx=np.r_[np.arange(n)]*1; d,i=cKDTree(P).query(q,k=2); i=i%n; e=((d[:,1]-d[:,0])/2).reshape(s.H,s.W); a,b_=i[:,0].reshape(s.H,s.W),i[:,1].reshape(s.H,s.W); lo,hi=np.minimum(a,b_),np.maximum(a,b_); on=((lo*7349+hi*9151+seed*77)%1000/1000.)<keep; on=bevel(on.astype('f4'),1.2); wide=w*(1+.45*w1); g=smooth(wide,wide*.45,e)*on
        if region is not None: g=g*region
        tone=((a*577+seed*31)%97/97.); s.h+=ht*bevel(g,1.1)+shift*bevel((tone-.5)*on,1.); s.mark(mat,g); s.tone=tone; return s
    def paint(s,base,**mats):
        """base paint, then each named mask with its own paint in the order given."""
        def f(h,P):
            c,r,m=base(h,P)
            for n,p in mats.items():
                if n in s.m and s.m[n].max()>0: c2,r2,m2=p(h,P); t=np.clip(s.m[n],0,1); c=mix(c,c2,t); r=r*(1-t)+r2*t; m=m*(1-t)+m2*t
            return c,r,m
        return f
def flat(col,rough=.6,metal=0.,var=.12,seed=0):
    col=srgb(col); return lambda h,P: (np.broadcast_to(col,h.shape+(3,))*(1+var*fbm(P+seed,30,3)[...,None]),np.full(h.shape,rough),np.full(h.shape,float(metal)))
def iron(base=(78,74,70),dark=(20,18,17),light=(150,146,140),rust=(128,62,30),amt=.5,rough=.46,seed=0,run=True):
    """Old steel plate: dark pits, bright worn edges and rust that runs downwards."""
    A=metalpaint(base,dark,light,rough=rough,seed=seed); R=srgb(rust); R2=srgb((66,30,18))
    def f(h,P):
        c,r,m=A(h,P); S=P+seed*1.9; n1=fbm(S,11,5); n2=fbm(S*np.array([1,.16,1]),60,4) if run else fbm(S,40,4); n3=fbm(S,150,2); hh=h*1000; rec=np.clip(-(hh-gaussian_filter(hh,12))*.5,0,1); k=np.clip(smooth(.12,.55,n1+.55*n2+rec*.6-(.5-amt)),0,1); rc=mix(np.broadcast_to(R,c.shape),R2,np.clip(.5+n3+.6*n1,0,1)); return mix(c,rc,k*.92),r*(1-k)+.88*k,m*(1-k*.92)
    return f
def porcelain(base=(228,224,214),seed=0,s=None):
    base=srgb(base)
    def f(h,P):
        S=P+seed*2.1; n1=fbm(S,7,4); n2=fbm(S,60,3); n3=np.abs(fbm(S,38,3)); hh=h*1000; cav=hh-gaussian_filter(hh,12); c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.05*n1[...,None])
        if s is not None and hasattr(s,'tone'): c=c*(1-.13*s.tone[...,None]); 
        c=mix(c,srgb((150,138,122)),np.clip(-cav*.6+.22*smooth(.1,.6,n1),0,1)*.6); c=mix(c,srgb((104,92,80)),smooth(.018,.006,n3)*.32); return c,np.clip(.20+.10*n1+.06*n2+.3*np.clip(-cav,0,1),.1,.9),np.zeros(h.shape)
    return f
def bone(base=(214,198,164),seed=0):
    base=srgb(base)
    def f(h,P):
        S=P+seed*2.7; n1=fbm(S,9,4); n2=fbm(S*np.array([1,.2,1]),160,3); n3=fbm(S,260,2); hh=h*1000; cav=hh-gaussian_filter(hh,10); c=np.broadcast_to(base,h.shape+(3,)).copy()*(1+.08*n1[...,None]+.06*n2[...,None]); c=mix(c,srgb((96,70,44)),np.clip(-cav*.75+.30*smooth(.0,.6,n1)+.10*n2,0,1)*.78); c=mix(c,srgb((240,232,210)),np.clip(cav*.5-.1,0,1)*.5); c=mix(c,srgb((70,50,34)),smooth(.35,.55,n3)*.35); return c,np.clip(.46+.12*n1-.12*np.clip(cav,0,1),.2,.95),np.zeros(h.shape)
    return f
thread=lambda c=(206,186,150): flat(c,.8)
DARK=flat((10,8,8),.9,0,.05)
def fold(s,k=2.3,amp=.0055,wob=.8,ph=0): 
    a=smooth(0,.45,s.Y/s.H)*.75+.25; s.h+=amp*a*np.sin(s.X/s.W*TAU*k+wob*np.sin(s.Y/150+ph)+ph)+amp*.45*np.sin(s.X/s.W*TAU*(k*2.2)+s.Y/85+ph)*a; return s
def ragged(s,n=9,depth=70,seed=0):
    """Bottom edge torn to strips: returns a mask of what is left."""
    rng=np.random.default_rng(seed); x=np.linspace(0,s.W,n*3+1); y=s.H-depth*rng.uniform(0,1,len(x))*(np.arange(len(x))%3!=1); return smooth(-3,3,np.interp(s.X[0],x,y)[None]-s.Y)
