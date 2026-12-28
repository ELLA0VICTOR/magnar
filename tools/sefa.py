# Sefa (second design): a wind-quick kung fu fighter. Saffron jacket with a standing collar and knot buttons, navy trousers and sash, white wraps.
from gi import *
SAF,NAVY,WHT=(204,128,22),(24,34,66),(206,198,182)
def build():
    s=Gi('sefa'); SA=lambda k: linen(SAF,k,.72,1.10); NV=lambda k: linen(NAVY,k,.55,1.5); WH=lambda k: linen(WHT,k,.55,1.08); GO=flat((222,186,104),.42,.25); M=dict(trim=NV(3),gold=GO,dark=DARK)
    P=s.robe(.05,vee=False,top=64); q=Sheet(1500,820,True); PQ=up(P,(q.H,q.W),True); s.PQ=PQ; t=s.tt(PQ); X=PQ[...,0]; F=PQ[...,2]>s.zc+.02; B=PQ[...,2]<s.zc; drape(q,PQ,.0034,(16,5),2); az=q.X/q.W*TAU
    for sg in(1,-1): pull(q,PQ,(sg*.12,s.y(.86),.06),(0,s.y(.20),.10),8,.0036,.12,sg); pull(q,PQ,(sg*.13,s.y(.90),-.06),(0,s.y(.2),-.10),7,.0036,.13,sg+2)
    q.h+=(.0050*np.sin(az*12+t*4)*smooth(.36,.06,t)).astype('f4'); q.h=bevel(q.h,2.)
    ed=np.where(F,X,9.); q.h+=.0040*bevel(np.where(F,smooth(-.001,.001,X),0),1.4); bd=smooth(.0125,.0112,np.abs(ed-.012)); q.mark('trim',bd); q.h+=.0018*bevel(bd,1.4); frogs(q,s,(.12,.27,.42,.57,.72,.87),.004)
    # a panel of navy over the shoulders, front and back, and her sign: three lines of wind
    yk=smooth(.004,-.004,(.80-.10*np.cos(X/.12*1.4)-t)*s.L); q.mark('trim',yk); p=smooth(.0022,.0012,np.abs((.80-.10*np.cos(X/.12*1.4)-t)*s.L+.004)); q.mark('gold',p); q.h+=.0020*bevel(yk,1.5)+.0012*bevel(p,1.)
    ex,ey=X,(t-.44)*s.L; em=0*ex
    for k,(y0,L,r) in enumerate(((.034,.060,.016),(.004,.074,.020),(-.026,.050,.014))): d=np.where(ex<L*.45,np.abs(ey-y0-.004*np.sin(ex*60+k))+9*(ex<-L),np.abs(np.hypot(ex-L*.45,ey-y0-r)-r)+9*((ex-L*.45<0)&(ey<y0+r))); em=np.maximum(em,smooth(.0044,.0030,d))
    q.mark('trim2',em*B); q.h+=.0014*bevel(em*B,1.2)
    s.add(part('chest','chest',P,True,q.h,q.paint(SA(1),trim2=NV(4),**M),(20,60),off=np.interp(np.linspace(0,1,q.H),[0,.2,.5,.76,.88,.95,1],[.010,.015,.012,.020,.026,.012,.0])[:,None],w='body',thick=.009)); standcollar(s,NV(5),dict(trim=NV(6),gold=GO),ht=.040)
    P=s.sleeve(-.40,.62,droop=.018); q=Sheet(800,520,True); PQ=up(P,(q.H,q.W),True); drape(q,PQ,.0036,(18,9),5); q.h=bevel(q.h,1.8); hem(q,54); s.add(part('sleeveL','chest',P,True,q.h,q.paint(SA(6),**M),(12,22),off=tuck(q,.012,.020),w='body',mirror=True,thick=.009))
    P=s.skirt(.05,-.36); q=Sheet(1500,460,True); PQ=up(P,(q.H,q.W),True); az=q.X/q.W*TAU; v=q.Y/q.H; X=PQ[...,0]; Z=PQ[...,2]-s.zc; q.h+=(.007*v*np.sin(az*10+1.2*np.sin(az*2+1))).astype('f4'); hem(q,52); sl=np.minimum(np.abs(Z)+9*(np.abs(X)<.06),np.where(Z>0,np.abs(X),9.)); bd=smooth(.017,.0155,sl); q.mark('trim',bd); q.h+=.0022*bevel(bd,1.5)-.004*bevel(smooth(.0022,.0008,sl),1.); q.mark('dark',smooth(.0020,.0008,sl)); s.add(part('skirt',None,P,True,q.h,q.paint(SA(8),**M),(10,56),off=.020+.022*np.linspace(0,1,q.H)[:,None]**1.2,w=s.skirtw(.84),thick=.009,double=True))
    sash(s,NV(10),dict(gold=GO),seed=2,off=.030,t0=.15,t1=-.03,z=.028,tails=((-.050,.030,.42,.2),(-.090,.026,.34,.6)))
    armwrap(s,WH(12),dict(cord=NV(13)),seed=1,step=46); gaiter(s,NV(14),dict(trim=SA(15),gold=GO,cord=WH(16)))
    
    def wind(q):
        W,Hh=q.W,q.H; e=smooth(34,22,np.minimum(q.Y,9e9)); q.mark('trim2',e); q.h+=.0016*bevel(e,1.2)
        for k in range(3): x=(q.X-W*.5)/(W*.16); g=smooth(7,4,np.abs(q.Y-Hh*(.42+.13*k)-13*np.sin(x*3.+k*.7)))*smooth(1.,.86,np.abs(x+.12*k-.12)); q.mark('gold',g); q.h+=.0012*bevel(g,1.1)
    facecloth(s,NV(31),dict(trim2=SA(32),gold=GO),wind); headband(s,SA(17),dict(gold=GO),seed=3,tails=.24); shoe(s,WH(18),linen((26,30,48),19,.5,1.6),linen((120,110,94),20,.6),seed=1); return s.b,s.out
