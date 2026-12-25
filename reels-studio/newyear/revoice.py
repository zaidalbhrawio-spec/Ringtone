"""25 Dec language fix: swap in the fully vowelled takes, keep the rendered shot lengths. Text -> takes in vo/takes_v2.json."""
import json, subprocess, wave
VD = '/tmp/lk/ny'; HERE = __file__.rsplit('/', 1)[0]; P = json.load(open(HERE + '/vo/plan.json'))
NEW = {0: ('l0_0a', 1.0), 2: ('l2_0a', 1.03), 3: ('ln3_0b', 1.15), 4: ('ln4_0a', 1.05), 5: ('l5_0b', 1.0)}
def wdur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
for i, (t, tempo) in NEW.items():
    out = f'{VD}/vo/t{i:02d}.wav'; tr = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{HERE}/vo/{t}.mp3', '-af', f'{tr}{tr}silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-40dB,atempo={tempo},loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-ac', '1', out], check=True)
    P['durs'][i] = wdur(out)
P['starts'][0], P['starts'][3], P['starts'][4], P['starts'][5] = 0.4, 11.62, 15.1, 17.3
for i in range(6): print(i, round(P['durs'][i], 2), 'free after', round(P['starts'][i + 1] - P['starts'][i] - P['durs'][i], 2))
json.dump(P, open(VD + '/plan.json', 'w'))
