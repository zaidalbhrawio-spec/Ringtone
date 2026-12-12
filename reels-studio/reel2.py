import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lib import *

DUR = 18.0
SEATS = [180, 360, 540, 720, 900]
PEOPLE = [(CLAY, SKIN[0], CHAR), ((120, 120, 160), SKIN[2], CHAR), (OLIVE_D, SKIN[3], (110, 70, 40)), ((170, 110, 100), SKIN[1], CHAR), ((90, 120, 130), SKIN[0], (60, 40, 30))]
# who stands for each called name (time, name, indices)
CALLS = [(0.3, "حمّوووودة؟!", [0, 1, 2, 3, 4]), (3.2, "أحمد؟", [0, 3]), (4.6, "محمد؟", [1, 2, 4]), (6.0, "مهنّد؟", [3]), (7.4, "زييييد؟", [2, 4])]

def lift_for(i, t, calm=False):
    v = 0.0
    for t0, _, idx in CALLS:
        if i in idx:
            up = eo(prog(t, t0 + 0.15, t0 + 0.4)); down = eio(prog(t, t0 + 1.05, t0 + 1.35))
            v = max(v, up * (1 - down))
    return v

def scene_row(c, t, calm=False, who=None):
    c.rect(0, 1380, W, 540, SAND)
    for i, x in enumerate(SEATS):
        sh, sk, hr = PEOPLE[i]
        lift = lift_for(i, t) if not calm else (eo(prog(t, *who[i])) if who and i in who else 0)
        face = "o" if lift > 0.2 and not calm else ("smile" if calm else "flat")
        seated(c, x, 1250, 0.62, sh, sk, hr, face=face, look=0, lift=lift)
        if calm:
            # phone in hand
            lit = who and i in who and t > who[i][0] - 0.4
            c.rect(x - 28, 1110 - (lift * 112), 56, 96, CHAR, r=10)
            c.rect(x - 22, 1116 - (lift * 112), 44, 84, OLIVE if lit else (90, 95, 100), r=7)
            if lit and t < who[i][0] + 0.6: rings(c, x, 1150 - lift * 112, t, OLIVE, 2, 80, 5)

def barista(c, x, y):
    person(c, x, y + 330, 0.7, OLIVE_D, SKIN[1], face="o")
    c.rect(x - 380, y + 120, 760, 260, CLAY, r=20)

def frame(t):
    if t >= 15.0:
        c = C(OLIVE); endcard(c, t - 15.0, "خلّي اسمك لصحابك.", "رنّة بتعرف طلبك لحالها", cta="شو أغرب اسم انكتب عكوبك؟"); return c
    if t < 9.0:
        c = C(IVORY)
        shake = math.sin(t * 60) * 6 * (1 - prog(t, 0.3, 1.5))
        barista(c, W / 2 + shake, 420)
        for t0, name, _ in CALLS:
            if t0 <= t < t0 + 1.35:
                q = back(prog(t, t0, t0 + 0.25))
                c.bubble(W / 2 + 230 * (1 if int(t0) % 2 else -1), 190, name, 96 if t0 < 1 else 84, sc=q)
        scene_row(c, t)
        # cup with wrong names
        if t > 7.4:
            q = back(prog(t, 7.4, 7.7))
            cup(c, W / 2, 1800, 1.1 * q + 0.01, OLIVE, steam=0.5, t=t, label="زييييد")
        if 4.6 < t < 7.2:
            c.pill_text(W / 2, 1600, "ليان صارت «ليمون»".replace("«", "").replace("»", ""), 54, IVORY, CHAR)
        caption(c, 1600, "خمسة قاموا. ولا واحد إله.", t, 1.2, 54, IVORY, OLIVE, dur=1.8)
        return c
    if t < 11.0:
        # freeze frame, desaturated
        c = C(mix(IVORY, (200, 200, 200), 0.6))
        barista(c, W / 2, 420)
        scene_row(c, 7.6)
        c.rect(0, 0, W, H, None, outline=CHAR, width=24)
        q = back(prog(t, 9.1, 9.5))
        c.pill_text(W / 2, 960, "ليش أصلاً\nبننادي؟", 110 * q + 1, IVORY, CHAR, r=50)
        return c
    # calm with Rannah
    c = C(SAGE)
    c.rect(W / 2 - 380, 460, 760, 300, CLAY, r=20)
    qr(c, W / 2 - 220, 720, 0.85)
    c.text(W / 2 + 160, 640, "هدوء.", 90, IVORY, 900)
    who = {1: (11.6, 12.0), 4: (12.8, 13.2), 2: (14.0, 14.4)}
    scene_row(c, t, calm=True, who=who)
    caption(c, 250, "ولا اسم. ولا صريخ.", t, 11.3, 76, IVORY, OLIVE)
    return c

def audio():
    b = buf(DUR)
    music(b, 0, 9.0, 128, chords=((50, 53, 57), (48, 52, 55)), amp=0.8, mel=[0, 12, 7, 12, 0, 12, 10, 12])
    for t0, _, idx in CALLS:
        add(b, pop(0.45), t0)
        # buzz shout = saw-ish burst
        n = int(0.5 * SR); tt = np.arange(n) / SR
        f = 220 + 60 * np.sin(tt * 30)
        add(b, 0.12 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.01, 0.2), t0 + 0.02)
        for k in range(len(idx)): add(b, pop(0.15), t0 + 0.2 + k * 0.04)
    add(b, whoosh(0.5, 0.35), 8.7)
    add(b, kick(0.8), 9.05)
    add(b, chime(0.5), 11.6); add(b, chime(0.4), 12.8); add(b, chime(0.4), 14.0)
    music(b, 11.0, DUR, 88, drums=False, amp=0.8)
    add(b, chime(0.45), 15.1)
    return b

if __name__ == "__main__":
    write_wav("/tmp/r2.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            frame(float(ts)).frame().save(f"/tmp/r2_{ts}.png")
    else:
        render(HERE + "/out/reel2.mp4", DUR, frame, "/tmp/r2.wav")
