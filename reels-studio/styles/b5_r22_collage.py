"""Batch 05 / reel22 (collage): ٣ أشياء بتخلّي زبونك ما يرجع"""
from common import *
from style5_collage import strip, kase_sprite, burst_sprite, phone_sprite, hop, boil, BG, STARS, TEAL_SHEET, STEP
from b5_common import endcard
DUR = 14.0
CREAM = (252, 250, 244)
TYPES = [("١. يستنى وما يعرف لإيمتى", "واقف، وكل شوي بيسأل: خلص؟", "bored"),
         ("٢. يغلطوا باسمه أو بطلبه", "«محمود؟» لا، أنا أحمد…", "angry"),
         ("٣. زحمة وصريخ عالكاونتر", "ما في مكان توقف فيه", "shock")]
KS = {m: kase_sprite(m) for m in ("bored", "angry", "shock", "love", "sad")}
H1 = strip("يا صاحب الكافيه", 56, TEAL, LIME, 11)
H2 = strip("٣ أشياء بتخلّي زبونك ما يرجع", 66, LIGHT, CHARCOAL, 12)
TS = [strip(a, 60, LIGHT, CHARCOAL, 20 + i) for i, (a, b, m) in enumerate(TYPES)]
SS = [strip(b, 46, CHARCOAL, CREAM, 30 + i) for i, (a, b, m) in enumerate(TYPES)]
FIX = strip("رنّة بتحل الثلاثة", 72, TEAL, LIME, 40)
FIXS = strip("الزبون بيقعد، وتلفونه بناديه لما يجهز", 44, CHARCOAL, CREAM, 41)
PHONE = phone_sprite(); BURST = burst_sprite("رنّ!")
def frame(t_real):
    t = math.floor(t_real * STEP) / STEP; fi = int(t * STEP); im = BG.copy()
    def put(sp, x, y, sc=1.0, rot=0.0, key=0):
        if sc <= 0.02: return
        br, bx, by = boil(fi * 31 + key); place(im, sp, x + bx, y + by, sc, rot=rot + br)
    if t < 2.0:
        put(TEAL_SHEET, W / 2, lerp(H + 500, 1560, eo(prog(t, 0, 0.5))), key=1)
        put(H1, W / 2, 420, hop(t, 0.1), rot=-3, key=2); put(H2, W / 2, 580, hop(t, 0.4), rot=2, key=3)
        put(KS["sad"], W / 2, 1180, hop(t, 0.7), rot=3, key=4)
        return grain(im, 9, t)
    if t < 9.5:
        i = min(2, int((t - 2.0) / 2.5)); u = t - 2.0 - i * 2.5
        put(TEAL_SHEET, W / 2, 1600, key=1); put(H2, W / 2, 200, 0.7, rot=-2, key=3)
        put(TS[i], W / 2, 430, hop(u, 0.0, 0.3), rot=(-3, 2, -2)[i], key=10 + i)
        put(KS[TYPES[i][2]], W / 2, 1060, hop(u, 0.2), rot=(-4, 3, -2)[i], key=20 + i)
        put(SS[i], W / 2 + 30, 1640, hop(u, 0.8, 0.3), rot=(2, -3, 3)[i], key=30 + i)
        return grain(im, 9, t)
    if t < 11.6:
        u = t - 9.5
        put(TEAL_SHEET, W / 2, 1600, key=1)
        put(FIX, W / 2, 400, hop(u, 0.0), rot=-2, key=50)
        put(KS["love"], 330, 1100, hop(u, 0.2), rot=-4, key=51)
        put(PHONE, 800, 1120, hop(u, 0.4), rot=7, key=52); put(BURST, 790, 780, hop(u, 0.5), rot=-10, key=53)
        for k, (sx, sy) in enumerate([(150, 700), (960, 1480), (120, 1500)]):
            put(STARS[k % 3], sx, sy, hop(u, 0.6 + k * 0.08, 0.25), rot=k * 25, key=60 + k)
        put(FIXS, W / 2, 1640, hop(u, 0.8), rot=2, key=54)
        return grain(im, 9, t)
    out = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(out, t - 11.6); return grain(out, 6, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 9.5, 104, chords=((57, 60, 64), (52, 55, 59), (53, 57, 60), (55, 59, 62)), drums=True, amp=0.6, mel=[0, 3, 7, 3, 0, 3, 7, 10])
    music(b, 9.5, DUR, 118, chords=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)), drums=True, amp=0.8)
    for x in (0.1, 0.4, 0.7): add(b, pop(0.3), x)
    for i in range(3):
        t0 = 2.0 + i * 2.5; add(b, whoosh(0.3, 0.3), t0 - 0.1); add(b, pop(0.35), t0); add(b, pop(0.3), t0 + 0.2); add(b, pop(0.3), t0 + 0.8)
    add(b, chime(0.8), 9.9); add(b, chime(0.5), 11.7)
    return b
if __name__ == "__main__": main("b5_r22_collage", DUR, frame, audio)
