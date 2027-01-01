"""Animated stories, day 21 (2 Jan), أبو كرم as host: less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d21.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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



# 1 12:00 أبو كرم asks about the terrace customer
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("زبونك عالتراس", 96, TEAL); T1b = text_sprite("كيف بيعرف إنه طلبه جاهز؟", 66, CHARCOAL)
O1 = [pill(820, 140, TEAL, s, 58, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["الموظف بيطلعله", "بيضل يسأل", "ما بيعرف"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
AK1 = ak("stand", 600)
def d1(im, t):
    pop(im, T1a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T1b, W / 2, 420, t, 0.5, float_amp=0)
    for k, o in enumerate(O1): slide(im, o, W / 2, 620 + k * 170, t, 1.0 + k * 0.25)
    slide(im, AK1, 300, 1400, t, 0.4, dx=-500, dur=0.6)
    if t > 2.2: place(im, F1, 760, 1400, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 terrace reel teaser: breaking-news stamp, clock runs, cup waits
BG2 = Image.new("RGBA", (W, H), (244, 240, 228, 255))
ST = pill(360, 150, (210, 40, 50), "عاجل", 90, LIGHT)
T2a = text_sprite("زبون عالتراس من أربعين دقيقة", 64, CHARCOAL); T2b = text_sprite("وطلبه جاهز من زمان", 72, TEAL)
CUP = Image.new("RGBA", (220, 220)); dc = ImageDraw.Draw(CUP)
dc.rectangle([30, 60, 170, 200], fill=TEAL); dc.rectangle([170, 90, 210, 160], outline=TEAL, width=16); dc.rectangle([30, 60, 170, 84], fill=(120, 80, 50))
TAG = pill(220, 80, LIME, "جاهز", 46, TEAL)
F2 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d2(im, t):
    pop(im, ST, W / 2, 300, t, 0.1, float_amp=0)
    pop(im, T2a, W / 2, 470, t, 0.5, float_amp=0); pop(im, T2b, W / 2, 580, t, 0.8, float_amp=0)
    q = back(prog(t, 1.1, 1.5))
    if q > 0:
        r = 160 * q; cx, cy = W / 2 - 200, 950; d = ImageDraw.Draw(im)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=CHARCOAL, width=10)
        a = max(0, t - 1.5) * 4.0
        d.line([cx, cy, cx + 0.8 * r * math.sin(a), cy - 0.8 * r * math.cos(a)], fill=(210, 40, 50), width=10)
        d.line([cx, cy, cx + 0.5 * r * math.sin(a / 12), cy - 0.5 * r * math.cos(a / 12)], fill=CHARCOAL, width=12)
    if t > 1.6: pop(im, CUP, W / 2 + 200, 980, t, 1.6, float_amp=0)
    if t > 2.2: pop(im, TAG, W / 2 + 200, 820, t, 2.2)
    if t > 3.6: place(im, F2, W / 2, 1500, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: staff at rush hour
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("موظفك بالزحمة", 110, LIGHT); T3b = text_sprite("وقته رايح على شو؟", 96, LIME)
A3 = pill(820, 220, CREAM, "على النداء", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "على الطلبات", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 math reel teaser: 10 seconds x 200 orders = two days a month
BG4 = Image.new("RGBA", (W, H), (26, 26, 30, 255))
T4 = text_sprite("احسبها معنا", 110, LIME)
N1 = text_sprite("10", 150, LIGHT); L1 = text_sprite("ثواني نداء", 50, LIGHT)
X = text_sprite("×", 110, LIME)
N2 = text_sprite("200", 150, LIGHT); L2 = text_sprite("طلب باليوم", 50, LIGHT)
EQ = text_sprite("يعني يومين شغل بالشهر", 70, LIME); EQ2 = text_sprite("بس نداء", 70, LIGHT)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0)
    pop(im, N1, W / 2 + 280, 720, t, 0.8, float_amp=0); pop(im, L1, W / 2 + 280, 840, t, 1.0, float_amp=0)
    pop(im, X, W / 2, 730, t, 1.3, float_amp=0)
    pop(im, N2, W / 2 - 280, 720, t, 1.6, float_amp=0); pop(im, L2, W / 2 - 280, 840, t, 1.8, float_amp=0)
    pop(im, EQ, W / 2, 1100, t, 2.6, float_amp=0); pop(im, EQ2, W / 2, 1210, t, 3.0, float_amp=0)
    if t > 4.0: place(im, F4, W / 2, 1520, 1 + 0.05 * math.sin(t * 5))

ONLY = set(int(a) for a in sys.argv[2:]) or {1, 2, 3, 4}
for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    if n in ONLY: render(n, bg, fn); print("story", n)
