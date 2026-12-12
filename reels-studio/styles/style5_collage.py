"""Style 5: Paper cut-out collage, stop-motion at 12 fps. Stickers, torn paper strips and الكاسة."""
from common import *

DUR = 7.5
STEP = 12  # stop-motion frame rate (frames are held)
R = np.random.default_rng(5)

def paper_bg(col=(236, 233, 224)):
    a = np.ones((H, W, 3), np.float32) * np.array(col, np.float32)
    n = np.asarray(Image.fromarray((np.random.default_rng(1).random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    a += (n[..., None] - 0.5) * 16
    fib = np.random.default_rng(2).random((H, W)) > 0.996
    a[fib] -= 18
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
BG = paper_bg()

def torn_poly(x, y, w, h, seed, jag=10):
    r = np.random.default_rng(seed)
    pts = []
    for i in range(0, int(w) + 1, 14): pts.append((x + i, y + r.uniform(-jag, jag)))
    for i in range(0, int(h) + 1, 14): pts.append((x + w + r.uniform(-jag, jag) * 0.5, y + i))
    for i in range(int(w), -1, -14): pts.append((x + i, y + h + r.uniform(-jag, jag)))
    for i in range(int(h), -1, -14): pts.append((x + r.uniform(-jag, jag) * 0.5, y + i))
    return pts

def strip(text, size, fg, bg, seed, padx=50, pady=30):
    sp = text_sprite(text, size, fg, pad=0)
    w, h = sp.width + padx * 2, sp.height + pady * 2
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon(torn_poly(20, 20, w, h, seed), fill=bg)
    im.paste(sp, (20 + padx, 20 + pady), sp)
    return sticker(im, border=0, shadow=(8, 12), shadow_alpha=80)

def kase_sprite(mood):
    c = rgba_canvas(700, 760)
    kase(c, 350, 720, 1.25, mood, 0.4, bob=False, steam=0)
    return sticker(c.im.resize((700, 760), Image.LANCZOS), border=12)

def burst_sprite(text):
    def dr(c):
        pts = []
        for i in range(32):
            a = i / 32 * 2 * math.pi
            r = 230 if i % 2 == 0 else 170
            pts.append((260 + math.cos(a) * r, 260 + math.sin(a) * r))
        c.poly(pts, fill=LIME)
        c.text(260, 268, text, 110, TEAL, 900)
    return sticker(sprite_from(dr, 520, 520), border=10)

def clock_sprite(t):
    def dr(c):
        c.circle(150, 150, 140, fill=LIGHT, outline=CHARCOAL, width=12)
        for i in range(12):
            a = i / 12 * 2 * math.pi
            c.line([(150 + math.cos(a) * 110, 150 + math.sin(a) * 110), (150 + math.cos(a) * 125, 150 + math.sin(a) * 125)], CHARCOAL, 6)
        a = t * 6; b = t * 0.5
        c.line([(150, 150), (150 + math.sin(a) * 105, 150 - math.cos(a) * 105)], CHARCOAL, 8)
        c.line([(150, 150), (150 + math.sin(b) * 70, 150 - math.cos(b) * 70)], TEAL, 12)
        c.circle(150, 150, 12, fill=CHARCOAL)
    return sticker(sprite_from(dr, 300, 300), border=10)

def phone_sprite():
    def dr(c):
        c.rect(20, 20, 360, 680, CHARCOAL, r=56)
        c.rect(36, 36, 328, 648, TEAL, r=44)
        c.circle(200, 280, 80, fill=LIME)
        c.line([(165, 280), (192, 308), (240, 252)], TEAL, 16)
        c.text(200, 430, "طلبك", 56, LIGHT, 900)
        c.text(200, 500, "جاهز!", 56, LIME, 900)
    return sticker(sprite_from(dr, 400, 720), border=12)

def star_sprite(col):
    def dr(c):
        pts = []
        for i in range(10):
            a = i / 10 * 2 * math.pi - math.pi / 2
            r = 60 if i % 2 == 0 else 26
            pts.append((70 + math.cos(a) * r, 70 + math.sin(a) * r))
        c.poly(pts, fill=col)
    return sticker(sprite_from(dr, 140, 140), border=6, shadow=(4, 6))

K_SAD, K_HAPPY = kase_sprite("sad"), kase_sprite("love")
BURST = burst_sprite("رنّ!")
PHONE = phone_sprite()
S_TOP = strip("يوم عادي بالكافيه…", 58, CHARCOAL, (252, 250, 244), 1)
S_WAIT = strip("صرلي ساعة بستنى!", 54, LIGHT, CHARCOAL, 2)
S_READY = strip("طلبك جاهز!", 96, TEAL, LIME, 3, 60, 34)
S_SUB = strip("بدون ما تقوم تسأل", 48, CHARCOAL, (252, 250, 244), 4)
S_TAG = strip("رنّة… طلبك بناديلك", 60, LIME, TEAL, 5)
STARS = [star_sprite(LIME), star_sprite(TEAL), star_sprite(LIGHT)]
LOGO = sticker(brand("vertical_teal", 380).resize((380, int(380 * brand("vertical_teal", 380).height / brand("vertical_teal", 380).width)), Image.LANCZOS), border=16)
TEAL_SHEET = Image.new("RGBA", (W + 120, 900), (0, 0, 0, 0))
ImageDraw.Draw(TEAL_SHEET).polygon(torn_poly(20, 30, W + 80, 900, 9, 18), fill=TEAL)
TEAL_SHEET = sticker(TEAL_SHEET, border=0, shadow=(0, -10), shadow_alpha=60)

def hop(t, t0, d=0.35):
    """Stop-motion entrance: overshoot scale held on 12fps steps."""
    return back(prog(t, t0, t0 + d))

def boil(seed, amt=1.6):
    r = np.random.default_rng(seed)
    return r.uniform(-amt, amt), r.uniform(-3, 3), r.uniform(-3, 3)

def frame(t_real):
    t = math.floor(t_real * STEP) / STEP
    fi = int(t * STEP)
    im = BG.copy()
    def put(sp, x, y, sc=1.0, rot=0.0, key=0):
        if sc <= 0.02: return
        br, bx, by = boil(fi * 31 + key)
        place(im, sp, x + bx, y + by, sc, rot=rot + br)
    if t < 5.9:
        # teal torn sheet rises in steps
        put(TEAL_SHEET, W / 2, lerp(H + 500, 1560, eo(prog(t, 0, 0.6))), key=1)
        put(S_TOP, W / 2 + 40, lerp(-200, 210, eo(prog(t, 0.2, 0.6))), rot=-3, key=2)
        if t < 2.75:
            put(clock_sprite(t * 4), 860, 560, hop(t, 0.7), rot=8, key=3)
            put(K_SAD, 470, 1120, hop(t, 0.5), rot=-2, key=4)
            put(S_WAIT, 560, 1640, hop(t, 1.3), rot=4, key=5)
        else:
            put(K_HAPPY, 330, 1150, 1.0 if t > 2.9 else 1.12, rot=-4, key=4)
            put(PHONE, 820, 1150, hop(t, 2.85, 0.3), rot=7, key=6)
            put(BURST, 720, 560, hop(t, 2.75, 0.3), rot=-10, key=7)
            for i, (sx, sy) in enumerate([(160, 520), (960, 820), (120, 1500), (980, 1620), (520, 380)]):
                put(STARS[i % 3], sx, sy, hop(t, 3.0 + i * 0.08, 0.25), rot=i * 25, key=10 + i)
            if t > 4.0:
                put(S_READY, W / 2, 1640, hop(t, 4.0, 0.3), rot=-5, key=8)
                put(S_SUB, W / 2 + 80, 1790, hop(t, 4.4, 0.3), rot=3, key=9)
    else:
        u = t - 5.9
        put(TEAL_SHEET, W / 2, 1650, key=1)
        put(LOGO, W / 2, 800, hop(u, 0, 0.4), rot=-3, key=20)
        put(S_TAG, W / 2, 1320, hop(u, 0.35, 0.3), rot=2, key=21)
        for i, (sx, sy) in enumerate([(180, 450), (900, 520), (200, 1150), (880, 1100)]):
            put(STARS[i % 3], sx, sy, hop(u, 0.2 + i * 0.08, 0.25), rot=i * 40, key=30 + i)
    return grain(im, 9, t)

def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 2.75, 96, chords=((57, 60, 64), (52, 55, 59)), drums=True, amp=0.55, mel=[0, 3, 7, 3, 0, 3, 7, 10])
    music(b, 2.75, DUR, 120, chords=((60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)), drums=True, amp=0.8)
    for x in (0.2, 0.5, 0.7, 1.3): add(b, pop(0.3), x)          # paper slaps
    for k in range(int(2.0 / 0.5)): add(b, tick(0.25, 2000), 0.8 + k * 0.5)  # clock
    add(b, chime(0.8), 2.75)
    for i in range(5): add(b, pop(0.25), 3.0 + i * 0.08)
    add(b, whoosh(0.3, 0.3), 3.9); add(b, kick(0.6), 4.0); add(b, pop(0.3), 4.4)
    add(b, whoosh(0.4, 0.3), 5.8); add(b, chime(0.4), 5.95)
    return b

if __name__ == "__main__":
    main("style5_collage", DUR, frame, audio)
