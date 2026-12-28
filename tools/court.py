# The temple court: a stone yard on a mountain top at blue dusk. A timber hall with curved roofs on the left, an open gallery with pupils on the right, a stone rail and the drop into cloud behind.
# Built as a real place in Blender, lit with real light, and the light baked into one picture, so the game's camera can go anywhere in it.   court.py build [bake size] [samples]  |  floor  |  env
import sys, os, bpy, numpy as np, math, random, struct; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree; from mh import *; from recipes import body as macro; from prev import reset; from bakelib import fbm, smooth
what=sys.argv[1]; TMP='/tmp/stage/'; OUT='/home/user/magnar3/data/'; R=random.Random(4); s=reset(); C=bpy.context.collection; pi=math.pi; s.view_settings.view_transform='Standard'
OB=[]     # everything that goes into the picture: (object, sharpness)
# ---------- paint
def nodes(name): m=bpy.data.materials.new(name); m.use_nodes=True; return m,m.node_tree.nodes,m.node_tree.links,m.node_tree.nodes['Principled BSDF']
def ramp(n,l,src,p0,p1,a,b):
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[1].position=p1; r.color_ramp.elements[0].color=(*a,1); r.color_ramp.elements[1].color=(*b,1); l.new(src,r.inputs[0]); return r.outputs[0]
def noise_(n,l,scale,detail=8,rough=.6,stretch=(1,1,1),src='Object'):
    tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; l.new(tc.outputs[src],mp.inputs[0]); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; q.inputs['Roughness'].default_value=rough; l.new(mp.outputs[0],q.inputs['Vector']); return q.outputs['Fac']
def bump(n,l,p,h,k=.3,d=.03,prev=None):
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=k; b.inputs['Distance'].default_value=d; l.new(h,b.inputs['Height']); 
    if prev: l.new(prev,b.inputs['Normal'])
    l.new(b.outputs[0],p.inputs['Normal']); return b.outputs[0]
def rough_(name,a,b,scale=1.4,rough=.8,stretch=(1,1,1),k=.35,p0=.32,p1=.70,worn=None):
    m,n,l,p=nodes(name); f=noise_(n,l,scale,9,.64,stretch); c=ramp(n,l,f,p0,p1,a,b)
    if worn: f2=noise_(n,l,scale*3.1,9,.66); g=ramp(n,l,f2,.56,.66,(0,0,0),(1,1,1)); mx=n.new('ShaderNodeMixRGB'); l.new(g,mx.inputs[0]); l.new(c,mx.inputs[1]); mx.inputs[2].default_value=(*worn,1); c=mx.outputs[0]
    l.new(c,p.inputs['Base Color']); p.inputs['Roughness'].default_value=rough; bump(n,l,p,f,k); return m
def glow(name,c,e): m,n,l,p=nodes(name); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=e; return m
def tilemat(name,a,b,w=.27,row=.36):
    """Rounded clay tiles running down the roof. Uses the picture layer 'tile' measured in metres."""
    m,n,l,p=nodes(name); uv=n.new('ShaderNodeUVMap'); uv.uv_map='tile'; sx=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],sx.inputs[0])
    def M(op,*a_):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate(a_): 
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: l.new(v,q.inputs[i])
        return q.outputs[0]
    u=M('ABSOLUTE',M('SINE',M('MULTIPLY',sx.outputs[0],pi/w))); v=M('FRACT',M('DIVIDE',sx.outputs[1],row)); h=M('ADD',M('POWER',u,.6),M('MULTIPLY',v,.35)); f=noise_(n,l,2.2,8,.65); f2=noise_(n,l,.5,5,.6); c=ramp(n,l,f,.30,.72,a,b); dk=ramp(n,l,u,.0,.42,(.10,.10,.12),(1,1,1)); mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.88; l.new(c,mx.inputs[1]); l.new(dk,mx.inputs[2]); e=ramp(n,l,v,.0,.12,(.35,.35,.38),(1,1,1)); m2=n.new('ShaderNodeMixRGB'); m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=.7; l.new(mx.outputs[0],m2.inputs[1]); l.new(e,m2.inputs[2]); mo=ramp(n,l,f2,.52,.66,(0,0,0),(1,1,1)); m3=n.new('ShaderNodeMixRGB'); m4=M('MULTIPLY',mo,.40); l.new(m4,m3.inputs[0]); l.new(m2.outputs[0],m3.inputs[1]); m3.inputs[2].default_value=(.045,.070,.035,1); l.new(m3.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.55; bump(n,l,p,h,.9,.06); return m
def lattice(name,cell=.17,bar=.10,e=1.35):
    """Paper window with a wooden lattice, lamp light behind it."""
    m,n,l,p=nodes(name); uv=n.new('ShaderNodeUVMap'); uv.uv_map='tile'; bk=n.new('ShaderNodeTexBrick'); bk.offset=0; bk.inputs['Scale'].default_value=1; bk.inputs['Brick Width'].default_value=cell; bk.inputs['Row Height'].default_value=cell*1.5; bk.inputs['Mortar Size'].default_value=cell*bar; bk.inputs['Mortar Smooth'].default_value=.05; l.new(uv.outputs[0],bk.inputs['Vector']); bk.inputs['Color1'].default_value=(1,.62,.27,1); bk.inputs['Color2'].default_value=(.90,.50,.20,1); bk.inputs['Mortar'].default_value=(.045,.012,.008,1); l.new(bk.outputs['Color'],p.inputs['Base Color']); f=noise_(n,l,.9,4); g=ramp(n,l,f,.25,.75,(.35,.30,.26),(1,1,1)); mx=n.new('ShaderNodeMixRGB'); mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; l.new(bk.outputs['Color'],mx.inputs[1]); l.new(g,mx.inputs[2]); l.new(mx.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e; p.inputs['Roughness'].default_value=.7; return m
RED=rough_('red',(.17,.016,.012),(.36,.045,.026),1.2,.38,(1,1,.25),.2,worn=(.10,.022,.016)); WOOD=rough_('wood',(.060,.030,.017),(.165,.085,.045),2.2,.7,(1,1,.2),.4); DARKW=rough_('darkw',(.020,.012,.010),(.055,.030,.020),2.,.7,(1,1,.3),.3); STONE=rough_('stone',(.13,.14,.155),(.33,.33,.33),1.3,.85,k=.5,worn=(.085,.105,.075)); STONE2=rough_('stone2',(.075,.085,.10),(.19,.195,.205),1.0,.85,k=.5,worn=(.05,.075,.045)); PLASTER=rough_('plaster',(.34,.29,.23),(.56,.49,.40),.8,.9,k=.15,worn=(.25,.20,.16)); TILE=tilemat('tile',(.030,.060,.075),(.085,.135,.150)); GOLD=rough_('gold',(.36,.19,.035),(.66,.40,.09),3.,.35,k=.15); GOLD.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.6; BLUE=rough_('blue',(.018,.075,.115),(.040,.165,.190),2.,.5,k=.1,worn=(.02,.05,.06)); BRONZE=rough_('bronze',(.10,.062,.028),(.27,.165,.065),2.2,.42,worn=(.055,.13,.105)); BRONZE.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.5; ROCK=rough_('rock',(.030,.042,.052),(.120,.130,.135),.7,.9,k=.9,worn=(.028,.055,.030)); LEAF=rough_('leaf',(.006,.026,.018),(.030,.085,.045),9.,.8,k=.9,p0=.36,p1=.64); BARK=rough_('bark',(.030,.020,.016),(.095,.060,.045),4.,.9,(1,1,.3),.8); LAMP=glow('lamp',(1,.42,.12),5.5); PAPER=lattice('paper'); SKIN=rough_('hide',(.42,.32,.20),(.62,.50,.34),2.,.6,k=.1); BLACK=rough_('black',(.010,.010,.012),(.026,.024,.028),3.,.5,k=.1); STRAW=rough_('straw',(.36,.24,.10),(.58,.42,.20),6.,.8,k=.4)
# ---------- shapes
def add(me,mat,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),smooth_=False,q=1.,mv=(0,0,0)):
    o=bpy.data.objects.new(me.name,me); o.location=loc; o.rotation_euler=rot; o.scale=scale; C.objects.link(o)
    if mat and not me.materials: me.materials.append(mat)
    if smooth_: me.shade_smooth()
    OB.append([o,q,mv]); return o
def geo(V,F,uv=None,name='g'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],F); l=me.uv_layers.new(name='tile')
    if uv is not None: l.data.foreach_set('uv',np.array([uv[i] for f in F for i in f],'f4').ravel())
    return me
