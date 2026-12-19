"""Generate (cached) ElevenLabs Allan v3 VO for every beat. Key from XI_API_KEY env. Prints durations."""
import os, sys, json, subprocess, urllib.request
from scripts import R, END
VOICE, MODEL = "LBWTcQo7Ie6Rzp2s8Xff", "eleven_v3"
D = "/tmp/b9vo"
def path(name, i): return f"{D}/{name}/{i}.mp3"
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def gen(text, mp3):
    if os.path.exists(mp3) and open(mp3 + ".txt").read() == text: return
    body = {"text": text, "model_id": MODEL, "language_code": "ar", "voice_settings": {"stability": 0.5}}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": os.environ["XI_API_KEY"], "Content-Type": "application/json"})
    open(mp3, "wb").write(urllib.request.urlopen(req).read()); open(mp3 + ".txt", "w").write(text)
if __name__ == "__main__":
    names = sys.argv[1:] or list(R)
    for n in names:
        os.makedirs(f"{D}/{n}", exist_ok=True)
        beats = R[n] + [END]
        for i, (v, _) in enumerate(beats): gen(v, path(n, i))
        ds = [dur(path(n, i)) for i in range(len(beats))]
        print(n, [round(x, 2) for x in ds], round(sum(ds), 1))
