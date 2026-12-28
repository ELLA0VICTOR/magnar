# Hair as geometry: tapered tufts for Tarn, woven braids for Sefa. Returns extra parts in the same form as the armour.
from parts import *
def tuft(root,dirn,side,L,w,bend,k=4):
    """A flat tapering lock: k rows of 3 points."""
    P=[]
    for i in range(k):
        t=i/(k-1); c=root+dirn*L*t+bend*L*t*t; ww=w*(1-t**1.6)+.0004; n=np.cross(dirn,side); P.append([c-side*ww,c+n*ww*.45,c+side*ww])
    return np.array(P)
def locks(H=256,W=128,base=(46,30,22),tip=(104,66,40),seed=1):
    rng=np.random.default_rng(seed); h=canvas(W,H)
    for _ in range(70): x=rng.uniform(0,W); line(h,[(x,0),(x+rng.uniform(-6,6),H/2),(W/2+(x-W/2)*.6,H)],rng.choice([1,2]),rng.uniform(.3,1))
    h=gaussian_filter(h,.7); t=np.linspace(0,1,H)[:,None]; c=mix(np.broadcast_to(srgb(base),(H,W,3)),srgb(tip),np.broadcast_to(np.clip(t*.8+h*.35-.1,0,1),(H,W))); return dict(h=h*.0012,col=c*(.55+.6*h[...,None]),rough=np.full((H,W),.52)-.08*h,metal=np.zeros((H,W)))
def tarn_hair(b):
    rng=np.random.default_rng(3); e=joints(b.raw)['eye.L'][0]; C=np.array([0,e[1]+.03,e[2]-.085]); sheets=[]; tex=locks()
    for a in np.linspace(33,176,30):       # the ridge of hair from brow to nape
        for x in np.linspace(-1,1,5):
            q=np.radians(a+rng.uniform(-2.5,2.5)); az=x*.20+rng.uniform(-.03,.03); D=np.array([math.sin(az),math.sin(q)*math.cos(az),math.cos(q)*math.cos(az)]); r=b.outer(C,D,.4,b.head); 
            if np.isnan(r): continue
            back=np.array([0,-math.cos(q)*1.0,math.sin(q)])*-1; up_=D+np.array([-x*.10,.10,0])+back*(.55+.25*rng.uniform(-1,1)); up_/=np.linalg.norm(up_); L=(.030+.020*math.sin(np.clip((a-33)/143,0,1)*math.pi))*(1-.42*abs(x))*rng.uniform(.85,1.15); sheets.append(tuft(C+D*(r-.003),up_,np.array([math.cos(.6*x),0,0])+np.array([0,0,1])*rng.uniform(-.5,.5),L,.0072*rng.uniform(.8,1.2),back*.35))
    for f in np.linspace(-1,1,17):          # chin and jaw
        for j in range(3):
            y=[-.0,-.016,-.030][j]; ang=f*1.02; D=np.array([math.sin(ang),0,math.cos(ang)]); c0=np.array([0,e[1]-.02-.088+y,e[2]-.075]); r=b.outer(c0,D,.3,b.head)
            if np.isnan(r): continue
            d=np.array([-math.sin(ang)*.05,-1,.12+.10*math.cos(ang)])+D*.18+rng.normal(0,.08,3); d/=np.linalg.norm(d); L=(.026-.012*abs(f))*rng.uniform(.8,1.2)*(1.15 if j==2 else .9); sheets.append(tuft(c0+D*(r-.002),d,np.array([math.cos(ang),0,-math.sin(ang)]),L,.0068,-D*.12))
    return dict(name='hair',slot=None,tufts=sheets,rigid={'head':1},**tex)
def braidtex(H=512,W=128,seed=2):
    Y,X=np.mgrid[0:H,0:W].astype('f4'); u=X/W*2; h=np.zeros((H,W),'f4'); per=64.
    for s in(0,1):
        for k in range(3):
            uc=(X/W*TAU+ (1 if s else -1)*0); 
    a=((Y/per+np.abs(((X/W*2)%1)-.5)*1.3)%1); h=np.sqrt(np.clip(np.sin(a*math.pi),0,1)); h*=.75+.25*np.sin((X/W*2%1)*math.pi); st=noise(np.stack([X*.5+Y*.25,Y*.05,X*0+3],-1).reshape(-1,3)).reshape(H,W); h2=h+.12*st; c=mix(np.broadcast_to(srgb((20,15,14)),(H,W,3)),srgb((78,56,44)),np.clip(h2-.45,0,1)*.9)*(.35+.75*h[...,None]); 
    gold=np.zeros((H,W)); 
    for y in(96,300,440): gold=np.maximum(gold,smooth(11,8,np.abs(Y-y)))
    c=mix(c,srgb((222,170,76))*(.85+.25*np.sin(Y*.6))[...,None],gold); return dict(h=.0045*h*(1-gold)+.0055*gold,col=c,rough=np.where(gold>.5,.28,.5),metal=gold)
