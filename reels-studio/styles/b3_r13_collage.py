"""Batch 03 / reel13 (collage stop-motion): أنواع الزباين ح٣"""
from common import *
from style5_collage import paper_bg, strip, kase_sprite, burst_sprite, star_sprite, phone_sprite, sticker, torn_poly, hop, boil, BG, LOGO, STARS, TEAL_SHEET, STEP
DUR = 13.0
TYPES = [("١. اللي بيطلب ١٠ تعديلات", "بدون سكر، حليب شوفان، نص شوت", "angry"),
         ("٢. اللي بيصوّر قهوته", "١٥ صورة… والقهوة بردت", "sleepy"),
         ("٣. اللي بينسى طلبه وبيروح", "القهوة لسا هناك من امبارح", "sad")]
KS = {m: kase_sprite(m) for m in ("angry", "sleepy", "sad", "love", "shock")}
HEAD = strip("أنواع الزباين  |  ح٣", 56, TEAL, LIME, 11)
TS = [strip(a, 60, LIGHT, CHARCOAL, 20 + i) for i, (a, b, m) in enumerate(TYPES)]
SS = [strip(b, 44, CHARCOAL, (252, 250, 244), 30 + i) for i, (a, b, m) in enumerate(TYPES)]
T4 = strip("٤. إنت: طلبت وقعدت", 64, TEAL, LIME, 40)
T4b = strip("وتلفونك ناداك", 52, CHARCOAL, (252, 250, 244), 41)
PHONE = phone_sprite(); BURST = burst_sprite("رنّ!")
Q1 = strip("إنت أي نوع؟", 90, LIGHT, TEAL, 50, 60, 34)
Q2 = strip("اكتب الرقم بالكومنتات", 52, CHARCOAL, (252, 250, 244), 51)
def cam_sprite():
    def dr(c):
        c.rect(20, 60, 300, 200, CHARCOAL, r=30); c.rect(110, 30, 120, 50, CHARCOAL, r=14)
        c.circle(170, 160, 70, fill=TEAL); c.circle(170, 160, 40, fill=LIME)
    return sticker(sprite_from(dr, 340, 280), border=10)
CAM = cam_sprite()
def frame(t_real):
    t = math.floor(t_real * STEP) / STEP; fi = int(t * STEP); im = BG.copy()
    def put(sp, x, y, sc=1.0, rot=0.0, key=0):
        if sc <= 0.02: return
        br, bx, by = boil(fi * 31 + key); place(im, sp, x + bx, y + by, sc, rot=rot + br)
    if t < 1.5:
        put(TEAL_SHEET, W / 2, lerp(H + 500, 1560, eo(prog(t, 0, 0.5))), key=1)
        put(HEAD, W / 2, 300, hop(t, 0.1), rot=-3, key=2)
        put(KS["shock"], W / 2, 1050, hop(t, 0.4), rot=3, key=3)
        return grain(im, 9, t)
    if t < 9.0:
        i = min(2, int((t - 1.5) / 2.5)); u = t - 1.5 - i * 2.5
        put(TEAL_SHEET, W / 2, 1600, key=1); put(HEAD, W / 2, 180, 0.8, rot=-3, key=2)
        put(TS[i], W / 2, 440, hop(u, 0.0, 0.3), rot=(-3, 2, -2)[i], key=10 + i)
        put(KS[TYPES[i][2]], W / 2 - 60, 1080, hop(u, 0.2), rot=(-4, 3, -2)[i], key=20 + i)
        if i == 1: put(CAM, 820, 820, hop(u, 0.6), rot=12, key=40)
        put(SS[i], W / 2 + 40, 1640, hop(u, 0.9, 0.3), rot=(2, -3, 3)[i], key=30 + i)
        return grain(im, 9, t)
    if t < 11.2:
        u = t - 9.0
        put(TEAL_SHEET, W / 2, 1600, key=1); put(HEAD, W / 2, 180, 0.8, rot=-3, key=2)
        put(T4, W / 2, 430, hop(u, 0.0), rot=-2, key=50); put(T4b, W / 2 + 60, 580, hop(u, 0.15), rot=2, key=54)
        put(KS["love"], 330, 1150, hop(u, 0.2), rot=-4, key=51)
        put(PHONE, 800, 1150, hop(u, 0.5), rot=7, key=52)
        put(BURST, 780, 820, hop(u, 0.6), rot=-10, key=53)
        for k, (sx, sy) in enumerate([(150, 760), (960, 1500), (120, 1560), (560, 800)]):
            put(STARS[k % 3], sx, sy, hop(u, 0.7 + k * 0.08, 0.25), rot=k * 25, key=60 + k)
        return grain(im, 9, t)
    u = t - 11.2
    put(TEAL_SHEET, W / 2, 1650, key=1)
    put(Q1, W / 2, 650, hop(u, 0.0), rot=-3, key=70); put(Q2, W / 2, 860, hop(u, 0.3), rot=2, key=71)
    put(LOGO, W / 2, 1420, hop(u, 0.5), rot=-2, key=72)
    return grain(im, 9, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 9.0, 108, chords=((57, 60, 64), (52, 55, 59), (53, 57, 60), (55, 59, 62)), drums=True, amp=0.6, mel=[0, 3, 7, 3, 0, 3, 7, 10])
    music(b, 9.0, DUR, 120, chords=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)), drums=True, amp=0.8)
    for x in (0.1, 0.4): add(b, pop(0.3), x)
    for i in range(3):
        t0 = 1.5 + i * 2.5
        add(b, whoosh(0.3, 0.3), t0 - 0.1); add(b, pop(0.35), t0); add(b, pop(0.3), t0 + 0.2); add(b, pop(0.3), t0 + 0.9)
    add(b, chime(0.8), 9.5)
    for i in range(4): add(b, pop(0.25), 9.7 + i * 0.08)
    add(b, whoosh(0.4, 0.3), 11.1); add(b, pop(0.35), 11.2); add(b, pop(0.3), 11.5); add(b, chime(0.4), 11.7)
    return b
if __name__ == "__main__": main("b3_r13_collage", DUR, frame, audio)
