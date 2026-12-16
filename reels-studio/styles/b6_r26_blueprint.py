"""Batch 06 / reel26 (blueprint floor plan): مخطط محلك وقت الذروة"""
from common import *
from b5_common import endcard
DUR = 13.0
BP = (8, 52, 64); GRID = (30, 84, 96); LN = (200, 235, 240); RED = (255, 90, 80)
TABLES = [(260, 900), (540, 900), (820, 900), (260, 1180), (540, 1180), (820, 1180)]
COUNTER = (180, 560, 900, 610); DOOR = (480, 1500, 600)
T1 = text_sprite("مخطط محلك وقت الذروة", 70, LN); T0 = text_sprite("يا صاحب المحل،", 48, LIME)
A1 = text_sprite("بدون رنّة", 60, RED); A2 = text_sprite("مع رنّة", 60, LIME)
Z = text_sprite("منطقة الزحمة", 40, RED); LEAVE = text_sprite("زبون جديد شاف الزحمة وراح", 40, RED)
FREE = text_sprite("الكاونتر فاضي", 44, LIME); ENTER = text_sprite("والزبون الجديد بيدخل", 40, LIME)
rng = np.random.default_rng(3)
CROWD = [(260 + (k % 6) * 110 + rng.uniform(-20, 20), 680 + (k // 6) * 80 + rng.uniform(-15, 15)) for k in range(12)]
def dot(d, x, y, col, r=22): d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=LN, width=3)
def dashed(d, p0, p1, col, n=14):
    for k in range(n):
        if k % 2 == 0: a, b = k / n, (k + 1) / n; d.line([(lerp(p0[0], p1[0], a), lerp(p0[1], p1[1], a)), (lerp(p0[0], p1[0], b), lerp(p0[1], p1[1], b))], fill=col, width=5)
def plan(im, d):
    for g in range(0, W, 45): d.line([(g, 0), (g, H)], fill=GRID, width=1)
    for g in range(0, H, 45): d.line([(0, g), (W, g)], fill=GRID, width=1)
    d.rectangle([110, 470, W - 110, 1500], outline=LN, width=8)
    d.rectangle([DOOR[0], 1490, DOOR[2], 1512], fill=BP); d.arc([DOOR[0], 1380, DOOR[0] + 240, 1620], 270, 360, fill=LN, width=3)
    d.rectangle(COUNTER, outline=LN, width=5); place(im, text_sprite("الكاونتر", 34, LN), W / 2, 585)
    for x, y in TABLES: d.ellipse([x - 55, y - 55, x + 55, y + 55], outline=LN, width=4)
    d.line([(110, 1560), (W - 110, 1560)], fill=LN, width=2); place(im, text_sprite("٨ م", 30, LN), W / 2, 1590)
def frame(t):
    if t >= 10.6:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - 10.6); return grain(im, 5, t)
    im = Image.new("RGBA", (W, H), BP + (255,)); d = ImageDraw.Draw(im); plan(im, d)
    place(im, T0, W / 2, 230, alpha=eo(prog(t, 0, 0.3))); place(im, T1, W / 2, 330, alpha=eo(prog(t, 0.1, 0.4)))
    if t < 5.6:
        place(im, A1, W / 2, 1790)
        n = int(clamp(prog(t, 0.6, 3.0)) * 12)
        for k in range(12):
            x, y = CROWD[k]; p = eo(prog(t, 0.6 + k * 0.2, 1.4 + k * 0.2))
            if p > 0: dot(d, lerp(540, x, p), lerp(1480, y, p), RED)
        if t > 3.0:
            q = eo(prog(t, 3.0, 3.4)); d.rectangle([200, 630, 880, 880], outline=RED, width=4)
            for k in range(0, 680, 40): d.line([(200 + k, 880), (200 + k + 40, 840)], fill=(120, 60, 60), width=2)
            d.rounded_rectangle([W / 2 - Z.width / 2 - 20, 770 - 32, W / 2 + Z.width / 2 + 20, 770 + 32], 24, fill=BP); place(im, Z, W / 2, 770, alpha=q)
        if t > 3.6:
            p = prog(t, 3.6, 5.0); x = 540; y = 1480 - 260 * math.sin(math.pi * p)
            dashed(d, (540, 1480), (540, 1220), RED); dot(d, x + 30 * math.sin(p * 6), y if p < 0.5 else 1220 + (p - 0.5) * 2 * 400, (255, 160, 150))
            place(im, LEAVE, W / 2, 1660, alpha=eo(prog(t, 4.0, 4.3)))
    else:
        place(im, A2, W / 2, 1790)
        for k in range(12):
            tx, ty = TABLES[k % 6]; ang = (k // 6) * math.pi; sx, sy = CROWD[k]
            p = eo(prog(t, 5.7 + (k % 6) * 0.1, 6.5 + (k % 6) * 0.1)); x = lerp(sx, tx + 70 * math.cos(ang), p); y = lerp(sy, ty, p)
            dot(d, x, y, LIME)
        for i, (tx, ty) in enumerate(TABLES):
            r = ((t * 1.2 + i * 0.4) % 1.6)
            if t > 7.0 and r < 0.8: rr = 60 + r * 120; d.ellipse([tx - rr, ty - rr, tx + rr, ty + rr], outline=LIME, width=4)
        if t > 7.2:
            place(im, FREE, W / 2, 740, alpha=eo(prog(t, 7.2, 7.5)))
            p = eo(prog(t, 7.8, 9.0)); dot(d, 540, lerp(1480, 660, p), (230, 255, 150)); place(im, ENTER, W / 2, 1660, alpha=eo(prog(t, 7.8, 8.1)))
    return grain(im, 5, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 5.6, 100, chords=((57, 60, 63), (53, 56, 60), (55, 58, 62), (52, 55, 58)), drums=True, amp=0.55)
    for k in range(12): add(b, tick(0.12, 1800), 0.6 + k * 0.2)
    add(b, sine(220, 0.4, 0.25, 0.3), 3.0); add(b, whoosh(0.4, 0.3), 5.5)
    music(b, 5.6, 10.6, 116, drums=True, amp=0.6)
    for k in range(6): add(b, chime(0.25), 7.0 + k * 0.4)
    music(b, 10.6, DUR, 116, amp=0.7)
    return b
if __name__ == "__main__": main("b6_r26_blueprint", DUR, frame, audio)
