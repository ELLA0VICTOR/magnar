# Turns one fighter into what the game loads: light meshes, bone weights, face shapes and baked pictures.
import sys,importlib,json,time; from parts import *; from hair import *; from mane import make_hair; from hair import furtex; from bakelib import *; import mh, struct
from prev import reset
name=sys.argv[1]; t0=time.time(); OUT='/home/user/magnar3/data/'; os.makedirs(OUT,exist_ok=True)
from cast import CAST; K_=CAST[name]; b,L=importlib.import_module(name).build(); hair=make_hair(name,b); FUR=getattr(b,'fit',None); sk=np.load(f'/tmp/{name}_skin.npz'); hi=np.load(f'/tmp/{name}_hi.npz',allow_pickle=True); cl=np.load(f'/tmp/{name}_cl.npz'); VT=mh.base()[1]; G=mh.base()[2]; big=K_['big']
FL=[p['name'] for p in L if p['name'].startswith('flap')]; EXTRA=[n+str(k) for n in FL for k in(1,2,3)]+[f'braid{k+1}' for k in range(hair['bones'])]; ALL=BONES+EXTRA; BI={n:i for i,n in enumerate(ALL)}
heads={n:np.array(b.H[n],float) for n in BONES}; par={n:PARENT[n] for n in BONES}
S=2048
# ================= body
f,uf=b.f,b.uf; y=b.v[:,1]; keep=~(y[f].max(1)<b.boot-.03); f,uf=f[keep],uf[keep]; tq=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); tu=np.concatenate([uf[:,[0,1,2]],uf[:,[0,2,3]]])
allq=np.concatenate([b.f[:,[0,1,2]],b.f[:,[0,2,3]]]); vn=vnormals(b.v,allq)
key=np.unique(np.c_[tq.ravel(),tu.ravel()],axis=0,return_inverse=True); pairs,inv=key[0],key[1].reshape(-1,3); BP=b.v[pairs[:,0]]; BN=vn[pairs[:,0]]; BU=VT[pairs[:,1]]
def tang(P,N,U,T):
    p,u=P[T],U[T]; e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]; a,c=u[:,1]-u[:,0],u[:,2]-u[:,0]; r=a[:,0]*c[:,1]-c[:,0]*a[:,1]; r=np.where(np.abs(r)<1e-14,1e-14,r); t=(e1*c[:,1:]-e2*a[:,1:])/r[:,None]; bt=(e2*a[:,:1]-e1*c[:,:1])/r[:,None]; ar=np.linalg.norm(np.cross(e1,e2),axis=1,keepdims=True); t=t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9)*ar; bt=bt/np.maximum(np.linalg.norm(bt,axis=1,keepdims=True),1e-9)*ar
    A=np.zeros_like(P);B=np.zeros_like(P)
    for k in range(3): np.add.at(A,T[:,k],t); np.add.at(B,T[:,k],bt)
    A-=N*(A*N).sum(1,keepdims=True); A/=np.maximum(np.linalg.norm(A,axis=1,keepdims=True),1e-9); w=np.sign((np.cross(N,A)*B).sum(1)); w[w==0]=1; return A,w
BT,Bw=tang(BP,BN,BU,inv)
def merge_normal(at,m,Nh):
    """Tangent-space normal picture from low-surface frames and the fine normals."""
    N=at[...,:3]; T=at[...,3:6]; w=np.sign(at[...,6:7]); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); T=T-N*(T*N).sum(-1,keepdims=True); T/=np.maximum(np.linalg.norm(T,axis=-1,keepdims=True),1e-9); B=np.cross(N,T)*w; o=np.stack([(Nh*T).sum(-1),(Nh*B).sum(-1),(Nh*N).sum(-1)],-1); o[...,2]=np.maximum(o[...,2],.08); return o/np.linalg.norm(o,axis=-1,keepdims=True)
