# Batch 02 / reel9: مستوى الصبر
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kase import *
DUR = 15.0
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
STEPS = [(0.0, 1, 100, "happy", "عادي، لسا بادئ"), (2.4, 5, 70, "bored", "بلشت أطلّع عالساعة"), (4.8, 10, 40, "sad", "صرت أعرف اسم الباريستا وأولاده"), (7.2, 15, 8, "angry", "بفكّر أفتح كافيه لحالي")]
def frame(t):
    if t >= 12.4:
        c = C(TEAL); tt = t - 12.4
        big(c, 640, "ابعته لصاحبك", tt, 0.1, 100, LIGHT)
        big(c, 780, "اللي صبره ١٪", tt, 0.4, 100, LIME)
        kase(c, W / 2, 1500, 0.7, "love", t, steam=0.6)
        c.img("vertical_light", W / 2, 1760, 160 * eo(prog(tt, 0.8, 1.2)) + 1)
        return c
    c = C(TEAL); series_tag(c, "الكاسة")
    c.text(W / 2, 300, "مستوى الصبر", 80, LIGHT, 900)
    if t < 9.6:
        i = max(k for k, s in enumerate(STEPS) if s[0] <= t)
        t0, m, lvl, mood, cap = STEPS[i]
        prev = STEPS[i - 1][2] if i else 100
        v = lerp(prev, lvl, eio(prog(t, t0, t0 + 0.6)))
        col = mix((220, 60, 60), LIME, v / 100)
        c.rect(140, 380, 800, 90, CHARCOAL, r=45)
        c.rect(150, 390, max(60, 780 * v / 100), 70, col, r=35)
        c.text(W / 2, 425, f"{int(v)}٪".translate(AR), 50, CHARCOAL if v > 55 else LIGHT, 900)
        c.pill_text(W / 2, 600, f"دقيقة {m}".translate(AR), 60, TEAL, LIGHT)
        big(c, 740, cap, t, t0 + 0.2, 64, LIME)
        kase(c, W / 2 + (math.sin(t * 50) * 8 if mood == "angry" else 0), 1600, 1.1, mood, t, steam=v / 100, sweat=1 if mood in ("sad", "angry") else 0)
        return c
    tt = t - 9.6
    v = lerp(8, 100, eo(prog(tt, 0.5, 1.2)))
    c.rect(140, 380, 800, 90, CHARCOAL, r=45); c.rect(150, 390, 780 * v / 100, 70, LIME, r=35)
    c.text(W / 2, 425, f"{int(v)}٪".translate(AR), 50, CHARCOAL, 900)
    notif(c, W / 2, 640, 1.0, a=eo(prog(tt, 0.2, 0.5)))
    big(c, 820, "رنّ موبايلك. رجع الصبر.", tt, 0.6, 64, LIME)
    rings(c, W / 2, 1300, t, LIME, 3, 300, 6)
    kase(c, W / 2, 1600, 1.1, "love", t, steam=1, blush=1)
    return c
def audio():
    b = buf(DUR)
    music(b, 0, 9.6, 96, chords=((57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)), amp=0.8)
    for s in STEPS: add(b, tick(0.4), s[0]); add(b, pop(0.3), s[0] + 0.2)
    add(b, chime(0.7), 9.8)
    music(b, 9.6, DUR, 92, drums=False, amp=0.9)
    return b
if __name__ == "__main__":
    write_wav("/tmp/r9.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]: frame(float(ts)).frame().save(f"/tmp/r9_{ts}.png")
    else: render(os.path.dirname(os.path.abspath(__file__)) + "/out/reel9.mp4", DUR, frame, "/tmp/r9.wav")
