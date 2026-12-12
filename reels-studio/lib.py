import math, os, subprocess, wave
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, S, FPS = 1080, 1920, 2, 30
# Official Ranneh palette: Deep Teal #004646, Electric Lime #D6FF00, Teal Grey #2A6B6B, Light Grey #F5F7F6, Charcoal #1A1A1A
TEAL = (0, 70, 70); LIME = (214, 255, 0); TEAL_G = (42, 107, 107); LIGHT = (245, 247, 246); CHARCOAL = (26, 26, 26)
OLIVE = TEAL; OLIVE_D = TEAL_G; IVORY = LIGHT; SAND = (208, 222, 220)
CLAY = (196, 170, 135); SAGE = (222, 236, 233); CHAR = CHARCOAL; WHITE = (255, 255, 255)
COLD = (150, 170, 185); RED = (190, 80, 60); SKIN = [(224, 182, 146), (198, 150, 110), (170, 120, 85), (236, 200, 168)]

_fonts = {}
_imgs = {}
def brand(name, w):
    k = (name, int(w))
    if k not in _imgs:
        im = Image.open(f"{HERE}/brand/{name}.png").convert("RGBA")
        h = int(im.height * w / im.width)
        _imgs[k] = im.resize((int(w * S), int(h * S)), Image.LANCZOS)
    return _imgs[k]
def font(size, w=800):
    k = (size, w)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(f"{HERE}/fonts/Tajawal-{w}.ttf", int(size * S), layout_engine=ImageFont.Layout.RAQM)
    return _fonts[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return 3 * x * x - 2 * x * x * x
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(c1, c2, a):
    a = clamp(a); return tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3))
def lerp(a, b, x): return a + (b - a) * x

class C:
    def __init__(self, bg=IVORY):
        self.bg = bg
        self.im = Image.new("RGB", (W * S, H * S), bg)
        self.d = ImageDraw.Draw(self.im)
    def rect(self, x, y, w, h, fill, r=0, outline=None, width=0):
        b = [x * S, y * S, (x + w) * S, (y + h) * S]
        if r: self.d.rounded_rectangle(b, int(r * S), fill=fill, outline=outline, width=int(width * S))
        else: self.d.rectangle(b, fill=fill, outline=outline, width=int(width * S))
    def circle(self, x, y, r, fill=None, outline=None, width=0):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill, outline=outline, width=int(width * S))
    def ellipse(self, x, y, rx, ry, fill=None, outline=None, width=0):
        self.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=fill, outline=outline, width=int(width * S))
    def arc(self, x, y, r, a0, a1, fill, width):
        self.d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], a0, a1, fill=fill, width=int(width * S))
    def poly(self, pts, fill=None, outline=None):
        self.d.polygon([(px * S, py * S) for px, py in pts], fill=fill, outline=outline)
    def line(self, pts, fill, width):
        self.d.line([(px * S, py * S) for px, py in pts], fill=fill, width=int(width * S), joint="curve")
    def text(self, x, y, s, size=80, color=CHAR, w=800, anchor="mm", spacing=1.25):
        f = font(size, w)
        lines = s.split("\n")
        lh = size * spacing
        y0 = y - lh * (len(lines) - 1) / 2 if anchor[1] == "m" else y
        for i, ln in enumerate(lines):
            self.d.text((x * S, (y0 + i * lh) * S), ln, font=f, fill=color, anchor=anchor, direction="rtl")
    def img(self, name, x, y, w):
        if w < 2: return
        im = brand(name, w)
        self.im.paste(im, (int(x * S - im.width / 2), int(y * S - im.height / 2)), im)
    def textw(self, s, size, w=800):
        return self.d.textlength(s, font=font(size, w), direction="rtl") / S
    def pill_text(self, x, y, s, size, fg, bg, padx=40, pady=26, r=None):
        tw = max(self.textw(l, size) for l in s.split("\n"))
        n = len(s.split("\n")); hh = size * 1.25 * n + pady * 2 - size * 0.25
        self.rect(x - tw / 2 - padx, y - hh / 2, tw + padx * 2, hh, bg, r=r if r is not None else min(hh / 2, 50))
        self.text(x, y + size * 0.06, s, size, fg)
    def bubble(self, x, y, s, size, fg=CHAR, bg=WHITE, tail=(0, 1), sc=1.0):
        if sc <= 0.01: return
        size = size * sc
        tw = max(self.textw(l, size) for l in s.split("\n"))
        n = len(s.split("\n")); hh = size * 1.25 * n + 50 * sc
        ww = tw + 80 * sc
        tx = x + tail[0] * ww * 0.25
        if tail[1] > 0: self.poly([(tx - 25 * sc, y + hh / 2 - 5), (tx + 25 * sc, y + hh / 2 - 5), (tx - 10 * sc, y + hh / 2 + 45 * sc)], fill=bg)
        self.rect(x - ww / 2, y - hh / 2, ww, hh, bg, r=40 * sc)
        self.text(x, y + size * 0.06, s, size, fg)
    def frame(self):
        return self.im.resize((W, H), Image.BOX)