def sefa_hair(b):
    e=joints(b.raw)['eye.L'][0]; tex=braidtex(); tubes=[]; rng=np.random.default_rng(4); g=np.array([0,e[1]+.030,e[2]-.198]); n=9
    for k in range(n):
        a=k/n*TAU; r0=.021 if k else 0; o=np.array([math.cos(a)*r0*1.25,math.sin(a)*r0,0]); L=.44+.05*math.sin(k*2.3); pts=[]
        for t in np.linspace(0,1,15): fall=np.array([o[0]*(1+1.5*t),o[1]*(1-.4*t)+.018*math.sin(min(t*5,math.pi))-L*max(0,t-.06)**1.0*1.0,-.030*math.sin(min(t*3.2,math.pi*.5))-.012+.028*t*t]); pts.append(g+fall)
        pts=np.array(pts); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); s=np.cross(T,[0,0,1.]); s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-6); q=np.cross(T,s); th=np.linspace(0,TAU,6,endpoint=False); R=.0088*np.interp(np.linspace(0,1,15),[0,.1,.85,.97,1],[.9,1,.85,.7,.15]); tubes.append(pts[:,None]+(np.cos(th)[None,:,None]*s[:,None]+np.sin(th)[None,:,None]*q[:,None])*R[:,None,None])
    # a cord that gathers them
    th=np.linspace(0,TAU,9,endpoint=False); tie=np.array([[g+np.array([math.cos(q)*r,math.sin(q)*r*.92,z]) for q in th] for z,r in((.012,.020),(.004,.032),(-.010,.034),(-.020,.028))]); return dict(name='hair',slot=None,tubes=tubes,tie=tie,anchor=g,rigid=None,**tex)

def ringed(tex,col,metal=1.,rough=.3,at=(96,300,440),w=11):
    H,W=tex['h'].shape; Y=np.mgrid[0:H,0:W][0].astype('f4'); g=np.zeros((H,W)); 
    for y in at: g=np.maximum(g,smooth(w,w-3,np.abs(Y-y)))
    tex['col']=mix(tex['col'],srgb(col)*(.85+.25*np.sin(Y*.6))[...,None],g); tex['h']=tex['h']*(1-g)+.0060*g; tex['metal']=np.maximum(tex['metal'],g*metal); tex['rough']=np.where(g>.5,rough,tex['rough']); return tex
def plait(base,light,H=512,W=128):
    t=braidtex(H,W); Y,X=np.mgrid[0:H,0:W].astype('f4'); per=64.; a=((Y/per+np.abs(((X/W*2)%1)-.5)*1.3)%1); h=np.sqrt(np.clip(np.sin(a*math.pi),0,1)); st=noise(np.stack([X*.5+Y*.25,Y*.05,X*0+3],-1).reshape(-1,3)).reshape(H,W); c=mix(np.broadcast_to(srgb(base),(H,W,3)),srgb(light),np.clip(h*.7+.45*st-.15,0,1)); return dict(h=.0050*h+.0006*st,col=c*(.45+.65*h[...,None]),rough=np.full((H,W),.50),metal=np.zeros((H,W)))
def straight(base,light,H=512,W=128):
    Y,X=np.mgrid[0:H,0:W].astype('f4'); s1=noise(np.stack([X*.22+.6*np.sin(Y/90),Y*.012,X*0+1.],-1).reshape(-1,3)).reshape(H,W)*.5+.5; s2=noise(np.stack([X*.7,Y*.02,X*0+5.],-1).reshape(-1,3)).reshape(H,W)*.5+.5; w=np.clip(.45*s1+.55*s2,0,1); return dict(h=.0016*w,col=mix(np.broadcast_to(srgb(base),(H,W,3)),srgb(light),w),rough=np.full((H,W),.42),metal=np.zeros((H,W)))
