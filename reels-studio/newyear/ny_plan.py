"""Trim the picked Allan takes, time them, write /tmp/lk/ny/plan.json (shots, countdown frames)."""
import json, re, subprocess, wave
FPS = 24; VD = '/tmp/lk/ny'; SRC = '/tmp/ny/vo/cand'
TAKE = ['l0_1', 'l1_0', 'l2_0', 'l3_0', 'l4_0', 'l5_0', 'l6_1']
def wdur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
durs = []
for i, t in enumerate(TAKE):
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "atempo=%s,loudnorm=I=-16:TP=-1.5" % (1.12 if i in (3,) else 1.05))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{SRC}/{t}_eleven_v3.mp3', '-af', af, '-ar', '44100', '-ac', '1', f'{VD}/vo/t{i:02d}.wav'], check=True)
    durs.append(wdur(f'{VD}/vo/t{i:02d}.wav'))
log = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{VD}/vo/t01.wav', '-af', 'silencedetect=n=-32dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
on = [0.0] + [float(x) for x in re.findall(r'silence_end: ([\d.]+)', log) if float(x) < durs[1] - 0.15]
assert len(on) == 5, on
st = [0.2]; st.append(st[0] + durs[0] + 0.22)          # hook, then countdown
zero = st[1] + durs[1] + 0.02; st.append(zero + 1.75)   # party beat
for i in (2, 3, 4): st.append(st[i] + durs[i] + 0.32)
st.append(st[5] + durs[5] + 0.6); end = st[6] + durs[6] + 1.7
edges = [0, st[1] - 0.08, zero, st[2] - 0.12, st[3] - 0.12, st[4] - 0.12, st[5] - 0.12, st[6] - 0.15]
names = ['NY_HOOK', 'NY_COUNT', 'NY_ZERO', 'NY_SHOUT', 'S5', 'S5b', 'NY_CALM']
f = [round(e * FPS) for e in edges]; shots = [(n, f[i + 1] - f[i]) for i, n in enumerate(names)]
count = [1 if k == 0 else round((st[1] + o) * FPS) - f[1] + 1 for k, o in enumerate(on)]
json.dump(dict(starts=st, durs=durs, end=end, shots=shots, count=count, onsets=on), open(VD + '/plan.json', 'w'))
json.dump(shots, open(VD + '/shots.json', 'w')); json.dump(count, open(VD + '/count.json', 'w'))
print(shots, sum(n for _, n in shots), 'frames', count, round(end, 1), 's')
