"""Animated stories, day 14 (26 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d14.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

import random
# 1 12:00 owner question: staff at the counter
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("كم موظف عندك", 104, TEAL); T1b = text_sprite("عالكاونتر؟", 120, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["واحد", "اثنين", "ثلاثة وأكثر"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
def person(col):
    im = Image.new("RGBA", (120, 200)); d = ImageDraw.Draw(im)
    d.ellipse([30, 0, 90, 60], fill=col); d.rounded_rectangle([10, 70, 110, 200], 40, fill=col); return im
PP = [person(c) for c in (TEAL, (42, 107, 107), LIME)]
def d1(im, t):
    for k, p in enumerate(PP):
        q = prog(t, 0.0 + k * 0.15, 0.4 + k * 0.15)
        if q > 0: place(im, p, W / 2 + (k - 1) * 150, 330 + 8 * math.sin(t * 3 + k), back(q))
    pop(im, T1a, W / 2, 600, t, 0.4); pop(im, T1b, W / 2, 750, t, 0.7)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.1 + k * 0.25)
    if t > 2.3: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r36 teaser: speech bubbles pile up
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2 = text_sprite("كل دقيقة", 110, LIGHT); T2b = text_sprite("نفس السؤال", 100, LIME)
def bubble(size):
    tx = text_sprite("خلص؟", size, CHARCOAL, pad=4)
    w, h = tx.size[0] + 80, tx.size[1] + 50
    im = Image.new("RGBA", (w, h + 30)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h], h // 2, fill=LIGHT); d.polygon([(w * 0.3, h - 2), (w * 0.3 + 40, h - 2), (w * 0.25, h + 28)], fill=LIGHT)
    place(im, tx, w / 2, h / 2); return im
rnd = random.Random(7)
ORDER = [4, 0, 8, 2, 6, 1, 7, 3, 5]
BUB = [(bubble(rnd.choice([56, 64, 72])), 250 + (g % 3) * 290 + rnd.uniform(-30, 30), 800 + (g // 3) * 290 + rnd.uniform(-30, 30), rnd.uniform(-8, 8), 0.9 + k * 0.45) for k, g in enumerate(ORDER)]
F2 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d2(im, t):
    pop(im, T2, W / 2, 330, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 470, t, 0.5, float_amp=0)
    for b, x, y, r, t0 in BUB:
        q = prog(t, t0, t0 + 0.25)
        if q > 0: place(im, b, x, y, back(q), rot=r)
    if t > 5.2: place(im, F2, W / 2, 1680, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: what the customer does while waiting
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("وإنت بتستنى", 110, LIGHT); T3b = text_sprite("شو بتعمل؟", 120, LIME)
A3 = pill(820, 220, CREAM, "بقلّب تلفوني", 76, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "بحكي مع صحابي", 76, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r34 teaser: phone feed scrolling rival cafes
BG4 = Image.new("RGBA", (W, H), (36, 30, 44, 255))
T4 = text_sprite("زبونك بيستنى", 104, LIGHT); T4b = text_sprite("وبيتفرّج على مين؟", 92, LIME)
PHW, PHH = 560, 940
FRAME = Image.new("RGBA", (PHW, PHH)); dfr = ImageDraw.Draw(FRAME)
dfr.rounded_rectangle([0, 0, PHW - 1, PHH - 1], 70, outline=(70, 70, 78), width=26)
CARDS = []
for k in range(6):
    c = Image.new("RGBA", (460, 330)); dc = ImageDraw.Draw(c)
    dc.rounded_rectangle([0, 0, 459, 329], 26, fill=(255, 255, 255))
    dc.rounded_rectangle([20, 20, 439, 230], 18, fill=[(200, 120, 80), (120, 160, 140), (210, 170, 90)][k % 3])
    place(c, text_sprite("كافيه ثاني", 46, CHARCOAL, pad=2), 300, 280)
    dc.ellipse([40, 258, 84, 302], fill=(230, 60, 80))
    CARDS.append(c)
F4 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 300, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 430, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.6, 1.1))
    if q <= 0: return
    cy = 1050 + (1 - q) * 300
    scr = Image.new("RGBA", (PHW - 52, PHH - 52), (245, 245, 240, 255))
    off = max(0, t - 1.3) * 260
    for k, c in enumerate(CARDS):
        y = 200 + k * 360 - off % (360 * 3)
        place(scr, c, (PHW - 52) / 2, y)
    m = Image.new("L", scr.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, scr.size[0] - 1, scr.size[1] - 1], 48, fill=255)
    scr.putalpha(m)
    place(im, scr, W / 2, cy, alpha=q); place(im, FRAME, W / 2, cy, alpha=q)
    if t > 3.2: place(im, F4, W / 2, 1650 + 0 * t, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