def furtex(H=128,W=64,seed=6,base=(112,107,106),tip=(236,232,226)):
    rng=np.random.default_rng(seed); h=canvas(W,H)
    for _ in range(46): x=rng.uniform(0,W); line(h,[(x,0),(x+rng.uniform(-4,4),H/2),(W/2+(x-W/2)*.5,H)],1,rng.uniform(.3,1))
    h=gaussian_filter(h,.6); t=np.linspace(0,1,H)[:,None]; c=mix(np.broadcast_to(srgb(base),(H,W,3)),srgb(tip),np.broadcast_to(np.clip(t*1.05+h*.35-.12,0,1),(H,W))); return dict(h=h*.0010,col=c*(.60+.5*h[...,None]),rough=np.full((H,W),1.),metal=np.zeros((H,W)))
def tube(pts,R,n=6,flat_=1.,ref=(0,0,1.)):
    pts=np.array(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); s=np.cross(T,ref); s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-6); q=np.cross(T,s); th=np.linspace(0,TAU,n,endpoint=False); R=np.broadcast_to(R,len(pts)); return pts[:,None]+(np.cos(th)[None,:,None]*s[:,None]+np.sin(th)[None,:,None]*q[:,None]*flat_)*R[:,None,None]
def make_hair(name,b):
    """Returns tubes that hang on the 'braid' chain, their picture, and a few fixed bands."""
    e=joints(b.raw)['eye.L'][0]; 
    if name=='sefa': h=sefa_hair(b); return dict(tubes=h['tubes'],fixed=[h['tie']],tex={k:h[k] for k in('h','col','rough','metal')},bones=4)
    if name=='korr':
        C=np.array([0,e[1]-.115,e[2]-.03]); z=C[2]+b.outer(C,(0,0,1.),.2,b.head); chin=np.array([0,e[1]-.128,z-.012]); T=[]
        for x0,L,R,dx in((0,.190,.0190,0),): t=np.linspace(0,1,12); pts=np.c_[x0+dx*t,chin[1]+(.010 if x0==0 else .018)-L*t,chin[2]-abs(x0)*.55+.020*np.sin(np.minimum(t*3,1.57))]; T.append(tube(pts,R*np.interp(t,[0,.12,.8,.94,1],[1.25,1.,.82,.7,.2]),8))
        return dict(tubes=T,fixed=[],tex=ringed(plait((58,48,42),(168,150,130)),(150,148,144),at=(200,400,450),w=15),bones=3)
    if name=='kesh':
        g=np.array([0,e[1]+.075,e[2]-.175]); T=[]; rng=np.random.default_rng(2)
        for k in range(7): a=k/7*TAU; o=np.array([math.cos(a),math.sin(a)])*(.013 if k else 0); L=.52+.05*math.sin(k*1.9); t=np.linspace(0,1,15); pts=np.c_[g[0]+o[0]*(1+2.2*t),g[1]+o[1]+.050*np.sin(np.minimum(t*6,1.9))-L*np.maximum(0,t-.12),g[2]-.075*np.sin(np.minimum(t*4.2,1.57))+.030*t*t+o[1]*.3]; T.append(tube(pts,.0165*np.interp(t,[0,.1,.4,.85,1],[.7,.9,1.1,.8,.08]),7,.62))
        th=np.linspace(0,TAU,9,endpoint=False); d=np.array([0,.42,-.9]); d/=np.linalg.norm(d); u=np.array([1.,0,0]); v=np.cross(d,u); tie=np.array([[g+d*x+(u*math.cos(q)+v*math.sin(q))*r for q in th] for x,r in((-.012,.020),(-.004,.030),(.010,.031),(.018,.024))]); return dict(tubes=T,fixed=[tie],tex=ringed(straight((104,100,108),(244,242,244)),(150,24,36),0.,.7,at=(500,),w=12),bones=4)
    if name=='vara':
        g=np.array([0,e[1]+.055,e[2]-.180]); T=[]; t=np.linspace(0,1,15)
        for x0,L,R,dz in((0,.56,.026,0),(.036,.40,.0105,.02),(-.036,.40,.0105,.02),(.048,.34,.0085,.045),(-.048,.34,.0085,.045)): pts=np.c_[x0*(1+.35*t),g[1]-(.012 if x0 else 0)+.016*np.sin(np.minimum(t*5,math.pi))-L*np.maximum(0,t-.05),g[2]+dz-.034*np.sin(np.minimum(t*3.4,1.57))+.024*t*t]; T.append(tube(pts,R*np.interp(t,[0,.08,.82,.95,1],[.85,1.,.72,.55,.10]),8))
        return dict(tubes=T,fixed=[],tex=ringed(plait((58,18,9),(196,92,46)),(214,198,164),0.,.5,at=(140,410,452),w=12),bones=4)
