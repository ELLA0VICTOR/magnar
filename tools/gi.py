from scipy.ndimage import maximum_filter,gaussian_filter
# Robe maker: jackets that go over the shoulders in one piece and cross in front, loose sleeves, one skirt, sashes, wraps, cloth shoes, beads.
from kit import *
def tree_of(b,sel):
    q=b.f[sel]; t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); return BVHTree.FromPolygons(b.v.tolist(),t.tolist())
def hull(R,th,k=.9):
    """Cloth does not follow a hollow: each ring is stretched over it. R: rows of radii at the angles th."""
    K=np.cos(th[:,None]-th[None]); sup=(R[:,None,:]*K[None]).max(2); lim=np.where(K>.05,1/np.maximum(K,.05),0); r=np.where(lim[None]>0,sup[:,None,:]*lim[None],9.).min(2); return R*(1-k)+r*k
class Gi(Fit):
    def __init__(s,name):
        super().__init__(name); b=s.b; I=lambda *n: [BONES.index(k) for k in n]; arm=b.W[:,I(*[k+q for q in'LR' for k in('armA','armB','foreA','foreB','hand')])].sum(1); hd=b.W[:,I('head','neck')].sum(1)
        s.shell=tree_of(b,(arm[b.f].max(1)<.45)&(hd[b.f].max(1)<.6)); s.armt=tree_of(b,arm[b.f].min(1)>.25); s.L=s.y1-s.y0
    def tt(s,P): return (P[...,1]-s.y0)/s.L
    def robe(s,low=.02,top=62,mid=.70,rows=84,cols=160,blur=(3.,3.),cross=.60,wide=.075,vee=True):
        """Neck to hip height `low` as one sheet. Row 0 is the neck. u: 0 back, .25 her left, .5 front, .75 her right. With vee the front is cut to the crossing lapels."""
        th=np.linspace(-math.pi,math.pi,cols,endpoint=False); H=np.c_[-np.sin(th),0*th,np.cos(th)]; nu=int(rows*.42); R=np.empty((rows,cols)); O=np.empty((rows,3)); D=np.empty((rows,cols,3))
        for i in range(rows):
            if i<nu: e=np.radians((top+9*smooth(-.2,-.9,np.cos(th)))*(1-i/nu))[:,None]; O[i]=(0,s.y(mid),s.zc); D[i]=H*np.cos(e)+np.array([0,1.,0])*np.sin(e)
            else: O[i]=(0,s.y(mid+(low-mid)*(i-nu)/(rows-1-nu)),s.zc); D[i]=H
            R[i]=[s.b.outer(O[i],D[i,j],.42,s.shell) for j in range(cols)]
        R=hull(fixnan(R),th); R=gaussian_filter(R,blur,mode=('nearest','wrap')); P=O[:,None]+R[...,None]*D; s.wide,s.cross=wide,cross; s.xl=lambda t: wide-(.98-t)*wide/(.98-cross)
        if vee:
            t=s.tt(P); inside=(t>cross)&(np.abs(P[...,0])<s.xl(t))&(np.cos(th)[None]>.15); last=np.where(inside.any(0),rows-1-np.argmax(inside[::-1],0)+1,0)/(rows-1); last=gaussian_filter1d(last,1.0,mode='wrap'); P=warp(P,True,lambda u: np.interp(u,np.arange(cols+1)/cols,np.r_[last,last[:1]]),1.,(rows,cols))
        return P
    def lapel(s,q,P,wd=.044,mat='trim',pipe='gold',step=.0055,rows=3):
        """Draws the crossing: her left side lies on top. Band along the neck and down to the hip, with sewn rows."""
        PQ=up(P,(q.H,q.W),True); t=s.tt(PQ); X=PQ[...,0]; front=PQ[...,2]>s.zc+.02; dl=X-s.xl(t); E1=PQ[0]; ln=PQ[front&(np.abs(dl)<.0012)&(t<s.cross+.02)]; d1=cKDTree(E1).query(PQ)[0]; d2=cKDTree(ln).query(PQ)[0] if len(ln) else d1*0+9
        over=np.where(front,smooth(-.0015,.0015,dl),0); d1=np.where(front&(dl>0)&(X<0),9,d1); d=np.where(front&(dl>0),np.minimum(d1,d2),d1); band=smooth(wd+.0012,wd-.0012,d); q.h+=step*bevel(over*(t<s.cross+.1),1.6)+.0034*bevel(band,1.8); q.mark(mat,band)
        for k in range(1,rows+1): q.h-=.0011*bevel(smooth(.0016,.0006,np.abs(d-wd*k/(rows+1))),1.)
        if pipe: g=smooth(.0032,.0020,np.abs(d-wd)); q.mark(pipe,g); q.h+=.0018*bevel(g,1.)
        s.PQ,s.over,s.band=PQ,over,band; return PQ
    def sleeve(s,l0,l1,rows=46,cols=72,blur=1.8,droop=.0,rmax=.12):
        """Along her left arm. 0 shoulder, 1 elbow, 2 wrist. droop: how far the underside hangs at the hem."""
        A,E_,W=[np.array(s.H[k]) for k in('armAL','foreAL','handL')]; d1=(E_-A)/np.linalg.norm(E_-A); d2=(W-E_)/np.linalg.norm(W-E_); th=np.linspace(-math.pi,math.pi,cols,endpoint=False); P=np.empty((rows,cols,3)); R=np.empty((rows,cols)); C=[];DD=[]
        for i,x in enumerate(np.linspace(l0,l1,rows)):
            c=A+(E_-A)*x if x<1 else E_+(W-E_)*(x-1); k=smooth(.80,1.20,x); ax=d1*(1-k)+d2*k; ax/=np.linalg.norm(ax); f=np.array([0,1.,0]); f=f-ax*f.dot(ax); f/=np.linalg.norm(f); sd=np.cross(ax,f); D=np.cos(th)[:,None]*f+np.sin(th)[:,None]*sd; C.append(c);DD.append(D); R[i]=[s.b.outer(c,D[j],.16,s.armt) for j in range(cols)]
        R=np.minimum(gaussian_filter(np.minimum(fixnan(R),rmax),(blur,blur),mode=('nearest','wrap')),rmax); C=np.array(C);DD=np.array(DD); P=C[:,None]+R[...,None]*DD; v=np.linspace(0,1,rows)[:,None]; P[...,1]-=droop*v**1.8*np.clip(-np.cos(th),0,1)[None]**1.5; return P
    def ring(s,t0,t1,rows=20,blur=2.2,**k):
        P=Fit.ring(s,t0,t1,rows,blur,**k); c=np.array([0,0,s.zc]); Q=P-c; r=np.hypot(Q[...,0],Q[...,2]); th=np.arctan2(-Q[0,:,0],Q[0,:,2]); r2=hull(r,th,1.); P[...,0]=Q[...,0]*r2/r; P[...,2]=Q[...,2]*r2/r+s.zc; return P
    def skirt(s,t0,t1,rows=34,blur=(2.,4.)):
        th=np.linspace(-math.pi,math.pi,144,endpoint=False); H=np.c_[-np.sin(th),0*th,np.cos(th)]; ys=np.linspace(s.y(t0),s.y(t1),rows); R=np.array([[s.b.outer((0,y,s.zc),h,.42,s.b.trunk) for h in H] for y in ys]); R=hull(fixnan(R),th,1.); R=np.maximum.accumulate(gaussian_filter(R,blur,mode=('nearest','wrap')),0); return np.c_[0*ys,ys,0*ys+s.zc][:,None]+R[...,None]*H[None]
    def skirtw(s,most=.80,hold=.15):
        """Skirts hang from the hips and follow each thigh more and more towards the hem."""
        def f(P): v=np.linspace(0,1,P.shape[0])[:,None]; k=most*smooth(hold,1.,v)*np.where(P[...,2]>s.zc,1.,.80); l=smooth(-.10,.10,P[...,0]); return {'hips':1-k,'thighL':k*l,'thighR':k*(1-l)}
        return f
    def beads(s,n=26,r=.0135,drop=.36,lie=.012,cols=8,k=4):
        """A string of round beads that lies on the chest and goes round the neck."""
        a=np.linspace(0,TAU,240,endpoint=False); yb=s.y(1.03); pts=[]
        for q in a:
            f=.5+.5*math.cos(q); x=-.092*math.sin(q)*(1-.10*f); y=yb-(drop*s.L)*f**2.2; z0=(0 if f>.5 else 0); h=s.b.outer((x,y,s.zc),(0,0,1. if f>.36 else -1.),.34,s.b.trunk); pts.append((x,y,h if h==h else .05,f))
        p=np.array(pts); sg=np.where(p[:,3]>.36,1,-1); z=s.zc+sg*(p[:,2]+lie); z=gaussian_filter1d(z,9,mode='wrap'); path=np.c_[p[:,0],p[:,1],z]; path=gaussian_filter1d(path,3,axis=0,mode='wrap'); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[path,path[:1]],axis=0),axis=1))]; g=np.linspace(0,L[-1],n*k*4+1); C=np.stack([np.interp(g,L,np.r_[path[:,j],path[:1,j]]) for j in range(3)],1); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); u=np.cross(T,(0,0,1.)); u/=np.linalg.norm(u,axis=1,keepdims=True); w=np.cross(T,u); th=np.linspace(0,TAU,32,endpoint=False); ph=(np.arange(len(g))/(k*4))%1; R=r*np.sqrt(np.clip(1-(2*ph-1)**2,.06,1)); return C[:,None]+(np.cos(th)[None,:,None]*u[:,None]+np.sin(th)[None,:,None]*w[:,None])*R[:,None,None],ph
