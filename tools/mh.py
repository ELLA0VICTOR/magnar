# Builds a human body from MakeHuman's CC0 base mesh and CC0 shape targets (read as plain data).
import numpy as np, json, os, functools
D='/home/user/makehuman/x/makehuman-master/makehuman/data/'
@functools.lru_cache(None)
def base():
    v=[];vt=[];groups={};g=None
    for ln in open(D+'3dobjs/base.obj'):
        t=ln.split()
        if not t: continue
        if t[0]=='v': v.append([float(x) for x in t[1:4]])
        elif t[0]=='vt': vt.append([float(x) for x in t[1:3]])
        elif t[0]=='g': g=t[1]
        elif t[0]=='f': groups.setdefault(g,[]).append([tuple(int(x) for x in p.split('/')[:2]) for p in t[1:]])
    G={}
    for k,f in groups.items(): G[k]=(np.array([[p[0]-1 for p in q] for q in f]),np.array([[p[1]-1 for p in q] for q in f]))
    return np.array(v),np.array(vt),G
@functools.lru_cache(None)
def target(n):
    i=[];d=[]
    for ln in open(D+'targets/'+n+'.target'):
        if ln[0] in '#"' or not ln.strip(): continue
        t=ln.split(); i.append(int(t[0])); d.append([float(x) for x in t[1:4]])
    return np.array(i,int),np.array(d).reshape(-1,3)
def shape(rec):
    v=base()[0].copy()
    for n,w in rec.items():
        i,d=target(n); v[i]+=w*d
    return v
def both(n,w): return {n.replace('*','l'):w,n.replace('*','r'):w}
@functools.lru_cache(None)
def rig():
    s=json.load(open(D+'rigs/default.mhskel')); w=json.load(open(D+'rigs/default_weights.mhw'))['weights']; return s,w
def joints(v):
    s,_=rig(); J={k:v[np.array(i)].mean(0) for k,i in s['joints'].items()}
    return {b:(J[d['head']],J[d['tail']],d['parent']) for b,d in s['bones'].items()}
S='LR'
MERGE={'hips':['root','pelvis.L','pelvis.R'],'spine1':['spine05','spine04'],'spine2':['spine03'],'chest':['spine02','spine01','breast.L','breast.R'],'neck':['neck01','neck02','neck03'],'head':None}
for s in S:
    MERGE['clav'+s]=[f'clavicle.{s}',f'shoulder01.{s}']; MERGE['armA'+s]=[f'upperarm01.{s}']; MERGE['armB'+s]=[f'upperarm02.{s}']; MERGE['foreA'+s]=[f'lowerarm01.{s}']; MERGE['foreB'+s]=[f'lowerarm02.{s}']
    MERGE['hand'+s]=[f'wrist.{s}']; MERGE['thigh'+s]=[f'upperleg01.{s}',f'upperleg02.{s}']; MERGE['shin'+s]=[f'lowerleg01.{s}',f'lowerleg02.{s}']; MERGE['foot'+s]=[f'foot.{s}']; MERGE['toe'+s]=[f'toe{i}-1.{s}' for i in range(1,6)]
BONES=['hips','spine1','spine2','chest','neck','head']+[b+s for s in S for b in('clav','armA','armB','foreA','foreB','hand')]+[b+s for s in S for b in('thigh','shin','foot','toe')]
PARENT={'hips':None,'spine1':'hips','spine2':'spine1','chest':'spine2','neck':'chest','head':'neck'}
for s in S: PARENT.update({'clav'+s:'chest','armA'+s:'clav'+s,'armB'+s:'armA'+s,'foreA'+s:'armB'+s,'foreB'+s:'foreA'+s,'hand'+s:'foreB'+s,'thigh'+s:'hips','shin'+s:'thigh'+s,'foot'+s:'shin'+s,'toe'+s:'foot'+s})
def bone_heads(v):
    j=joints(v); H={}
    first={'hips':'root','spine1':'spine05','spine2':'spine03','chest':'spine02','neck':'neck01','head':'head'}
    for s in S: first.update({'clav'+s:f'clavicle.{s}','armA'+s:f'upperarm01.{s}','armB'+s:f'upperarm02.{s}','foreA'+s:f'lowerarm01.{s}','foreB'+s:f'lowerarm02.{s}','hand'+s:f'wrist.{s}','thigh'+s:f'upperleg01.{s}','shin'+s:f'lowerleg01.{s}','foot'+s:f'foot.{s}','toe'+s:f'toe1-1.{s}'})
    for b in BONES: H[b]=j[first[b]][0].copy()
    for s in S: H['toe'+s]=np.mean([j[f'toe{i}-1.{s}'][0] for i in range(1,6)],0); H['tip'+s]=np.mean([j[f'toe{i}-3.{s}' if i>1 else f'toe1-2.{s}'][1] for i in range(1,6)],0); H['knuckle'+s]=np.mean([j[f'finger{i}-1.{s}'][0] for i in range(2,6)],0)
    H['headtop']=j['head'][1].copy(); return H
