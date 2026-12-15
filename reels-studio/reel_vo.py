"""Add ElevenLabs VO to an existing reel. usage: reel_vo.py spec.json  (spec: video,out,lines[[t,text]])"""
import sys, json, os, subprocess, urllib.request
VOICE, MODEL = "LBWTcQo7Ie6Rzp2s8Xff", "eleven_v3"
spec = json.load(open(sys.argv[1])); K = spec.get("stretch", 1.0); name = os.path.splitext(os.path.basename(spec["out"]))[0]
wd = f"/tmp/vo/clips/{name}"; os.makedirs(wd, exist_ok=True)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
starts, files = [], []
prev_end = 0
for i, (t, text) in enumerate(spec["lines"]):
    mp3 = f"{wd}/l{i}.mp3"
    if not os.path.exists(mp3) or open(mp3 + ".txt").read() != text if os.path.exists(mp3 + ".txt") else True:
        body = {"text": text, "model_id": MODEL, "language_code": "ar", "voice_settings": {"stability": 0.5}}
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}?output_format=mp3_44100_128",
            data=json.dumps(body).encode(), headers={"xi-api-key": os.environ["XI_API_KEY"], "Content-Type": "application/json"})
        open(mp3, "wb").write(urllib.request.urlopen(req).read()); open(mp3 + ".txt", "w").write(text)
    s = max(t * K, prev_end + 0.15); d = dur(mp3); prev_end = s + d
    starts.append(s); files.append(mp3); print(f"line {i}: {s:.2f}-{prev_end:.2f}  {text}")
vd = dur(spec["video"]) * K; total = max(vd, prev_end + 0.6); pad = total - vd
inputs = ["-i", spec["video"]]; flt = []
for i, f in enumerate(files):
    inputs += ["-i", f]; flt.append(f"[{i+1}:a]loudnorm=I=-15:TP=-1.5,aresample=44100,adelay={int(starts[i]*1000)}:all=1[v{i}]")
vo = "".join(f"[v{i}]" for i in range(len(files)))
flt.append(f"{vo}amix=inputs={len(files)}:normalize=0[vo]")
flt.append(f"[0:a]atempo={1/K:.4f},aresample=44100,apad,atrim=0:{total},volume={spec.get('bed',0.35)}[bed]")
flt.append("[bed][vo]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
flt.append(f"[0:v]setpts={K}*PTS,tpad=stop_mode=clone:stop_duration={pad:.2f}[v]")
subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-filter_complex",";".join(flt),"-map","[v]","-map","[a]",
    "-c:v","libx264","-crf","22","-preset","medium","-pix_fmt","yuv420p","-maxrate","9M","-bufsize","18M","-c:a","aac","-b:a","192k","-t",f"{total:.2f}",spec["out"]], check=True)
print("wrote", spec["out"], f"{total:.1f}s (video {vd:.1f}s, padded {pad:.1f}s)")
