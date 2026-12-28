# Adds four more face shapes to a finished fighter without baking anything again: smile, open mouth, brows up, set face. Run once for each: face2.py name [folder]
import sys,json,importlib,numpy as np; from parts import *; import mh
name=sys.argv[1]; D=(sys.argv[2] if len(sys.argv)>2 else '/home/user/magnar3/data')+'/'
b,L=importlib.import_module(name).build(); VT=mh.base()[1]
f,uf=b.f,b.uf; y=b.v[:,1]; keep=~(y[f].max(1)<b.boot-.03); f,uf=f[keep],uf[keep]; tq=np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]]); tu=np.concatenate([uf[:,[0,1,2]],uf[:,[0,2,3]]])
pairs=np.unique(np.c_[tq.ravel(),tu.ravel()],axis=0)
def expr(d):
    r=np.zeros_like(mh.base()[0])
    for k,w in d.items(): i,q=mh.target('expression/units/caucasian/'+k); r[i]+=w*q
    return r*.1
two=lambda n,w:{n.replace('*','left'):w,n.replace('*','right'):w}
smile=expr({'mouth-corner-puller':1.0,'mouth-upward-retraction':.12,**two('eye-*-slit',.22),**two('nose-*-elevation',.10)})
wide=expr({'mouth-open':.45,'mouth-parling':.25})
up=expr({**two('eyebrows-*-up',.9),**two('eyebrows-*-inner-up',.2),**two('eye-*-opened-up',.35)})
seta=expr({**two('eyebrows-*-down',.85),'nose-compression':.22,**two('eye-*-slit',.22),'mouth-compression':.45})
M=np.stack([smile,wide,up,seta],1)[pairs[:,0]]
blob=open(D+name+'.bin','rb').read(); m=json.load(open(D+name+'.json')); n=m['meshes'][0]['n']; assert n==len(pairs),(n,len(pairs))
P=np.frombuffer(blob,'<i2',n*3,m['meshes'][0]['at']).reshape(-1,3)/8000; print(name,n,'same points',np.abs(P-b.v[pairs[:,0]]).max())
if 'more' in m: blob=blob[:m['more']['at']]
m['more']=dict(at=len(blob),k=4); blob+=np.round(M*8000).astype('<i2').tobytes(); open(D+name+'.bin','wb').write(blob); json.dump(m,open(D+name+'.json','w')); print([round(float(np.linalg.norm(M[:,k],axis=1).max()),4) for k in range(4)],len(blob))
