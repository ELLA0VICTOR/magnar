# Loose trousers and boots: pushes the leg surface out, lets Blender's cloth solver fold it, and writes a new high and low body.
import numpy as np, bpy, sys; from mh import *; from prev import reset; from bakelib import smooth, vnormals, fbm
import scipy.sparse as sp
from cast import CAST; name=sys.argv[1]; K_=CAST[name]; z=np.load(f'/tmp/{name}_hi.npz',allow_pickle=True); low=z['low'].astype('f8'); W=z['W']; V,VT,G=base(); fb,uf=G['body']; H=dict(zip(z['hk'],z['heads']))
big=K_['puff']>.018; waist=H['hips'][1]+K_['waist']; boot=K_['boot']
n=len(low); used=np.unique(fb); 
E=np.concatenate([fb[:,[i,(i+1)%4]] for i in range(4)]); A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; deg=np.asarray(A.sum(1)).ravel(); deg[deg==0]=1; L=sp.diags(1/deg)@A
tri=quadt=np.concatenate([fb[:,[0,1,2]],fb[:,[0,2,3]]]); 
hand=W[:,[BONES.index('handL'),BONES.index('handR')]].sum(1); arm=W[:,[BONES.index(b+s) for s in'LR' for b in('armA','armB','foreA','foreB','hand')]].sum(1)
v=low.copy(); y=v[:,1]; legs=(arm<.2)
# boots: melt the toes together, puff out, flat sole
bt=legs&(y<boot+.02); b=v.copy()
fi=np.zeros(n,bool); fi[used]=1
bt=bt&fi
v[bt]=b[bt]
# trousers
N=vnormals(v,tri); tr=legs&(y>boot-.03)&(y<waist+.005)
k=smooth(boot-.02,boot+.12,y)*smooth(waist+.01,waist-.12,y); amt=(.004+k*K_['puff']); 
if big: # inner thighs get less so the legs don't cross
    inner=np.clip(-N[:,0]*np.sign(v[:,0]),0,1); amt*=1-.55*inner
c=v.copy()
for _ in range(25): c=c+(L@c-c)*(tr*.5*smooth(boot-.02,boot+.05,y)*smooth(waist+.01,waist-.04,y))[:,None]
c[tr]+=N[tr]*amt[tr,None]
reset(); sc=bpy.context.scene
sel=np.all(tr[fb],1); ids=np.unique(fb[sel]); re=-np.ones(n,int); re[ids]=np.arange(len(ids))
m=bpy.data.meshes.new('t'); m.from_pydata((c[ids]@np.array([[1,0,0],[0,0,1],[0,-1,0]])).tolist(),[],re[fb[sel]].tolist()); lu=m.uv_layers.new(name='uv'); lu.data.foreach_set('uv',VT[uf[sel].reshape(-1)].astype('f4').ravel()); o=bpy.data.objects.new('t',m); sc.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
sb=o.modifiers.new('s','SUBSURF'); sb.levels=2; sb.uv_smooth='NONE'; bpy.ops.object.modifier_apply(modifier='s'); m=o.data
P0=np.array([p.co[:] for p in m.vertices]); yy=P0[:,2]; pin=o.vertex_groups.new(name='pin')
for i,h in enumerate(yy): 
    w=max(float(smooth(waist-.045,waist-.01,h)),float(smooth(boot+.05,boot+.005,h))); 
    if w>0: pin.add([i],w,'REPLACE')
cb=bpy.data.meshes.new('c'); body=low.copy(); cb.from_pydata((body@np.array([[1,0,0],[0,0,1],[0,-1,0]])).tolist(),[],fb.tolist()); co=bpy.data.objects.new('c',cb); sc.collection.objects.link(co); cm=co.modifiers.new('c','COLLISION'); co.collision.thickness_outer=.004; co.collision.cloth_friction=8
cl=o.modifiers.new('cl','CLOTH'); st=cl.settings; st.quality=6; st.mass=.35; st.tension_stiffness=18; st.compression_stiffness=18; st.shear_stiffness=6; st.bending_stiffness=K_['bend']; st.vertex_group_mass='pin'; st.shrink_min=K_['shrink']; st.air_damping=2; cl.collision_settings.distance_min=.004; cl.collision_settings.use_self_collision=False
F=34; sc.frame_end=F; cl.point_cache.frame_end=F
for f in range(1,F+1): sc.frame_set(f)
e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); P1=np.array([p.co[:] for p in e.vertices]); print(name,'moved',np.linalg.norm(P1-P0,axis=1).mean(),np.linalg.norm(P1-P0,axis=1).max())
# original verts keep their first indices after one subdivision; write them back, then resubdivide everything for the high mesh
c1=P1@np.array([[1,0,0],[0,0,-1],[0,1,0]]); v[ids]=c1[:len(ids)]
m.calc_loop_triangles(); LT=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('loops',LT); LV=np.empty(len(LT),'i4'); m.loop_triangles.foreach_get('vertices',LV); UU=np.empty(len(m.loops)*2,'f4'); m.uv_layers[0].data.foreach_get('uv',UU); UU=UU.reshape(-1,2)[LT].reshape(-1,3,2)
np.savez_compressed(f'/tmp/{name}_cl.npz',ctri=LV.reshape(-1,3),cuv=UU,low=v,cloth=c1,cloth0=c[ids],ids=ids,faces=np.array([list(p.vertices) for p in m.polygons]),bt=bt,tr=tr,waist=waist,boot=boot)
