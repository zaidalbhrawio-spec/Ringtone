"""Animated stories, day 10 (22 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d10.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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

# 1 12:00 owner question: staff at rush hour (3 short options)
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("كم موظف عندك", 104, TEAL); T1b = text_sprite("وقت الزحمة؟", 120, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["واحد", "اثنين أو تلاتة", "أربعة وأكثر"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
def d1(im, t):
    pop(im, T1a, W / 2, 560, t, 0.2); pop(im, T1b, W / 2, 700, t, 0.5)
    for k, o in enumerate(O1): slide(im, o, W / 2, 960 + k * 200, t, 1.0 + k * 0.25)
    if t > 2.2: place(im, F1, W / 2, 1600, 1 + 0.05 * math.sin(t * 5))

# 2 13:15 r26 teaser: blueprint, people crowd the counter while tables stay empty
BG2 = Image.new("RGBA", (W, H), BP + (255,)); dg = ImageDraw.Draw(BG2)
for x in range(0, W, 60): dg.line([(x, 0), (x, H)], fill=(40, 84, 126), width=1)
for y in range(0, H, 60): dg.line([(0, y), (W, y)], fill=(40, 84, 126), width=1)
T2 = text_sprite("محلك الساعة 9", 110, LIGHT); F2 = text_sprite("الريل نزل", 70, LIME)
CNT = text_sprite("الكاونتر", 50, LIGHT)
rng = np.random.default_rng(3); PEOPLE = [(rng.uniform(190, W - 190), rng.uniform(760, 900), rng.uniform(0, 1)) for _ in range(14)]
def d2(im, t):
    d = ImageDraw.Draw(im)
    pop(im, T2, W / 2, 420, t, 0.2)
    q = eo(prog(t, 0.6, 1.4))  # plan draws itself
    if q > 0:
        d.rectangle([140, 600, 140 + (W - 280) * q, 1300], outline=LIGHT, width=6)
        d.rectangle([140, 600, 140 + (W - 280) * q, 700], fill=(90, 120, 150))
    if t > 1.4: place(im, CNT, W / 2, 650)
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    if t > 1.6:
        d.rectangle([150, 710, W - 150, 930], fill=(int(200 + 55 * pulse), 80, 70))
        for k, (x, y, ph) in enumerate(PEOPLE):  # people walk in and jostle
            a = eo(prog(t, 1.7 + k * 0.12, 2.3 + k * 0.12))
            if a <= 0: continue
            yy = lerp(1500, y, a) + math.sin(t * 6 + ph * 6) * 5
            d.ellipse([x - 22, yy - 22, x + 22, yy + 22], fill=(20, 24, 30))
    for k in range(3):
        for j in range(2):
            q2 = back(prog(t, 1.5 + (k + j) * 0.1, 1.85 + (k + j) * 0.1))
            if q2 > 0:
                r = 50 * q2; cx, cy = 280 + k * 260, 1050 + j * 150
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=LIME, width=6)
    if t > 4.5: place(im, F2, W / 2, 1480, 1 + 0.06 * math.sin(t * 5))

# 3 16:00 light this-or-that: window or corner
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("وين بتقعد؟", 130, LIME)
A3 = pill(820, 220, CREAM, "جنب الشباك", 72, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "بالزاوية", 72, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 500, t, 0.2)
    slide(im, A3, W / 2, 820, t, 0.8, dx=-700); pop(im, VS, W / 2, 1010, t, 1.3, float_amp=0)
    slide(im, B3, W / 2, 1200, t, 1.5, dx=700)
    if t > 2.4: place(im, F3, W / 2, 1520, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 r27 teaser: clock ticks to 8, a seat stays empty
BG4 = Image.new("RGBA", (W, H), (10, 14, 16, 255))
T4a = text_sprite("كل يوم الساعة 8", 96, LIGHT); T4b = text_sprite("نفس الزبون…", 110, LIME)
T4c = text_sprite("لحد ما بيوم ما إجا", 86, (255, 110, 95)); F4 = pill(620, 130, LIME, "القصة الساعة 6", 62, TEAL)
def d4(im, t):
    d = ImageDraw.Draw(im); cx, cy, r = W / 2, 860, 190
    q = eo(prog(t, 0.1, 0.6))
    d.ellipse([cx - r * q, cy - r * q, cx + r * q, cy + r * q], outline=LIGHT, width=8)
    if q >= 1:
        ang = -math.pi / 2 + 2 * math.pi * (8 / 12) * eo(prog(t, 0.6, 1.8))  # hour hand sweeps to 8
        d.line([(cx, cy), (cx + 110 * math.cos(ang), cy + 110 * math.sin(ang))], fill=LIME, width=12)
        d.line([(cx, cy), (cx, cy - 160)], fill=LIGHT, width=6); d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=LIME)
    pop(im, T4a, W / 2, 460, t, 0.4, float_amp=0); pop(im, T4b, W / 2, 1180, t, 2.0)
    pop(im, T4c, W / 2, 1320, t, 3.6, float_amp=0)
    if t > 5.0: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

for n, bg, fn in ((1, BG1, d1), (2, BG2, d2), (3, BG3, d3), (4, BG4, d4)):
    render(n, bg, fn); print("story", n)
