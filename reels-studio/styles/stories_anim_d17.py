"""Animated stories, day 17 (29 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d17.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: how many steps per order
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("موظفك بيمشي", 104, TEAL); T1b = text_sprite("قديش باليوم؟", 116, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["شوي", "كثير", "ما بقعد أبداً"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
SHOE = Image.new("RGBA", (120, 70)); dsh = ImageDraw.Draw(SHOE)
dsh.rounded_rectangle([0, 10, 119, 60], 26, fill=TEAL); dsh.rectangle([0, 50, 119, 69], fill=CHARCOAL)
def d1(im, t):
    for k in range(4):
        q = prog(t, 0.1 + k * 0.25, 0.35 + k * 0.25)
        if q > 0: place(im, SHOE, W / 2 - 240 + k * 160, 340 + (30 if k % 2 else -30), back(q), rot=-10)
    pop(im, T1a, W / 2, 600, t, 0.3); pop(im, T1b, W / 2, 750, t, 0.6)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.1 + k * 0.25)
    if t > 2.3: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("الزبون بيحب", 110, LIGHT); T3b = text_sprite("يستنى وين؟", 120, LIME)
A3 = pill(820, 220, CREAM, "جوّا المحل", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "برّا بالهوا", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 pager-amman teaser: the last pager blinks out, phone takes over
BG4 = Image.new("RGBA", (W, H), (36, 30, 44, 255))
T4 = text_sprite("آخر بيجر", 120, LIGHT); T4b = text_sprite("بعمّان", 110, LIME)
PG = Image.new("RGBA", (300, 380)); dpg = ImageDraw.Draw(PG)
dpg.rounded_rectangle([0, 0, 299, 379], 60, fill=(70, 70, 80)); dpg.rounded_rectangle([40, 40, 259, 200], 24, fill=(20, 20, 24))
for i in range(3):
    for j in range(2): dpg.ellipse([60 + i * 70, 240 + j * 60, 100 + i * 70, 280 + j * 60], fill=(110, 110, 120))
LED_ON = Image.new("RGBA", (60, 60)); ImageDraw.Draw(LED_ON).ellipse([0, 0, 59, 59], fill=(255, 70, 60))
PHN = Image.new("RGBA", (300, 520)); dph = ImageDraw.Draw(PHN)
dph.rounded_rectangle([0, 0, 299, 519], 50, fill=(60, 60, 66)); dph.rounded_rectangle([18, 18, 281, 501], 36, fill=(245, 245, 240))
place(PHN, text_sprite("طلبك جاهز", 44, TEAL, pad=2), 150, 230)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 470, t, 0.5, float_amp=0)
    out = prog(t, 2.6, 3.4)
    x = W / 2 - out * 220
    if t > 0.7: place(im, PG, x, 950, alpha=max(0.25, 1 - out * 0.75), rot=out * -8)
    if t > 0.9 and t < 2.6 and int(t * 4) % 2 == 0: place(im, LED_ON, x, 820)
    pq = eo(prog(t, 3.2, 3.8))
    if pq > 0: place(im, PHN, W / 2 + 240 - (1 - pq) * 0, 980 + (1 - pq) * 400, alpha=pq, rot=6 * math.sin(t * 18) if 3.8 < t < 4.6 else 0)
    if t > 4.6: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
