# Moves recorded people's motion (CMU, via the BVH copies) onto the game's skeleton. Output: per clip, hips offset and joint turns at 30 pictures a second.
import numpy as np, json; from bvh import Bvh; from scipy.spatial.transform import Rotation as Rn, Slerp
from mh import BONES, PARENT, bone_heads, shape
from recipes import TARN, SEFA
raw=shape(SEFA)*.1; import mh; raw[:,1]-=raw[np.unique(mh.base()[2]['body'][0])][:,1].min(); 
def heads(rec):
    v=shape(rec); v[:,1]-=v[np.unique(mh.base()[2]['body'][0])][:,1].min(); v*=.1; return bone_heads(v)
H=heads(TARN)     # joint directions are close enough between the two to share one set of clips
# child used to aim each bone
AIM={'hips':'spine1','spine1':'spine2','spine2':'chest','chest':'neck','neck':'head','head':'headtop'}
for s in'LR': AIM.update({'clav'+s:'armA'+s,'armA'+s:'foreA'+s,'foreA'+s:'hand'+s,'hand'+s:'knuckle'+s,'thigh'+s:'shin'+s,'shin'+s:'foot'+s,'foot'+s:'toe'+s,'toe'+s:'tip'+s})
SRC={'hips':'Hips','spine1':'LowerBack','spine2':'Spine','chest':'Spine1','neck':'Neck1','head':'Head'}
for s,n in(('L','Left'),('R','Right')): SRC.update({'clav'+s:n+'Shoulder','armA'+s:n+'Arm','foreA'+s:n+'ForeArm','hand'+s:n+'Hand','thigh'+s:n+'UpLeg','shin'+s:n+'Leg','foot'+s:n+'Foot','toe'+s:n+'ToeBase'})
USE=[b for b in BONES if b in SRC]     # the split arm bones are worked out in the game
SCH={'hips':None}
def u(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def rot_between(a,b):
    a,b=u(a),u(b); c=np.cross(a,b); d=np.dot(a,b)
    if d>.999999: return np.eye(3)
    K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]); return np.eye(3)+K+K@K/(1+d)
# T-pose of the target: arms straight out, legs straight down, like frame 0 of every source file
Tdir={}
for s,x in(('L',1),('R',-1)):
    for b in('armA','foreA','hand'): Tdir[b+s]=np.array([x,0,0.])
    for b in('thigh','shin'): Tdir[b+s]=np.array([0,-1.,0])
class Clip: pass
_c={}
def load(n):
    if n not in _c: _c[n]=Bvh(n)
    return _c[n]
PAR={b:(PARENT[b] if PARENT[b] in USE or PARENT[b] is None else {'foreA'+b[-1]:'armA'+b[-1],'hand'+b[-1]:'foreA'+b[-1]}[b]) for b in USE}
def tpose_rot():
    """World turn that takes the rest pose (arms down at an angle) to the T-pose, bone by bone."""
    R={}
    for b in USE:
        p=PAR[b]; R0=R[p] if p else np.eye(3)
        if b in Tdir: d=R0@u(H[AIM[b]]-H[b]); R[b]=rot_between(d,Tdir[b])@R0
        else: R[b]=R0 if b[:4] not in('foot','toeL','toeR') and b[:3]!='toe' else np.eye(3)
    for s in'LR':
        # legs: keep the foot flat under a straight leg
        R['foot'+s]=np.eye(3); R['toe'+s]=np.eye(3)
    return R
TR=tpose_rot(); HIP=H['hips'][1]; LEG=(H['thighL'][1]-H['footL'][1])
def world(n,frames):
    """World turns of our bones at the given source frames, plus hips position scaled to our legs."""
    b=load(n); f=np.clip(np.round(frames).astype(int),1,b.n-1); W={}
    for k in USE: j=b.i[SRC[k]]; W[k]=b.R[f,j]@np.linalg.inv(b.R[0,j])@TR[k]
    sl=(b.P[0,b.i['LeftUpLeg'],1]-b.P[0,b.i['LeftFoot'],1]); P=b.P[f,b.i['Hips']]*(LEG/sl); return W,P
def yawfix(W,P,face_from,mirror=False,turn=0.):
    """Turns the clip so the fighter faces +x at the start (chest direction of the frames given), and mirrors it if asked."""
    fw=(W['chest'][face_from]@np.array([0,0,1.])+W['hips'][face_from]@np.array([0,0,1.])).mean(0); a=np.arctan2(fw[0],fw[2]); Y=Rn.from_euler('y',np.pi/2-a+np.radians(turn)).as_matrix(); W={k:Y@v for k,v in W.items()}; P=P@Y.T
    if mirror:
        M=np.diag([1.,1,-1]); sw=lambda k:k[:-1]+('R' if k[-1]=='L' else 'L') if k[-1] in'LR' else k; Mr=np.diag([-1.,1,1]); W={sw(k):M@v@Mr for k,v in W.items()}; P=P@M
    return W,P
def locals_(W):
    Q={}
    for k in USE: p=PAR[k]; R=W[k] if p is None else np.linalg.inv(W[p])@W[k]; Q[k]=Rn.from_matrix(R).as_quat()
    return Q
def fk(Q,P,i,HH=None):
    HH=HH or H; W={};X={}
    for k in USE:
        p=PAR[k]; R=Rn.from_quat(Q[k][i]).as_matrix(); 
        if p is None: W[k]=R; X[k]=P[i].copy()
        else: W[k]=W[p]@R; X[k]=X[p]+W[p]@(HH[k]-HH[p])
        X[k+'_']=X[k]+W[k]@(HH[AIM[k]]-HH[k])
    return W,X