def drape(q,PQ,amp=.0045,f=(20,5,20),seed=0,sharp=1.):
    """Soft long folds: stretched noise folded into ridges."""
    n=fbm(PQ*np.array([1.,f[1]/f[0],1.])+seed*3.7,f[0],3); r=1-np.abs(n)*2.6; q.h+=(amp*np.clip(r,-.6,1)**1).astype('f4')*sharp; return q
def pull(q,PQ,frm,to,n=7,amp=.005,spread=.16,seed=0):
    """Folds that run from one point of tension towards another."""
    frm,to=np.array(frm,float),np.array(to,float); d=to-frm; L=np.linalg.norm(d); d/=L; r=PQ-frm; t=(r@d)/L; o=r-(r@d)[...,None]*d; side=np.cross(d,(0,0,1.)); a=(o@side)/(.03+.10*np.clip(t,0,1)); q.h+=(amp*np.sin(a*n+seed+1.2*np.sin(t*4+seed))*np.exp(-(np.linalg.norm(o,axis=-1)/spread)**2)*smooth(-.05,.15,t)*smooth(1.25,.5,t)).astype('f4'); return q
def seg(x,y,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay; t=np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy),0,1); return np.hypot(x-ax-t*dx,y-ay-t*dy)
def wrapped(q,step=46,slant=.35,ht=.0030,seed=0,cross=False):
    """Bandage wound round and round; every turn lies on the one before."""
    y=q.Y+slant*step*np.sin(q.X/q.W*TAU+seed)+4*np.sin(q.X/60+seed); f=(y/step)%1; q.h+=(ht*(1-f)**.7).astype('f4'); q.mark('dark',.55*smooth(.10,.0,f)+.0*q.X)
    if cross:
        z=np.abs(((q.X/q.W*2+ (q.Y/q.H)*2.0)%1)-.5); z2=np.abs(((q.X/q.W*2-(q.Y/q.H)*2.0)%1)-.5)
        for a,hh in((z,.0032),(z2,.0040)): g=smooth(.105,.085,a); q.h+=hh*bevel(g,1.6); q.mark('cord',g); q.mark('dark',.5*smooth(.02,.0,np.abs(a-.11)))
    return q