def weights(n):
    _,w=rig(); s,_=rig(); W=np.zeros((n,len(BONES))); idx={}
    for b,l in MERGE.items():
        for x in (l or []): idx[x]=BONES.index(b)
    par={b:d['parent'] for b,d in s['bones'].items()}
    def owner(b):
        while b not in idx:
            if b=='head': return BONES.index('head')
            b=par[b]
        return idx[b]
    for b,l in w.items():
        o=owner(b)
        for i,x in l: W[int(i),o]+=x
    t=W.sum(1,keepdims=True); t[t==0]=1; return W/t
def axis_rot(ax,a):
    ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def fist(v,curl=(75,95,60),thumb=(28,38,45),spread=0,scale=1):
    """Curls the fingers into the rest shape so no finger bones are needed in the game."""
    v=v.copy(); s,w=rig(); j=joints(v); 
    for sd in S:
        wr=j[f'wrist.{sd}'][0]; k2=j[f'finger2-1.{sd}'][0]; k5=j[f'finger5-1.{sd}'][0]; across=k5-k2; across/=np.linalg.norm(across); fwd=(k2+k5)/2-wr; fwd/=np.linalg.norm(fwd); palm=np.cross(fwd,across); 
        # palm normal must point toward the thumb side/inside of hand
        th=j[f'finger1-3.{sd}'][1]-(k2+wr)/2; 
        if np.dot(palm,th)<0: palm=-palm
        T={}
        def chain(names,angs,ax,pre=None):
            M=np.eye(4)
            if pre is not None: ax=pre.T@ax
            for nm,a in zip(names,angs):
                h=j[nm+'.'+sd][0]; R=np.eye(4); R[:3,:3]=axis_rot(ax,np.radians(a))
                if pre is not None: R[:3,:3]=pre@R[:3,:3]; pre=None
                A=np.eye(4);A[:3,3]=h; B=np.eye(4);B[:3,3]=-h; M=M@A@R@B; T[nm+'.'+sd]=M.copy()
        ax=np.cross(fwd,palm); 
        for f in range(2,6):
            d=j[f'finger{f}-3.{sd}'][1]-j[f'finger{f}-1.{sd}'][0]; d=d-palm*d.dot(palm); d/=np.linalg.norm(d); g=fwd-palm*fwd.dot(palm); g/=np.linalg.norm(g); an=np.arctan2(np.dot(np.cross(d,g),palm),d.dot(g)); chain([f'finger{f}-{k}' for k in(1,2,3)],curl,ax,axis_rot(palm,an))
        t0,t1=j[f'finger1-1.{sd}'][0],j[f'finger1-3.{sd}'][1]; td=t1-t0; td/=np.linalg.norm(td); goal=(across*.75+fwd*.35+palm*.35); tax=np.cross(td,goal); chain(['finger1-1','finger1-2','finger1-3'],thumb,tax)
        D=np.zeros_like(v); tot=np.zeros(len(v)); vh=np.c_[v,np.ones(len(v))]
        for nm,M in T.items():
            for i,x in w[nm]: D[int(i)]+=x*((M@vh[int(i)])[:3]-v[int(i)]); tot[int(i)]+=x
        v+=D
    return v
