"""Animated stories, day 20 (1 Jan), أبو كرم as host: less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d20.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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



import os
AKD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ak")
def ak(name, h):
    im = Image.open(f"{AKD}/{name}.png").convert("RGBA"); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
SUB = text_sprite("عشان تشوف شو بيعمل أبو كرم بكرا", 50, TEAL)


# 1 12:00 أبو كرم asks: first thing you change this year
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("أول يوم بالسنة", 96, TEAL); T1b = text_sprite("شو أول إشي بتغيّره بمحلّك؟", 66, CHARCOAL)
O1 = [pill(820, 140, TEAL, s, 58, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["الطابور عالكاونتر", "المنيو", "طريقة النداء"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
AK1 = ak("tablet", 600)
def d1(im, t):
    pop(im, T1a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T1b, W / 2, 420, t, 0.5, float_amp=0)
    for k, o in enumerate(O1): slide(im, o, W / 2, 620 + k * 170, t, 1.0 + k * 0.25)
    slide(im, AK1, 300, 1400, t, 0.4, dx=-500, dur=0.6)
    if t > 2.2: place(im, F1, 760, 1400, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 resolutions teaser: three resolutions get crossed out
BG2 = Image.new("RGBA", (W, H), CREAM + (255,))
T2a = text_sprite("قرارات أبو كرم", 100, TEAL); T2b = text_sprite("لسنة 2027", 90, CHARCOAL)
RES = ["أشرب قهوتي سخنة", "ما أركض بين الطاولات", "ما أصرّخ ولا اسم"]
RS = [text_sprite(s, 54, CHARCOAL) for s in RES]
CARD = Image.new("RGBA", (620, 520)); dcd = ImageDraw.Draw(CARD); dcd.rounded_rectangle([0, 0, 619, 519], 30, fill=(255, 255, 255), outline=TEAL, width=6)
AK2 = ak("sad", 640)
F2 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d2(im, t):
    pop(im, T2a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 420, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.7, 1.1))
    if q > 0: place(im, CARD, 700, 900, alpha=q)
    d = ImageDraw.Draw(im)
    for k, s in enumerate(RS):
        y = 760 + k * 140
        if t > 1.0 + k * 0.3: place(im, s, 700, y)
        x = prog(t, 2.4 + k * 0.5, 2.8 + k * 0.5)
        if x > 0:
            w = s.width + 20; d.line([700 + w / 2, y, 700 + w / 2 - w * x, y], fill=(220, 50, 60), width=10)
    if t > 1.6: place(im, AK2, 250, 1060)
    if t > 4.4: place(im, F2, W / 2, 1530, 1 + 0.05 * math.sin(t * 5))
    if t > 4.8: place(im, SUB, W / 2, 1650)

# 3 16:00 this-or-that: where does your customer wait
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("بمحلّك الزبون", 110, LIGHT); T3b = text_sprite("بيستنى كيف؟", 120, LIME)
A3 = pill(820, 220, CREAM, "واقف عالكاونتر", 76, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "قاعد براحته", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 clinic reel teaser: anxious waiting room, then the phone calls your turn
BG4 = Image.new("RGBA", (W, H), (232, 240, 242, 255))
T4 = text_sprite("لو عندك عيادة", 110, TEAL); T4b = text_sprite("ليش المريض خايف يروح دوره؟", 64, CHARCOAL)
CH = Image.new("RGBA", (200, 220)); dch = ImageDraw.Draw(CH); dch.rounded_rectangle([10, 100, 190, 150], 16, fill=TEAL); dch.rectangle([20, 150, 36, 220], fill=TEAL); dch.rectangle([164, 150, 180, 220], fill=TEAL); dch.rounded_rectangle([10, 0, 190, 110], 20, fill=(0, 90, 90))
PHN = Image.new("RGBA", (300, 520)); dph = ImageDraw.Draw(PHN)
dph.rounded_rectangle([0, 0, 299, 519], 50, fill=(60, 60, 66)); dph.rounded_rectangle([18, 18, 281, 501], 36, fill=(245, 245, 240))
place(PHN, text_sprite("دورك قرّب", 44, TEAL, pad=2), 150, 230)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 470, t, 0.5, float_amp=0)
    d = ImageDraw.Draw(im)
    for k in range(3):
        x = W / 2 - 280 + k * 280
        if t > 0.7 + k * 0.15:
            place(im, CH, x, 780)
            if k != 1 or t < 3.0:
                hy = 640 + 6 * math.sin(t * 6 + k); d.ellipse([x - 55, hy - 55, x + 55, hy + 55], fill=(240, 200, 160))
                ex = 12 * math.sin(t * 3 + k * 2)
                for dx in (-20, 20): d.ellipse([x + dx + ex - 7, hy - 12, x + dx + ex + 7, hy + 2], fill=CHARCOAL)
    pq = eo(prog(t, 2.2, 2.8))
    if pq > 0: place(im, PHN, W / 2, 1250 + (1 - pq) * 300, alpha=pq, rot=6 * math.sin(t * 18) if 2.8 < t < 3.4 else 0)
    if t > 4.2: place(im, F4, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

ONLY = set(int(a) for a in sys.argv[2:]) or {1, 2, 3, 4}
for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    if n in ONLY: render(n, bg, fn); print("story", n)