def tuck(q,a,b,p=1.6):
    """How far a sleeve stands off the arm: it starts under the jacket and widens to the hem."""
    v=np.linspace(0,1,q.H)[:,None]; return -.006+(a+.006)*smooth(.02,.24,v)+b*v**p
def hem(q,w,mat='trim',pipe='gold',end=1):
    d=q.H-1-q.Y if end else q.Y; g=smooth(w+1.5,w-1.5,d); q.h+=.0022*bevel(g,1.4); q.mark(mat,g)
    if pipe: p=smooth(4.2,2.6,np.abs(d-w-3)); q.mark(pipe,p); q.h+=.0014*bevel(p,1.)
    for k in(.33,.66): q.h-=.0010*bevel(smooth(2.6,1.2,np.abs(d-w*k)),.8)
    return q
def linen(c,seed=0,dk=.55,lt=1.12): return cloth(c,tuple(v*dk for v in c),tuple(min(255,v*lt+10) for v in c),seed=seed,soil=.3)
def shoe(s,wrapc,shoec,solec,cord=None,puff=.010,seed=0,strap=None):
    """Cloth shoe with a flat sole, the shin wound in bandage above it."""
    b=s.b; H=s.H; B=boot(b,puff=puff,width=1.03); q=Sheet(480,900,True); W,Hh=q.W,q.H; PP=up(B,(Hh,W),True); y=PP[...,1]; fwd=(H['toeL']-H['footL'])*[1,0,1]; fwd/=np.linalg.norm(fwd); al=(PP-H['footL'])@fwd; ank=.105+.020*np.sin(np.clip(al/.1,-1,1)); sh=smooth(.006,-.006,y-ank+.62*np.clip(al-.02,0,.075)*smooth(.02,.05,y)); sole=smooth(.020,.015,y); w=Sheet(W,Hh,True); wrapped(w,40,.5,.0034,seed); 
    if cord:
        cc=Sheet(W,Hh,True); f1=np.abs(((q.X/W*2+y*7.5)%1)-.5); f2=np.abs(((q.X/W*2-y*7.5)%1)-.5)
        for a in(f1,f2): g=smooth(.075,.055,a); w.h+=.0036*bevel(g,1.5); w.mark('cord',g)
    q.h+=w.h*(1-sh)+sh*.0016+.0040*bevel(sh,2.)*(1-sole)+.0048*bevel(sole,1.4); q.mark('dark',w.M('dark')*(1-sh)); q.mark('cord',w.M('cord')*(1-sh)); q.mark('shoe',sh); ed=smooth(.0045,.0020,np.abs(sh-.5)*.012); q.mark('lip',np.clip(sh*(1-sh)*4,0,1)); q.mark('sole',sole); q.h+=.0009*sole*np.sin(q.X*.5)
    if strap: g=smooth(.016,.013,np.abs(al-.055))*sh*(1-sole)*smooth(.03,.04,y); q.h+=.0036*bevel(g,1.4); q.mark('strapc',g)
    m=dict(dark=DARK,shoe=shoec,lip=strap or wrapc,sole=solec); m.update(cord=cord) if cord else None; m.update(strapc=strap) if strap else None
    p=s.add(part('bootL',None,B,True,q.h,q.paint(wrapc,**m),(20,20),off=.001,w='body',mirror=True,skirt=False)); p['v']=np.r_[np.linspace(0,.36,8)[:-1],np.linspace(.36,.66,7)[:-1],np.linspace(.66,1,8)]; return p