# ---------- illustrated props ----------
def cup(c, x, y, s=1.0, color=OLIVE, steam=1.0, t=0.0, label=None):
    # takeaway cup; (x,y)=bottom center
    top_w, bot_w, h = 150 * s, 110 * s, 230 * s
    c.poly([(x - top_w / 2, y - h), (x + top_w / 2, y - h), (x + bot_w / 2, y), (x - bot_w / 2, y)], fill=WHITE, outline=SAND)
    sl = 0.35
    c.poly([(x - lerp(top_w, bot_w, 0.3) / 2, y - h * 0.7), (x + lerp(top_w, bot_w, 0.3) / 2, y - h * 0.7),
            (x + lerp(top_w, bot_w, 0.72) / 2, y - h * 0.28), (x - lerp(top_w, bot_w, 0.72) / 2, y - h * 0.28)], fill=color)
    c.rect(x - top_w / 2 - 10 * s, y - h - 36 * s, top_w + 20 * s, 40 * s, CHAR, r=14 * s)
    c.rect(x - top_w / 2 + 8 * s, y - h - 52 * s, top_w - 16 * s, 22 * s, CHAR, r=10 * s)
    if label: c.text(x, y - h * 0.49, label, 34 * s, IVORY, 900)
    if steam > 0.02:
        for i, dx in enumerate([-35, 0, 35]):
            pts = []
            for k in range(14):
                yy = y - h - 60 * s - k * 12 * s * steam
                xx = x + dx * s + math.sin(k * 0.7 + t * 5 + i * 2) * 14 * s
                pts.append((xx, yy))
            c.line(pts, mix(SAND, c.bg, 0.0), 9 * s * steam + 1)

def phone(c, x, y, s=1.0, screen=WHITE, lit=0.0):
    w, h = 300 * s, 600 * s
    c.rect(x - w / 2, y - h / 2, w, h, CHAR, r=46 * s)
    c.rect(x - w / 2 + 14 * s, y - h / 2 + 14 * s, w - 28 * s, h - 28 * s, mix(screen, (255, 255, 240), lit * 0.3), r=36 * s)
    c.rect(x - 45 * s, y - h / 2 + 28 * s, 90 * s, 22 * s, CHAR, r=11 * s)

def notif(c, x, y, s=1.0, title="طلبك جاهز!", sub="تفضّل استلمه من الكاونتر", a=1.0):
    if a <= 0.01: return
    w, h = 620 * s, 170 * s
    c.rect(x - w / 2 + 6, y - h / 2 + 10, w, h, mix(CHAR, c.bg, 0.75), r=40 * s)
    c.rect(x - w / 2, y - h / 2, w, h, WHITE, r=40 * s)
    ix = x + w / 2 - 80 * s
    c.img("icon", ix, y, 96 * s)
    c.text(x + w / 2 - 150 * s, y - 28 * s, title, 46 * s, CHAR, 900, anchor="rm")
    c.text(x + w / 2 - 150 * s, y + 34 * s, sub, 32 * s, (110, 110, 100), 500, anchor="rm")

