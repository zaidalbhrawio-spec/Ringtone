"""Style 3: ASCII / code-rain. Text and الكاسة are built out of characters, with glitch cuts."""
from common import *

DUR, BPM = 7.5, 128
BEAT = 60 / BPM
CELL = 20
COLS, ROWS = W // CELL, int(math.ceil(H / CELL))
BG = (6, 14, 14)
CHARS = list("01رنةطلبكجاهز#@*+=%&<>/\\|:؟٠١٢٣")

def _atlas():
    f = ImageFont.truetype(f"{os.path.dirname(SDIR)}/fonts/Tajawal-900.ttf", 21, layout_engine=ImageFont.Layout.RAQM)
    out = []
    for ch in CHARS:
        im = Image.new("L", (CELL, CELL), 0)
        ImageDraw.Draw(im).text((CELL / 2, CELL / 2 + 1), ch, font=f, fill=255, anchor="mm")
        out.append(np.asarray(im, np.float32) / 255)
    return np.stack(out)
ATLAS = _atlas()
rng = np.random.default_rng(11)
THRESH = rng.random((ROWS, COLS))
RAIN_SPEED = rng.uniform(6, 22, COLS)
RAIN_OFF = rng.uniform(0, ROWS, COLS)
RAIN_LEN = rng.uniform(8, 26, COLS)

def cells(img_rgba):
    """Downsample an RGBA 1080x1920 image to the cell grid -> (alpha, rgb)."""
    a = np.asarray(img_rgba.resize((COLS, ROWS), Image.BOX), np.float32) / 255
    return a[..., 3], a[..., :3] * 255

def mask_text(lines, size=230):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    n = len(lines)
    for i, (s, col) in enumerate(lines):
        sp = text_sprite(s, size, col)
        place(im, sp, W / 2, H / 2 + (i - (n - 1) / 2) * size * 1.15)
    return cells(im)

def mask_kase(mood):
    c = rgba_canvas()
    kase(c, W / 2, 1350, 2.0, mood, 0.0, bob=False, steam=0)
    return cells(c.im.resize((W, H), Image.BOX))

M_COFFEE = mask_text([("وين", LIGHT), ("قهوتي؟", LIME)], 320)
M_KASE = mask_kase("sad")
M_KASE2 = mask_kase("happy")
M_READY = mask_text([("طلبك", LIGHT), ("جاهز", LIME)], 380)
LOGO = brand("vertical_light", 400)
LOGO = LOGO.resize((400, int(400 * LOGO.height / LOGO.width)), Image.LANCZOS)
TAG = text_sprite("رنّة… طلبك بناديلك", 70, LIME)

def rain(t):
    rows = np.arange(ROWS)[:, None]
    head = (RAIN_OFF + t * RAIN_SPEED) % (ROWS + 30) - 15
    dist = head[None, :] - rows
    v = np.where((dist >= 0) & (dist < RAIN_LEN[None, :]), 1 - dist / RAIN_LEN[None, :], 0.0)
    return v, (dist >= 0) & (dist < 1)

def compose(t, shape=None, build=1.0, rain_amt=1.0, solid=0.0):
    tick_ = int(t * 15)
    idx = (np.random.default_rng(tick_).integers(0, len(CHARS), (ROWS, COLS)))
    rv, heads = rain(t)
    col = np.zeros((ROWS, COLS, 3), np.float32)
    bright = np.zeros((ROWS, COLS), np.float32)
    teal = np.array(TEAL_G, np.float32) * 1.3
    col += teal * rv[..., None] * 0.7 * rain_amt
    col[heads] = np.array(LIME, np.float32) * rain_amt
    bright = np.maximum(bright, rv * rain_amt)
    if shape is not None:
        a, rgb = shape
        on = (a > 0.22) & (THRESH < build)
        lum = rgb.mean(axis=2)
        on &= lum > 50   # dark parts (eyes/mouth) stay empty
        col[on] = rgb[on]
        bright[on] = 1.0
        # freshly built cells flash white
        fresh = on & (THRESH > build - 0.08)
        col[fresh] = 255
    g = ATLAS[idx]                                   # ROWS, COLS, CELL, CELL
    g = g * (0.35 + 0.65 * bright)[..., None, None]
    big = g.transpose(0, 2, 1, 3).reshape(ROWS * CELL, COLS * CELL)[:H, :W]
    colbig = np.repeat(np.repeat(col, CELL, 0), CELL, 1)[:H, :W]
    out = np.array(BG, np.float32) + big[..., None] * colbig
    if shape is not None:
        under = np.repeat(np.repeat(np.where(on[..., None], col * 0.22, 0), CELL, 0), CELL, 1)[:H, :W]
        out += under
    if solid > 0 and shape is not None:   # resolve to clean pixels
        a, rgb = shape
        sa = np.repeat(np.repeat(a, CELL, 0), CELL, 1)[:H, :W, None] * solid
    # scanlines
    out[::3] *= 0.78
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def frame(t):
    if t < 2.3:
        im = compose(t, M_COFFEE, eio(prog(t, 0.2, 1.4)), 1.0)
    elif t < 4.2:
        m = M_KASE if t < 3.4 else M_KASE2
        im = compose(t, m, eio(prog(t, 2.35, 3.0)) if t < 3.4 else 1.0, 0.6)
        if t >= 3.4:
            place(im, text_sprite("رنّ!", 120, LIME), W / 2 + 330, 520, back(prog(t, 3.4, 3.6)) or 0.01, rot=-12)
    elif t < 6.0:
        im = compose(t, M_READY, eio(prog(t, 4.25, 5.0)), 0.4)
        # clean notification resolves out of the code
        q = back(prog(t, 5.0, 5.35))
        if q > 0.01:
            c = rgba_canvas()
            notif(c, W / 2, 1560, 1.25)
            sp = c.im.resize((W, H), Image.BOX)
            place(im, sp, W / 2, H / 2 + (1 - clamp(q)) * 120, alpha=clamp(q))
    else:
        u = t - 6.0
        im = compose(t, None, 0, lerp(1, 0.35, eo(prog(u, 0, 0.5))))
        place(im, LOGO, W / 2, 820, lerp(0.7, 1, back(prog(u, 0.05, 0.4))), alpha=eo(prog(u, 0, 0.2)))
        place(im, TAG, W / 2, 1250, alpha=eo(prog(u, 0.35, 0.7)))
    gl = sum(max(0, 1 - abs(t - x) / 0.13) for x in (2.3, 4.2, 6.0))
    im = glitch(im, min(1, gl), int(t * 30))
    return grain(im, 6, t)

def audio():
    b = buf(DUR + 0.5)
    rngs = np.random.default_rng(2)
    t = 0.0
    while t < DUR - 0.2:
        add(b, kick(0.55), t)
        add(b, hat(0.05), t + BEAT / 2)
        t += BEAT
    for k in range(int(DUR / (BEAT / 4))):  # data blips
        if rngs.random() < 0.45: add(b, sine(rngs.choice([1760, 2093, 2637, 3136]), 0.05, 0.05, 0.02), k * BEAT / 4)
    for x in (2.3, 4.2, 6.0): add(b, whoosh(0.25, 0.4), x - 0.12); add(b, np.random.randn(int(0.12 * SR)) * 0.12, x - 0.05)
    add(b, chime(0.7), 3.4)
    add(b, pop(0.4), 5.0)
    add(b, pad((57, 60, 64), 1.5, 0.05), 6.0)
    return b

if __name__ == "__main__":
    main("style3_ascii", DUR, frame, audio)
