"""Anime-style owner reel sample (original characters; shonen look: speed lines, impact frames, screentone,
bold outlines, dramatic eye close-ups). Timed to real Allan (voice D) VO from b9/vo.py.
usage: python3 b9/anime.py a1_rush [t ...]"""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "styles")); sys.path.insert(0, HERE)
from b8_common import *  # noqa
from doc import load_vo
from scripts import R, END

INK = (12, 12, 14); PAPER = (240, 236, 226); SKIN = (246, 214, 186); SKIN_S = (214, 170, 140)
HAIR = (24, 40, 44); HAIR2 = (0, 70, 70); RED = (225, 50, 45)
rng = np.random.default_rng(7)
# screentone dots
_yy, _xx = np.mgrid[0:H, 0:W]
TONE = (((_xx % 14 - 7) ** 2 + (_yy % 14 - 7) ** 2) < 10).astype(np.float32)

def speed_lines(d, cx, cy, t, n=90, col=INK, inner=330, alpha=255, seed=0):
    r = np.random.default_rng(seed + int(t * 12))
    for k in range(n):
        a = r.uniform(0, 2 * math.pi); r0 = inner + r.uniform(0, 160); w = r.uniform(3, 16)
        x0, y0 = cx + math.cos(a) * r0, cy + math.sin(a) * r0; x1, y1 = cx + math.cos(a) * 2000, cy + math.sin(a) * 2000
        pa, pb = (math.cos(a + math.pi / 2) * w, math.sin(a + math.pi / 2) * w)
        d.polygon([(x0, y0), (x1 + pa, y1 + pb), (x1 - pa, y1 - pb)], fill=col + (alpha,))
def h_lines(d, t, col=INK, n=40, seed=1):
    r = np.random.default_rng(seed + int(t * 15))
    for k in range(n):
        y = r.uniform(0, H); L = r.uniform(300, 1100); x = r.uniform(-300, W)
        d.rectangle([x, y, x + L, y + r.uniform(2, 9)], fill=col)
def shake(t, amt): return (amt * math.sin(t * 91), amt * math.cos(t * 73))

def eye(d, cx, cy, s, flip=1, iris=HAIR2, glint=0.0, angry=1.0, shine=WHITE):
    """Sharp shonen eye, bold outline. flip=-1 mirrors for the other eye."""
    def P(x, y): return (cx + flip * x * s, cy + y * s)
    # white
    d.polygon([P(-150, 10), P(-60, -55), P(90, -60), P(160, -20), P(120, 40), P(-40, 55)], fill=WHITE)
    # iris + pupil
    d.ellipse([cx - 62 * s, cy - 62 * s, cx + 62 * s, cy + 58 * s], fill=iris)
    d.ellipse([cx - 40 * s, cy - 40 * s, cx + 40 * s, cy + 36 * s], fill=mix(iris, LIME, 0.25))
    d.ellipse([cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 20 * s], fill=INK)
    d.ellipse([cx + flip * 14 * s - 14 * s, cy - 40 * s, cx + flip * 14 * s + 14 * s, cy - 12 * s], fill=shine)
    d.ellipse([cx - flip * 26 * s - 6 * s, cy + 18 * s, cx - flip * 26 * s + 6 * s, cy + 30 * s], fill=shine)
    # skin mask above/below to cut the eye shape
    d.polygon([P(-240, -200), P(240, -200), P(240, -30), P(160, -20), P(90, -60), P(-60, -55), P(-150, 10), P(-240, 10)], fill=SKIN)
    d.polygon([P(-240, 10), P(-150, 10), P(-40, 55), P(120, 40), P(160, -20), P(240, -30), P(240, 200), P(-240, 200)], fill=SKIN)
    # heavy upper lash line + lower line
    d.polygon([P(-165, 18), P(-70, -70), P(95, -78), P(185, -30), P(160, -14), P(90, -52), P(-60, -48), P(-150, 12)], fill=INK)
    d.line([P(-30, 58), P(115, 44)], fill=INK, width=int(7 * s))
    # brow (angry slant)
    d.polygon([P(-180, -130 - 30 * angry), P(170, -130 + 30 * angry), P(175, -100 + 30 * angry), P(-170, -100 - 30 * angry)], fill=HAIR)
    if glint > 0:
        gx, gy = cx + flip * 14 * s, cy - 26 * s; r = 140 * glint * s
        d.polygon([(gx, gy - r), (gx + 10, gy), (gx, gy + r), (gx - 10, gy)], fill=WHITE); d.polygon([(gx - r, gy), (gx, gy + 10), (gx + r, gy), (gx, gy - 10)], fill=WHITE)

