"""Batch 09 scenes. Each reel = 3 functions f(lay, d, u, t, D): lay RGBA layer, d its ImageDraw,
u = 0..1 progress through the beat, t = seconds into the beat, D = beat length. Captions sit at y~700, so
visuals live in y 900-1750 (plus small accents up top)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "styles"))
from common import *  # noqa
SIL = (6, 10, 11); MID = (150, 190, 180); DIM = (60, 100, 98); RED = (235, 80, 70); ICE = (140, 190, 230)
_ts = {}
def T(s, size, col=WHITE, w=900):
    k = (s, size, col, w)
    if k not in _ts: _ts[k] = text_sprite(s, size, col, w=w)
    return _ts[k]
def txt(lay, s, x, y, size, col=WHITE, a=1.0, sc=1.0): place(lay, T(s, size, col), x, y, sc, alpha=a)

# ---------- props ----------
def person(d, x, y, s, col=SIL, lift=0.0, shrug=0.0):
    d.ellipse([x - 34 * s, y - 230 * s - shrug * 10, x + 34 * s, y - 160 * s - shrug * 10], fill=col)
    d.rounded_rectangle([x - 62 * s, y - 165 * s, x + 62 * s, y + 40 * s], int(40 * s), fill=col)
    d.rectangle([x - 40 * s, y + 20 * s, x - 8 * s, y + 200 * s], fill=col); d.rectangle([x + 8 * s, y + 20 * s, x + 40 * s, y + 200 * s], fill=col)
    if shrug:  # raised forearms
        for sg in (-1, 1):
            d.line([(x + sg * 60 * s, y - 120 * s), (x + sg * 110 * s, y - 150 * s - shrug * 40 * s)], fill=col, width=int(26 * s))
def counter(d, y=1300, col=SIL): d.rectangle([0, y, W, y + 70], fill=col); d.rectangle([0, y + 70, W, y + 460], fill=(12, 22, 23))
def cup(d, x, y, s=1.0, col=MID, lid=True):
    d.polygon([(x - 34 * s, y - 110 * s), (x + 34 * s, y - 110 * s), (x + 26 * s, y), (x - 26 * s, y)], fill=col)
    if lid: d.rounded_rectangle([x - 40 * s, y - 126 * s, x + 40 * s, y - 106 * s], int(8 * s), fill=col)
def steam(d, x, y, t, a=1.0, col=MID):
    if a <= 0.02: return
    c = tuple(int(v * a + 20 * (1 - a)) for v in col)
    for j in (-18, 0, 18):
        pts = [(x + j + 10 * math.sin(t * 3 + yy / 25 + j), y - yy) for yy in range(0, 120, 8)]
        d.line(pts, fill=c, width=5)
def phone(lay, d, cx, cy, s=1.0, screen=(20, 30, 32)):
    w, h = 400 * s, 800 * s
    d.rounded_rectangle([cx - w / 2 - 14 * s, cy - h / 2 - 14 * s, cx + w / 2 + 14 * s, cy + h / 2 + 14 * s], int(60 * s), fill=(18, 18, 18), outline=(70, 90, 90), width=3)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], int(48 * s), fill=screen)
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
def star(d, cx, cy, r, fill=None, outline=DIM, width=5):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    if fill: d.polygon(pts, fill=fill)
    else: d.line(pts + [pts[0]], fill=outline, width=width)
def stars(d, cx, cy, n_on, r=40, col=LIME, pop=1.0):
    for k in range(5):
        if k < n_on: star(d, cx - (2 - k) * r * 2.3, cy, r * (1 + 0.25 * (1 - pop) * (k == n_on - 1)), fill=col)
        else: star(d, cx - (2 - k) * r * 2.3, cy, r)
def clock(d, cx, cy, r, frac, col=MID, hand=LIME):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=9)
    for k in range(12):
        a = k * math.pi / 6; d.line([(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82), (cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)], fill=col, width=5)
    a = -math.pi / 2 + frac * 2 * math.pi
    if frac > 0: d.pieslice([cx - r * 0.75, cy - r * 0.75, cx + r * 0.75, cy + r * 0.75], -90, -90 + frac * 360, fill=(214, 255, 0, 60))
    d.line([(cx, cy), (cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8)], fill=hand, width=9); d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=hand)
def ripple(d, x, y, t, col=LIME, n=3, maxr=240):
    for i in range(n):
        p = (t * 0.9 + i / n) % 1; r = 40 + p * maxr
        d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(255 * (1 - p)),), width=max(1, int(9 * (1 - p))))
def notif(lay, d, cx, cy, w, title, sub, a=1.0, sc=1.0):
    if a <= 0.02: return
    h = 150 * sc; x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], int(32 * sc), fill=(245, 247, 246, int(255 * a)))
    d.ellipse([x0 + w - 120 * sc, cy - 45 * sc, x0 + w - 30 * sc, cy + 45 * sc], fill=TEAL + (int(255 * a),))
    place(lay, T("R", int(56 * sc), LIME), x0 + w - 75 * sc, cy, alpha=a)
    place(lay, T(title, int(40 * sc), CHARCOAL), x0 + w / 2 - 50 * sc, cy - 28 * sc, alpha=a)
    place(lay, T(sub, int(28 * sc), (90, 100, 100), 500), x0 + w / 2 - 50 * sc, cy + 30 * sc, alpha=a)
def qr_stand(d, x, y, s=1.0):
    d.polygon([(x - 90 * s, y), (x + 90 * s, y), (x + 60 * s, y - 260 * s), (x - 60 * s, y - 260 * s)], fill=(30, 50, 50))
    d.rectangle([x - 55 * s, y - 230 * s, x + 55 * s, y - 120 * s], fill=LIGHT)
    rng = np.random.default_rng(3)
    c = 9; cs = 100 * s / c
    for i in range(c):
        for j in range(c):
            if rng.random() < 0.5 or (i < 3 and j < 3) or (i < 3 and j > 5) or (i > 5 and j < 3):
                d.rectangle([x - 50 * s + i * cs, y - 225 * s + j * cs, x - 50 * s + (i + 1) * cs, y - 225 * s + (j + 1) * cs], fill=SIL)
    d.rectangle([x - 55 * s, y - 110 * s, x + 55 * s, y - 85 * s], fill=LIME)
def bars(d, cx, cy, t, amp, col=MID, n=13, w=22):
    for k in range(n):
        h = amp * (0.3 + 0.7 * abs(math.sin(t * 9 + k * 1.7))) * (1 - abs(k - n // 2) / (n // 2 + 1))
        x = cx + (k - n // 2) * (w + 12); d.rounded_rectangle([x - w / 2, cy - h, x + w / 2, cy + h], w // 2, fill=col)
def apron(d, x, y, s=1.0, col=MID):
    d.line([(x, y - 40), (x, y)], fill=DIM, width=6); d.ellipse([x - 10, y - 50, x + 10, y - 30], fill=DIM)
    d.polygon([(x - 70 * s, y), (x + 70 * s, y), (x + 90 * s, y + 120 * s), (x + 110 * s, y + 420 * s), (x - 110 * s, y + 420 * s), (x - 90 * s, y + 120 * s)], fill=col)
    d.rectangle([x - 50 * s, y + 200 * s, x + 50 * s, y + 290 * s], outline=(30, 60, 60), width=5)
def wall_window(d): d.polygon([(640, 220), (960, 220), (1080, 1300), (520, 1300)], fill=(40, 90, 90, 70))

# ---------- r32 نجمة وحدة ----------
def r32_0(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1280, 1.0, screen=(235, 238, 237))
    d.ellipse([x1 - 110, y0 + 70, x1 - 30, y0 + 150], fill=(160, 170, 170)); txt(lay, "زبون", x1 - 190, y0 + 110, 40, CHARCOAL)
    on = 1 if t > 0.6 else 0
    stars(d, 540, y0 + 240, on, r=34, col=RED, pop=prog(t, 0.6, 0.9))
    for k in range(4): d.rounded_rectangle([x0 + 40, y0 + 330 + k * 60, x1 - 40 - (k == 3) * 140, y0 + 360 + k * 60], 12, fill=(200, 205, 205))
    if t > 1.2: txt(lay, "1.0", 540, y0 + 640, 110, RED, a=eo(prog(t, 1.2, 1.6)))
def r32_1(lay, d, u, t, D):
    counter(d, 1300)
    for j in range(4): person(d, 200 + j * 230, 1560 + (j % 2) * 40, 1.15, col=(14, 22, 23))
    person(d, 540, 1600, 1.4)
    m = int(min(20, t / (D * 0.8) * 20)); clock(d, 540, 1000, 120, m / 60 * 4 % 1 if m < 15 else (m / 60 * 4) % 1)
    place(lay, T(f"{m} دقيقة", 60, LIME), 540, 1185)
def r32_2(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1300, 1.0, screen=(14, 40, 40))
    if t > 0.25: ripple(d, 540, y0 + 140, t, n=2, maxr=200)
    notif(lay, d, 540, y0 + 140, 360, "طلبك جاهز!", "تفضّل استلمه", a=eo(prog(t, 0.1, 0.4)), sc=0.9)
    a = eo(prog(t, D * 0.45, D * 0.6))
    if a > 0:
        d.rounded_rectangle([x0 + 25, y0 + 300, x1 - 25, y0 + 560], 28, fill=(245, 247, 246, int(255 * a)))
        txt(lay, "قيّم تجربتك", 540, y0 + 360, 40, CHARCOAL, a=a)
        n = int(clamp((t - D * 0.6) / (D * 0.3)) * 5); stars(d, 540, y0 + 470, n, r=30, col=LIME)
R32 = [r32_0, r32_1, r32_2]

# ---------- r33 الباريستا ----------
def r33_0(lay, d, u, t, D):
    d.rectangle([0, 900, W, 1300], fill=(16, 34, 35)); wall_window(d)
    apron(d, 380, 960, 1.0, MID); d.rounded_rectangle([330, 1170, 430, 1210], 8, fill=LIME); txt(lay, "باريستا", 380, 1190, 22, CHARCOAL)
    d.ellipse([640, 980, 700, 1040], fill=DIM)  # empty hook
    counter(d, 1420)
    d.rectangle([760, 1100, 960, 1420], fill=(40, 90, 90)); d.rectangle([775, 1115, 945, 1420], fill=(170, 200, 190, int(120 + 80 * math.sin(t))))
def r33_1(lay, d, u, t, D):
    counter(d, 1400); person(d, 540, 1360, 1.5)
    bars(d, 540, 1020, t, 110 * (0.6 + 0.4 * math.sin(t * 5) ** 2), col=RED)
    names = ["أحمد!", "سارة!", "محمد!", "ليث!", "رهف!", "عمر!", "دانا!"]
    for k, nm in enumerate(names):
        p = ((t * 1.4 + k / 7) % 1); ang = k * 2.4
        x = 540 + math.cos(ang) * (150 + 300 * p); y = 1050 + math.sin(ang) * (120 + 200 * p) - 80 * p
        place(lay, T(nm, 50, (235, 235, 235)), x, y, 0.7 + 0.5 * p, alpha=(1 - p) * 0.9)
    n = int(min(100, t / (D * 0.85) * 100)); place(lay, T(f"{n} اسم", 90, LIME), 540, 1620)
def r33_2(lay, d, u, t, D):
    counter(d, 1400); person(d, 380, 1360, 1.5)
    d.rounded_rectangle([560, 1230, 820, 1400], 16, fill=(25, 25, 25), outline=(90, 110, 110), width=4)
    pr = (t % 1.2) < 0.25
    d.rounded_rectangle([600, 1265, 780, 1365], 14, fill=LIME if not pr else (180, 215, 0)); txt(lay, "جاهز", 690, 1315, 46, CHARCOAL)
    ripple(d, 690, 1315, t, maxr=320)
    d.line([(120, 1000), (960, 1000)], fill=LIME, width=4)  # flat = quiet
    txt(lay, "هدوء", 540, 940, 40, MID)
R33 = [r33_0, r33_1, r33_2]

# ---------- r34 لمين الدقايق ----------
def r34_0(lay, d, u, t, D):
    counter(d, 1150, col=(10, 18, 19))
    d.polygon([(560, 1100), (700, 1100), (900, 1500), (360, 1500)], fill=(120, 170, 200, 40))
    person(d, 540, 1560, 1.6)
    d.rounded_rectangle([590, 1250, 650, 1350], 10, fill=(170, 210, 240))
    clock(d, 880, 1000, 70, (t / D) * 0.3)
def r34_1(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1300, 1.0, screen=(245, 247, 246))
    d.rectangle([x0, y0, x1, y0 + 110], fill=(230, 230, 230)); txt(lay, "كافيه غيرك", 540, y0 + 60, 40, CHARCOAL)
    off = (t * 160) % 260
    for k in range(6):
        yy = y0 + 140 + k * 260 - off
        if y0 + 110 < yy < y1 - 40:
            d.rounded_rectangle([x0 + 25, yy, x1 - 25, min(y1 - 20, yy + 230)], 18, fill=(205 - k * 8, 170, 140 + k * 10))
    hx, hy = 540, 1350; p = prog(t, D * 0.4, D * 0.6)
    if p > 0:
        r = 60 * back(p); d.ellipse([hx - r, hy - r * 0.9, hx, hy + r * 0.1], fill=RED); d.ellipse([hx, hy - r * 0.9, hx + r, hy + r * 0.1], fill=RED)
        d.polygon([(hx - r, hy - r * 0.3), (hx + r, hy - r * 0.3), (hx, hy + r)], fill=RED)
def r34_2(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1300, 1.0, screen=(14, 40, 40))
    a = eo(prog(t, 0, 0.4))
    d.rectangle([x0, y0, x1, y0 + 220], fill=TEAL + (int(255 * a),))
    d.rounded_rectangle([490, y0 + 40, 590, y0 + 140], 22, fill=LIME); txt(lay, "R", 540, y0 + 90, 60, TEAL)
    txt(lay, "محلك", 540, y0 + 180, 44, WHITE, a=a)
    txt(lay, "طلبك رقم 27", 540, y0 + 280, 46, LIME, a=eo(prog(t, 0.3, 0.6)))
    b = eo(prog(t, 0.6, 1.0))
    d.rounded_rectangle([x0 + 25, y0 + 340, x1 - 25, y0 + 560], 22, fill=(214, 255, 0, int(230 * b)))
    txt(lay, "عرض اليوم", 540, y0 + 400, 40, CHARCOAL, a=b); txt(lay, "كرواسون مع قهوتك", 540, y0 + 470, 34, CHARCOAL, a=b)
    c = eo(prog(t, 1.1, 1.5))
    for k, s in enumerate(["المنيو", "تابعنا"]):
        xx = x0 + 105 + k * 190; d.rounded_rectangle([xx - 80, y0 + 600, xx + 80, y0 + 680], 20, outline=LIME + (int(255 * c),), width=4)
        txt(lay, s, xx, y0 + 640, 34, WHITE, a=c)
R34 = [r34_0, r34_1, r34_2]

# ---------- r35 كاسات بتبرد ----------
def night(d):
    d.rectangle([680, 920, 960, 1180], fill=(12, 26, 40)); d.ellipse([850, 960, 910, 1020], fill=(220, 225, 200))
def r35_0(lay, d, u, t, D):
    night(d); counter(d, 1350)
    for x in (430, 620):
        cup(d, x, 1350, 1.3, MID); steam(d, x, 1180, t, a=1 - u * 0.5)
    txt(lay, "11:30", 240, 1000, 48, DIM)
def r35_1(lay, d, u, t, D):
    counter(d, 1350); person(d, 250, 1320, 1.3)
    if (t % 1.0) < 0.7: d.rounded_rectangle([300, 960, 520, 1060], 30, fill=(235, 235, 235)); txt(lay, "سارة!", 410, 1010, 48, CHARCOAL)
    k = clamp(u * 1.3)
    col = tuple(int(MID[i] * (1 - k) + ICE[i] * k) for i in range(3))
    for x in (620, 800): cup(d, x, 1350, 1.3, col); steam(d, x, 1180, t, a=max(0, 0.5 - k))
def r35_2(lay, d, u, t, D):
    n = int(clamp(t / (D * 0.7)) * 60)
    for i in range(n):
        r, c = divmod(i, 10); cup(d, 140 + c * 89, 1060 + r * 120, 0.55, ICE)
    place(lay, T(f"{n} كاسة", 80, LIME), 540, 1720)
R35 = [r35_0, r35_1, r35_2]

# ---------- r36 محمد ومحمد ----------
def label(lay, d, x, y, s):
    d.rounded_rectangle([x - 70, y - 26, x + 70, y + 26], 10, fill=LIGHT); txt(lay, s, x, y, 32, CHARCOAL)
def r36_0(lay, d, u, t, D):
    counter(d, 1350); d.polygon([(380, 820), (700, 820), (900, 1350), (180, 1350)], fill=(200, 230, 210, 35))
    for x in (420, 660): cup(d, x, 1350, 1.6, MID); label(lay, d, x, 1250, "محمد")
def r36_1(lay, d, u, t, D):
    counter(d, 1350)
    p = eio(prog(t, 0.2, 1.2)); x = 420 + p * 380
    cup(d, x, 1350 - 60 * math.sin(p * math.pi), 1.3, MID); label(lay, d, x, 1265 - 60 * math.sin(p * math.pi), "محمد")
    cup(d, 660, 1350, 1.3, MID); label(lay, d, 660, 1265, "محمد")
    person(d, 880, 1580, 1.2, col=(4, 7, 8)); person(d, 240, 1580, 1.2, col=(4, 7, 8))
    if t > D * 0.5:
        a = eo(prog(t, D * 0.5, D * 0.65)); d.line([(150, 960), (330, 1140)], fill=RED + (int(255 * a),), width=16); d.line([(330, 960), (150, 1140)], fill=RED + (int(255 * a),), width=16)
        d.rounded_rectangle([170, 1180, 310, 1260], 24, fill=(235, 235, 235, int(255 * a))); txt(lay, "!!", 240, 1220, 50, RED, a=a)
def r36_2(lay, d, u, t, D):
    for k, (x, num) in enumerate(((330, "27"), (750, "28"))):
        x0, y0, x1, y1 = phone(lay, d, x, 1330, 0.55, screen=(14, 40, 40) if k else (20, 26, 28))
        txt(lay, f"#{num}", x, 1230, 70, LIME if k else DIM)
        if k:
            ripple(d, x, 1330, t, maxr=260); notif(lay, d, x, 1420, 200, "جاهز!", "طلب 28", a=eo(prog(t, 0.3, 0.6)), sc=0.7)
R36 = [r36_0, r36_1, r36_2]

# ---------- r37 7 دقايق قدام الحيط ----------
def r37_0(lay, d, u, t, D):
    d.rectangle([0, 860, W, 1500], fill=(24, 48, 48)); d.rectangle([0, 1500, W, 1560], fill=SIL)
    person(d, 540, 1700, 1.6)
    m = int(min(7, t / (D * 0.85) * 7)); clock(d, 540, 1050, 100, m / 60 * 6)
    place(lay, T(f"{m} دقايق", 50, LIME), 540, 1200)
def r37_1(lay, d, u, t, D):
    d.rectangle([0, 860, W, 1500], fill=(16, 32, 33))
    sp = eo(prog(t, 0.2, 0.8))
    d.polygon([(160, 860), (360, 860), (500, 1330), (40, 1330)], fill=(230, 220, 160, int(45 * sp)))
    d.rectangle([60, 1200, 480, 1340], fill=(30, 50, 50)); d.rectangle([60, 1340, 480, 1360], fill=SIL)
    for k in range(3):
        x = 120 + k * 135; d.rounded_rectangle([x, 1240, x + 100, 1330], 14, fill=(int(150 + 60 * sp), int(110 + 40 * sp), 90))
        d.rectangle([x, 1240, x + 100, 1262], fill=(240, 230, 220))
    person(d, 780, 1700, 1.6)  # facing away
    txt(lay, "؟", 270, 1100, 110, LIME, a=sp)
def r37_2(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1300, 1.0, screen=(245, 247, 246))
    d.rectangle([x0, y0, x1, y0 + 110], fill=TEAL); txt(lay, "المنيو", 540, y0 + 60, 42, WHITE)
    items = ["لاتيه", "كرواسون", "تشيز كيك", "براونيز"]
    for k, it in enumerate(items):
        yy = y0 + 150 + k * 150; d.rounded_rectangle([x0 + 25, yy, x1 - 25, yy + 125], 18, fill=(230, 233, 232))
        d.rounded_rectangle([x0 + 45, yy + 22, x0 + 125, yy + 102], 14, fill=(190, 150, 110) if k else (150, 110, 80))
        txt(lay, it, x1 - 120, yy + 62, 36, CHARCOAL)
        tap = k == 2 and t > D * 0.5
        d.ellipse([x0 + 150, yy + 37, x0 + 200, yy + 87], fill=LIME if tap else TEAL); txt(lay, "+", x0 + 175, yy + 60, 40, CHARCOAL if tap else WHITE)
    if t > D * 0.5:
        a = back(prog(t, D * 0.5, D * 0.65)); d.ellipse([x1 - 90, y0 + 25, x1 - 30, y0 + 85], fill=LIME); txt(lay, "1+", x1 - 60, y0 + 55, 30, CHARCOAL, sc=max(0.1, a))
R37 = [r37_0, r37_1, r37_2]

# ---------- r38 ما رح ينزلوا تطبيق ----------
def r38_0(lay, d, u, t, D):
    x0, y0, x1, y1 = phone(lay, d, 540, 1300, 1.0, screen=(245, 247, 246))
    d.rounded_rectangle([450, y0 + 120, 630, y0 + 300], 40, fill=(200, 205, 205))
    txt(lay, "جاري التنزيل…", 540, y0 + 380, 40, CHARCOAL)
    p = min(0.12, t / 4); d.rounded_rectangle([x0 + 50, y0 + 450, x1 - 50, y0 + 480], 15, fill=(215, 218, 218))
    d.rounded_rectangle([x1 - 50 - (x1 - x0 - 100) * p, y0 + 450, x1 - 50, y0 + 480], 15, fill=TEAL)
    txt(lay, "250 MB", 540, y0 + 530, 32, (120, 120, 120))
    if t > D * 0.55:
        a = eo(prog(t, D * 0.55, D * 0.75)); c = RED + (int(255 * a),)
        d.line([(380, 1150), (700, 1470)], fill=c, width=22); d.line([(700, 1150), (380, 1470)], fill=c, width=22)
def r38_1(lay, d, u, t, D):
    person(d, 540, 1620, 1.6, shrug=eo(prog(t, 0, 0.4)))
    p = eo(prog(t, 0.2, 0.8)); pts = [(420, 1000), (500, 1080), (680, 900)]
    seg = [pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * min(1, p * 2), pts[0][1] + (pts[1][1] - pts[0][1]) * min(1, p * 2))]
    if p > 0.5: seg += [(pts[1][0] + (pts[2][0] - pts[1][0]) * (p * 2 - 1), pts[1][1] + (pts[2][1] - pts[1][1]) * (p * 2 - 1))]
    d.line(seg, fill=LIME, width=24, joint="curve")
def r38_2(lay, d, u, t, D):
    counter(d, 1450); qr_stand(d, 380, 1450, 1.5)
    p = eio(prog(t, 0, 0.8)); px = 900 - 220 * p
    x0, y0, x1, y1 = phone(lay, d, px, 1180, 0.42, screen=(14, 40, 40))
    if 0.8 < t < 1.4: yy = y0 + (t - 0.8) / 0.6 * (y1 - y0); d.line([(x0, yy), (x1, yy)], fill=LIME, width=4)
    if t > D * 0.45:
        notif(lay, d, 540, 960, 520, "طلبك جاهز!", "بلا تطبيق، بلا انتظار", a=eo(prog(t, D * 0.45, D * 0.6)))
        ripple(d, 680, 1180, t, maxr=200)
R38 = [r38_0, r38_1, r38_2]

# ---------- r39 شو بدك عشان تبلش ----------
def r39_0(lay, d, u, t, D):
    counter(d, 1400); person(d, 540, 1360, 1.5)
    a = eo(prog(t, 0.2, 0.7)); place(lay, T("؟", 260, LIME), 540, 1000 - 20 * math.sin(t * 3), alpha=a)
def r39_1(lay, d, u, t, D):
    counter(d, 1400)
    a = back(prog(t, 0.0, 0.5));
    if a > 0.05: qr_stand(d, 330, 1400, 1.5 * a)
    b = back(prog(t, D * 0.45, D * 0.7))
    if b > 0.5:
        cx, cy = 760, 1250; w, h = 280 * b, 190 * b
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], 18, fill=(25, 25, 25), outline=(90, 110, 110), width=4)
        pr = t > D * 0.8
        d.rounded_rectangle([cx - w / 2 + 30, cy - h / 2 + 35, cx + w / 2 - 30, cy + h / 2 - 35], 14, fill=(180, 215, 0) if pr else LIME)
        txt(lay, "جاهز", cx, cy, int(48 * b), CHARCOAL)
        if pr: ripple(d, cx, cy, t, maxr=260)
    txt(lay, "1", 330, 980, 70, LIME, a=eo(prog(t, 0.2, 0.5))); txt(lay, "2", 760, 980, 70, LIME, a=eo(prog(t, D * 0.5, D * 0.7)))
def r39_2(lay, d, u, t, D):
    counter(d, 1400)
    p = eio(prog(t, 0, D * 0.6)); x = 960 - 380 * p
    person(d, x, 1560, 1.3, col=(4, 7, 8))
    if p < 0.95: cup(d, 540, 1400, 1.3, MID)
    else: cup(d, x - 70, 1420, 1.1, MID)
    ripple(d, x + 50, 1330, t, maxr=200)
    d.line([(120, 1000), (960, 1000)], fill=LIME, width=4); txt(lay, "ولا صرخة", 540, 940, 40, MID)
R39 = [r39_0, r39_1, r39_2]

r32_review, r33_barista, r34_insta, r35_cold, r36_mohammad, r37_menu, r38_noapp, r39_start = R32, R33, R34, R35, R36, R37, R38, R39
