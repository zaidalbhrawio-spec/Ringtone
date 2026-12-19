"""Comedy «غلطة عمري» (deadpan cinematic confession + twist): drank the father-in-law's coffee. ~15 s"""
from common import *
from style1_kinetic import LOGO as LOGO_LIGHT
from s1_common import vo_clip
DUR = 15.6
VO = os.path.join(os.path.dirname(SDIR), "vo", "ghalta")
SEG = [0, 3.6, 5.2, 7.2, 11.4]
ys, xs = np.mgrid[0:H, 0:W]
VIG = np.clip(1 - (((xs - W / 2) / (W * 0.72)) ** 2 + ((ys - H / 2) / (H * 0.6)) ** 2), 0, 1)[..., None].astype(np.float32)
def bg(top, bot):
    g = np.linspace(0, 1, H)[:, None, None]; a = np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g
    return np.broadcast_to(a, (H, W, 3)).copy()
BASE = bg((40, 84, 84), (8, 26, 28))
RED = bg((92, 34, 30), (20, 8, 8))
SIL = (6, 10, 11)
CAP = [(0.2, 3.5, "أكبر غلطة بحياتي"), (3.7, 5.1, "نادوا: سامر!"), (5.3, 7.1, "أخدت الكاسة… وشربت"),
       (7.35, 8.85, "طلعت قهوة حماي"), (8.95, 11.3, "وكان أول لقاء بيناتنا")]
WORDS = {i: [text_sprite(w, 96, WHITE, stroke=4, stroke_color=(0, 0, 0), pad=6) for w in s.split(" ")] for i, (_, _, s) in enumerate(CAP)}
WORDS_L = {i: [text_sprite(w, 96, LIME, stroke=4, stroke_color=(0, 0, 0), pad=6) for w in s.split(" ")] for i, (_, _, s) in enumerate(CAP)}

def person(d, x, y, s, sit=0.0, head_down=0.0, arm=0.0, col=SIL):
    """Silhouette. sit 0..1 lowers body, head_down tilts head, arm raises cup hand to mouth."""
    hy = y - 230 * s + 60 * s * sit + 30 * s * head_down
    hx = x + 18 * s * head_down
    d.ellipse([hx - 36 * s, hy, hx + 36 * s, hy + 76 * s], fill=col)
    ty = y - 160 * s + 60 * s * sit
    d.rounded_rectangle([x - 64 * s, ty, x + 64 * s, ty + 205 * s - 40 * s * sit], int(40 * s), fill=col)
    if sit > 0.5:
        d.rectangle([x - 60 * s, ty + 150 * s, x + 130 * s, ty + 190 * s], fill=col); d.rectangle([x + 95 * s, ty + 150 * s, x + 130 * s, y + 200 * s], fill=col)
    else:
        d.rectangle([x - 42 * s, ty + 180 * s, x - 8 * s, y + 200 * s], fill=col); d.rectangle([x + 8 * s, ty + 180 * s, x + 42 * s, y + 200 * s], fill=col)
    if arm > 0:  # forearm up to the mouth with a cup
        ex, ey = x + 70 * s, ty + 120 * s; hx2, hy2 = lerp(x + 90 * s, hx + 40 * s, arm), lerp(ty + 160 * s, hy + 62 * s, arm)
        d.line([(x + 50 * s, ty + 30 * s), (ex, ey), (hx2, hy2)], fill=col, width=int(34 * s), joint="curve")
        d.rounded_rectangle([hx2 - 22 * s, hy2 - 40 * s, hx2 + 22 * s, hy2 + 12 * s], int(8 * s), fill=(232, 228, 216))

def father(d, t, u):
    """Huge father-in-law silhouette towering, mustache, glowing eyes."""
    s = 2.9 + 0.25 * u; x, y = W / 2, 2050
    d.ellipse([x - 60 * s, y - 440 * s, x + 60 * s, y - 300 * s], fill=SIL)
    d.rounded_rectangle([x - 150 * s, y - 310 * s, x + 150 * s, y + 80 * s], int(80 * s), fill=SIL)
    ey = y - 385 * s; blink = 1 if (t % 2.2) > 0.12 else 0.15
    for dx in (-26, 26):
        d.ellipse([x + dx * s - 13 * s, ey - 5 * s * blink, x + dx * s + 13 * s, ey + 5 * s * blink], fill=(255, 240, 230))
        d.line([(x + dx * s - 18 * s, ey - 14 * s + (0 if dx < 0 else 9 * s)), (x + dx * s + 18 * s, ey - 14 * s + (9 * s if dx < 0 else 0))], fill=(255, 240, 230), width=int(5 * s))
    mc = (150, 60, 50)  # thick mustache
    d.chord([x - 40 * s, y - 362 * s, x + 40 * s, y - 322 * s], 180, 360, fill=mc)
    d.ellipse([x - 46 * s, y - 346 * s, x - 30 * s, y - 330 * s], fill=mc); d.ellipse([x + 30 * s, y - 346 * s, x + 46 * s, y - 330 * s], fill=mc)

