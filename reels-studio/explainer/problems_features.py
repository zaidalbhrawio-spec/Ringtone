"""Detailed owner explainer: problems -> رنّة solution -> features beyond a pager (order number + venue ad, menu,
social links, Google review) -> fits any venue -> free-trial CTA. 9:16, ~50 s, ElevenLabs Allan v3 VO in /tmp/ex2/v0..v10.wav."""
import os, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "styles"))
from b8_common import *
from style1_kinetic import LOGO as LOGO_LIGHT

VO = "/tmp/ex2"; NV = 11
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
vo = [rd(f"{VO}/v{i}.wav") for i in range(NV)]
GAP = 0.35
T = [0.4]
for v in vo[:-1]: T.append(T[-1] + len(v) / SR + GAP)
DUR = T[-1] + len(vo[-1]) / SR + 2.3
B = [T[i] - 0.18 for i in range(NV)] + [DUR]
B[0] = 0
WIPES = [1, 3, 4, 5, 9, 10]          # scene changes with a lime wipe (5..8 is one continuous phone scene)
RED = (230, 72, 60)

CAP = ["", "الموظف بيصرّخ بأسامي الزباين، والكاونتر دايماً زحمة",
       "والزبون كل شوي بيسأل: طلبي جهز؟ ولمّا يطلع… بينسى محلّك",
       "الزبون بيمسح الكود، الموظف بيكبس «جاهز»، وبيوصله إشعار",
       "", "بيطلعله رقم طلبه، ومعه إعلان إلك: عرض اليوم أو منتج جديد",
       "وبيقدر يتصفّح المنيو تاعتك وهو بستنّى",
       "وبيلاقي حساباتك على السوشال ميديا، وبكبسة بيتابعك",
       "وزر تقييم Google الخاص بمحلّك… تقييمات أكثر وزباين جداد",
       "", ""]

def ltr_sprite(s, size, color, w=900):
    f = ImageFont.truetype(f"{HERE}/fonts/Tajawal-{w}.ttf", size * 2)
    bb = ImageDraw.Draw(Image.new("RGBA", (9, 9))).textbbox((0, 0), s, font=f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), s, font=f, fill=color)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def check(c, x, y, r, bg=LIME, fg=TEAL):
    c.circle(x, y, r, fill=bg)
    c.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], fg, r * 0.22)

def cross(c, x, y, r, bg=RED, fg=WHITE):
    c.circle(x, y, r, fill=bg)
    k = r * 0.38
    c.line([(x - k, y - k), (x + k, y + k)], fg, r * 0.22); c.line([(x + k, y - k), (x - k, y + k)], fg, r * 0.22)