def box(x0,x1,y0,y1,z0,z1,mat,q=1.,rot=None,uvw=None,mv=(0,0,0)):
    V=[(x,y,z) for z in(z0,z1) for y in(y0,y1) for x in(x0,x1)]; F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]; me=bpy.data.meshes.new('box'); me.from_pydata(V,[],F); l=me.uv_layers.new(name='tile'); a=[]
    for f in F:
        P=[V[i] for i in f]; ax=max(range(3),key=lambda k:0 if max(p[k] for p in P)-min(p[k] for p in P)>1e-6 else 1); k=[i for i in range(3) if i!=ax]; a+=[(p[k[0]],p[k[1]]) for p in P]
    l.data.foreach_set('uv',np.array(a,'f4').ravel()); return add(me,mat,q=q,mv=mv) if rot is None else add(me,mat,rot[0],rot[1],q=q,mv=mv)
def lathe(prof,n=16,name='l'):
    V=[(math.cos(i/n*2*pi)*r,math.sin(i/n*2*pi)*r,z) for z,r in prof for i in range(n)]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; F+=[tuple(range((len(prof)-1)*n,len(prof)*n)),tuple(range(n))[::-1]]; return geo(V,F,name=name)
def rail(pts,r,mat,n=6,q=1.,taper=None):
    P=np.array(pts,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; up=np.array([0,0,1.]); S=np.cross(T,up); S/=np.maximum(np.linalg.norm(S,axis=1),1e-6)[:,None]; U=np.cross(S,T); rr=np.broadcast_to(r if taper is None else taper,len(P)); V=[P[i]+(S[i]*math.cos(a)+U[i]*math.sin(a))*rr[i] for i in range(len(P)) for a in np.arange(n)/n*2*pi]; F=[(i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n) for i in range(len(P)-1) for k in range(n)]+[tuple(range(n)),tuple(range((len(P)-1)*n,len(P)*n))[::-1]]; return add(geo(V,F),mat,smooth_=True,q=q)
def roof(W,D,z,h,lift=.55,top=.58,rise=1.55,nu=22,nv=7,mat=None,X=None,ends=True):
    """A hipped roof with curved slopes and corners that turn up. W and D are half sizes at the eave. X places it."""
    mat=mat or TILE; X=X or (lambda P:P); H=lambda v,u: z+h*max(0,1-v)**rise+lift*abs(u)**5*v**2.5; objs=[]
    def face(fn,nu,uvf):
        V=[];U=[];F=[]
        for j in range(nv+1):
            for i in range(nu+1): v=j/nv; u=i/nu*2-1; p=fn(u,v); V.append(X(p)); U.append(uvf(u,v,p))
        for j in range(nv):
            for i in range(nu): a=j*(nu+1)+i; F.append((a,a+nu+1,a+nu+2,a+1))
        o=add(geo(V,F,U,'roof'),mat,smooth_=True,q=1.); objs.append(o); under=[(x_[0],x_[1],x_[2]-.13) for x_ in V]; add(geo(under,[f[::-1] for f in F],None,'soffit'),DARKW,smooth_=True,q=.45)
    ln=math.hypot(D,h)
    for sg in(1,-1): face(lambda u,v: np.array([sg*-u*(W*top+(W-W*top)*v),sg*D*v*1.0,H(v,u)]),nu,lambda u,v,p:(p[0],v*ln)); 
    if ends:
        for sg in(1,-1): face(lambda u,v: np.array([sg*(W*top+(W-W*top)*v),sg*u*D*v,H(v,u)]),max(6,int(nu*D/W)),lambda u,v,p:(p[1],v*ln))
    # ridges, with their ends turned up
    x0=W*top; rd=[(x,0,z+h+.10+.34*min(1.2,max(0,(abs(x)/x0-.80)/.20))**2*(top>.1)) for x in np.linspace(-x0-.25,x0+.25,15)]; rail([X(np.array(p)) for p in rd],.13,STONE2,6,.8)
    for sx in(1,-1):
        for sy in(1,-1): rail([X(np.array([sx*(W*top+(W-W*top)*v),sy*D*v,H(v,1)+.07+.22*max(0,(v-.85)/.15)**2])) for v in np.linspace(0,1.04,11)],.085,STONE2,6,.8)
        add(lathe([(0,.10),(.12,.16),(.30,.10),(.46,.05),(.60,.012)],8),GOLD,tuple(X(np.array([sx*(x0+.10)*(top>.1),0,z+h+(.42 if top>.1 else .08)]))),q=.8)
    # the round ends of the tiles along the front edge, and the rafters under it
    return H
def place(ox,oy,yaw,oz=0):
    c_,s_=math.cos(yaw),math.sin(yaw); return lambda p:(ox+p[0]*c_-p[1]*s_,oy+p[0]*s_+p[1]*c_,oz+p[2])
def put(o,X,yaw): 
    v=o.location.copy(); o.location=X(v); o.rotation_euler[2]+=yaw; return o
def lantern(p,sz=1.,drop=.35,mv=1.):
    x,y,z=p; m=(.05*mv,R.uniform(0,6.28),0); n0=len(OB); add(lathe([(0,.10),(.03,.17),(.10,.225),(.20,.245),(.30,.225),(.37,.17),(.40,.10)],12,'lamp'),LAMP,(x,y,z-drop-.40*sz),scale=(sz,)*3,smooth_=True,q=.9,mv=m); 
    for dz in(-.045,.395): add(lathe([(0,.105),(.05,.105)],10),GOLD,(x,y,z-drop-.40*sz+dz*sz),scale=(sz,)*3,q=.7,mv=m)
    add(lathe([(0,.008),(drop+.02,.008)],4),BLACK,(x,y,z-drop),q=.2,mv=m); add(lathe([(-.34,.028),(-.05,.020),(0,.012)],5),RED,(x,y,z-drop-.43*sz),scale=(sz,)*3,q=.5,mv=m); LIGHTS.append((x,y,z-drop-.2*sz,sz))
LIGHTS=[]
def hall(L,X,yaw,dep,ph,floor,n,rh,over,walls=True,lamps=1.,lift=.6,rail_=False):
    """Pillars, beams, lattice walls and a roof. The front looks along -y before it is turned into place."""
    B=lambda *a,**k: put(box(*a,**k),X,yaw)
    B(-L-.9,L+.9,-1.1,dep+.9,0,floor,STONE,q=.9); B(-L-1.0,L+1.0,-1.2,dep+1.,floor-.10,floor+.014,STONE2,q=.9)
    xs=np.linspace(-L,L,n+1)
    for i,x in enumerate(xs):
        for yy in((0,dep) if not walls else (0,)):
            put(add(lathe([(floor,.30),(floor+.10,.32),(floor+.20,.24)],12),STONE,(x,yy,0),q=.9),X,yaw); put(add(lathe([(floor+.2,.185),(floor+ph*.5,.18),(floor+ph,.165)],12),RED,(x,yy,0),smooth_=True,q=1.),X,yaw); put(add(lathe([(floor+ph-.42,.20),(floor+ph-.36,.20)],12),GOLD,(x,yy,0),q=.6),X,yaw)
        for k in range(3): w=.17+.15*k; B(x-w,x+w,-.10-.20*k,.10,floor+ph+.34+.15*k,floor+ph+.46+.15*k,[RED,BLUE,RED][k],q=.6); B(x-.07,x+.07,-.16-.22*k,.10,floor+ph+.44+.15*k,floor+ph+.50+.15*k,GOLD,q=.4)
    zt=floor+ph; B(-L-.35,L+.35,-.12,.12,zt-.02,zt+.32,BLUE,q=1.); B(-L-.36,L+.36,-.135,-.12,zt+.02,zt+.055,GOLD,q=.7); B(-L-.36,L+.36,-.135,-.12,zt+.25,zt+.285,GOLD,q=.7)
    for i in range(n):
        x=(xs[i]+xs[i+1])/2; w=(xs[1]-xs[0])/2; B(x-w*.34,x+w*.34,-.150,-.12,zt+.06,zt+.24,RED,q=.8); B(x-w+.17,x+w-.17,-.05,.05,zt-.24,zt-.03,DARKW,q=.8)
        if walls:
            d=1.5; B(x-w,x+w,d,d+.12,floor,floor+.62,RED,q=.9); B(x-w,x+w,d-.03,d+.1,floor+.62,floor+.70,GOLD,q=.5)
            for k in range(3): x0=x-w+(k+.0)*2*w/3; B(x0+.05,x0+2*w/3-.05,d+.01,d+.06,floor+.72,zt-.42,PAPER,q=1.15); B(x0-.045,x0+.045,d-.05,d+.08,floor+.6,zt-.40,RED,q=.6)
            B(x-w,x+w,d-.04,d+.1,zt-.42,zt+.35,DARKW,q=.6)
        elif rail_: B(x-w+.18,x+w-.18,dep-.05,dep+.05,floor+.80,floor+.90,RED,q=.7); [B(x-w+.18+k*(2*w-.36)/6-.03,x-w+.18+k*(2*w-.36)/6+.03,dep-.03,dep+.03,floor,floor+.80,RED,q=.6) for k in range(7)]; B(x-w+.18,x+w-.18,dep-.03,dep+.03,floor+.36,floor+.43,RED,q=.6)
        if lamps: lantern(X((x,-.55,zt+.28)),lamps,.30)
    zr=zt+.62; roof(L+over*.95,dep/2+over,zr,rh,lift,X=lambda p: X((p[0],p[1]+dep/2,p[2])))
    for k in range(int((2*L+2*over)/.42)): x=-L-over*.9+k*.42; B(x-.045,x+.045,-over+.28,.2,zr-.02+.34*0,zr+.09,WOOD,q=.35)
def pupil_meshes():
    """Pupils of the school standing in plain robes, light enough to show many."""
    V,VT,G=base(); W=weights(len(V)); fb=G['body'][0]; ft=G['helper-tights'][0]; fk=G['helper-skirt'][0]; fh=G['helper-hair'][0]; recs=[('male',{'caucasian':1},.1),('female',{'caucasian':.6,'asian':.4},0),('male',{'african':.5,'caucasian':.5},.1),('male',{'asian':.8,'caucasian':.2},.3)]; out=[]
    for k,(sx,rc,old) in enumerate(recs):
        v=shape(macro(sx,rc,{'average':1},{'average':1},.1,.8,old=old)); H=bone_heads(v)
        for pose in range(2):
            P=v.copy()
            def rot(P,b,ax,deg,chain): a=np.radians(deg); K=axis_rot(np.array(ax,float),a); wt=W[:,[BONES.index(c) for c in chain]].sum(1)[:,None]; return P+wt*((P-H[b])@K.T+H[b]-P)
            for sd,sg in(('L',1),('R',-1)):
                fo=['foreA'+sd,'foreB'+sd,'hand'+sd]; ar=['armA'+sd,'armB'+sd]+fo
                if pose==0: P=rot(P,'foreA'+sd,(0,1,0),sg*-118,fo); P=rot(P,'armA'+sd,(0,0,1),sg*-32,ar)        # fists together in front
                else: P=rot(P,'foreA'+sd,(0,1,0),sg*70,fo); P=rot(P,'armA'+sd,(0,0,1),sg*-34,ar)                  # hands behind the back
            fh_=fh if sx=='female' else fh[v[fh][:,:,1].mean(1)>H['head'][1]+.55]; P[:,1]-=P[np.unique(fb)][:,1].min(); Z_=np.c_[P[:,0],-P[:,2],P[:,1]]*.1; ft2=ft[P[ft][:,:,1].mean(1)>H['hips'][1]-P[:,1].min()-.6]; ft2=ft[Z_[ft][:,:,2].mean(1)>.90]; fk2=fk[Z_[fk][:,:,2].mean(1)>.16]; fb2=fb[(Z_[fb][:,:,2].mean(1)<.12)|(W[fb][:,:,[BONES.index(q) for q in('head','neck','handL','handR')]].sum(-1).mean(1)>.5)]; parts=[fb2,ft2,fk2,fh_]; used=np.unique(np.concatenate([q.ravel() for q in parts])); re=np.zeros(len(P),int); re[used]=np.arange(len(used)); me=bpy.data.meshes.new(f'pupil{k}{pose}'); me.from_pydata(Z_[used].tolist(),[],re[np.concatenate(parts)].tolist()); me.polygons.foreach_set('material_index',np.concatenate([np.full(len(q),i) for i,q in enumerate(parts)]).astype('i4'))
            o=bpy.data.objects.new('t',me); C.objects.link(o); dm=o.modifiers.new('d','DECIMATE'); dm.ratio=.055
            [me.materials.append(q) for q in(SKN[0],ROBE['w'][0],ROBE['w'][1],HAIR[0])]
            ev=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); out.append((k,ev))
    return out
