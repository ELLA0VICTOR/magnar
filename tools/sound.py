# Builds every fight sound from real recordings (all CC0, listed in CREDITS.md) and the music loops.
import sys,subprocess,json,os,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
SR=44100; R='/home/user/snd/'; rng=np.random.default_rng(7)
_c={}
def load(f):
    if f not in _c:
        r=subprocess.run(['ffmpeg','-v','error','-i',R+f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; _c[f]=np.frombuffer(r,np.float32).astype(np.float64)
    return _c[f].copy()
def cut(f,a,b): y=load(f); return y[int(a*SR):int(b*SR)]
def filt(x,kind,f,o=2): return sosfilt(butter(o,np.array(f)/(SR/2),kind,output='sos'),x)
def hp(x,f): return filt(x,'high',f)
def lp(x,f): return filt(x,'low',f)
def bell(x,f,g,q=1.):  # peaking eq
    from scipy.signal import lfilter
    A=10**(g/40);w=2*np.pi*f/SR;al=np.sin(w)/2/q;c=np.cos(w); return lfilter([1+al*A,-2*c,1-al*A],[1+al/A,-2*c,1-al/A],x)
def pitch(x,k):  # k>1 = higher and shorter
    n=int(len(x)/k); return np.interp(np.arange(n)*k,np.arange(len(x)),x)
def norm(x,p=1.): return x*(p/(np.abs(x).max()+1e-9))
def hit(x,pre=.004,length=None,p=1.):  # start right on the blow: drop everything before the first strong rise
    e=np.abs(x); m=e.max(); i=int(np.argmax(e>m*.5)); a=max(0,i-int(pre*SR)); x=x[a:]
    if length: x=x[:int(length*SR)]
    n=min(len(x),int(.0015*SR)); x[:n]*=np.linspace(0,1,n); k=min(len(x)//2,int(.03*SR)); x[-k:]*=np.linspace(1,0,k)**1.5
    return norm(x,p)
def sat(x,d): return np.tanh(x*d)/np.tanh(d)
def fade(x,a=.003,b=.03):
    x=x.copy();n=int(a*SR);x[:n]*=np.linspace(0,1,n);k=int(b*SR);x[-k:]*=np.linspace(1,0,k)**1.5;return x
def decay(x,t): return x*np.exp(-np.arange(len(x))/SR/t)
def mix(*L):  # (signal, gain, delay)
    n=max(int(l[2]*SR)+len(l[0]) for l in L); o=np.zeros(n)
    for x,g,d in L: i=int(d*SR); o[i:i+len(x)]+=x*g
    return o
def room(x,t=.35,g=.2,bright=3200):  # a short real-size hall around the blow
    n=int(t*3*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/(t/3)); ir=lp(hp(ir,180),bright); ir[:int(.011*SR)]=0; ir/=np.sqrt((ir**2).sum())
    w=fftconvolve(x,ir)[:len(x)+int(t*SR)]; o=np.zeros(len(w)); o[:len(x)]=x; return fade(o+w*g*np.abs(x).max()/ (np.abs(w).max()+1e-9)*1.,.0005,.08)
def loud(x): n=int(.05*SR); return 10*np.log10(np.convolve(x**2,np.ones(n)/n,'same').max()+1e-12)
SHARE=dict(jab=.5,punch=.36,kick=.32,smash=.32,brutal=.38,plate=.42,block=.4,parry=.5,fall=.3,wall=.4,clash=.5,drum=.16,step=.5)
LEVEL=dict(jab=-17.5,punch=-14.5,kick=-14,smash=-12,brutal=-10,bone=-18,plate=-14.5,rip=-13,clatter=-22,lock=-14,block=-20,parry=-15,clash=-12.5,swing=-23,swoosh=-19,fall=-17,land=-23,wall=-13,step=-27,drum=-17,rim=-18,tap=-27,gong=-17,rise=-19,
  big_att=-18,big_hurt=-15,big_die=-13,mask_att=-18,mask_hurt=-15,mask_die=-13,fem_att=-18,fem_hurt=-15,fem_die=-13,cheer=-17,ooh=-17)
def finish(k,x,p=.9,push=1.4):
    # a phone speaker plays almost nothing under 200 Hz, so every blow keeps a set share of its weight above that, and is levelled by what a phone would play
    x=hp(x,42); lo=lp(x,200); hi=x-lo; want=SHARE.get(k)
    if want:
        a=(lo**2).sum(); b=(hi**2).sum(); now=b/(a+b)
        if now<want: hi=hi*np.sqrt(want/(1-want)*a/b)
    x=norm(lo+hi); x=norm(sat(x,push)); t=LEVEL.get(k,-13); g=10**((t-loud(hp(x,220)))/20); x=x*g; m=np.abs(x).max()
    if m>.97: x=np.where(np.abs(x)>.6,np.sign(x)*(.6+.38*np.tanh((np.abs(x)-.6)/.38)),x)
    return x
FP='raw/sf_face-punches.mp3';PK='raw/sf_power-kicks.mp3';BAG='raw/sf_bag-impacts.mp3';IH='raw/sb_impact-hits.mp3'
face=[hit(cut(FP,*t),length=.26) for t in ((.30,.62),(1.88,2.22),(3.42,3.76),(5.06,5.42))]
kick=[hit(cut(PK,*t),length=.3) for t in ((.5,.92),(2.52,2.86),(4.52,4.9),(6.52,6.9),(8.5,8.9),(10.55,10.9),(12.5,12.9))]
bag=[hit(cut(BAG,*t),length=.16) for t in ((1.28,1.5),(5.77,5.98),(8.43,8.62),(8.96,9.15),(4.76,5.0))]
bdy=[hit(load(f'g/punch_body_0{i}.ogg'),length=.2) for i in (1,2,3,4)]
slap=[hit(load(f),length=.16) for f in ('g/punch_head_01.ogg','g/punch_head_03.ogg','g/punch_head_04.ogg','g/punch_head_05.ogg')]+[hit(cut(IH,0,.3),length=.16)]
def dark(x,f): return lp(x,f)
celery=[hit(cut('raw/sd_slice.mp3',*t),length=.14) for t in ((.34,.5),(1.24,1.42),(2.52,2.8),(3.88,4.1),(5.7,5.86),(7.05,7.22))]
dagu=hit(load('raw/sb_drum-center-loud.mp3'),length=1.2); dsoft=hit(load('raw/sb_drum-center-soft.mp3'),length=1.); dedge=hit(load('raw/sb_drum-edge-loud.mp3'),length=.9); drim=hit(load('raw/sb_drum-rim.mp3'),length=.35)
glove=[hit(load(f'h/block_{i}.ogg'),length=.2) for i in (1,2,3)]
shield=[hit(cut('raw/sb_shield-block.mp3',*t),length=.4) for t in ((.04,.5),(.64,1.2),(1.22,1.8),(1.84,2.4),(2.44,3.0),(3.02,3.5))]
blade=[hit(cut('raw/sd_bladeDrop.mp3',*t),length=.6) for t in ((.45,1.2),(2.78,3.5),(5.42,6.2),(7.85,8.6))]
clash=[hit(cut('raw/sb_sword-clash.mp3',*t),length=.7) for t in ((.05,.9),(.95,1.45),(5.44,6.3))]
kmet=[hit(pitch(shield[i],[1.32,1.18,1.42,1.25,1.36][i]),length=.2) for i in range(5)]
rattle=[mix((pitch(blade[i],1.5),.7,0),(pitch(blade[(i+1)%4],1.75),.5,.09),(pitch(blade[(i+2)%4],1.62),.36,.21),(pitch(blade[(i+3)%4],1.9),.25,.30))[:int(.62*SR)] for i in range(4)]  # small loose pieces and buckles
fall=[hit(load(f'h/body_fall_{i}.ogg'),length=.55) for i in (1,2,3)]
land=[hit(cut('raw/sb_land.mp3',*t),length=.4) for t in ((.06,.3),(.7,1.1),(1.55,2.0))]
S={}
def put(k,x,p=.9,push=1.4): S.setdefault(k,[]).append(finish(k,x,p,push))
def meat(low,body,sl,g=(1,.9,.5),crisp=6500,push=2.2):
    # low thump pushed so small speakers hear it, the flesh in the middle, the slap on top
    return mix((bell(sat(low,push),190,5,.9),g[0],0),(bell(body,520,4,.8),g[1],.001),(dark(sl,crisp),g[2],0))
# light punches
for i in range(5): put('jab',room(pitch(meat(bag[i%5],bdy[i%4],slap[[1,2,4,3,0][i]],(.62,1,.62)),[1.06,.98,1.02,1.1,.94][i]),.16,.12),.78)
# full punches to the face and body
for i in range(5): put('punch',room(pitch(meat(face[i%4],bdy[(i+1)%4],slap[[0,1,2,3,1][i]],(1,.85,.6)),[1,.95,1.04,.98,.9][i]),.24,.16),.92,1.7)
for i in range(4): put('kick',room(pitch(meat(kick[[0,1,4,5][i]],mix((bag[i],1,0),(bdy[i],.5,.002)),slap[[3,0,2,1][i]],(1,.8,.42)),[.95,1,.92,1.02][i]),.26,.18),.94,1.8)
# smashes: kick + face + war drum under + a small crunch
for i in range(4): put('smash',room(mix((meat(kick[[2,3,6,0][i]],bdy[i],slap[i%5],(1,.8,.62),7500,2.8),1,0),(decay(dagu[:int(.5*SR)],.11),.42,.0),(pitch(celery[i],.82),.30,.012)),.42,.26),.97,2.)
# the biggest blows: finishers and fury
for i in range(3): put('brutal',room(mix((pitch(meat(kick[[2,4,6][i]],face[i],slap[[3,0,4][i]],(1,.9,.7),8000,3),.88),1,0),(decay(dagu,.24),.62,0),(pitch(celery[[1,4,5][i]],.78),.5,.014),(pitch(celery[[2,0,3][i]],.7),.34,.075),(dark(blade[1],2500),.12,.02)),.8,.36),.99,2.2)
for i in range(3): put('bone',room(mix((pitch(celery[[1,4,2][i]],.85),1,0),(pitch(celery[[5,2,0][i]],.75),.6,.045),(bag[i],.45,0)),.2,.1),.7)
# a blow that lands on armour
for i in range(4): put('plate',room(mix((meat(face[i],bdy[i],slap[1],(.8,.6,.25)),.8,0),(decay(dark(shield[[1,3,0,5][i]],6500),.05),.62,0),(decay(bell(kmet[i],1100,3),.05),.35,0)),.2,.14),.86,1.6)
# armour torn off: crack, ring, straps and pieces on the floor
for i in range(3):
    c=norm(hp(dark(rattle[i],7500),300))
    put('rip',room(mix((meat(kick[i],face[i],slap[0],(1,.7,.5),7000,2.6),.85,0),(dark(shield[[4,1,3][i]],7500),.75,0),(dark(blade[i],7000),.55,.02),(pitch(celery[i],.7),.4,.01),(fade(c),.35,.08)),.5,.22),.95,1.8)
for i in range(4): put('clatter',decay(dark(pitch(blade[i],[1,1.15,.9,1.25][i]),6500),.12),.6,1.)
for i in range(2): put('lock',mix((decay(dark(shield[[2,5][i]],5200),.06),1,0),(glove[i],.7,.0),(fade(norm(hp(dark(rattle[3-i][:int(.35*SR)],6500),400))),.32,.03),(decay(dark(kmet[i],4000),.04),.7,.13)),.8,1.4)
# guard: gloves and forearms, dull and short
for i in range(4): put('block',room(mix((glove[i%3],1,0),(dark(bdy[i],1800),.8,0),(dark(slap[2+i%2],3000),.3,0)),.12,.08),.68,1.8)
for i in range(2): put('parry',room(mix((decay(dark(clash[i],8000),.11),.75,0),(glove[i],.9,0),(dedge[:int(.3*SR)],.35,0)),.3,.2),.85,1.6)
put('clash',room(mix((decay(dark(clash[2],7500),.16),.7,0),(meat(kick[3],face[1],slap[0],(1,.8,.6)),1,0),(decay(dagu,.16),.5,0)),.5,.25),.95,1.8)
# air
sw=[load(f'g/swing_fist_0{i}.ogg') for i in range(1,7)]; WC='raw/sb_whoosh-cuts.mp3'
for i,k in ((0,.8),(3,1.05),(4,1.),(5,.92),(4,1.18)): put('swing',lp(pitch(fade(sw[i]),k),5200),.42,1.)
hw=[cut(WC,a,a+.36) for a in (1.18,2.38,3.58,4.16)]
for i in range(4): x=fade(pitch(norm(hw[i]),.74),.01,.06); put('swoosh',mix((x,1,0),(lp(hp(pitch(norm(sw[0]),.6),500),4500),.35,.03)),.62,1.2)
# bodies and feet
for i in range(3): put('fall',room(mix((sat(fall[i],2),1,0),(dark(land[i%3],2500),.4,.0),(bag[i],.5,0)),.3,.16),.86,1.7)
for i in range(2): put('land',mix((dark(land[i],3000),.8,0),(bag[3],.4,0)),.5)
put('wall',room(mix((sat(fall[1],2.4),1,0),(dark(kmet[1],1600),.5,0),(decay(dagu,.12),.6,0)),.5,.25),.95,1.8)
for t in ((.03,.2),(.49,.66),(.93,1.08),(1.38,1.55),(2.29,2.46),(4.08,4.25)): put('step',hit(cut('raw/sb_footstep-stone.mp3',*t),length=.13),.42,1.)
# drums, gong
put('drum',room(mix((dagu,1,0),(drim,.25,0)),.5,.15),.95,1.5); put('drum',room(mix((dedge,1,0),(drim,.3,0)),.5,.15),.9,1.4); put('rim',drim,.6,1.); put('tap',decay(lp(drim,5200),.03)[:int(.12*SR)],.4,1.)
g1=hit(load('raw/sb_gong-1.mp3'),length=3.4); put('gong',fade(mix((decay(g1,1.1),.8,0),(dagu,.8,0)),.001,.9),.9,1.3)
g2=load('raw/sb_gong-2.mp3'); i=int(np.argmax(np.convolve(np.abs(g2),np.ones(4410)/4410,'same'))); x=g2[max(0,i-int(1.5*SR)):i+int(.2*SR)]; put('rise',fade(norm(x)*np.linspace(.05,1,len(x))**1.5,.01,.12),.62,1.)
# voices: two men, two women, one of them behind a mask
def vo(k,f,a=None,b=None,p=1.,g=.78,mask=False):
    x=load(f) if a is None else cut(f,a,b); x=hp(x,90); m=np.abs(x).max(); on=np.where(np.abs(x)>.05*m)[0]; x=x[max(0,on[0]-200):on[-1]+900]; x=fade(norm(pitch(x,p)),.004,.05)
    if mask: x=norm(bell(bell(lp(hp(x,240),2700),760,8,1.6),1700,-5,1))
    put(k,room(x,.3,.10),g,1.35)
for i,p in ((1,.86),(2,.84),(3,.88),(4,.84),(5,.86)): vo('big_att',f'h/grunt_effort_{i}.ogg',p=p)
for i,p in ((1,.84),(2,.86),(3,.86),(4,.84),(5,.88)): vo('big_hurt',f'h/grunt_hurt_{i}.ogg',p=p)
vo('big_die','h/pv_death.ogg',1.40,2.45,.84,.9); vo('big_die','h/pv_death.ogg',4.0,4.95,.84,.9)
for i,p in ((3,1.02),(1,1.05),(5,1.04)): vo('mask_att',f'h/grunt_effort_{i}.ogg',p=p,mask=True)
for a,b in ((.34,.55),(1.39,1.63),(2.65,3.08),(4.05,4.42),(4.94,5.3)): vo('mask_hurt','h/pv_hurt.ogg',a,b,.98,mask=True)
vo('mask_die','h/pv_death.ogg',2.62,3.85,.96,.9,True)
for i,p in ((1,1.),(2,1.),(3,.98),(4,1.)): vo('fem_att',f'g/grunt_female_0{i}.ogg',p=p)
vo('fem_hurt','g/pain_female_05.ogg',p=1.); vo('fem_hurt','g/grunt_female_04.ogg',p=.92); vo('fem_hurt','g/grunt_female_01.ogg',p=1.1); vo('fem_hurt','g/grunt_female_03.ogg',p=1.08)
vo('fem_die','g/death_female_05.ogg',p=1.,g=.9)
for k in ('prepare_yourself','fight','winner','round_1','round_2','final_round'): put('say_'+k,room(norm(bell(load(f'raw/an_{k}.ogg'),180,3)),.9,.22),.88,1.4)
# the crowd
def crowd(f,a,b,g): x=hp(cut(f,a,b),160); return norm(sat(norm(x),1.3),g)
S['cheer']=[fade(crowd('h/crowd_cheer_2.ogg',0,3.8,.6),.05,1.2)]; S['ooh']=[fade(crowd('h/crowd_ooh_1.ogg',.1,2.4,.6),.02,.8),fade(crowd('h/crowd_ooh_2.ogg',.25,2.6,.55),.02,.8)]
y=hp(load('v1a/crowd_cheering_loop.ogg'),140); L=int(9*SR);X=int(1.5*SR);a0=int(2*SR); a=y[a0:a0+L+X].copy()
w=np.linspace(0,1,X); a[:X]=a[:X]*np.sqrt(w)+a[L:L+X]*np.sqrt(1-w); bed=a[:L]; bed=bed/np.sqrt((bed**2).mean())*.12
if __name__=='__main__':
    out='/home/user/magnar3/data/'; tmp='/home/user/snd/w/'
    # one strip: a click first, so the game can measure how much silence a phone's decoder added
    strip=[np.zeros(int(.3*SR))]; strip[0][int(.02*SR)]=.99; strip[0][int(.02*SR)+1]=-.99; at=.3; idx={}
    for k,l in S.items():
        idx[k]=[]
        for x in l: idx[k].append([round(at,4),round(len(x)/SR,3)]); strip+= [x,np.zeros(int(.04*SR))]; at+=len(x)/SR+.04; r=round(at*SR)/SR; at=sum(len(q) for q in strip)/SR
    bedpad=np.concatenate([bed[-4410:],bed,bed[:4410]]); idx['_bed']=[[round(at+.1,4),round(len(bed)/SR,4)]]; strip.append(bedpad); at+=len(bedpad)/SR
    z=np.concatenate(strip).astype(np.float32); z.tofile(tmp+'fx.f32'); json.dump(idx,open(out+'fx.json','w'))
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i',tmp+'fx.f32','-c:a','libmp3lame','-b:a','96k',out+'fx.mp3'])
    print('strip %.1fs  %d KB'%(at,os.path.getsize(out+'fx.mp3')//1024), {k:len(v) for k,v in idx.items()})