def headband(s,paintf,mats,lo=(.8,2.6),wd=5.2,seed=0,tails=.20,name='band',H=150,draw=None):
    """A folded band round the brow with a knot and two loose ends behind."""
    f=lerpf([(-180,-10),(-90,-1),(0,lo[1]),(90,-1),(180,-10)]); az=np.linspace(-180,180,97); P,C=s.head(lambda a:f(a)+6,lambda a:f(a)+6+wd*2.6,az,rows=16,blur=2.,back=.080); P=P[::-1]; q=Sheet(1100,H,True); q.h+=.0022*np.sin(q.Y/H*TAU*1.5+1.1*np.sin(q.X/q.W*TAU*2))+.0030*rim(q.d,8,3)
    if draw: draw(q)
    s.add(part(name,'head',P[:,:-1],True,q.h,q.paint(paintf,**mats),(5,34),off=.0055,rigid={'head':1},thick=.005)); k=P[8,0]; z=np.array([0,0,-1.])
    for i,(sx,L,a) in enumerate(((.018,tails,.20),(-.022,tails*.82,-.28))):
        v=np.linspace(0,1,16)[:,None]; x=np.linspace(-1,1,8)[None]; w=.016+.012*v; T=np.stack(np.broadcast_arrays(k[0]+sx*.5+a*.30*v*L/.2+x*w, k[1]-L*v+.006*np.sin(v*7+i), k[2]-.016-.030*np.sin(np.clip(v*3,0,1.57))-.010*v*np.cos(x*2+i)),-1); q=Sheet(130,520); q.h+=.0022*np.sin(q.X/130*TAU*1.4+q.Y/80); q.edge(8,.0012,None,False); q.mark('gold',smooth(5,3,np.abs(q.H-q.Y-34)))
        s.add(part(f'tie{i}','head',T[:,::-1],False,q.h,q.paint(paintf,**mats),(7,3),off=0,rigid={'head':1},flat=-1,skirt=False,double=True))
    th=np.linspace(0,TAU,24,endpoint=False); lat=np.linspace(-1.45,1.45,14); K=np.stack([k[0]+.021*np.cos(lat)[:,None]*np.cos(th)[None],k[1]+.020*np.sin(lat)[:,None]*np.ones((1,24)),k[2]-.012+.016*np.cos(lat)[:,None]*np.sin(th)[None]],-1); q=Sheet(160,120,True); q.h+=.002*np.sin(q.X/160*TAU*3+q.Y/20); s.add(part('knot','head',K[::-1],True,q.h,q.paint(paintf,**mats),(5,8),off=0,rigid={'head':1},skirt=False))
