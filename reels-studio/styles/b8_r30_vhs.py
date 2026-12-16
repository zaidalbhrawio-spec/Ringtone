"""Batch 08 / reel30 (retro TV / VHS infomercial, owners): تعبان من البيجر الهزّاز؟"""
from b8_common import *
DUR = 10.0
def pager(d, x, y, s=1.0, col=(60, 60, 64)):
    d.rounded_rectangle([x - 90 * s, y - 140 * s, x + 90 * s, y + 140 * s], int(40 * s), fill=col)
    d.ellipse([x - 50 * s, y - 50 * s, x + 50 * s, y + 50 * s], fill=(230, 60, 60))
def tv_frame(content, t):
    """Put a 900x700 content image into a CRT TV on a wall."""
    im = Image.new("RGBA", (W, H), (60, 44, 34, 255)); d = ImageDraw.Draw(im)
    for y in range(0, H, 90): d.line([(0, y), (W, y)], fill=(66, 50, 40), width=40)
    d.rounded_rectangle([40, 560, W - 40, 1500], 60, fill=(36, 30, 28)); d.rounded_rectangle([70, 590, W - 70, 1470], 50, fill=(20, 18, 18))
    c = content.resize((900, 760)).convert("RGB")
    a = np.asarray(c, np.float32)
    a[::4] *= 0.75                                   # scanlines
    sh = 6; a[..., 0] = np.roll(a[..., 0], sh, 1); a[..., 2] = np.roll(a[..., 2], -sh, 1)  # chroma bleed
    yj = int(t * 37) % 760; a[yj:yj + 18] = np.clip(a[yj:yj + 18] + 50, 0, 255)  # tracking line
    c = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    mask = Image.new("L", c.size, 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, 900, 760], 80, fill=255)
    im.paste(c, (90, 650), mask)
    d.ellipse([W - 200, 1530, W - 120, 1610], fill=(80, 70, 60)); d.ellipse([W - 330, 1530, W - 250, 1610], fill=(80, 70, 60))
    d.line([(400, 560), (300, 380)], fill=(30, 30, 30), width=8); d.line([(680, 560), (800, 380)], fill=(30, 30, 30), width=8)
    return im
def content(t):
    c = Image.new("RGBA", (900, 760), (20, 60, 140, 255)); d = ImageDraw.Draw(c)
    place(c, text_sprite("PLAY", 44, WHITE, w=900), 110, 60, alpha=1 if int(t * 2) % 2 == 0 else 0.3)
    if t < 3.4:
        pager(d, 450, 420, 1.2); jit = math.sin(t * 70) * 12
        place(c, text_sprite("بززززز", 70, (255, 230, 80)), 450 + jit, 160)
    elif t < 6.4:
        items = ["بيضيع", "بيخرب", "بيكلّف"]
        for i, s in enumerate(items):
            if t > 3.6 + i * 0.7:
                place(c, text_sprite(f"✗ {s}".replace("✗ ", ""), 84, WHITE), 520, 230 + i * 170)
                d.line([(700, 200 + i * 170), (760, 260 + i * 170)], fill=(240, 70, 70), width=14); d.line([(760, 200 + i * 170), (700, 260 + i * 170)], fill=(240, 70, 70), width=14)
        pager(d, 160, 420, 0.7)
    else:
        c = Image.new("RGBA", (900, 760), TEAL + (255,)); d = ImageDraw.Draw(c)
        d.rounded_rectangle([330, 140, 570, 640], 40, fill=CHARCOAL); d.rounded_rectangle([345, 160, 555, 620], 30, fill=WHITE)
        ic = brand("icon", 120); place(c, ic.resize((120, 120)), 450, 330)
        place(c, text_sprite("طلبك جاهز!", 40, CHARCOAL), 450, 450)
    return c
def frame(t):
    if t >= 8.4: return endcard(t, t - 8.4)
    im = tv_frame(content(t), t)
    say(im, t, 0.1, 3.3, "تعبان من البيجر الهزّاز؟", y=290, size=84)
    say(im, t, 3.5, 6.3, "بيضيع، بيخرب، وبيكلّفك", y=290, size=84)
    say(im, t, 6.5, 8.3, "رنّة: على تلفون الزبون نفسه", y=290, size=80)
    if t < 0.25 or 3.35 < t < 3.55 or 6.35 < t < 6.55: im = glitch(im.convert("RGB"), 1.0, int(t * 60)).convert("RGBA")
    return grain(im, 14, t)
def audio():
    b = buf(DUR + 0.5)
    n = int(0.25 * SR); add(b, 0.3 * np.random.default_rng(1).standard_normal(n) * np.hanning(n), 0.0)  # static
    for k in range(int(3.2 / 0.5)):
        m = int(0.3 * SR); tt = np.arange(m) / SR; add(b, 0.25 * np.sign(np.sin(2 * np.pi * 140 * tt)) * np.sin(2 * np.pi * 9 * tt) ** 2, 0.2 + k * 0.5)  # buzz
    music(b, 0, 8.4, 96, chords=((60, 64, 67), (65, 69, 72), (62, 65, 69), (67, 71, 74)), amp=0.5, mel=[0, 4, 7, 12, 7, 4, 0, 4])
    for i in range(3): add(b, pop(0.35), 3.6 + i * 0.7)
    add(b, whoosh(0.3, 0.3), 6.3); add(b, chime(0.7), 6.6)
    music(b, 8.4, DUR, 110, drums=False, amp=0.4); add(b, chime(0.4), 8.45)
    return b
if __name__ == "__main__": main("b8_r30_vhs", DUR, frame, audio)
