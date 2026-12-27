"""Animated stories, day 16 (28 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d16.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: do customers add extras
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("زبونك بيطلب", 104, TEAL); T1b = text_sprite("إشي زيادة؟", 120, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["دايماً", "أحياناً", "نادراً"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
PLUS = Image.new("RGBA", (200, 200)); dpl = ImageDraw.Draw(PLUS)
dpl.ellipse([0, 0, 199, 199], fill=LIME); dpl.rectangle([88, 45, 112, 155], fill=TEAL); dpl.rectangle([45, 88, 155, 112], fill=TEAL)
def d1(im, t):
    q = prog(t, 0.0, 0.4)
    if q > 0: place(im, PLUS, W / 2, 330, back(q) * (1 + 0.06 * math.sin(t * 5)))
    pop(im, T1a, W / 2, 600, t, 0.2); pop(im, T1b, W / 2, 750, t, 0.5)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r37 teaser: offer card slides onto the waiting customer's phone
BG2 = Image.new("RGBA", (W, H), CHARCOAL + (255,))
T2 = text_sprite("وقت الانتظار", 104, LIGHT); T2b = text_sprite("بيصير بيعة زيادة", 92, LIME)
PH = Image.new("RGBA", (560, 900)); dp = ImageDraw.Draw(PH)
dp.rounded_rectangle([0, 0, 559, 899], 70, fill=(60, 60, 66)); dp.rounded_rectangle([24, 24, 535, 875], 52, fill=(245, 245, 240))
place(PH, text_sprite("طلبك رقم", 50, CHARCOAL, pad=4), 280, 140); place(PH, text_sprite("47", 150, TEAL, pad=4), 280, 270)
place(PH, text_sprite("بيتحضّر…", 46, (120, 120, 120), pad=4), 280, 400)
OFF = Image.new("RGBA", (460, 300)); do = ImageDraw.Draw(OFF)
do.rounded_rectangle([0, 0, 459, 299], 34, fill=TEAL)
place(OFF, text_sprite("عرض اليوم", 50, LIME, pad=4), 230, 70); place(OFF, text_sprite("كيكة مع قهوتك", 52, LIGHT, pad=4), 230, 150)
ADD = pill(300, 80, LIME, "أضيف", 44, TEAL); place(OFF, ADD, 230, 245)
F2 = pill(560, 130, LIME, "الريل نزل", 64, TEAL)
def d2(im, t):
    pop(im, T2, W / 2, 300, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 430, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.6, 1.1))
    if q <= 0: return
    cy = 1030 + (1 - q) * 300
    place(im, PH, W / 2, cy, alpha=q)
    oq = eo(prog(t, 1.8, 2.3))
    if oq > 0: place(im, OFF, W / 2 + (1 - oq) * 600, cy + 230, 1 + (0.04 * math.sin(t * 6) if t > 2.6 else 0))
    if t > 3.4: place(im, F2, W / 2, 1720, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: cash or card
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("بتدفع", 120, LIGHT); T3b = text_sprite("كيف؟", 140, LIME)
A3 = pill(820, 220, CREAM, "كاش", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "بطاقة", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 papercut albukhar teaser: steam fades, food goes bad, then follow ask
BG4 = Image.new("RGBA", (W, H), (36, 30, 44, 255))
T4 = text_sprite("هالبخار", 120, LIGHT); T4b = text_sprite("هو طعم شغلك", 100, LIME)
def item(lbl):
    im = Image.new("RGBA", (300, 330)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 299, 329], 36, fill=(245, 245, 240))
    place(im, text_sprite(lbl, 54, CHARCOAL, pad=4), 150, 275); return im
ITEMS = [item(x) for x in ("القهوة", "البطاطا", "الجبنة")]
dI = ImageDraw.Draw(ITEMS[0]); dI.polygon([(95, 70), (205, 70), (190, 200), (110, 200)], fill=(120, 75, 45)); dI.rectangle([88, 60, 212, 76], fill=TEAL)
dI = ImageDraw.Draw(ITEMS[1]); dI.polygon([(90, 120), (210, 120), (195, 210), (105, 210)], fill=(200, 50, 45))
for k in range(5): dI.rectangle([100 + k * 22, 60 + (k % 2) * 15, 114 + k * 22, 130], fill=(240, 190, 60))
dI = ImageDraw.Draw(ITEMS[2]); dI.polygon([(70, 200), (230, 200), (230, 110)], fill=(250, 200, 70))
AFTER = [text_sprite(x, 62, (230, 90, 80)) for x in ("بتصير مُرّة", "بتطرى", "بتجمد")]
STEAM4 = Image.new("RGBA", (140, 120)); ds = ImageDraw.Draw(STEAM4)
for k in range(3): ds.arc([15 + k * 38, 0, 58 + k * 38, 110], 110, 250, fill=(240, 240, 240), width=8)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 470, t, 0.5, float_amp=0)
    for k, it in enumerate(ITEMS):
        x = W / 2 + (1 - k) * 330
        pop(im, it, x, 900, t, 0.8 + k * 0.25, float_amp=0)
        fade = prog(t, 2.2 + k * 0.4, 2.8 + k * 0.4)
        if t > 1.0 + k * 0.25 and fade < 1: place(im, STEAM4, x, 670 + 6 * math.sin(t * 4 + k), alpha=1 - fade)
        if fade >= 1: pop(im, AFTER[k], x, 1130, t, 2.8 + k * 0.4, float_amp=0)
    if t > 4.6: place(im, F4, W / 2, 1500, 1 + 0.05 * math.sin(t * 5))

import sys as _s
ONLY = [int(x) for x in _s.argv[2:]] or [1, 2, 3, 4]
for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    if n not in ONLY: continue
    render(n, bg, fn); print("story", n)
