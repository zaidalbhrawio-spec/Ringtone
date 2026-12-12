"""Style 1: Kinetic typography. Words are the visuals, every cut lands on the beat."""
from common import *

DUR, BPM = 7.0, 120
BEAT = 60 / BPM

ROW_TXT = "استنيت  •"
ROW_SOLID = text_sprite(ROW_TXT, 150, LIME, pad=0)
ROW_OUT = outline_sprite(ROW_TXT, 150, LIGHT, width=3, pad=0)
GAP = 130
W_WAIT = text_sprite("استنيت؟", 210, LIGHT)
W_TOP = text_sprite("لما تطلب قهوتك وتقعد", 54, LIME, w=800)
W_RANN = text_sprite("رنّ", 480, TEAL)
W_ORDER = text_sprite("طلبك", 300, LIGHT)
W_READY = text_sprite("جاهز", 300, LIME)
W_SUB = [text_sprite(s, 84, LIGHT, w=800) for s in ("بدون", "ما", "توقف", "عالكاونتر")]
W_TAG = text_sprite("رنّة… طلبك بناديلك", 72, LIME)
LOGO = brand("vertical_light", 420).resize((420, int(420 * brand("vertical_light", 420).height / brand("vertical_light", 420).width)), Image.LANCZOS)

def squash(t, t0, k=7.0, amp=0.45):
    if t < t0: return 1.0, 1.0
    u = t - t0
    sy = 1 + amp * math.exp(-k * u) * math.cos(u * 22)
    return 1 / sy, sy

def shake(t, t0, amp=18, dur=0.35):
    u = t - t0
    if u < 0 or u > dur: return 0, 0
    a = amp * (1 - u / dur)
    return a * math.sin(u * 90), a * math.cos(u * 77)

def frame(t):
    if 2.6 <= t < 3.6:
        bg = LIGHT if t < 2.68 else LIME
    else:
        bg = TEAL
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)

    if t < 0.7:
        dx, dy = shake(t, 0.12)
        q = back(prog(t, 0, 0.16))
        place(im, W_WAIT, W / 2 + dx, H / 2 + dy, lerp(3.0, 1.0, clamp(q)) if q < 1 else 1.0, alpha=clamp(q * 3))
        place(im, W_TOP, W / 2, H / 2 - 230, alpha=eo(prog(t, 0.2, 0.4)))
    elif t < 2.6:
        u = t - 0.7
        speed = 260 + 900 * u ** 1.6           # accelerating marquee = growing impatience
        rows = 9
        for r in range(rows):
            y = 130 + r * 205
            sp = ROW_SOLID if r % 2 == 0 else ROW_OUT
            per = sp.width + GAP
            off = (u * speed * (1 if r % 2 else -1) + r * 173) % per
            for k in range(-1, int(W / per) + 2):
                place(im, sp, k * per + off, y)
        # clock pill
        secs = int(7 * 60 + u * 190)
        pill = text_sprite(f"{secs // 60:02d}:{secs % 60:02d}", 150, LIGHT)
        sc = 1 + 0.06 * math.sin(u * 30)
        bw, bh = pill.width + 80, pill.height + 30
        d.rounded_rectangle([W / 2 - bw / 2, H / 2 - bh / 2, W / 2 + bw / 2, H / 2 + bh / 2], 40, fill=CHARCOAL)
        place(im, pill, W / 2, H / 2 + 6, sc)
    elif t < 3.6:
        u = t - 2.7
        for i in range(4):  # expanding rings on the RANN
            p = (u * 1.4 + i / 4) % 1
            r = 120 + p * 900
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=mix(TEAL, LIME, p), width=int(26 * (1 - p)) + 2)
        dx, dy = shake(t, 2.7, 26, 0.5)
        sx, sy = squash(t, 2.7, 6, 0.5)
        place(im, W_RANN, W / 2 + dx, H / 2 + dy, sx * lerp(0.2, 1, back(prog(t, 2.68, 2.85))), sy * lerp(0.2, 1, back(prog(t, 2.68, 2.85))))
    elif t < 5.6:
        lift = eio(prog(t, 4.7, 5.0)) * 180
        # طلبك drops from top
        q = eo(prog(t, 3.6, 3.75))
        sx, sy = squash(t, 3.75)
        place(im, W_ORDER, W / 2, lerp(-300, H / 2 - 200, q) - lift, sx, sy)
        if t >= 4.1:
            q = eo(prog(t, 4.1, 4.25))
            sx, sy = squash(t, 4.25)
            place(im, W_READY, W / 2, lerp(H + 300, H / 2 + 120, q) - lift, sx, sy)
            # underline swipe
            uw = 520 * eo(prog(t, 4.3, 4.6))
            d.rectangle([W / 2 - uw / 2, H / 2 + 270 - lift, W / 2 + uw / 2, H / 2 + 290 - lift], fill=LIME)
        # sub words on beats, right-to-left
        x = W / 2 + 330
        xs = []
        widths = [s.width for s in W_SUB]
        total = sum(widths) + 24 * (len(widths) - 1)
        x = W / 2 + total / 2
        for i, sp in enumerate(W_SUB):
            t0 = 4.85 + i * BEAT / 2
            q = back(prog(t, t0, t0 + 0.18))
            place(im, sp, x - sp.width / 2, H / 2 + 400 - lift + (1 - clamp(q)) * 40, max(0.01, q))
            x -= sp.width + 24
    else:
        u = t - 5.6
        q = back(prog(u, 0, 0.35))
        for i in range(3):
            p = (u * 0.9 + i / 3) % 1
            r = 80 + p * 300
            d.ellipse([W / 2 - r, 760 - r, W / 2 + r, 760 + r], outline=mix(LIME, TEAL, p), width=int(10 * (1 - p)) + 1)
        place(im, LOGO, W / 2, 820, max(0.01, q))
        place(im, W_TAG, W / 2, 1250 + (1 - eo(prog(u, 0.25, 0.6))) * 50, alpha=eo(prog(u, 0.25, 0.6)))
    return grain(im, 7, t)

def audio():
    b = buf(DUR + 0.5)
    t = 0.0
    while t < 2.6:       # driving 4-on-the-floor, ticks double up
        add(b, kick(0.55), t); add(b, hat(0.07), t + BEAT / 2)
        if t > 1.2: add(b, tick(0.12), t + BEAT / 4); add(b, tick(0.12), t + 3 * BEAT / 4)
        t += BEAT
    add(b, kick(0.8), 0.12); add(b, whoosh(0.5, 0.2), 0.0)
    add(b, whoosh(0.4, 0.35), 2.25)
    add(b, chime(0.7), 2.7)
    add(b, kick(0.7), 3.75); add(b, pop(0.4), 3.75)
    add(b, kick(0.7), 4.25); add(b, pop(0.4), 4.25)
    for i in range(4): add(b, tick(0.2, 3200), 4.85 + i * BEAT / 2)
    music(b, 3.6, DUR, BPM, chords=((57, 60, 64), (53, 57, 60)), drums=True, amp=0.8)
    add(b, chime(0.4), 5.65)
    return b

if __name__ == "__main__":
    main("style1_kinetic", DUR, frame, audio)