at,m=rast(BU[inv],np.concatenate([BN[inv],BT[inv],Bw[inv][...,None]],2),S)
A,hm=rast(hi['UV'].astype('f8'),np.concatenate([hi['P'][hi['T']],hi['N'][hi['T']]],2),S); Ph,Nh=A[...,:3],A[...,3:]
cT,cU,cP=cl['ctri'],cl['cuv'].astype('f8'),cl['cloth']; cN=vnormals(cP,cT); C,cm=rast(cU,np.concatenate([cP[cT],cN[cT]],2),S); w_=cm[...,None]; Ph=np.where(w_,C[...,:3],Ph); Nh=np.where(w_,C[...,3:],Nh); Nh/=np.maximum(np.linalg.norm(Nh,axis=-1,keepdims=True),1e-9)
safe=cv2.erode((m&(hm|cm)&sk['m']).astype('u1'),np.ones((3,3),'u1'),iterations=2)>0; h=gaussian_filter(sk['h'].astype('f8'),.7); gx=lambda q:(np.roll(q,-1,1)-np.roll(q,1,1))/2; gy=lambda q:(np.roll(q,-1,0)-np.roll(q,1,0))/2; dx,dy=gx(Ph),gy(Ph); c1,c2=np.cross(dy,Nh),np.cross(Nh,dx); det=(dx*c1).sum(-1,keepdims=True); det=np.where(np.abs(det)<1e-12,1e-12,det); g=(gx(h)[...,None]*c1+gy(h)[...,None]*c2)/det; gl=np.linalg.norm(g,axis=-1,keepdims=True); g*=np.minimum(1,1.2/np.maximum(gl,1e-9)); inside=(np.abs(dx).max(-1)<.02)&(np.abs(dy).max(-1)<.02); Nf=Nh-g*inside[...,None]*1.0; Nf/=np.linalg.norm(Nf,axis=-1,keepdims=True)
bn=merge_normal(at,m,Nf); bcol=sk['col']; brough=sk['rough']; bskin=sk['skin']; print('body baked',round(time.time()-t0,1))
# folds darken the cloth a little
cv=cl['cloth']; 
def topw(W): 
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w/=w.sum(1,keepdims=True); return i,w
Wb=np.c_[b.W[pairs[:,0]],np.zeros((len(pairs),len(EXTRA)))]
# face shapes, from the same free set of expressions
def expr(d): 
    r=np.zeros_like(mh.base()[0])
    for k,w in d.items():
        i,q=mh.target('expression/units/caucasian/'+k); r[i]+=w*q
    return r*.1
both2=lambda n,w:{n.replace('*','left'):w,n.replace('*','right'):w}
pain=expr({**both2('eye-*-closure',.8),**both2('eyebrows-*-down',1.),'nose-compression':.8,'mouth-retraction':.9,'mouth-open':.30,'mouth-upward-retraction':.5})
rage=expr({**both2('eyebrows-*-down',1.2),'nose-compression':.6,'mouth-open':.62,'mouth-retraction':.5,**both2('eye-*-slit',.15),'mouth-depression':.3}); shut=expr(both2('eye-*-closure',1.0)); MOR=np.stack([pain,rage,shut],1)[pairs[:,0]]
# ================= gear atlas
rects=[]; items=[]
eye_px=150
def add(key,H,W): items.append([key,H,W])
for p in L: add(p['name'],*p['h'].shape)
add('hair',*hair['tex']['h'].shape); add('fur',128,64) if FUR else None; add('eye',eye_px*2,eye_px*2); add('tooth',24,24)
def packit(scale):
    its=sorted([(k,max(8,int(H*scale))+6,max(8,int(W*scale))+6) for k,H,W in items],key=lambda q:-q[1]); sky=[[0,0,S]]; pos={}   # skyline packer
    for k,H,W in its:
        best=None
        for i in range(len(sky)):
            x=sky[i][0]; yy=0; ww=W; j=i
            if x+W>S: continue
            while ww>0: yy=max(yy,sky[j][1]); ww-=sky[j][2]; j+=1
            if yy+H<=S and (best is None or (yy+H,x)<best[:2]): best=(yy+H,x,yy)
        if not best: return None
        top,x,yy=best; pos[k]=(x+3,yy+3,W-6,H-6); new=[]
        for sx,sy,sw in sky:
            if sx+sw<=x or sx>=x+W: new.append([sx,sy,sw]); continue
            if sx<x: new.append([sx,sy,x-sx])
            if sx+sw>x+W: new.append([x+W,sy,sx+sw-x-W])
        new.append([x,top,W]); sky=sorted(new)
    return pos
