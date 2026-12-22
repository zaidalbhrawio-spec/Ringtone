"""Animated stories, day 11 (23 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d11.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: busiest time of day
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("أكثر وقت زحمة", 104, TEAL); T1b = text_sprite("عندك؟", 130, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 64, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["الصبح", "الظهر", "المسا"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
def d1(im, t):
    pop(im, T1a, W / 2, 560, t, 0.2); pop(im, T1b, W / 2, 710, t, 0.5)
    for k, o in enumerate(O1): slide(im, o, W / 2, 960 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1600, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r29 teaser: bars grow, calling names eats the hour
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2a = text_sprite("ساعة الزحمة", 110, LIGHT); T2b = text_sprite("وين بتروح؟", 100, LIME)
BARS = [("ينادي", 0.95, (255, 95, 80)), ("يدوّر", 0.6, (255, 160, 90)), ("يحضّر", 0.3, LIME)]
BL = [text_sprite(n, 54, LIGHT) for n, _, _ in BARS]
F2 = text_sprite("الريل نزل", 70, LIME)
def d2(im, t):
    d = ImageDraw.Draw(im)
    pop(im, T2a, W / 2, 400, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 530, t, 0.5, float_amp=0)
    base_y, maxh = 1330, 600
    for k, (n, v, col) in enumerate(BARS):
        x = W - 260 - k * 280
        h = maxh * v * eo(prog(t, 1.0 + k * 0.3, 2.2 + k * 0.3))
        if h > 2: d.rounded_rectangle([x - 90, base_y - h, x + 90, base_y], 24, fill=col)
        place(im, BL[k], x, base_y + 60)
    d.line([(120, base_y), (W - 120, base_y)], fill=LIGHT, width=4)
    if t > 4.0: place(im, F2, W / 2, 1600, 1 + 0.06 * math.sin(t * 5))

# 3 16:00 light this-or-that: coffee or tea
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("الصبح بتشرب", 110, LIGHT); T3b = text_sprite("شو؟", 140, LIME)
A3 = pill(820, 220, CREAM, "قهوة", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "شاي", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r28 teaser: newspaper unfolds, URGENT stamp
PAPER = (238, 232, 218)
BG4 = Image.new("RGBA", (W, H), (30, 30, 32, 255))
NP = Image.new("RGBA", (860, 1060), PAPER + (255,)); dn = ImageDraw.Draw(NP)
place(NP, text_sprite("جريدة الكاونتر", 80, CHARCOAL, pad=4), 430, 90); dn.line([(40, 160), (820, 160)], fill=CHARCOAL, width=5)
place(NP, text_sprite("كافيه بعمّان", 88, CHARCOAL, pad=4), 430, 330)
place(NP, text_sprite("بطّل يصرّخ أسماء", 88, CHARCOAL, pad=4), 430, 450)
for k in range(6): dn.rectangle([60, 590 + k * 60, 800 - (k % 3) * 120, 615 + k * 60], fill=(190, 184, 170))
STAMP = text_sprite("عاجل", 120, (210, 40, 40), stroke=4, stroke_color=(210, 40, 40))
F4 = pill(620, 130, LIME, "الخبر الساعة 6", 62, TEAL)
def d4(im, t):
    q = eo(prog(t, 0.1, 0.8))
    if q > 0: place(im, NP, W / 2, 860 + (1 - q) * 300, 0.6 + 0.4 * q, rot=(1 - q) * 25 - 2, alpha=q)
    sq = prog(t, 1.4, 1.65)
    if sq > 0: place(im, STAMP, W / 2 + 200, 1150, 2.2 - 1.2 * sq, rot=-14, alpha=min(1, sq * 2))
    if t > 3.0: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
