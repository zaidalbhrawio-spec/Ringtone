"""Animated stories, day 18 (30 Dec): less text, elements pop/slide in, gentle motion. 10 s mp4 each.
python3 stories_anim_d18.py OUTDIR  -> story1-4.mp4 + story1-4.png (last-frame stills)"""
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


# 1 12:00 owner question: what does your customer do when the order is late
BG1 = Image.new("RGBA", (W, H), CREAM + (255,))
T1a = text_sprite("لما الطلب يتأخر", 100, TEAL); T1b = text_sprite("زبونك بيعمل شو؟", 110, CHARCOAL)
O1 = [pill(820, 150, TEAL, s, 60, LIGHT, num=str(k + 1), numfill=LIME, numcol=TEAL) for k, s in enumerate(["بيستنى ساكت", "بيسأل كل شوي", "بيطلع وما بيرجع"])]
F1 = text_sprite("ردّ بالرقم", 62, TEAL)
def d1(im, t):
    q = back(prog(t, 0.1, 0.5))
    if q > 0:
        r = 110 * q; cx, cy = W / 2, 340; d = ImageDraw.Draw(im)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=TEAL, width=12)
        a = t * 3.0
        d.line([cx, cy, cx + 0.75 * r * math.sin(a), cy - 0.75 * r * math.cos(a)], fill=CHARCOAL, width=10)
        d.line([cx, cy, cx + 0.5 * r * math.sin(a / 12), cy - 0.5 * r * math.cos(a / 12)], fill=TEAL, width=12)
    pop(im, T1a, W / 2, 600, t, 0.3); pop(im, T1b, W / 2, 750, t, 0.6)
    for k, o in enumerate(O1): slide(im, o, W / 2, 1000 + k * 200, t, 1.1 + k * 0.25)
    if t > 2.3: place(im, F1, W / 2, 1640, 1 + 0.05 * math.sin(t * 5))

# 3 16:00 this-or-that: at rush hour, shout or notify
BG3 = Image.new("RGBA", (W, H), TEAL + (255,))
T3 = text_sprite("بساعة الزحمة", 110, LIGHT); T3b = text_sprite("شو بتفضّل؟", 120, LIME)
A3 = pill(820, 220, CREAM, "موظف بينادي", 80, CHARCOAL, num="1", numfill=TEAL, numcol=LIME)
B3 = pill(820, 220, LIME, "رنّة عالتليفون", 80, TEAL, num="2", numfill=TEAL, numcol=LIME)
VS = text_sprite("ولا", 70, LIGHT); F3 = text_sprite("ردّ بـ 1 أو 2", 62, LIME)
def d3(im, t):
    pop(im, T3, W / 2, 420, t, 0.2); pop(im, T3b, W / 2, 570, t, 0.5)
    slide(im, A3, W / 2, 860, t, 0.9, dx=-700); pop(im, VS, W / 2, 1050, t, 1.4, float_amp=0)
    slide(im, B3, W / 2, 1240, t, 1.6, dx=700)
    if t > 2.5: place(im, F3, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

# 4 18:15 pixel game-over teaser: hearts drain, GAME OVER, then follow
BG4 = Image.new("RGBA", (W, H), (22, 22, 34, 255))
T4 = text_sprite("زبونك خسر", 120, LIGHT); T4b = text_sprite("قبل ما يشرب قهوته", 84, LIME)
def heart(col, px=14):
    pat = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
    im = Image.new("RGBA", (7 * px, 6 * px)); d = ImageDraw.Draw(im)
    for y, row in enumerate(pat):
        for x, c in enumerate(row):
            if c == "1": d.rectangle([x * px, y * px, x * px + px - 1, y * px + px - 1], fill=col)
    return im
HON, HOFF = heart((235, 60, 70)), heart((70, 70, 90))
CUP = Image.new("RGBA", (220, 220)); dc = ImageDraw.Draw(CUP)
dc.rectangle([30, 60, 170, 200], fill=LIGHT); dc.rectangle([170, 90, 210, 160], outline=LIGHT, width=16); dc.rectangle([30, 60, 170, 84], fill=(120, 80, 50))
GO = text_sprite("GAME OVER", 120, (235, 60, 70))
F4 = pill(560, 130, LIME, "تابع رنّة", 64, TEAL)
def d4(im, t):
    pop(im, T4, W / 2, 330, t, 0.2, float_amp=0); pop(im, T4b, W / 2, 470, t, 0.5, float_amp=0)
    lost = int(max(0, min(3, (t - 1.2) / 0.6)))
    if t > 0.8:
        for k in range(3): place(im, HOFF if k >= 3 - lost else HON, W / 2 - 150 + k * 150, 650)
        steam = 1 - prog(t, 1.2, 3.0)
        if steam > 0:
            d = ImageDraw.Draw(im)
            for k in range(3):
                y0 = 830 - ((t * 60 + k * 30) % 60)
                d.rectangle([W / 2 - 50 + k * 40, y0, W / 2 - 36 + k * 40, y0 + 40], fill=(200, 200, 210, int(255 * steam)))
        place(im, CUP, W / 2, 980)
    if t > 3.1 and (t > 4.2 or int(t * 6) % 2 == 0): place(im, GO, W / 2, 1260)
    if t > 4.6: place(im, F4, W / 2, 1560, 1 + 0.05 * math.sin(t * 5))

ONLY = set(int(a) for a in sys.argv[2:]) or {1, 3, 4}
for n, bg, fn in ((1, BG1, d1), (3, BG3, d3), (4, BG4, d4)):
    if n in ONLY: render(n, bg, fn); print("story", n)
