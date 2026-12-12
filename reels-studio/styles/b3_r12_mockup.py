"""Batch 03 / reel12 (mockup + lens): كيف بتشتغل رنّة؟ ٣ خطوات"""
from common import *
import style4_mockup as M
DUR = 3.2 + M.DUR
def badge(c, n, s, t0, t):
    q = back(prog(t, t0, t0 + 0.3))
    if q <= 0.02: return
    c.circle(150, 150, 70 * q, fill=TEAL)
    c.text(150, 156, n, 80 * q, LIME, 900)
    c.pill_text(W / 2 + 70, 150, s, 50 * clamp(q, 0.3, 1), LIGHT, CHARCOAL, padx=30, pady=16)
def step1(t):
    c = C(LIGHT)
    for gy in range(60, H, 60):
        for gx in range(30, W, 60): c.circle(gx, gy, 3, fill=(222, 228, 226))
    c.pill_text(W / 2, 360, "كيف بتشتغل رنّة؟", 72 * clamp(back(prog(t, 0, 0.3)), 0.2, 1.2), TEAL, LIME, padx=44)
    qr(c, W / 2, 1250, 2.2)
    k = eo(prog(t, 0.6, 1.3))
    cx, cy = W / 2, lerp(H + 400, 1000, k)
    c.rect(cx - 170, cy - 330, 340, 660, CHARCOAL, r=56); c.rect(cx - 156, cy - 316, 312, 632, (30, 40, 40), r=44)
    L = 60; col = LIME
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = cx + sx * 110, cy + sy * 110
            c.line([(x0, y0), (x0 - sx * L, y0)], col, 10); c.line([(x0, y0), (x0, y0 - sy * L)], col, 10)
    if t > 1.6:
        p = (t - 1.6) * 2 % 1; c.line([(cx - 110, cy - 110 + p * 220), (cx + 110, cy - 110 + p * 220)], LIME, 6)
    if t > 2.3:
        q = back(prog(t, 2.3, 2.6)); c.rect(cx - 140, cy + 160, 280, 110 * q, WHITE, r=22)
        if q > 0.7: c.text(cx, cy + 215, "رقم طلبك ٢٧", 38, TEAL, 900)
    badge(c, "١", "امسح الكود عن الطاولة", 0.3, t)
    return grain(c.frame(), 4, t)
def frame(t):
    if t < 3.2: return step1(t)
    u = t - 3.2
    im = M.frame(u)
    if u < 6.6:
        ov = rgba_canvas()
        if u < 3.6: badge(ov, "٢", "الكاشير بكبس «جاهز»", 0.0, u)
        else: badge(ov, "٣", "تلفونك برن، وبتقوم تستلم", 3.6, u)
        sp = ov.im.resize((W, H), Image.LANCZOS); im.paste(sp, (0, 0), sp)
    return im
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 3.2, 104, chords=((60, 64, 67), (57, 60, 64)), drums=True, amp=0.6, mel=[0, 4, 7, 12, 7, 4, 7, 11])
    add(b, whoosh(0.5, 0.3), 0.6); add(b, pop(0.35), 0.3)
    for i in range(6): add(b, sine(1200 + i * 80, 0.05, 0.06, 0.02), 1.6 + i * 0.12)
    add(b, pop(0.4), 2.3)
    m = M.audio(); i0 = int(3.2 * SR); n = min(len(m), len(b) - i0); b[i0:i0 + n] += m[:n]
    add(b, pop(0.3), 3.2)
    return b
if __name__ == "__main__": main("b3_r12_mockup", DUR, frame, audio)
