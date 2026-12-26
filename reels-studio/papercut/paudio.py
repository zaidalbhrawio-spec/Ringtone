import sys, wave, numpy as np
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import lib
from scipy.signal import butter, sosfilt
from ptl import *
SR = 44100; N = int(END*SR); T = np.arange(N)/SR; rng = np.random.default_rng(2)
rd = lambda p: np.frombuffer(wave.open(p).readframes(-1), np.int16)/32768
f = lambda x, fc, k='low': sosfilt(butter(2, fc, k, fs=SR, output='sos'), x)
def win(a, b, fi=.5, fo=.5): return np.clip((T-a)/fi, 0, 1)*np.clip((b-T)/fo, 0, 1)
def add(b, s, t, g=1.):
    i = int(t*SR); s = s[:max(0, N-i)]; b[i:i+len(s)] += s*g
def rustle(d, g=.2, lo=900, hi=6000):                       # a sheet of paper moving
    n = int(d*SR); e = np.sin(np.pi*np.linspace(0, 1, n))**1.4*(.55+.45*np.clip(np.interp(np.arange(n), np.linspace(0, n, 26), rng.uniform(0, 1.2, 26)), 0, 1)); return f(f(rng.normal(0, 1, n), hi), lo, 'high')*e*g
ch = ((60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)); m = np.zeros(N+3*SR); lib.music(m, 0, END, bpm=96, chords=ch, amp=1, drums=False, mel=[12, 7, 16, 7, 12, 19, 16, 7]); m = m[:N]
hot = win(-1, 4.6, .1, 1.2)+win(DING-.1, END+.3, .5, 1.2); hot = np.clip(hot, 0, 1); bed = m*hot+f(m, 420)*(1-hot)*.8
beat = np.zeros(N); b0 = 60/96
for k in range(int((CUT[6]-CUT[4])/b0)): add(beat, lib.kick(.3), CUT[4]+k*b0); add(beat, lib.hat(.06), CUT[4]+(k+.5)*b0)
fx = np.zeros(N)
add(fx, rustle(.7, .09), .02)
for c in CUT[1:6]+SUB[1:]+[CUT[6]]: add(fx, rustle(.38, .16), c-.02)
add(fx, rustle(1.5, .06, 500, 3000), ST[1]+.3); add(fx, rustle(.8, .07), ST[3]+1.9); add(fx, lib.tick(.2, 1200), 6.85); add(fx, lib.tick(.14, 900), SUB[2]+.9)
for t in (ST[3]+1.05, ST[3]+2.75, ST[7]+.6): add(fx, lib.pop(.14), t)
add(fx, lib.chime(.42), DING); add(fx, lib.chime(.22), CUT[6]+.2)
for k in range(9): add(fx, lib.tick(.06, 700), CUT[5]+.15+k*.3)
vo = np.zeros(N)
for p, s in zip(FILES, ST): x = rd(p); add(vo, x/np.sqrt(np.mean(x[np.abs(x) > .02]**2))*.13, s)
env = np.clip(f(np.abs(vo), 5)*14, 0, 1); mix = (vo+(bed*1.2+beat*.5)*(1-.55*env)+fx*(1-.25*env))*np.clip((END-T)/.7, 0, 1); mix = np.tanh(mix*1.1)
print('vo ends', [round(s+len(rd(p))/SR, 2) for p, s in zip(FILES, ST)])
w = wave.open('/tmp/w/p/mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix/np.abs(mix).max()*.95*32767).astype(np.int16)); w.close()
