# Finds the face's own landmarks (brow line, ears, lips) from the regions MakeHuman's shape targets move.
import numpy as np; from mh import target, joints
from scipy.interpolate import CubicSpline
def marks(b):
    v=b.raw; e=joints(v)['eye.L'][0]; F=lambda P: np.c_[P[:,0]*100,(P[:,1]-(e[1]-.02))*100,(P[:,2]-(e[2]-.09))*100]
    def reg(n,lo=.25):
        i,d=target(n); l=np.linalg.norm(d,axis=1); l/=l.max(); k=l>lo; return F(v[i[k]]),l[k]
    ear=np.concatenate([reg('ears/l-ear-scale-incr',.35)[0]]); er=dict(z=(np.percentile(ear[:,2],8),np.percentile(ear[:,2],92)),y=(np.percentile(ear[:,1],6),np.percentile(ear[:,1],94)),x=np.percentile(ear[:,0],5))
    P,w=reg('eyebrows/eyebrows-trans-up',.35); k=P[:,0]>.2; P,w=P[k],w[k]; br=[]
    for x in (1.3,2.2,3.3,4.4,5.4): q=w*np.exp(-((P[:,0]-x)/.55)**2); br.append((x,float((P[:,1]*q).sum()/q.sum())))
    up,uw=reg('mouth/mouth-upperlip-volume-incr',.3); lo,lw=reg('mouth/mouth-lowerlip-volume-incr',.3); ly=(np.average(up[:,1],weights=uw)+np.average(lo[:,1],weights=lw))/2; lx=max(up[:,0].max(),lo[:,0].max())
    ul,_=reg('eyes/l-eye-height2-incr',.3); return dict(ear=er,brow=br,lip=(lx,ly),eye=(e[0]*100,2.0),lid=(ul[:,0].min(),ul[:,0].max(),ul[:,1].min(),ul[:,1].max()))
if __name__=='__main__':
    from parts import Body
    for n in('korr','sefa','kesh','vara'): print(n,marks(Body(n)))
