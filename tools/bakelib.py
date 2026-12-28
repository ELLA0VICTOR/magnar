import numpy as np, numba as nb
@nb.njit(cache=True)
def _rast(uv,at,S,out,mask):
    n,K=at.shape[0],at.shape[2]
    for t in range(n):
        ax,ay,bx,by,cx,cy=uv[t,0,0]*S-.5,(1-uv[t,0,1])*S-.5,uv[t,1,0]*S-.5,(1-uv[t,1,1])*S-.5,uv[t,2,0]*S-.5,(1-uv[t,2,1])*S-.5
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-12: continue
        x0,x1=max(0,int(np.floor(min(ax,bx,cx)))),min(S-1,int(np.ceil(max(ax,bx,cx)))); y0,y1=max(0,int(np.floor(min(ay,by,cy)))),min(S-1,int(np.ceil(max(ay,by,cy))))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                a=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/d; b=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/d; c=1-a-b
                if a>=-1e-4 and b>=-1e-4 and c>=-1e-4:
                    for k in range(K): out[y,x,k]=a*at[t,0,k]+b*at[t,1,k]+c*at[t,2,k]
                    mask[y,x]=1
def rast(uv,at,S):
    at=np.ascontiguousarray(at.astype('f8')); out=np.zeros((S,S,at.shape[2])); m=np.zeros((S,S),'u1'); _rast(np.ascontiguousarray(uv.astype('f8')),at,S,out,m); return out,m.astype(bool)
def spread(img,mask,n=12):
    """Bleeds colours past the edge of each island so mip levels don't pick up background."""
    import cv2; img=img.astype('f4').copy(); m=mask.astype('f4').copy(); 
    if img.ndim==2: img=img[...,None]
    for _ in range(n):
        k=cv2.blur(m,(3,3)); s=np.stack([cv2.blur(img[...,c]*m,(3,3)) for c in range(img.shape[2])],-1); e=(m==0)&(k>0); img[e]=(s[e]/k[e][:,None]); m[e]=1
    return img.squeeze()
@nb.njit(cache=True)
def _h(i,j,k):
    n=(i*374761393+j*668265263+k*2147483647)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@nb.njit(cache=True,parallel=True)
def noise(P):
    n=P.shape[0]; o=np.empty(n)
    for q in nb.prange(n):
        x,y,z=P[q]; i,j,k=int(np.floor(x)),int(np.floor(y)),int(np.floor(z)); f,g,h=x-i,y-j,z-k; f=f*f*(3-2*f); g=g*g*(3-2*g); h=h*h*(3-2*h); s=0.
        for a in range(2):
            for b in range(2):
                for c in range(2): s+=(f if a else 1-f)*(g if b else 1-g)*(h if c else 1-h)*_h(i+a,j+b,k+c)
        o[q]=s*2-1
    return o
def _turn(x,y,z):
    c,s=np.cos,np.sin; return np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])
TURN=_turn(.62,.87,.41)
def fbm(P,f,o=4,g=.5):
    sh=P.shape[:-1]; Q=P.reshape(-1,3).astype('f8'); s=0;a=1;t=0   # turned a little for each layer, so flat cloth shows no squares
    for i in range(o): Q=Q@TURN; s=s+a*noise(Q*f*2**i+i*17.3); t+=a; a*=g
    return (s/t).reshape(sh)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def tangents(P,uv,tri_v,tri_uv,nv):
    """Per-corner tangent frames from triangles (tri_v indices into P, tri_uv corner uvs)."""
    p=P[tri_v]; e1,e2=p[:,1]-p[:,0],p[:,2]-p[:,0]; d1,d2=tri_uv[:,1]-tri_uv[:,0],tri_uv[:,2]-tri_uv[:,0]; r=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; r[np.abs(r)<1e-12]=1e-12
    T=(e1*d2[:,1:2]-e2*d1[:,1:2])/r[:,None]; return T
def vnormals(P,tri):
    p=P[tri]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); N=np.zeros_like(P); 
    for k in range(3): np.add.at(N,tri[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def quads(f): return np.concatenate([f[:,[0,1,2]],f[:,[0,2,3]]])
def height_normal(h,Px,strength=1):
    """Tangent-space normal (x right, y up in the picture) from a height picture in metres; Px = metres per pixel (picture or number)."""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*Px); gy=(np.roll(h,1,0)-np.roll(h,-1,0))/(2*Px); n=np.stack([-gx*strength,-gy*strength,np.ones_like(h)],-1); return n/np.linalg.norm(n,axis=-1,keepdims=True)
