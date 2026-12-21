import json, os, sys, urllib.request, subprocess, re, difflib
sys.path.insert(0, '/tmp/s7/py'); from cfg import R
KEY = os.environ['XI_API_KEY']
def tts(text, path, model='eleven_v3'):
    body = json.dumps({"text": text, "model_id": model, "voice_settings": {"stability": 0.5, "similarity_boost": 0.8}}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/text-to-speech/LBWTcQo7Ie6Rzp2s8Xff?output_format=mp3_44100_128", data=body, headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    open(path, 'wb').write(urllib.request.urlopen(req, timeout=120).read())
def stt(path):
    r = subprocess.run(['curl', '-s', '-X', 'POST', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: '+KEY, '-F', 'model_id=scribe_v1', '-F', 'language_code=ara', '-F', 'file=@'+path], capture_output=True, text=True)
    try: return json.loads(r.stdout).get('text', '')
    except Exception: return '?'
def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0670ـ]', '', s); s = re.sub(r'[^\u0621-\u064A0-9 ]', ' ', s)
    return ' '.join(s.replace('أ', 'ا').replace('إ', 'ا').replace('ة', 'ه').replace('ى', 'ي').split())
if __name__=="__main__":
     for k in (sys.argv[1:] or R):
        d = f'/tmp/s7/r/{k}/vo'; os.makedirs(d, exist_ok=True)
        for i, (t, plain, _) in enumerate(R[k]['lines']):
            mp = f'{d}/l{i}.mp3'; wav = f'{d}/t{i:02d}.wav'
            if not os.path.exists(mp): tts(t, mp)
            if not os.path.exists(wav):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp, '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-ac', '1', '-ar', '44100', wav], check=True)
            tr = stt(mp); sc = difflib.SequenceMatcher(None, norm(tr), norm(t)).ratio()
            print(k, i, round(sc, 2), '|', tr, flush=True)
