import math
from lib import *
CUPC = LIME; SLEEVE = TEAL_G
def kase(c, x, y, s=1.0, mood="happy", t=0.0, look=0.0, bob=True, col=CUPC, steam=1.0, sweat=0.0, blush=0.0):
    """Animated mascot cup. (x,y)=bottom center. moods: happy, sad, angry, shock, bored, love, sleepy"""
    if bob: y -= abs(math.sin(t * 3.2)) * 14 * s
    tw, bw, h = 300 * s, 220 * s, 420 * s
    c.poly([(x - tw / 2, y - h), (x + tw / 2, y - h), (x + bw / 2, y), (x - bw / 2, y)], fill=col)
    c.rect(x - tw / 2 - 22 * s, y - h - 60 * s, tw + 44 * s, 66 * s, CHARCOAL, r=26 * s)
    c.rect(x - tw / 2 + 10 * s, y - h - 90 * s, tw - 20 * s, 40 * s, CHARCOAL, r=16 * s)
    # sleeve
    a, b = 0.62, 0.86
    c.poly([(x - lerp(tw, bw, a) / 2 - 4, y - h * (1 - a)), (x + lerp(tw, bw, a) / 2 + 4, y - h * (1 - a)),
            (x + lerp(tw, bw, b) / 2 + 4, y - h * (1 - b)), (x - lerp(tw, bw, b) / 2 - 4, y - h * (1 - b))], fill=SLEEVE)
    c.img("icon", x, y - h * (1 - (a + b) / 2), 70 * s)
    # face
    fx, fy = x + look * 18 * s, y - h * 0.62
    blink = (t % 3.1) > 2.95
    for dx in (-60, 60):
        ex = fx + dx * s
        if mood == "angry":
            c.circle(ex, fy, 26 * s, fill=CHARCOAL)
            c.line([(ex - 40 * s, fy - 52 * s + (12 if dx < 0 else -12) * s * -1), (ex + 40 * s, fy - 52 * s + (12 if dx > 0 else -12) * s * -1)], CHARCOAL, 12 * s)
        elif mood == "love":
            c.circle(ex - 12 * s, fy - 6 * s, 16 * s, fill=(220, 40, 70)); c.circle(ex + 12 * s, fy - 6 * s, 16 * s, fill=(220, 40, 70))
            c.poly([(ex - 27 * s, fy), (ex + 27 * s, fy), (ex, fy + 30 * s)], fill=(220, 40, 70))
        elif mood in ("bored", "sleepy"):
            c.line([(ex - 26 * s, fy + 4 * s), (ex + 26 * s, fy + 4 * s)], CHARCOAL, 12 * s)
            if mood == "bored": c.arc(ex, fy + 4 * s, 26 * s, 180, 360, CHARCOAL, 10 * s)
        elif blink:
            c.line([(ex - 24 * s, fy), (ex + 24 * s, fy)], CHARCOAL, 10 * s)
        else:
            r = 34 if mood == "shock" else 26
            c.circle(ex, fy, r * s, fill=CHARCOAL)
            c.circle(ex + 8 * s + look * 6 * s, fy - 9 * s, 8 * s, fill=WHITE)
    my = fy + 80 * s
    if mood in ("happy", "love"): c.arc(fx, my - 40 * s, 48 * s, 25, 155, CHARCOAL, 12 * s)
    elif mood == "sad": c.arc(fx, my + 30 * s, 40 * s, 205, 335, CHARCOAL, 12 * s)
    elif mood == "angry": c.rect(fx - 40 * s, my - 6 * s, 80 * s, 14 * s, CHARCOAL, r=7 * s)
    elif mood == "shock": c.ellipse(fx, my, 26 * s, 34 * s, fill=CHARCOAL)
    elif mood in ("bored", "sleepy"): c.line([(fx - 30 * s, my), (fx + 30 * s, my)], CHARCOAL, 10 * s)
    if blush > 0:
        for dx in (-105, 105): c.ellipse(fx + dx * s, fy + 50 * s, 26 * s, 14 * s, fill=mix(col, (255, 120, 120), 0.6 * blush))
    if sweat > 0:
        sx, sy = x + tw / 2 - 10 * s, y - h * 0.8 + ((t * 120) % 80) * s
        c.circle(sx, sy, 16 * s * sweat, fill=(150, 210, 255)); c.poly([(sx - 14 * s * sweat, sy - 4 * s), (sx + 14 * s * sweat, sy - 4 * s), (sx, sy - 36 * s * sweat)], fill=(150, 210, 255))
    if mood == "sleepy":
        for k in range(3):
            p = (t * 0.6 + k / 3) % 1
            c.text(x + tw / 2 + 30 * s + p * 80 * s, y - h - 40 * s - p * 160 * s, "z", (40 + 30 * k) * s, mix(LIGHT, c.bg, p), 900)
    if steam > 0.02:
        for i, dx in enumerate([-60, 0, 60]):
            pts = [(x + dx * s + math.sin(k * 0.7 + t * 5 + i * 2) * 18 * s, y - h - 110 * s - k * 16 * s * steam) for k in range(12)]
            c.line(pts, mix(LIGHT, c.bg, 0.35), 12 * s * steam + 1)

def series_tag(c, text, ep=None):
    s = text + (f"  |  ح{ep}" if ep else "")
    c.pill_text(W / 2, 120, s, 40, TEAL, LIME, padx=34, pady=16)

def big(c, y, s, t, t0, size=96, col=LIGHT, w=900):
    q = back(prog(t, t0, t0 + 0.3))
    if q <= 0.01: return
    c.text(W / 2, y + (1 - q) * 50, s, size * lerp(0.7, 1, q), mix(c.bg, col, clamp(q)), w)
