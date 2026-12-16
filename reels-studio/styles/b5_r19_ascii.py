"""Batch 05 / reel19 (ascii terminal): موظفك بيصرّخ ٢٠٠ مرة باليوم"""
from common import *
import style3_ascii as A
from style1_kinetic import shake
from b5_common import endcard, AR
DUR = 12.0
L = [("يا صاحب الكافيه:", 64, LIME), ("الساعة ٨ الصبح، وقت الذروة", 64, LIGHT),
     ("«أحمد! طلبك جاهز!»", 80, LIGHT), ("«أحمـد!!»", 110, LIGHT), ("«أحمـــــد!!!»", 150, LIME)]
LS = [text_sprite(s, z, c) for s, z, c in L]
C1 = text_sprite("موظفك بيصرّخ", 110, LIGHT); C2 = text_sprite("مرة باليوم", 100, LIGHT)
C3 = text_sprite("وصوته؟ خلص.", 80, LIME)
M_ONE = A.mask_text([("كبسة", LIGHT), ("وحدة", LIME)], 360)
SUB = text_sprite("وتلفون الزبون برن", 80, LIGHT)
def frame(t):
    if t < 3.6:
        im = A.compose(t, None, 0, 0.3)
        ys = [380, 560, 820, 1080, 1380]; ts = [0.1, 0.5, 1.0, 1.7, 2.4]
        for sp, y, t0 in zip(LS, ys, ts):
            if t >= t0:
                dx, dy = shake(t, t0, 24, 0.35) if t0 >= 1.0 else (0, 0)
                place(im, sp, W/2 + dx, y + dy, max(0.01, back(prog(t, t0, t0 + 0.18))))
    elif t < 6.2:
        u = t - 3.6; im = A.compose(t, None, 0, 0.45)
        place(im, C1, W/2, 620, max(0.01, back(prog(u, 0, 0.2))))
        n = int(200 * eo(prog(u, 0.2, 1.6))); dx, dy = shake(t, 5.2, 26, 0.4)
        place(im, text_sprite(str(n).translate(AR), 400, LIME), W/2 + dx, 950 + dy)
        place(im, C2, W/2, 1270, alpha=eo(prog(u, 0.3, 0.6)))
        place(im, C3, W/2, 1480, alpha=eo(prog(u, 1.8, 2.1)))
    elif t < 8.6:
        im = A.compose(t, M_ONE, eio(prog(t, 6.25, 7.2)), 0.5)
        place(im, SUB, W/2, 1560, alpha=eo(prog(t, 7.4, 7.8)))
    elif t < 9.8:
        im = A.compose(t, None, 0, 0.35); q = back(prog(t, 8.6, 8.95))
        c = rgba_canvas(); notif(c, W/2, H/2, 1.95, title="طلب #٢٧ جاهز", sub="تفضّل استلمه من الكاونتر")
        place(im, c.im.resize((W, H), Image.BOX), W/2, H/2 + (1 - clamp(q)) * 120, alpha=clamp(q))
    else:
        im = A.compose(t, None, 0, 0.25); endcard(im, t - 9.8)
    gl = sum(max(0, 1 - abs(t - x) / 0.13) for x in (3.6, 6.2, 8.6, 9.8))
    im = glitch(im, min(1, gl), int(t * 30))
    return grain(im, 6, t)
def audio():
    b = buf(DUR + 0.5); t = 0.0; BEAT = A.BEAT
    while t < DUR - 0.3:
        add(b, kick(0.5), t); add(b, hat(0.05), t + BEAT / 2); t += BEAT
    for x in (1.0, 1.7, 2.4): add(b, whoosh(0.2, 0.3), x - 0.05); add(b, clap(0.3), x)
    for k in range(28): add(b, tick(0.1), 3.8 + k * 0.05)
    for x in (3.6, 6.2, 8.6, 9.8): add(b, whoosh(0.25, 0.35), x - 0.12)
    add(b, chime(0.8), 8.6); add(b, pad((57, 60, 64), 2.0, 0.05), 9.8)
    return b
if __name__ == "__main__": main("b5_r19_ascii", DUR, frame, audio)
