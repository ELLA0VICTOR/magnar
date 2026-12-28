# more recorded movement for entrances and finishing moves, added to the end of the game's movement file. name: file, from, to, speed (1 is as recorded), mirror
import sys,json,re; sys.argv=['x']; exec(open('clips.py').read().split("if __name__=='__main__':")[0])
D='/home/user/magnar3/data/'; MORE={'backflip':('88_01',.05,1.42,1,False),'vault':('90_08',1.26,2.56,1,False),'bow':('113_02',.30,3.15,1.15,False),'breath':('12_04',9.2,18.4,2.2,False),'push':('12_04',28.2,35.,2.6,False),
 'horse':('135_02',14.85,17.60,1,False),'reap':('135_02',9.4,11.2,1,False),'cart':('88_05',0.,1.1,1,False),'roll':('127_23',.05,2.1,1,False),'spread':('135_02',7.9,9.5,1,False)}
meta=json.load(open(D+'moves.json')); blob=open(D+'moves.bin','rb').read(); keep=min([v['at'] for k,v in meta['clips'].items() if k in MORE] or [len(blob)]); blob=blob[:keep]; meta['clips']={k:v for k,v in meta['clips'].items() if k not in MORE}
for k,(n,a,z,sp,m) in MORE.items():
    N=int(round((z-a)/sp*FPS))+1; ts=a+np.arange(N)/FPS*sp; W,P=world(n,ts*120); fw=(W['hips'][:4]@np.array([0,0,1.])+W['chest'][:4]@np.array([0,0,1.])).mean(0); ang=np.arctan2(fw[0],fw[2])
    if k=='horse': ang=np.arctan2(*[W['hips'][-3:].mean(0)[i,2] for i in(0,2)])
    Y=Rn.from_euler('y',np.pi/2-ang).as_matrix(); W={q:Y@v for q,v in W.items()}; P=P@Y.T
    if m: W,P=mir(W,P)
    P=P-P[0]*[1,0,1]; Q=smoothq(locals_(W)); A=np.concatenate([np.round(P*4000)]+[np.round(Q[j]*32767) for j in USE],1).astype('<i2'); meta['clips'][k]=dict(at=len(blob),n=N,hit=None); blob+=A.tobytes(); blob+=b'\0'*(-len(blob)%4); print(k,N,'way',P[-1].round(2),'high',P[:,1].max().round(2))
open(D+'moves.bin','wb').write(blob); json.dump(meta,open(D+'moves.json','w')); print(len(blob),USE==meta['joints'])
