"""Batch 06 / reel25 (whiteboard marker): رنّة لمحلك بـ ٣ خطوات"""
from common import *
from b5_common import endcard
DUR = 13.0
BOARD = (250, 250, 247); INK = (30, 40, 40); MARK = (0, 110, 110); HL = (225, 255, 90)
def reveal(im, sp, x, y, p, hl=False):
    """Marker write-on, right to left (Arabic)."""
    if p <= 0: return
    w = int(sp.width * clamp(p)); crop = sp.crop((sp.width - w, 0, sp.width, sp.height))
    if hl:
        d = ImageDraw.Draw(im); d.rectangle([x + sp.width / 2 - w, y - sp.height * 0.18, x + sp.width / 2, y + sp.height * 0.3], fill=HL)
    im.alpha_composite(crop, (int(x + sp.width / 2 - w), int(y - sp.height / 2)))
def wobble_line(d, pts, p, col, wd):
    n = max(2, int(len(pts) * clamp(p)))
    if p > 0: d.line(pts[:n], fill=col, width=wd, joint="curve")
def circle_pts(cx, cy, rx, ry, k=60, seed=0):
    r = np.random.default_rng(seed); return [(cx + rx * math.cos(a) * (1 + r.normal(0, .02)), cy + ry * math.sin(a) * (1 + r.normal(0, .02))) for a in np.linspace(-0.3, 2 * math.pi + 0.2, k)]
TITLE = text_sprite("رنّة لمحلك بـ ٣ خطوات", 92, INK)
SUB0 = text_sprite("يا صاحب الكافيه:", 56, MARK)
STEPS = [text_sprite(s, 54, INK) for s in ("١. اطبع الكود وحطه عالطاولات", "٢. افتح رنّة عالتابلت", "٣. اكبس «جاهز»… وخلص")]
SX = [W - 60 - sp.width / 2 for sp in STEPS]
NOTE1 = text_sprite("بدون أجهزة", 70, MARK); NOTE2 = text_sprite("بدون تطبيق للزبون", 70, MARK)
def icon(d, k, x, y, p):
    if k == 0:  # QR square
        pts = [(x - 60, y - 60), (x + 60, y - 60), (x + 60, y + 60), (x - 60, y + 60), (x - 60, y - 60)]; wobble_line(d, pts, p * 1.5, INK, 7)
        if p > 0.6:
            for gx in range(3):
                for gy in range(3):
                    if (gx * 3 + gy) % 2 == 0: d.rectangle([x - 45 + gx * 32, y - 45 + gy * 32, x - 25 + gx * 32, y - 25 + gy * 32], fill=INK)
    elif k == 1:  # tablet
        pts = [(x - 80, y - 55), (x + 80, y - 55), (x + 80, y + 55), (x - 80, y + 55), (x - 80, y - 55)]; wobble_line(d, pts, p * 1.5, INK, 7)
        if p > 0.6: d.rounded_rectangle([x - 40, y - 15, x + 40, y + 20], 10, fill=MARK)
    else:  # phone ringing
        pts = [(x - 35, y - 65), (x + 35, y - 65), (x + 35, y + 65), (x - 35, y + 65), (x - 35, y - 65)]; wobble_line(d, pts, p * 1.5, INK, 7)
        if p > 0.6:
            for r in (60, 85): d.arc([x - r, y - r, x + r, y + r], -40, 40, fill=MARK, width=6); d.arc([x - r, y - r, x + r, y + r], 140, 220, fill=MARK, width=6)
def frame(t):
    if t >= 10.6:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - 10.6); return grain(im, 5, t)
    im = Image.new("RGBA", (W, H), BOARD + (255,)); d = ImageDraw.Draw(im)
    for gy in range(0, H, 60): d.line([(0, gy), (W, gy)], fill=(238, 240, 236), width=1)
    reveal(im, SUB0, W / 2, 330, prog(t, 0.0, 0.5))
    reveal(im, TITLE, W / 2, 460, prog(t, 0.4, 1.4))
    wobble_line(d, [(W / 2 + TITLE.width / 2 - k * 12, 530 + 6 * math.sin(k)) for k in range(int(TITLE.width / 12))], prog(t, 1.3, 1.7), LIME if False else MARK, 8)
    ys = [760, 1040, 1320]
    for k in range(3):
        t0 = 1.8 + k * 1.6
        icon(d, k, 130, ys[k], prog(t, t0, t0 + 0.6))
        reveal(im, STEPS[k], SX[k], ys[k], prog(t, t0 + 0.3, t0 + 1.2), hl=(k == 2))
    reveal(im, NOTE1, W / 2, 1580, prog(t, 7.0, 7.5)); reveal(im, NOTE2, W / 2, 1690, prog(t, 7.5, 8.2))
    wobble_line(d, circle_pts(W / 2, 1635, 380, 140, seed=3), prog(t, 8.3, 9.0), (230, 70, 60), 8)
    # marker tip following the writing
    for t0, t1, x0, x1, y in [(0.4, 1.4, W / 2 + TITLE.width / 2, W / 2 - TITLE.width / 2, 460)] + [(1.8 + k * 1.6 + 0.3, 1.8 + k * 1.6 + 1.2, SX[k] + STEPS[k].width / 2, SX[k] - STEPS[k].width / 2, ys[k]) for k in range(3)]:
        if t0 <= t < t1:
            x = lerp(x0, x1, prog(t, t0, t1)); d.polygon([(x, y + 20), (x + 30, y + 110), (x + 70, y + 95), (x + 25, y + 10)], fill=MARK); d.polygon([(x, y + 20), (x + 25, y + 10), (x + 8, y)], fill=INK)
    return grain(im, 4, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 10.6, 92, chords=((60, 64, 67), (57, 60, 64), (65, 69, 72), (67, 71, 74)), drums=False, amp=0.6)
    rng_ = np.random.default_rng(1)
    for t0, t1 in [(0, 0.5), (0.4, 1.4), (2.1, 3.0), (3.7, 4.6), (5.3, 6.2), (7.0, 8.2), (8.3, 9.0)]:
        n = int((t1 - t0) * SR); s = rng_.standard_normal(n) * 0.03 * (0.6 + 0.4 * np.sin(np.linspace(0, 40, n)))
        add(b, s, t0)
    add(b, pop(0.3), 9.0); music(b, 10.6, DUR, 116, amp=0.7); add(b, chime(0.6), 10.7)
    return b
if __name__ == "__main__": main("b6_r25_whiteboard", DUR, frame, audio)