def sash(s,paintf,mats,t0=.13,t1=-.07,turns=3,off=.026,tails=((.055,.034,.40,.10),(.105,.030,.31,.55)),seed=0,ends=None,z=.0):
    """Wide cloth belt in several turns, a flat knot and two ends that swing."""
    P=s.ring(t0,t1,22,2.6); q=Sheet(1400,250,True); W,Hh=q.W,q.H; y=q.Y+20*np.sin(q.X/W*TAU+.6+seed)+9*np.sin(q.X/W*TAU*3+seed); f=(y/(Hh/turns))%1; q.h+=(.0060*np.sqrt(np.clip(1-f,0,1))+.0013*np.sin(y*.21+2*np.sin(q.X/90))).astype('f4'); q.mark('dark',.5*smooth(.06,0,f)); q.edge(6,.001,None,False)
    s.add(part('belt',None,P,True,q.h,q.paint(paintf,dark=DARK,**mats),(7,36),off=off,w='body',thick=.012)); ys=[s.y(t) for t in(.06,.0,-.06,-.14,-.2)]; kx=tails[0][0]+.02; zf=max(b_ for b_ in [s.front(kx,ys[:3])])+off+.012; y0=s.y((t0+t1)/2)
    lat=np.linspace(-1.35,1.35,16); th=np.linspace(0,TAU,32,endpoint=False); K=np.stack([kx+.040*np.cos(lat)[:,None]*np.cos(th)[None],y0+.030*np.sin(lat)[:,None]*np.ones((1,32)),zf-.004+.026*np.cos(lat)[:,None]*np.sin(th)[None]],-1); q=Sheet(260,170,True); q.h+=.0032*np.sin(q.X/260*TAU*4+q.Y/24); q.mark('dark',.35*smooth(-.5,-1,np.sin(q.X/260*TAU*4+q.Y/24))); s.add(part('beltknot',None,K[::-1],True,q.h,q.paint(paintf,dark=DARK,**mats),(7,12),off=0,w='body',skirt=False))
    for i,(x0,wd,L,ph) in enumerate(tails):
        zz=max(s.front(x0,ys)+off+.010,zf+.008)+.004*i+z; T=s.hang(x0,zz,1,y0-.008,wd,L,.30,curl=.006); q=Sheet(150,900); fold(q,1.2,.0040,.8,ph*9); q.edge(9,.0016,None,False); d=q.H-1-q.Y; q.mark('gold',smooth(4,2.5,np.abs(d-70))+smooth(4,2.5,np.abs(d-86))); q.mark('end',smooth(60,58,d)*0)
        if ends: ends(q,i)
        s.add(part('flapF' if i==0 else 'sashend',None,T,False,q.h,q.paint(paintf,dark=DARK,**mats),(13,4),off=0,flat=-1,skirt=False,double=True,w='flapF'))
