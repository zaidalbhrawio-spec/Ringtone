"""Animated stories, day 13 (25 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d13.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
from common import *
import sys, subprocess
OUT = sys.argv[1]
FPS, D = 30, 10.0
CREAM = (252, 250, 244)
BP = (18, 58, 96)

def pop(im, sp, x, y, t, t0, dur=0.35, float_amp=6):
    """Scale-in with overshoot at t0, then a slow float."""
    q = prog(t, t0, t0 + dur)
    if q <= 0: return
    s = max(0.01, back(q))
    place(im, sp, x, y + math.sin((t - t0) * 2.2) * float_amp * q, s, alpha=min(1, q * 2))

def slide(im, sp, x, y, t, t0, dx=420, dur=0.45):
    q = eo(prog(t, t0, t0 + dur))
    if q <= 0: return
    place(im, sp, x + (1 - q) * dx, y, alpha=q)

def pill(w, h, fill, txt, size, col, outline=None, num=None, numfill=None, numcol=None):
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    if outline: d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, outline=outline, width=5)
    else: d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=fill)
    if num:
        d.ellipse([w - h + 18, 18, w - 18, h - 18], fill=numfill); place(im, text_sprite(num, int(h * 0.42), numcol, pad=2), w - h / 2, h / 2)
        place(im, text_sprite(txt, size, col, pad=4), (w - h) / 2 + 10, h / 2)
    else:
        place(im, text_sprite(txt, size, col, pad=4), w / 2, h / 2)
    return im

def render(n, bg, draw_fn):
    music = f"/tmp/cafe/m{n}.wav"
    out = f"{OUT}/story{n}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", music, "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    last = None
    for i in range(int(D * FPS)):
        t = i / FPS
        im = bg.copy(); draw_fn(im, t)
        last = im.convert("RGB"); p.stdin.write(last.tobytes())
    p.stdin.close(); p.wait()
    last.save(f"{OUT}/story{n}.png")

# 1 12:00 owner question: what upsets your customer most
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("شو بيزعّل زبونك", 100, TEAL); T1b = text_sprite("أكثر؟", 130, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["الانتظار", "الصريخ", "ينسوا طلبه"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
FACE = Image.new("RGBA", (220, 220)); df = ImageDraw.Draw(FACE)
df.ellipse([6, 6, 214, 214], fill=LIME); df.ellipse([62, 72, 88, 98], fill=TEAL); df.ellipse([132, 72, 158, 98], fill=TEAL)
df.arc([60, 130, 160, 200], 200, 340, fill=TEAL, width=10)
def d1(im, t):
    q = prog(t, 0.0, 0.4)
    if q > 0: place(im, FACE, W / 2, 330, back(q), rot=6 * math.sin(t * 3))
    pop(im, T1a, W / 2, 600, t, 0.2); pop(im, T1b, W / 2, 750, t, 0.5)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r38 teaser: app download bar gets crossed out
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2 = text_sprite("زبونك ما رح", 104, LIGHT); T2b = text_sprite("ينزّل تطبيق", 104, LIME)
PH = Image.new("RGBA", (520, 900)); dp = ImageDraw.Draw(PH)
dp.rounded_rectangle([0, 0, 519, 899], 70, fill=(60, 60, 66)); dp.rounded_rectangle([24, 24, 495, 875], 52, fill=(245, 245, 240))
place(PH, text_sprite("تنزيل التطبيق", 52, CHARCOAL, pad=4), 260, 330)
NO = text_sprite("بدون تطبيق", 92, LIME)
F2 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d2(im, t):
    pop(im, T2, W / 2, 300, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 430, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.6, 1.1))
    if q <= 0: return
    cy = 1000 + (1 - q) * 300
    place(im, PH, W / 2, cy, alpha=q)
    d = ImageDraw.Draw(im); x0, y = W / 2 - 180, cy - 450 + 430
    d.rounded_rectangle([x0, y, x0 + 360, y + 40], 20, fill=(210, 210, 205))
    f = min(1, prog(t, 1.2, 3.2)) * 0.35
    d.rounded_rectangle([x0, y, x0 + max(40, 360 * f), y + 40], 20, fill=TEAL)
    c = prog(t, 3.4, 3.8)
    if c > 0:
        d.line([(W / 2 - 230, cy - 300), (W / 2 - 230 + 460 * c, cy - 300 + 560 * c)], fill=(220, 60, 50), width=26)
        d.line([(W / 2 + 230, cy - 300), (W / 2 + 230 - 460 * c, cy - 300 + 560 * c)], fill=(220, 60, 50), width=26)
    if t > 3.9: pop(im, NO, W / 2, 1560, t, 3.9, float_amp=0)
    if t > 4.4: place(im, F2, W / 2, 1720, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: wait at the table or at the counter
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("بتستنى طلبك", 110, LIGHT); T3b = text_sprite("وين؟", 140, LIME)
A3 = pill(820, 220, CREAM, "عالطاولة", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "عالكاونتر", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r32 teaser: review card, only one star fills
BG4 = Image.new("RGBA", (W, H), (240, 242, 240, 255))
CARD = Image.new("RGBA", (880, 560)); dk = ImageDraw.Draw(CARD)
dk.rounded_rectangle([0, 0, 879, 559], 40, fill=(255, 255, 255)); dk.ellipse([700, 50, 820, 170], fill=(180, 190, 190))
for k in range(3): dk.rounded_rectangle([60, 400 + k * 44, 760 - k * 160, 424 + k * 44], 12, fill=(215, 220, 218))
def star(r, fill):
    im = Image.new("RGBA", (2 * r, 2 * r)); d = ImageDraw.Draw(im)
    pts = [(r + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5), r - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=fill); return im
SG, SY = star(56, (205, 205, 200)), star(56, (250, 190, 30))
T4 = text_sprite("نجمة وحدة", 110, CHARCOAL); T4b = text_sprite("بسبب الانتظار", 84, (200, 60, 50))
F4 = pill(560, 130, TEAL, "الريل نزل", 64, LIME)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 460, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.6, 1.1))
    if q <= 0: return
    cy = 960 + (1 - q) * 200
    place(im, CARD, W / 2, cy, alpha=q)
    for k in range(5):
        x = W / 2 + 260 - k * 130
        place(im, SG, x, cy + 10)
        if k == 0:
            s = prog(t, 1.4, 1.7)
            if s > 0: place(im, SY, x, cy + 10, back(s))
    if t > 3.0: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
