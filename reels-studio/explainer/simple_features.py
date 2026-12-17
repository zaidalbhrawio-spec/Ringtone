"""Simplified owner explainer (v2 of problems_features): light text, no caption band, smooth eases, crossfades,
one persistent phone from the solution through the 4 features. VO: ElevenLabs Allan v3 in /tmp/ex3/v0..v8.wav."""
import os, sys, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "styles"))
from b8_common import *
from style1_kinetic import LOGO as LOGO_LIGHT

VO = "/tmp/ex3"; NV = 9
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
vo = [rd(f"{VO}/v{i}.wav") for i in range(NV)]
MIN = [2.6, 2.9, 3.0, 6.3, 2.6, 2.6, 2.6, 2.8, 0]        # minimum scene length (s)
T = [0.5]
for i, v in enumerate(vo[:-1]): T.append(T[-1] + max(len(v) / SR + 0.45, MIN[i]))
DUR = T[-1] + len(vo[-1]) / SR + 2.6
B = [0] + [T[i] - 0.25 for i in range(1, NV)] + [DUR]
FADE = 0.4
RED = (230, 72, 60)

def ss(x): x = clamp(x); return x * x * x * (x * (6 * x - 15) + 10)     # smootherstep

def ltr_sprite(s, size, color, w=900):
    f = ImageFont.truetype(f"{HERE}/fonts/Tajawal-{w}.ttf", size * 2)
    bb = ImageDraw.Draw(Image.new("RGBA", (9, 9))).textbbox((0, 0), s, font=f)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), s, font=f, fill=color)
    return im.resize((im.width // 2, im.height // 2), Image.LANCZOS)

def star(c, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    c.poly(pts, fill=col)

def title(c, s, u, col, y=330, size=88):
    a = ss(prog(u, 0.05, 0.7))
    c.text(W / 2, y + (1 - a) * 50, s, size, mix(c.bg, col, a), 900)

# ---------------- scenes ----------------
def s0(t, u):
    c = C(TEAL)
    for i in range(3):
        p = (u * 0.35 + i / 3) % 1
        c.circle(W / 2, 1000, 140 + p * 620, outline=mix(TEAL_G, TEAL, p), width=6 * (1 - p) + 1)
    icons = ["cup", "plate", "plus"]
    for k in range(3):
        q = ss(prog(u, 0.5 + k * 0.3, 1.2 + k * 0.3))
        if q < 0.01: continue
        x = W / 2 + (1 - k) * 270; y = 1000 + (1 - q) * 80
        c.circle(x, y, 105, fill=mix(TEAL, WHITE, q))
        if q > 0.3:
            if k == 0: cup(c, x, y + 60, 0.42, color=TEAL, steam=0, t=t)
            elif k == 1:
                c.circle(x, y, 52, outline=TEAL, width=8); c.rect(x - 78, y - 45, 8, 90, TEAL, r=4); c.rect(x + 70, y - 45, 8, 90, TEAL, r=4)
            else:
                c.rect(x - 17, y - 52, 34, 104, RED, r=6); c.rect(x - 52, y - 17, 104, 34, RED, r=6)
    title(c, "صاحب محل؟", u, WHITE, y=520, size=110)
    return c

def s1(t, u):
    c = C(LIGHT)
    title(c, "صريخ وزحمة", u, RED)
    c.rect(80, 1240, 920, 50, TEAL_G, r=12); c.rect(110, 1290, 860, 180, TEAL)
    for i, (x, sh) in enumerate([(200, CLAY), (420, TEAL_G), (640, (120, 90, 150)), (860, (200, 120, 80))]):
        q = ss(prog(u, 0.1 + i * 0.12, 0.8 + i * 0.12)); yy = (1 - q) * 300
        bob = math.sin(u * 3 + i) * 4
        c.rect(x - 85, 1110 + bob + yy, 170, 260, sh, r=60); c.circle(x, 1050 + bob + yy, 66, fill=SKIN[i % 4])
        c.ellipse(x, 1010 + bob + yy, 66, 40, fill=CHAR)
    for k, (nm, x, y) in enumerate([("أبو أحمد!!", 320, 700), ("طلب 27!!", 760, 780)]):
        q = ss(prog(u, 0.6 + k * 0.6, 1.1 + k * 0.6))
        if q > 0.01: c.bubble(x, y + (1 - q) * 30, nm, 56, WHITE, RED, tail=(0, 1), sc=lerp(0.7, 1, q))
    return c

def s2(t, u):
    c = C(LIGHT)
    title(c, "«طلبي جهز؟»", u, RED)
    person(c, 540, 1450, 1.15, shirt=TEAL_G, skin=SKIN[2], face="flat" if u < 1.6 else "sad")
    for k, (x, y) in enumerate([(300, 640), (790, 700), (310, 780)]):
        q = ss(prog(u, 0.5 + k * 0.55, 1.0 + k * 0.55))
        if q > 0.01: c.bubble(x, y + (1 - q) * 30, "طلبي جهز؟", 48, CHAR, WHITE, tail=(0, 1), sc=lerp(0.7, 1, q))
    return c

# --- one persistent phone for scenes 3..7 ---
PX, PS = W / 2, 1.7
PY0 = 900
FEAT = {4: "إعلانك", 5: "المنيو", 6: "السوشال ميديا", 7: "تقييم Google"}

def outline(c, x, y, w, h, a, r=26):
    if a > 0.01: c.rect(x - 9, y - 9, w + 18, h + 18, None, r=r + 9, outline=mix(WHITE, LIME, a), width=8)

def page(c, t, i, u, x0, x1, top):
    ww = x1 - x0; cx = (x0 + x1) / 2
    def rev(k):
        if i > k: return 1.0
        if i == k: return ss(prog(u, 0.15, 0.85))
        return 0.0
    def act(k): return ss(prog(u, 0.6, 1.0)) if i == k else 0.0
    c.rect(x0 - 6, top, ww + 12, 120, TEAL, r=30); c.rect(x0 - 6, top + 60, ww + 12, 60, TEAL)
    c.circle(x1 - 50, top + 72, 34, fill=LIME); c.text(x1 - 50, top + 78, "ي", 40, TEAL, 900)
    c.text(x1 - 100, top + 74, "كافيه الياسمين", 40, WHITE, 900, anchor="rm")
    y = top + 140
    c.rect(x0, y, ww, 110, LIGHT, r=24)
    c.text(x1 - 30, y + 56, "طلبك رقم 27", 46, TEAL, 900, anchor="rm")
    c.circle(x0 + 55, y + 55, 14 + 4 * math.sin(t * 4), fill=LIME)
    y += 130
    q = rev(4)
    if q > 0.01:
        c.rect(x0, y + (1 - q) * 40, ww, 200, mix(WHITE, LIME, q), r=26)
        yy = y + (1 - q) * 40
        if q > 0.5:
            c.text(x1 - 30, yy + 80, "عرض اليوم", 52, TEAL, 900, anchor="rm")
            c.text(x1 - 30, yy + 145, "لاتيه + كوكيز", 34, TEAL, 800, anchor="rm")
            cup(c, x0 + 70, yy + 175, 0.52, color=TEAL, steam=0.6, t=t)
        outline(c, x0, yy, ww, 200, act(4))
    y += 225
    q = rev(5)
    if q > 0.01:
        c.rect(cx - ww / 2, y + (1 - q) * 40, ww, 96, mix(WHITE, TEAL, q), r=48)
        if q > 0.5: c.text(cx, y + 54 + (1 - q) * 40, "المنيو", 44, WHITE, 900)
        outline(c, x0, y, ww, 96, act(5), 48)
    y += 122
    q = rev(6)
    if q > 0.01:
        for k in range(3):
            sx = cx + (k - 1) * 130; qk = ss(prog(q, k * 0.2, 0.6 + k * 0.2)) if i == 6 else 1
            r = 48; yy = y + 50 + (1 - qk) * 40
            if qk < 0.02: continue
            if k == 0:
                c.rect(sx - r, yy - r, 2 * r, 2 * r, mix(WHITE, (214, 41, 118), qk), r=r * 0.45)
                c.rect(sx - r * 0.55, yy - r * 0.55, r * 1.1, r * 1.1, None, r=r * 0.3, outline=WHITE, width=6)
                c.circle(sx, yy, r * 0.25, outline=WHITE, width=6); c.circle(sx + 16, yy - 16, 4, fill=WHITE)
            elif k == 1:
                c.circle(sx, yy, r, fill=mix(WHITE, CHAR, qk)); c.text(sx, yy + 2, "TikTok", 18, WHITE, 900)
            else:
                c.circle(sx, yy, r, fill=mix(WHITE, (24, 119, 242), qk)); c.text(sx + 2, yy + 8, "f", 64, WHITE, 900)
        outline(c, x0, y - 5, ww, 110, act(6), 50)
    y += 128
    q = rev(7)
    if q > 0.01:
        yy = y + (1 - q) * 40
        c.rect(x0, yy, ww, 130, WHITE, r=30, outline=mix(WHITE, (220, 224, 222), q), width=3)
        if q > 0.5:
            c.text(x1 - 30, yy + 42, "قيّمنا على Google", 34, CHAR, 900, anchor="rm")
            for k in range(5):
                f = ss(prog(u, 0.9 + k * 0.15, 1.2 + k * 0.15)) if i == 7 else 1
                star(c, x1 - 50 - k * 62, yy + 95, 24, mix((220, 220, 220), (251, 188, 5), f))
            c.circle(x0 + 60, yy + 65, 38, fill=WHITE, outline=(66, 133, 244), width=8); c.text(x0 + 60, yy + 70, "G", 44, (66, 133, 244), 900)
        outline(c, x0, yy, ww, 130, act(7), 30)

def sphone(t, u, i):
    bgc = TEAL
    c = C(bgc)
    if i == 3:
        rise = ss(prog(u, 0.0, 0.9)); PY = PY0 + (1 - rise) * 1100
        title(c, "الحل: رنّة", u, LIME, y=260, size=84)
    else:
        PY = PY0
        # 4 progress dots + one-word title
        for k in range(4):
            on = k + 4 == i
            c.circle(W / 2 + (1.5 - k) * 46, 150, 13 if on else 9, fill=LIME if k + 4 <= i else TEAL_G)
        title(c, FEAT[i], u, WHITE, y=262, size=80)
    sw, sh = 300 * PS, 600 * PS
    phone(c, PX, PY, PS, WHITE)
    x0 = PX - sw / 2 + 21 * PS + 6; x1 = PX + sw / 2 - 21 * PS - 6; top = PY - sh / 2 + 21 * PS
    if i == 3:
        scan = u < 2.6
        if scan:     # camera view: QR + scanning line
            c.rect(x0 - 6, top, x1 - x0 + 12, sh - 42 * PS, (35, 45, 45), r=36 * PS)
            qx, qy = PX, PY - 60; cell = 22
            rng = np.random.RandomState(7)
            c.rect(qx - 150, qy - 150, 300, 300, WHITE, r=16)
            for a_ in range(11):
                for b_ in range(11):
                    corner = (a_ < 3 and b_ < 3) or (a_ > 7 and b_ < 3) or (a_ < 3 and b_ > 7)
                    if corner or rng.rand() < 0.45: c.rect(qx - 121 + a_ * cell, qy - 121 + b_ * cell, cell, cell, CHAR)
            ly = qy - 140 + 280 * ((math.sin(u * 2.4) + 1) / 2)
            c.rect(qx - 170, ly - 3, 340, 6, LIME)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    cx_, cy_ = qx + sx * 185, qy + sy * 185
                    c.line([(cx_, cy_ - sy * 50), (cx_, cy_), (cx_ - sx * 50, cy_)], LIME, 9)
        else:        # lock screen + notification
            c.rect(x0 - 6, top, x1 - x0 + 12, sh - 42 * PS, (20, 45, 45), r=36 * PS)
            q = ss(prog(u, 2.6, 3.1))
            rings(c, PX, PY - 120, u, LIME, 3, 330, 6) if q > 0.9 else None
            c.text(PX, top + 170, "12:45", 84, (200, 215, 212), 500)
            if q > 0.01: notif(c, PX, top + 340 + (1 - q) * -60, 0.68, a=q)
        return c
    # crossfade camera/lockscreen -> page happens via scene fade; draw the page
    page(c, t, i, u, x0, x1, top)
    return c

E1 = text_sprite("جرّبها ببلاش بمحلّك", 92, LIME)
E2 = text_sprite("راسلنا عالواتساب", 54, LIGHT)
NUM = ltr_sprite("+962 79 636 5158", 64, TEAL)
def s8(t, u):
    im = Image.new("RGBA", (W, H), TEAL + (255,)); d = ImageDraw.Draw(im); y0 = 500
    for i in range(3):
        p = (u * 0.6 + i / 3) % 1; r = 90 + p * 320
        d.ellipse([W / 2 - r, y0 - r, W / 2 + r, y0 + r], outline=mix(LIME, TEAL, p), width=int(8 * (1 - p)) + 1)
    q = ss(prog(u, 0.0, 0.7)); place(im, LOGO_LIGHT, W / 2, y0 + 60 + (1 - q) * 40, max(0.01, lerp(0.85, 1, q)), alpha=q)
    a = ss(prog(u, 0.4, 1.0)); place(im, E1, W / 2, 1000 + (1 - a) * 40, alpha=a)
    a = ss(prog(u, 0.8, 1.4)); place(im, E2, W / 2, 1115 + (1 - a) * 30, alpha=a)
    q = ss(prog(u, 1.1, 1.7))
    if q > 0.01:
        pw, ph = NUM.width + 90, 120; yy = 1250 + (1 - q) * 30
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle([W / 2 - pw / 2, yy - ph / 2, W / 2 + pw / 2, yy + ph / 2], radius=ph / 2, fill=LIME)
        lay.paste(NUM, (int(W / 2 - NUM.width / 2), int(yy - NUM.height / 2 + 2)), NUM)
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * q)))
        im.alpha_composite(lay)
    return im

