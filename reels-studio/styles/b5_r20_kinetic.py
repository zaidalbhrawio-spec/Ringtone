"""Batch 05 / reel20 (kinetic): احسبها يا صاحب المحل"""
from common import *
from style1_kinetic import squash, shake
from b5_common import endcard, AR
DUR = 14.0
def T(s, z, c=LIGHT): return text_sprite(s, z, c)
S = [  # (t0, t1, [(sprite, y)])
    (0.0, 1.6, [(T("يا صاحب المحل،", 110), 820), (T("احسبها معي", 150, LIME), 1020)]),
    (1.6, 3.0, [(T("لو ٣ زباين بالساعة", 120), 900)]),
    (3.0, 4.4, [(T("شافوا الزحمة عالكاونتر", 96), 860), (T("وراحوا", 200, LIME), 1060)]),
    (4.4, 5.6, [(T("× ٤ ساعات ذروة", 140), 960)]),
    (5.6, 6.8, [(T("× ٣٠ يوم", 200), 960)]),
]
TOP = T("احسبها", 60, LIME)
Z1 = T("=", 160, LIME); Z2 = T("زبون بالشهر", 110)
GONE = T("ما رجعوا.", 220, TEAL)
F1 = T("رنّة بتفضّي الكاونتر:", 90, LIME); F2 = T("الزبون بيقعد", 120); F3 = T("وتلفونه بناديه", 120, LIME)
def frame(t):
    if 8.8 <= t < 9.8:
        im = Image.new("RGBA", (W, H), LIME + (255,))
        dx, dy = shake(t, 8.8, 30, 0.5); sx, sy = squash(t, 8.8)
        place(im, GONE, W/2 + dx, H/2 + dy, sx, sy); return grain(im, 5, t)
    im = Image.new("RGBA", (W, H), TEAL + (255,))
    if t < 6.8:
        for t0, t1, items in S:
            if t0 <= t < t1:
                for k, (sp, y) in enumerate(items):
                    a = t0 + k * 0.35; q = back(prog(t, a, a + 0.2)); sx, sy = squash(t, a + 0.2)
                    place(im, sp, W/2, y, max(0.01, q) * sx, max(0.01, q) * sy)
        if t >= 1.6: place(im, TOP, W/2, 300)
    elif t < 8.8:
        u = t - 6.8; place(im, TOP, W/2, 300)
        place(im, Z1, W/2, 600, max(0.01, back(prog(u, 0, 0.2))))
        n = int(360 * eo(prog(u, 0.1, 1.3))); dx, dy = shake(t, 8.1, 22, 0.4)
        place(im, text_sprite(str(n).translate(AR), 400, LIME), W/2 + dx, 920 + dy)
        place(im, Z2, W/2, 1250, alpha=eo(prog(u, 0.3, 0.6)))
    elif t < 11.4:
        u = t - 9.8
        for k, (sp, y) in enumerate([(F1, 700), (F2, 900), (F3, 1080)]):
            q = eo(prog(u, k * 0.35, k * 0.35 + 0.25)); place(im, sp, W/2, y + (1 - q) * 60, alpha=q)
    else:
        endcard(im, t - 11.4)
    return grain(im, 6, t)
def audio():
    b = buf(DUR + 0.5); BEAT = 0.5; t = 0.0
    while t < 8.8:
        add(b, kick(0.55), t); add(b, hat(0.07), t + BEAT / 2); t += BEAT
    for x in (1.6, 3.0, 4.4, 5.6, 6.8): add(b, whoosh(0.25, 0.3), x - 0.1); add(b, pop(0.35), x + 0.1)
    for k in range(24): add(b, tick(0.1), 6.9 + k * 0.05)
    add(b, kick(0.9), 8.8); add(b, clap(0.4), 8.8)
    music(b, 9.8, DUR, 110, drums=True, amp=0.7); add(b, chime(0.7), 11.4)
    return b
if __name__ == "__main__": main("b5_r20_kinetic", DUR, frame, audio)