def bell(c, x, y, s, col):
    c.poly([(x - 28 * s, y + 18 * s), (x - 22 * s, y - 14 * s), (x - 10 * s, y - 28 * s), (x + 10 * s, y - 28 * s), (x + 22 * s, y - 14 * s), (x + 28 * s, y + 18 * s)], fill=col)
    c.circle(x, y + 26 * s, 8 * s, fill=col)
    c.circle(x, y - 32 * s, 6 * s, fill=col)

def rings(c, x, y, t, col=OLIVE, n=3, maxr=260, width=10):
    for i in range(n):
        p = (t * 0.9 + i / n) % 1.0
        c.circle(x, y, 40 + p * maxr, outline=mix(col, c.bg, p), width=width * (1 - p) + 1)

def qr(c, x, y, s=1.0):
    # acrylic stand with QR
    c.poly([(x - 110 * s, y), (x + 110 * s, y), (x + 90 * s, y - 20 * s), (x - 90 * s, y - 20 * s)], fill=SAND)
    c.rect(x - 90 * s, y - 280 * s, 180 * s, 262 * s, WHITE, r=16 * s, outline=SAND, width=4 * s)
    rng = np.random.RandomState(7)
    cell = 12 * s; ox, oy = x - 66 * s, y - 250 * s
    for i in range(11):
        for j in range(11):
            corner = (i < 3 and j < 3) or (i > 7 and j < 3) or (i < 3 and j > 7)
            if corner or rng.rand() < 0.45:
                c.rect(ox + i * cell, oy + j * cell, cell, cell, CHAR)
    c.img("icon", x, y - 92 * s, 44 * s)
    c.text(x, y - 45 * s, "امسح الكود", 22 * s, CHAR, 500)

def person(c, x, y, s=1.0, shirt=OLIVE, skin=SKIN[0], hair=CHAR, face="smile", look=0.0, arms=None, glasses=False):
    # (x,y) = feet center; height ~ 560*s
    c.rect(x - 70 * s, y - 250 * s, 60 * s, 250 * s, (60, 64, 70), r=24 * s)
    c.rect(x + 10 * s, y - 250 * s, 60 * s, 250 * s, (60, 64, 70), r=24 * s)
    c.rect(x - 95 * s, y - 470 * s, 190 * s, 250 * s, shirt, r=60 * s)
    hx, hy = x + look * 10 * s, y - 540 * s
    c.circle(hx, hy, 72 * s, fill=skin)
    c.ellipse(hx, hy - 50 * s, 72 * s, 36 * s, fill=hair)
    ex = look * 14 * s
    for dx in (-26, 26):
        c.circle(hx + dx * s + ex, hy + 2 * s, 8 * s, fill=CHAR)
        if glasses: c.circle(hx + dx * s + ex, hy + 2 * s, 20 * s, outline=CHAR, width=5 * s)
    if face == "smile": c.arc(hx + ex, hy + 14 * s, 26 * s, 20, 160, CHAR, 6 * s)
    elif face == "sad": c.arc(hx + ex, hy + 50 * s, 22 * s, 200, 340, CHAR, 6 * s)
    elif face == "o": c.circle(hx + ex, hy + 36 * s, 12 * s, fill=CHAR)
    elif face == "flat": c.line([(hx - 18 * s + ex, hy + 38 * s), (hx + 18 * s + ex, hy + 38 * s)], CHAR, 6 * s)
    return hx, hy

