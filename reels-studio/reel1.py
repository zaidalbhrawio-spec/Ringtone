import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lib import *

DUR = 18.0

def counter(c):
    c.rect(0, 1300, W, 620, CLAY)
    c.rect(0, 1300, W, 40, mix(CLAY, IVORY, 0.4))

def passer(c, t, t0, dur, color, skin, dirn=1, face="flat"):
    p = prog(t, t0, t0 + dur)
    if p <= 0 or p >= 1: return
    x = lerp(-200, W + 200, p) if dirn > 0 else lerp(W + 200, -200, p)
    bob = abs(math.sin(p * 18)) * 12
    hx, hy = person(c, x, 1300 - bob, 0.9, color, skin, face=face, look=0.0)
    # glance at the cup in the middle
    if 0.38 < p < 0.62:
        c.bubble(hx, hy - 170, "مش إلي", 46, sc=eo((p - 0.38) / 0.06))

def frame(t):
    if t >= 15.0:
        c = C(OLIVE); endcard(c, t - 15.0, "قبل ما تبرد قهوتك.", "رنّة… طلبك بناديلك"); return c
    c = C(IVORY)
    # background wall details
    c.rect(80, 260, 300, 220, SAGE, r=20)
    c.rect(700, 300, 260, 160, SAND, r=20)
    if t < 10.5:
        cold = prog(t, 3, 10)
        passer(c, t, 3.2, 3.0, CLAY, SKIN[1], 1)
        passer(c, t, 5.4, 2.6, (120, 120, 160), SKIN[2], -1, "o")
        passer(c, t, 7.3, 2.4, OLIVE_D, SKIN[3], 1, "sad")
        counter(c)
        sc = lerp(1.6, 1.25, eio(prog(t, 0, 1.2)))
        cup(c, W / 2, 1330, sc, mix(OLIVE, COLD, cold), steam=1 - cold * 0.95, t=t)
        # timer
        secs = 240 + (t - 2.5) * 30 if t > 2.5 else 240
        secs = min(secs, 240 + 7.5 * 30 + (t - 10) * 0)
        if t > 2.5:
            m, s = int(secs // 60), int(secs % 60)
            c.pill_text(W / 2, 1520, f"{m}:{s:02d}", 80, IVORY, mix(OLIVE, RED, cold))
            c.text(W / 2, 1640, "صرلي هون…", 48, CHAR, 500)
        caption(c, 170, "مرحبا، أنا قهوتك.", t, 0.2, 72, IVORY, OLIVE, dur=2.6)
        caption(c, 290, "وأنا عم ببرد.", t, 1.0, 64, CHAR, WHITE, dur=1.8)
        caption(c, 200, "كل واحد بيطلّع عليّ\nوبيقول: مش إلي", t, 3.4, 60, CHAR, WHITE, dur=5.4)
        caption(c, 200, "طيب جرّب هيك…", t, 9.0, 72, IVORY, CHAR)
        # wipe
        w = eio(prog(t, 10.0, 10.5))
        if w > 0: c.rect(0, 0, W, H * w, OLIVE)
        return c
    # ---- with Rannah (10.5 - 15) ----
    tt = t - 10.5
    counter(c)
    # staff phone/tablet tap
    if tt < 2.0:
        q = eo(tt / 0.4)
        c.rect(W / 2 - 330, 560 + (1 - q) * 300, 660, 440, CHAR, r=40)
        c.rect(W / 2 - 305, 585 + (1 - q) * 300, 610, 390, WHITE, r=26)
        c.text(W / 2, 650 + (1 - q) * 300, "طلب رقم 27", 50, CHAR, 800)
        pressed = tt > 0.9
        c.pill_text(W / 2, 820 + (1 - q) * 300, "جاهز ✓" if False else "جاهز", 64, TEAL, (180, 215, 0) if pressed else LIME, padx=90)
        # finger
        fy = lerp(1200, 850, eo(prog(tt, 0.4, 0.9))) + (10 if pressed else 0)
        c.circle(W / 2 + 150, fy, 46, fill=SKIN[1])
        c.rect(W / 2 + 110, fy, 80, 400, SKIN[1], r=36)
        if pressed: rings(c, W / 2 + 150, 820, tt, OLIVE, 2, 160, 8)
    else:
        u = tt - 2.0
        notif(c, W / 2, 330 - (1 - eo(u / 0.4)) * 400, 1.0)
        # owner rushes in and grabs cup
        px = lerp(W + 250, W / 2 + 200, eo(prog(u, 0.2, 0.9)))
        cupx = W / 2 if u < 1.3 else lerp(W / 2, px - 120, eo(prog(u, 1.3, 1.8)))
        cupy = 1330 if u < 1.3 else lerp(1330, 1150, eo(prog(u, 1.3, 1.8)))
        person(c, px, 1500, 1.0, (70, 90, 120), SKIN[0], face="smile", look=-1, glasses=True)
        cup(c, cupx, cupy, 1.25, OLIVE, steam=1.0, t=t)
        c.pill_text(W / 2, 1640, "0:12", 80, IVORY, OLIVE)
        caption(c, 560, "هيك القهوة بتنشرب\nوهي سخنة", t, 13.2, 66, CHAR, WHITE)
    return c

def audio():
    b = buf(DUR)
    # ticking clock, gets faster
    tt = 0.3
    while tt < 10.3:
        add(b, tick(0.18 if int(tt * 2) % 2 else 0.12), tt)
        tt += lerp(0.5, 0.25, prog(tt, 3, 10))
    for t0 in (3.2, 5.4, 7.3): add(b, pop(0.2), t0 + 1.3)
    add(b, whoosh(0.6, 0.3), 9.9)
    add(b, pop(0.3), 11.4)
    add(b, chime(0.55), 12.5)
    music(b, 10.5, 15.2, 104, amp=0.9)
    music(b, 15.0, DUR, 104, drums=False, amp=0.8)
    add(b, chime(0.45), 15.1)
    music(b, 0.0, 10.4, 70, chords=((57, 60, 64), (53, 57, 60)), drums=False, amp=0.5, mel=[0, 3, 7, 3, 0, 3, 7, 10])
    return b

if __name__ == "__main__":
    write_wav("/tmp/r1.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            frame(float(ts)).frame().save(f"/tmp/r1_{ts}.png")
    else:
        render(HERE + "/out/reel1.mp4", DUR, frame, "/tmp/r1.wav")
