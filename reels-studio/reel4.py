import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lib import *

DUR = 18.0
CAR = (90, 120, 150)

def car(c, x, y, s=1.0, col=CAR, ac=0.0, t=0.0, ticket=0.0, driver=None):
    c.rect(x - 230 * s, y - 120 * s, 460 * s, 120 * s, col, r=40 * s)
    c.poly([(x - 140 * s, y - 120 * s), (x - 90 * s, y - 210 * s), (x + 110 * s, y - 210 * s), (x + 170 * s, y - 120 * s)], fill=col)
    c.poly([(x - 120 * s, y - 125 * s), (x - 80 * s, y - 195 * s), (x + 100 * s, y - 195 * s), (x + 145 * s, y - 125 * s)], fill=(200, 225, 235))
    if driver:
        hx, hy = x + 10 * s, y - 150 * s
        c.circle(hx, hy, 34 * s, fill=driver)
        c.ellipse(hx, hy - 24 * s, 34 * s, 16 * s, fill=CHAR)
        c.arc(hx, hy + 6 * s, 14 * s, 20, 160, CHAR, 4 * s)
    for wx in (-140, 140):
        c.circle(x + wx * s, y, 48 * s, fill=CHAR); c.circle(x + wx * s, y, 20 * s, fill=SAND)
    if ac > 0:
        for i in range(3):
            yy = y - 230 * s - i * 34 * s
            pts = [(x - 60 * s + k * 12 * s, yy + math.sin(k * 0.8 + t * 6 + i) * 8 * s) for k in range(11)]
            c.line(pts, (120, 180, 220), 6 * s)
        # music notes
        for i in range(2):
            nx = x + 180 * s + i * 40 * s; ny = y - 250 * s - ((t * 60 + i * 30) % 60) * s
            c.circle(nx, ny, 12 * s, fill=OLIVE); c.rect(nx + 8 * s, ny - 50 * s, 6 * s, 50 * s, OLIVE)
    if ticket > 0:
        c.rect(x - 40 * s, y - 200 * s, 110 * s * ticket, 70 * s, (245, 245, 235), outline=RED, width=4 * s)
        if ticket > 0.8: c.text(x + 15 * s, y - 165 * s, "مخالفة", 26 * s, RED, 900)

def shop(c, oy, s=0.5):
    c.rect(560, oy + 140, 480, 640, CLAY, r=16)
    c.rect(560, oy + 140, 480, 120, OLIVE)
    c.text(800, oy + 200, "شاورما", 66, IVORY, 900)
    c.rect(600, oy + 300, 400, 330, (255, 245, 225), r=10)
    # spit
    c.rect(870, oy + 330, 70, 260, (176, 110, 60), r=30)
    c.rect(600, oy + 600, 400, 40, SAND)

def officer(c, x, y, s):
    person(c, x, y, s, (60, 70, 100), SKIN[1], face="flat")
    c.rect(x - 75 * s, y - 640 * s, 150 * s, 50 * s, (40, 50, 80), r=10 * s)

def half_without(c, oy, u, t):
    c.rect(0, oy, W, 960, IVORY)
    c.rect(0, oy + 780, W, 180, (170, 170, 170))
    shop(c, oy)
    # person inside, keeps turning to look at car
    look = math.sin(u * 3)
    tense = u > 0
    px = 760 if u < 8.2 else lerp(760, 380, eo(prog(u, 8.2, 9.2)))
    person(c, px, oy + 620, 0.55, OLIVE_D, SKIN[0], face="sad" if u > 7 else "flat", look=-abs(look), glasses=True)
    car(c, 230, oy + 870, 0.75, CAR, ticket=eo(prog(u, 6.4, 7.0)))
    ox = lerp(-120, 420, eo(prog(u, 3.5, 6.2)))
    if u > 3.5: officer(c, ox if u < 7.2 else lerp(420, -200, eo(prog(u, 7.2, 8.5))), oy + 900, 0.5)
    # clock
    m = int(lerp(0, 12, prog(u, 0, 9.5)))
    c.pill_text(170, oy + 120, f"{m} دقيقة", 44, IVORY, RED)
    c.pill_text(W / 2, oy + 60, "بدون رنّة", 50, IVORY, CHAR)

