# Cuts three loops out of "Simulacra" by Scott Buckley (CC BY 4.0): menu, fight and last stand. Each seam is lined up on the beat and blended.
import subprocess,json,os,numpy as np
from scipy.signal import butter,sosfiltfilt
SR=44100; SRC='/home/user/snd/mus/simulacra_full.mp3'; OUT='/home/user/magnar3/data/'
z=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',SRC,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
m=z.mean(1); env=np.abs(m); n=220; e=np.convolve(env,np.ones(n)/n,'same')[::44]; d=np.maximum(np.diff(e,prepend=e[0]),0); f=SR/44
def align(a,b,w=6.,r=.05):  # best small shift of b so the hits after a match the hits after b
    A=d[int(a*f):int((a+w)*f)]; best=(-1,0)
    for s in range(int(-r*f),int(r*f)+1):
        i=int(b*f)+s; B=d[i:i+len(A)]
        if len(B)<len(A): continue
        c=(A*B).sum()/np.sqrt((A**2).sum()*(B**2).sum()); best=max(best,(c,s))
    return b+best[1]/f,best[0]
def make(name,a,b,lead,rate,xf=.12,tail=.25):
    b2,c=align(a,b); A=int(a*SR);B=int(b2*SR);X=int(xf*SR);T=int(tail*SR);L0=int((a-lead)*SR)
    y=z[L0:B+T].copy(); e0=B-L0; w=np.linspace(0,1,X)[:,None]
    # the last moments before the seam turn into the moments before the loop start, then the start itself follows
    y[e0-X:e0]=y[e0-X:e0]*np.sqrt(1-w)+z[A-X:A]*np.sqrt(w); y[e0:e0+T]=z[A:A+T]
    k=int(.02*SR); y[:k]*=np.linspace(0,1,k)[:,None]
    rms=np.sqrt((y**2).mean()); y*=.126/rms; pk=np.abs(y).max(); 
    if pk>.95: y=np.where(np.abs(y)>.7,np.sign(y)*(.7+.25*np.tanh((np.abs(y)-.7)/.25)),y)
    y.astype(np.float32).tofile('/home/user/snd/w/m.f32')
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','/home/user/snd/w/m.f32','-c:a','libmp3lame','-b:a',rate,'-joint_stereo','1',OUT+name+'.mp3'])
    r=dict(start=round(lead,4),end=round(lead+b2-a,4)); print(name,'seam match %.2f'%c,'shift %.1f ms'%((b2-b)*1000),r,'%.1fs'%(len(y)/SR),os.path.getsize(OUT+name+'.mp3')//1024,'KB pk %.2f'%pk); return r
J={'mus_menu':make('mus_menu',4.987,30.967,3.0,'96k'),'mus_fight':make('mus_fight',61.587,150.661,11.14,'112k'),'mus_last':make('mus_last',197.054,223.034,.93,'112k')}
json.dump(J,open(OUT+'music.json','w'))
