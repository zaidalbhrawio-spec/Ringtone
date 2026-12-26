import sys, wave, numpy as np
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import lib
from scipy.signal import butter, sosfilt
from tl import *
SR = 44100; N = int(END*SR); T = np.arange(N)/SR; rng = np.random.default_rng(1)
rd = lambda p: np.frombuffer(wave.open(p).readframes(-1), np.int16)/32768
f = lambda x, fc, kind='low': sosfilt(butter(2, fc, kind, fs=SR, output='sos'), x)
def win(a, b, fi=.5, fo=.5): return np.clip((T-a)/fi, 0, 1)*np.clip((b-T)/fo, 0, 1)
def add(b, s, t, g=1.):
    i = int(t*SR); s = s[:max(0, N-i)]; b[i:i+len(s)] += s*g
mus = np.zeros(N+SR*3)
warm = ((57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)); lib.music(mus, 0, END, bpm=84, chords=warm, amp=1, drums=False); mus = mus[:N]
hot = win(-1, 3.8, .1, 1.2)*.7+win(7.0, 9.9, .4, .6)*.7+win(16.0, END+.2, .5, 1.4)   # music lives where things are hot
bed = mus*hot+f(mus, 380)*(1-np.clip(hot, 0, 1))*.8
beat = np.zeros(N); b0 = 60/84
for k in range(int((CUT[6]-20.3)/b0)): add(beat, lib.kick(.35), 20.3+k*b0); add(beat, lib.hat(.05), 20.3+(k+.5)*b0)
wind = f(f(rng.normal(0, 1, N), 900), 250, 'high')*(.6+.4*np.sin(T*1.3)); cold = win(3.7, 7.0, 1.2, .3)+win(9.9, 15.9, .8, .4)
drone = (np.sin(2*np.pi*55*T)+.5*np.sin(2*np.pi*58.3*T))*.05
fx = wind*.05*cold+drone*cold
def fall(d, a, b_):
    n = int(d*SR); u = np.arange(n)/n; return np.sin(2*np.pi*np.cumsum(a*(b_/a)**u)/SR)*np.sin(np.pi*u)**.7
add(fx, fall(1.6, 620, 120), 3.75, .07); add(fx, fall(1.1, 620, 120), ST[2]+2.7, .07); add(fx, fall(1.6, 200, 480), 22.2, .05)
for c in CUT[1:6]: add(fx, lib.tick(.10, 1700), c)
for k in range(9): add(fx, lib.tick(.035, 2400-k*110), 3.85+k*.15)
add(fx, lib.pop(.18), ST[3]+3.0); add(fx, lib.pop(.15), 5.75); add(fx, lib.chime(.42), DING); add(fx, lib.chime(.25), CUT[6]+.1)
steps = np.zeros(N)
for k in range(10): add(steps, f(lib.kick(.25), 500), CUT[5]+k*.29)
vo = np.zeros(N)
for p, s in zip(FILES, ST):
    x = rd(p); x = x/np.sqrt(np.mean(x[np.abs(x) > .02]**2))*.13; add(vo, x, s)
env = np.clip(f(np.abs(vo), 5)*14, 0, 1); duck = 1-.55*env
mix = vo+(bed*1.2+beat*.5)*duck+(fx+steps*.5)*(1-.25*env); mix *= np.clip((END-T)/.7, 0, 1)
print('peak', np.abs(mix).max(), 'vo rms/bed rms', np.sqrt(np.mean(vo**2)), np.sqrt(np.mean((bed*.55)**2)), 'vo ends', [round(s+len(rd(p))/SR, 2) for p, s in zip(FILES, ST)])
mix = np.tanh(mix*1.1); w = wave.open('/tmp/w/mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix/np.abs(mix).max()*.95*32767).astype(np.int16)); w.close()
