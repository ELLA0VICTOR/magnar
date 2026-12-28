# Kesh (second design): the old master. Long black robe with gold bands, a white inner collar, wide sleeves, dark red sash and a straw hat.
from gi import *
INK,GOLD,WINE,WHT=(30,28,34),(178,124,40),(104,18,26),(214,208,196)
def build():
    s=Gi('kesh'); IK=lambda k: linen(INK,k,.36,2.1); WN=lambda k: linen(WINE,k,.36,1.4); gd=lambda k: linen(GOLD,k,.62,1.2); PI=flat((222,178,92),.38,.3); WH=lambda k: linen(WHT,k,.62,1.06); M=dict(trim=gd(3),gold=PI,dark=DARK)
    # white inner robe, just a collar that shows
    P=s.robe(.45,cross=.70,wide=.062); q=Sheet(1300,420,True); s.lapel(q,P,.030,'trim',None); s.add(part('inner','chest',P,True,q.h,q.paint(WH(2),trim=WH(4),dark=DARK),(10,48),off=.0085,w='body',thick=.006))
    P=s.robe(.03,cross=.52,wide=.092); q=Sheet(1700,900,True); PQ=up(P,(q.H,q.W),True); t=s.tt(PQ); drape(q,PQ,.0044,(12,4),3); az=q.X/q.W*TAU; q.h+=(.0070*np.sin(az*10+1.4*np.sin(az*2)+t*5)*smooth(.42,.06,t)).astype('f4')
    for sg in(1,-1): pull(q,PQ,(sg*.17,s.y(.90),.05),(-.04*sg,s.y(.25),.12),7,.0050,.15,sg); pull(q,PQ,(sg*.17,s.y(.92),-.08),(.0,s.y(.2),-.12),6,.0050,.15,sg+2)
    q.h=bevel(q.h,2.2); s.lapel(q,P,.050); X=PQ[...,0]; B=PQ[...,2]<s.zc; r=np.hypot(X,(t-.55)*s.L); a=np.arctan2(X,(t-.55)*s.L); em=np.maximum(smooth(.0040,.0026,np.abs(r-.088)),smooth(.0030,.0018,np.abs(r-.070)))
    for k in range(6): c=k/6*TAU; px,py=.036*math.sin(c),.036*math.cos(c); em=np.maximum(em,smooth(.0026,.0014,np.abs(np.hypot(X-px,(t-.55)*s.L-py)-.030)))
    q.mark('gold',em*B); q.h+=.0014*bevel(em*B,1.1)
    s.add(part('chest','chest',P,True,q.h,q.paint(IK(1),**M),(20,62),off=np.interp(np.linspace(0,1,q.H),[0,.12,.45,.72,.86,.94,1],[.016,.022,.018,.025,.032,.016,.0])[:,None],w='body',thick=.010))
    P=s.sleeve(-.42,1.12,droop=.030); q=Sheet(900,700,True); PQ=up(P,(q.H,q.W),True); drape(q,PQ,.0052,(14,8),5); q.h=bevel(q.h,2.); s.add(part('sleeveL','chest',P,True,q.h,q.paint(IK(6),**M),(16,24),off=tuck(q,.013,.020,1.4),w='body',mirror=True,thick=.010))
    P=s.sleeve(1.02,1.90,rows=36,droop=.115); q=Sheet(900,560,True); PQ=up(P,(q.H,q.W),True); drape(q,PQ,.0050,(13,6),7); v=q.Y/q.H; q.h+=(.006*v*np.sin(q.X/q.W*TAU*7+v*2)).astype('f4'); q.h=bevel(q.h,2.); hem(q,80); s.add(part('bellL','armL',P,True,q.h,q.paint(IK(9),**M),(12,26),off=.024+.050*np.linspace(0,1,q.H)[:,None]**1.2,w='body',mirror=True,thick=.010,double=True))
    P=s.skirt(.03,-.86,rows=46); q=Sheet(1700,900,True); PQ=up(P,(q.H,q.W),True); az=q.X/q.W*TAU; v=q.Y/q.H; X=PQ[...,0]; Z=PQ[...,2]-s.zc; q.h+=(.012*smooth(0,.6,v)*np.sin(az*10+1.3*np.sin(az*2+1)+v)+.004*np.sin(az*23+v*3)*v).astype('f4'); hem(q,84); xo=-.075+.02*v; F=Z>0; op=np.where(F,smooth(-.0015,.0015,X-xo),0); q.h+=.0060*bevel(op,1.5); bd=np.where(F,smooth(.0265,.0245,np.abs(X-xo-.0245)),0); q.mark('trim',bd); q.h+=.0024*bevel(bd,1.5); s.add(part('skirt',None,P,True,q.h,q.paint(IK(8),**M),(16,60),off=.022+.046*np.linspace(0,1,q.H)[:,None]**1.1,w=s.skirtw(.80,.10),thick=.010,double=True))
    sash(s,WN(10),dict(gold=PI),seed=3,off=.034,t0=.17,t1=-.05,z=.040,tails=((.045,.034,.50,.3),(.088,.030,.40,.7)))
    armwrap(s,WH(12),{},seed=2,step=40,slot=None,name='under'); gaiter(s,WN(14),dict(trim=gd(15),gold=PI,cord=IK(16)))
    
    def bands(q):
        for y,h in((20,22),(q.H-22,16)): e=smooth(h,h-6,np.abs(q.Y-y)*1.6); q.mark('trim2',e); q.h+=.0014*bevel(e,1.2)
    facecloth(s,IK(31),dict(trim2=gd(32)),bands); strawhat(s,seed=4,band=WINE); shoe(s,WH(18),IK(19),linen((120,112,100),20,.6),seed=2); return s.b,s.out
