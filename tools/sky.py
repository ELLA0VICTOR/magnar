# The far view of the temple court, painted all the way round: blue dusk, a large moon, stone peaks standing in a sea of cloud, a tower with its lamps lit.
import sys, os, numpy as np, cv2; from scipy.ndimage import gaussian_filter, gaussian_filter1d; from bakelib import fbm, smooth
TMP='/tmp/stage/'; os.makedirs(TMP,exist_ok=True); W=int(sys.argv[1]) if len(sys.argv)>1 else 4096; E0,E1=-14.,52.; H=int(round(W*(E1-E0)/360)); rng=np.random.default_rng(11)
az=(np.arange(W)+.5)/W*360-180; el=E1-(np.arange(H)+.5)/H*(E1-E0); X,Y=np.meshgrid(az,el); r=np.radians; D=np.stack([np.cos(r(Y))*np.sin(r(X)),np.sin(r(Y)),-np.cos(r(Y))*np.cos(r(X))],-1); up=np.clip(D[...,1],0,1)
v=lambda a,e: np.array([np.cos(r(e))*np.sin(r(a)),np.sin(r(e)),-np.cos(r(e))*np.cos(r(a))]); ang=lambda d: np.degrees(np.arccos(np.clip(D@d,-1,1))); MOON=v(11.5,13.2); GLOW=v(-34,-2); am,ag=ang(MOON),ang(GLOW); c3=lambda *a: np.array(a,float)
mix=lambda a,b,t: a*(1-t[...,None])+b*t[...,None]
# sky
near=np.exp(-(ag/48)**2); c=mix(np.broadcast_to(c3(.018,.050,.125),(H,W,3)).copy(),c3(.050,.150,.270),np.exp(-up/.42)); c=mix(c,c3(.21,.33,.44),np.exp(-up/.15)*.9); c=mix(c,c3(1.02,.50,.30),np.exp(-up/.10)*near*.95); c=mix(c,c3(.62,.28,.36),np.exp(-((up-.17)/.10)**2)*near*.55)
st=rng.random((H,W)); s=(st>.9994)*rng.uniform(.2,1,(H,W))*smooth(.22,.6,up); c+=cv2.GaussianBlur(s.astype('f4'),(0,0),.7)[...,None]*c3(1.3,1.5,1.8)
P=np.stack([D[...,0]/(up+.16),D[...,2]/(up+.16)*1.6,np.zeros_like(up)],-1); n=fbm(P*c3(.7,1.1,1)+7.3,.9,8,.55); n2=fbm(P*c3(.7,1.1,1)+[7.36,7.24,7.3],.9,8,.55); cov=smooth(.02,.30,n)*smooth(.02,.13,up)*.80; lit=np.clip(.40+(n-n2)*4,0,1.4); cl=c3(.055,.095,.170)[None,None]*(1-lit[...,None]*.4)+(near[...,None]*c3(1.05,.46,.36)+(1-near[...,None])*c3(.20,.29,.40)+np.exp(-am/9)[...,None]*c3(.7,.8,.85))*lit[...,None]*.75; c=mix(c,cl,cov)
disc=smooth(2.55,2.47,am); mp=fbm(D*c3(1,1,1)*22+3.1,1.,5,.55); c+=np.exp(-am/3.2)[...,None]*c3(.55,.66,.74)*.75+np.exp(-am/12)[...,None]*c3(.13,.19,.25); c=mix(c,c3(1.55,1.50,1.32)[None,None]*(1-.22*smooth(-.05,.35,mp))[...,None],disc*(1-.35*cov))
# peaks, from the farthest to the nearest
def ridge(seed,n,hb,ha,wd,rough,flat=2.2,keep=None):
    g=np.random.default_rng(seed); h=np.full(W,hb,float); 
    for i in range(n):
        a=-180+360*(i+g.uniform(.1,.9))/n; w=wd*g.uniform(.6,1.5); t=ha*g.uniform(.35,1.)**1.2
        if keep and abs(a-keep[0])<keep[1]: t*=keep[2]
        x=np.abs((az-a+180)%360-180)/w; h=np.maximum(h,hb+t*(1-np.clip(x,0,1)**flat)**1.5+0*x)
    q=np.stack([np.cos(r(az))*40,np.sin(r(az))*40,np.full(W,seed*1.7)],-1); return h+rough*fbm(q,.35,7,.62)+rough*.35*np.abs(fbm(q,1.6,5,.6))
