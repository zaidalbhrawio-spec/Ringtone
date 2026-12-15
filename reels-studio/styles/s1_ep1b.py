"""Series «مين نادى؟» ep1 evening (barista / owner side): «الرابع» 13 s"""
from s1_common import *
from b5_common import endcard

DUR = 13.0
VO = os.path.join(os.path.dirname(SDIR), "vo", "series1")
CAST = [(230, (196, 120, 90), SKIN[0], CHAR, {}),
        (540, (90, 110, 160), SKIN[2], (70, 50, 40), {"beard": True}),
        (850, (230, 150, 40), SKIN[3], CHAR, {"cap": (200, 60, 50)})]
FOURTH = dict(shirt=(120, 90, 160), skin=SKIN[1], hair=(60, 40, 30))
T_TAP = 7.0


def three(c, t, arm, face, ox=0):
    for x, shirt, skin, hair, kw in CAST:
        guy(c, x + ox, 1500, 0.95, shirt, skin, hair, face, 0, arm, **kw)


def frame(t):
    c = C(WALL)
    if t < 6.0:  # A + B: behind the counter, then pan to the window
        pan = eio(prog(t, 2.3, 3.2)) * 1080
        c.rect(0, 0, W, 1500, WALL); c.rect(0, 1500, W, H - 1500, FLOOR)
        # window on the second "screen"
        wx = 1080 - pan
        c.rect(wx + 140, 380, 800, 900, (170, 210, 205), outline=CHAR, width=12)
        c.rect(wx + 140, 1180, 800, 100, (150, 150, 145))
        bob = math.sin(t * 9) * 14
        guy(c, wx + 560, 1260 + bob, 0.9, look=math.sin(t * 4.5) * 0.6, face="grin", headset=True, **FOURTH)
        c.line([(wx + 330, 380), (wx + 330, 1280)], CHAR, 10)
        # notes
        for k in range(3):
            q = (t * 0.7 + k / 3) % 1
            nx, ny, col = wx + 720 + k * 50, 760 - q * 260, mix(CHAR, (170, 210, 205), q)
            c.ellipse(nx, ny, 18, 13, fill=col); c.line([(nx + 15, ny), (nx + 15, ny - 60)], col, 6)
        three(c, t, 1.0, "grin", ox=-pan)
        # counter + espresso machine in front (barista POV)
        c.rect(0, 1560, W, 400, TEAL); c.rect(0, 1540, W, 36, CHAR, r=10)
        c.rect(40 - pan, 1330, 260, 230, (150, 155, 160), r=20)
        c.rect(70 - pan, 1360, 200, 60, CHAR, r=10)
        cup(c, 860 - pan, 1545, 1.0, TEAL, steam=0.8, t=t, label="محمد")
        if t < 2.4:
            c.pill_text(W / 2, 520, "المصيبة: إنهم أربعة", 72, LIME, CHAR, r=36)
        else:
            q = eo(prog(t, 3.0, 3.4))
            if q > 0: c.pill_text(W / 2, 260 + 260 * q, "وصاحب الطلب؟ برّا", 72, LIME, CHAR, r=36)
    elif t < 9.6:  # C: tablet tap, then phone rings
        c = C(TEAL)
        u = t - 6.0
        # tablet
        c.rect(110, 420, 860, 620, CHAR, r=40)
        c.rect(140, 450, 800, 560, LIGHT, r=26)
        c.text(W / 2, 540, "طلب رقم ٢٧", 64, CHAR, 900)
        c.text(W / 2, 630, "آيس لاتيه • محمد", 44, TEAL_G, 500)
        pressed = t >= T_TAP
        bc = LIME if not pressed else TEAL
        c.rect(300, 720, 480, 160, bc, r=40)
        c.text(W / 2, 802, "جاهز", 70, TEAL if not pressed else LIME, 900)
        fq = eo(prog(t, T_TAP - 0.6, T_TAP))
        fy = lerp(1150, 860, fq) + (8 if pressed else 0)
        if t < T_TAP + 0.5:
            c.circle(W / 2 + 60, fy, 50, fill=SKIN[1])
            c.rect(W / 2 + 30, fy, 60, 260, SKIN[1], r=26)
        if pressed:
            rings(c, W / 2, 800, t, LIME, 3, 320, 8)
        # phone slides in
        pq = eo(prog(t, T_TAP + 0.3, T_TAP + 0.8))
        if pq > 0:
            phone(c, W / 2, lerp(2400, 1450, pq), 1.0, screen=(30, 30, 30), lit=1)
            notif(c, W / 2, lerp(2400, 1450, pq) - 160, 0.75, "طلبك جاهز! رقم ٢٧", "استلمه من الكاونتر", a=pq)
            c.text(W / 2, 1880, "محاكاة للتوضيح", 30, SAGE, 500)
        c.pill_text(W / 2, 260, "كبسة وحدة… وتلفونه بيرن", 60, CHAR, LIME, r=34)
    elif t < 11.0:  # D: the 4th walks in holding his phone, three hands drop
        u = t - 9.6
        c.rect(0, 1500, W, H - 1500, FLOOR)
        down = 1 - eo(u / 0.4)
        three(c, t, down, "flat", ox=-130)
        guy(c, lerp(1250, 930, eo(u / 0.6)), 1560, 0.95, look=-0.6, face="grin", phone_up=1.0, headset=True, **FOURTH)
        c.pill_text(W / 2, 520, "بدون صريخ", 76, LIME, CHAR, r=36)
    else:  # endcard
        c = C(TEAL)
        im = c.frame()
        endcard(im, t - 11.0)
        c2 = None
        return _tag(im)
    series_tag(c, "الحلقة الأولى", 1.0)
    return c.frame()


def _tag(im):
    return im


def audio():
    b = buf(DUR)
    music(b, 0.0, DUR, bpm=96, amp=0.35)
    add(b, whoosh(0.6, 0.3), 2.3)
    add(b, pop(0.5), T_TAP)
    add(b, chime(0.6), T_TAP + 0.1)
    add(b, whoosh(0.4, 0.25), 9.6)
    add(b, chime(0.4), 11.1)
    for name, t0, g in (("ep1b_1", 0.25, 1.2), ("ep1b_2", 2.6, 1.2), ("ep1b_3", 6.05, 1.2), ("ep1b_4", 11.2, 1.2)):
        v = vo_clip(f"{VO}/{name}.wav")
        if v is not None: add(b, v * g, t0)
    return b


if __name__ == "__main__":
    main("s1_ep1b", DUR, frame, audio)
