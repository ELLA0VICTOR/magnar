import numpy as np, glob, os
ROOT='/home/user/cmu-mocap/data'
def path(n): return glob.glob(f'{ROOT}/**/{n}.bvh',recursive=True)[0]
def euler(z,y,x):
    z,y,x=[np.radians(a) for a in (z,y,x)]; cz,sz,cy,sy,cx,sx=np.cos(z),np.sin(z),np.cos(y),np.sin(y),np.cos(x),np.sin(x)
    # R = Rz*Ry*Rx
    R=np.empty(z.shape+(3,3))
    R[...,0,0]=cz*cy; R[...,0,1]=cz*sy*sx-sz*cx; R[...,0,2]=cz*sy*cx+sz*sx
    R[...,1,0]=sz*cy; R[...,1,1]=sz*sy*sx+cz*cx; R[...,1,2]=sz*sy*cx-cz*sx
    R[...,2,0]=-sy;   R[...,2,1]=cy*sx;          R[...,2,2]=cy*cx
    return R
class Bvh:
    def __init__(s,name):
        c=f'/tmp/bvhc/{name}.npz'; os.makedirs('/tmp/bvhc',exist_ok=True)
        L=open(path(name)).read().split('MOTION'); s.names=[];s.parent=[];s.off=[];stack=[];ends=[]
        end=False
        for ln in L[0].split('\n'):
            t=ln.split()
            if not t: continue
            if t[0] in('ROOT','JOINT'): s.names.append(t[1]); s.parent.append(stack[-1] if stack else -1); cur=len(s.names)-1
            elif t[0]=='End': end=True
            elif t[0]=='{': stack.append(-2 if end else cur)
            elif t[0]=='}':
                if stack.pop()==-2: end=False
            elif t[0]=='OFFSET' and not end: s.off.append([float(v) for v in t[1:]])
        s.off=np.array(s.off); m=L[1].strip().split('\n'); 
        if os.path.exists(c): D=np.load(c)['D']
        else: D=np.fromstring(' '.join(m[2:]),sep=' ').reshape(len(m)-2,-1); np.savez_compressed(c,D=D.astype('f4'))
        s.D=D.astype('f8'); s.n=len(D); s.pos0=s.D[:,:3]
        s.local=euler(*[s.D[:,3+i::3] for i in range(3)])  # (frames,joints,3,3)
        s.R=np.empty_like(s.local); s.P=np.empty((s.n,len(s.names),3))
        for j,p in enumerate(s.parent):
            if p<0: s.R[:,j]=s.local[:,j]; s.P[:,j]=s.pos0
            else: s.R[:,j]=s.R[:,p]@s.local[:,j]; s.P[:,j]=s.P[:,p]+np.einsum('fij,j->fi',s.R[:,p],s.off[j])
        s.i={n:k for k,n in enumerate(s.names)}
