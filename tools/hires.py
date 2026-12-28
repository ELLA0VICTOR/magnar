# Saves smooth high-detail versions of each body (points, triangles, uvs, blended region masks) for baking.
import numpy as np, bpy; from mh import *; from cast import CAST; from prev import reset; import sys
def lipmask(n):
    m=np.zeros(n)
    for t in('mouth/mouth-upperlip-volume-incr','mouth/mouth-lowerlip-volume-incr'):
        i,d=target(t); l=np.linalg.norm(d,axis=1); m[i]=np.maximum(m[i],l/l.max())
    return m
for name in sys.argv[1:]:
    rec=CAST[name]['recipe']
    s=reset(); V,VT,G=base(); fb,uf=G['body']; raw=shape(rec); v=fist(raw,curl=(73,90,54),thumb=(45,30,60)); y0=raw[np.unique(fb)][:,1].min(); v[:,1]-=y0; raw[:,1]-=y0; v*=.1; raw*=.1
    H=bone_heads(raw); W=weights(len(V)); lip=lipmask(len(V))
    # mask channels: lip, hand, foot, head, neck
    ear=np.zeros(len(V)); 
    ch=np.c_[lip,W[:,[BONES.index('handL'),BONES.index('handR')]].sum(1),W[:,[BONES.index(b) for b in('footL','footR','toeL','toeR')]].sum(1),W[:,BONES.index('head')],W[:,BONES.index('neck')]]
    m=bpy.data.meshes.new('b'); m.from_pydata(v.tolist(),[],fb.tolist()); l=m.uv_layers.new(name='uv'); l.data.foreach_set('uv',VT[uf.reshape(-1)].astype('f4').ravel())
    # carry masks through subdivision as colours
    for c in range(ch.shape[1]): a=m.attributes.new(f'c{c}','FLOAT','POINT'); a.data.foreach_set('value',ch[:,c].astype('f4'))
    o=bpy.data.objects.new('b',m); bpy.context.collection.objects.link(o); sm=o.modifiers.new('s','SUBSURF'); sm.levels=sm.render_levels=2; sm.uv_smooth='NONE'; 
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles()
    P=np.empty(len(e.vertices)*3,'f4'); e.vertices.foreach_get('co',P); P=P.reshape(-1,3); T=np.empty(len(e.loop_triangles)*3,'i4'); e.loop_triangles.foreach_get('vertices',T); L=np.empty(len(T),'i4'); e.loop_triangles.foreach_get('loops',L); U=np.empty(len(e.loops)*2,'f4'); e.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2)
    N=np.empty(len(P)*3,'f4'); e.vertices.foreach_get('normal',N); C=[]
    for c in range(ch.shape[1]): a=np.empty(len(P),'f4'); e.attributes[f'c{c}'].data.foreach_get('value',a); C.append(a)
    np.savez_compressed(f'/tmp/{name}_hi.npz',P=P,N=N.reshape(-1,3),T=T.reshape(-1,3),UV=U[L].reshape(-1,3,2),C=np.stack(C,1),low=v,raw=raw,W=W,heads=np.array([H[k] for k in H]),hk=np.array(list(H)))
    print(name,P.shape,T.reshape(-1,3).shape,{k:H[k].round(3).tolist() for k in('hips','spine1','spine2','chest','neck','head','clavL','armAL','armBL','foreAL','foreBL','handL','thighL','shinL','footL','toeL')})
