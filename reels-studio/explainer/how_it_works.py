"""«كيف بتشتغل رنّة» explainer for venue owners (9:16, ~30 s, Arabic VO by ElevenLabs Allan v3).
VO wavs expected in /tmp/ex/v0..v5.wav (make with tts_eleven.py). Usage: python3 how_it_works.py [t1 t2 ...]"""
import os, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "styles"))
from b8_common import *
from style1_kinetic import LOGO as LOGO_LIGHT

VO = "/tmp/ex"
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
vo = [rd(f"{VO}/v{i}.wav") for i in range(6)]
GAP = 0.4
T = [0.4]
for v in vo[:-1]: T.append(T[-1] + len(v) / SR + GAP)
END = T[5] + len(vo[5]) / SR
DUR = END + 2.2
B = [T[i] - 0.2 for i in range(6)] + [DUR]          # scene boundaries

CAP = ["", "الزبون بيطلب وبيمسح كود QR عالكاونتر بدون أي تطبيق",
       "لمّا الطلب يجهز الموظف بيكبس «جاهز» عالتابلت",
       "بيوصل الزبون إشعار على تلفونه فوراً… طلبك جاهز!",
       "لا صريخ، ولا زحمة عالكاونتر… وزباينك مرتاحين", ""]

def ltr_sprite(s, size, color, w=900):
    f = ImageFont.truetype(f"{HERE}/fonts/Tajawal-{w}.ttf", size * 2)
    bb = ImageDraw.Draw(Image.new("RGBA", (9, 9))).textbbox((0, 0), s, font=f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), s, font=f, fill=color)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def check(c, x, y, r, bg=LIME, fg=TEAL):
    c.circle(x, y, r, fill=bg)
    c.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], fg, r * 0.22)

def header(c, n, title, u, dark=False):
    """Step badge + heading high in the frame."""
    q = back(prog(u, 0, 0.45)); a = eo(prog(u, 0.1, 0.5))
    fg = WHITE if dark else TEAL
    if q > 0.01:
        c.circle(W / 2, 250, 62 * q, fill=LIME)
        c.text(W / 2, 256, str(n), int(78 * q) + 1, TEAL, 900)
    c.text(W / 2, 390 + (1 - a) * 40, title, 72, mix(c.bg, fg, a), 900)

def finger(c, x, y, s=1.0):
    c.rect(x - 32 * s, y, 64 * s, 190 * s, SKIN[1], r=30 * s)
    c.rect(x - 70 * s, y + 120 * s, 150 * s, 200 * s, SKIN[1], r=60 * s)
    c.rect(x - 22 * s, y + 10 * s, 44 * s, 40 * s, mix(SKIN[1], WHITE, 0.35), r=14 * s)

# ---------------- scenes ----------------
def s0(t, u):
    im = Image.new("RGBA", (W, H), TEAL + (255,))
    d = ImageDraw.Draw(im)
    for i in range(3):
        p = (u * 0.5 + i / 3) % 1; r = 120 + p * 700
        d.ellipse([W / 2 - r, 1150 - r, W / 2 + r, 1150 + r], outline=mix(TEAL_G, TEAL, p), width=int(8 * (1 - p)) + 1)
    a = eo(prog(u, 0.1, 0.5))
    place(im, S0A, W / 2, 380 + (1 - a) * 40, alpha=a)
    q = back(prog(u, 1.4, 1.9))
    place(im, S0B, W / 2, 560, max(0.01, q))
    for k in range(3):
        qk = back(prog(u, 3.0 + k * 0.35, 3.45 + k * 0.35))
        if qk > 0.01:
            x = W / 2 + (1 - k) * 260
            d.ellipse([x - 95 * qk, 1000 - 95 * qk, x + 95 * qk, 1000 + 95 * qk], fill=LIME)
            place(im, DIG[k + 1], x, 1006, qk)
            place(im, SUB[k], x, 1160, alpha=eo(prog(u, 3.2 + k * 0.35, 3.6 + k * 0.35)))
    return im

