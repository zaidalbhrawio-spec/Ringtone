"""VO (ElevenLabs Allan v3) -> /tmp/lk/<R>/vo/tNN.wav, then timing -> shots.json. usage: prep.py R..."""
import os, sys, json, subprocess, urllib.request, wave
from reels import R, END
FPS = 24
def tts(text, mp3):
    if os.path.exists(mp3) and open(mp3 + '.txt').read() == text: return
    body = json.dumps({"text": text, "model_id": "eleven_v3", "language_code": "ar", "voice_settings": {"stability": 0.5, "similarity_boost": 0.75}}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/LBWTcQo7Ie6Rzp2s8Xff?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": os.environ["XI_API_KEY"], "Content-Type": "application/json"})
    open(mp3, 'wb').write(urllib.request.urlopen(req, timeout=120).read()); open(mp3 + '.txt', 'w').write(text)
def wdur(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()
for name in sys.argv[1:]:
    VD = f'/tmp/lk/{name}'; os.makedirs(VD + '/vo', exist_ok=True)
    lines = R[name]['lines'] + [END]
    for i, (vo, cap, key, sh) in enumerate(lines):
        mp3 = f'{VD}/vo/l{i:02d}.mp3'; tts(vo, mp3)
        af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
              "atempo=1.05,loudnorm=I=-16:TP=-1.5")
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-af', af, '-ar', '44100', '-ac', '1', f'{VD}/vo/t{i:02d}.wav'], check=True)
    durs = [wdur(f'{VD}/vo/t{i:02d}.wav') for i in range(len(lines))]
    starts = [0.35]
    for i in range(len(lines) - 1): starts.append(starts[-1] + durs[i] + (0.4 if i < len(lines) - 2 else 0.7))
    end = starts[-1] + durs[-1] + 1.6
    cut = lambda x: round(x * FPS); shots = []
    for i, (_, _, _, grp) in enumerate(lines[:-1]):
        a = 0 if i == 0 else starts[i] - 0.15; b = starts[i + 1] - 0.15
        if len(grp) == 1: shots.append((grp[0], cut(b) - cut(a)))
        else:
            m = a + (b - a) * 0.45; shots += [(grp[0], cut(m) - cut(a)), (grp[1], cut(b) - cut(m))]
    json.dump(dict(starts=starts, durs=durs, end=end, shots=shots), open(VD + '/plan.json', 'w'))
    json.dump(shots, open(VD + '/shots.json', 'w'))
    print(name, round(end, 1), 's', [round(d, 2) for d in durs], sum(n for _, n in shots), 'frames')