def pupil(P,loc,yaw):
    k,me=R.choice(P); me=me.copy(); col=R.choice(['w','w','r','n']); [me.materials.__setitem__(i,q) for i,q in enumerate((SKN[k],ROBE[col][0],ROBE[col][1],HAIR[R.randrange(3)]))]; me.uv_layers.new(name='tile'); g=R.uniform(.95,1.05); m=(.010,R.uniform(0,6.28),.05); add(me,None,loc,(0,0,yaw),(g,g,g),True,1.1,m); add(lathe([(0,1.),(.09,1.02)],12),R.choice(BELT),(loc[0],loc[1],loc[2]+.98*g),(0,0,yaw),(.185*g,.145*g,g),False,.7,m)
SKN=[rough_(f'skn{i}',tuple(v*.85 for v in c),c,3.,.55,k=0) for i,c in enumerate([(.62,.38,.27),(.62,.40,.28),(.24,.115,.065),(.58,.35,.22)])]; HAIR=[flatm for flatm in[rough_('ha',(.012,.009,.008),(.03,.02,.016),8.),rough_('hb',(.07,.035,.018),(.13,.07,.035),8.),rough_('hc',(.02,.014,.012),(.05,.032,.022),8.)]]
ROBE=dict(w=(rough_('rw',(.50,.47,.42),(.70,.67,.60),2.,.9,(2,2,.4)),rough_('rw2',(.42,.40,.36),(.62,.59,.53),2.,.9,(3,3,.2))),r=(rough_('rr',(.27,.030,.022),(.40,.060,.036),2.,.9,(2,2,.4)),rough_('rr2',(.05,.045,.05),(.09,.08,.085),2.,.9,(3,3,.2))),n=(rough_('rn',(.055,.085,.13),(.09,.14,.20),2.,.9,(2,2,.4)),rough_('rn2',(.42,.40,.36),(.60,.57,.51),2.,.9,(3,3,.2)))); BELT=[BLACK,RED,GOLD,BLUE]
def pine(x,y,z,h,lean=(.3,-.3),seed=1,pads=9,sc=1.,near=True):
    """A mountain pine: a bent trunk and flat clouds of needles."""
    r=random.Random(seed); t=np.linspace(0,1,12); bend=np.stack([x+lean[0]*h*t**1.4+.10*h*np.sin(t*5+seed),y+lean[1]*h*t**1.4+.06*h*np.cos(t*4),z+h*t],1); rail(bend,1,BARK,7,.7,taper=.17*sc*(1-.78*t))
    for k in range(pads):
        u=.36+.64*k/(pads-1); i=int(u*11); c=bend[i]; a=k*2.4+seed; d=(1.15-.70*u)*sc; e=c+np.array([math.cos(a)*d,math.sin(a)*d,.10]); rail(np.array([c+(e-c)*q+[0,0,.12*math.sin(q*pi)] for q in np.linspace(0,1,5)]),1,BARK,5,.4,taper=np.linspace(.055,.02,5)*sc)
        for j in range(3 if near else 1):
         a2=a+j*2.1+.4; eo=e+(np.array([math.cos(a2)*.46,math.sin(a2)*.46,.10*(j-1)])*sc*(1.2-.5*u) if near else 0)
         bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; me=o.data; me.name='pad'; n=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',n); n=n.reshape(-1,3); f=fbm(n*1.0+seed*3+k+j*5,2.6,4,.6); f2=np.abs(fbm(n+9.1*k+j,6.,3,.7)); w=(1.32-.55*u)*sc*(.66 if near else 1); n=n*(1+.75*f+.75*f2)[:,None]*np.array([w,w,.40*w]); n[:,2]=np.maximum(n[:,2],-.08*w+.05*f); me.vertices.foreach_set('co',n.ravel()); C.objects.unlink(o); me.uv_layers.new(name='tile') if 'tile' not in me.uv_layers else None; add(me,LEAF,tuple(eo+np.array([0,0,.08])),(0,0,a2),smooth_=True,q=.8,mv=(.022,k*.7+seed,0))