S0A = text_sprite("صاحب كافيه أو مطعم؟", 80, WHITE)
S0B = text_sprite("كيف بتشتغل رنّة؟", 112, LIME)
DIG = {k: ltr_sprite(str(k), 110, TEAL) for k in (1, 2, 3)}
SUB = [text_sprite(s, 44, LIGHT, w=800) for s in ("مسح", "جاهز", "إشعار")]

def s1(t, u):
    c = C(LIGHT)
    header(c, 1, "الزبون بيمسح الكود", u)
    pa = eo(prog(u, 0.6, 1.0))
    if pa > 0: c.pill_text(W / 2, 520, "بدون تحميل أي تطبيق", 46, mix(LIGHT, TEAL, pa), mix(LIGHT, LIME, pa))
    qr(c, 330, 1240, 1.55)
    px = lerp(1250, 720, eo(prog(u, 0.5, 1.3))); py = 900
    phone(c, px, py, 1.0, WHITE)
    scanned = u > 2.6
    if not scanned:
        # viewfinder corners + scan line
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = px + sx * 95, py + sy * 95 - 40
                c.line([(cx, cy - sy * 40), (cx, cy), (cx - sx * 40, cy)], TEAL, 8)
        ly = py - 40 + math.sin(u * 5) * 85
        c.rect(px - 100, ly - 3, 200, 6, LIME)
        c.text(px, py + 150, "وجّه الكاميرا", 30, TEAL_G, 800)
    else:
        q = back(prog(u, 2.6, 3.0))
        check(c, px, py - 90, 70 * q + 1)
        a = eo(prog(u, 2.8, 3.2))
        c.text(px, py + 40, "تم!", 52, mix(WHITE, TEAL, a), 900)
        c.text(px, py + 110, "طلبك رقم 27", 34, mix(WHITE, CHAR, a), 800)
        c.text(px, py + 165, "رح نرنّلك لمّا يجهز", 30, mix(WHITE, TEAL_G, a), 500)
    return c.frame().convert("RGBA")

ROWS = [("طلب 25", "قيد التحضير"), ("طلب 26", "قيد التحضير"), ("طلب 27", "قيد التحضير")]
def s2(t, u):
    c = C(LIGHT)
    header(c, 2, "الموظف بيكبس «جاهز»", u)
    a = eo(prog(u, 0.3, 0.8)); ty = 940 + (1 - a) * 120
    c.rect(110, ty - 330, 860, 600, CHAR, r=44)
    c.rect(132, ty - 308, 816, 556, WHITE, r=28)
    c.rect(132, ty - 308, 816, 90, TEAL, r=28); c.rect(132, ty - 250, 816, 32, TEAL)
    c.img("icon", 880, ty - 263, 56)
    c.text(830, ty - 263, "الطلبات", 40, WHITE, 900, anchor="rm")
    tap = 2.3; pressed = u > tap
    for i, (nm, st) in enumerate(ROWS):
        ry = ty - 150 + i * 140
        c.rect(160, ry - 55, 760, 110, LIGHT, r=22)
        c.text(880, ry, nm, 44, CHAR, 900, anchor="rm")
        last = i == 2
        ready = last and pressed
        c.text(640, ry, "جاهز للاستلام" if ready else st, 32, TEAL if ready else (120, 120, 120), 800, anchor="rm")
        bq = 1 - 0.12 * math.sin(math.pi * prog(u, tap - 0.1, tap + 0.15)) if last else 1
        bw, bh = 200 * bq, 74 * bq
        c.rect(290 - bw / 2, ry - bh / 2, bw, bh, LIME if ready else TEAL, r=bh / 2)
        c.text(290, ry + 3, "جاهز", 36 * bq, TEAL if ready else WHITE, 900)
        if last and pressed:
            p = prog(u, tap, tap + 0.7)
            if p < 1: c.circle(290, ry, 60 + p * 160, outline=mix(LIME, WHITE, p), width=10 * (1 - p) + 1)
    # finger comes in and taps
    fx = 290; fy0 = ty - 150 + 280 + 10
    fy = lerp(1700, fy0, eo(prog(u, 1.2, 2.2))) + 14 * math.sin(math.pi * prog(u, 2.2, 2.45))
    if u > tap + 0.6: fy = lerp(fy0, 1800, eo(prog(u, tap + 0.6, tap + 1.3)))
    finger(c, fx + 20, fy, 1.0)
    return c.frame().convert("RGBA")

