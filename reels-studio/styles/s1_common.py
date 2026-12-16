"""Series 1 «مين نادى؟»: shared characters and scenery.
Hero = barista «سامي» (cap, lime apron). Customers are generic flat characters.
Nobody resembles Zaid (no glasses + beard combo)."""
from common import *

CREAM = (250, 246, 236)
WALL = (232, 226, 210)
FLOOR = (200, 196, 186)
DENIM = (60, 64, 70)


def head(c, hx, hy, s, skin, hair, face="smile", look=0.0, cap=None, beard=False, headset=False):
    c.circle(hx, hy, 72 * s, fill=skin)
    if cap:
        c.ellipse(hx, hy - 44 * s, 76 * s, 40 * s, fill=cap)
        c.rect(hx - 76 * s, hy - 52 * s, 152 * s, 24 * s, cap)
        c.rect(hx + (look >= 0 and 30 or -110) * s, hy - 40 * s, 80 * s, 16 * s, cap, r=8 * s)
    else:
        c.ellipse(hx, hy - 50 * s, 72 * s, 36 * s, fill=hair)
    if beard:
        c.arc(hx, hy + 6 * s, 64 * s, 20, 160, hair, 18 * s)
    if headset:
        c.arc(hx, hy - 6 * s, 84 * s, 180, 360, CHAR, 12 * s)
        c.rect(hx - 96 * s, hy - 20 * s, 30 * s, 56 * s, LIME, r=12 * s)
        c.rect(hx + 66 * s, hy - 20 * s, 30 * s, 56 * s, LIME, r=12 * s)
    ex = look * 16 * s
    for dx in (-26, 26):
        c.circle(hx + dx * s + ex, hy + 2 * s, 9 * s, fill=CHAR)
    if face == "smile": c.arc(hx + ex, hy + 14 * s, 26 * s, 20, 160, CHAR, 6 * s)
    elif face == "o": c.circle(hx + ex, hy + 38 * s, 13 * s, fill=CHAR)
    elif face == "flat": c.line([(hx - 18 * s + ex, hy + 38 * s), (hx + 18 * s + ex, hy + 38 * s)], CHAR, 6 * s)
    elif face == "grin":
        c.ellipse(hx + ex, hy + 34 * s, 26 * s, 14 * s, fill=CHAR)
        c.rect(hx + ex - 20 * s, hy + 22 * s, 40 * s, 8 * s, WHITE)


def guy(c, x, y, s=1.0, shirt=TEAL_G, skin=SKIN[0], hair=CHAR, face="smile", look=0.0, arm=0.0,
        cap=None, beard=False, headset=False, apron=None, phone_up=0.0):
    """Standing character, (x,y)=feet. arm: 0 down .. 1 raised high. phone_up: raises a phone."""
    c.rect(x - 70 * s, y - 250 * s, 60 * s, 250 * s, DENIM, r=24 * s)
    c.rect(x + 10 * s, y - 250 * s, 60 * s, 250 * s, DENIM, r=24 * s)
    c.rect(x - 95 * s, y - 470 * s, 190 * s, 250 * s, shirt, r=60 * s)
    if apron:
        c.rect(x - 70 * s, y - 420 * s, 140 * s, 230 * s, apron, r=20 * s)
    # arm (right side of screen)
    ax, ay = x + 80 * s, y - 430 * s
    if arm > 0.02 or phone_up > 0.02:
        a = max(arm, phone_up)
        ex_, ey_ = ax + lerp(40, 30, a) * s, ay + lerp(200, -230, a) * s
        c.line([(ax, ay), (ex_, ey_)], shirt, 44 * s)
        c.circle(ex_, ey_, 28 * s, fill=skin)
        if phone_up > 0.02:
            c.rect(ex_ - 34 * s, ey_ - 120 * s, 68 * s, 120 * s, CHAR, r=12 * s)
            c.rect(ex_ - 26 * s, ey_ - 112 * s, 52 * s, 104 * s, LIME if phone_up > 0.6 else (90, 90, 90), r=8 * s)
    hx, hy = x + look * 12 * s, y - 540 * s
    head(c, hx, hy, s, skin, hair, face, look, cap, beard, headset)
    return hx, hy


def sitter(c, x, y, s=1.0, shirt=TEAL_G, skin=SKIN[0], hair=CHAR, face="smile", look=0.0, arm=0.0, laptop=True):
    c.rect(x - 95 * s, y - 250 * s, 190 * s, 250 * s, shirt, r=60 * s)
    c.rect(x - 90 * s, y - 20 * s, 180 * s, 60 * s, DENIM, r=24 * s)
    if laptop:
        c.rect(x - 150 * s, y - 40 * s, 300 * s, 24 * s, (150, 155, 160), r=8 * s)
        c.poly([(x - 140 * s, y - 40 * s), (x + 140 * s, y - 40 * s), (x + 120 * s, y - 210 * s), (x - 120 * s, y - 210 * s)], fill=(120, 125, 130))
        c.circle(x, y - 125 * s, 14 * s, fill=LIME)
    ax, ay = x + 80 * s, y - 210 * s
    if arm > 0.02:
        ex_, ey_ = ax + 30 * s, ay + lerp(150, -260, arm) * s
        c.line([(ax, ay), (ex_, ey_)], shirt, 44 * s)
        c.circle(ex_, ey_, 28 * s, fill=skin)
    hx, hy = x + look * 12 * s, y - 320 * s
    head(c, hx, hy, s, skin, hair, face, look)
    return hx, hy


def barista(c, x, y, s=1.0, face="smile", look=0.0, arm=0.0):
    """Series hero «سامي»: teal shirt, lime apron, charcoal cap."""
    return guy(c, x, y, s, shirt=TEAL, skin=SKIN[1], hair=CHAR, face=face, look=look, arm=arm, cap=CHAR, apron=LIME)


def cafe_bg(c, floor_y=1500):
    c.rect(0, 0, W, floor_y, WALL)
    c.rect(0, floor_y, W, H - floor_y, FLOOR)
    for i in range(4):  # menu board
        pass
    c.rect(120, 220, 840, 120, CHAR, r=24)
    c.text(W / 2, 282, "قهوة • لاتيه • آيس لاتيه", 44, LIME, 800)


def counter(c, y=1250, h=260):
    c.rect(0, y, W, h, TEAL, r=0)
    c.rect(0, y - 26, W, 36, CHAR, r=10)


def series_tag(c, ep="ح١", a=1.0):
    if a < 0.02: return
    c.pill_text(W / 2, 140, f"مين نادى؟  •  {ep}", 38, mix(c.bg, LIME, a), mix(c.bg, CHAR, a), padx=34, pady=18)


def shake(t, t0, amp=18, dur=0.35):
    p = prog(t, t0, t0 + dur)
    if p <= 0 or p >= 1: return 0, 0
    k = (1 - p) * amp
    return math.sin(t * 90) * k, math.cos(t * 77) * k


def vo_clip(path, fallback_text=None):
    """Load a mono wav at SR as numpy; returns None if missing."""
    import wave as _w
    if not os.path.exists(path): return None
    with _w.open(path) as f:
        sr = f.getframerate(); n = f.getnframes(); ch = f.getnchannels()
        a = np.frombuffer(f.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR:
        idx = np.arange(0, len(a), sr / SR); a = np.interp(idx, np.arange(len(a)), a)
    return a