def star(c, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.poly(pts, fill=col)

def header(c, badge, title, u, dark=False, badge_bg=LIME, badge_fg=TEAL):
    q = back(prog(u, 0, 0.45)); a = eo(prog(u, 0.1, 0.5))
    fg = WHITE if dark else TEAL
    if badge and q > 0.01:
        c.pill_text(W / 2, 250, badge, 44 * q + 1, badge_fg, badge_bg)
    c.text(W / 2, 380 + (1 - a) * 40, title, 72, mix(c.bg, fg, a), 900)

def finger(c, x, y, s=1.0):
    c.rect(x - 32 * s, y, 64 * s, 190 * s, SKIN[1], r=30 * s)
    c.rect(x - 70 * s, y + 120 * s, 150 * s, 200 * s, SKIN[1], r=60 * s)
    c.rect(x - 22 * s, y + 10 * s, 44 * s, 40 * s, mix(SKIN[1], WHITE, 0.35), r=14 * s)

# ---------------- scenes ----------------
H0A = text_sprite("صاحب كافيه، مطعم، أو عيادة؟", 74, WHITE)
H0B = text_sprite("أكيد بتعرف هالمشاكل…", 82, LIME)
def s0(t, u):
    c = C(TEAL)
    for i in range(3):
        p = (u * 0.5 + i / 3) % 1
        c.circle(W / 2, 1050, 120 + p * 650, outline=mix(TEAL_G, TEAL, p), width=8 * (1 - p) + 1)
    # three warning badges
    for k in range(3):
        q = back(prog(u, 1.4 + k * 0.25, 1.8 + k * 0.25))
        if q > 0.01:
            x = W / 2 + (1 - k) * 250; c.circle(x, 1050, 90 * q, fill=RED)
            c.text(x, 1058, "!", int(110 * q) + 1, WHITE, 900)
    im = c.frame().convert("RGBA")
    a = eo(prog(u, 0.1, 0.5)); place(im, H0A, W / 2, 400 + (1 - a) * 40, alpha=a)
    q = back(prog(u, 0.9, 1.4)); place(im, H0B, W / 2, 580, max(0.01, q))
    return im

def s1(t, u):
    c = C(LIGHT)
    header(c, "المشكلة 1", "صريخ وزحمة عالكاونتر", u, badge_bg=RED, badge_fg=WHITE)
    # counter
    c.rect(80, 1180, 920, 60, TEAL_G, r=12); c.rect(110, 1240, 860, 160, TEAL, r=0)
    # crowd in front (backs)
    for i, (x, sh) in enumerate([(200, CLAY), (420, TEAL_G), (640, (120, 90, 150)), (860, (200, 120, 80))]):
        bob = math.sin(u * 6 + i) * 6
        c.rect(x - 85, 1050 + bob, 170, 260, sh, r=60); c.circle(x, 990 + bob, 66, fill=SKIN[i % 4])
        c.ellipse(x, 950 + bob, 66, 40, fill=CHAR)
    # staff shouting behind? -> staff head above counter at top, big bubbles
    names = ["أبو أحمددد!!", "طلب 27!!", "لاتيه مين؟!"]
    for k, nm in enumerate(names):
        q = back(prog(u, 0.4 + k * 0.9, 0.75 + k * 0.9))
        if q > 0.01:
            x = [300, 760, 520][k]; y = [620, 700, 820][k]
            shake = math.sin(u * 50 + k) * 4
            c.bubble(x + shake, y, nm, 54, WHITE, RED, tail=(0, 1), sc=q)
    return c.frame().convert("RGBA")

def s2(t, u):
    c = C(LIGHT)
    header(c, "المشكلة 2", "«طلبي جهز؟»… وبينساك", u, badge_bg=RED, badge_fg=WHITE)
    leave = eo(prog(u, 2.8, 4.2))
    x = lerp(540, 1250, leave)
    hx, hy = person(c, x, 1380, 1.15, shirt=TEAL_G, skin=SKIN[2], face="flat" if leave < 0.1 else "sad", look=1 if leave > 0 else 0)
    for k in range(3):
        q = back(prog(u, 0.4 + k * 0.7, 0.7 + k * 0.7)) * (1 - prog(u, 2.6, 2.9))
        if q > 0.01:
            c.bubble([330, 760, 400][k], [620, 700, 800][k], "طلبي جهز؟", 50, CHAR, WHITE, tail=(0, 1), sc=q)
    a = eo(prog(u, 3.2, 3.6))
    if a > 0:
        cross(c, W / 2, 900, 80 * back(prog(u, 3.2, 3.6)) + 1)
        c.text(W / 2, 1040, "لا متابعة، لا تقييم، لا رجعة", 50, mix(LIGHT, RED, a), 900)
    return c.frame().convert("RGBA")

def s3(t, u):
    c = C(TEAL)
    header(c, "الحل", "رنّة", u, dark=True)
    rows = [("الزبون بيمسح الكود", 0.4), ("الموظف بيكبس «جاهز»", 2.2), ("بيوصله إشعار على تلفونه", 4.0)]
    for i, (s, t0) in enumerate(rows):
        q = eo(prog(u, t0, t0 + 0.5))
        if q <= 0: continue
        y = 620 + i * 230; dx = lerp(W + 300, 0, q)
        c.rect(110 + dx, y - 90, 860, 180, WHITE, r=44)
        c.circle(880 + dx, y, 62, fill=LIME); c.text(880 + dx, y + 6, str(i + 1), 64, TEAL, 900)
        c.text(800 + dx, y + 4, s, 44, TEAL, 900, anchor="rm")
        # mini icon on left
        ix = 210 + dx
        if i == 0:
            c.rect(ix - 50, y - 60, 100, 120, LIGHT, r=10)
            rng = np.random.RandomState(3)
            for a_ in range(6):
                for b_ in range(6):
                    if rng.rand() < 0.5 or (a_ < 2 and b_ < 2): c.rect(ix - 42 + a_ * 14, y - 50 + b_ * 14, 14, 14, CHAR)
        elif i == 1:
            pr = u > t0 + 1.0
            c.rect(ix - 70, y - 32, 140, 64, LIME if pr else TEAL, r=32); c.text(ix, y + 3, "جاهز", 34, TEAL if pr else WHITE, 900)
        else:
            c.rect(ix - 40, y - 72, 80, 144, CHAR, r=16); c.rect(ix - 32, y - 62, 64, 124, LIME if (u * 4) % 1 > 0.5 else LIGHT, r=10)
    return c.frame().convert("RGBA")

S4A = text_sprite("بس رنّة…", 96, TEAL)
S4B = text_sprite("مش بس جهاز نداء!", 112, TEAL)
S4C = text_sprite("شوف شو بيشوف زبونك لمّا يمسح الكود", 48, TEAL_G)
def s4(t, u):
    im = Image.new("RGBA", (W, H), LIME + (255,))
    d = ImageDraw.Draw(im)
    a = eo(prog(u, 0.05, 0.4)); place(im, S4A, W / 2, 560 + (1 - a) * 40, alpha=a)
    q = back(prog(u, 0.7, 1.1)); place(im, S4B, W / 2, 740, max(0.01, q), rot=-3 * q)
    a = eo(prog(u, 1.6, 2.0)); place(im, S4C, W / 2, 920, alpha=a)
    # pager icon struck through
    qq = back(prog(u, 0.3, 0.7))
    if qq > 0.01:
        cx, cy = W / 2, 1180
        d.rounded_rectangle([cx - 80 * qq, cy - 110 * qq, cx + 80 * qq, cy + 110 * qq], 30 * qq, fill=TEAL)
        d.ellipse([cx - 40 * qq, cy - 70 * qq, cx + 40 * qq, cy + 10 * qq], fill=LIME)
        s = eo(prog(u, 1.0, 1.4))
        if s > 0: d.line([(cx - 150, cy + 150), (cx - 150 + 300 * s, cy + 150 - 300 * s)], fill=RED, width=22)
    return im

# --- customer page inside a big phone (scenes 5..8) ---
PX, PY, PS = W / 2, 880, 1.7
TITLES = {5: ("1", "رقم الطلب + إعلانك"), 6: ("2", "المنيو تاعتك"), 7: ("3", "حساباتك على السوشال"), 8: ("4", "تقييم Google لمحلّك")}
def glow(c, x, y, w, h, u, r=24):
    p = (u * 1.2) % 1
    c.rect(x - 10 - p * 10, y - 10 - p * 10, w + 20 + p * 20, h + 20 + p * 20, None, r=r + 10, outline=mix(LIME, WHITE, p), width=8 * (1 - p) + 2)

def page(c, t, i, u):
    sw = 300 * PS; sh = 600 * PS
    x0 = PX - sw / 2 + 21 * PS + 6; x1 = PX + sw / 2 - 21 * PS - 6; top = PY - sh / 2 + 21 * PS
    ww = x1 - x0; cx = (x0 + x1) / 2
    def rev(k):        # reveal progress of element group k (5..8)
        if i > k: return 1.0
        if i == k: return back(prog(u, 0.25, 0.7))
        return 0.0
    # venue header
    c.rect(x0 - 6, top, ww + 12, 120, TEAL, r=30); c.rect(x0 - 6, top + 60, ww + 12, 60, TEAL)
    c.circle(x1 - 50, top + 72, 34, fill=LIME); c.text(x1 - 50, top + 78, "ي", 40, TEAL, 900)
    c.text(x1 - 100, top + 74, "كافيه الياسمين", 40, WHITE, 900, anchor="rm")
    y = top + 140
    # order number
    q = rev(5)
    if q > 0.01:
        c.rect(x0, y, ww, 110 * q, LIGHT, r=24)
        if q > 0.6:
            c.text(x1 - 30, y + 42, "طلبك رقم 27", 44, TEAL, 900, anchor="rm")
            c.text(x1 - 30, y + 84, "رح نرنّلك لمّا يجهز", 28, TEAL_G, 800, anchor="rm")
            c.circle(x0 + 60, y + 60, 16 + 6 * math.sin(u * 6), fill=LIME)
    y += 130
    # ad banner
    if q > 0.01:
        bh = 200 * q
        c.rect(x0, y, ww, bh, LIME, r=26)
        if q > 0.6:
            c.pill_text(x1 - 95, y + 42, "إعلان", 26, LIME, TEAL, padx=20, pady=10)
            c.text(x1 - 30, y + 100, "عرض اليوم", 48, TEAL, 900, anchor="rm")
            c.text(x1 - 30, y + 155, "لاتيه + كوكيز 2.5 JD", 28, TEAL, 800, anchor="rm")
            cup(c, x0 + 60, y + 180, 0.5, color=TEAL, steam=0.7, t=t)
        if i == 5 and u > 0.8: glow(c, x0, top + 140, ww, 330, u)
    y += 225
    # menu button
    q = rev(6)
    if q > 0.01:
        c.rect(cx - ww / 2 * q, y, ww * q, 96, TEAL, r=48)
        if q > 0.6: c.text(cx, y + 54, "تصفّح المنيو", 42, WHITE, 900)
        if i == 6 and u > 0.6:
            glow(c, x0, y, ww, 100, u, 50)
            # menu sheet peeks
            m = eo(prog(u, 0.9, 1.4)) * (1 - eo(prog(u, 2.3, 2.6)))
            if m > 0.01:
                my = PY + sh / 2 - 30 - 470 * m
                c.rect(x0 - 6, my, ww + 12, 470, WHITE, r=30, outline=TEAL, width=3)
                for k, (nm, pr) in enumerate([("إسبريسو", "1.5"), ("لاتيه", "2.25"), ("موكا", "2.75"), ("كرواسون", "1.75")]):
                    yy = my + 70 + k * 95
                    c.text(x1 - 30, yy, nm, 40, CHAR, 900, anchor="rm"); c.text(x0 + 30, yy, pr + " JD", 34, TEAL, 900, anchor="lm")
                    c.line([(x0 + 20, yy + 45), (x1 - 20, yy + 45)], LIGHT, 3)
    y += 122
    # socials
    q = rev(7)
    if q > 0.01:
        for k in range(3):
            sx = cx + (k - 1) * 130; qk = back(prog(q, k * 0.2, 0.6 + k * 0.2)) if i == 7 else 1
            r = 48 * qk
            if r < 1: continue
            if k == 0:   # instagram-like
                c.rect(sx - r, y + 50 - r, 2 * r, 2 * r, (214, 41, 118), r=r * 0.45)
                c.rect(sx - r * 0.55, y + 50 - r * 0.55, r * 1.1, r * 1.1, None, r=r * 0.3, outline=WHITE, width=r * 0.12)
                c.circle(sx, y + 50, r * 0.25, outline=WHITE, width=r * 0.12); c.circle(sx + r * 0.32, y + 50 - r * 0.32, r * 0.07, fill=WHITE)
            elif k == 1: # tiktok-like
                c.circle(sx, y + 50, r, fill=CHAR); c.text(sx, y + 52, "TikTok", 18 * qk + 1, WHITE, 900)
            else:        # facebook-like
                c.circle(sx, y + 50, r, fill=(24, 119, 242)); c.text(sx + 2, y + 58, "f", int(64 * qk) + 1, WHITE, 900)
        if i == 7 and u > 0.8:
            glow(c, x0, y - 5, ww, 110, u, 50)
            f = eo(prog(u, 1.4, 1.9))
            if f > 0: c.pill_text(cx - 130, y - 6, "+1 متابع", 34, TEAL, LIME, padx=24, pady=12)
    y += 128
    # google review
    q = rev(8)
    if q > 0.01:
        c.rect(cx - ww / 2 * q, y, ww * q, 130, WHITE, r=30, outline=(220, 224, 222), width=3)
        if q > 0.6:
            c.text(x1 - 30, y + 42, "قيّمنا على Google", 34, CHAR, 900, anchor="rm")
            for k in range(5):
                fill = eo(prog(u, 1.2 + k * 0.18, 1.4 + k * 0.18)) if i == 8 else 1
                star(c, x1 - 50 - k * 62, y + 95, 24, mix((215, 215, 215), (251, 188, 5), fill))
            c.circle(x0 + 60, y + 65, 38, fill=WHITE, outline=(66, 133, 244), width=8); c.text(x0 + 60, y + 70, "G", 44, (66, 133, 244), 900)
        if i == 8 and u > 0.6: glow(c, x0, y, ww, 130, u, 30)

def sphone(t, u, i):
    c = C(LIGHT)
    n, title = TITLES[i]
    a = eo(prog(u, 0.0, 0.35))
    c.pill_text(W / 2, 200, "ميزة " + n, 40, TEAL, LIME)
    c.text(W / 2, 300 + (1 - a) * 30, title, 66, mix(LIGHT, TEAL, a), 900)
    # phone slides up at the very start of scene 5
    rise = eo(prog(t, B[5], B[5] + 0.6))
    global PY
    PY = 880 + (1 - rise) * 1000
    phone(c, PX, PY, PS, WHITE)
    page(c, t, i, u)
    return c.frame().convert("RGBA")

def s9(t, u):
    c = C(TEAL)
    a = eo(prog(u, 0, 0.4))
    c.text(W / 2, 330 + (1 - a) * 30, "رنّة بتناسب أي منشأة", 70, mix(TEAL, WHITE, a), 900)
    tiles = ["كافيه", "مطعم", "عيادة", "أي منشأة"]
    for k, nm in enumerate(tiles):
        q = back(prog(u, 0.3 + k * 0.5, 0.7 + k * 0.5))
        if q < 0.01: continue
        x = W / 2 + (200 if k % 2 == 0 else -200); y = 720 + (k // 2) * 400
        c.rect(x - 180 * q, y - 170 * q, 360 * q, 340 * q, WHITE, r=40 * q)
        if q > 0.7:
            ix, iy = x, y - 40
            if k == 0: cup(c, ix, iy + 70, 0.5, color=TEAL, steam=0.6, t=t)
            elif k == 1:
                c.circle(ix, iy, 70, fill=LIGHT, outline=TEAL, width=8); c.circle(ix, iy, 40, outline=TEAL_G, width=4)
                c.rect(ix - 110, iy - 60, 10, 120, TEAL, r=5); c.rect(ix + 100, iy - 60, 10, 120, TEAL, r=5)
            elif k == 2:
                c.rect(ix - 22, iy - 70, 44, 140, RED, r=8); c.rect(ix - 70, iy - 22, 140, 44, RED, r=8)
            else:
                c.rect(ix - 80, iy - 30, 160, 100, TEAL_G, r=6)
                for j in range(4): c.rect(ix - 90 + j * 45, iy - 70, 45, 40, LIME if j % 2 == 0 else TEAL, r=4)
                c.rect(ix - 20, iy + 20, 40, 50, LIGHT)
            c.text(x, y + 110, nm, 50, TEAL, 900)
    return c.frame().convert("RGBA")

E1 = text_sprite("جرّبها ببلاش بمحلّك", 92, LIME)
E2 = text_sprite("راسلنا عالواتساب", 54, LIGHT)
NUM = ltr_sprite("+962 79 636 5158", 64, TEAL)
WA = ltr_sprite("wa.me/962796365158", 40, LIGHT, w=500)
def s10(t, u):
    im = Image.new("RGBA", (W, H), TEAL + (255,)); d = ImageDraw.Draw(im); y0 = 470
    for i in range(3):
        p = (u * 0.9 + i / 3) % 1; r = 80 + p * 300
        d.ellipse([W / 2 - r, y0 - r, W / 2 + r, y0 + r], outline=mix(LIME, TEAL, p), width=int(10 * (1 - p)) + 1)
    place(im, LOGO_LIGHT, W / 2, y0 + 60, max(0.01, back(prog(u, 0, 0.35))))
    a = eo(prog(u, 0.3, 0.6)); place(im, E1, W / 2, 960 + (1 - a) * 50, alpha=a)
    a = eo(prog(u, 0.7, 1.0)); place(im, E2, W / 2, 1080, alpha=a)
    q = back(prog(u, 1.0, 1.4))
    if q > 0.01:
        pw, ph = (NUM.width + 90) * q, 120 * q
        d.rounded_rectangle([W / 2 - pw / 2, 1210 - ph / 2, W / 2 + pw / 2, 1210 + ph / 2], radius=ph / 2, fill=LIME)
        place(im, NUM, W / 2, 1212, q)
    place(im, WA, W / 2, 1330, alpha=eo(prog(u, 1.4, 1.8)))
    return im

def scene(i, t, u):
    if 5 <= i <= 8: return sphone(t, u, i)
    return [s0, s1, s2, s3, s4, None, None, None, None, s9, s10][i](t, u)

def frame(t):
    i = max(k for k in range(NV) if t >= B[k])
    u = t - B[i]
    im = scene(i, t, u)
    if CAP[i]: say(im, t, B[i] + 0.2, B[i + 1] - 0.05, CAP[i], y=1500, size=54)
    for k in WIPES:
        p = prog(t, B[k] - 0.18, B[k] + 0.18)
        if 0 < p < 1:
            h = int(H * math.sin(math.pi * p)); y = 0 if p < 0.5 else H - h
            im.paste(Image.new("RGBA", (W, h), LIME + (255,)), (0, y))
    return grain(im, 5, t)

def audio():
    b = bed(DUR, bpm=100, amp=0.2)
    tt = np.arange(len(b)) / SR
    b *= np.clip(np.minimum(tt / 0.5, (DUR + 0.5 - tt) / 1.5), 0, 1)
    for k in WIPES: add(b, whoosh(0.5, 0.12), B[k] - 0.25)
    for k in range(3): add(b, pop(0.25), B[1] + 0.4 + k * 0.9)
    for k in range(3): add(b, pop(0.2), B[2] + 0.4 + k * 0.7)
    add(b, tick(0.35), B[3] + 3.2); add(b, chime(0.45), B[3] + 4.1)
    for k in (6, 7, 8): add(b, pop(0.25), B[k] + 0.3)
    add(b, chime(0.4), B[5] + 0.3)
    for k in range(4): add(b, pop(0.2), B[9] + 0.3 + k * 0.5)
    add(b, chime(0.4), B[10] + 0.1)
    for i, v in enumerate(vo): add(b, v * 1.6, T[i])
    return b

if __name__ == "__main__":
    print("DUR", round(DUR, 2), "B", [round(x, 2) for x in B])
    main("problems_features", DUR, frame, audio)
