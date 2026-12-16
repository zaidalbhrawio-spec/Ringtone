"""Batch 08 / reel31 (polaroid photos on a table, owners): صور من وردية الباريستا"""
from b8_common import *
DUR = 10.5
TABLE = (122, 86, 58)
def photo(kind):
    im = Image.new("RGBA", (440, 520), (250, 250, 246, 255)); d = ImageDraw.Draw(im)
    d.rectangle([24, 24, 416, 400], fill=(40, 70, 72))
    if kind == 0:   # queue
        for k in range(6): x = 70 + k * 60; d.ellipse([x - 22, 200, x + 22, 244], fill=(220, 210, 190)); d.rounded_rectangle([x - 28, 244, x + 28, 360], 14, fill=(200, 190, 170))
    elif kind == 1:  # barista shouting
        d.ellipse([170, 150, 270, 250], fill=(220, 210, 190)); d.ellipse([205, 210, 235, 235], fill=(40, 40, 40)); d.rounded_rectangle([150, 250, 290, 400], 30, fill=LIME)
        for r in (60, 100, 140): d.arc([220 - r, 200 - r, 220 + r, 200 + r], -40, 40, fill=WHITE, width=6)
    elif kind == 2:  # cup without owner
        d.rectangle([24, 330, 416, 400], fill=(90, 60, 40)); d.polygon([(185, 200), (255, 200), (245, 330), (195, 330)], fill=WHITE); d.rectangle([180, 185, 260, 205], fill=CHARCOAL)
        place(im, text_sprite("؟", 90, LIME), 330, 200)
    else:  # calm: seated people with phones, one lit
        for k in range(3):
            x = 90 + k * 130; d.ellipse([x - 26, 180, x + 26, 232], fill=(220, 210, 190)); d.rounded_rectangle([x - 34, 232, x + 34, 340], 16, fill=(200, 190, 170))
            d.rectangle([x - 12, 270, x + 12, 310], fill=LIME if k == 1 else CHARCOAL)
        d.rectangle([24, 340, 416, 400], fill=(90, 60, 40))
    return im
PH = [photo(k) for k in range(4)]
LAB = ["8:00", "8:15", "8:30", "مع رنّة"]
def drop(im, k, t0, t, x, y, rot):
    p = prog(t, t0, t0 + 0.35)
    if p <= 0: return
    ph = PH[k].copy(); place(ph, text_sprite(LAB[k], 60, CHARCOAL if k < 3 else TEAL), 220, 460)
    ph = sticker(ph, border=0, shadow=(12, 16), shadow_alpha=110)
    place(im, ph, x, y - (1 - eo(p)) * 140, lerp(1.25, 1.0, eo(p)), rot=rot)
def frame(t):
    if t >= 8.9: return endcard(t, t - 8.9)
    im = Image.new("RGBA", (W, H), TABLE + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 70): d.line([(0, y), (W, y + 20)], fill=(112, 78, 52), width=6)
    if t < 6.2:
        drop(im, 0, 0.1, t, 330, 830, -8); drop(im, 1, 1.9, t, 720, 1020, 6); drop(im, 2, 3.7, t, 400, 1330, -4)
    else:
        q = eo(prog(t, 6.2, 6.6))
        for k, (x, y, r) in enumerate([(330, 830, -8), (720, 1020, 6), (400, 1330, -4)]):
            place(im, sticker(PH[k], border=0, shadow=(12, 16)), x - q * 900 * (1 if k % 2 else -1), y, 1.0, rot=r)
        drop(im, 3, 6.4, t, W / 2, 1060, 3)
    say(im, t, 0.1, 1.8, "8:00 طابور", y=330, size=86)
    say(im, t, 1.9, 3.6, "8:15 صوته راح", y=330, size=86)
    say(im, t, 3.7, 6.1, "8:30 كاسة بلا صاحب", y=330, size=86)
    say(im, t, 6.3, 8.8, "مع رنّة: ولا صوت", y=330, size=90)
    return grain(im, 8, t)
def audio():
    b = buf(DUR + 0.5); music(b, 0, 6.2, 92, chords=((57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 55, 59)), amp=0.45)
    for x in (0.1, 1.9, 3.7):
        n = int(0.15 * SR); add(b, 0.3 * np.random.default_rng(int(x * 10)).standard_normal(n) * env(n, 0.001, 0.03), x)  # shutter
        add(b, pop(0.3), x + 0.35)
    add(b, whoosh(0.4, 0.35), 6.1); add(b, chime(0.7), 6.5)
    music(b, 6.2, 8.9, 104, amp=0.5); music(b, 8.9, DUR, 104, drums=False, amp=0.4); add(b, chime(0.4), 8.95)
    return b
if __name__ == "__main__": main("b8_r31_polaroid", DUR, frame, audio)