s_=1.2
while True:
    pos=packit(s_)
    if pos: break
    s_-=.01
print('gear scale',round(s_,2))
gcol=np.zeros((S,S,3)); gn=np.zeros((S,S,3)); gn[...,2]=1; gr=np.full((S,S),.6); gm=np.zeros((S,S)); gc=np.ones((S,S)); gmask=np.zeros((S,S),bool)
def paste(k,col,nrm,rough,metal,cav):
    x,yy,w,h=pos[k]; r=lambda q:cv2.resize(q.astype('f4'),(w,h),interpolation=cv2.INTER_AREA)
    for dst,src in((gcol,col),(gn,nrm),(gr,rough),(gm,metal),(gc,cav)): dst[yy:yy+h,x:x+w]=r(src)
    gmask[yy:yy+h,x:x+w]=1
groups={}
COPY=set()   # right-hand copies share their picture with the left piece, so only the left one is baked
PLAIN=[False]      # eyes, teeth and hair keep their own colour whatever dye is worn
def emit(slot,P,N,T,w,U,I,W,copy=False):
    if slot is None and PLAIN[0]: slot='plain'
    g_=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); I=np.where(((g_*N[I].sum(1)).sum(1)<0)[:,None],I[:,[0,2,1]],I)   # every triangle faces the way its surface does
    groups.setdefault(slot,[]).append((P,N,T,w,U,I,W)); COPY.add(id(P)) if copy else None
def UVr(k,u,v): x,yy,w,h=pos[k]; return np.stack([(x+.5+u*(w-1))/S,1-(yy+.5+v*(h-1))/S],-1)
def wrow(p,P):
    n=len(ALL); sh=P.shape[:2]; W=np.zeros(sh+(n,))
    if p.get('rigid'):
        for k,x in p['rigid'].items(): W[...,BI[k if k in BI else k+'L']]=x
    elif callable(p['w']):
        for k,x in p['w'](P).items(): W[...,BI[k]]=x
    elif p['w']=='body': W[...,:len(BONES)]=b.weights(P)
    else:
        v=np.linspace(0,1,sh[0])
        for q in range(3):
            c=(q+.5)/3; x=np.clip(1-np.abs(v-c)*3,0,1)
            if q==0: x=np.where(v<c,1,x)
            if q==2: x=np.where(v>c,1,x)
            W[...,BI[p['w']+str(q+1)]]=x[:,None]
    return W
