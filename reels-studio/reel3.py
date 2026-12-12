import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lib import *

DUR = 19.0
SEPIA = (214, 196, 160)

def kaak(c, x, y, s=1.0):
    c.circle(x, y, 70 * s, outline=(196, 140, 70), width=36 * s)
    for a in range(0, 360, 30):
        r = 70 * s
        c.circle(x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r, 4 * s, fill=IVORY)

def room(c, t, tint=None):
    wall = IVORY if tint is None else mix(IVORY, tint, 0.5)
    c.rect(0, 0, W, H, wall)
    c.rect(0, 1400, W, 520, mix(SAGE, wall, 0.2))
    # window to street (left)
    c.rect(60, 300, 320, 420, (190, 215, 225), r=16, outline=SAND, width=14)
    c.rect(70, 600, 300, 110, mix(SAND, (190, 215, 225), 0.3))
    # reception sign (right)
    c.rect(640, 330, 380, 120, OLIVE, r=20)
    c.text(830, 392, "الاستقبال", 54, IVORY, 800)
    c.rect(640, 470, 380, 230, CLAY, r=16)

def frame(t):
    if t >= 16.0:
        c = C(OLIVE); endcard(c, t - 16.0, "الانتظار مش لازم يكون سجن.", "امسح الكود، وروح وين بدك.", cta="للعيادات والمطاعم والكافيهات"); return c
    if t < 7.0:
        c = C(IVORY); room(c, t)
        chair(c, 250, 1250, 1.0); chair(c, 830, 1250, 1.0)
        chair(c, 540, 1250, 1.0)
        sweat = prog(t, 3, 7)
        hx, hy = seated(c, 540, 1250, 1.0, OLIVE_D, SKIN[1], CHAR, face="flat", look=math.sin(t * 2) * 0.6 if t > 3 else 0, glasses=True)
        seated(c, 250, 1250, 0.95, CLAY, SKIN[3], (110, 70, 40), face="flat")
        seated(c, 830, 1250, 0.95, (120, 120, 160), SKIN[0], CHAR, face="flat")
        for k in range(int(sweat * 3)):
            c.ellipse(hx + 80 - k * 14, hy - 30 + ((t * 300 + k * 80) % 90), 9, 14, fill=(150, 200, 230))
        caption(c, 160, "إذا رحت عالحمام…\nبينادوا اسمي. أكيد.", t, 0.2, 62, CHAR, WHITE, dur=2.7)
        if t > 3.0:
            # smell of kaak through window
            q = eo(prog(t, 3, 3.6))
            for i in range(3):
                pts = [(380 + k * 14, 520 + i * 40 + math.sin(k * 0.6 + t * 4 + i) * 16) for k in range(int(12 * q) + 2)]
                c.line(pts, CLAY, 8)
            c.bubble(hx - 160, hy - 260, "     ", 70, sc=q)
            kaak(c, hx - 160, hy - 262, 0.55 * q + 0.01)
            caption(c, 1640, "قبلي 3… لا، 4.", t, 4.0, 64, IVORY, CHAR)
        return c
    if t < 10.5:
        # nightmare scenario: sepia, wobble
        c = C(SEPIA); room(c, t, SEPIA)
        u = t - 7.0
        chair(c, 540, 1250, 1.0, mix(CLAY, SEPIA, 0.4))
        if u < 1.2:
            px = lerp(540, -200, eio(u / 1.2))
            person(c, px, 1440, 0.9, OLIVE_D, SKIN[1], face="o", glasses=True)
        else:
            seated(c, 540, 1250, 1.0, (150, 90, 90), SKIN[2], CHAR, face="smile")
            c.bubble(560, 700, "نادينا عليك!\nوين كنت؟", 56, sc=back(prog(u, 1.4, 1.7)))
        if u > 2.1:
            person(c, lerp(-200, 200, eo(prog(u, 2.1, 2.6))), 1440, 0.9, OLIVE_D, SKIN[1], face="sad", glasses=True)
        c.pill_text(W / 2, 1650, "سيناريو الرعب", 70, SEPIA, CHAR)
        c.rect(0, 0, W, H, None, outline=mix(CHAR, SEPIA, 0.3), width=30)
        return c
    # reality with Rannah
    u = t - 10.5
    c = C(IVORY)
    if u < 1.6:
        room(c, t)
        qr(c, 760, 690, 0.8)
        # phone scanning
        phone(c, 560, 900, 0.55)
        q = eo(prog(u, 0.2, 0.8))
        c.text(560, 900, "تم ✓".replace("✓", ""), 40, OLIVE, 900)
        c.pill_text(W / 2, 1500, "امسح الكود عالاستقبال", 60, IVORY, OLIVE)
        caption(c, 200, "الحقيقة مع رنّة:", t, 10.6, 70, IVORY, CHAR)
        return c
    # outside in the sun
    c = C((250, 236, 205))
    c.circle(860, 260, 120, fill=(245, 200, 110))
    c.rect(0, 1300, W, 620, SAND)
    c.rect(60, 900, 380, 400, CLAY, r=20); c.text(250, 980, "كعك وشاي", 54, IVORY, 900)
    kaak(c, 250, 1160, 0.9)
    c.rect(560, 1190, 340, 40, CLAY, r=14); c.rect(580, 1230, 20, 170, mix(CLAY, CHAR, 0.3)); c.rect(860, 1230, 20, 170, mix(CLAY, CHAR, 0.3))
    hx, hy = seated(c, 700, 1200, 0.95, OLIVE_D, SKIN[1], CHAR, face="smile", glasses=True)
    kaak(c, hx + 120, hy + 200, 0.45)
    ring = u > 2.6
    phone(c, hx - 150, hy + 240, 0.33, WHITE)
    if ring:
        rings(c, hx - 150, hy + 240, t, OLIVE, 3, 120, 6)
        notif(c, W / 2, 400 - (1 - eo(prog(u, 2.6, 3.0))) * 500, 1.0, "دورك قرّب!", "تفضّل على العيادة")
    caption(c, 1650, "وأنا برا، مرتاح.", t, 12.4, 64, IVORY, OLIVE)
    return c

def audio():
    b = buf(DUR)
    # tension: low pulses
    for i in range(int(7 / 0.5)):
        add(b, sine(55, 0.5, 0.35, 0.2), i * 0.5)
        if i % 2: add(b, tick(0.08), i * 0.5)
    for i in range(int(3.5 / 0.25)):
        add(b, sine(52 + (i % 2) * 3, 0.25, 0.3, 0.1), 7 + i * 0.25)
    music(b, 7.0, 10.5, 140, chords=((45, 48, 51), (44, 47, 50)), drums=False, amp=0.6, mel=[0, 1, 0, 1, 6, 1, 0, 1])
    add(b, whoosh(0.6, 0.35), 10.2)
    add(b, pop(0.35), 11.2)
    add(b, chime(0.55), 13.1)
    music(b, 10.5, 16.2, 96, amp=0.85)
    music(b, 16.0, DUR, 96, drums=False, amp=0.8)
    add(b, chime(0.45), 16.1)
    return b

if __name__ == "__main__":
    write_wav("/tmp/r3.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            frame(float(ts)).frame().save(f"/tmp/r3_{ts}.png")
    else:
        render(HERE + "/out/reel3.mp4", DUR, frame, "/tmp/r3.wav")
