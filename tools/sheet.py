# lays a recording out as stick figures, one every `step` seconds, to pick moments from
import sys; from retarget import *; from PIL import Image,ImageDraw
n,a,z,step,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
b=load(n); z=min(z,b.n/120); ts=np.arange(a,z,step); W,P=world(n,ts*120); Q=locals_(W); w,h=78,140; C=20; R=-(-len(ts)//C); im=Image.new('RGB',(C*w,R*h),'white'); d=ImageDraw.Draw(im)
fw=W['hips'][0]@np.array([0,0,1.]); ang=np.arctan2(fw[0],fw[2]); Y=Rn.from_euler('y',np.pi/2-ang).as_matrix()
for i in range(len(ts)):
    _,X=fk(Q,P,i); ox,oy=(i%C)*w+w/2,(i//C)*h+h-8; c=X['hips']; pr=lambda v:(ox+((Y@(v-c))[0])*44,oy-v[1]*50)
    for k in USE: d.line([pr(X[k]),pr(X[k+'_'])],fill=(225,70,50) if k[-1]=='L' else (50,130,225) if k[-1]=='R' else (30,30,30),width=3)
    q=pr(X['head_']); d.ellipse([q[0]-5,q[1]-2,q[0]+5,q[1]+10],outline=(0,0,0),width=2); d.text((ox-w/2+2,oy-h+10),f'{ts[i]:.2f}',fill=(200,0,0))
im.save(out); print(n,b.n/120,'s',len(ts))