def seated(c, x, y, s=1.0, shirt=OLIVE, skin=SKIN[0], hair=CHAR, face="smile", look=0.0, glasses=False, lift=0.0):
    # seated person; (x,y)= seat level; lift raises (standing up)
    yy = y - lift * 180 * s
    c.rect(x - 95 * s, yy - 250 * s, 190 * s, 250 * s, shirt, r=60 * s)
    c.rect(x - 90 * s, yy - 20 * s, 180 * s, 60 * s, (60, 64, 70), r=24 * s)
    c.rect(x - 90 * s, yy + 20 * s, 60 * s, (y - yy) + 170 * s, (60, 64, 70), r=24 * s)
    c.rect(x + 30 * s, yy + 20 * s, 60 * s, (y - yy) + 170 * s, (60, 64, 70), r=24 * s)
    hx, hy = x + look * 10 * s, yy - 320 * s
    c.circle(hx, hy, 72 * s, fill=skin)
    c.ellipse(hx, hy - 50 * s, 72 * s, 36 * s, fill=hair)
    ex = look * 14 * s
    for dx in (-26, 26):
        c.circle(hx + dx * s + ex, hy + 2 * s, 8 * s, fill=CHAR)
        if glasses: c.circle(hx + dx * s + ex, hy + 2 * s, 20 * s, outline=CHAR, width=5 * s)
    if face == "smile": c.arc(hx + ex, hy + 14 * s, 26 * s, 20, 160, CHAR, 6 * s)
    elif face == "sad": c.arc(hx + ex, hy + 50 * s, 22 * s, 200, 340, CHAR, 6 * s)
    elif face == "o": c.circle(hx + ex, hy + 36 * s, 12 * s, fill=CHAR)
    elif face == "flat": c.line([(hx - 18 * s + ex, hy + 38 * s), (hx + 18 * s + ex, hy + 38 * s)], CHAR, 6 * s)
    return hx, hy

def chair(c, x, y, s=1.0, col=CLAY):
    c.rect(x - 110 * s, y - 10 * s, 220 * s, 40 * s, col, r=14 * s)
    c.rect(x - 110 * s, y - 280 * s, 30 * s, 290 * s, col, r=12 * s)
    c.rect(x - 100 * s, y + 30 * s, 18 * s, 160 * s, mix(col, CHAR, 0.3))
    c.rect(x + 82 * s, y + 30 * s, 18 * s, 160 * s, mix(col, CHAR, 0.3))

def logo(c, x, y, s=1.0, t=0.0, col=OLIVE):
    rings(c, x, y - 60 * s, t, LIME if col != OLIVE else OLIVE, 3, 260 * s, 6)
    c.img("vertical_light" if col != OLIVE else "vertical_teal", x, y + 20 * s, 380 * s)

def endcard(c, t, line1, line2=None, cta="امسح الكود. واقعد مرتاح.", bg=OLIVE):
    c.rect(0, 0, W, H, bg)
    p = eo(t / 0.8)
    s = lerp(0.6, 1.0, back(t / 0.7))
    logo(c, W / 2, 720, s, t, IVORY)
    c.text(W / 2, 1200 + (1 - p) * 60, line1, 70, mix(bg, IVORY, p), 900)
    if line2: c.text(W / 2, 1310 + (1 - eo((t - 0.3) / 0.8)) * 60, line2, 50, mix(bg, SAGE, eo((t - 0.3) / 0.8)), 500)
    if cta:
        q = eo((t - 0.8) / 0.6)
        if q > 0: c.pill_text(W / 2, 1560, cta, 46, mix(bg, TEAL, q), mix(bg, LIME, q))

def caption(c, y, s, t, t0, size=68, fg=CHAR, bg=WHITE, dur=None):
    q = eo((t - t0) / 0.35)
    if q <= 0: return
    if dur is not None and t > t0 + dur: q = 1 - eo((t - t0 - dur) / 0.25)
    if q <= 0.01: return
    c.pill_text(W / 2, y + (1 - q) * 40, s, size * lerp(0.85, 1, q), mix(c.bg, fg, q), mix(c.bg, bg, q), r=36)