def half_with(c, oy, u, t):
    c.rect(0, oy, W, 960, SAGE)
    c.rect(0, oy + 780, W, 180, (170, 170, 170))
    shop(c, oy)
    qr(c, 940, oy + 640, 0.45)
    if u < 1.6:
        px = lerp(860, 700, eo(prog(u, 0, 0.8)))
        person(c, px, oy + 620, 0.55, OLIVE_D, SKIN[0], face="smile", glasses=True)
        car(c, 230, oy + 870, 0.75, CAR)
    elif u < 7.0:
        car(c, 230, oy + 870, 0.75, CAR, ac=1, t=t, driver=SKIN[0])
        if u > 5.8:
            notif(c, 560, oy + 420 - (1 - eo(prog(u, 5.8, 6.2))) * 300, 0.75, "الشاورما جاهزة!", "تفضّل استلم طلبك")
    else:
        px = lerp(380, 700, eo(prog(u, 7.0, 7.8)))
        car(c, 230, oy + 870, 0.75, CAR)
        person(c, px, oy + 620, 0.55, OLIVE_D, SKIN[0], face="smile", glasses=True)
        # sandwich
        c.rect(px - 90, oy + 360, 70, 120, (240, 225, 190), r=30)
    m = int(lerp(0, 12, prog(u, 0, 9.5)))
    c.pill_text(170, oy + 120, f"{m} دقيقة", 44, IVORY, OLIVE)
    c.pill_text(W / 2, oy + 60, "مع رنّة", 50, IVORY, OLIVE)

def frame(t):
    if t >= 15.0:
        c = C(OLIVE); endcard(c, t - 15.0, "نفس الشاورما. نفس الوقت.", "بس وين بدك تستنى؟"); return c
    if t < 2.5:
        c = C(IVORY)
        c.rect(0, 1300, W, 620, (170, 170, 170))
        for i in range(6): c.rect(60 + i * 180, 1600, 100, 20, IVORY)
        shop(c, 450)
        car(c, 300, 1480, 1.3, CAR)
        car(c, 300 - 40, 1300, 0.9, (150, 150, 150))  # parked car behind (double park)
        officer(c, lerp(1200, 900, eo(prog(t, 0.8, 2.2))), 1500, 0.8)
        caption(c, 200, "دبل بارك\nقدّام الشاورما؟", t, 0.15, 84, IVORY, CHAR)
        return c
    c = C(IVORY)
    u = (t - 2.5) * 0.95 + 0.0
    half_without(c, 0, u, t)
    half_with(c, 960, u, t)
    c.rect(0, 952, W, 16, CHAR)
    if t > 12.2:
        q = eo(prog(t, 12.2, 12.7))
        c.pill_text(W / 2, 520, "12 دقيقة + مخالفة", 64 * q + 1, IVORY, RED)
        c.pill_text(W / 2, 1480, "12 دقيقة بالمكيّف", 64 * q + 1, IVORY, OLIVE)
    return c

def audio():
    b = buf(DUR)
    add(b, sine(660, 0.4, 0.2, 0.15), 0.9); add(b, sine(520, 0.4, 0.2, 0.15), 1.3)  # horn-ish
    music(b, 2.5, 15.2, 112, amp=0.85)
    add(b, whoosh(0.5, 0.3), 2.3)
    for i in range(int(12.5 / 0.8)): add(b, tick(0.06, 1800), 2.5 + i * 0.8)
    add(b, sine(300, 0.6, 0.25, 0.2), 2.5 + 6.6)  # ticket thud
    add(b, kick(0.6), 2.5 + 6.6)
    add(b, chime(0.5), 2.5 + 6.1)
    add(b, pop(0.35), 12.2)
    music(b, 15.0, DUR, 112, drums=False, amp=0.8)
    add(b, chime(0.45), 15.1)
    return b

if __name__ == "__main__":
    write_wav("/tmp/r4.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            frame(float(ts)).frame().save(f"/tmp/r4_{ts}.png")
    else:
        render(HERE + "/out/reel4.mp4", DUR, frame, "/tmp/r4.wav")
