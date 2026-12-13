"""Batch 04 / reel17 (8-bit pixel game): رنّة ولا صريخ؟ ح٢ — لعبة الكاونتر"""
from common import *
DUR = 13.5
PX = 6                       # one game pixel = 6 screen pixels
GW, GH = W // PX, H // PX    # 180 x 320
SKY = (20, 40, 44); FLOOR1 = (36, 72, 72); FLOOR2 = (30, 62, 62); WOOD = (150, 105, 60); WOOD_D = (110, 75, 40)
SKN = (230, 180, 140); SHIRT = TEAL_G; PANTS = (40, 44, 60); RED8 = (230, 60, 60)
_c = {}
def sp(s, size, col, w=900):
    k = (s, size, col, w)
    if k not in _c: _c[k] = text_sprite(s, size, col, w=w, pad=6)
    return _c[k]
def outlined(s, size, col):
    k = ("o", s, size, col)
    if k not in _c: _c[k] = text_sprite(s, size, col, w=900, stroke=5, stroke_color=CHARCOAL, pad=10)
    return _c[k]
ICON8 = brand("icon", 200).resize((14, 14), Image.BOX).resize((14, 14))

def hero(d, x, y, frame=0, sit=False, z=2):
    """x,y = feet, in game pixels; z = scale."""
    def R(a, b, c_, e, col): d.rectangle([x + a * z, y + b * z, x + c_ * z + z - 1, y + e * z + z - 1], fill=col)
    if sit:
        R(-4, -6, 6, -4, PANTS); R(4, -4, 6, 0, PANTS)
        R(-4, -14, 3, -7, SHIRT)
        R(-4, -21, 3, -15, SKN); R(-4, -23, 3, -21, CHARCOAL)
        R(-2, -18, -2, -18, CHARCOAL); R(1, -18, 1, -18, CHARCOAL)
        return
    leg = 1 if frame % 2 else 0
    R(-3, -8, -1, -1 - leg, PANTS); R(1, -8, 3, -1 - (1 - leg), PANTS)
    R(-4, -16, 4, -9, SHIRT)
    R(-3, -23, 3, -17, SKN); R(-3, -25, 3, -23, CHARCOAL)
    R(-2, -20, -2, -20, CHARCOAL); R(1, -20, 1, -20, CHARCOAL)