def s3(t, u):
    c = C(TEAL)
    header(c, 3, "الزبون بيوصله إشعار", u, dark=True)
    hit = 1.0
    if u > hit: rings(c, W / 2, 900, u, LIME, 3, 420, 10)
    shake = math.sin(u * 60) * 10 * (1 - prog(u, hit, hit + 0.9)) if u > hit else 0
    phone(c, W / 2 + shake, 960, 1.15, (20, 40, 40), lit=1.0 if u > hit else 0)
    c.text(W / 2 + shake, 760, "12:45", 70, mix((20, 40, 40), WHITE, 0.8), 500)
    q = back(prog(u, hit, hit + 0.45))
    if q > 0.01:
        notif(c, W / 2 + shake, 900, 0.82 * q, a=1)
    a = eo(prog(u, hit + 1.6, hit + 2.1))
    if a > 0: c.pill_text(W / 2, 1180 + (1 - a) * 30, "بدون صريخ، بدون نداء", 40, mix(TEAL, TEAL, a), mix(TEAL, LIME, a))
    return c.frame().convert("RGBA")

BEN = ["لا صريخ", "لا زحمة عالكاونتر", "زباين مرتاحين"]
def s4(t, u):
    c = C(LIGHT)
    a = eo(prog(u, 0, 0.4))
    c.text(W / 2, 300 + (1 - a) * 30, "والنتيجة؟", 84, mix(LIGHT, TEAL, a), 900)
    for i, s in enumerate(BEN):
        q = eo(prog(u, 0.3 + i * 0.9, 0.8 + i * 0.9))
        if q <= 0: continue
        y = 560 + i * 200; x0 = lerp(W + 400, 0, q)
        c.rect(120 + x0, y - 75, 840, 150, TEAL if i == 2 else WHITE, r=40)
        check(c, 860 + x0, y, 46 * back(prog(u, 0.5 + i * 0.9, 0.9 + i * 0.9)) + 1)
        c.text(780 + x0, y + 4, s, 60, LIME if i == 2 else TEAL, 900, anchor="rm")
    return c.frame().convert("RGBA")

E1 = text_sprite("جرّبها ببلاش بمحلّك", 92, LIME)
E2 = text_sprite("راسلنا عالواتساب", 54, LIGHT)
NUM = ltr_sprite("+962 79 636 5158", 64, TEAL)
WA = ltr_sprite("wa.me/962796365158", 40, LIGHT, w=500)
def s5(t, u):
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

SC = [s0, s1, s2, s3, s4, s5]
def frame(t):
    i = max(k for k in range(6) if t >= B[k] or k == 0)
    u = t - B[i]
    im = SC[i](t, u)
    if CAP[i]: say(im, t, B[i] + 0.2, B[i + 1] - 0.05, CAP[i], y=1440, size=58)
    # quick lime wipe between scenes
    for k in range(1, 6):
        p = prog(t, B[k] - 0.18, B[k] + 0.18)
        if 0 < p < 1:
            h = int(H * math.sin(math.pi * p)); y = 0 if p < 0.5 else H - h
            im.paste(Image.new("RGBA", (W, h), LIME + (255,)), (0, y))
    return grain(im, 5, t)

def audio():
    b = bed(DUR, bpm=104, amp=0.22)
    b *= np.clip(np.minimum(np.arange(len(b)) / SR / 0.5, (DUR + 0.5 - np.arange(len(b)) / SR) / 1.5), 0, 1)
    for k in range(1, 6): add(b, whoosh(0.5, 0.12), B[k] - 0.25)
    add(b, pop(0.3), B[1] + 3.0)           # scan done
    add(b, tick(0.4), B[2] + 2.3)          # tap
    add(b, chime(0.55), B[3] + 1.0)        # notification
    for i in range(3): add(b, pop(0.22), B[4] + 0.5 + i * 0.9)
    add(b, chime(0.4), B[5] + 0.1)
    for i, v in enumerate(vo): add(b, v * 1.6, T[i])
    return b

if __name__ == "__main__":
    print("DUR", round(DUR, 2), "B", [round(x, 2) for x in B])
    main("how_it_works", DUR, frame, audio)
