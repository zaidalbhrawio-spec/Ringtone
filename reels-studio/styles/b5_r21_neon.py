"""Batch 05 / reel21 (neon checklist): البيجر الهزّاز ولا رنّة؟"""
from common import *
from style2_neon import glow, flicker, BG
from b5_common import endcard
DUR = 12.0
RED = (255, 70, 70)
def T(s, z, c): return text_sprite(s, z, c)
H1 = T("يا صاحب المطعم،", 70, LIGHT); H2 = T("لسا بتستعمل البيجر؟", 96, LIME)
PAG = T("البيجر الهزّاز", 90, RED); RAN = T("رنّة", 120, LIME)
BAD = [T(s, 64, LIGHT) for s in ("أجهزة لازم تشتريها", "بتضيع وبتنسرق", "بدها شحن كل يوم", "وعددها محدود")]
GOOD = [T(s, 64, LIGHT) for s in ("ورقة QR عالطاولة", "تلفون الزبون نفسه", "بدون تطبيق", "زباين بلا حدود")]
Q = T("إنت شو اخترت؟", 110, LIME)
def pager(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 110*s, cy - 150*s, cx + 110*s, cy + 150*s], int(40*s), outline=col, width=int(8*s))
    for k in range(3): d.ellipse([cx - 60*s + k*50*s - 14*s, cy - 90*s - 14*s, cx - 60*s + k*50*s + 14*s, cy - 90*s + 14*s], outline=col, width=int(6*s))
    d.rounded_rectangle([cx - 70*s, cy - 30*s, cx + 70*s, cy + 90*s], int(16*s), outline=col, width=int(6*s))
def frame(t):
    base = Image.new("RGB", (W, H), BG); neon = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(neon)
    if t < 2.4:
        place(neon, H1, W/2, 560, alpha=flicker(t, 0.1)); place(neon, H2, W/2, 700, alpha=flicker(t, 0.5))
        shake = 10 * math.sin(t * 60) if 1.0 < t < 2.4 else 0
        pager(d, W/2 + shake, 1150, 1.4, RED if flicker(t, 0.9) > 0.5 else (60, 20, 20))
    elif t < 5.6:
        u = t - 2.4
        place(neon, PAG, W/2, 330, alpha=flicker(u, 0)); pager(d, W/2, 600, 0.9, RED)
        for k, sp in enumerate(BAD):
            a = flicker(u, 0.4 + k * 0.55); y = 900 + k * 170
            if a > 0:
                place(neon, sp, W/2 - 40, y, alpha=a)
                xr = W/2 - 40 + sp.width/2 + 30
                d.line([(xr, y - 25), (xr + 50, y + 25)], RED, 10)
                d.line([(xr, y + 25), (xr + 50, y - 25)], RED, 10)
    elif t < 8.8:
        u = t - 5.6
        place(neon, RAN, W/2, 330, alpha=flicker(u, 0))
        d.rounded_rectangle([W/2 - 80, 480, W/2 + 80, 720], 30, outline=LIME, width=8)
        for gx in range(3):
            for gy in range(3):
                if (gx + gy) % 2 == 0: d.rectangle([W/2 - 55 + gx*40, 520 + gy*40, W/2 - 25 + gx*40, 550 + gy*40], fill=LIME)
        d.rectangle([W/2 - 60, 640, W/2 + 60, 690], outline=LIME, width=5)
        for k, sp in enumerate(GOOD):
            a = flicker(u, 0.4 + k * 0.55); y = 900 + k * 170
            if a > 0:
                place(neon, sp, W/2 - 40, y, alpha=a)
                x0 = W/2 - 40 + sp.width/2 + 30
                d.line([(x0, y), (x0 + 20, y + 22), (x0 + 55, y - 25)], LIME, 10)
    elif t < 9.8:
        place(neon, Q, W/2, H/2, alpha=flicker(t, 8.8))
    else:
        im = Image.new("RGBA", (W, H), BG + (255,)); endcard(im, t - 9.8); return grain(im, 6, t)
    out = glow(base, neon.convert("RGB"))
    return grain(out, 6, t)
def audio():
    b = buf(DUR + 0.5); BEAT = 0.5; t = 0.0
    while t < 9.8:
        add(b, kick(0.45), t); add(b, hat(0.06), t + BEAT / 2); t += BEAT
    for k in range(14): add(b, sine(90, 0.06, 0.35, 0.05), 1.0 + k * 0.1)
    for k in range(4): add(b, sine(220, 0.15, 0.25, 0.1), 2.8 + k * 0.55)
    for k in range(4): add(b, sine(note(76 + k * 2), 0.25, 0.2, 0.2), 6.0 + k * 0.55)
    add(b, chime(0.7), 5.6); add(b, whoosh(0.3, 0.3), 8.7); add(b, pad((57, 60, 64), 2.2, 0.06), 9.8)
    return b
if __name__ == "__main__": main("b5_r21_neon", DUR, frame, audio)
