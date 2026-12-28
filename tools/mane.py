# Hair with real volume: many tapered locks laid over the skull and combed along a flow, plus tails that hang on their own bones.
from hair import *
from scipy.ndimage import map_coordinates
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Mane:
    def __init__(s,b,seed=1):
        s.b=b; s.e=joints(b.raw)['eye.L'][0]; s.C=np.array([0,s.e[1]+.03,s.e[2]-.085]); s.rng=np.random.default_rng(seed); s.locks=[]
        s.el=np.arange(-60,91,3.); s.az=np.arange(-180,181,3.); R=np.array([[b.outer(s.C,s.dir(a,e_),.4,b.head) for a in s.az] for e_ in s.el]); R=fixnan(R); G=gaussian_filter(R,(2.2,2.2),mode=('nearest','wrap')); s.R=np.minimum(R,G+.0015)
    def dir(s,a,e): a,e=np.radians(a),np.radians(e); return np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)])
    def rad(s,D):
        e=np.degrees(np.arcsin(np.clip(D[...,1],-1,1))); a=np.degrees(np.arctan2(D[...,0],D[...,2])); r=map_coordinates(s.R,[np.atleast_1d(np.clip((e+60)/3,0,len(s.el)-1)),np.atleast_1d((a+180)/3)],order=1,mode='nearest'); return r if np.ndim(e) else float(r[0])
    LINE=((0,27),(28,28),(48,23),(62,8),(78,2),(92,12),(112,-6),(138,-26),(180,-33))
    def line(s,a): q=np.array(s.LINE,float); return np.interp(np.abs(a),q[:,0],q[:,1])
    def lay(s,D,lift,w,prof=(.35,.95,1,.9,.55,.06),ridge=.30,off=None):
        """One lock: D are directions from the middle of the head, lift how far each stands off the skull."""
        D=unit(np.asarray(D,float)); P=s.C+D*(s.rad(D)+lift)[:,None]; P=P if off is None else P+off; T=unit(np.gradient(P,axis=0)); S=unit(np.cross(T,D)); n=len(D); ww=w*np.interp(np.linspace(0,1,n),np.linspace(0,1,len(prof)),prof); s.locks.append((np.stack([P-S*ww[:,None],P+D*(ww*ridge+.0005)[:,None],P+S*ww[:,None]],1),np.repeat(D[:,None],3,1)*.65+np.stack([-S*.5,D*.4,S*.5],1)))
    def gather(s,to,n=46,rows=9,w=.0125,layers=((0,.004,1.),(.5,.009,.9)),jit=.0022,stop=.94,part_=0):
        """Combs everything from the hairline to one point behind."""
        T=unit(np.array(to,float))
        for q,(ph,h,ws) in enumerate(layers):
            for k in range(n):
                a=-180+360*(k+ph)/n+s.rng.uniform(-1.5,1.5); e=s.line(a)+(q*5 if abs(a)<60 else q*2); D0=s.dir(a,e); t=np.linspace(0,stop,rows); om=math.acos(np.clip(D0@T,-1,1)); D=(np.sin((1-t)*om)[:,None]*D0+np.sin(t*om)[:,None]*T)/math.sin(max(om,1e-3)); j=s.rng.uniform(-1,1); bow=np.sin(t*math.pi); D=D+unit(np.cross(D0,T))*(bow*.035*j)[:,None]; s.lay(D,.001+h*np.minimum(1,t*5)**.7*(1-.35*t)+s.rng.uniform(0,jit)*bow,w*ws*s.rng.uniform(.85,1.2)*(1.25-.75*t[-1]*0),(.45,1.,1.15,1.05,.8,.42))
    def hang(s,pts,w,ridge=.35,prof=(.5,1,1,.85,.5,.05)):
        """A free lock through (sideways angle, height angle, lift) points."""
        q=np.array(pts,float); t=np.linspace(0,1,len(q)); u=np.linspace(0,1,10); from scipy.interpolate import CubicSpline as CS; q=CS(t,q)(u); s.lay(np.array([s.dir(a,e) for a,e in q[:,:2]]),q[:,2],w,prof,ridge)
def tail(g,L,R,n,spread,wave,seed,back=.05,up=.03,flat_=.62,close=.35,rows=17,first=None):
    """A gathered tail: n flattened locks that leave the tie together, swell and thin out."""
    rng=np.random.default_rng(seed); T=[]; t=np.linspace(0,1,rows)
    for k in range(n):
        a=k/max(1,n-1)*TAU*1.0+rng.uniform(-.2,.2); r=0 if k==0 else spread*(.55+.45*(k%2)); ox,oz=math.cos(a)*r,math.sin(a)*r; sw=np.interp(t,[0,.12,.45,.8,1],[close,.7,1.,.8,.45]); l=L*(1+.12*rng.uniform(-1,.4)) if k else L; ph=rng.uniform(0,TAU); wv=wave*np.clip(t*2.5,0,1); pts=np.c_[g[0]+ox*sw+wv*np.sin(t*9+ph),g[1]+up*np.sin(np.minimum(t*6,2.2))-l*np.maximum(0,t-.09),g[2]-back*np.sin(np.minimum(t*4.2,1.57))+.028*t*t+oz*sw*.8+wv*.6*np.cos(t*8+ph)]; T.append(tube(pts,R*np.interp(t,[0,.1,.45,.82,.95,1],[.55,.9,1.1,.8,.45,.04])*(1 if k else 1.15),7,flat_))
    return T