def world(d, t, shake=0):
    d.rectangle([0, 0, GW, GH], fill=SKY)
    for i in range(0, GW, 12):  # wall bricks
        for j in range(40, 150, 8): d.rectangle([i + (j // 8 % 2) * 6, j, i + (j // 8 % 2) * 6 + 10, j + 6], fill=(26, 52, 56))
    for i in range(0, GW, 10):
        for j in range(190, GH, 10): d.rectangle([i, j, i + 9, j + 9], fill=FLOOR1 if (i // 10 + j // 10) % 2 else FLOOR2)
    # counter + barista
    d.rectangle([20, 150, 160, 190], fill=WOOD); d.rectangle([20, 150, 160, 154], fill=WOOD_D)
    hero(d, 90, 152, z=1)
    d.rectangle([40, 140, 52, 150], fill=LIGHT)  # cups
    d.rectangle([60, 142, 70, 150], fill=LIME)

def hud(im, d, hp, t, label="صبر"):
    d.rectangle([6, 6, GW - 6, 26], fill=(10, 20, 22))
    for k in range(5):
        x = GW - 20 - k * 14
        col = RED8 if k < hp else (70, 70, 70)
        d.rectangle([x, 11, x + 9, 20], fill=col); d.rectangle([x + 2, 9, x + 7, 11], fill=col)

def to_screen(g):
    return g.resize((W, H), Image.NEAREST)

def frame(t):
    if t < 1.6:
        g = Image.new("RGB", (GW, GH), (8, 14, 16)); d = ImageDraw.Draw(g)
        for k in range(40):
            sx = (k * 37) % GW; sy = (k * 61 + int(t * 40)) % GH; d.point((sx, sy), fill=LIGHT)
        im = to_screen(g)
        place(im, sp("رنّة ولا صريخ؟  |  ح٢", 46, TEAL), W / 2, 200)
        bg = Image.new("RGBA", (560, 90), LIME + (255,)); place(im, bg, W / 2, 200); place(im, sp("رنّة ولا صريخ؟  |  ح٢", 46, TEAL), W / 2, 200)
        place(im, outlined("LEVEL 1", 150, LIME), W / 2, 820, back(prog(t, 0.1, 0.4)))
        place(im, outlined("الكاونتر", 120, LIGHT), W / 2, 1010, back(prog(t, 0.4, 0.7)))
        if int(t * 3) % 2 == 0: place(im, sp("اضغط ابدأ", 50, LIGHT, 800), W / 2, 1400)
        return im
    if t < 6.6:
        u = t - 1.6
        g = Image.new("RGB", (GW, GH), SKY); d = ImageDraw.Draw(g)
        world(d, t)
        hits = [1.0, 2.0, 2.9, 3.7, 4.4]
        hp = 5 - sum(1 for h in hits if u > h)
        px = 90 + int(math.sin(u * 2) * 20)
        hero(d, px, 260, int(u * 6))
        hud(None, d, hp, t)
        sh = 0
        for h in hits:
            if 0 < u - h < 0.2: sh = 4
        im = to_screen(g)
        if sh: im = im.transform(im.size, Image.AFFINE, (1, 0, sh * (1 if int(t * 50) % 2 else -1), 0, 1, 0))
        names = ["أحمد؟", "محمد؟", "حمّودة؟", "مهنّد؟", "زييييد؟"]
        for k, h in enumerate(hits):
            p = prog(u, h - 0.8, h)
            if 0 < p < 1:
                bx = lerp(W / 2, px * PX, p); by = lerp(960, 260 * PX - 200, p)
                place(im, outlined(names[k], 70, LIGHT), bx, by, lerp(0.6, 1.2, p))
            if 0 < u - h < 0.4: place(im, outlined("-١", 80, RED8), px * PX + 120, 260 * PX - 260 - (u - h) * 200)
        place(im, sp("صبر", 40, LIGHT, 800), W - 540, 98)
        place(im, sp(f"الوقت {int(u * 3) + 4}:00", 40, LIME, 800), 200, 98)
        return im
    if t < 7.9:
        u = t - 6.6
        g = Image.new("RGB", (GW, GH), (40, 6, 6)); im = to_screen(g)
        place(im, outlined("خسرت!", 200, RED8), W / 2, 820, back(prog(u, 0, 0.3)))
        place(im, sp("نادوا ٥ أسامي… ولا واحد إلك", 56, LIGHT, 800), W / 2, 1040, alpha=clamp((u - 0.3) / 0.3))
        return im
    if t < 9.3:
        u = t - 7.9
        g = Image.new("RGB", (GW, GH), (8, 14, 16)); d = ImageDraw.Draw(g)
        im = to_screen(g)
        place(im, outlined("تكمّل؟", 130, LIGHT), W / 2, 500, alpha=1 if int(t * 4) % 2 else 0.4)
        ic = ICON8.resize((14 * 22, 14 * 22), Image.NEAREST)
        place(im, ic, W / 2, 1000 + math.sin(t * 6) * 20, lerp(0.2, 1, eo(u / 0.4)), rot=math.sin(t * 5) * 8)
        place(im, outlined("استخدم: رنّة", 100, LIME), W / 2, 1420, back(prog(u, 0.3, 0.6)))
        return im
    if t < 12.0:
        u = t - 9.3
        g = Image.new("RGB", (GW, GH), SKY); d = ImageDraw.Draw(g)
        world(d, t)
        d.rectangle([108, 226, 164, 232], fill=WOOD); d.rectangle([132, 232, 136, 268], fill=WOOD_D)  # table
        d.rectangle([78, 250, 102, 255], fill=WOOD_D); d.rectangle([80, 255, 83, 270], fill=WOOD_D)
        hero(d, 90, 252, sit=True)
        ring = u > 0.8
        d.rectangle([116, 216, 124, 226], fill=LIME if (ring and int(t * 8) % 2) else CHARCOAL)
        hud(None, d, 5, t)
        im = to_screen(g)
        if ring:
            c = rgba_canvas(W, 260); notif(c, W / 2, 130, 1.1)
            place(im, c.im.resize((W, 260), Image.LANCZOS), W / 2, lerp(-150, 430, eo(prog(u, 0.8, 1.1))))
        if u > 1.4:
            place(im, outlined("فزت!", 190, LIME), W / 2, 820, back(prog(u, 1.4, 1.7)))
            place(im, outlined("+١٠٠ أعصاب", 90, LIGHT), W / 2, 1010, back(prog(u, 1.7, 2.0)))
        place(im, sp("صبر", 40, LIGHT, 800), W - 540, 98)
        return im
    u = t - 12.0
    g = Image.new("RGB", (GW, GH), TEAL); im = to_screen(g)
    logo = brand("vertical_light", 320); logo = logo.resize((320, int(320 * logo.height / logo.width)), Image.LANCZOS)
    place(im, logo, W / 2, 700, lerp(0.8, 1, eo(u / 0.4)))
    place(im, outlined("تابع للحلقة الجاية", 80, LIME), W / 2, 1180, back(prog(u, 0.2, 0.5)))
    return im

def sq(f, dur, amp=0.08, d=0.12):
    n = int(dur * SR); tt = np.arange(n) / SR
    return amp * np.sign(np.sin(2 * np.pi * f * tt)) * env(n, 0.002, d)
def audio():
    b = buf(DUR + 0.5)
    step = 0.125
    mel1 = [69, 72, 76, 72, 69, 72, 76, 79]; mel2 = [57, 60, 64, 60, 62, 65, 69, 65]; mel3 = [72, 76, 79, 84, 79, 76, 79, 84]
    t = 0.0
    while t < DUR - 0.2:
        k = int(t / step)
        if t < 1.6: m = mel1[k % 8] + 12
        elif t < 6.6: m = mel1[k % 8]
        elif t < 7.9: m = None
        elif t < 9.3: m = mel2[k % 8] + 12
        else: m = mel3[k % 8]
        if m: add(b, sq(note(m), step * 0.9, 0.05), t)
        if k % 4 == 0 and not (6.6 <= t < 7.9): add(b, sq(note((45 if t < 9.3 else 48)), step * 2, 0.06, 0.2), t)
        if k % 2 == 1: add(b, hat(0.04), t)
        t += step
    for h in [1.0, 2.0, 2.9, 3.7, 4.4]:
        n = int(0.25 * SR); tt = np.arange(n) / SR
        add(b, 0.12 * np.sign(np.sin(2 * np.pi * np.cumsum(600 - 1800 * tt) / SR)) * env(n, 0.001, 0.12), 1.6 + h)
    for i, m in enumerate([67, 63, 60, 55, 48]): add(b, sq(note(m), 0.22, 0.09, 0.2), 6.6 + i * 0.22)
    for i, m in enumerate([60, 64, 67, 72, 76, 84]): add(b, sq(note(m), 0.08, 0.07, 0.06), 8.3 + i * 0.06)
    add(b, chime(0.7), 10.1)
    for i, m in enumerate([72, 76, 79, 84]): add(b, sq(note(m), 0.15, 0.08, 0.15), 10.7 + i * 0.12)
    add(b, chime(0.4), 12.05)
    return b
if __name__ == "__main__": main("b4_r17_pixel", DUR, frame, audio)
