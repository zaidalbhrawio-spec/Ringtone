"""Batch 06 / reel24 (split screen): نفس الكافيه، نفس الساعة"""
from common import *
from b5_common import endcard
DUR = 12.5
RED = (230, 70, 60); DARK = (40, 30, 30)
rng = np.random.default_rng(5)
SEATS = [(200, 0), (380, 0), (700, 0), (880, 0), (290, 1), (790, 1)]
def person(d, x, y, s, col, head=(245, 210, 180)):
    d.rounded_rectangle([x - 34*s, y - 10*s, x + 34*s, y + 70*s], int(26*s), fill=col)
    d.ellipse([x - 24*s, y - 62*s, x + 24*s, y - 14*s], fill=head)
TOP_T = text_sprite("بدون رنّة", 70, RED); BOT_T = text_sprite("مع رنّة", 70, LIME)
SHOUT = [text_sprite(s, 54, WHITE) for s in ("أحمد!!", "طلب ٢٧!", "مين الكابتشينو؟", "أحمـــد!!!")]
HOOK = text_sprite("نفس الكافيه، نفس الساعة", 54, CHARCOAL)
Q1 = text_sprite("محلك بأي نص؟", 130, LIME); Q2 = text_sprite("اكتبها بالكومنتات: فوق ولا تحت", 52, LIGHT)
def half(im, y0, bad, t):
    d = ImageDraw.Draw(im); h = 900
    d.rectangle([0, y0, W, y0 + h], fill=DARK if bad else TEAL)
    d.rectangle([140, y0 + 200, W - 140, y0 + 250], fill=(120, 90, 60) if bad else TEAL_G)  # counter
    place(im, TOP_T if bad else BOT_T, W / 2, y0 + (90 if bad else 140))
    n = int(clamp(t / 6.5) * 11) + 1
    for k in range(n):
        if bad:
            x = 200 + (k % 6) * 136 + (k // 6) * 60 + 6 * math.sin(t * 9 + k); y = y0 + 340 + (k // 6) * 150
            person(d, x, y, 1.0, (150, 60, 60) if k % 2 else (110, 70, 90))
        else:
            tx, row = SEATS[k % 6]; ty = y0 + 420 + row * 260
            if k < 6:
                d.ellipse([tx - 60, ty + 40, tx + 60, ty + 90], fill=(30, 100, 100))
                person(d, tx, ty, 0.9, (60, 150, 140))
                ring = (t * 1.3 + k * 0.37) % 2.2
                if ring < 0.6:
                    r = 30 + ring * 120; d.ellipse([tx - r, ty - 60 - r, tx + r, ty - 60 + r], outline=LIME, width=6)
    # noise meter
    lvl = clamp(t / 6.5) * (0.95 if bad else 0.15) + (0.05 * math.sin(t * 13) if bad else 0)
    d.rounded_rectangle([60, y0 + 300, 100, y0 + 800], 18, outline=WHITE, width=4)
    hh = max(8, 500 * clamp(lvl)); d.rounded_rectangle([66, y0 + 800 - hh, 94, y0 + 794], 14, fill=RED if bad else LIME)
    if bad and t > 1.0:
        k = int(t * 1.6) % 4; u = (t * 1.6) % 1
        if u < 0.7:
            sp = SHOUT[k]; bx, by = 700 if k % 2 else 380, y0 + 300
            d.rounded_rectangle([bx - sp.width / 2 - 24, by - 46, bx + sp.width / 2 + 24, by + 46], 30, fill=RED); place(im, sp, bx, by)
def frame(t):
    if t >= 10.0:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - 10.0); return grain(im, 5, t)
    im = Image.new("RGBA", (W, H), CHARCOAL + (255,)); d = ImageDraw.Draw(im)
    tt = min(t, 7.5)
    half(im, 60, True, tt); half(im, 960, False, tt)
    mins = int(30 * clamp(tt / 7.5)); clk = text_sprite(f"8:{mins:02d}", 70, CHARCOAL)
    if t < 7.6: d.rounded_rectangle([W / 2 - 130, 905, W / 2 + 130, 1015], 50, fill=LIGHT); place(im, clk, W / 2, 960)
    if t < 2.6:
        d.rounded_rectangle([170, 1800, W - 170, 1900], 40, fill=LIME); place(im, HOOK, W / 2, 1850)
    if t >= 7.6:
        q = eo(prog(t, 7.6, 7.9)); ov = Image.new("RGBA", (W, H), (0, 0, 0, int(180 * q))); im.alpha_composite(ov)
        place(im, Q1, W / 2, 880, max(0.01, back(prog(t, 7.7, 8.0)))); place(im, Q2, W / 2, 1060, alpha=eo(prog(t, 8.1, 8.4)))
    return grain(im, 5, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 7.6, 112, drums=True, amp=0.55)
    for k in range(12):
        x = 1.0 + k / 1.6
        if x < 7.5: add(b, np.random.randn(int(0.25 * SR)) * 0.05 * env(int(0.25 * SR), 0.01, 0.2), x)
    for k in range(10): add(b, chime(0.25), 1.3 + k * 0.62)
    add(b, whoosh(0.4, 0.3), 7.5); add(b, kick(0.8), 7.7); music(b, 10.0, DUR, 116, amp=0.7)
    return b
if __name__ == "__main__": main("b6_r24_split", DUR, frame, audio)
