"""Batch 08 / reel28 (newspaper front page, owners): عاجل: كافيه بعمّان بطّل يصرّخ أسماء"""
from b8_common import *
DUR = 9.5
NEWS = (244, 240, 228); INK = (25, 25, 25)
def paper():
    im = Image.new("RGBA", (900, 1200), NEWS + (255,)); d = ImageDraw.Draw(im)
    place(im, text_sprite("جريدة الكاونتر", 92, INK, w=900), 450, 90)
    d.line([(40, 160), (860, 160)], fill=INK, width=6); d.line([(40, 172), (860, 172)], fill=INK, width=2)
    place(im, text_sprite("الأربعاء 16 كانون الأول 2026  |  عمّان", 30, (90, 90, 90), w=500), 450, 200)
    d.rectangle([40, 240, 860, 300], fill=(200, 30, 30)); place(im, text_sprite("عاجل", 46, WHITE), 450, 270)
    place(im, text_sprite("كافيه بعمّان", 104, INK), 450, 390); place(im, text_sprite("بطّل يصرّخ أسماء!", 104, INK), 450, 510)
    # photo: calm cafe
    d.rectangle([60, 600, 840, 980], fill=(60, 60, 60))
    for k in range(4):
        x = 160 + k * 190; d.ellipse([x - 30, 760, x + 30, 820], fill=(200, 200, 200)); d.rounded_rectangle([x - 50, 820, x + 50, 920], 20, fill=(200, 200, 200))
    d.rectangle([60, 930, 840, 980], fill=(40, 40, 40))
    for i in range(6): d.line([(60 + (i % 2) * 420, 1010 + (i // 2) * 50), (440 + (i % 2) * 400, 1010 + (i // 2) * 50)], fill=(170, 170, 170), width=12)
    return im
PAPER = paper()
STAMP = None
def stamp():
    s = text_sprite("السر: رنّة", 90, TEAL, pad=10)
    im = Image.new("RGBA", (s.width + 70, s.height + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 5, im.width - 5, im.height - 5], 18, outline=TEAL, width=9); im.paste(s, (35, 25), s)
    return im.rotate(-12, expand=True, resample=Image.BICUBIC)
STAMP = stamp()
CAP = [(4.2, 6.2, "والزباين صاروا يرجعوا"), (6.3, 7.8, "بدون صوت. بدون طابور.")]
def frame(t):
    if t >= 7.9: return endcard(t, t - 7.9)
    im = Image.new("RGBA", (W, H), (30, 30, 30, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 40): d.line([(0, y), (W, y + 60)], fill=(36, 36, 36), width=14)  # table texture
    p = eo(prog(t, 0.0, 0.8))
    rot = lerp(720, -4, p); sc = lerp(0.05, 0.85, p)
    place(im, PAPER, W / 2, 1060, sc, rot=rot)
    if t > 2.4: place(im, STAMP, W / 2 + 120, 1450, lerp(2.2, 1.0, clamp(back(prog(t, 2.4, 2.65)))), alpha=clamp(prog(t, 2.4, 2.5) * 10))
    for t0, t1, s in CAP: say(im, t, t0, t1, s, y=290, size=80)
    if 0.8 < t < 2.4: place(im, text_sprite("خبر اليوم", 60, LIME), W / 2, 290, alpha=clamp((t - 0.8) / 0.3))
    return grain(im, 8, t)
def audio():
    b = buf(DUR + 0.5)
    add(b, whoosh(0.8, 0.4), 0.0)
    for k in range(4): add(b, sine(note([64, 67, 71, 76][k]), 0.25, 0.18, 0.2), 0.9 + k * 0.12)  # news sting
    add(b, kick(0.9), 2.42); add(b, clap(0.3), 2.42)
    music(b, 3.0, 7.9, 112, amp=0.5); add(b, chime(0.5), 7.95); music(b, 7.9, DUR, 112, drums=False, amp=0.4)
    return b
if __name__ == "__main__": main("b8_r28_news", DUR, frame, audio)
