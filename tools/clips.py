from retarget import *
# name: file, from, to, contact, mirror, the limb that lands
SET={
 'idleT':('14_02',34.74,35.94,None,True),'idleS':('14_02',39.61,40.71,None,True),'idleM':('135_10',5.62,6.42,None,False),
 'jabK':('14_01',4.86,5.36,5.10,False,'handL'),'crossK':('13_17',4.92,5.80,5.20,False,'handR'),'hookK':('86_06',58.22,59.70,58.96,False,'handR'),'bootK':('86_06',26.62,27.75,27.13,False,'footR'),
 'smashK':('13_18',11.40,12.50,12.06,True,'handR'),'upK':('15_13',39.16,40.20,39.82,False,'handR'),'furyK':('86_06',47.86,49.30,48.36,False,'handR'),'airK':('75_16',1.84,2.34,2.12,False,'footR'),
 'jabS':('144_13',4.55,5.20,4.87,False,'handL'),'crossS':('144_20',3.95,4.62,4.25,False,'handR'),'hookS':('135_04',4.50,5.45,4.91,False,'footL'),'bootS':('86_08',37.92,39.00,38.42,False,'footR'),
 'smashS':('135_07',5.98,7.12,6.46,False,'footR'),'upS':('113_13',7.80,8.90,8.30,False,'footR'),'furyS':('87_01',1.22,3.10,2.02,False,'footR'),'airS':('90_05',2.02,2.80,2.60,False,'footL'),
 'jabM':('135_09',2.26,2.95,2.55,False,'handR'),'crossM':('135_09',4.14,4.90,4.43,False,'handL'),'hookM':('135_10',1.92,2.75,2.30,False,'handL'),'bootM':('135_01',24.82,25.42,25.07,False,'footR'),
 'smashM':('135_02',17.62,19.00,18.43,False,'handR'),'upM':('135_07',.50,1.45,.98,False,'footR'),'furyM':('135_01',24.82,26.00,25.46,False,'handR'),'airM':('90_06',3.25,4.10,3.86,False,'footL'),
 'jabV':('86_06',44.30,45.15,44.77,True,'handL'),'crossV':('86_06',38.52,39.36,38.97,False,'handR'),'hookV':('86_06',60.72,61.90,61.27,True,'handL'),'bootV':('13_17',2.98,3.72,3.27,False,'handR'),
 'smashV':('86_06',49.66,51.05,50.13,False,'handR'),'upV':('13_17',10.62,11.62,11.04,False,'handR'),'furyV':('88_06',.10,1.02,.55,False,'footR'),'airV':('90_07',5.40,6.30,6.05,False,'footL'),
 'low':('74_03',1.52,2.45,1.95,False,'footR'),
 'fall':('90_18',.55,1.55,None,False),'flip':('90_17',2.98,4.05,None,False),'rise':('140_08',2.05,5.45,None,False),
 'jump':('16_03',1.22,2.42,None,False),'block':('76_04',1.55,2.05,None,False),'hurtH':('137_15',2.30,3.50,None,False),'hurtB':('137_16',2.75,3.75,None,False),'daze':('137_15',5.10,8.60,None,False),
 'winK':('137_41',4.90,7.60,None,False),'winS':('56_03',14.05,15.35,None,False),'winM':('135_02',.90,2.90,None,False),'winV':('137_11',.20,3.60,None,False),
 'walkK':('137_42',2.10,4.60,None,False),'walkS':('91_33',2.35,4.62,None,False),'walkM':('137_24',1.80,4.40,None,False),'walkV':('137_12',2.10,4.40,None,False)}
# standing poses put together from two recordings: legs and hips from one, back and arms from the other. (legs, upper file, from, to, how much of it, lean kept)
MIXED={'idleK':('idleT','77_03',2.30,3.70,.46),'idleV':('idleS','137_11',2.00,3.60,.86)}
TURN={'bootS':0}
FPS=30
def one(n,a,z,c=None,m=False,limb=None,idle=False,walk=False):
    N=int(round((z-a)*FPS))+1; ts=a+np.arange(N)/FPS; W,P=world(n,ts*120)
    # facing comes from the fighter's guard just before the move, not from the twist of the blow
    ref,_=world(n,np.linspace(a-.25,a+.1,5)*120 if not idle else ts*120); fw=(ref['hips']@np.array([0,0,1.])+ref['chest']@np.array([0,0,1.])).mean(0); ang=np.arctan2(fw[0],fw[2])
    if walk: d=P[-1]-P[0]; ang=np.arctan2(d[0],d[2])
    if c:   # aim the blow itself along +x
        src=(limb[:-1]+('R' if limb[-1]=='L' else 'L')) if m else limb; w2,p2=world(n,np.array([c])*120); _,X=fk(locals_(w2),p2,0); d=X[src+'_']-X['hips']; ang=np.arctan2(d[0],d[2])
    Y=Rn.from_euler('y',np.pi/2-ang).as_matrix(); W={q:Y@v for q,v in W.items()}; P=P@Y.T
    if m: W,P=mir(W,P)
    return W,P-P[0]*[1,0,1]
def smoothq(Q):
    for q in Q:
        for i in range(1,len(Q[q])):
            if np.dot(Q[q][i],Q[q][i-1])<0: Q[q][i]*=-1
    return Q