LAY=[(3,30,.6,9.0,8.5,1.5,.84,-.6,2.4),(8,26,-.8,10.0,6.6,1.5,.66,-1.4,3.0),(14,22,-3.0,13.5,5.6,1.6,.42,-2.6,3.8),(21,17,-5.5,17.5,5.6,1.6,.22,-4.0,4.4),(37,11,-8.0,18.0,6.0,1.7,.05,-6.0,4.6)]
haze=c3(.23,.36,.47)[None,None]*(1-near[...,None]*.75)+c3(.80,.46,.38)*near[...,None]*.75; T=[]
for k,(sd,nn,hb,ha,wd,ro,hz,mb,mw) in enumerate(LAY):
    h=ridge(sd,nn,hb,ha,wd,ro,2.0 if k>1 else 1.7,(5,12 if k<4 else 26,.40)); dpt=h[None]-Y; q=np.stack([X*.95/(1+.12*k),Y*.30/(1+.12*k),np.full_like(X,sd)],-1); f=fbm(q,1.,7,.60); f2=fbm(q+[.10,.05,0],1.,7,.60); hs=np.gradient(gaussian_filter1d(h,W/900))/np.gradient(az); shade=np.clip(.42+(f-f2)*3.4-hs[None]*.035*np.exp(-dpt/5),.02,1.5)   # the moon is up on the right
    rock=c3(.022,.045,.066)*(1-shade[...,None]*.4)+c3(.13,.20,.25)*shade[...,None]**1.4*.9; rock+=near[...,None]*c3(.22,.075,.045)*np.clip(.5-(f-f2)*4+hs[None]*.04,0,1.2)[...,None]; tr=fbm(np.stack([X*2.6,Y*4.2,np.full_like(X,sd+3)],-1),1.,6,.62); pine=smooth(-.02,.22,tr+.34*np.exp(-dpt/1.3)-.12)*(.9 if k>1 else .6); rock=mix(rock,c3(.018,.050,.048)*(1+.8*shade[...,None]),pine*.85)
    m=smooth(-.045,.045,dpt+.10*np.clip(tr,-.2,1)*(k>1)); c=mix(c,mix(rock,haze,np.full_like(X,hz)),m)
    if k==2: T=[(-13.5,h),(27,h)]
    if k==3:     # the tower on its peak
        i=np.argmax(np.where(np.abs(az+15)<11,h,-99)); a0,e0=az[i],h[i]-.25; S=8; big=np.zeros((H*2,W*2,3),'f4'); msk=np.zeros((H*2,W*2),'f4'); lw=np.zeros((H*2,W*2),'f4'); px=lambda a,e: (int((a+180)/360*W*2*S),int((E1-e)/(E1-E0)*H*2*S)); poly=lambda im,pts,v_: cv2.fillPoly(im,[np.array([px(a0+x,e0+y) for x,y in pts],np.int32)],v_,cv2.LINE_AA,3)
        z=0.
        for q_ in range(6):
            w=.92-.105*q_; hh=.60-.035*q_; poly(msk,[(-w*.62,z),(w*.62,z),(w*.60,z+hh),(-w*.60,z+hh)],1.); [poly(lw,[(x*w-.075,z+.12),(x*w+.075,z+.12),(x*w+.075,z+hh*.62),(x*w-.075,z+hh*.62)],1.) for x in(-.36,0,.36)]; z+=hh; poly(msk,[(-w*1.12,z+.10),(-w*.98,z-.04),(-w*.5,z-.02),(w*.5,z-.02),(w*.98,z-.04),(w*1.12,z+.10),(w*.86,z+.06),(w*.52,z+.24),(-w*.52,z+.24),(-w*.86,z+.06)],1.); z+=.17
        poly(msk,[(-.05,z),(.05,z),(.02,z+.75),(-.02,z+.75)],1.); rs=lambda q: cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA); m2,l2=rs(msk),rs(lw); c=mix(c,mix(np.broadcast_to(c3(.060,.075,.090),(H,W,3)),haze,np.full_like(X,.22)),m2); c=mix(c,c3(1.9,1.0,.36),l2); c+=cv2.GaussianBlur(l2,(0,0),W/500)[...,None]*c3(.8,.36,.12)
    # cloud lying between the peaks
    mq=np.stack([D[...,0]*16,Y*.55,D[...,2]*16+sd],-1); mn=fbm(mq,.55,6,.55); mist=smooth(mb+mw*.75,mb-mw*.5,Y-3.4*mn)*(.92 if k<4 else .97); ml=np.clip(.62+1.5*(mn-fbm(mq+[.0,.32,0],.55,6,.55)),.2,1.5); mc=(c3(.15,.25,.34)[None,None]*(1-near[...,None]*.6)+c3(.62,.34,.32)*near[...,None]*.6+np.exp(-am/26)[...,None]*c3(.16,.20,.22))*ml[...,None]; c=mix(c,mc,mist)
c=np.clip(c,0,None); lin=c.copy(); lum=c.max(-1,keepdims=True); c=np.where(lum>.75,c/np.maximum(lum,1e-6)*(.75+.25*(1-np.exp(-(lum-.75)/.5))),c); out=np.clip(c,0,1)**(1/2.2)*255; out+=rng.uniform(-.5,.5,out.shape); cv2.imwrite(TMP+'far.png',np.clip(out,0,255).astype('u1')[...,::-1]); np.save(TMP+'sky_lin.npy',cv2.resize(lin.astype('f4'),(1024,int(H*1024/W)),interpolation=cv2.INTER_AREA)); print('sky',W,H)
i0=W//2-W//7; cv2.imwrite(TMP+'far_view.jpg',out[:,i0:W//2+W//7,::-1])
