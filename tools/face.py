import sys; from parts import *; from prev import *
from PIL import Image
ns=sys.argv[1:]; W=Image.new('RGB',(1640,len(ns)*560))
for k,n in enumerate(ns):
    s=reset(); bpy.context.scene.cycles.samples=16; sun((.75,0,.7),2.6,(1,.93,.82)); sun((1.0,0,-2.4),4,(.5,.7,1)); V,VT,G=base(); b=Body(n)
    v=b.v; m=mat('s',(1,1,1),.48,0,f'/tmp/{n}_skin.png',sss=.10); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/tmp/{n}_skinh.png'); t.image.colorspace_settings.name='Non-Color'; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.011; nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); o=mesh('b',Z(v),b.f,VT,b.uf,m); o.modifiers.new('s','SUBSURF').render_levels=1
    for e in('helper-l-eye','helper-r-eye'): mesh('e',Z(b.raw),G[e][0],mat=mat('e',(.8,.8,.8),.1))
    hy=b.H['head'][1]+.03; H_=b.H['headtop'][1]
    cam((.0,-1.1,hy+.02),(0,0,hy),85,(410,560)); shoot('/tmp/f1.png'); cam((.85,-.85,hy+.02),(0,-.05,hy),85,(410,560)); shoot('/tmp/f2.png'); cam((1.3,-3.6,H_*.62),(0,0,H_*.52),58,(410,560)); shoot('/tmp/f3.png'); cam((-1.5,3.6,H_*.62),(0,0,H_*.52),58,(410,560)); shoot('/tmp/f4.png')
    for i in range(4): W.paste(Image.open(f'/tmp/f{i+1}.png').convert('RGB'),(i*410,k*560))
W.save('/home/user/magnar3/out/face-'+'-'.join(ns)+'.png')
