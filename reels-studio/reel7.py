# Batch 02 / reel7: أنواع الزباين ح٢
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kase import *
DUR = 17.0
T = [(0.0, 1.8), (1.8, 4.8), (4.8, 7.8), (7.8, 10.8), (10.8, 14.0)]
def counter(c):
    c.rect(0, 1380, W, 540, TEAL_G); c.rect(0, 1360, W, 40, CHARCOAL)
def frame(t):
    if t >= 14.0:
        c = C(TEAL); tt = t - 14.0
        big(c, 620, "إنت أي نوع؟", tt, 0.1, 110, LIME)
        big(c, 780, "١، ٢، ٣ ولا ٤؟", tt, 0.4, 80, LIGHT)
        big(c, 900, "اكتبها بالكومنتات", tt, 0.7, 56, LIGHT, 500)
        kase(c, W / 2, 1600, 0.7, "happy", t, steam=0.6)
        c.img("vertical_light", W / 2, 1790, 160 * eo(prog(tt, 0.9, 1.3)) + 1)
        return c
    c = C(TEAL); series_tag(c, "أنواع الزباين", "٢")
    if t < 1.8:
        big(c, 700, "أنواع الزباين\nوهم بيستنوا طلبهم", t, 0.1, 96, LIGHT)
        big(c, 960, "النوع الرابع إنت", t, 0.7, 70, LIME)
        kase(c, W / 2, 1650, 0.8, "shock", t, steam=0.5)
        return c
    def label(n, s, tt): c.pill_text(W / 2, 330, f"{n}. {s}", 62, TEAL, LIME, padx=40)
    if t < 4.8:
        tt = t - 1.8; label("١", "«خلص؟» كل دقيقة", tt); counter(c)
        hx, hy = person(c, W / 2, 1500, 1.15, (120, 120, 160), SKIN[2], face="flat")
        for k in range(4):
            q = back(prog(tt, 0.3 + k * 0.6, 0.5 + k * 0.6))
            c.bubble(W / 2 + (-260 if k % 2 else 260), 560 + k * 110, "خلص؟" if k < 3 else "طيب هلأ خلص؟", 54, sc=q * (1 - prog(tt, 0.9 + k * 0.6, 1.1 + k * 0.6) * 0.0))
        return c
    if t < 7.8:
        tt = t - 4.8; label("٢", "اللازق بالكاونتر", tt)
        lean = eo(prog(tt, 0.2, 0.8))
        person(c, W / 2 - 60 + lean * 120, 1500, 1.15, CLAY, SKIN[0], face="o", look=1)
        counter(c)
        c.text(W / 2, 1600, "مسافة الأمان: ٠ سم", 54, LIME, 800)
        if tt > 1.2: c.bubble(W / 2 + 220, 640, "بس بشوف إذا طلبي جهز", 46, sc=back(prog(tt, 1.2, 1.5)))
        return c
    if t < 10.8:
        tt = t - 7.8; label("٣", "بيقوم على أي اسم", tt); counter(c)
        jump = abs(math.sin(tt * 4.5)) * 120 * (tt > 0.4)
        person(c, W / 2, 1500 - jump, 1.15, (170, 110, 100), SKIN[1], face="o")
        for k, nm in enumerate(["سامر؟", "سلمى؟", "سليم؟"]):
            c.bubble(W / 2 + (240 if k % 2 else -240), 560 + k * 130, nm, 60, sc=back(prog(tt, 0.3 + k * 0.7, 0.5 + k * 0.7)))
        c.text(W / 2, 1600, "اسمه سامي", 54, LIME, 800)
        return c
    tt = t - 10.8; c = C(TEAL_G); series_tag(c, "أنواع الزباين", "٢")
    c.pill_text(W / 2, 330, "٤. إنت: قاعد مرتاح ومعك رنّة", 56, TEAL, LIME, padx=40)
    chair(c, W / 2 - 40, 1450, 1.1, CHARCOAL)
    seated(c, W / 2, 1420, 1.1, TEAL, SKIN[3], face="smile", lift=eo(prog(tt, 2.0, 2.6)))
    if tt > 1.0:
        rings(c, W / 2 + 230, 1100, t, LIME, 3, 200, 6); notif(c, W / 2, 620, 1.0, a=eo(prog(tt, 1.0, 1.3)))
    return c
def audio():
    b = buf(DUR)
    music(b, 0, 10.8, 120, chords=((52, 55, 59), (57, 60, 64), (53, 57, 60), (55, 59, 62)), amp=0.8, mel=[0, 7, 12, 7, 0, 12, 7, 4])
    for a, _ in T[1:]: add(b, whoosh(0.4, 0.3), a)
    for k in range(4): add(b, pop(0.35), 2.1 + k * 0.6)
    for k in range(3): add(b, pop(0.35), 8.1 + k * 0.7)
    add(b, chime(0.6), 11.8)
    music(b, 10.8, DUR, 92, drums=False, amp=0.9)
    return b
if __name__ == "__main__":
    write_wav("/tmp/r7.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(float(ts)).frame().save(f"/tmp/r7_{ts}.png")
    else: render(os.path.dirname(os.path.abspath(__file__)) + "/out/reel7.mp4", DUR, frame, "/tmp/r7.wav")
