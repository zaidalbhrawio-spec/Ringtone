"""Animated stories, day 22 (3 Jan), أبو كرم as host: less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d22.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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




# 1 12:00 أبو كرم asks: how often a wrong name is called
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("بمحلّك كم مرة باليوم", 88, TEAL); T1b = text_sprite("بيطلع اسم غلط؟", 90, CHARCOAL)
O1 = [pill(820, 140, TEAL, s, 58, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["ولا مرة", "كم مرة", "كل ساعة"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
AK1 = ak("tablet", 600)
def d1(im, t):
    pop(im, T1a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T1b, W / 2, 420, t, 0.5, float_amp=0)
    for k, o in enumerate(O1): slide(im, o, W / 2, 620 + k * 170, t, 1.0 + k * 0.25)
    slide(im, AK1, 300, 1400, t, 0.4, dx=-500, dur=0.6)
    if t > 2.2: place(im, F1, 760, 1400, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 doctor episode teaser: symptom chart, diagnosis stamp
BG2 = Image.new("RGBA", (W, H), (236, 244, 246, 255))
T2a = text_sprite("محلّك تعبان؟", 100, TEAL); T2b = text_sprite("أبو كرم أخده عالدكتورة", 72, CHARCOAL)
CARD = Image.new("RGBA", (600, 560)); dcd = ImageDraw.Draw(CARD); dcd.rounded_rectangle([0, 0, 599, 559], 30, fill=(255, 255, 255), outline=TEAL, width=6)
place(CARD, text_sprite("الأعراض", 56, TEAL), 300, 70)
SYM = [text_sprite(s, 48, CHARCOAL) for s in ["صوت مبحوح", "ضغط عالي عالكاونتر", "زباين ما بترجع"]]
STAMP = pill(520, 120, (210, 40, 50), "التشخيص: نداء مزمن", 50, LIGHT)
AK2 = ak("sad", 620)
F2 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d2(im, t):
    pop(im, T2a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 420, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.7, 1.1))
    if q > 0: place(im, CARD, 720, 900, alpha=q)
    for k, s in enumerate(SYM):
        if t > 1.2 + k * 0.4: pop(im, s, 720, 840 + k * 110, t, 1.2 + k * 0.4, float_amp=0)
    if t > 2.8: pop(im, STAMP, 720, 1250, t, 2.8, float_amp=0)
    if t > 1.0: place(im, AK2, 250, 1050)
    if t > 4.0: place(im, F2, W / 2, 1530, 1 + 0.05 * math.sin(t * 5))
    if t > 4.4: place(im, SUB, W / 2, 1650)

# 3 16:00 this-or-that: call by name or by number
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("بمحلّك بتنادي", 110, LIGHT); T3b = text_sprite("الزبون كيف؟", 120, LIME)
A3 = pill(820, 220, CREAM, "باسمه", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "برقم طلبه", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 week-without-names teaser: three Mohammads turn at once
BG4 = Image.new("RGBA", (W, H), (30, 30, 36, 255))
T4 = text_sprite("ثلاث زباين اسمهم محمد", 80, LIGHT); T4b = text_sprite("والباريستا نادى محمد", 72, LIME)
BUB = pill(380, 130, LIGHT, "محمد؟", 64, CHARCOAL)
T4c = text_sprite("جرّبنا أسبوع بدون ولا اسم", 66, LIGHT)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 460, t, 0.5, float_amp=0)
    d = ImageDraw.Draw(im)
    for k in range(3):
        x = W / 2 - 300 + k * 300
        if t > 0.8 + k * 0.15:
            d.rounded_rectangle([x - 90, 880, x + 90, 1120], 60, fill=TEAL)
            d.ellipse([x - 70, 700, x + 70, 840], fill=(240, 200, 160))
            turn = 1 if t > 1.9 else 0
            ex = 18 * turn
            for dx in (-25, 25): d.ellipse([x + dx + ex - 9, 750, x + dx + ex + 9, 770], fill=CHARCOAL)
            if t > 1.9 + k * 0.1: pop(im, BUB.resize((260, 90)), x, 620, t, 1.9 + k * 0.1, float_amp=0)
    if t > 3.2: pop(im, T4c, W / 2, 1290, t, 3.2, float_amp=0)
    if t > 4.2: place(im, F4, W / 2, 1520, 1 + 0.05 * math.sin(t * 5))

ONLY = set(int(a) for a in sys.argv[2:]) or {1, 2, 3, 4}
for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    if n in ONLY: render(n, bg, fn); print("story", n)
