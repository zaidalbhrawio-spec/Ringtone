"""Animated stories, day 15 (27 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d15.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: when an order is late
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("لما الطلب يتأخر", 100, TEAL); T1b = text_sprite("شو بتعمل؟", 120, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["بعتذر", "بعطيه إشي ببلاش", "ولا إشي"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
HG = Image.new("RGBA", (200, 260)); dh = ImageDraw.Draw(HG)
dh.rectangle([10, 0, 190, 22], fill=TEAL); dh.rectangle([10, 238, 190, 260], fill=TEAL)
dh.polygon([(30, 22), (170, 22), (100, 130)], fill=LIME); dh.polygon([(100, 130), (30, 238), (170, 238)], fill=(42, 107, 107))
def d1(im, t):
    q = prog(t, 0.0, 0.4)
    if q > 0: place(im, HG, W / 2, 330, back(q), rot=(t * 40) % 180 if t > 1.5 else 0)
    pop(im, T1a, W / 2, 600, t, 0.2); pop(im, T1b, W / 2, 750, t, 0.5)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r35 teaser: grid of cups, steam fades one by one
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2 = text_sprite("كاسات بتبرد", 110, LIGHT); T2b = text_sprite("بلا صاحب", 100, LIME)
def cup(col):
    im = Image.new("RGBA", (170, 170)); d = ImageDraw.Draw(im)
    d.polygon([(20, 40), (150, 40), (130, 160), (40, 160)], fill=col); d.rectangle([14, 30, 156, 48], fill=(250, 248, 240))
    return im
HOT, COLD = cup(LIME), cup((110, 110, 115))
STEAM = Image.new("RGBA", (120, 110)); dst = ImageDraw.Draw(STEAM)
for k in range(3): dst.arc([10 + k * 35, 0, 50 + k * 35, 100], 110, 250, fill=(240, 240, 240), width=7)
CELLS = [(260 + (k % 3) * 280, 760 + (k // 3) * 250) for k in range(12)]
F2 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d2(im, t):
    pop(im, T2, W / 2, 330, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 470, t, 0.5, float_amp=0)
    for k, (x, y) in enumerate(CELLS):
        q = prog(t, 0.7 + k * 0.06, 1.0 + k * 0.06)
        if q <= 0: continue
        cold = prog(t, 1.8 + k * 0.28, 2.1 + k * 0.28)
        place(im, COLD if cold >= 1 else HOT, x, y + 30, back(q))
        if cold < 1: place(im, STEAM, x, y - 70 + 6 * math.sin(t * 4 + k), alpha=1 - cold)
    if t > 5.4: place(im, F2, W / 2, 1720, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: busiest day
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("أكثر يوم زحمة", 104, LIGHT); T3b = text_sprite("عندك؟", 140, LIME)
A3 = pill(820, 220, CREAM, "الخميس", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "الجمعة", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r33 teaser: takeaway customer waits anywhere, phone rings
BG4 = Image.new("RGBA", (W, H), (36, 30, 44, 255))
T4 = text_sprite("زبون السفري", 110, LIGHT); T4b = text_sprite("بيستنى وين ما بدّه", 92, LIME)
def tile(lbl, col):
    im = Image.new("RGBA", (290, 330)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 289, 329], 36, fill=col)
    place(im, text_sprite(lbl, 50, LIGHT, pad=4), 145, 270)
    return im
TL = [tile("بالسيارة", (42, 107, 107)), tile("عالرصيف", (120, 80, 50)), tile("بمحل جنبك", (80, 60, 110))]
def icon_car():
    im = Image.new("RGBA", (180, 120)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 30, 179, 95], 24, fill=LIGHT); d.rounded_rectangle([35, 0, 145, 50], 20, fill=LIGHT)
    d.ellipse([20, 75, 65, 120], fill=CHARCOAL); d.ellipse([115, 75, 160, 120], fill=CHARCOAL); return im
def icon_bench():
    im = Image.new("RGBA", (180, 120)); d = ImageDraw.Draw(im)
    d.rectangle([0, 20, 179, 40], fill=LIGHT); d.rectangle([0, 55, 179, 75], fill=LIGHT)
    d.rectangle([15, 75, 35, 120], fill=LIGHT); d.rectangle([145, 75, 165, 120], fill=LIGHT); return im
def icon_shop():
    im = Image.new("RGBA", (180, 140)); d = ImageDraw.Draw(im)
    d.polygon([(0, 40), (180, 40), (160, 0), (20, 0)], fill=LIME); d.rectangle([15, 40, 165, 140], fill=LIGHT)
    d.rectangle([70, 80, 110, 140], fill=CHARCOAL); return im
for tl, ic in zip(TL, (icon_car(), icon_bench(), icon_shop())): place(tl, ic, 145, 120)
BELL = Image.new("RGBA", (200, 200)); db = ImageDraw.Draw(BELL)
db.pieslice([30, 20, 170, 180], 180, 360, fill=LIME); db.rectangle([30, 100, 170, 150], fill=LIME)
db.rectangle([15, 145, 185, 165], fill=LIME); db.ellipse([80, 160, 120, 198], fill=LIME)
F4 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 470, t, 0.5, float_amp=0)
    for k, tl in enumerate(TL):
        x = W / 2 + (1 - k) * 320
        pop(im, tl, x, 860, t, 0.8 + k * 0.3, float_amp=4)
    q = prog(t, 2.2, 2.5)
    if q > 0: place(im, BELL, W / 2, 1260, back(q), rot=14 * math.sin(t * 18) if t > 2.5 else 0)
    if t > 3.2: place(im, F4, W / 2, 1600, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
