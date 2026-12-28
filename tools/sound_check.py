# Checks the finished strip after the MP3 step: onset, length, loudness, share of sound a small speaker can play, and how "note-like" it is.
import json,subprocess,numpy as np,sys
from scipy.signal import butter,sosfilt
SR=44100; D='/home/user/magnar3/data/'
z=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'fx.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
idx=json.load(open(D+'fx.json')); click=int(np.argmax(np.abs(z[:int(.2*SR)]))); off=click/SR-.02; print('decoder shift %.1f ms, peak %.2f'%(off*1000,np.abs(z).max()))
for k,l in idx.items():
    r=[]
    for a,d in l:
        x=z[int((a+off)*SR):int((a+off+d)*SR)]; xx=sosfilt(butter(4,220/(SR/2),'high',output='sos'),x); e=np.abs(x); on=np.argmax(e>e.max()*.4)/SR*1000
        S=np.abs(np.fft.rfft(x*np.hanning(len(x)),65536))**2; f=np.fft.rfftfreq(65536,1/SR); small=S[f>220].sum()/S.sum(); p=np.argmax(S*(f>220)); tone=S[max(0,p-12):p+13].sum()/S.sum()
        n=int(.05*SR); q=np.convolve(xx**2,np.ones(n)/n,'same'); loud=10*np.log10(q.max()+1e-9)
        r.append('%3dms %.2fs pk%.2f %5.1fdB hi%2d%% t%.2f'%(on,d,e.max(),loud,small*100,tone))
    print('%-10s'%k[:10],' | '.join(r))
