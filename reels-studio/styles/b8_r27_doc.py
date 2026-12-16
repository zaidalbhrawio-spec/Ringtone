"""Batch 08 / reel27 (cinematic documentary, owners): الزبون اللي كان يجي كل يوم"""
from b8_common import *
from b7_doc_vo import BASE, VIG, SIL, person
DUR = 10.5
SEG = [0, 2.6, 5.2, 7.6, 8.6]
CAP = [(0.15, 2.5, "كل يوم الساعة 8… نفس الزبون"), (2.7, 5.1, "يوم وقف 12 دقيقة عالكاونتر"),
       (5.3, 7.5, "وتاني يوم… ما إجا"), (7.7, 8.6, "إلا إذا…")]
def scene(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1250, W, 1330], fill=SIL)  # counter
    if t < 2.6:
        days = ["الأحد", "الإثنين", "الثلاثاء", "الأربعاء"]
        k = min(3, int(t / 0.6)); place(im, text_sprite(days[k], 64, (150, 190, 180)), W / 2, 420)
        person(d, 600 + math.sin(t) * 10, 1480, 1.35)
    elif t < 5.2:
        u = t - 2.6
        for j in range(5): person(d, 160 + j * 190, 1490 + (j % 2) * 50, 1.2)
        # big clock
        cx, cy, r = W / 2, 470, 150
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(150, 190, 180), width=10)
        a = -math.pi / 2 + u / 2.6 * 2 * math.pi * 0.2 * 6
        d.line([(cx, cy), (cx + math.cos(a) * 120, cy + math.sin(a) * 120)], fill=LIME, width=10)
        place(im, text_sprite(f"{min(12, int(u / 2.4 * 12))} دقيقة", 56, LIME), cx, cy + 220)
    elif t < 7.6:
        d.rectangle([440, 1140, 560, 1250], fill=(20, 40, 40))  # empty spot, one cup left
        d.polygon([(470, 1140), (530, 1140), (522, 1250), (478, 1250)], fill=(150, 190, 180))
    else:
        p = prog(t, 7.6, 8.4)
        pts = [(540 + 200 * math.cos(a), 560 + 200 * math.sin(a)) for a in np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * p, 80)]
        if len(pts) > 1: d.line(pts, fill=LIME, width=10)
        if p >= 1: place(im, text_sprite("رنّ", 180, LIME), W / 2, 560)
    return im
def frame(t):
    if t >= 8.6: return endcard(t, t - 8.6)
    k = max(i for i in range(4) if t >= SEG[i]); u = prog(t, SEG[k], SEG[k + 1])
    im = Image.fromarray(BASE.astype(np.uint8)).convert("RGBA"); im.alpha_composite(scene(t))
    z = 1 + 0.07 * u; cw, ch = int(W / z), int(H / z)
    im = im.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.BICUBIC)
    a = np.asarray(im.convert("RGB"), np.float32) * (0.5 + 0.5 * VIG)
    fade = min(1, min(abs(t - s) for s in SEG[1:]) / 0.2); a *= 0.15 + 0.85 * fade
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    for t0, t1, s in CAP: say(im, t, t0, t1, s, y=900)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 100], fill=(0, 0, 0)); d.rectangle([0, H - 100, W, H], fill=(0, 0, 0))
    return grain(im, 12, t)
def audio():
    b = buf(DUR + 0.5)
    for k in range(5): add(b, pad(((50, 57, 60), (48, 55, 60), (45, 52, 57), (47, 54, 59))[k % 4], 2.2, 0.05), k * 2.0)
    for k in range(int(8.6 / 0.75)): add(b, sine(55, 0.4, 0.16, 0.35), k * 0.75)
    for k in range(12): add(b, tick(0.12), 2.7 + k * 0.2)
    for x in SEG[1:4]: add(b, whoosh(0.5, 0.18), x - 0.25)
    add(b, chime(0.7), 8.3); music(b, 8.6, DUR, 110, amp=0.4)
    return b
if __name__ == "__main__": main("b8_r27_doc", DUR, frame, audio)