def spiky_hair(d, cx, top, s, col=HAIR, t=0.0, n=7, seed=3):
    """Irregular, swept shonen spikes with a bold outline and two highlight streaks."""
    r = np.random.default_rng(seed); base = top + 200 * s
    d.rectangle([cx - 560 * s, top + 60 * s, cx + 560 * s, base + 60 * s], fill=col)
    for k in range(n + 4):
        x = cx - 620 * s + k * (1240 * s / (n + 3)); w = r.uniform(110, 170) * s; L = r.uniform(220, 380) * s
        lean = r.uniform(-0.9, 0.4) + 0.05 * math.sin(t * 5 + k); tip = (x + lean * L, base - L - (k % 3) * 30 * s)
        poly = [(x - w, base + 40 * s), tip, (x + w, base + 40 * s)]
        d.polygon(poly, fill=col); d.line([poly[0], tip, poly[2]], fill=INK, width=9)
        if k % 3 == 1: d.line([(x - w * 0.2, base - 20 * s), (x + lean * L * 0.6, base - L * 0.6)], fill=HAIR2, width=int(14 * s))
    # fringe strands over the forehead
    for k in range(6):
        x = cx - 450 * s + k * 180 * s; L = (120 + (k % 2) * 70) * s
        d.polygon([(x - 70 * s, base + 30 * s), (x + 40 * s, base + 30 * s), (x + 60 * s, base + 30 * s + L)], fill=col)
        d.line([(x - 70 * s, base + 30 * s), (x + 60 * s, base + 30 * s + L), (x + 40 * s, base + 30 * s)], fill=INK, width=7)

def sfx(lay, s, x, y, size, col=LIME, rot=0, sc=1.0, alpha=1.0):
    sp = text_sprite(s, size, col, stroke=10, stroke_color=INK, pad=12)
    place(lay, sp, x, y, sc, rot=rot, alpha=alpha)

def tone(im, col=(40, 40, 44), alpha=0.35):
    a = np.asarray(im.convert("RGB"), np.float32); m = TONE[..., None] * alpha
    return Image.fromarray(np.clip(a * (1 - m) + np.array(col, np.float32) * m, 0, 255).astype(np.uint8)).convert("RGBA")

# ---------------- scenes ----------------
def s_clock(t, D):
    im = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(im)
    speed_lines(d, 540, 1250, t, n=110, inner=360)
    cx, cy, r = 540, 1250, 300
    d.ellipse([cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18], fill=INK); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE)
    for k in range(12):
        a = k * math.pi / 6; d.line([(cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8), (cx + math.cos(a) * r * 0.93, cy + math.sin(a) * r * 0.93)], fill=INK, width=12)
    ah = -math.pi / 2 + 8 / 12 * 2 * math.pi; am = -math.pi / 2 + eo(prog(t, 0.2, 0.9)) * 2 * math.pi
    d.line([(cx, cy), (cx + math.cos(ah) * 170, cy + math.sin(ah) * 170)], fill=INK, width=26)
    d.line([(cx, cy), (cx + math.cos(am) * 250, cy + math.sin(am) * 250)], fill=RED, width=14); d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=INK)
    im = tone(im, alpha=0.18)
    lay = Image.new("RGBA", (W, H)); sfx(lay, "8:00", 540, 1650, 150, LIME, rot=-6, sc=back(prog(t, 0.6, 0.9)) or 0.01)
    im.alpha_composite(lay)
    if 0.6 < t < 0.72: im = impact(im)
    return im, shake(t, 14 * (1 - prog(t, 0.6, 1.2)) if t > 0.6 else 0)

def face_base(d, cx, cy, s, t, sweat=0.0):
    d.rectangle([0, cy - 420 * s, W, cy + 420 * s], fill=SKIN)
    for flip, ex in ((1, cx + 230 * s), (-1, cx - 230 * s)):
        pass
