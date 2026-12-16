"""Batch 08 / reel29 (bar-chart race, owners): وين بيروح وقت الباريستا بساعة الزحمة؟"""
from b8_common import *
DUR = 10.0
BARS = [("تحضير الطلبات", (30, 55), LIME), ("مناداة أسماء", (15, 0), (240, 110, 90)), ("الرد على «جاهز؟»", (15, 5), (240, 180, 90))]
def frame(t):
    if t >= 8.4: return endcard(t, t - 8.4)
    im = Image.new("RGBA", (W, H), (12, 34, 36, 255)); d = ImageDraw.Draw(im)
    for x in range(140, W - 80, 160): d.line([(x, 760), (x, 1560)], fill=(24, 54, 56), width=2)
    place(im, text_sprite("ساعة زحمة = 60 دقيقة", 54, (150, 190, 180)), W / 2, 640)
    phase = 0 if t < 4.6 else 1
    k = eio(prog(t, 0.6, 2.4)) if phase == 0 else eio(prog(t, 4.8, 6.4))
    for i, (lab, (a, b), col) in enumerate(BARS):
        v = (a * k) if phase == 0 else lerp(a, b, k)
        y = 860 + i * 240
        wbar = (W - 260) * v / 60
        d.rounded_rectangle([W - 120 - wbar, y, W - 120, y + 120], 24, fill=col)
        place(im, text_sprite(lab, 52, WHITE), W - 130 - text_sprite(lab, 52, WHITE).width / 2, y - 40)
        place(im, text_sprite(f"{int(round(v))} د", 56, WHITE if wbar < 260 else CHARCOAL), W - 120 - wbar + 80 if wbar >= 160 else W - 120 - wbar - 90, y + 62)
    head = "بدون رنّة" if phase == 0 else "مع رنّة"
    hc = (240, 110, 90) if phase == 0 else LIME
    place(im, text_sprite(head, 96, hc), W / 2, 500, lerp(0.7, 1, clamp(back(prog(t, 0 if phase == 0 else 4.6, (0 if phase == 0 else 4.6) + 0.3)))))
    say(im, t, 0.0, 2.6, "وين بيروح وقت موظفك؟", y=300, size=78)
    say(im, t, 2.7, 4.5, "نص الساعة… صريخ وأسئلة", y=300, size=78)
    say(im, t, 6.5, 8.3, "كل الوقت للقهوة", y=300, size=86)
    place(im, text_sprite("مثال تقريبي", 34, (110, 140, 135), w=500), W / 2, 1640)
    if 4.4 < t < 4.8: im = glitch(im.convert("RGB"), 1 - abs(t - 4.6) / 0.2, int(t * 40)).convert("RGBA")
    return grain(im, 6, t)
def audio():
    b = buf(DUR + 0.5); music(b, 0, 4.6, 100, chords=((45, 48, 52), (44, 48, 51)), amp=0.5)
    for k in range(10): add(b, tick(0.08, 2000 + k * 120), 0.6 + k * 0.18)
    add(b, whoosh(0.4, 0.35), 4.4); add(b, chime(0.6), 4.7)
    music(b, 4.6, 8.4, 112, amp=0.55); music(b, 8.4, DUR, 112, drums=False, amp=0.4); add(b, chime(0.4), 8.45)
    return b
if __name__ == "__main__": main("b8_r29_chart", DUR, frame, audio)