for p in L:
    H,Wd=p['h'].shape; r,c=p['low']; cu=np.linspace(0,1,c+1) if p['closed'] else p.get('u') if False else np.linspace(0,1,c+1); rv=p.get('v',np.linspace(0,1,r+1)); r=len(rv)-1; bl=gaussian_filter(p['h'],(H/r*.45,Wd/c*.45),mode=('nearest','wrap' if p['closed'] else 'nearest')); D=p['P']+p['n']*bl[...,None]; F=p['P']+p['n']*p['h'][...,None]
    def samp(Q,rv=rv,cu=cu): 
        Yy,Xx=np.meshgrid(rv*(H-1),cu*(Wd if p['closed'] else Wd-1),indexing='ij'); QQ=np.concatenate([Q,Q[:,:2]],1) if p['closed'] else Q; return np.stack([map_coordinates(QQ[...,k],[Yy,Xx],order=1,mode='nearest') for k in range(3)],-1)
    lo=samp(D); nl,du,dv=gridn(lo[:,:-1],True) if p['closed'] else gridn(lo,False)
    if p['closed']: nl=np.concatenate([nl,nl[:,:1]],1); du=np.concatenate([du,du[:,:1]],1); dv=np.concatenate([dv,dv[:,:1]],1)
    sg=np.sign((nl*samp(p['n'])).sum(-1).sum()); nl=nl*sg; tl=du-nl*(du*nl).sum(-1,keepdims=True); tl/=np.maximum(np.linalg.norm(tl,axis=-1,keepdims=True),1e-9); wv=np.sign((np.cross(nl,tl)*(-dv)).sum(-1).sum()); wl=np.full(lo.shape[:2],wv)
    # fine normals against the light mesh
    nf,_,_=gridn(F,p['closed']); nf*=np.sign((nf*p['n']).sum(-1).sum()); Yy,Xx=np.meshgrid(np.interp(np.linspace(0,1,H),rv,np.arange(r+1)),np.linspace(0,c,Wd),indexing='ij'); it=lambda Q:np.stack([map_coordinates(Q[...,k],[Yy,Xx],order=1,mode='nearest') for k in range(Q.shape[-1])],-1); atp=np.concatenate([it(nl),it(tl),np.full((H,Wd,1),wv)],-1); nt=merge_normal(atp,None,nf); hh=p['h']*1000; cav=np.clip(1+(hh-gaussian_filter(hh,10))*.16,.35,1); gw,gcq=p.get('glow',(np.zeros_like(p['h']),np.zeros(3))); gw=np.clip(gw,0,1); paste(p['name'],mix(p['col'],np.broadcast_to(gcq,p['col'].shape),gw),nt,p['rough'],p['metal']*.8*(1-gw)+gw,cav*(1-gw)+gw)
    U=UVr(p['name'],*np.meshgrid(cu,rv)); R,Cn=lo.shape[:2]; idx=np.arange(R*Cn).reshape(R,Cn); q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); I=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); 
    if (np.cross(lo.reshape(-1,3)[I[0,1]]-lo.reshape(-1,3)[I[0,0]],lo.reshape(-1,3)[I[0,2]]-lo.reshape(-1,3)[I[0,0]])*nl.reshape(-1,3)[I[0,0]]).sum()<0: I=I[:,::-1]
    Wt=wrow(p,lo); V=[lo.reshape(-1,3)];Nn=[nl.reshape(-1,3)];Tt=[tl.reshape(-1,3)];ww=[wl.ravel()];Uu=[U.reshape(-1,2)];Ws=[Wt.reshape(-1,len(ALL))];Is=[I]; base_n=R*Cn
    if p['skirt']:      # turned-in edge gives the plate its thickness
        edges=[(idx[0],-dv[0]),(idx[-1],dv[-1])]+([] if p['closed'] else [(idx[:,0],-du[:,0]),(idx[:,-1],du[:,-1])])
        for ids,outd in edges:
            od=outd/np.maximum(np.linalg.norm(outd,axis=-1,keepdims=True),1e-9); P0=V[0][ids]; n0=Nn[0][ids]; P1=P0-n0*p['thick']; k=len(ids); s0=base_n; V+=[P0,P1]; Nn+=[od,od*.6-n0*.4]; Tt+=[Tt[0][ids]]*2; ww+=[ww[0][ids]]*2; Uu+=[Uu[0][ids]]*2; Ws+=[Ws[0][ids]]*2; a=np.arange(k-1)+s0; E=np.concatenate([np.stack([a,a+1,a+k+1],1),np.stack([a,a+k+1,a+k],1)]); c0=np.cross(P0[1]-P0[0],P1[1]-P0[0]) 
            if (c0*od[0]).sum()<0: E=E[:,::-1]
            Is.append(E); base_n+=2*k
    V,Nn,Tt,ww,Uu,Ws,I=np.concatenate(V),np.concatenate(Nn),np.concatenate(Tt),np.concatenate(ww),np.concatenate(Uu),np.concatenate(Ws),np.concatenate(Is); Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
    emit('belt' if p['name'] in ('belt','beltknot','flapF','sashend') else 'skirt' if p['name']=='skirt' else p['slot'],V,Nn,Tt,ww,Uu,I,Ws)
    if p['mirror']:
        W2=Ws.copy(); 
        for a in ALL:
            if a.endswith('L') and a[:-1]+'R' in BI: i,j=BI[a],BI[a[:-1]+'R']; W2[:,i],W2[:,j]=Ws[:,j].copy(),Ws[:,i].copy()
        X=np.array([-1,1,1]); sl=p['slot'].replace('L','R') if p['slot'] else None; emit(sl,V*X,Nn*X,Tt*X,-ww,Uu,I[:,::-1],W2,True)