def build():
    # left: the great hall, its front turned a little towards the yard
    yl=math.radians(-90+7); XL=place(-8.7,3.2,yl+pi); global hallX; hall(8.4,XL,yl+pi,4.6,3.9,.75,6,2.5,1.7,True,1.15,.75)
    for k in range(4): put(box(-2.1,2.1,-1.2-.32*(4-k),-1.2-.32*(3-k),0,.75*(k+1)/5,STONE,q=1.),XL,yl+pi)
    roof(5.2,2.9,8.35,2.1,.7,X=lambda p: XL((p[0],p[1]+2.3,p[2]))); put(box(-4.3,4.3,.8,3.9,7.0,8.5,RED,q=.6),XL,yl+pi); [put(box(x-.55,x+.55,.72,.80,7.35,8.15,PAPER,q=.8),XL,yl+pi) for x in(-3.2,-1.6,0,1.6,3.2)]
    # right: an open gallery with its pupils
    yr=math.radians(90-7); XR=place(8.7,3.6,yr+pi); hall(8.2,XR,yr+pi,3.0,3.2,.55,6,1.6,1.35,False,1.,.6,True)
    # the rail at the edge of the drop
    n=15; xs=np.linspace(-8.2,8.2,n)
    for i,x in enumerate(xs):
        if abs(x)<1.0: continue
        box(x-.13,x+.13,10.85,11.11,0,1.12,STONE,q=1.); add(lathe([(1.12,.10),(1.16,.15),(1.25,.17),(1.34,.13),(1.42,.03)],10),STONE,(x,10.98,0),smooth_=True,q=1.)
        if i<n-1 and abs(xs[i+1])>=1.0 and abs((x+xs[i+1])/2)>1.0:
            x1=xs[i+1]; box(x+.13,x1-.13,10.92,11.04,.78,.92,STONE,q=1.); box(x+.13,x1-.13,10.94,11.02,.10,.62,STONE2,q=1.); [box(x+(x1-x)*f-.05,x+(x1-x)*f+.05,10.94,11.02,.62,.78,STONE,q=.7) for f in(.3,.5,.7)]
    box(-9.5,9.5,10.7,11.35,-.02,.10,STONE2,q=.9)
    # two stone bowls of fire on stands
    for sg in(-1,1):
        x,y=sg*4.9,9.6; add(lathe([(0,.62),(.10,.62),(.12,.50),(.24,.46),(.30,.30),(.95,.24),(1.02,.34),(1.10,.34)],8),STONE,(x,y,0),(0,0,pi/8),q=1.1); add(lathe([(1.10,.22),(1.18,.42),(1.34,.62),(1.50,.70),(1.56,.72),(1.56,.64),(1.42,.52)],18),BRONZE,(x,y,0),smooth_=True,q=1.1); FIRES.append((x,y,1.62))
    # the great drum on its stand, by the gallery
    dx,dy=6.55,8.2; o=add(lathe([(-.62,.80),(-.60,.86),(-.40,.99),(0,1.06),(.40,.99),(.60,.86),(.62,.80)],24),RED,(dx,dy,1.62),(0,pi/2,math.radians(222)),smooth_=True,q=1.2); 
    for z in(-.635,.635): v=Matrix.Rotation(math.radians(222),3,'Z')@Matrix.Rotation(pi/2,3,'Y')@Vector((0,0,z)); add(lathe([(-.02,.80),(.02,.80)],24),SKIN,(dx+v.x,dy+v.y,1.62+v.z),(0,pi/2,math.radians(222)),q=1.2); add(lathe([(-.028,.36),(.028,.36)],20),BLACK,(dx+v.x*1.006,dy+v.y*1.006,1.62+v.z),(0,pi/2,math.radians(222)),q=1.)
    for z in(-.52,.52): add(lathe([(-.05,.93),(.0,.955),(.05,.93)],24),GOLD,tuple(Vector((dx,dy,1.62))+Matrix.Rotation(math.radians(222),3,'Z')@Matrix.Rotation(pi/2,3,'Y')@Vector((0,0,z))),(0,pi/2,math.radians(222)),q=.8)
    XD=place(dx,dy,math.radians(222-90)); [put(box(a-.07,a+.07,b-.07,b+.07,0,1.15,DARKW,q=.8),XD,math.radians(132)) for a in(-.78,.78) for b in(-.36,.36)]; [put(box(-.95,.95,b-.08,b+.08,.42,.58,DARKW,q=.8),XD,math.radians(132)) for b in(-.36,.36)]; put(box(-.6,.6,-.3,.3,.56,.70,DARKW,q=.8),XD,math.radians(132))
    # a rack of staffs and wooden swords, by the hall steps
    XK=place(-6.3,8.6,math.radians(38)); B=lambda *a,**k: put(box(*a,**k),XK,math.radians(38)); [B(a-.05,a+.05,-.25,.25,0,.09,DARKW,q=.8) for a in(-.85,.85)]; [B(a-.045,a+.045,-.045,.045,0,1.45,DARKW,q=.9) for a in(-.85,.85)]; [B(-.95,.95,-.07,.07,z,z+.07,RED,q=.9) for z in(.48,1.28)]
    for k in range(7): a=-.66+k*.22; put(add(lathe([(0,.020),(1.9 if k%2 else 1.45,.018)],6),[WOOD,RED,STRAW][k%3],(a,-.10,.06),(.055,0,0),q=.8),XK,math.radians(38))
    # wooden training posts
    for x,y in((-6.9,-2.6),(7.2,-1.8)): add(lathe([(0,.13),(1.62,.125),(1.66,.10)],12),WOOD,(x,y,0),smooth_=True); [add(lathe([(-.42,.030),(.42,.022)],6),DARKW,(x,y,z),(pi/2,0,a),q=.8) for z,a in((1.28,.5),(1.12,-.5),(.80,0.1))]; add(lathe([(.30,.145),(.62,.145)],12),STRAW,(x,y,0),q=.9)
    # rock beyond the rail, the bell house on it, pines
    for x,y,z,a,b,c_,sd in((9.0,16.5,-4.2,5.2,3.6,4.6,1),(-10.5,17.5,-4.6,5.0,3.6,4.4,2),(3.6,19.5,-7.4,3.6,2.6,4.6,5)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; me=o.data; n=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',n); n=n.reshape(-1,3); f=fbm(n*[1,1,.45]+sd*5,1.5,6,.62); n=n*(1+.42*f+.20*np.abs(fbm(n+sd,4.,4,.6)))[:,None]*np.array([a,b,c_]); n[:,2]=np.minimum(n[:,2],c_*.80+.12*n[:,2]); me.vertices.foreach_set('co',n.ravel()); C.objects.unlink(o); me.uv_layers.new(name='tile') if 'tile' not in me.uv_layers else None; dm=add(me,ROCK,(x,y,z),smooth_=False,q=.55)
    XB=place(8.4,16.2,math.radians(20),-.35); 
    for a in range(6): t=a/6*2*pi; put(add(lathe([(0,.14),(2.9,.13)],10),RED,(1.55*math.cos(t),1.55*math.sin(t),0),smooth_=True,q=.7),XB,0)
    roof(2.9,2.9,3.0,1.9,.6,.04,X=XB,nu=10); add(lathe([(0,.62),(.05,.64),(.12,.60),(.60,.50),(.95,.42),(1.12,.20),(1.20,.10)],18),BRONZE,XB((0,0,1.25)),smooth_=True,q=.8); lantern(XB((0,-1.9,2.9)),.9,.2); add(lathe([(0,2.4),(.22,2.4)],6),STONE,XB((0,0,-.22)),q=.6)
    pine(5.4,14.6,-1.0,4.9,(-.42,-.10),3,9,1.15); pine(-6.2,14.8,-1.2,6.2,(.34,-.12),7,10,1.25); pine(-13.2,14.0,0,7.5,(.18,-.10),5,8,1.4,False); pine(13.6,11.0,0,7.2,(-.20,-.1),9,8,1.4,False)
    # behind the camera: a wall and a gate, only seen when the camera turns round
    for x0,x1 in((-13,-2.6),(2.6,13)): box(x0,x1,-10.3,-9.8,0,2.5,PLASTER,q=.5); box(x0,x1,-10.35,-9.75,0,.5,STONE2,q=.4); roof((x1-x0)/2,.55,2.5,.42,.1,.96,X=place((x0+x1)/2,-10.05,0),nu=8,nv=3)
    [add(lathe([(0,.27),(4.3,.25)],10),RED,(x,-10.05,0),smooth_=True,q=.6) for x in(-2.4,2.4)]; box(-2.9,2.9,-10.3,-9.8,3.5,4.0,BLUE,q=.6); box(-1.0,1.0,-9.8,-9.72,3.35,4.05,GOLD,q=.6); roof(3.7,1.3,4.35,1.1,.5,X=place(0,-10.05,0),nu=12,nv=4); box(-2.2,2.2,-10.2,-10.0,0,3.5,DARKW,q=.4); [lantern((x,-9.4,3.9),1.1,.2) for x in(-1.9,1.9)]
    # pupils: along the gallery, on the hall steps
    P=pupil_meshes(); r=R
    for k in range(13):
        if k in(4,): continue
        x=-7.2+k*1.18+r.uniform(-.12,.12); p=XR((x,.55+.55*(k%2)+r.uniform(-.1,.1),.55)); pupil(P,p,yr+pi+r.uniform(-.25,.25))
    for x,yy,z in((-7.3,-.55,.75),(-6.1,-.35,.75),(-4.9,-.55,.75),(-3.4,-.45,.75),(3.2,-.5,.75),(4.4,-.35,.75),(5.6,-.55,.75),(6.8,-.4,.75)): pupil(P,XL((x,yy,z)),yl+pi+r.uniform(-.25,.25))
FIRES=[]
def lights():
    def sun(d,e,c,ang): l=bpy.data.lights.new('sun','SUN'); l.energy=e; l.color=c; l.angle=ang; o=bpy.data.objects.new('sun',l); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); C.objects.link(o)
    def pt(p,e,c,r_): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r_; o=bpy.data.objects.new('p',l); o.location=p; C.objects.link(o)
    sun((.26,.90,.36),1.5,(.58,.78,1),.03); sun((-.52,-.62,.80),.85,(1,.86,.72),.25); sun((-.62,.72,.10),1.1,(1,.46,.30),.06)
    for x,y,z,sz in LIGHTS: pt((x,y,z-.45),26*sz,(1,.50,.18),.2)
    for x,y,z in FIRES: pt((x,y,z+.6),260,(1,.42,.12),.3)
    w=s.world; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; L=np.load(TMP+'sky_lin.npy'); h,wd=L.shape[:2]; H=512; full=np.zeros((H,1024,3),'f4'); el=90-(np.arange(H)+.5)/H*180; i=np.clip((52-el)/66*h,0,h-1).astype(int); full[:]=L[i]; full[el>52]=L[:4].mean((0,1)); full[el<-14]=L[-4:].mean((0,1))*.35; im=bpy.data.images.new('sky',1024,H,float_buffer=True); a=np.concatenate([full,np.ones((H,1024,1),'f4')],-1)[::-1]; a=np.roll(a,-256,1)[:, :]; im.pixels.foreach_set(a.ravel()); im.update(); im.pack(); en=nt.nodes.new('ShaderNodeTexEnvironment'); en.image=im; nt.links.new(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.85
def ground():
    me=geo([(-10,-8,0),(10,-8,0),(10,11.2,0),(-10,11.2,0)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); m,n,l,p=nodes('gr'); p.inputs['Base Color'].default_value=(.17,.175,.18,1); p.inputs['Roughness'].default_value=.7; o=add(me,m); o.name='ground'; OB.pop(); return o
def bigsun(o): pass
def join():
    dep=bpy.context.evaluated_depsgraph_get(); ME=[]
    for o,q,mv in OB:
        me=o.data if o.data.users==1 else o.data.copy(); me.transform(o.matrix_basis); o.data=me; o.matrix_basis=Matrix.Identity(4)
        for nm,val in(('mvA',mv[0]),('mvP',mv[1]),('mvB',mv[2])): a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',np.full(len(me.vertices),val,'f4'))
        a=me.attributes.new('sharp_','FLOAT','FACE'); a.data.foreach_set('value',np.full(len(me.polygons),q,'f4'))
    cnt={}
    for o,_,_ in OB: k=o.data.name.split('.')[0]; cnt[k]=cnt.get(k,0)+sum(len(p.vertices)-2 for p in o.data.polygons)
    print(sorted(cnt.items(),key=lambda q:-q[1])[:12]); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o,_,_ in OB]; bpy.context.view_layer.objects.active=OB[0][0]; bpy.ops.object.join(); return bpy.context.object
if what=='build':
    import time; T0=time.time(); S=int(sys.argv[2]) if len(sys.argv)>2 else 2048; SP=int(sys.argv[3]) if len(sys.argv)>3 else 64; build(); lights(); o=join(); me=o.data; print('objects joined',len(me.vertices),len(me.polygons),round(time.time()-T0,1))
    # take away what no camera inside the yard can see
    n=len(me.polygons); cen=np.empty(n*3,'f4'); me.polygons.foreach_get('center',cen); cen=cen.reshape(-1,3); nor=np.empty(n*3,'f4'); me.polygons.foreach_get('normal',nor); nor=nor.reshape(-1,3); bvh=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()); see=np.zeros(n,bool); rg=np.random.default_rng(1); eyes=[(x,y,z) for x in(-5,-2.5,0,2.5,5) for y in(-7,-4,-1,2,5) for z in(.3,1.4,3.2)]; V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); far=[]
    for i,p in enumerate(me.polygons):
        pts=[cen[i]]+[cen[i]*.25+V[k]*.75 for k in p.vertices[:4]]
        for e in rg.permutation(len(eyes))[:40]:
            E=np.array(eyes[e]); d=E-cen[i]
            if d@nor[i]<=1e-3: continue
            q=pts[int(rg.integers(len(pts)))]+nor[i]*.012; d=E-q; L=float(np.linalg.norm(d))
            if bvh.ray_cast(Vector(q),Vector(d/L),L)[0] is None: see[i]=True; break
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if not see[f.index]],context='FACES'); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); print('kept triangles',len(me.polygons),'verts',len(me.vertices),round(time.time()-T0,1))
    # lay it all out on one picture, near things sharper than far ones
    uv=me.uv_layers.new(name='bake'); me.uv_layers.active=uv; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0,area_weight=.2,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); uv=me.uv_layers['bake']
    n=len(me.polygons); U=np.empty(n*6,'f4'); uv.data.foreach_get('uv',U); U=np.nan_to_num(U.reshape(-1,3,2).astype('f8')); I=np.empty(n*3,'i4'); me.loops.foreach_get('vertex_index',I); I=I.reshape(-1,3); V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); shp=np.empty(n,'f4'); me.attributes['sharp_'].data.foreach_get('value',shp)
    key=np.round(np.c_[np.repeat(np.arange(n),3)*0+I.ravel(),(U.reshape(-1,2)*1e5)],0).astype('i8'); _,vid=np.unique(key,axis=0,return_inverse=True); vid=vid.reshape(-1,3); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; M=vid.max()+1; e=np.concatenate([vid[:,[0,1]],vid[:,[1,2]]]); nc,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(M,M)),directed=False); isl=lab[vid[:,0]]
    A3=.5*np.linalg.norm(np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]),axis=1); d1=U[:,1]-U[:,0]; d2=U[:,2]-U[:,0]; A2=.5*np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]); a3=np.bincount(isl,A3,nc); a2=np.bincount(isl,A2,nc); C3=np.stack([np.bincount(isl,A3*V[I][:,:,k].mean(1),nc) for k in range(3)],1)/np.maximum(a3,1e-9)[:,None]; sh=np.bincount(isl,A3*shp,nc)/np.maximum(a3,1e-9); dist=np.linalg.norm(C3-np.array([0,-6.2,1.35]),axis=1); w=sh*np.clip(12/np.maximum(dist,7),.35,1.35)*np.where(C3[:,1]<-7,.5,1)*np.where(np.abs(C3[:,0])>13.5,.6,1)*np.where(C3[:,2]>7.5,.7,1); k=np.sqrt(a3/np.maximum(a2,1e-12))*w; cu=np.stack([np.bincount(isl,U.mean(1)[:,j],nc)/np.maximum(np.bincount(isl,None,nc),1) for j in(0,1)],1); U=(U-cu[isl][:,None])*k[isl][:,None,None]*.02; print('islands',nc,'metres of picture',round(float((a3*w*w).sum()),1))
    uv.data.foreach_set('uv',U.astype('f4').ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=1.6/S,shape_method='CONCAVE' if nc<4000 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT'); print('packed',round(time.time()-T0,1))
    ground(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; img=bpy.data.images.new('bake',S,S,float_buffer=True)
    for m in me.materials: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=img; u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='bake'; m.node_tree.links.new(u.outputs[0],t.inputs[0]); [setattr(q,'select',False) for q in m.node_tree.nodes]; t.select=True; m.node_tree.nodes.active=t
    uv=me.uv_layers['bake']; me.uv_layers.active=uv; uv.active_render=True; bpy.ops.wm.save_as_mainfile(filepath=TMP+'court.blend',check_existing=False)
    U=np.empty(len(me.polygons)*6,'f4'); uv.data.foreach_get('uv',U); mv=np.stack([(lambda a:(me.attributes[k].data.foreach_get('value',a),a)[1])(np.empty(len(me.vertices),'f4')) for k in('mvA','mvP','mvB')],1); vn=np.empty(len(me.vertices)*3,'f4'); np.savez(TMP+'court.npz',V=V,I=I,U=U.reshape(-1,3,2),mv=mv,lamps=np.array(LIGHTS)); print('saved',round(time.time()-T0,1))
if what=='bake':     # court.py bake samples seed
    bpy.ops.wm.open_mainfile(filepath=TMP+'court.blend'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(sys.argv[2]); s.cycles.seed=int(sys.argv[3]); s.cycles.max_bounces=4; s.cycles.use_denoising=False; s.render.bake.margin=4; s.render.bake.use_clear=True; bpy.ops.object.bake(type='COMBINED'); img=bpy.data.images['bake']; a=np.empty(img.size[0]*img.size[1]*4,'f4'); img.pixels.foreach_get(a); np.save(TMP+f'bake{sys.argv[3]}.npy',a.reshape(img.size[1],img.size[0],4)[::-1].astype('f2')); print('baked')
if what=='ground':   # the light lying on the stones: court.py ground samples
    bpy.ops.wm.open_mainfile(filepath=TMP+'court.blend'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(sys.argv[2]); s.cycles.use_denoising=False; s.cycles.max_bounces=4; o=bpy.data.objects['ground']; img=bpy.data.images.new('gl',512,512,float_buffer=True); nt=o.data.materials[0].node_tree; q=nt.nodes.new('ShaderNodeTexImage'); q.image=img; nt.nodes.active=q; q.select=True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); a=np.empty(512*512*4,'f4'); img.pixels.foreach_get(a); np.save(TMP+'ground.npy',a.reshape(512,512,4)[::-1,:,:3]); print('ground lit',a.reshape(-1,4)[:,:3].mean(0))
if what=='env':      # six small pictures of the surroundings, for shine
    bpy.ops.wm.open_mainfile(filepath=TMP+'court.blend'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.view_settings.view_transform='Standard'; s.view_settings.exposure=-.35; s.render.resolution_x=s.render.resolution_y=128; c=bpy.data.cameras.new('c'); q=bpy.data.objects.new('c',c); s.collection.objects.link(q); s.camera=q; c.angle=pi/2
    for i,(f,u) in enumerate([((-1,0,0),(0,0,1)),((1,0,0),(0,0,1)),((0,0,1),(0,1,0)),((0,0,-1),(0,-1,0)),((0,-1,0),(0,0,1)),((0,1,0),(0,0,1))]): f,u=Vector(f),Vector(u); r=f.cross(u); q.matrix_world=Matrix.Translation((0,0,1.2))@Matrix((r,u,-f)).transposed().to_4x4(); s.render.filepath=TMP+f'cenv{i}.png'; bpy.ops.render.render(write_still=True)
    print('env')
if what=='look':     # a quick picture from the fight camera
    bpy.ops.wm.open_mainfile(filepath=TMP+'court.blend'); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(sys.argv[2]); s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.view_settings.view_transform='Standard'; c=bpy.data.cameras.new('c'); q=bpy.data.objects.new('c',c); s.collection.objects.link(q); s.camera=q; c.sensor_fit='HORIZONTAL'; c.angle=math.radians(float(sys.argv[5]) if len(sys.argv)>5 else 75); q.location=eval(sys.argv[3]); q.rotation_euler=(Vector(eval(sys.argv[4]))-q.location).to_track_quat('-Z','Y').to_euler(); s.render.resolution_x,s.render.resolution_y=1280,640; s.render.filepath=TMP+'look.png'; bpy.ops.render.render(write_still=True); print('looked')
