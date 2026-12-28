# Paints skin, face, hair stubble, scars, ink and the clothes that sit tight on the body, straight onto the body's own layout.
import sys,cv2; from parts import *; from bakelib import *; from cast import CAST; from marks import marks
from scipy.interpolate import CubicSpline
S=2048
def strokes(im,pts,ang,L,w,val=1.,rng=None,bend=.25):
    for (x,y),a,l in zip(pts,ang,L):
        p=[(x,y)]
        for k in range(3): a+=bend*rng.uniform(-.5,.9); p.append((p[-1][0]+math.cos(a)*l/3,p[-1][1]+math.sin(a)*l/3))
        cv2.polylines(im,[np.round(np.array(p)*16).astype(np.int32)],False,float(val),w,cv2.LINE_AA,4)
def paint(name):
    K_=CAST[name]; z=np.load(f'/tmp/{name}_hi.npz',allow_pickle=True); cl=np.load(f'/tmp/{name}_cl.npz'); b=Body(name); big=K_['big']; rng=np.random.default_rng(5); M=marks(b)
    T=z['T'];UV=z['UV'].astype('f8'); P0=z['P'].astype('f8'); C=z['C']; A,m=rast(UV,np.concatenate([P0[T],z['N'][T],C[T]],2),S); P=A[...,:3]; N=A[...,3:6]; lip,hand,foot,head,neck=[A[...,6+i] for i in range(5)]
    e=joints(b.raw)['eye.L'][0]; fx=P[...,0]*100; fy=(P[...,1]-(e[1]-.02))*100; fz=(P[...,2]-(e[2]-.09))*100; ax=np.abs(fx); H=b.H; fr=np.clip(N[...,2],0,1)
    base,red,dark,lite=[srgb(c) for c in K_['skin']]; n1,n2,n3=fbm(P,14,4),fbm(P,70,4),fbm(P,420,3); c=np.broadcast_to(base,(S,S,3)).copy(); c*=1+.09*n1[...,None]+.07*n2[...,None]
    G=lambda x,y,sx,sy=None: np.exp(-((ax-x)/sx)**2-((fy-y)/(sy or sx))**2)*(fz>2); G1=lambda x,y,sx,sy=None: np.exp(-((fx-x)/sx)**2-((fy-y)/(sy or sx))**2)*(fz>2)
    (ez0,ez1),(ey0,ey1)=M['ear']['z'],M['ear']['y']; q0,q1,r0,r1=ez0-.1,ez0+.6*(ez1-ez0),ey0,ey1-1.; ear=smooth(.35,-.05,np.maximum(np.abs(fz-(q0+q1)/2)-(q1-q0)/2,np.abs(fy-(r0+r1)/2)-(r1-r0)/2))*(head>.4)*(ax>M['ear']['x']-.4)
    kn=hand*smooth(.0,.6,N[...,1]*.5+.5); el=np.where((P[...,0]>0)[...,None],H['foreAL'],H['foreAR']); elbow=np.exp(-(np.linalg.norm(P-el,axis=-1)/.05)**2)*smooth(.2,-.5,N[...,2])
    lx,ly=M['lip']; ex=M['eye'][0]; lo_,hi_=M['lid'][2],M['lid'][3]; eyey=(lo_+hi_)/2+.28
    r=.5*G(4.6,-.8,2.2,1.8)+.6*G(0,ly+3.6,1.7,1.5)+.45*ear+.25*G(0,ly-3.2,2,1.2)+.16*n1+.32*elbow+.3*hand*smooth(-.2,.6,n1+.3)+.16*G(3.2,1.2,2.2,1.0); c=mix(c,red,np.clip(r,0,.8)*.62)
    c=mix(c,dark,np.clip(.78*G(ex,eyey+.1,2.1,1.35)+.35*G(4.6,-3.6,1.6,2.4)+.25*G(0,ly-1.3,2.2,.5),0,1)*.55); c=mix(c,lite,np.clip(.5*G(0,6.5,3.6,2.2)+.35*G(0,-1,.7,2.2)+.35*G(4.8,.4,1.4,.8),0,1)*.32)
    # ---- lips
    lp=np.clip(smooth(.20,.44,lip)*(ax<lx*1.42)*(fz>3)*smooth(-2.7,-2.2,-np.abs(fy-ly)),0,1); lp=lp*K_['lipamt']; c=mix(c,srgb(K_['lip']),lp); c=mix(c,srgb((50,20,18)),smooth(.30,.08,np.abs(fy-ly))*(ax<lx*1.25)*(fz>2.6)*.7*(lp>.05))
    # ---- pictures drawn from the front, then laid onto the head
    K=60; fw=lambda x,y:((x+16)*K,(16-y)*K); sz=32*K; F=np.zeros((sz,sz),'f4'); blank=lambda:np.zeros((sz,sz),'f4')
    def lay(img,u=fx,v=fy): X,Y=fw(u,v); return map_coordinates(img,[np.clip(Y,0,sz-1),np.clip(X,0,sz-1)],order=1)
    def path(im,pts,w,val=1.,n=24):
        t=np.linspace(0,1,len(pts)); q=np.array(pts,float); k='natural' if len(pts)>2 else 'natural'; s=np.linspace(0,1,n); X=CubicSpline(t,q[:,0],bc_type=k)(s) if len(pts)>2 else np.interp(s,t,q[:,0]); Y=CubicSpline(t,q[:,1],bc_type=k)(s) if len(pts)>2 else np.interp(s,t,q[:,1]); cv2.polylines(im,[np.round(np.array([fw(a,b_) for a,b_ in zip(X,Y)])*8).astype(np.int32)],False,float(val),int(w),cv2.LINE_AA,3); return im
    bx=np.array([1.3,2.35,3.45,4.55,5.45])*(ex/3.2); by=hi_+np.array([.28,.78,1.18,1.08,.40])+(np.array([-.1,-.05,0,.05,.1]) if name!='kesh' else np.array([-.25,-.05,.15,.35,.4])); cs=CubicSpline(bx,by); thick=K_['brow']
    for sg in(1,-1):
        nb=int(520*thick); t=rng.uniform(0,1,nb); X=bx[0]+t*(bx[-1]-bx[0]); wd=.30*thick*np.sin(np.clip(.18+t*.82,0,1)*math.pi)**.55+.05; Yb=cs(X)+rng.uniform(-1,1,nb)*wd; an=np.interp(t,[0,.2,.55,1],[1.25,.75,.15,-.55])+rng.normal(0,.13,nb)-np.sign(Yb-cs(X))*.22; L=rng.uniform(.45,.85,nb)*K; keep=np.ones(nb,bool)
        if name=='korr_old' and sg<0: keep=(X<3.1)|(X>3.75)     # a scar cuts one brow
        pts=[fw(sg*x,y) for x,y in zip(X[keep],Yb[keep])]; a=[-q if sg>0 else math.pi+q for q in an[keep]]; strokes(F,pts,a,L[keep],2,1.,rng,.12)
    brow=lay(F)*smooth(.15,.45,fr)*(fz>2); hairc=srgb(K_['hair']); browc=hairc 
    hl=np.interp(ax,[0,3,5.5,7,9],[9.5,9.2,8.0,5.0,2.8]); side=np.interp(fz,[-20,-10,-7,-1,1.5,3.2,5,7,12],[-5.5,-5.0,-3.0,-1.0,1.5,2.5,5.5,8.5,9.5]); scalp=smooth(-.7,.7,fy-(side+(hl-side)*smooth(3.6,6.2,fz))+.5*n2)*(head>.4)*(1-ear)
    grain=noise((P*np.array([900,300,900])).reshape(-1,3)).reshape(S,S)*.5+.5; grain2=noise((P*np.array([1700,700,1700])).reshape(-1,3)).reshape(S,S)*.5+.5; st=np.clip(.55+.75*(grain-.45)+.5*(grain2-.5),0,1); hgt=np.zeros((S,S)); beard=np.zeros((S,S)); furry=np.zeros((S,S)); sc_=K_['scalp']
    if sc_=='bald': c=mix(c,mix(base*.80,hairc*1.6,.5*np.ones((S,S))),scalp*np.clip(st*.55,0,1)*.42)
    elif sc_=='rows':
        c=mix(c,hairc,scalp*np.clip(st+.25,0,1)*.95); ph=np.degrees(np.arctan2(fx,fy-3.2)); k=(ph/13.5+.5)%1; ridge=np.sqrt(np.clip(np.sin(k*math.pi),0,1)); al=fz*1.35+np.where(k>.5,.5,0); wea=.5+.5*np.cos(al*TAU); rows=scalp*smooth(2.4,3.6,fy+.25*(fz<-2)*4); c=mix(c,mix(base*.72,hairc*1.0,np.clip(ridge*1.35-.12,0,1)),rows*.96); c=c*(1-(.35*(wea*ridge*rows))[...,None]*.6); corn=rows*(ridge*(.65+.35*wea)); hgt+=.0042*corn; furry=scalp
    elif sc_=='long':     # swept straight back and tied
        ph=np.arctan2(fx,fy-1.5); s1=noise(np.stack([ph*46,fz*.10+0*fx,fx*0+2.],-1).reshape(-1,3)).reshape(S,S)*.5+.5; s2=noise(np.stack([ph*120,fz*.2,fx*0+9.],-1).reshape(-1,3)).reshape(S,S)*.5+.5; w_=np.clip(.35*s1+.65*s2,0,1); c=mix(c,mix(srgb(K_['long'][0]),srgb(K_['long'][1]),w_),scalp); hgt+=scalp*(.0016*s1+.0008*s2); furry=scalp
    elif sc_=='shaved':   # a band of hair over the crown, cut close at the sides
        band=scalp*smooth(5.0,4.2,ax+.25*n2); ph=ax; s1=noise(np.stack([fx*9,fz*.25,fx*0+4.],-1).reshape(-1,3)).reshape(S,S)*.5+.5; c=mix(c,mix(base*.55,hairc*1.25,.88*np.ones((S,S))),scalp*np.clip(st+.45,0,1)*np.interp(fy,[-6,-2,2],[.45,.75,.95])); c=mix(c,mix(hairc*.42,hairc*1.75,s1),band); hgt+=band*(.0055+.0018*s1); furry=scalp
    if K_['beard']:
        jaw=np.interp(fz,[-3,-1,1,4,8,11,14],[2.2,2.2,.6,ly+3.3,ly+1.9,ly+1.9,ly+1.9]); beard=smooth(.5,-.7,fy-jaw)*smooth(ly-7.8,ly-5.4,fy+np.interp(fz,[-3,2,8,14],[-2.5,-1.0,.6,1.2]))*smooth(-2.6,-1.2,fz)*(1-np.clip(lp*2,0,1))*(head+neck>.4); beard*=1-smooth(.75,.2,ax)*smooth(ly+.9,ly+1.7,fy); beard=np.clip(beard,0,1)*(1-ear)*K_['beard']; c=mix(c,base*.62,beard*.45); c=mix(c,hairc*1.3,beard*np.clip(st+.1,0,1)*.95); furry=np.maximum(furry,beard)
    c=mix(c,browc,np.clip(brow*1.15,0,1)*.94)
    lash=np.clip(smooth(.95,.62,((ax-ex)/1.72)**2+((fy-eyey-.05)/.92)**2),0,1)*(fz>1)*(head>.5); c=mix(c,srgb((40,22,18)),lash*(.55 if not K_['big'] else .45))
    rough=.50+.05*n2+.04*n3-.10*G(0,5,4,3)-.12*G(0,-1.5,1.4,2)-.16*lp+.22*np.maximum(scalp*(sc_!='bald'),beard)
    # ---- what each of them has been through
    def scar(paths,w,col,dep,blur=2.): 
        q=blank(); [path(q,p,w) for p in paths]; s=lay(gaussian_filter(q,blur))*smooth(.05,.35,fr)*(fz>1); return s
    def body_line(p0,p1,w,front=1,wob=.004,seed=0):     # a line across the body between two points, seen from the front (or the back)
        a,q=np.array(p0),np.array(p1); d=q-a; L=np.linalg.norm(d); d/=L; X=P[...,0]-a[0]; Y=P[...,1]-a[1]; t=X*d[0]+Y*d[1]; o=X*-d[1]+Y*d[0]+wob*np.sin(t*60+seed)+wob*.5*n2; return smooth(w,w*.35,np.abs(o))*smooth(-.004,.004,t)*smooth(L+.004,L-.004,t)*(N[...,2]*front>.15)
    if name=='korr' and 0:
        # an old furnace burn over the left of his head, neck and shoulder
        d=np.minimum(np.linalg.norm((P-np.array([.075,e[1]+.035,e[2]-.10]))/np.array([.075,.115,.10]),axis=-1),np.linalg.norm((P-np.array([H['armAL'][0]-.03,H['armAL'][1]+.03,H['armAL'][2]]))/np.array([.13,.12,.12]),axis=-1)); burn=smooth(1.15,.72,d+.30*n1+.16*n2)*(P[...,0]>.012-.01*n1); tex=fbm(P,48,4); rid=np.abs(fbm(P,30,3)); bc=mix(np.broadcast_to(srgb((168,98,80)),(S,S,3)),srgb((112,52,44)),np.clip(.5+1.4*tex,0,1)); bc=mix(bc,srgb((206,150,128)),smooth(.10,.02,rid)*.75); c=mix(c,bc,burn*.80); hgt+=burn*(.0022*smooth(.10,.01,rid)+.0014*tex); rough=rough-.16*burn; brow_l=0
        s=scar([[(-3.6,7.4),(-3.35,4.6),(-3.6,2.9)],[(-3.75,.3),(-4.2,-2.2),(-3.9,-4.4)],[(1.6,ly+.2),(2.2,ly-1.6)]],8,0,0); c=mix(c,srgb((214,158,134)),s*.75); hgt-=.0014*s
        y1=H['armAL'][1]; t1=np.maximum(np.maximum(body_line((-.16,y1-.08),(.05,y1-.33),.0045,seed=1),body_line((-.03,y1-.30),(.14,y1-.24),.004,seed=2)),body_line((-.20,y1-.23),(-.06,y1-.42),.004,seed=3)); c=mix(c,srgb((206,150,126)),t1*.7); hgt+=.0016*t1
        # tally cuts on the right forearm-side chest: one for every ship
        # veins
        for sd,sg in(('L',1),('R',-1)):
            a,w=H['foreA'+sd],H['hand'+sd]; ux=(w-a)/np.linalg.norm(w-a); t=((P-a)@ux)/np.linalg.norm(w-a); q=P-a-((P-a)@ux)[...,None]*ux; ph=np.arctan2(q[...,1],q[...,0]*sg); arm=smooth(-1.1,-.7,t)*smooth(1.25,1.1,t)*(P[...,0]*sg>.12)*(head<.1); rr=np.linalg.norm(q,axis=-1)
            for k,(o,f) in enumerate(((.5,3.),(1.3,2.2),(-.2,3.7),(2.2,2.6),(2.9,3.3))): vl=np.abs(ph-o-.45*np.sin(t*f*2+k*1.7)-.12*np.sin(t*13+k)); v=smooth(.0034,.0010,vl*rr)*arm; hgt+=.0015*v; c=mix(c,base*.80,v*.25)
        soot=np.clip(smooth(.05,.65,fbm(P+3,6,5))*(.35+.65*smooth(1.35,1.1,P[...,1]))+.5*hand*smooth(-.1,.4,n1),0,1)*(head<.5); c=mix(c,srgb((44,34,30)),soot*.14); rough=rough+.12*soot
        ch=smooth(.13,.02,np.abs(P[...,0]))*smooth(y1-.55,y1-.30,P[...,1])*smooth(y1-.02,y1-.14,P[...,1])*(N[...,2]>.2)*(1-burn); c=mix(c,hairc*1.2,ch*np.clip(grain-.42,0,1)*1.1)
    if name=='sefa' and 0:
        F2=blank()
        for sg in(1,-1):
            for q in range(5): cv2.circle(F2,tuple(int(v) for v in fw(sg*(2.0+q*1.05),.05-.35*q+.12*q*q*.9-.35)),int(9-q*.8),1.,-1,cv2.LINE_AA)
            path(F2,[(sg*3.0,-1.9),(sg*4.6,-1.1),(sg*6.2,.4)],7)
        path(F2,[(0,-6.2),(0,-7.9)],9)
        for q in range(4): cv2.circle(F2,tuple(int(v) for v in fw(0,4.6+q*.85)),int(8-q),1.,-1,cv2.LINE_AA)
        pt=lay(gaussian_filter(F2,1.1))*smooth(.05,.35,fr)*(fz>1)*smooth(.75,.45,np.abs(n2)+.2*np.abs(n3)); c=mix(c,srgb((240,226,196)),pt*.9); s=scar([[(4.9,2.9),(5.6,1.2),(5.3,-.8)]],6,0,0,1.6); c=mix(c,srgb((168,104,80)),s*.7); hgt-=.0009*s
    if name=='kesh' and 0:
        q=blank(); [path(q,p,5) for p in ([(3.9,8.8),(3.2,6.2),(4.1,3.9)],[(3.2,6.2),(1.2,5.2),(.4,2.4),(.9,.2)],[(.9,.2),(2.4,-1.8),(2.0,-4.6),(3.4,-7.6)],[(2.4,-1.8),(4.8,-2.4),(6.6,-1.2)],[(-5.6,3.2),(-6.3,.8),(-5.2,-2.4)])]; s=lay(gaussian_filter(q,1.2))*smooth(-.05,.25,fr)*(fz>0); gold_=np.clip(s*1.3,0,1); c=mix(c,srgb((196,140,50)),gold_*.95); hgt+=.0010*gold_; rough=rough-.25*gold_
        c=mix(c,srgb((112,70,72)),np.clip(.6*G(ex,eyey-1.5,1.7,.7),0,1)*.45)
    if name=='vara':
        # woad: a band across the eyes, bars on the arms
        edge_=.35*n2+.25*n3; wo=smooth(.25,-.15,np.abs(fy-eyey-.25+.05*ax)-2.15+.03*ax**1.55+edge_)*(fz>-3)*(head>.5)*(1-ear); dr=0
        for x0,l in((-3.9,3.2),(-2.7,1.9),(2.9,2.6),(4.3,1.5)): dr=np.maximum(dr,smooth(.26,.10,np.abs(fx-x0-.12*np.sin(fy*1.3)))*smooth(eyey-2.2-l,eyey-2.0-l+.9,fy)*(fy<eyey-1.2)*(fz>2)*smooth(.2,.4,fr))
        wo=np.clip(np.maximum(wo,dr),0,1)*smooth(-.75,-.35,n3+.8*n2); 
        for sd,sg in(('L',1),('R',-1)):
            a,w=H['armB'+sd],H['foreA'+sd]; ux=(w-a)/np.linalg.norm(w-a); t=((P-a)@ux)/np.linalg.norm(w-a); near=(P[...,0]*sg>.14)*(head<.1)
            for t0,w0 in((-.02,.07),(.16,.045),(.29,.03)): wo=np.maximum(wo,smooth(w0,w0-.02,np.abs(t-t0)+.02*n2)*near*smooth(-.7,-.2,n3+n2))
        wo=wo*0
        fre=smooth(.30,.42,noise((P*620).reshape(-1,3)).reshape(S,S)*.5+.22*n2)*np.clip(G(3.4,-.6,3.2,2.0)+.6*G(0,-.6,1.6,1.4)+.35*smooth(H['armAL'][1]-.14,H['armAL'][1]+.02,P[...,1])*(head<.2),0,1); c=mix(c,srgb((156,92,62)),fre*.40)
    hgt+=.00013*n3+.00022*n2+.00012*(grain-.5)*(head>.3); skinm=np.ones((S,S))
    # ---- clothes that lie on the body
    lowT=np.concatenate([b.f[:,[0,1,2]],b.f[:,[0,2,3]]]); lowU=np.concatenate([b.uf[:,[0,1,2]],b.uf[:,[0,2,3]]]); VT=__import__('mh').base()[1]; onto=lambda q: rast(VT[lowU],q[lowT][...,None],S)[0][...,0]
    tr=smooth(.45,.55,onto(cl['tr'].astype('f8'))); wv=fbm(P,240,2); cb,cd,clr=[srgb(q) for q in K_['pants']]; y0=P[...,1]; tc=np.broadcast_to(cb,(S,S,3)).copy()*(1+.16*n1[...,None]+.12*wv[...,None]); th=np.zeros((S,S)); trr=.86+.05*wv
    for sd,sg in(('L',1),('R',-1)):
        a,w=H['thigh'+sd],H['shin'+sd]; t=(y0-w[1])/(a[1]-w[1]); xx=a[0]*t+w[0]*(1-t); zz=a[2]*t+w[2]*(1-t); mine=P[...,0]*sg>0; X=(P[...,0]-xx)*sg; Zz=P[...,2]-zz
        if name=='sefa_old':   # hard panels on the thigh with a bright line
            pn=smooth(.004,-.004,np.abs(t-.48)-.34)*smooth(-.012,.0,X)*mine; ln=smooth(.0032,.0016,np.abs(np.abs(t-.48)-.34)*.4)*(X>-.012)*mine+smooth(.0035,.002,np.abs(X+.006))*(np.abs(t-.48)<.34)*mine; tc=mix(tc,srgb((46,62,84)),pn*.8); th+=.0016*pn; tc=mix(tc,srgb((196,112,62)),np.clip(ln,0,1)*.85); trr=trr-.22*pn
        if name=='korr_old':   # patches and big stitches
            for x0,y_,wx,wy in((.05,.62,.050,.052),(.02,.20,.058,.045)): u=np.maximum(np.abs(X-x0*.6)/wx,np.abs((t-y_)*(a[1]-w[1]))/wy); pa=smooth(1.02,.98,u)*mine*(Zz>0); se=smooth(.10,.05,np.abs(u-.88))*mine*(Zz>0)*(np.sin((X+y0)*620)>-.1); tc=mix(tc,srgb((58,59,64)),pa*.85); th+=.0022*pa; tc=mix(tc,srgb((206,112,44)),se*.85); ln=smooth(.0085,.0070,np.abs(Zz))*(X>.02)*mine; tc=mix(tc,srgb((186,80,24)),ln*.9*(1-pa))
        if name=='vara_old':   # laced seam down the outside
            la=smooth(.010,.006,np.abs(Zz))*(X>.02)*mine; xs=smooth(.0030,.0012,np.abs(((y0*34)%1-.5)/34-Zz*np.where(((y0*17)%1)>.5,.6,-.6)))*smooth(.020,.016,np.abs(Zz))*(X>.02)*mine; tc=mix(tc,srgb((26,18,14)),la*.8); tc=mix(tc,srgb((206,184,146)),xs*.9); th+=.0016*xs-.001*la
        if name=='kesh': ln=smooth(.0040,.0022,np.abs(Zz))*(X>.02)*mine; tc=mix(tc,srgb((150,112,52)),ln*.8); th+=.0006*ln
    dirt=smooth(.55,.05,(y0-.25)/.55)*np.clip(.5+1.1*fbm(P+9,9,4),0,1); tc=mix(tc,cd,dirt*.55)
    c=mix(c,tc,tr); rough=rough*(1-tr)+tr*trr; skinm=skinm*(1-tr); hgt=hgt*(1-tr)+tr*(.00016*wv+th)
    armw=onto(b.W[:,[BONES.index(k+s) for s in'LR' for k in('armA','armB','foreA','foreB','hand')]].sum(1)); armm=smooth(.5,.7,armw)
    if K_['top']:
        armw=onto(b.W[:,[BONES.index(k+s) for s in'LR' for k in('armA','armB','foreA','foreB','hand')]].sum(1)); clav=onto(b.W[:,[BONES.index(k+s) for s in'LR' for k in('clav',)]].sum(1)); hnd=onto(b.W[:,[BONES.index('handL'),BONES.index('handR')]].sum(1)); nk=H['neck'][1]; arm_y=H['armAL'][1]; tor=(1-tr)*smooth(b.waist-.02,b.waist+.005,y0)
        neckline=smooth(nk+.012,nk-.004,y0-.25*np.abs(np.minimum(P[...,2],0))*0) if K_['top']!='hide' else smooth(nk-.035,nk-.05,y0-.10*np.abs(P[...,0]))
        if K_['top']=='coat': top=tor*(1-(head>.35))*smooth(nk+.05,nk+.035,y0); 
        else: top=tor*neckline*smooth(.62,.5,armw)*(1-(head>.35))
        wr=np.zeros((S,S)); th=np.zeros((S,S))
        if K_['top']=='coat':
            cc,cdk=srgb((44,30,46)),srgb((14,9,16)); tcol=np.broadcast_to(cc,(S,S,3)).copy()*(1+.14*n1[...,None]+.14*wv[...,None])
            for sd,sg in(('L',1),('R',-1)):          # sleeve folds gather at the elbow and shoulder
                a0,el_,hn=H['armA'+sd],H['foreA'+sd],H['hand'+sd]; u1=(el_-a0)/np.linalg.norm(el_-a0); u2=(hn-el_)/np.linalg.norm(hn-el_); mine=(P[...,0]*sg>.10); t1=(P-a0)@u1; t2=(P-el_)@u2; along=np.where(t2>0,np.linalg.norm(el_-a0)+t2,t1); L1=np.linalg.norm(el_-a0); k=np.exp(-((along-L1)/.075)**2)+.6*np.exp(-((along-.03)/.05)**2)+.25; an=np.arctan2(N[...,1],N[...,0]*sg); f=np.sin(along*150+2.2*np.sin(an*1.0+along*20)+3*n1); th+=mine*k*.0030*np.clip(f,-.4,1)*smooth(.3,.6,armw)
            tcol=mix(tcol,cdk,np.clip(-th*260,0,1)*.6); wh=hnd*smooth(.35,.65,hnd); tcol=mix(tcol,srgb((22,18,22))*(1+.3*n2[...,None]),wh); rtop=.80-.25*wh
            y_=(y0-b.waist)/(nk-b.waist); q=np.abs(P[...,0]-.045+.10*(y_-.5)*0)
        elif K_['top']=='suit':
            cc,cdk=srgb((28,38,54)),srgb((9,12,20)); tcol=np.broadcast_to(cc,(S,S,3)).copy()*(1+.12*n1[...,None]); dq=.030; u=(P[...,0]*np.where(P[...,2]>0,1,-1)+y0)/dq; v=(P[...,0]*np.where(P[...,2]>0,1,-1)-y0)/dq; dd=np.minimum(np.abs((u%1)-.5),np.abs((v%1)-.5)); dd=.5-np.maximum(np.abs((u%1)-.5),np.abs((v%1)-.5)); th=.0026*np.sqrt(np.clip(dd*2.2,0,1)); tcol=mix(tcol,cdk,smooth(.10,.02,dd)*.75); rtop=.62
        else:
            cc,cdk=srgb((40,46,46)),srgb((12,14,14)); tcol=np.broadcast_to(cc,(S,S,3)).copy()*(1+.30*n1[...,None]+.16*n2[...,None]); tcol=mix(tcol,srgb((64,74,72)),smooth(.15,.6,n2)*.4); th=.0010*n2; fur=0; sm=smooth(.0050,.0030,np.abs(P[...,0]-.055))*(N[...,2]>.1); xs=smooth(.0030,.0014,np.abs(((y0*40)%1-.5)/40-(P[...,0]-.055)*np.where(((y0*20)%1)>.5,.7,-.7)))*smooth(.019,.016,np.abs(P[...,0]-.055))*(N[...,2]>.1); tcol=mix(tcol,cdk,sm); tcol=mix(tcol,srgb((206,184,146)),xs*.9); th=th+.0018*xs-.0012*sm; rtop=.78
        c=mix(c,tcol,top); hgt=hgt*(1-top)+top*(th+.00012*wv); rough=rough*(1-top)+top*rtop; skinm*=1-top
        ed=smooth(.02,.5,top)*smooth(.98,.5,top); c=c*(1-.35*ed[...,None])
        if name=='sefa':        # wraps from the elbow down to the fingers' roots
            for sd,sg in(('L',1),('R',-1)): el_,hn=H['foreA'+sd],H['hand'+sd]; u2=(hn-el_)/np.linalg.norm(hn-el_); L2=np.linalg.norm(hn-el_); t2=((P-el_)@u2)/L2; mine=(P[...,0]*sg>.12)*(head<.1)*armm; w2=smooth(-.10,-.04,t2+.02*n2)*smooth(1.42,1.36,t2)*mine; k=((t2*L2+.012*np.sin(np.arctan2(N[...,1],N[...,0]*sg)))/.020)%1; bd=np.sqrt(np.clip(np.sin(k*math.pi),0,1)); wc=mix(np.broadcast_to(srgb((206,196,174)),(S,S,3))*(1+.10*n1[...,None]+.10*wv[...,None]),srgb((112,94,74)),smooth(.6,.05,bd)*.8); c=mix(c,wc,w2); hgt=hgt*(1-w2)+w2*(.0022*bd+.0001*wv); rough=rough*(1-w2)+w2*.86; skinm*=1-w2
    if name=='korr':           # rag wraps under the gauntlets
        for sd,sg in(('L',1),('R',-1)): el_,hn=H['foreA'+sd],H['hand'+sd]; u2=(hn-el_)/np.linalg.norm(hn-el_); L2=np.linalg.norm(hn-el_); t2=((P-el_)@u2)/L2; mine=(P[...,0]*sg>.12)*(head<.1)*armm; w2=smooth(.38,.44,t2+.02*n2)*smooth(1.42,1.36,t2)*mine; k=((t2*L2+.02*np.sin(np.arctan2(N[...,1],N[...,0]*sg)))/.026)%1; bd=np.sqrt(np.clip(np.sin(k*math.pi),0,1)); wc=mix(np.broadcast_to(srgb((176,162,138)),(S,S,3))*(1+.2*n1[...,None]+.1*wv[...,None]),srgb((84,68,52)),smooth(.6,.05,bd)*.85); c=mix(c,wc,w2); hgt=hgt*(1-w2)+w2*(.0026*bd+.0001*wv); rough=rough*(1-w2)+w2*.88; skinm*=1-w2
    out=dict(col=np.clip(c,0,1),rough=np.clip(rough,.15,.97),skin=np.clip(skinm,0,1),h=hgt,m=m,P=P,fur=furry*(1-tr),scalp=scalp,tr=tr)
    np.savez(f'/tmp/{name}_skin.npz',**{k:v.astype('f4') if v.dtype!=bool else v for k,v in out.items()}); cv2.imwrite(f'/tmp/{name}_skin.png',(np.clip(spread(c,m,10),0,1)[...,::-1]*255).astype('u1')); cv2.imwrite(f'/tmp/{name}_skinh.png',(np.clip(.5+hgt*90,0,1)*65535).astype('u2')); return out
if __name__=='__main__':
    for n in sys.argv[1:]: paint(n); print(n)
