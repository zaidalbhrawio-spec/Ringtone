"""Batch 04 / reel18 (blueprint floor plan, owners): مخطط محلك الساعة ٩ الصبح"""
from common import *
DUR = 14.0
BP = (8, 52, 58); LINE = (170, 215, 210); HOT = (255, 90, 60)
rng = np.random.default_rng(8)
N = 14
COUNTER = (W / 2, 560)
# crowd positions near counter (phase A) and seats (phase B)
A = [(W / 2 + rng.uniform(-330, 330), 720 + rng.uniform(0, 260)) for _ in range(N)]
TABLES = [(260, 1180), (540, 1180), (820, 1180), (260, 1480), (540, 1480), (820, 1480)]
B = []
for i in range(N):
    tx, ty = TABLES[i % 6]; a = (i // 6) * math.pi + 0.6
    B.append((tx + math.cos(a) * 95, ty + math.sin(a) * 75))
_c = {}
def sp(s, size, col, w=800):
    k = (s, size, col, w)
    if k not in _c: _c[k] = text_sprite(s, size, col, w=w, pad=6)
    return _c[k]

def plan(c, t, bg=True):
    if bg: c.rect(0, 0, W, H, BP)
    for x in range(0, W, 45): c.line([(x, 0), (x, H)], (14, 64, 70), 1.5)
    for y in range(0, H, 45): c.line([(0, y), (W, y)], (14, 64, 70), 1.5)
    # walls
    c.line([(80, 380), (W - 80, 380), (W - 80, 1700), (620, 1700)], LINE, 6)
    c.line([(460, 1700), (80, 1700), (80, 380)], LINE, 6)
    c.arc(460, 1700, 160, 270, 360, LINE, 3)  # door swing
    # counter
    c.rect(W / 2 - 330, 480, 660, 120, None, outline=LINE, width=5)
    c.text(W / 2, 540, "الكاونتر", 44, LINE, 800)
    for tx, ty in TABLES:
        c.circle(tx, ty, 62, outline=LINE, width=4)
    # dimension line
    c.line([(80, 1760), (W - 80, 1760)], LINE, 2)
    c.text(W / 2, 1800, "١٢ م", 34, LINE, 500)

def dot(c, x, y, col, r=22):
    c.circle(x, y, r + 6, fill=BP); c.circle(x, y, r, fill=col)

def frame(t):
    c = C(BP)
    if not (1.6 <= t < 7.0): plan(c, t)
    if t < 1.6:
        im = c.frame()
        hd = sp("مخطط محلك", 110, LIGHT, 900); place(im, hd, W / 2, 200, back(prog(t, 0, 0.3)))
        place(im, sp("الساعة ٩ الصبح", 70, LIME, 900), W / 2, 310, back(prog(t, 0.3, 0.6)))
        return grain(im, 5, t)
    if t < 7.0:
        u = t - 1.6
        k = eo(prog(u, 0, 1.2))
        # heat glow at counter
        heat = prog(u, 0.6, 2.0)
        for r in range(6, 0, -1):
            c.ellipse(W / 2, 850, 120 + r * 60 * heat, 80 + r * 40 * heat, fill=mix(BP, HOT, 0.12 * heat * (7 - r) / 6))
        plan(c, t, bg=False)
        for i, (x, y) in enumerate(A):
            sx, sy = (W / 2 + (i - N / 2) * 50, 1650)
            jx = math.sin(t * 9 + i) * 6
            dot(c, lerp(sx, x, k) + jx, lerp(sy, y, k), HOT if heat > 0.5 else LIGHT)
        im = c.frame()
        place(im, sp("مخطط محلك", 70, LIGHT, 900), W / 2, 200)
        if u > 1.6:
            place(im, sp("١٤ شخص واقفين عالكاونتر", 54, HOT, 900), W / 2, 300, back(prog(u, 1.6, 1.9)))
        if u > 2.6:
            lab = sp("الطاولات: فاضية", 50, LIGHT, 800); place(im, lab, W / 2, 1600, back(prog(u, 2.6, 2.9)))
        if u > 3.6:
            place(im, sp("والكل بيسأل: جاهز؟", 54, LIGHT, 800), W / 2, 1040, back(prog(u, 3.6, 3.9)))
        return grain(im, 5, t)
    if t < 12.0:
        u = t - 7.0
        k = eio(prog(u, 0, 1.4))
        for i in range(N):
            x = lerp(A[i][0], B[i][0], k); y = lerp(A[i][1], B[i][1], k)
            # ping one customer at a time
            ping = 1.8 + (i % 5) * 0.55
            active = i < 5 and u > ping
            if active:
                q = prog(u, ping, ping + 0.9)
                x = lerp(B[i][0], W / 2 + (i - 2) * 80, eio(q)); y = lerp(B[i][1], 650, eio(q))
                if q < 0.35:
                    for rr in range(2): c.circle(B[i][0], B[i][1], 30 + (q * 3 + rr * 0.5) % 1 * 70, outline=LIME, width=4)
            dot(c, x, y, LIME if active else LIGHT)
        im = c.frame()
        place(im, sp("نفس المحل… مع رنّة", 70, LIME, 900), W / 2, 220, back(prog(u, 0.1, 0.4)))
        if u > 3.0:
            place(im, sp("كل واحد بيوصله إشعار لحاله", 52, LIGHT, 800), W / 2, 330, back(prog(u, 3.0, 3.3)))
            place(im, sp("الكاونتر فاضي. الطاولات مليانة.", 52, LIME, 900), W / 2, 1080, back(prog(u, 3.4, 3.7)))
        return grain(im, 5, t)
    u = t - 12.0
    im = Image.new("RGB", (W, H), TEAL)
    logo = brand("vertical_light", 340); logo = logo.resize((340, int(340 * logo.height / logo.width)), Image.LANCZOS)
    place(im, logo, W / 2, 700, lerp(0.8, 1, eo(u / 0.4)))
    place(im, sp("صاحب محل؟ احفظ الفيديو", 64, LIME, 900), W / 2, 1180, back(prog(u, 0.3, 0.6)))
    place(im, sp("وتابعنا، رنّة جاية لمحلك", 50, LIGHT, 800), W / 2, 1290, alpha=clamp((u - 0.5) / 0.3))
    return grain(im, 5, t)

def audio():
    b = buf(DUR + 0.5)
    add(b, whoosh(0.4, 0.3), 0.0); add(b, pop(0.35), 0.05); add(b, pop(0.35), 0.35)
    # tense crowd hum
    n = int(5.4 * SR); r = np.random.default_rng(2).standard_normal(n)
    hum = np.convolve(r, np.ones(200) / 200, mode="same") * 3 * np.minimum(1, np.arange(n) / SR / 1.5)
    add(b, 0.4 * hum, 1.6)
    music(b, 1.6, 7.0, 90, chords=((45, 48, 52), (44, 48, 51)), drums=True, amp=0.5)
    add(b, whoosh(0.5, 0.35), 6.8)
    music(b, 7.0, 12.0, 100, chords=((57, 61, 64), (54, 57, 61), (50, 54, 57), (52, 56, 59)), drums=True, amp=0.6)
    for i in range(5): add(b, chime(0.35), 7.0 + 1.8 + i * 0.55)
    music(b, 12.0, DUR, 100, drums=False, amp=0.7); add(b, chime(0.4), 12.1)
    return b
if __name__ == "__main__": main("b4_r18_blueprint", DUR, frame, audio)