PLAIN[0]=True
# hair: tubes on the braid bones, bands fixed to the head, fur as flat tapered tufts
def sheetpic(k,t,px): hh=t['h']; paste(k,t['col'],height_normal(hh,px),t['rough'],t['metal']*.8,np.clip(1+(hh*1000-gaussian_filter(hh*1000,8))*.3,.4,1))
sheetpic('hair',hair['tex'],.0006)
def tubegeo(q,uv0,uv1,Wf,key='hair',slot=None):
    r,c=q.shape[:2]; q2=np.concatenate([q,q[:,:1]],1); n,du,dv=gridn(q,True); cen=q.mean(1,keepdims=True); n=n*np.sign((n*(q-cen)).sum(-1,keepdims=True)); n=np.concatenate([n,n[:,:1]],1); du=np.concatenate([du,du[:,:1]],1); dv=np.concatenate([dv,dv[:,:1]],1); tl=du-n*(du*n).sum(-1,keepdims=True); tl/=np.maximum(np.linalg.norm(tl,axis=-1,keepdims=True),1e-9); w=np.sign((np.cross(n,tl)*(-dv)).sum(-1)); idx=np.arange(r*(c+1)).reshape(r,c+1); qd=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); I=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]); W=np.zeros((r,c+1,len(ALL))); Wf(W,np.linspace(0,1,r)); emit(slot,q2.reshape(-1,3),n.reshape(-1,3),tl.reshape(-1,3),w.ravel(),UVr(key,*np.meshgrid(np.linspace(0,1,c+1),np.linspace(uv0,uv1,r))).reshape(-1,2),I,W.reshape(-1,len(ALL)))
NB=hair['bones']
def onchain(W,v):
    for k in range(NB):
        cc=(k+.35)/NB; x=np.clip(1-np.abs(v-cc)*NB,0,1); x=np.where((v<cc)&(k==0),np.clip(v/cc,0,1),x); x=np.where((v>cc)&(k==NB-1),1,x); W[...,BI[f'braid{k+1}']]=x[:,None]
    W[...,BI['head']]=np.clip(1-W.sum(-1),0,1)
def onhead(W,v): W[...,BI['head']]=1
for q in hair['tubes']: tubegeo(q,0,1,onchain)
for q in hair['fixed']: tubegeo(q,*(.965,.99),onhead)
def tufts(L_,slot,mirror):
    for q,nn,bw in L_:
        r,c=q.shape[:2]; n,du,dv=gridn(q,False); n=n*np.sign((n*nn).sum(-1,keepdims=True)); n=n*.45+nn*.55; n/=np.linalg.norm(n,axis=-1,keepdims=True); tl=du-n*(du*n).sum(-1,keepdims=True); tl/=np.maximum(np.linalg.norm(tl,axis=-1,keepdims=True),1e-9); w=np.sign((np.cross(n,tl)*(-dv)).sum(-1)); idx=np.arange(r*c).reshape(r,c); qd=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); I=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]); W=np.zeros((r*c,len(ALL)))
        for k,x in bw.items(): W[:,BI[k]]=x
        U=UVr('fur',*np.meshgrid(np.linspace(.03,.97,c),np.linspace(0,1,r))).reshape(-1,2); emit(slot,q.reshape(-1,3),n.reshape(-1,3),tl.reshape(-1,3),w.ravel(),U,I,W)
        if mirror:
            W2=np.zeros_like(W)
            for k,x in bw.items(): W2[:,BI[k[:-1]+'R']]=x
            X=np.array([-1,1,1]); emit(slot.replace('L','R') if slot else None,q.reshape(-1,3)*X,n.reshape(-1,3)*X,tl.reshape(-1,3)*X,-w.ravel(),U,I[:,::-1],W2,True)
