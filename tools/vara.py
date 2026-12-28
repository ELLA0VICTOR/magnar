# Vara (second design): the hunter. Jade jacket crossed the other way, charcoal cloth over the mouth, rope round her fists, dark loose trousers.
from gi import *
JADE,COAL,BONE,RUST=(20,92,78),(38,41,44),(206,196,172),(150,58,24)
def build():
    s=Gi('vara'); JA=lambda k: linen(JADE,k,.64,1.18); CO=lambda k: linen(COAL,k,.38,1.8); BO=lambda k: linen(BONE,k,.55,1.08); RU=lambda k: linen(RUST,k,.55,1.15); HE=lambda k: linen((158,126,82),k,.36,1.25); PI=flat((214,198,160),.5,.0); M=dict(trim=CO(3),gold=PI,dark=DARK)
    P=s.robe(.05,cross=.62,wide=.066); q=Sheet(1500,820,True); PQ=up(P,(q.H,q.W),True); t=s.tt(PQ); X=PQ[...,0]; drape(q,PQ,.0036,(15,5),4); az=q.X/q.W*TAU; q.h+=(.0052*np.sin(az*12+t*4)*smooth(.36,.06,t)).astype('f4')
    for sg in(1,-1): pull(q,PQ,(sg*.12,s.y(.86),.06),(-.03*sg,s.y(.20),.10),8,.0036,.12,sg); pull(q,PQ,(sg*.13,s.y(.90),-.06),(0,s.y(.2),-.10),7,.0038,.13,sg+2)
    q.h=bevel(q.h,2.); s.lapel(q,P,.038); B=PQ[...,2]<s.zc; ey=(t-.52)*s.L; em=0*X
    for k,(x0,L) in enumerate(((-.040,.105),(-.012,.135),(.016,.125),(.044,.095))): u=np.clip((ey+L/2)/L,0,1); em=np.maximum(em,smooth(.0010,-.0010,np.abs(X-x0-.030*(u-.5)-.010*np.sin(u*3))-(.0068*np.sin(np.clip(u,0,1)*math.pi)**.7))*(ey>-L/2)*(ey<L/2))
    q.mark('trim2',em*B); q.h+=.0014*bevel(em*B,1.1)
    s.add(part('chest','chest',P,True,q.h,q.paint(JA(1),trim2=BO(4),**M),(20,60),off=np.interp(np.linspace(0,1,q.H),[0,.2,.5,.76,.88,.95,1],[.012,.016,.012,.020,.026,.012,.0])[:,None],w='body',thick=.009))
    P=s.sleeve(-.40,1.02,droop=.036); q=Sheet(800,640,True); PQ=up(P,(q.H,q.W),True); drape(q,PQ,.0044,(17,9),5); q.h=bevel(q.h,1.8); hem(q,56); s.add(part('sleeveL','chest',P,True,q.h,q.paint(JA(6),**M),(16,22),off=tuck(q,.012,.026,1.7),w='body',mirror=True,thick=.009))
    P=s.skirt(.05,-.42); q=Sheet(1500,520,True); PQ=up(P,(q.H,q.W),True); az=q.X/q.W*TAU; v=q.Y/q.H; X=PQ[...,0]; F=PQ[...,2]>s.zc; q.h+=(.008*v*np.sin(az*10+1.2*np.sin(az*2+1))).astype('f4'); hem(q,52); xo=-.060-.03*v; op=np.where(F,smooth(-.0015,.0015,X-xo),0); q.h+=.0055*bevel(op,1.5); bd=np.where(F,smooth(.021,.0195,np.abs(X-xo-.0195)),0); q.mark('trim',bd); q.h+=.0022*bevel(bd,1.5); s.add(part('skirt',None,P,True,q.h,q.paint(JA(8),**M),(11,56),off=.020+.024*np.linspace(0,1,q.H)[:,None]**1.2,w=s.skirtw(.84),thick=.009,double=True))
    sash(s,RU(10),dict(gold=PI),seed=4,off=.030,t0=.16,t1=-.03,z=.030,tails=((.050,.028,.46,.4),(.085,.026,.36,.8)))
    ropes(s,HE(12),{},1); gaiter(s,CO(14),dict(trim=JA(15),gold=PI,cord=HE(16)))
    def claws(q):
        for x in(-46,-16,14,44): u=np.clip((q.Y-120)/150,0,1); g=smooth(1.2,-1.2,np.abs(q.X-q.W/2-x-18*(u-.5))-7*np.clip(np.sin(u*math.pi),0,1)**.7)*(q.Y>120)*(q.Y<270); q.mark('trim2',g); q.h+=.0008*bevel(g,1.)
    scarf(s,CO(17),{}); facecloth(s,CO(31),dict(trim2=BO(32)),claws); shoe(s,CO(19),linen((26,28,30),20,.4,1.6),linen((96,82,60),21,.6),seed=3); return s.b,s.out