def tie_(g,d,r=.024,h=.013): d=unit(np.array(d,float)); u=np.array([1.,0,0]); v=np.cross(d,u); th=np.linspace(0,TAU,10,endpoint=False); return np.array([[g+d*x+(u*math.cos(q)+v*math.sin(q))*k for q in th] for x,k in((-h,r*.85),(-h*.4,r*1.15),(h*.5,r*1.15),(h,r*.8))])
def make_hair(name,b):
    m=Mane(b,{'korr':3,'sefa':5,'kesh':7,'vara':9}[name]); e=m.e; rg=m.rng
    if name=='korr':      # thick dark hair pushed up and back, close at the sides
        for el0 in np.arange(30,88,6.0):
            span=62 if el0<50 else 88 if el0<70 else 180; n=max(5,int(span*2*math.cos(math.radians(el0))/7.2))
            for a in np.linspace(-span,span,n):
                a+=rg.uniform(-3,3); D0=m.dir(a,el0+rg.uniform(-2,2)); front=np.clip(D0[2]*1.4-.05,0,1); L=.48+.26*front+rg.uniform(-.05,.08); f=np.array([D0[0]*.55+rg.uniform(-.16,.16)+.10,.10+.25*front,-1.]); D=[]; d=D0
                for i in range(7): D.append(d); d=unit(d+unit(f-d*(f@d))*L/6)
                t=np.linspace(0,1,7); h=.016+.032*front; m.lay(D,.0005+h*np.sin(np.clip(t*1.25,0,1)*math.pi*.62)*(1-.25*t)+rg.uniform(0,.004)*t,.0105*rg.uniform(.85,1.25),(.55,1,1.05,.95,.7,.05),.42)
        for sg in(1,-1):
            for a in np.arange(66,150,6.5):
                for el0 in(36,24,13,3,-8):
                    if el0<m.line(a)+3: continue
                    D0=m.dir(sg*a+rg.uniform(-2,2),el0+rg.uniform(-2,2)); f=np.array([-sg*0.,-.75,-.8]); D=[unit(D0+f*.24*t) for t in np.linspace(0,1,5)]; m.lay(D,np.array([.0003,.0035,.0045,.0035,.0008]),.0085,(.6,1,1,.7,.08),.25)
        for a in np.concatenate([np.arange(150,212,9)]):
            for el0 in(48,34,20): D0=m.dir(a+rg.uniform(-3,3),el0); D=[unit(D0+np.array([rg.uniform(-.02,.02),-1.,-.1])*.34*t) for t in np.linspace(0,1,5)]; m.lay(D,np.array([.0005,.006,.008,.007,.002]),.011,(.5,1,1,.7,.08),.3)
        x=np.linspace(0,1,12); dum=tube(np.c_[0*x,e[1]-.10-.012*x,np.full(12,e[2]-.06)],.0005,4); return dict(tubes=[dum],fixed=[],locks=m.locks,tex=straight((24,17,13),(92,66,48)),bones=3)
    if name=='sefa':      # sleek to a high, full, wavy ponytail
        to=m.dir(180,38); g=m.C+to*(m.rad(to)+.012); m.gather(to,44,9,.0125); 
        for sg in(1,-1): m.hang([(sg*50,25,.002),(sg*61,12,.007),(sg*66,-6,.009),(sg*66,-24,.013),(sg*62,-40,.017)],.0042)
        return dict(tubes=tail(g,.46,.0215,13,.040,.014,4,.075,.040),fixed=[tie_(g-to*.004,to,.026)],locks=m.locks,tex=ringed(straight((17,12,11),(74,50,38)),(214,150,30),0.,.6,at=(500,),w=12),bones=4)
    if name=='kesh':      # long black hair tied behind, two strands loose at the front
        to=m.dir(180,20); g=m.C+to*(m.rad(to)+.010); m.gather(to,44,9,.0125,((0,.005,1.),(.5,.012,.9)))
        for sg in(1,-1): m.hang([(sg*16,30,.003),(sg*33,25,.017),(sg*47,6,.017),(sg*52,-16,.016),(sg*50,-40,.020),(sg*46,-55,.022)],.0062*(1 if sg>0 else .8))
        return dict(tubes=tail(g,.54,.0185,9,.024,.005,2,.050,.030),fixed=[tie_(g-to*.004,to,.024)],locks=m.locks,tex=ringed(straight((15,13,17),(84,80,96)),(150,24,36),0.,.7,at=(500,),w=12),bones=4)
    if name=='vara':      # copper hair swept to one side, a heavy loose tail
        to=m.dir(180,26); g=m.C+to*(m.rad(to)+.012); m.gather(to,44,9,.0130,((0,.006,1.),(.5,.014,.95)),.004)
        for a0,sg,L in((10,1,1.),(4,1,.9),(-2,1,.72),(-9,-1,.95),(-15,-1,.8)): q=sg; m.hang([(a0,31,.004),(a0+q*13,31,.018),(q*40,20,.020),(q*(53+3*L),0,.017),(q*56,-22*L,.017),(q*52,-46*L,.020)],.0080*L)
        return dict(tubes=tail(g,.50,.0225,14,.038,.013,6,.060,.034),fixed=[tie_(g-to*.004,to,.028)],locks=m.locks,tex=ringed(straight((84,26,10),(222,112,52)),(38,41,44),0.,.7,at=(500,),w=12),bones=4)