def s_shout(t, D):
    im = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(im)
    if t < D * 0.45:  # extreme close-up: barista eyes, sweat, panic
        d.rectangle([0, 820, W, 1620], fill=SKIN)
        spiky_hair(d, 540, 760, 1.6, HAIR, t)
        eye(d, 300, 1230, 1.15, 1, iris=(90, 60, 40), angry=-0.5); eye(d, 780, 1230, 1.15, -1, iris=(90, 60, 40), angry=-0.5)
        d.line([(540, 1330), (515, 1480), (550, 1490)], fill=SKIN_S, width=10)
        d.polygon([(870, 1050), (900, 1120), (870, 1150), (840, 1120)], fill=(170, 220, 240)); d.line([(870, 1050), (840, 1120), (870, 1150), (900, 1120), (870, 1050)], fill=INK, width=5)
        d.rectangle([0, 1620, W, 1640], fill=INK); d.rectangle([0, 800, W, 820], fill=INK)
        h_lines(d, t, n=18)
        im = tone(im, (180, 120, 100), 0.12)
        n = int(1 + clamp(t / (D * 0.4)) * 19); lay = Image.new("RGBA", (W, H)); sfx(lay, f"{n} طلب", 540, 1760, 110, LIME, rot=4); im.alpha_composite(lay)
        return im, shake(t, 6)
    u = t - D * 0.45  # shout: mouth panel + jagged balloon
    d.rectangle([0, 0, W, H], fill=INK)
    speed_lines(d, 540, 1250, t, n=120, col=WHITE, inner=250)
    d.ellipse([340, 1080, 740, 1420], fill=INK); d.ellipse([360, 1100, 720, 1400], fill=(120, 20, 25))
    d.polygon([(380, 1120), (700, 1120), (680, 1160), (400, 1160)], fill=WHITE)
    pts = []
    for k in range(24):
        a = k / 24 * 2 * math.pi; rr = 330 if k % 2 else 210
        pts.append((540 + math.cos(a) * rr * 1.25, 1250 + math.sin(a) * rr))
    lay = Image.new("RGBA", (W, H)); dl = ImageDraw.Draw(lay)
    names = ["محمد!!", "سارة!!", "ليث!!"]; k = min(2, int(u / 0.45))
    sfx(lay, names[k], 540, 1700, 150, WHITE, rot=-8 + k * 8, sc=back(prog(u, k * 0.45, k * 0.45 + 0.15)) or 0.01)
    im.alpha_composite(lay)
    if u < 0.1: im = impact(im)
    return im, shake(t, 22)

def s_owner(t, D):
    im = Image.new("RGBA", (W, H), PAPER + (255,)); d = ImageDraw.Draw(im)
    if t < D * 0.55:  # owner silhouette turns, eye glint
        d.rectangle([0, 0, W, H], fill=(10, 30, 32))
        speed_lines(d, 540, 1200, t, n=70, col=TEAL, inner=500)
        d.rectangle([0, 900, W, 1550], fill=SKIN_S)
        spiky_hair(d, 540, 820, 1.5, (14, 18, 20), t, n=5)
        eye(d, 330, 1260, 1.1, 1, iris=TEAL, angry=1.0, glint=back(prog(t, D * 0.25, D * 0.4)) * (1 - prog(t, D * 0.45, D * 0.55)))
        eye(d, 760, 1260, 1.1, -1, iris=TEAL, angry=1.0)
        d.line([(545, 1350), (520, 1500), (555, 1510)], fill=(170, 130, 105), width=10)
        d.rectangle([0, 880, W, 905], fill=INK); d.rectangle([0, 1545, W, 1570], fill=INK)
        im = tone(im, (0, 40, 40), 0.25)
        lay = Image.new("RGBA", (W, H)); sfx(lay, "صاحب المحل", 540, 1690, 90, LIME, rot=-3, sc=eo(prog(t, 0.3, 0.6)) or 0.01); im.alpha_composite(lay)
        return im, (0, 0)
    u = t - D * 0.55  # hand slams the جاهز button
    d.rectangle([0, 0, W, H], fill=PAPER)
    speed_lines(d, 540, 1300, t, n=130, inner=300)
    yb = 1300 - 600 * (1 - eo(prog(u, 0, 0.25)))
    d.rounded_rectangle([250, 1180, 830, 1460], 50, fill=INK); d.rounded_rectangle([280, 1210, 800, 1420], 40, fill=LIME)
    lay = Image.new("RGBA", (W, H)); sfx(lay, "جاهز", 540, 1315, 120, INK, sc=1.0); im.alpha_composite(lay); d = ImageDraw.Draw(im)
    # fist
    d.rounded_rectangle([390, yb - 420, 690, yb - 120], 70, fill=SKIN, outline=INK, width=12)
    for k in range(3): d.line([(430 + k * 85, yb - 300), (430 + k * 85, yb - 150)], fill=INK, width=8)
    d.rectangle([450, yb - 800, 630, yb - 400], fill=(30, 50, 52), outline=INK, width=12)
    if u > 0.25:
        lay = Image.new("RGBA", (W, H)); sfx(lay, "طاخ!", 820, 1000, 130, RED, rot=12, sc=back(prog(u, 0.25, 0.4)) or 0.01); im.alpha_composite(lay)
    if 0.25 < u < 0.33: im = impact(im)
    return im, shake(u, 20 * (1 - prog(u, 0.25, 0.8))) if u > 0.25 else (0, 0)

