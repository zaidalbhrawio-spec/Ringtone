"""Batch 03 / reel10 (kinetic): ٧ دقايق كل يوم = ٤٢ ساعة بالسنة واقف عالكاونتر"""
from common import *
from style1_kinetic import squash, shake, ROW_SOLID, ROW_OUT, GAP, LOGO
DUR, BPM = 12.0, 120
BEAT = 60 / BPM
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
T_TOP = text_sprite("كل يوم بتستنى طلبك", 60, LIME, w=800)
T_7 = text_sprite("٧ دقايق", 260, LIGHT)
T_STAND = text_sprite("واقف عالكاونتر", 70, LIME, w=800)
ROW_TXT = "واقف  •"
R_SOL = text_sprite(ROW_TXT, 150, LIME, pad=0); R_OUT = outline_sprite(ROW_TXT, 150, LIGHT, width=3, pad=0)
T_X = text_sprite("× ٣٦٥ يوم", 150, LIGHT)
T_EQ = text_sprite("=", 160, LIME)
T_H = text_sprite("ساعة", 120, LIME)
T_DAYS = [text_sprite("يعني", 90, LIGHT), text_sprite("يومين كاملين", 150, LIME), text_sprite("من سنتك", 90, LIGHT)]
T_RANN = text_sprite("رنّ", 480, TEAL)
T_SIT = text_sprite("اقعد.", 260, LIGHT); T_REL = text_sprite("ارتاح.", 260, LIME)
T_PH = text_sprite("وتلفونك بناديك لما يجهز", 62, LIGHT, w=800)
T_TAG = text_sprite("ابعته لصاحبك اللي دايماً واقف", 58, LIME)
def frame(t):
    bg = LIME if 6.6 <= t < 7.6 else TEAL
    im = Image.new("RGB", (W, H), bg); d = ImageDraw.Draw(im)
    if t < 1.6:
        dx, dy = shake(t, 0.35)
        place(im, T_TOP, W / 2, H / 2 - 260, alpha=eo(prog(t, 0, 0.3)))
        q = back(prog(t, 0.25, 0.45)); sx, sy = squash(t, 0.45)
        place(im, T_7, W / 2 + dx, H / 2 + dy, lerp(2.5, 1, clamp(q)) * sx, lerp(2.5, 1, clamp(q)) * sy, alpha=clamp(q * 3))
        place(im, T_STAND, W / 2, H / 2 + 230, alpha=eo(prog(t, 0.9, 1.2)))
    elif t < 3.0:
        u = t - 1.6; speed = 300 + 1100 * u ** 1.5
        for r in range(9):
            y = 130 + r * 205; sp = R_SOL if r % 2 == 0 else R_OUT; per = sp.width + GAP
            off = (u * speed * (1 if r % 2 else -1) + r * 173) % per
            for k in range(-1, int(W / per) + 2): place(im, sp, k * per + off, y)
    elif t < 5.2:
        u = t - 3.0
        q = back(prog(u, 0, 0.2)); sx, sy = squash(t, 3.2)
        place(im, T_X, W / 2, H / 2 - 360, lerp(0.3, 1, clamp(q)) * sx, lerp(0.3, 1, clamp(q)) * sy)
        if u > 0.6:
            place(im, T_EQ, W / 2, H / 2 - 160, back(prog(u, 0.6, 0.8)))
            n = int(42 * eo(prog(u, 0.8, 1.7)))
            num = text_sprite(str(n).translate(AR), 380, LIME)
            dx, dy = shake(t, 4.75, 20, 0.4)
            place(im, num, W / 2 + dx, H / 2 + 120 + dy)
            place(im, T_H, W / 2, H / 2 + 400, alpha=eo(prog(u, 1.6, 1.9)))
    elif t < 6.6:
        u = t - 5.2
        for i, sp in enumerate(T_DAYS):
            q = back(prog(u, 0.05 + i * 0.25, 0.3 + i * 0.25))
            place(im, sp, W / 2, H / 2 - 220 + i * 200 + (1 - clamp(q)) * 40, max(0.01, q))
        uw = 760 * eo(prog(u, 0.9, 1.2)); d.rectangle([W / 2 - uw / 2, H / 2 + 80, W / 2 + uw / 2, H / 2 + 96], fill=LIME)
    elif t < 7.6:
        u = t - 6.7
        for i in range(4):
            p = (u * 1.4 + i / 4) % 1; r = 120 + p * 900
            d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], outline=mix(TEAL, LIME, p), width=int(26 * (1 - p)) + 2)
        dx, dy = shake(t, 6.65, 26, 0.5); sx, sy = squash(t, 6.65, 6, 0.5); k = lerp(0.2, 1, back(prog(t, 6.6, 6.78)))
        place(im, T_RANN, W / 2 + dx, H / 2 + dy, sx * k, sy * k)
    elif t < 10.0:
        q = eo(prog(t, 7.6, 7.75)); sx, sy = squash(t, 7.75)
        place(im, T_SIT, W / 2, lerp(-300, H / 2 - 260, q), sx, sy)
        if t > 8.1:
            q = eo(prog(t, 8.1, 8.25)); sx, sy = squash(t, 8.25)
            place(im, T_REL, W / 2, lerp(H + 300, H / 2 + 20, q), sx, sy)
        place(im, T_PH, W / 2, H / 2 + 300, alpha=eo(prog(t, 8.8, 9.1)))
    else:
        u = t - 10.0
        for i in range(3):
            p = (u * 0.9 + i / 3) % 1; r = 80 + p * 300
            d.ellipse([W / 2 - r, 760 - r, W / 2 + r, 760 + r], outline=mix(LIME, TEAL, p), width=int(10 * (1 - p)) + 1)
        place(im, LOGO, W / 2, 820, max(0.01, back(prog(u, 0, 0.35))))
        place(im, T_TAG, W / 2, 1270 + (1 - eo(prog(u, 0.25, 0.6))) * 50, alpha=eo(prog(u, 0.25, 0.6)))
    return grain(im, 7, t)
def audio():
    b = buf(DUR + 0.5); t = 0.0
    while t < 6.6:
        add(b, kick(0.55), t); add(b, hat(0.07), t + BEAT / 2)
        if 1.6 < t < 3.0: add(b, tick(0.12), t + BEAT / 4); add(b, tick(0.12), t + 3 * BEAT / 4)
        t += BEAT
    add(b, kick(0.9), 0.45); add(b, whoosh(0.5, 0.3), 0.25)
    add(b, whoosh(0.4, 0.35), 2.7); add(b, kick(0.8), 3.2); add(b, pop(0.4), 3.6)
    for i in range(14): add(b, tick(0.15, 2600 + i * 60), 3.8 + i * 0.065)
    add(b, kick(0.9), 4.75)
    for i in range(4): add(b, tick(0.2, 3200), 5.3 + i * BEAT / 2)
    add(b, whoosh(0.4, 0.35), 6.35); add(b, chime(0.8), 6.65)
    add(b, kick(0.7), 7.75); add(b, pop(0.4), 7.75); add(b, kick(0.7), 8.25); add(b, pop(0.4), 8.25)
    music(b, 7.6, DUR, BPM, chords=((57, 60, 64), (53, 57, 60)), drums=True, amp=0.75)
    add(b, chime(0.4), 10.05)
    return b
if __name__ == "__main__": main("b3_r10_kinetic", DUR, frame, audio)
