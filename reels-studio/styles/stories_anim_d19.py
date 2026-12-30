"""Animated stories, day 19 (31 Dec), أبو كرم as host: less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d19.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 أبو كرم asks owners about 2027
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("أبو كرم بيسألك", 96, TEAL); T1b = text_sprite("شو قرار محلّك لسنة 2027؟", 74, CHARCOAL)
O1 = [pill(820, 140, TEAL, s, 58, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["بطّل صريخ أسامي", "زبون أكثر بالزحمة", "زبون بيرجع أكثر"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
AK1 = ak("present", 600)
def d1(im, t):
    pop(im, T1a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T1b, W / 2, 420, t, 0.5, float_amp=0)
    for k, o in enumerate(O1): slide(im, o, W / 2, 620 + k * 170, t, 1.0 + k * 0.25)
    slide(im, AK1, 300, 1400, t, 0.4, dx=-500, dur=0.6)
    if t > 2.2: place(im, F1, 760, 1400, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 museum episode teaser
BG2 = Image.new("RGBA", (W, H), CREAM + (255,))
T2a = text_sprite("حلقة جديدة من أبو كرم", 84, TEAL); T2b = text_sprite("سنة 2050 بالمتحف", 100, CHARCOAL)
CASE = Image.new("RGBA", (440, 560)); dc = ImageDraw.Draw(CASE)
dc.rectangle([0, 470, 439, 559], fill=(120, 96, 70)); dc.rectangle([20, 20, 419, 470], fill=(225, 238, 240, 150), outline=(160, 180, 185), width=8)
MIC = Image.new("RGBA", (140, 300)); dm = ImageDraw.Draw(MIC)
dm.rounded_rectangle([30, 0, 110, 120], 40, fill=(90, 90, 100)); dm.rectangle([60, 120, 80, 260], fill=(60, 60, 66)); dm.rectangle([20, 260, 120, 290], fill=(60, 60, 66))
LBL = pill(300, 70, TEAL, "قطعة أثرية", 38, LIGHT)
AK2 = ak("present", 680)
F2 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d2(im, t):
    pop(im, T2a, W / 2, 290, t, 0.2, float_amp=0); pop(im, T2b, W / 2, 420, t, 0.5, float_amp=0)
    q = eo(prog(t, 0.8, 1.3))
    if q > 0: place(im, CASE, 720, 960 + (1 - q) * 200, alpha=q)
    if t > 1.3: place(im, MIC, 720, 900 + math.sin(t * 2) * 6)
    if t > 1.8: pop(im, LBL, 720, 1290, t, 1.8, float_amp=0)
    slide(im, AK2, 290, 1060, t, 1.0, dx=-500, dur=0.6)
    if t > 3.0: place(im, F2, W / 2, 1530, 1 + 0.05 * math.sin(t * 5))
    if t > 3.4: place(im, SUB, W / 2, 1650)

# 3 16:00 this-or-that: New Year's Eve at your shop
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("ليلة راس السنة", 110, LIGHT); T3b = text_sprite("محلّك كيف؟", 120, LIME)
A3 = pill(820, 220, CREAM, "زحمة للصبح", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "بسكّر بكير", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 New Year reel teaser: fireworks, then follow
BG4 = Image.new("RGBA", (W, H), (16, 20, 40, 255))
T4 = text_sprite("الليلة الوحيدة", 116, LIGHT); T4b = text_sprite("اللي مسموح فيها الصريخ", 74, LIME)
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
BURSTS = [(300, 900, 0.6, LIME), (780, 760, 1.3, (255, 120, 90)), (540, 1150, 2.0, LIGHT), (250, 1250, 2.8, (255, 200, 80)), (820, 1180, 3.4, LIME)]
def d4(im, t):
    d = ImageDraw.Draw(im)
    for cx, cy, t0, col in BURSTS:
        for rep in range(3):
            q = (t - t0 - rep * 2.6) / 1.4
            if 0 < q < 1:
                r = 40 + 200 * eo(q); a = int(255 * (1 - q))
                for k in range(16):
                    ang = k * math.pi / 8; x = cx + r * math.cos(ang); y = cy + r * math.sin(ang) + 40 * q * q
                    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col[:3] + (a,))
    pop(im, T4, W / 2, 360, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 500, t, 0.5, float_amp=0)
    if t > 4.2: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

ONLY = set(int(a) for a in sys.argv[2:]) or {1, 2, 3, 4}
for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    if n in ONLY: render(n, bg, fn); print("story", n)