rl=np.random.default_rng(8)
for q,nn in hair.get('locks',[]):
    r,c=q.shape[:2]; n,du,dv=gridn(q,False); n=n*np.sign((n*nn).sum(-1,keepdims=True)); n=n*.35+nn*.65; n/=np.linalg.norm(n,axis=-1,keepdims=True); tl=du-n*(du*n).sum(-1,keepdims=True); tl/=np.maximum(np.linalg.norm(tl,axis=-1,keepdims=True),1e-9); w=np.sign((np.cross(n,tl)*(-dv)).sum(-1)); idx=np.arange(r*c).reshape(r,c); qd=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); I=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]); I=I if (np.cross(q.reshape(-1,3)[I[0,1]]-q.reshape(-1,3)[I[0,0]],q.reshape(-1,3)[I[0,2]]-q.reshape(-1,3)[I[0,0]])@nn.reshape(-1,3)[I[0,0]])>0 else I[:,::-1]; W=np.zeros((r*c,len(ALL))); W[:,BI['head']]=1; u0=rl.uniform(0,.62); v0=rl.uniform(0,.25); emit(None,q.reshape(-1,3),n.reshape(-1,3),tl.reshape(-1,3),w.ravel(),UVr('hair',*np.meshgrid(np.linspace(u0,u0+.36,c),np.linspace(v0,v0+.66,r))).reshape(-1,2),I,W)
if FUR: sheetpic('fur',furtex(),.0008); tufts(FUR.furs,'chest',False); tufts(FUR.cuffs,'armL',True); tufts(FUR.boots,None,True)
# eyes and teeth
Vb=b.raw; E=eye_px*2; Y,X=np.mgrid[0:E,0:E].astype('f4'); rr=np.hypot(X-eye_px,Y-eye_px)/eye_px; an=np.arctan2(Y-eye_px,X-eye_px); ir=.40; fib=noise(np.stack([np.cos(an)*9,np.sin(an)*9,rr*3],-1).reshape(-1,3)).reshape(E,E); wht=np.broadcast_to(srgb((226,216,206)),(E,E,3))*(1-.25*smooth(.55,1,rr))[...,None]; wht=mix(wht,srgb((190,96,84)),np.clip(noise(np.stack([np.cos(an)*14,np.sin(an)*14,rr*2+7],-1).reshape(-1,3)).reshape(E,E)-.45,0,1)*.55*smooth(.5,.8,rr)); ic=srgb(K_['eye']); icol=np.broadcast_to(ic,(E,E,3))*(.75+.55*fib)[...,None]*(1.25-.6*smooth(.15,.40,rr))[...,None]; c=mix(wht,icol,smooth(ir+.015,ir-.015,rr)); c=mix(c,srgb((14,12,12)),np.clip(smooth(.17,.145,rr)+smooth(.035,.0,np.abs(rr-ir))*.75,0,1)); ez=np.zeros((E,E,3)); ez[...,2]=1; paste('eye',np.clip(c,0,1),ez,np.full((E,E),.10),np.zeros((E,E)),np.ones((E,E))); paste('tooth',np.full((24,24,3),.80)*np.array([1,.95,.86]),np.dstack([np.zeros((24,24,2)),np.ones((24,24))]),np.full((24,24),.35),np.zeros((24,24)),np.full((24,24),.8))
for sd in'lr':
    q=np.unique(G[f'helper-{sd}-eye'][0]); pv=Vb[q]; c0=joints(Vb)['eye.'+sd.upper()][0]; R=np.linalg.norm(pv-c0,axis=1).max(); r,c=7,14; th=np.linspace(0,1.45,r); ph=np.linspace(0,TAU,c+1); look=np.array([0,0,1.]); dirs=np.array([[[math.sin(a)*math.cos(p_),math.sin(a)*math.sin(p_),math.cos(a)] for p_ in ph] for a in th]); P=c0+dirs*R*.995; idx=np.arange(r*(c+1)).reshape(r,c+1); qd=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); I=np.concatenate([qd[:,[0,1,2]],qd[:,[0,2,3]]]); rad=np.sin(np.minimum(th,1.45))[:,None]*1.0; U=UVr('eye',.5+.5*rad*np.cos(ph)[None]*.98,.5-.5*rad*np.sin(ph)[None]*.98); W=np.zeros((r*(c+1),len(ALL))); W[:,BI['head']]=1; T=np.cross([0,1.,0],dirs); T/=np.maximum(np.linalg.norm(T,axis=-1,keepdims=True),1e-9); emit(None,P.reshape(-1,3),dirs.reshape(-1,3),T.reshape(-1,3),np.ones(r*(c+1)),U.reshape(-1,2),I,W)
