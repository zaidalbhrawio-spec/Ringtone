# Batch 02 / reel6: «الكاسة» intro — ٣ أشياء بكرهها
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kase import *
DUR = 16.5
def frame(t):
    if t >= 13.8:
        c = C(TEAL); tt = t - 13.8
        kase(c, W / 2, 1100, 0.9, "love", t, steam=0.8)
        big(c, 1330, "تابعوا الكاسة", tt, 0.2, 100, LIME)
        big(c, 1460, "عندي قصص كتير", tt, 0.5, 62, LIGHT, 500)
        c.img("vertical_light", W / 2, 1730, 220 * eo(prog(tt, 0.8, 1.3)) + 1)
        return c
    c = C(TEAL); series_tag(c, "الكاسة")
    if t < 2.0:
        kase(c, W / 2, 1620, 1.2, "angry", t, steam=1)
        big(c, 420, "أنا الكاسة.", t, 0.0, 110, LIGHT)
        big(c, 560, "وهاي ٣ أشياء بكرهها", t, 0.5, 78, LIME)
        return c
    if t < 5.0:
        tt = t - 2.0
        kase(c, W / 2, 1500, 1.2, "shock", t, steam=0.6)
        big(c, 420, "١. لما يكتبوا عليّ اسم غلط", tt, 0.0, 70, LIME)
        q = eo(prog(tt, 0.6, 1.4))
        if q > 0:
            c.pill_text(W / 2, 1640, "حمّوودة"[: max(1, int(7 * q))], 64, LIME, CHARCOAL)
        big(c, 620, "اسمه سامي يا جماعة", tt, 1.8, 54, LIGHT, 500)
        return c
    if t < 8.2:
        tt = t - 5.0
        kase(c, W / 2, 1450, 1.2, "sad", t, steam=1 - tt / 3.2, sweat=1)
        big(c, 420, "٢. لما تستناني وإنت واقف", tt, 0.0, 70, LIME)
        m = int(lerp(1, 22, eio(prog(tt, 0.3, 2.6))))
        c.pill_text(W / 2, 640, f"{str(m).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))} دقيقة", 80, TEAL, LIGHT)
        return c
    if t < 11.0:
        tt = t - 8.2
        sh = math.sin(t * 50) * 10
        kase(c, W / 2 + sh, 1700, 1.15, "angry", t, steam=0.3)
        big(c, 420, "٣. لما يصرخوا عليّ قدام الكل", tt, 0.0, 66, LIME)
        for k, (txt, x, y) in enumerate([("أبو الكابتشينووو!", 330, 640), ("مين طالب لاتيه؟!", 750, 780), ("حمّوودة!!", 380, 920)]):
            q = back(prog(tt, 0.3 + k * 0.5, 0.55 + k * 0.5))
            c.bubble(x, y, txt, 50, sc=q)
        return c
    tt = t - 11.0
    c = C(TEAL_G); series_tag(c, "الكاسة")
    kase(c, 330, 1500, 0.9, "love", t, steam=0.8, blush=1)
    phone(c, 760, 1140, 0.9 * eo(prog(tt, 0, 0.4)) + 0.01, screen=LIGHT)
    if tt > 0.5: rings(c, 760, 1140, t, LIME, 3, 260, 6); notif(c, W / 2, 620, 1.1, a=eo(prog(tt, 0.5, 0.8)))
    big(c, 360, "عشان هيك بحب رنّة", tt, 0.9, 84, LIME)
    return c
def audio():
    b = buf(DUR)
    music(b, 0, 11.0, 112, chords=((57, 60, 64), (55, 59, 62), (53, 57, 60), (52, 55, 59)), amp=0.8)
    for tt in (0.0, 2.0, 5.0, 8.2): add(b, whoosh(0.4, 0.3), tt); add(b, pop(0.4), tt + 0.1)
    for k in range(3): add(b, pop(0.35), 8.5 + k * 0.5)
    add(b, chime(0.6), 11.5)
    music(b, 11.0, DUR, 92, drums=False, amp=0.9)
    add(b, chime(0.4), 14.0)
    return b
if __name__ == "__main__":
    write_wav("/tmp/r6.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(float(ts)).frame().save(f"/tmp/r6_{ts}.png")
    else: render(os.path.dirname(os.path.abspath(__file__)) + "/out/reel6.mp4", DUR, frame, "/tmp/r6.wav")