def armwrap(s,paintf,mats,lo=-.02,hi=1.02,cross=False,slot='armL',off=.0085,seed=0,step=52,knuckle=True,name='wrap'):
    P=s.forearm(lo,hi); q=Sheet(760,560,True); wrapped(q,step,.6,.0036,seed,cross); q.h+=.0030*rim(q.Y,14,3); s.add(part(name+'L',slot,P,True,q.h,q.paint(paintf,dark=DARK,**mats),(12,20),off=off,w='body',mirror=True,thick=.007))
    if knuckle: P=s.hand(-.02,1.05,(-100,100)); q=Sheet(360,260); wrapped(q,58,.3,.0030,seed+2); s.add(part('hand'+name+'L',slot,P,False,q.h,q.paint(paintf,dark=DARK,**{k:v for k,v in mats.items() if k!='cord'}),(8,12),off=.0075,rigid={'hand':1},mirror=True,flat=1,thick=.006))
def gaiter(s,paintf,mats,lo=.26,hi=.92,off=.015,cord=True,draw=None,name='gaiter'):
    P=s.shin(lo,hi,(-180,180),blur=2.6); P=P[:,:-1] if np.linalg.norm(P[:,0]-P[:,-1])<1e-6 else P; q=Sheet(640,640,True); W,Hh=q.W,q.H; q.h+=.0016*np.sin(q.Y/30+1.5*np.sin(q.X/W*TAU))
    if draw: draw(q)
    if cord:
        a1=np.abs(((q.X/W*2+q.Y/Hh*2.)%1)-.5); a2=np.abs(((q.X/W*2-q.Y/Hh*2.)%1)-.5)
        for a in(a1,a2): g=smooth(.075,.058,a); q.h+=.0044*bevel(g,1.6); q.mark('cord',g); q.mark('dark',.4*smooth(.025,.0,np.abs(a-.088)))
    hem(q,26,'trim','gold',0); hem(q,26,'trim','gold',1); s.add(part(name+'L','legL',P,True,q.h,q.paint(paintf,dark=DARK,**mats),(12,18),off=off+.007*np.linspace(0,1,Hh)[:,None],rigid={'shin':1},mirror=True,thick=.008))