def render(path, dur, fn, audio_path):
    n = int(dur * FPS)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", audio_path, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(fn(i / FPS).frame().tobytes())
    p.stdin.close(); p.wait()

# ---------------- audio ----------------
SR = 44100
def buf(dur): return np.zeros(int(dur * SR))
def add(b, sig, t):
    i = int(t * SR); j = min(len(b), i + len(sig))
    if j > i: b[i:j] += sig[: j - i]
def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)
def sine(f, dur, amp=0.3, d=0.4, a=0.005):
    n = int(dur * SR); t = np.arange(n) / SR
    return amp * np.sin(2 * np.pi * f * t) * env(n, a, d)
def chime(amp=0.5):
    # signature "rannah" two-note bell
    s = np.zeros(int(1.6 * SR))
    for f, t0 in ((1318.5, 0), (1975.5, 0.16)):
        n = int(1.4 * SR); tt = np.arange(n) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / 0.15)) * env(n, 0.002, 0.45)
        i = int(t0 * SR); s[i:i + n] += amp * tone
    return s
def tick(amp=0.25, f=2500):
    n = int(0.04 * SR); r = np.random.randn(n) * env(n, 0.001, 0.008)
    return amp * (r * 0.5 + np.sin(2 * np.pi * f * np.arange(n) / SR) * env(n, 0.001, 0.01))
def kick(amp=0.6):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.04)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12)
def hat(amp=0.08):
    n = int(0.06 * SR); r = np.random.randn(n)
    r = np.diff(np.concatenate([[0], r])); return amp * r * env(n, 0.001, 0.015)
def clap(amp=0.2):
    n = int(0.2 * SR); return amp * np.random.randn(n) * env(n, 0.002, 0.05)
def whoosh(dur=0.6, amp=0.25):
    n = int(dur * SR); r = np.random.randn(n)
    k = np.hanning(n)
    sm = np.convolve(r, np.ones(30) / 30, mode="same")
    return amp * sm * k * 3
def pop(amp=0.35):
    n = int(0.12 * SR); t = np.arange(n) / SR
    f = 400 + 900 * np.exp(-t / 0.02)
    return amp * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04)
def note(m): return 440 * 2 ** ((m - 69) / 12)
def pad(chord, dur, amp=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for m in chord:
        for det in (-0.15, 0.15):
            s += np.sin(2 * np.pi * note(m + det / 1) * t) + 0.3 * np.sin(2 * np.pi * note(m) * 2 * t)
    e = np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.3)
    return amp * s * e / len(chord)
def pluck(m, amp=0.15, d=0.25):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = note(m)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)
    return amp * s * env(n, 0.002, d)

def music(b, t0, t1, bpm=100, chords=((57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)), drums=True, amp=1.0, mel=None):
    beat = 60 / bpm; bar = beat * 4
    t = t0; k = 0
    while t < t1 - 0.01:
        ch = chords[k % len(chords)]
        L = min(bar, t1 - t)
        add(b, pad(ch, L + 0.2, 0.05 * amp), t)
        for i in range(8):
            tt = t + i * beat / 2
            if tt >= t1: break
            if drums:
                if i % 2 == 0: add(b, kick(0.45 * amp) if i in (0, 4) else hat(0.06 * amp), tt)
                add(b, hat(0.05 * amp), tt)
                if i in (2, 6): add(b, clap(0.12 * amp), tt)
            m = (mel or [0, 7, 12, 7, 4, 7, 12, 16])[i % 8]
            add(b, pluck(ch[0] + 12 + m, 0.05 * amp), tt)
        t += bar; k += 1

def write_wav(path, b):
    b = b / max(1.0, np.max(np.abs(b)) / 0.9)
    d = (b * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