for g_ in('helper-upper-teeth',):
    q=G[g_][0]; ids,iv=np.unique(q,return_inverse=True); iv=iv.reshape(q.shape); P=Vb[ids]; I=np.concatenate([iv[:,[0,1,2]],iv[:,[0,2,3]]]); n=vnormals(P,I); W=np.zeros((len(ids),len(ALL))); W[:,BI['head']]=1; T=np.cross(n,[0,1.,.01]); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-9); emit(None,P,n,T,np.ones(len(P)),np.broadcast_to(UVr('tooth',np.array(.5),np.array(.5)),(len(P),2)),I,W)
# extra bones
for p in L:
    if p['name'] in FL:
        mid=p['P'][:,p['P'].shape[1]//2]
        for k in range(3): n=p['name']+str(k+1); heads[n]=mid[int(k/3*(len(mid)-1))].copy(); par[n]='hips' if k==0 else p['name']+str(k)
t=hair['tubes'][0].mean(1)
for k in range(NB): heads[f'braid{k+1}']=t[int(k/NB*(len(t)-1))].copy(); par[f'braid{k+1}']='head' if k==0 else f'braid{k}'
print('gear built',round(time.time()-t0,1))
# ================= soft shadows baked in
def soft(objs,which,size):
    """AO with Cycles for the meshes listed; everything passed in blocks light."""
    import bpy; s=reset(); s.cycles.samples=int(os.environ.get('AO','22')); s.cycles.use_denoising=False; s.world.light_settings.distance=.30; img=bpy.data.images.new('ao',size,size,float_buffer=False); sel=[]
    for k,(P,U,I) in enumerate(objs):
        me=bpy.data.meshes.new('m'); me.from_pydata((P@np.array([[1,0,0],[0,0,1],[0,-1,0]])).tolist(),[],I.tolist()); lu=me.uv_layers.new(name='uv'); lu.data.foreach_set('uv',U[I.ravel()].astype('f4').ravel()); me.shade_smooth(); o=bpy.data.objects.new('m',me); s.collection.objects.link(o); mt=bpy.data.materials.new('m'); mt.use_nodes=True; tn=mt.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=img; mt.node_tree.nodes.active=tn; me.materials.append(mt)
        if k in which: sel.append(o)
    for o in s.objects: o.select_set(False)
    for o in sel: o.select_set(True)
    bpy.context.view_layer.objects.active=sel[0]; bpy.ops.object.bake(type='AO',margin=6,use_clear=True); a=np.empty(size*size*4,'f4'); img.pixels.foreach_get(a); return a.reshape(size,size,4)[::-1,:,0]
base_objs=[(q[0],q[4],q[5]) for sl_ in (None,'belt','plain','skirt') for q in groups.get(sl_,[])]; bodyobj=(BP,BU,inv); ao_b=soft([bodyobj]+base_objs,{0},1024); half=[(P,U,I) for sl in groups for (P,N,T,w,U,I,W) in groups[sl]]; left={0}|{k+1 for k,(P,U,I) in enumerate(half) if id(P) not in COPY}; ao_g=soft([bodyobj]+half,left-{0},1024)
for k_ in pos:
    if k_=='hair' or k_.startswith(('flapF','sashend','band','tie','headband')): x_,y_,w_,h_=[v//2 for v in pos[k_]]; q_=ao_g[y_-1:y_+h_+2,x_-1:x_+w_+2]; q_[:]=.92 if k_=='hair' else np.maximum(q_,.60)
print('soft shadows',round(time.time()-t0,1))
R1=lambda q,s:cv2.resize(q.astype('f4'),(s,s),interpolation=cv2.INTER_AREA)
from PIL import Image
def save(fn,a,q): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(OUT+fn,quality=q,method=6)
fold=np.clip(1+(hi_:=0),0,1); save(f'{name}-body.webp',spread(bcol,safe,18),86); save(f'{name}-gear.webp',spread(gcol,gmask,6),86); flat=lambda q:np.where((np.abs(q).sum(-1,keepdims=True)<1e-6)|(q.sum(-1,keepdims=True)<.35),np.array([.5,.5,1.]),q); save(f'{name}-body-n.webp',R1(flat(spread(np.where(safe[...,None],bn*.5+.5,0),safe,18)),1024),88); save(f'{name}-gear-n.webp',R1(flat(spread(gn*.5+.5,gmask,6)),1024),88)
s1=(cv2.resize(safe.astype('f4'),(1024,1024),interpolation=cv2.INTER_AREA)>.99).astype('f4'); save(f'{name}-body-m.webp',np.dstack([np.where((q_:=spread(gaussian_filter(np.clip(ao_b,0,1)*s1,1.2)/np.maximum(gaussian_filter(s1,1.2),.02),s1>.5,14))>0,q_,.9),R1(spread(brough,safe,16),1024),R1(spread(bskin,safe,16),1024)]),86); save(f'{name}-gear-m.webp',np.dstack([gaussian_filter(np.clip(ao_g,0,1),.8)*R1(gc,1024),R1(gr,1024),R1(gm,1024)]),86)
# ================= write
blob=b''; meta=dict(name=name,bones=[[n,-1 if par[n] is None else BI[par[n]]]+[round(float(x),5) for x in heads[n]] for n in ALL],points={k:[round(float(x),5) for x in b.H[k]] for k in('tipL','tipR','knuckleL','knuckleR','headtop')},eye=[round(float(x),5) for x in joints(b.raw)['eye.L'][0]],meshes=[])
def write(slot,atlas,P,N,T,w,U,I,W,M=None):
    global blob; i,wt=topw(W); wq=np.round(wt*255).astype(int); wq[:,0]+=255-wq.sum(1); n=len(P); o=dict(slot=slot,atlas=atlas,n=n,tri=len(I),at=len(blob)); q=lambda a:np.clip(np.round(a*127),-127,127).astype('i1'); parts_=[np.round(P*8000).astype('<i2').tobytes(),np.c_[q(N),np.zeros(n,'i1')].tobytes(),np.c_[q(T),np.where(w>0,127,-127).astype('i1')].tobytes(),np.round(np.clip(U,0,1)*65535).astype('<u2').tobytes(),i.astype('u1').tobytes(),wq.astype('u1').tobytes(),I.astype('<u2').tobytes()]
    if M is not None: parts_.append(np.round(M.reshape(n,9)*8000).astype('<i2').tobytes()); o['face']=1
    for p_ in parts_: blob+=p_+b'\0'*(-len(p_)%4)
    meta['meshes'].append(o)
write(None,'body',BP,BN,BT,Bw,BU,inv,Wb,MOR)
for sl in [k for k in (None,'head','chest','armL','armR','legL','legR','belt','plain','skirt','mask') if k in groups]+(['crest'] if 'crest' in groups else []):
    P,N,T,w,U,I,W=[],[],[],[],[],[],[]; o=0
    for g_ in groups[sl]: P.append(g_[0]);N.append(g_[1]);T.append(g_[2]);w.append(g_[3]);U.append(g_[4]);I.append(g_[5]+o);W.append(g_[6]); o+=len(g_[0])
    write(sl,'gear',*[np.concatenate(q) for q in(P,N,T,w,U,I,W)])
open(OUT+name+'.bin','wb').write(blob); json.dump(meta,open(OUT+name+'.json','w')); print(name,'triangles',[(q['slot'],q['tri']) for q in meta['meshes']],'total',sum(q['tri'] for q in meta['meshes']),'bytes',len(blob),round(time.time()-t0,1),'s')