def frogs(q,s,ts,x0=0.,mat='gold',wd=.030):
    """Knot buttons down the front: a loop on one side, a knot on the other."""
    PQ=s.PQ; t=s.tt(PQ); X=PQ[...,0]-x0; F=PQ[...,2]>s.zc+.02
    for k in ts:
        y=(t-k)*s.L; bar=np.minimum(seg(X,y,(-wd,.0),(wd,.0)),1.)-.0024; lp=np.minimum(np.abs(np.hypot(X-wd,y)-.0075),np.abs(np.hypot(X+wd,y)-.0075))-.0022; kn=np.hypot(X,y)-.0070; g=smooth(.0008,-.0008,np.minimum(np.minimum(bar,lp),kn))*F; q.mark(mat,g); q.h+=.0040*bevel(g,1.4)+.0030*bevel(smooth(.001,-.001,kn)*F,1.8)
def standcollar(s,paintf,mats,ht=.048,off=.010,flare=.010,slot='chest'):
    P,_,_=limb(s.b,(0,s.y(1.0)+ht,.004),(0,s.y(.93),-.006),(0,0,1),(-180,180),rows=20,cols=120,tree=s.b.tree,blur=2.8,far=.12,rmax=.085); q=Sheet(900,190,True); W,Hh=q.W,q.H; f=smooth(8,3,np.abs(q.X-W/2)); q.h-=.003*bevel(f,1.4); q.mark('dark',f*.8); g=smooth(16,13,q.Y); q.mark('trim',g); q.h+=.002*bevel(g,1.4); p=smooth(4,2.5,np.abs(q.Y-19)); q.mark('gold',p)
    s.add(part('collar',slot,P,True,q.h,q.paint(paintf,dark=DARK,**mats),(5,28),off=off+flare*np.linspace(1,0,Hh)[:,None],w='body',thick=.007))
def scarf(s,paintf,mats,slot='head',seed=0,off=.016):
    """A long cloth wound twice round the neck, loose at the front."""
    P,_,_=limb(s.b,(0,s.y(1.0)+.040,.004),(0,s.y(.90),-.004),(0,0,1),(-180,180),rows=26,cols=120,tree=s.b.tree,blur=3.,far=.13,rmax=.098); q=Sheet(1000,300,True); W,Hh=q.W,q.H; y=q.Y+16*np.sin(q.X/W*TAU+.5+seed)+7*np.sin(q.X/W*TAU*3+seed); f=(y/(Hh/2.6))%1; q.h+=(.0085*np.sqrt(np.clip(1-f,0,1))+.0016*np.sin(y*.17+2*np.sin(q.X/80))).astype('f4'); q.mark('dark',.5*smooth(.07,0,f)); q.edge(7,.001,None,False); prof=np.sin(np.linspace(.12,.92,Hh)*math.pi)[:,None]; fr=np.exp(-((np.abs(q.X/W-.5))/.17)**2)
    s.add(part('scarf',slot,P,True,q.h,q.paint(paintf,dark=DARK,**mats),(9,34),off=off*(.45+.75*prof)+.012*fr*prof,w='body',thick=.010))
def ropes(s,paintf,mats,seed=0,slot='armL'):
    """Hemp rope wound round forearm and fist."""
    for nm,P,W_,H_,n in(('rope',s.forearm(.10,1.02),760,560,15),('handrope',s.hand(-.02,1.05,(-100,100)),360,260,7)):
        q=Sheet(W_,H_,nm=='rope'); y=q.Y+.45*(H_/n)*np.sin(q.X/q.W*TAU+seed); f=(y/(H_/n))%1; q.h+=(.0052*np.sqrt(np.clip(1-(2*f-1)**2,0,1))+.0010*np.sin(q.X*.55+q.Y*.5)).astype('f4'); q.mark('dark',.7*smooth(.14,.0,np.minimum(f,1-f)))
        s.add(part(nm+'L',slot,P,nm=='rope',q.h,q.paint(paintf,dark=DARK,**mats),(12,18) if nm=='rope' else (8,12),off=.0075,mirror=True,thick=.006,**(dict(w='body') if nm=='rope' else dict(rigid={'hand':1},flat=1))))
