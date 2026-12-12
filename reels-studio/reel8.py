# Batch 02 / reel8: رنّة ولا صريخ؟ ح١ (split screen)
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kase import *
DUR = 15.0
def half_top(c, t):
    c.rect(0, 0, W, H / 2, (120, 60, 50))
    c.pill_text(110, 250, "١", 70, LIGHT, CHARCOAL, padx=30)
    names = ["محمد؟!", "رقم ٤٧!!", "أبو اللاتيه!", "مين الموكا؟!"]
    k = int(t / 1.1) % len(names)
    sh = math.sin(t * 45) * 8
    c.bubble(W / 2 + sh, 260, names[k], 70)
    for i, x in enumerate([200, 420, 640, 860]):
        jump = abs(math.sin(t * 5 + i)) * 40
        person(c, x, 940 - jump, 0.78, [CLAY, (120, 120, 160), (170, 110, 100), TEAL_G][i], SKIN[i], face="o")
def half_bot(c, t):
    c.rect(0, H / 2, W, H / 2, TEAL)
    c.pill_text(110, H / 2 + 120, "٢", 70, TEAL, LIME, padx=30)
    for i, x in enumerate([250, 540, 830]):
        rang = (t % 4.5) > 1.5 + i and (t % 4.5) < 2.4 + i
        seated(c, x, 1660, 0.78, [CLAY, TEAL_G, (90, 120, 130)][i], SKIN[i + 1], face="smile", lift=0.6 if rang else 0)
        if rang: rings(c, x, 1300, t, LIME, 2, 110, 5)
    c.text(W / 2, H / 2 + 120, "ولا كلمة. بس رنّة.", 56, LIME, 800)
def frame(t):
    if t >= 12.0:
        c = C(TEAL); tt = t - 12.0
        big(c, 640, "وين بتحب تستنى؟", tt, 0.1, 100, LIGHT)
        big(c, 800, "اكتب ١ أو ٢", tt, 0.4, 90, LIME)
        kase(c, W / 2, 1500, 0.7, "happy", t, steam=0.6)
        c.img("vertical_light", W / 2, 1760, 160 * eo(prog(tt, 0.8, 1.2)) + 1)
        return c
    c = C(TEAL)
    half_top(c, t); half_bot(c, t)
    c.rect(0, H / 2 - 6, W, 12, LIME)
    q = back(prog(t, 0.0, 0.4))
    c.pill_text(W / 2, H / 2, "رنّة ولا صريخ؟  |  ح١", 52 * q + 1, TEAL, LIME, padx=40, pady=18)
    return c
def audio():
    b = buf(DUR)
    music(b, 0, 12.0, 104, chords=((50, 53, 57), (48, 52, 55)), amp=0.7)
    for k in range(11): add(b, pop(0.35), k * 1.1)
    for base in (0, 4.5, 9.0):
        for i in range(3): add(b, chime(0.35), base + 1.5 + i)
    music(b, 12.0, DUR, 90, drums=False, amp=0.9)
    return b
if __name__ == "__main__":
    write_wav("/tmp/r8.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(float(ts)).frame().save(f"/tmp/r8_{ts}.png")
    else: render(os.path.dirname(os.path.abspath(__file__)) + "/out/reel8.mp4", DUR, frame, "/tmp/r8.wav")
