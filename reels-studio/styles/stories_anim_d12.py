"""Animated stories, day 12 (24 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d12.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: how long does the customer wait
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("زبونك بيستنى", 104, TEAL); T1b = text_sprite("قديش؟", 130, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["دقيقتين", "خمس دقايق", "أكثر من عشرة"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
CLK = Image.new("RGBA", (220, 220)); dc = ImageDraw.Draw(CLK); dc.ellipse([6, 6, 214, 214], outline=TEAL, width=12)
def d1(im, t):
    pop(im, T1a, W / 2, 600, t, 0.2); pop(im, T1b, W / 2, 750, t, 0.5)
    q = prog(t, 0.0, 0.4)
    if q > 0:
        place(im, CLK, W / 2, 330, back(q))
        d = ImageDraw.Draw(im); a = t * 2.4
        d.line([(W / 2, 330), (W / 2 + 80 * math.sin(a), 330 - 80 * math.cos(a))], fill=CHARCOAL, width=10)
        d.line([(W / 2, 330), (W / 2 + 50 * math.sin(a / 12), 330 - 50 * math.cos(a / 12))], fill=CHARCOAL, width=12)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r31 teaser: three polaroids drop in
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2 = text_sprite("صباح كافيه", 110, LIGHT); T2b = text_sprite("بثلاث صور", 90, LIME)
def polaroid(tm, cap, col):
    im = Image.new("RGBA", (420, 500), (250, 248, 240, 255)); d = ImageDraw.Draw(im)
    d.rectangle([24, 24, 396, 380], fill=col)
    place(im, text_sprite(tm, 96, LIGHT, pad=4), 210, 200)
    place(im, text_sprite(cap, 50, CHARCOAL, pad=4), 210, 442)
    return im
PL = [polaroid("8:00", "طابور", (190, 70, 60)), polaroid("8:15", "صوته راح", (200, 130, 60)), polaroid("8:30", "ولا صوت", TEAL)]
POS = [(300, 810, -8), (780, 880, 6), (540, 1360, -3)]
F2 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d2(im, t):
    pop(im, T2, W / 2, 330, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 460, t, 0.5, float_amp=0)
    for k, (p, (x, y, r)) in enumerate(zip(PL, POS)):
        q = eo(prog(t, 1.0 + k * 0.6, 1.5 + k * 0.6))
        if q > 0: place(im, p, x, y - (1 - q) * 500, 1.3 - 0.3 * q, rot=r + (1 - q) * 20, alpha=q)
    if t > 3.4: place(im, F2, W / 2, 1720, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: pager or phone
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("طلبك جاهز", 110, LIGHT); T3b = text_sprite("بتحب يوصلك؟", 90, LIME)
A3 = pill(820, 220, CREAM, "بيجر يهزّ", 76, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "تلفونك يرنّ", 76, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 560, t, 0.5)
    sh = 10 * math.sin(t * 40) if 1.2 < (t % 2.0) + 1.0 < 1.5 else 0
    slide(im, A3, W / 2 + sh, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r30 teaser: retro TV with scanlines
BG4 = Image.new("RGBA", (W, H), (36, 30, 44, 255))
TV = Image.new("RGBA", (900, 760)); dt = ImageDraw.Draw(TV)
dt.rounded_rectangle([0, 0, 899, 759], 60, fill=(120, 80, 50)); dt.rounded_rectangle([50, 50, 690, 710], 70, fill=(20, 30, 30))
for k in range(2): dt.ellipse([745, 150 + k * 180, 845, 250 + k * 180], fill=(60, 40, 25))
TA = text_sprite("تعبان من", 70, LIGHT); TB = text_sprite("البيجر الهزّاز؟", 76, LIME)
F4 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
CH = text_sprite("قناة رنّة", 64, LIGHT)
def d4(im, t):
    pop(im, CH, W / 2, 330, t, 0.2, float_amp=0)
    q = eo(prog(t, 0.2, 0.8))
    if q <= 0: return
    x0, y0 = W / 2 - 450, 950 - 380 + (1 - q) * 200
    place(im, TV, W / 2, 950 + (1 - q) * 200, alpha=q)
    on = prog(t, 1.0, 1.3)
    if on > 0:
        d = ImageDraw.Draw(im); cx, cy = x0 + 370, y0 + 380
        hh = 320 * on
        d.rectangle([x0 + 70, cy - hh, x0 + 670, cy + hh], fill=(30, 110, 100))
        if on >= 1:
            place(im, TA, cx, cy - 70); place(im, TB, cx + 6 * math.sin(t * 30) * (t % 1 < 0.3), cy + 50)
            for k in range(0, 640, 12): d.line([(x0 + 70, cy - 320 + k), (x0 + 670, cy - 320 + k)], fill=(10, 60, 55), width=2)
    if t > 3.0: place(im, F4, W / 2, 1600, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