def build():
    out={}
    for k,(n,a,z,c,m,*l) in SET.items():
        W,P=one(n,a,z,c,m,l[0] if l else None,k.startswith(('idle','win','daze')),k.startswith('walk')); out[k]=(P,smoothq(locals_(W)),None if c is None else (c-a)*FPS)
    for k,(legs,n,a,z,amt) in MIXED.items():
        n0,a0,z0,_,m0,*_=SET[legs]; WA,PA=one(n0,a0,z0,None,m0,None,True); WB,PB=one(n,a,z,None,False,None,True); N=len(PA); L=N-1
        # both loops are made the same length and each closes on itself
        def loop(W,N2):
            Q=locals_(W); R={}
            for j in Q:
                q=smoothq({0:Q[j].copy()})[0]; M=len(q)-1; r=Slerp(np.arange(M+1),Rn.from_quat(q)); f=np.arange(N2)/(N2-1); x=r(f*M).as_quat(); y=r(np.clip(f*M-M,0,M)).as_quat(); w=np.clip((f-.7)/.3,0,1)[:,None]; w=w*w*(3-2*w); s=np.sign((x*q[0]).sum(1,keepdims=True)); x=x*(1-w)+w*s*q[0]; R[j]=x/np.linalg.norm(x,axis=1,keepdims=True)
            return R
        N2=int(np.ceil(1.9*FPS))+1; QA=loop(WA,N2); QB=loop(WB,N2); f=np.arange(N2)/(N2-1)*L; P=np.stack([np.interp(f,np.arange(N),PA[:,i]) for i in range(3)],1); w=np.clip((f/L-.7)/.3,0,1)[:,None]; P=P*(1-w)+w*P[0]
        hipA=QA['hips']; UP=[j for j in USE if j not in('hips',) and j[:-1] not in('thigh','shin','foot','toe')]; Q={j:QA[j].copy() for j in USE}
        for j in UP:
            b=QB[j].copy()
            if j=='spine1': b=(Rn.from_quat(hipA).inv()*Rn.from_quat(QB['hips'])*Rn.from_quat(b)).as_quat()
            s=np.sign((b*Q[j]).sum(1,keepdims=True)); t=amt; r=Q[j]*(1-t)+b*s*t; Q[j]=r/np.linalg.norm(r,axis=1,keepdims=True)
        # the head keeps looking at the other fighter, however low the back goes
        R=lambda q:Rn.from_quat(q); chain=['hips','spine1','spine2','chest']; WA_=R(QA['hips']); WB_=R(Q['hips'])
        for j in chain[1:]: WA_=WA_*R(QA[j]); WB_=WB_*R(Q[j])
        neckA=WA_*R(QA['neck']); headA=neckA*R(QA['head']); neckB=WB_*R(Q['neck']); half=Rn.from_quat([ (Slerp([0,1],Rn.concatenate([neckB[i],neckA[i]]))(.6)).as_quat() for i in range(len(P))]); Q['neck']=(WB_.inv()*half).as_quat(); Q['head']=(half.inv()*headA).as_quat()
        out[k]=(P,smoothq(Q),None)
    return out
def mir(W,P):
    M=np.diag([1.,1,-1]); sw=lambda k:k[:-1]+('R' if k[-1]=='L' else 'L') if k[-1] in'LR' else k; Mr=np.diag([-1.,1,1]); return {sw(k):M@v@Mr for k,v in W.items()},P@M
if __name__=='__main__':
    import json,sys; from PIL import Image,ImageDraw
    C=build(); C.pop('idleT'); blob=b''; meta=dict(fps=FPS,joints=USE,scale=float(LEG),limb={k:v[5] for k,v in SET.items() if len(v)>5},clips={})
    for k,(P,Q,c) in C.items():
        meta['clips'][k]=dict(at=len(blob),n=len(P),hit=c and round(c,2)); A=np.concatenate([np.round(P*4000)]+[np.round(Q[j]*32767) for j in USE],1).astype('<i2'); blob+=A.tobytes(); blob+=b'\0'*(-len(blob)%4)
    open('/home/user/magnar3/data/moves.bin','wb').write(blob); json.dump(meta,open('/home/user/magnar3/data/moves.json','w')); print(len(blob),{k:(v['n'],v['hit']) for k,v in meta['clips'].items()}); print(USE)
    N=12;w,hh=110,140; ks=list(C); half=(len(ks)+1)//2; im=Image.new('RGB',(2*N*w,half*hh),'white'); d=ImageDraw.Draw(im)
    for r0,k in enumerate(ks):
        P,Q,c=C[k]; r=r0%half; xo=(r0//half)*N*w
        for i,f in enumerate(np.linspace(0,len(P)-1,N).round().astype(int)):
            _,X=fk(Q,P,f); ox,oy=xo+i*w+w*.38,r*hh+hh-10; pr=lambda v:(ox+(v[0])*45,oy-v[1]*58)
            for b in USE: d.line([pr(X[b]),pr(X[b+'_'])],fill=(225,70,50) if b[-1]=='L' else (50,130,225) if b[-1]=='R' else (30,30,30),width=3)
            h=pr(X['head_']); d.ellipse([h[0]-6,h[1]-2,h[0]+6,h[1]+12],outline=(0,0,0),width=2)
            if c is not None and abs(f-c)<=1.0*len(P)/N/2+.5: d.rectangle([xo+i*w+2,r*hh+2,xo+(i+1)*w-4,(r+1)*hh-4],outline=(255,140,0),width=2)
        d.text((xo+3,r*hh+4),k,fill=(200,0,0)); d.line([(xo,r*hh+hh-10),(xo+N*w,r*hh+hh-10)],fill=(210,210,210))
    im.save('../out/clips.png')
