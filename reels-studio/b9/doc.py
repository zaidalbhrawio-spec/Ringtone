"""Batch 09 renderer: cinematic documentary owner reels timed to the real Allan (voice D) VO.
usage: python3 b9/doc.py r32_review [t1 t2 ...]   (times -> preview PNGs in /tmp)
Timing comes from the VO clip lengths (b9/vo.py), so voice and captions never drift."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "styles")); sys.path.insert(0, HERE)
from b8_common import *          # noqa  (say, endcard, common helpers)
from scripts import R, END
import scenes

GAP, T0, TEMPO = 0.28, 0.12, 1.06
VOD = "/tmp/b9vo"
ys, xs = np.mgrid[0:H, 0:W]
VIG = np.clip(1 - (((xs - W / 2) / (W * 0.75)) ** 2 + ((ys - H / 2) / (H * 0.62)) ** 2), 0, 1)[..., None].astype(np.float32)
g = np.linspace(0, 1, H)[:, None, None]
BASE = np.broadcast_to(np.array((30, 80, 80), np.float32) * (1 - g) + np.array((8, 26, 28), np.float32) * g, (H, W, 3)).astype(np.uint8)

def load_vo(name, i):
    f = f"{VOD}/{name}/{i}.mp3"
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,"
          f"areverse,atempo={TEMPO},loudnorm=I=-15:TP=-1.5,aresample={SR}")
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "1", "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32).astype(np.float64)

class Reel:
    def __init__(self, name):
        self.name = name; self.beats = R[name] + [END]
        self.vo = [load_vo(name, i) for i in range(len(self.beats))]
        self.st, self.en = [], []; t = T0
        for v in self.vo:
            d = len(v) / SR; self.st.append(t); self.en.append(t + d); t += d + (GAP if len(self.st) < 3 else 0.75)
        self.end0 = self.st[-1] - 0.1            # endcard starts just before the last VO line
        self.dur = self.en[-1] + 0.9
        self.cuts = self.st[1:-1] + [self.end0]
        self.fns = getattr(scenes, name)
    def frame(self, t):
        if t >= self.end0:
            im = endcard(t, t - self.end0)
            return im
        k = max(i for i in range(3) if t >= (self.st[i] if i else 0))
        a0 = self.st[k] if k else 0; a1 = self.st[k + 1] if k < 2 else self.end0
        u = prog(t, a0, a1)
        im = Image.fromarray(BASE).convert("RGBA"); lay = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(lay)
        self.fns[k](lay, d, u, t - a0, a1 - a0)
        im.alpha_composite(lay)
        z = 1 + 0.06 * u; cw, ch = int(W / z), int(H / z)
        im = im.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.BICUBIC)
        arr = np.asarray(im.convert("RGB"), np.float32) * (0.45 + 0.55 * VIG)
        dist = min([abs(t - c) for c in self.cuts]); fade = min(1, dist / 0.16)
        if t < 0.15: fade = min(fade, t / 0.15)
        arr *= 0.12 + 0.88 * fade
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
        for i in range(3):
            if (self.st[i] - 0.05) <= t < (self.st[i + 1] if i < 2 else self.end0) - 0.05:
                say(im, t, self.st[i] - 0.05, self.en[i] + 0.55, self.beats[i][1], y=700, size=80)
        dd = ImageDraw.Draw(im); dd.rectangle([0, 0, W, 90], fill=(0, 0, 0)); dd.rectangle([0, H - 90, W, H], fill=(0, 0, 0))
        return grain(im, 11, t)
    def audio(self):
        b = buf(self.dur + 0.5)
        chords = ((50, 57, 60), (48, 55, 60), (45, 52, 57), (47, 54, 59))
        for k in range(int(self.end0 / 2.0) + 1): add(b, pad(chords[k % 4], 2.3, 0.05), k * 2.0)
        for k in range(int(self.end0 / 0.75)): add(b, sine(55, 0.4, 0.14, 0.35), k * 0.75)
        for c in self.cuts[:-1]: add(b, whoosh(0.5, 0.16), c - 0.25)
        add(b, chime(0.55), self.st[2] - 0.05)             # the رنّة moment
        add(b, chime(0.45), self.end0 + 0.05); music(b, self.end0, self.dur, 110, amp=0.35)
        b = b / max(1e-6, np.max(np.abs(b))) * 0.22
        for i, v in enumerate(self.vo): add(b, v * 0.95, self.st[i])
        return b

def run(name, times):
    r = Reel(name)
    if times:
        for a in times: r.frame(float(a)).convert("RGB").save(f"/tmp/{name}_{a}.png")
        print(name, "dur", round(r.dur, 2), "starts", [round(x, 2) for x in r.st]); return
    out = "/tmp/b9out"; os.makedirs(out, exist_ok=True)
    wav = f"/tmp/{name}.wav"; write_wav(wav, r.audio())
    raw = f"/tmp/{name}_raw.mp4"; render_img(raw, r.dur, r.frame, wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "libx264", "-crf", "23", "-preset", "medium", "-tune", "grain",
                    "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", f"{out}/{name}.mp4"], check=True)
    print("wrote", f"{out}/{name}.mp4", round(r.dur, 1), "s")

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
