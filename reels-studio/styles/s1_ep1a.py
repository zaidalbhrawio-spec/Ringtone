"""Series «مين نادى؟» ep1 midday (customer side): «أي محمد؟» 9.5 s"""
from s1_common import *

DUR = 9.5
VO = os.path.join(os.path.dirname(SDIR), "vo", "series1")
CAST = [  # x, shirt, skin, hair, kind
    (230, (196, 120, 90), SKIN[0], CHAR, "laptop"),
    (540, (90, 110, 160), SKIN[2], (70, 50, 40), "stand"),
    (850, (230, 150, 40), SKIN[3], CHAR, "delivery"),
]
BEATS = [1.15, 1.85, 2.55]


def cast(c, t, turn, arm, face_override=None):
    for i, (x, shirt, skin, hair, kind) in enumerate(CAST):
        tq = eo((t - BEATS[i]) / 0.18) if turn else 1.0
        look = lerp(-1 if i != 0 else 1, 0, tq) if turn else 0
        face = face_override or ("o" if tq > 0.5 else "flat")
        bob = math.sin(min(1, tq) * math.pi) * -20
        a = arm if isinstance(arm, (int, float)) else arm[i]
        if kind == "laptop":
            sitter(c, x, 1450 + bob, 1.05, shirt, skin, hair, face, look, a)
        elif kind == "delivery":
            guy(c, x, 1720 + bob, 1.05, shirt, skin, hair, face, look, a, cap=(200, 60, 50))
        else:
            guy(c, x, 1720 + bob, 1.05, shirt, skin, hair, face, look, a, beard=True)


def frame(t):
    c = C(WALL)
    dx, dy = shake(t, 0.12, 26, 0.5)
    if t < 1.0:  # A: cup slams on counter, big shout
        cafe_bg(c)
        counter(c, 1250)
        drop = eo(t / 0.14)
        sq = 1 + 0.25 * math.exp(-max(0, t - 0.14) * 18) * (t > 0.14)
        cup(c, W / 2 + dx, lerp(900, 1236, drop), 1.6 * sq, TEAL, steam=0.6, t=t, label="محمد")
        p = eo((t - 0.1) / 0.2)
        if p > 0:
            c.text(W / 2 + dx, 560 + dy, "محمّــــــد!", 150 * lerp(0.6, 1, back(p)), CHAR, 900)
    elif t < 4.3:  # B: three heads turn on three beats
        cafe_bg(c)
        cast(c, t, True, 0.0)
        c.pill_text(W / 2, 520, "أيّ محمد فيهم؟", 76, LIME, CHAR, r=36)
        for i, b in enumerate(BEATS):
            q = prog(t, b, b + 0.4)
            if 0 < q < 1:
                x = CAST[i][0]
                c.circle(x, 1000, 60 + 140 * q, outline=mix(CHAR, WALL, q), width=10 * (1 - q) + 1)
    elif t < 6.8:  # C: top view, three hands reach for the same cup, freeze
        c.bg = (180, 150, 115)
        c.rect(0, 0, W, H, c.bg)
        c.circle(W / 2, 980, 420, fill=(205, 175, 135))
        u = t - 4.3
        reach = eo(u / 0.7)
        cup_top = (W / 2, 980)
        for k, (ang, col, skin) in enumerate([(200, CAST[0][1], CAST[0][2]), (270, CAST[1][1], CAST[1][2]), (340, CAST[2][1], CAST[2][2])]):
            ra = math.radians(ang)
            sx_, sy_ = W / 2 + math.cos(ra) * 1100, 980 - math.sin(ra) * 1100
            r_end = lerp(900, 150, reach)
            ex_, ey_ = W / 2 + math.cos(ra) * r_end, 980 - math.sin(ra) * r_end
            c.line([(sx_, sy_), (ex_, ey_)], col, 110)
            c.circle(ex_, ey_, 70, fill=skin)
        c.circle(W / 2, 980, 100, fill=WHITE, outline=CHAR, width=8)
        c.circle(W / 2, 980, 70, fill=TEAL)
        c.text(W / 2, 980, "محمد", 34, LIME, 900)
        if u > 0.75:
            c.pill_text(W / 2, 400, "محمد… أبو الآيس لاتيه", 66, CHAR, WHITE, r=36)
        if 0.7 < u < 0.95:
            c.rect(0, 0, W, H, None, outline=WHITE, width=24)
    else:  # D: all three raise hands
        cafe_bg(c)
        u = t - 6.8
        arms = [eo((u - i * 0.12) / 0.3) for i in range(3)]
        cast(c, t, False, arms, face_override="grin")
        c.pill_text(W / 2, 520, "التلاتة: أنا!", 76, LIME, CHAR, r=36)
        q = eo((u - 0.9) / 0.4)
        if q > 0:
            c.pill_text(W / 2, 700 + (1 - q) * 30, "ابعتها لمحمد اللي بتعرفه", 52, mix(c.bg, CHAR, q), mix(c.bg, WHITE, q), r=30)
    series_tag(c, "الحلقة الأولى", 1.0)
    return c.frame()


def audio():
    b = buf(DUR)
    music(b, 1.0, DUR, bpm=104, amp=0.45)
    add(b, kick(0.9), 0.12); add(b, clap(0.35), 0.12)
    for bt in BEATS:
        add(b, kick(0.8), bt); add(b, pop(0.4), bt)
    add(b, whoosh(0.5, 0.3), 4.2)
    for i in range(3): add(b, pop(0.35), 6.8 + i * 0.12)
    v1 = vo_clip(f"{VO}/ep1a_1.wav"); v2 = vo_clip(f"{VO}/ep1a_2.wav")
    if v1 is not None: add(b, v1 * 1.3, 0.15)
    if v2 is not None: add(b, v2 * 1.2, 5.0)
    return b


if __name__ == "__main__":
    main("s1_ep1a", DUR, frame, audio)
