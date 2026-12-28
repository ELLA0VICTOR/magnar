# Korr (third design): an old temple fighter. White crossed jacket with red bands, red trousers, black sash, wooden beads, bandaged fists and shins.
from gi import *
WHITE,RED,BLACK=(206,198,182),(132,16,18),(30,28,31)
def build():
    s=Gi('korr'); b=s.b; WH=lambda k: linen(WHITE,k,.78,1.06); RD=lambda k: linen(RED,k,.34,1.18); BK=lambda k: linen(BLACK,k,.35,1.9); GO=flat((196,142,58),.42,.35); M=dict(trim=RD(3),gold=GO,dark=DARK)
    # ---- jacket: one piece over the shoulders, crossed left over right
    P=s.robe(.03); q=Sheet(1760,900,True); PQ=up(P,(q.H,q.W),True); t=s.tt(PQ); X=PQ[...,0]; back=PQ[...,2]<s.zc
    drape(q,PQ,.0042,(13,4),1); az=q.X/q.W*TAU; q.h+=(.0075*np.sin(az*11+1.5*np.sin(az*3)+t*5)*smooth(.42,.06,t)).astype('f4')
    for sg in(1,-1): pull(q,PQ,(sg*.17,s.y(.90),.05),(-.04*sg,s.y(.25),.13),8,.0050,.15,sg); pull(q,PQ,(sg*.17,s.y(.92),-.08),(.0,s.y(.2),-.12),7,.0046,.15,sg+2)
    q.h=bevel(q.h,2.2); s.lapel(q,P,.046)
    # her sign on the back: a mountain inside a brushed ring
    ex,ey=X,(t-.56)*s.L; r=np.hypot(ex,ey); a=np.arctan2(ex,ey); wd=.0085+.0050*np.sin(a*.5+.6); ring=smooth(wd,wd-.0022,np.abs(r-.098))*smooth(.10,.16,np.abs(a-.5)); pk=np.minimum.reduce([seg(ex,ey,(-.062,-.040),(-.020,.030))-.0085,seg(ex,ey,(-.020,.030),(.006,-.012))-.0070,seg(ex,ey,(.000,-.006),(.026,.050))-.0085,seg(ex,ey,(.026,.050),(.064,-.040))-.0095]); em=np.maximum(ring,smooth(.0012,-.0012,pk))*back; q.mark('trim2',em); q.h+=.0016*bevel(em,1.2)
    s.add(part('chest','chest',P,True,q.h,q.paint(WH(1),trim2=RD(4),**M),(22,64),off=np.interp(np.linspace(0,1,q.H),[0,.12,.45,.72,.86,.94,1],[.015,.021,.017,.026,.034,.018,.0])[:,None],w='body',thick=.010))
    # ---- wide sleeves to just below the elbow
    P=s.sleeve(-.42,1.30,droop=.055); q=Sheet(900,760,True); PQ=up(P,(q.H,q.W),True); drape(q,PQ,.0055,(15,8),5); v=q.Y/q.H; q.h+=(.0060*np.sin(v*30+2.2*np.sin(q.X/q.W*TAU+.8))*np.exp(-((v-.80)/.13)**2)).astype('f4'); q.h=bevel(q.h,2.); hem(q,74); s.add(part('sleeveL','chest',P,True,q.h,q.paint(WH(6),**M),(18,24),off=tuck(q,.013,.034,1.7),w='body',mirror=True,thick=.012))
    # ---- skirt of the jacket, open where it crosses
    P=s.skirt(.03,-.46); q=Sheet(1700,560,True); PQ=up(P,(q.H,q.W),True); az=q.X/q.W*TAU; v=q.Y/q.H; q.h+=(.012*smooth(.0,.7,v)*np.sin(az*9+1.3*np.sin(az*2+1)+v*1.5)+.005*np.sin(az*21+v*3)*v).astype('f4'); fr=PQ[...,2]>s.zc; xo=-.095-.02*v; op=np.where(fr,smooth(-.0015,.0015,PQ[...,0]-xo),0); bd=np.where(fr,smooth(.047,.0445,np.abs(PQ[...,0]-xo-.0235)*1.0+.021),0); q.h+=.0060*bevel(op,1.5); hem(q,64); bd=np.where(fr,smooth(.0255,.0235,np.abs(PQ[...,0]-xo-.0235)),0); q.mark('trim',bd); q.h+=.0024*bevel(bd,1.5)
    s.add(part('skirt',None,P,True,q.h,q.paint(WH(8),**M),(12,60),off=.032+.030*np.linspace(0,1,q.H)[:,None]**1.2,w=s.skirtw(.82),thick=.010,double=True))
    sash(s,BK(10),dict(gold=GO),seed=1,off=.042,t0=.15,t1=-.05,z=.042)
    # ---- wooden beads, bandaged arms, red shin cloth
    P,ph=s.beads(n=24,r=.0165,drop=.50,lie=.036); q=Sheet(64,len(P)*3,True); g=np.abs(np.interp(np.arange(q.H),np.arange(len(P))*3,ph)*2-1); q.mark('dark',np.broadcast_to(smooth(.90,.99,g)[:,None],q.h.shape).copy()); wood=metalpaint((96,48,24),(30,12,6),(170,104,60),rough=.30,seed=4); wood_=lambda h,P,f=wood:(lambda c,r,m:(c,r,m*0))(*f(h,P)); s.add(part('beads',None,P,True,q.h,q.paint(wood_,dark=DARK),(26*4,6),off=0,w='body',skirt=False))
    armwrap(s,linen((196,184,162),12,.40),dict(cord=RD(13)),cross=True,seed=1)
    gaiter(s,linen((204,194,174),14,.6),dict(trim=RD(15),gold=GO,cord=RD(16)))
    headband(s,RD(17),dict(gold=GO),seed=2)
    shoe(s,linen((196,186,168),18,.42),BK(19),linen((120,112,98),20,.6),seed=1)
    return b,s.out
