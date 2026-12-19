"""Arabic voice-over with ElevenLabs. The API key is read from the XI_API_KEY env var (never commit it).
Usage: XI_API_KEY=... python3 tts_eleven.py <voice_id> <out_dir> "line 1" "line 2" ...
Writes out_dir/vof0.wav, vof1.wav ... (44.1 kHz mono, loudness-normalised) ready for the reel scripts.
Jordanian voices tried (Dec 2026): Allan LBWTcQo7Ie6Rzp2s8Xff (deep narrator), Mohammad Zain yj98XMKoIiQ9r3DGZiml (warm),
Ahmed Awad uy0zyAjP5B3MD4nsjeuF (ad). Model eleven_multilingual_v2; eleven_v3 also works."""
import os, sys, json, subprocess, tempfile, urllib.request
def tts(voice, text, mp3, model="eleven_multilingual_v2"):
    body = {"text": text, "model_id": model, "language_code": "ar"}
    if model != "eleven_v3":
        body["voice_settings"] = {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "speed": 1.0}
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": os.environ["XI_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r: open(mp3, "wb").write(r.read())
if __name__ == "__main__":
    voice, out, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    for i, line in enumerate(lines):
        mp3 = os.path.join(tempfile.gettempdir(), f"eleven_{i}.mp3"); tts(voice, line, mp3)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", "loudnorm=I=-16:TP=-1.5,aresample=44100",
                        "-ac", "1", "-c:a", "pcm_s16le", f"{out}/vof{i}.wav"], check=True)
        print("wrote", f"{out}/vof{i}.wav")