def scene(i, t):
    u = t - B[i]
    if 3 <= i <= 7: r = sphone(t, u, i)
    else: r = [s0, s1, s2, None, None, None, None, None, s8][i](t, u)
    return (r.frame() if isinstance(r, C) else r).convert("RGB")

def frame(t):
    i = max(k for k in range(NV) if t >= B[k])
    im = scene(i, t)
    if i > 0 and t < B[i] + FADE:
        prev = scene(i - 1, t)
        im = Image.blend(prev, im, ss((t - B[i]) / FADE))
    return grain(im, 3, t)

def audio():
    b = bed(DUR, bpm=96, amp=0.2)
    tt = np.arange(len(b)) / SR
    b *= np.clip(np.minimum(tt / 0.6, (DUR + 0.5 - tt) / 1.8), 0, 1)
    for k in (1, 2, 3, 8): add(b, whoosh(0.5, 0.08), B[k] - 0.2)
    for k in range(2): add(b, pop(0.2), B[1] + 0.6 + k * 0.6)
    for k in range(3): add(b, pop(0.16), B[2] + 0.5 + k * 0.55)
    add(b, chime(0.5), B[3] + 2.7)
    for k in (4, 5, 6, 7): add(b, pop(0.18), B[k] + 0.2)
    add(b, chime(0.35), B[8] + 0.2)
    for i, v in enumerate(vo): add(b, v * 1.6, T[i])
    return b

if __name__ == "__main__":
    print("DUR", round(DUR, 2), "B", [round(x, 2) for x in B])
    main("simple_features", DUR, frame, audio)
