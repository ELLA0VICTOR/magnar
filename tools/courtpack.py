# Turns the baked court into what the game loads: court.bin (points, picture places, how each part moves), court.webp, far.webp, floor.webp, wet.webp and six small pictures for shine.
import numpy as np, cv2, struct, sys; from bakelib import fbm, smooth
T='/tmp/stage/'; D='/home/user/magnar3/data/'; pi=np.pi; w=lambda n,im,q:(cv2.imwrite(D+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]),print(n,im.shape,len(open(D+n+'.webp','rb').read())//1024,'KB'))
def tone(c,ex): c=np.clip(c*ex,0,None); k=c.max(-1,keepdims=True); c=np.where(k>.7,c/np.maximum(k,1e-6)*(.7+.3*(1-np.exp(-(k-.7)/.6))),c); return np.clip(c,0,1)**(1/2.2)
z=np.load(T+'court.npz'); V,I,U,mv,L=[z[k] for k in('V','I','U','mv','lamps')]; key=np.c_[I.ravel(),np.round(U.reshape(-1,2)*65535)].astype('i8'); K,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.reshape(-1,3); P=V[K[:,0]]; a3=np.linalg.norm(np.cross(P[inv[:,1]]-P[inv[:,0]],P[inv[:,2]]-P[inv[:,0]]),axis=1); inv=inv[a3>1e-7]
# keep near points together, so the file packs small
o=np.full(len(K),-1); n=0
for v in inv.ravel():
    if o[v]<0: o[v]=n; n+=1
q=np.argsort(np.where(o<0,1<<30,o))[:n]; K=K[q]; inv=o[inv]; P=V[K[:,0]]; M=mv[K[:,0]]; assert n<65536,n
G=np.round(np.c_[P[:,0],P[:,2],-P[:,1]]*1000).astype('<i2'); m=np.c_[np.clip(M[:,0]*1000,0,255),(M[:,1]%6.2832)/6.2832*255,np.clip(M[:,2]*1000,0,255),np.zeros(n)].round().astype('u1'); LL=np.c_[L[:,0],L[:,2],-L[:,1],L[:,3]].astype('<f4')
open(D+'court.bin','wb').write(struct.pack('<4I',n,inv.size,len(LL),0)+G.tobytes()+K[:,1:].astype('<u2').tobytes()+m.tobytes()+inv.astype('<u2').tobytes()+(b'\0\0' if (n*14+inv.size*2)%4 else b'')+LL.tobytes()); print('court',n,'points',len(inv),'triangles')
B=np.mean([np.load(T+f'bake{k}.npy').astype('f4') for k in sys.argv[1:]],0)[...,:3]; c=(tone(B,1.18)[...,::-1]*255).astype('u1'); c=cv2.fastNlMeansDenoisingColored(c,None,3.2,5,5,13); w('court',c,82); w('far',cv2.imread(T+'far.png'),82)
# the stone floor
S=2048; X,Y=np.meshgrid(np.linspace(-10,10,S),np.linspace(11.2,-8,S)); Q=np.stack([X,Y,0*X],-1); f=lambda sc,o,d=7,g=.56: fbm(Q*sc+o,1.,d,g); big,mid,fine,st=f(.55,3.1),f(2.3,7.7),f(11,1.3,5),f(4.5,5.5); rd=np.hypot(X,Y); an=np.arctan2(Y,X); W_=.0098
hsh=lambda a,b: (lambda v:v-np.floor(v))(np.sin(a*91.7+b*47.3)*43758.5)
pw,ph=1.62,1.08; row=np.floor((Y+20)/ph); xo=X+row%2*pw*.5+20; col=np.floor(xo/pw); wob=.010*mid; ex=pw/2-np.abs((xo/pw)%1-.5)*pw+wob; ey=ph/2-np.abs(((Y+20)/ph)%1-.5)*ph+wob; e1=np.minimum(ex,ey); t1=hsh(row,col)
rr=np.floor((rd-1.55)/.80); na=np.where(rr<=0,14,np.where(rr==1,20,26)); aa=(an/(2*pi)+.5)*na+rr*.5; ca=np.floor(aa); e2=np.minimum((.5-np.abs(aa%1-.5))*2*pi*np.maximum(rd,.1)/na,.40-np.abs((rd-1.55)/.80%1-.5)*.80)+wob; t2=hsh(rr+50,ca%na); R0=3.95; inn=rd<R0; core=rd<1.55; e=np.where(core,9,np.where(inn,e2,e1)); e=np.minimum(e,np.abs(rd-R0)); tn=np.where(inn,t2,t1)
base=np.array([.150,.158,.165])*(1+.34*big+.32*fine)[...,None]*(.74+.52*tn)[...,None]; base=np.where((hsh(tn*31,3.)>.80)[...,None],base*np.array([1.12,1.0,.84]),base); joint=smooth(.020,.007,e); edge=smooth(.055,.018,e)*(1-joint)
line=lambda d,wd: smooth(wd,wd-W_*1.6,np.abs(d)); cut=np.maximum.reduce([line(rd-R0-.16,.028),line(rd-R0-.30,.014),line(rd-1.55,.030),line(rd-1.42,.012)])
# in the middle: a mountain over water inside a ring, cut into the stone and rubbed with dull gold
rg=(rd<1.36); mnt=lambda x0,h,wd: np.maximum(0,h*(1-np.abs(X-x0)/wd)); H=np.maximum.reduce([mnt(0,1.02,.80),mnt(-.62,.62,.56),mnt(.66,.70,.60)])-.18; mt=line(Y-H-.022*mid,.030)*(H>-.17)*(np.abs(X)<1.16); wv=np.maximum.reduce([line(Y+.38+.17*k+.055*np.sin(X*7+k*1.4),.024)*(np.abs(X)<1.08-.14*k) for k in range(5)]); em=np.maximum(mt,wv)*rg; pet=np.maximum.reduce([line(rd-2.98,.014),line(rd-3.10,.014)]); cut=np.maximum(cut,np.maximum(em,pet)); gold=np.maximum(em,line(rd-1.55,.030))*smooth(-.42,.05,st+.3*mid)
moss=smooth(.10,.42,big*.7+mid*.5+.30*smooth(.10,.0,e))*smooth(3.2,6.5,rd); wear=smooth(2.6,.5,np.abs(Y))*smooth(4.6,3.2,np.abs(X))*.5
c=base*(1+.16*wear)[...,None]; c=c*(1-moss[...,None]*.7)+np.array([.052,.070,.036])*(1+.5*fine[...,None])*moss[...,None]*.7; c=c*(1-.72*joint[...,None])+np.array([.27,.27,.26])*edge[...,None]*.10; c=c*(1-.62*cut[...,None])+np.array([.44,.27,.075])*gold[...,None]*.80
wet=smooth(.02,.20,f(.42,31.7,5)+.12*mid+.25*joint-.03)*(1-.4*moss); hg=.40*fine-1.2*joint-1.1*cut+.25*(tn-.5); gy,gx=np.gradient(cv2.GaussianBlur(hg,(0,0),.9)); sh=np.clip(1+(gx*-1.0+gy*.8)*(1-.7*wet),.35,1.8); c*=sh[...,None]*(1-.34*wet[...,None])
g=np.load(T+'ground.npy').astype('f4'); g=cv2.resize(cv2.GaussianBlur(g,(0,0),1.6),(S,S),interpolation=cv2.INTER_CUBIC); mg=g.mean(); lit=g*.80+mg*.35; out=tone(c*lit,3.6); print('ground light',g.mean((0,1)),'picture',out.mean((0,1))); w('floor',(out[...,::-1]*255).astype('u1'),82); w('wet',cv2.resize((wet*255).astype('u1'),(512,512),interpolation=cv2.INTER_AREA),85)
for i in range(6): w(f'env{i}',cv2.imread(T+f'cenv{i}.png'),88)