def scene(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    if t < 3.6:  # alone on café steps at night, head in hands
        d.polygon([(560, 260), (900, 260), (1080, 1500), (420, 1500)], fill=(60, 110, 105, 70))
        for k in range(5): d.rectangle([0, 1380 + k * 90, W, 1390 + k * 90], fill=(14, 30, 32))
        for k, (cx, cy) in enumerate(((180, 1330), (900, 1420), (300, 1560))):
            fl = 0.8 + 0.2 * math.sin(t * 9 + k * 2); d.ellipse([cx - 60 * fl, cy - 60 * fl, cx + 60 * fl, cy + 60 * fl], fill=(255, 200, 120, 40))
            d.rectangle([cx - 14, cy - 10, cx + 14, cy + 40], fill=(235, 225, 200)); d.ellipse([cx - 5, cy - 26, cx + 5, cy - 8], fill=(255, 200, 110))
        person(d, 540, 1520, 1.5, sit=1.0, head_down=1.0)
    elif t < 5.2:  # counter: barista shouts, Samer stands up
        d.rectangle([100, 560, W - 100, 1080], fill=(110, 160, 150, 255)); d.rectangle([0, 1080, W, 1170], fill=SIL)
        person(d, 300, 1050, 1.1)
        u = eo(prog(t, 4.3, 4.8)); person(d, 760, 1560, 1.6, sit=1 - u)
        q = back(prog(t, 3.75, 4.0))
        if q > 0: place(im, text_sprite("سامر!", 170, LIME, stroke=6, stroke_color=(0, 0, 0)), 420, 760, max(0.01, q), rot=6)
        for k in range(4): person(d, 120 + k * 280 if k != 2 else 0, 1820, 1.25, sit=1.0) if k != 2 else None
    elif t < 7.2:  # close-up sip
        d.rectangle([180, 380, 900, 1300], fill=(120, 165, 155, 255)); d.rectangle([530, 380, 550, 1300], fill=(40, 80, 80, 255))
        u = eo(prog(t, 5.3, 6.4)); person(d, 540, 1900, 2.6, arm=u)
        if t > 6.3:
            for k in range(3):
                q = prog(t, 6.3 + k * 0.15, 7.1); d.arc([600 + k * 30, 720 - q * 180, 660 + k * 30, 800 - q * 180], 200, 340, fill=(220, 220, 210, int(160 * (1 - q))), width=6)
    else:  # freeze: father-in-law looks down
        father(d, t, prog(t, 7.2, 11.4))
        q = back(prog(t, 7.25, 7.5))
        lab = text_sprite("حماي", 120, (255, 90, 80), stroke=5, stroke_color=(0, 0, 0))
        place(im, lab, W / 2 + 200, 1450, 1.6 - 0.6 * clamp(q), rot=-8, alpha=max(0.01, clamp(q)))
    return im

def captions(im, t):
    for i, (t0, t1, s) in enumerate(CAP):
        if t0 <= t < t1:
            band = Image.new("RGBA", (W, 260), (0, 0, 0, 130)); im.alpha_composite(band, (0, 300))
            ws = WORDS[i]; n = len(ws); per = max(0.15, (t1 - t0 - 0.5) / n); shown = int((t - t0) / per) + 1
            tot = sum(w.width + 20 for w in ws[:min(n, shown)]); x = W / 2 + tot / 2
            for k in range(min(n, shown)):
                sp = WORDS_L[i][k] if k == shown - 1 else ws[k]
                q = back(prog(t, t0 + k * per, t0 + k * per + 0.15))
                place(im, sp, x - ws[k].width / 2, 430 - (1 - clamp(q)) * 20, max(0.05, q)); x -= ws[k].width + 20

CARD_U = text_sprite("rannehjo", 34, WHITE, w=800, pad=4)
CARD_T = text_sprite("احكولنا: شو أكثر موقف محرج صارلكم بكافيه؟", 40, WHITE, w=500, pad=4)
def comment_card(im, t):
    a = eo(prog(t, 0.1, 0.4)) * (1 - eo(prog(t, 3.1, 3.5)))
    if a <= 0.01: return
    cw, ch = 900, 170; card = Image.new("RGBA", (cw, ch)); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], 26, fill=(28, 28, 30, 235))
    ic = Image.open(f"{os.path.dirname(SDIR)}/brand/icon.png").convert("RGBA").resize((86, 86))
    m = Image.new("L", (86, 86), 0); ImageDraw.Draw(m).ellipse([0, 0, 85, 85], fill=255); card.paste(ic, (cw - 116, 24), m)
    place(card, CARD_U, cw - 136 - CARD_U.width / 2, 50); place(card, CARD_T, cw - 136 - CARD_T.width / 2, 110)
    place(im, card, W / 2, 1180 + (1 - a) * 40, alpha=a)