def strawhat(s,R=.255,drop=.125,seed=0,band=(120,18,20)):
    """Wide cone of plaited straw, tied under the chin."""
    e=s.eye(); top=float(s.b.H['headtop'][1]) if 'headtop' in s.b.H else e[1]+.125; c=np.array([0,top+.055,e[2]-.080]); th=np.linspace(-math.pi,math.pi,96,endpoint=False); v=np.linspace(0,1,30)[:,None]; r=.004+(R-.004)*v; P=np.stack([c[0]-np.sin(th)[None]*r,c[1]-drop*v**.92-.030*v*np.cos(th)[None]*.6+0*r,c[2]+np.cos(th)[None]*r],-1)
    q=Sheet(1500,520,True); a=q.X/q.W*TAU; rr=q.Y/q.H; q.h+=(.0022*np.abs(np.sin(rr*46+ .0*a))+.0014*np.sin(a*90+np.floor(rr*46/math.pi)*math.pi)*smooth(.08,.25,rr)).astype('f4'); q.mark('dark',.55*smooth(.25,.0,np.abs(np.sin(rr*46)))); g=smooth(18,14,q.d); q.mark('rimc',g); q.h+=.004*bevel(g,1.6); b=smooth(.022,.018,np.abs(rr-.36)); q.mark('band',b); q.h+=.0030*bevel(b,1.5)
    straw=cloth((176,138,78),(74,50,24),(226,194,128),seed=seed); s.add(part('hat','head',P,True,q.h,q.paint(straw,dark=flat((52,34,18),.9),rimc=cloth((58,40,24),(20,13,8),(110,82,52)),band=linen(band,2,.4)),(12,40),off=0,rigid={'head':1},thick=.010,double=True))
    for sg in(1,-1):
        T=np.array([[[sg*(.092-.050*u**2)+x*.0,e[1]+.055-.200*u,e[2]-.055+.030*u+x*.007] for x in(-1,-.33,.33,1)] for u in np.linspace(0,1,10)]); q=Sheet(40,300); s.add(part(f'cord{sg}','head',T if sg>0 else T[:,::-1],False,q.h,linen(band,3,.4),(8,2),off=.002,rigid={'head':1},flat=1,skirt=False,double=True))
def facecloth(s,paintf,mats,draw=None,slot='mask'):
    """Cloth over nose and mouth, knotted behind."""
    el=lerpf([(-180,-34),(-110,-36),(-85,-52),(-60,-60),(0,-66),(60,-60),(85,-52),(110,-36),(180,-34)]); eh=lerpf([(-180,-16),(-100,-14),(-62,-26),(-42,-32),(-20,-31),(0,-17),(20,-31),(42,-32),(62,-26),(100,-14),(180,-16)]); P,C=s.head(el,eh,np.linspace(-180,180,121),rows=50,blur=2.4,back=.080); P2,_=s.head(el,eh,np.linspace(-180,180,121),rows=50,blur=.7,back=.080); r1,r2=[np.linalg.norm(k-C,axis=-1,keepdims=True) for k in(P,P2)]; r2=gaussian_filter(maximum_filter(r2,(5,3,1),mode='nearest'),(.8,.8,0),mode='nearest'); P=C+(P-C)/r1*(r1+.0015*np.logaddexp(0,(r2+.0015-r1)/.0015)); P=P[::-1][:,:-1]; q=Sheet(1300,360,True); az=np.abs(q.X/q.W-.5)*2; q.h+=(.0026*np.sin(q.Y/360*TAU*1.6+az*5)*smooth(.18,.5,az)).astype('f4'); q.edge(10,.0020,None,False)
    if draw: draw(q)
    s.add(part('facecloth',slot,P,True,q.h,q.paint(paintf,dark=DARK,**mats),(16,60),off=.0075,rigid={'head':1},thick=.005))
