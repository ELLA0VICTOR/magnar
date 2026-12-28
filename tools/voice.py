# The announcer: cuts the lines out of the three recordings and puts them on one strip. Made with ElevenLabs, voice "Atlas - The Epic Voice" (see CREDITS.md).
import subprocess, json, sys, numpy as np
D = sys.argv[1] + '/'; SR = 44100
A = [('korr', .06, 1.45), ('sefa', 1.70, 2.98), ('kesh', 3.28, 4.46), ('vara', 4.86, 5.98)]
B = [('ready', .20, 1.30), ('fight', 1.78, 2.95), ('flawless', 5.80, 7.40), ('perfect', 7.90, 9.60), ('time', 11.80, 13.10), ('belt', 13.46, 15.10), ('choose', 15.62, 17.20), ('versus', 17.78, 18.72)]
C = [('finish_him', .10, 1.40), ('finish_her', 2.25, 3.56), ('obliterated', 4.94, 6.80), ('korr_wins', 10.20, 12.40), ('sefa_wins', 13.18, 15.38), ('kesh_wins', 16.18, 18.16), ('vara_wins', 18.98, 21.00)]
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', D + f, '-af', 'highpass=f=45,equalizer=f=110:t=q:w=1:g=4,equalizer=f=3000:t=q:w=1:g=2.5,acompressor=threshold=-20dB:ratio=4:attack=4:release=90:makeup=3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
out, cuts, at = [np.zeros(int(.1 * SR), 'f4')], {}, .1
for f, L in (('a.mp3', A), ('b.mp3', B), ('c.mp3', C)):
    x = load(f); print(f, len(x) / SR)
    for name, a, z in L:
        y = x[int(a * SR):int(z * SR)].copy(); m = np.abs(y).max(); env = np.convolve(np.abs(y), np.ones(441) / 441, 'same'); on = np.where(env > m * .03)[0]; i, j = max(0, on[0] - 600), min(len(y), on[-1] + 2600); y = y[i:j]; n = 300; y[:n] *= np.linspace(0, 1, n); y[-1800:] *= np.linspace(1, 0, 1800); y *= .92 / np.abs(y).max()
        cuts[name] = [round(at, 4), round(len(y) / SR, 3)]; print(name, cuts[name]); out += [y, np.zeros(int(.12 * SR), 'f4')]; at += len(y) / SR + .12
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-b:a', '80k', 'data/voice.mp3'], input=np.concatenate(out).tobytes()); json.dump(cuts, open('data/voice.json', 'w'))