E1 = text_sprite("لو الكافيه فيه رنّة…", 96, WHITE)
E2 = text_sprite("كان تجوّزت", 150, LIME)
E3 = text_sprite("تابع رنّة، كل يوم قصة", 58, LIGHT)
NOTE = text_sprite("سامر، طلبك جاهز", 50, CHARCOAL, pad=4)
def endcard(im, u):
    d = ImageDraw.Draw(im)
    place(im, E1, W / 2, 470, alpha=eo(prog(u, 0.05, 0.4)))
    place(im, E2, W / 2, 640, max(0.01, back(prog(u, 1.4, 1.75))))
    q = eo(prog(u, 0.5, 0.9))  # phone notification pill drops in
    if q > 0:
        y = 880 - (1 - q) * 80; d.rounded_rectangle([170, y - 70, W - 170, y + 70], 40, fill=LIGHT + (255,))
        d.ellipse([W - 300, y - 40, W - 220, y + 40], fill=TEAL); place(im, text_sprite("R", 46, LIME, pad=2), W - 260, y)
        place(im, NOTE, W / 2 - 40, y, alpha=q)
    place(im, LOGO_LIGHT, W / 2, 1230, max(0.01, back(prog(u, 2.3, 2.7))) * 0.8)
    place(im, E3, W / 2, 1520, alpha=eo(prog(u, 2.8, 3.3)))

def frame(t):
    if t >= SEG[-1]:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - SEG[-1]); return grain(im, 8, t)
    k = max(i for i in range(4) if t >= SEG[i]); u = prog(t, SEG[k], SEG[k + 1])
    zoom = 1.0 + (0.18 * eo(u) if k == 3 else 0.07 * u)
    arr = (RED if k == 3 else BASE).copy()
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA"); im.alpha_composite(scene(t))
    if k == 3 and t < 7.32:  # freeze-frame flash on the record scratch
        im = Image.blend(im, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.6 * (1 - prog(t, 7.2, 7.32)))
    cw, ch = int(W / zoom), int(H / zoom); cy = (H - ch) // 2 - (int(140 * (zoom - 1) / 0.18) if k == 3 else 0)
    im = im.crop(((W - cw) // 2, max(0, cy), (W + cw) // 2, max(0, cy) + ch)).resize((W, H), Image.BICUBIC)
    a = np.asarray(im.convert("RGB"), np.float32) * (0.45 + 0.55 * VIG)
    fade = min(1, min(abs(t - s) for s in SEG[1:3]) / 0.18)
    a *= (0.2 + 0.8 * fade) if t > 0.25 else prog(t, 0, 0.25)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    captions(im, t); comment_card(im, t)
    d2 = ImageDraw.Draw(im); d2.rectangle([0, 0, W, 100], fill=(0, 0, 0)); d2.rectangle([0, H - 100, W, H], fill=(0, 0, 0))
    return grain(im, 12, t)

def scratch():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 8) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.random.randn(n) * 0.35 * env(n, 0.002, 0.3)

def audio():
    b = buf(DUR + 0.3)
    for k in range(4): add(b, pad(((50, 57, 60), (48, 55, 60), (45, 52, 57), (47, 54, 59))[k % 4], 1.9, 0.05), k * 1.8)
    add(b, whoosh(0.5, 0.15), 3.3); add(b, whoosh(0.5, 0.15), 4.9)
    add(b, scratch(), 7.18)
    for k in range(6): add(b, sine(41, 0.6, 0.35, 0.5), 7.6 + k * 0.62)  # tense low drum under the father
    add(b, chime(0.7), SEG[-1] + 0.5); music(b, SEG[-1] + 0.4, DUR, 112, amp=0.35)
    for i, t0 in enumerate((0.15, 3.7, 5.3, 7.4, 8.95, 11.5)):
        v = vo_clip(f"{VO}/v{i}.wav")
        if v is not None: add(b, v * 0.95, t0)
    return b

if __name__ == "__main__": main("s2_ghalta", DUR, frame, audio)