def s_ring(t, D):
    im = Image.new("RGBA", (W, H), TEAL + (255,)); d = ImageDraw.Draw(im)
    speed_lines(d, 540, 1200, t, n=100, col=LIME, inner=420, alpha=200)
    for i in range(4):
        p = clamp(t / 0.9 - i * 0.2); r = 80 + p * 900
        if 0 < p < 1: d.ellipse([540 - r, 1200 - r, 540 + r, 1200 + r], outline=LIME, width=int(30 * (1 - p)) + 2)
    lay = Image.new("RGBA", (W, H)); sfx(lay, "رنّة!", 540, 1200, 260, LIME, sc=back(prog(t, 0, 0.3)) or 0.01); im.alpha_composite(lay)
    if t < 0.08: im = impact(im)
    return im, shake(t, 16 * (1 - prog(t, 0, 0.6)))

def impact(im):
    """Impact frame: inverted high-contrast flash."""
    g = np.asarray(im.convert("L"), np.float32)
    a = np.where(g > 120, 0, 255).astype(np.uint8)
    return Image.merge("RGB", (Image.fromarray(a),) * 3).convert("RGBA")

SCENES = [s_clock, s_shout, s_owner, s_ring]

class Reel:
    def __init__(self, name):
        self.name = name; self.beats = R[name] + [END]; n = len(self.beats)
        self.vo = [load_vo(name, i) for i in range(n)]
        self.st, self.en = [], []; t = 0.1
        for i, v in enumerate(self.vo):
            d = len(v) / SR; self.st.append(t); self.en.append(t + d)
            t += d + (0.25 if i < n - 3 else 0.55)
        self.end0 = self.st[-1] - 0.1; self.dur = self.en[-1] + 0.9; self.nb = n - 1
    def frame(self, t):
        if t >= self.end0: return endcard(t, t - self.end0)
        k = max(i for i in range(self.nb) if t >= (self.st[i] if i else 0))
        a0 = self.st[k] if k else 0; a1 = self.st[k + 1] if k + 1 < self.nb else self.end0
        im, (dx, dy) = SCENES[k](t - a0, a1 - a0)
        if dx or dy: im = im.transform(im.size, Image.AFFINE, (1, 0, -dx, 0, 1, -dy), fillcolor=INK + (255,))
        if k < self.nb - 1:
            say(im, t, self.st[k] - 0.05, self.en[k] + 0.5, self.beats[k][1], y=430, size=76, band=False)
        dd = ImageDraw.Draw(im); dd.rectangle([0, 0, W, 90], fill=INK); dd.rectangle([0, H - 90, W, H], fill=INK)
        return grain(im, 6, t)
    def audio(self):
        b = buf(self.dur + 0.5)
        for k in range(int(self.end0 / 0.5)):  # taiko-ish drive
            add(b, sine(62 if k % 2 == 0 else 80, 0.35, 0.5, 0.18), k * 0.5); add(b, hat(0.06), k * 0.5 + 0.25)
        add(b, pad((45, 52, 57), self.end0, 0.05), 0)
        hits = [self.st[0] + 0.6, self.st[1] + (self.st[2] - self.st[1]) * 0.45, self.st[2] + (self.st[3] - self.st[2]) * 0.55 + 0.25, self.st[3]]
        for h in hits: add(b, kick(0.9), h); add(b, clap(0.35), h); add(b, whoosh(0.4, 0.3), h - 0.35)
        add(b, chime(0.7), self.st[3]); add(b, chime(0.45), self.end0 + 0.1); music(b, self.end0, self.dur, 120, amp=0.35)
        b = b / max(1e-6, np.max(np.abs(b))) * 0.3
        for i, v in enumerate(self.vo): add(b, v * 0.95, self.st[i])
        return b

if __name__ == "__main__":
    name = sys.argv[1]; r = Reel(name)
    if len(sys.argv) > 2:
        for a in sys.argv[2:]: r.frame(float(a)).convert("RGB").save(f"/tmp/{name}_{a}.png")
        print("dur", round(r.dur, 2), [round(x, 2) for x in r.st]); sys.exit()
    wav = f"/tmp/{name}.wav"; write_wav(wav, r.audio()); raw = f"/tmp/{name}_raw.mp4"; render_img(raw, r.dur, r.frame, wav)
    os.makedirs("/tmp/b9out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-maxrate", "9M", "-bufsize", "18M",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", f"/tmp/b9out/{name}.mp4"], check=True)
    print("wrote", f"/tmp/b9out/{name}.mp4", round(r.dur, 1))
