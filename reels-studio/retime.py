"""Per-line retime: video segment between spec times is stretched so each VO line starts on its scene. Uses cached clips."""
import sys, json, os, subprocess
spec = json.load(open(sys.argv[1])); name = os.path.splitext(os.path.basename(spec["out"]))[0]
wd = f"/tmp/vo/clips/{name}"
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
vd = dur(spec["video"]); T = [t for t, _ in spec["lines"]]; files = [f"{wd}/l{i}.mp3" for i in range(len(T))]
D = [dur(f) for f in files]
S = []; end = 0
for i, t in enumerate(T):
    s = max(t, end + 0.2) if i else t; S.append(s); end = s + D[i]
bounds_src = [0] + T + [vd]
last_out = max(vd - T[-1], D[-1] + 0.7)
bounds_out = [0] + S + [S[-1] + last_out]
segs = []; flt = []
for j in range(len(bounds_src) - 1):
    a, b = bounds_src[j], bounds_src[j + 1]; oa, ob = bounds_out[j], bounds_out[j + 1]
    if b - a < 0.02: continue
    k = (ob - oa) / (b - a)
    tempo = 1 / k; chain = []
    while tempo < 0.5: chain.append("atempo=0.5"); tempo /= 0.5
    chain.append(f"atempo={tempo:.4f}")
    n = len(segs)
    flt.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)*{k:.4f}[v{n}]")
    flt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,{','.join(chain)}[b{n}]")
    segs.append(n); print(f"seg {a:.2f}-{b:.2f} -> {oa:.2f}-{ob:.2f} x{k:.2f}")
total = bounds_out[-1]
flt.append("".join(f"[v{n}]" for n in segs) + f"concat=n={len(segs)}:v=1:a=0[vv]")
flt.append("".join(f"[b{n}]" for n in segs) + f"concat=n={len(segs)}:v=0:a=1,aresample=44100,volume={spec.get('bed',0.35)}[bed]")
inputs = ["-i", spec["video"]]
for i, f in enumerate(files):
    inputs += ["-i", f]; flt.append(f"[{i+1}:a]loudnorm=I=-15:TP=-1.5,aresample=44100,adelay={int(S[i]*1000)}:all=1[o{i}]")
flt.append("".join(f"[o{i}]" for i in range(len(files))) + f"amix=inputs={len(files)}:normalize=0[vo]")
flt.append("[bed][vo]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.95[a]")
subprocess.run(["ffmpeg","-v","error","-y",*inputs,"-filter_complex",";".join(flt),"-map","[vv]","-map","[a]","-r","30",
    "-c:v","libx264","-crf","22","-preset","medium","-pix_fmt","yuv420p","-maxrate","9M","-bufsize","18M","-c:a","aac","-b:a","192k","-t",f"{total:.2f}",spec["out"]], check=True)
print("wrote", spec["out"], f"{total:.2f}s; VO starts", [round(s,2) for s in S])
