"""Style 4: Clean device mockups + magnifying lens. Staff tablet taps «جاهز», the customer's phone rings."""
from common import *

DUR = 8.0
TAB = (90, 300, 900, 600)     # x, y, w, h
PH = (W / 2, 1420, 350, 700)  # cx, cy, w, h
BTN = (TAB[0] + 70, TAB[1] + 300, 240, 96)  # main «جاهز» button (row 2)

def tablet(c, t, pressed, done):
    x, y, w, h = TAB
    c.rect(x + 10, y + 18, w, h, (210, 216, 214), r=46)
    c.rect(x, y, w, h, CHARCOAL, r=46)
    c.rect(x + 22, y + 22, w - 44, h - 44, WHITE, r=30)
    c.text(x + w - 70, y + 90, "الطلبات", 46, CHARCOAL, 900, anchor="rm")
    c.pill_text(x + 150, y + 90, "كافيه الحارة", 26, TEAL, (225, 240, 238), padx=22, pady=10)
    rows = [("#26", "أمريكانو", True), ("#27", "لاتيه بارد", done), ("#28", "كابتشينو", False)]
    for i, (num, name, ok) in enumerate(rows):
        ry = y + 200 + i * 120
        c.rect(x + 50, ry - 50, w - 100, 100, (240, 244, 243) if i != 1 else (232, 246, 240), r=22)
        c.text(x + w - 80, ry, num, 40, TEAL, 900, anchor="rm")
        c.text(x + w - 190, ry, name, 38, CHARCOAL, 800, anchor="rm")
        bx = x + 70
        if i == 1:
            col = TEAL if done else (mix(LIME, TEAL_G, 0.35) if pressed else LIME)
            fg = LIME if done else TEAL
            dy = 4 if pressed else 0
            if not pressed and not done: c.rect(bx, ry - 48 + 8, 240, 96, mix(LIME, CHARCOAL, 0.35), r=26)
            c.rect(bx, ry - 48 + dy, 240, 96, col, r=26)
            c.text(bx + 120, ry + dy + 3, "تم" if done else "جاهز", 40, fg, 900)
        else:
            c.rect(bx, ry - 40, 240, 80, TEAL if ok else (228, 232, 231), r=22)
            c.text(bx + 120, ry + 3, "تم" if ok else "جاهز", 32, LIME if ok else (150, 160, 158), 900)

def phone_mock(c, t, ring):
    cx, cy, w, h = PH
    c.rect(cx - w / 2 + 10, cy - h / 2 + 18, w, h, (210, 216, 214), r=60)
    c.rect(cx - w / 2, cy - h / 2, w, h, CHARCOAL, r=60)
    scr = mix(WHITE, LIME, 0.0)
    c.rect(cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32, scr, r=46)
    c.rect(cx - 55, cy - h / 2 + 32, 110, 28, CHARCOAL, r=14)
    if ring <= 0:
        c.text(cx, cy - 170, "رقم طلبك", 34, (120, 130, 128), 800)
        c.text(cx, cy - 90, "27", 120, TEAL, 900)
        a0 = (t * 360) % 360
        c.arc(cx, cy + 90, 50, a0, a0 + 260, LIME, 12)
        c.text(cx, cy + 200, "بنحضّر طلبك…", 34, CHARCOAL, 800)
    else:
        q = back(clamp(ring / 0.35))
        c.rect(cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32, mix(WHITE, TEAL, clamp(ring / 0.3)), r=46)
        r = 80 * q
        if r > 1:
            c.circle(cx, cy - 90, r, fill=LIME)
            c.line([(cx - 34 * q, cy - 90), (cx - 8 * q, cy - 62), (cx + 38 * q, cy - 118)], TEAL, 16 * q + 1)
        if ring > 0.2:
            k = eo(clamp((ring - 0.2) / 0.3))
            c.text(cx, cy + 60 + (1 - k) * 30, "طلبك جاهز!", 52, mix(TEAL, LIGHT, k), 900)
            c.text(cx, cy + 135 + (1 - k) * 30, "تفضّل استلمه", 32, mix(TEAL, LIME, k), 800)
    # top notification banner
    if ring > 0:
        k = eo(clamp(ring / 0.3))
        by = cy - h / 2 + 50 + lerp(-140, 40, k)
        c.rect(cx - 160, by, 320, 86, WHITE, r=24)
        c.img("icon", cx + 118, by + 43, 52)
        c.text(cx + 80, by + 30, "رنّة", 26, CHARCOAL, 900, anchor="rm")
        c.text(cx + 80, by + 60, "طلبك #27 جاهز", 22, (110, 110, 110), 800, anchor="rm")

def lens(im2x, base, cx, cy, r=190, zoom=2.0, a=1.0):
    """Magnifier: crop the 2x render around (cx,cy) so the zoom stays sharp."""
    if a <= 0.01: return
    r = r * a
    src_r = r / zoom * S
    box = (int(cx * S - src_r), int(cy * S - src_r), int(cx * S + src_r), int(cy * S + src_r))
    crop = im2x.crop(box).resize((int(2 * r), int(2 * r)), Image.LANCZOS)
    m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).ellipse([0, 0, crop.width - 1, crop.height - 1], fill=255)
    d = ImageDraw.Draw(base)
    # shadow + handle
    hx, hy = cx + r * 0.72, cy + r * 0.72
    d.line([(hx + 14, hy + 22), (hx + 150 * a + 14, hy + 150 * a + 22)], fill=(200, 205, 204), width=int(46 * a))
    d.ellipse([cx - r + 14, cy - r + 22, cx + r + 14, cy + r + 22], fill=(205, 210, 209))
    d.line([(hx, hy), (hx + 150 * a, hy + 150 * a)], fill=CHARCOAL, width=int(46 * a))
    base.paste(crop, (int(cx - r), int(cy - r)), m)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=CHARCOAL, width=int(16 * a))
    d.ellipse([cx - r + 14 * a, cy - r + 14 * a, cx + r - 14 * a, cy + r - 14 * a], outline=LIME, width=int(6 * a))
    # glass highlight
    d.arc([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], 200, 250, fill=WHITE, width=int(10 * a))

def frame(t):
    if t >= 6.6:
        c = C(TEAL); endcard(c, t - 6.6, "بدون صريخ. بدون تطبيق.", "رنّة… طلبك بناديلك"); return grain(c.frame(), 5, t)
    c = C(LIGHT)
    # dot grid background
    for gy in range(60, H, 60):
        for gx in range(30, W, 60):
            c.circle(gx, gy, 3, fill=(222, 228, 226))
    pressed = 2.45 < t < 2.65
    done = t >= 2.65
    ring = max(0.0, t - 3.6)
    # slide-ins
    k1 = eo(prog(t, 0.0, 0.6)); k2 = eo(prog(t, 0.25, 0.85))
    im2 = Image.new("RGB", (W * S, H * S), LIGHT)
    tab_layer = rgba_canvas(); tablet(tab_layer, t, pressed, done)
    ph_layer = rgba_canvas(); phone_mock(ph_layer, t, ring)
    c.im.paste(tab_layer.im, (int(-(1 - k1) * 1200 * S), 0), tab_layer.im)
    c.im.paste(ph_layer.im, (0, int((1 - k2) * 1200 * S)), ph_layer.im)
    # signal path tablet -> phone
    if 2.7 < t < 4.2:
        p = prog(t, 2.7, 3.6)
        x0, y0 = BTN[0] + 120, BTN[1] + 60
        x1, y1 = PH[0], PH[1] - PH[3] / 2 + 20
        n = 16
        for i in range(n):
            u = i / n
            if u > p: break
            px = lerp(x0, x1, u) + math.sin(u * math.pi) * 160
            py = lerp(y0, y1, u)
            c.circle(px, py, 9, fill=mix(LIME, TEAL, u))
        if p < 1:
            u = p; c.circle(lerp(x0, x1, u) + math.sin(u * math.pi) * 160, lerp(y0, y1, u), 22, fill=LIME, outline=TEAL, width=5)
    # caption pills
    if t > 0.6 and t < 2.4: caption(c, 1080, "الكاشير بكبس «جاهز»", t, 0.7, 44, LIGHT, TEAL)
    if t > 3.6: caption(c, 1000, "والزبون بوصله فوراً", t, 3.7, 44, TEAL, LIME)
    if t > 5.2:
        for i, s in enumerate(["بدون تطبيق", "بدون صريخ"]):
            q = back(prog(t, 5.3 + i * 0.2, 5.6 + i * 0.2))
            if q > 0.05: c.pill_text(W / 2 + (i * 2 - 1) * 230, 1858, s, 38 * clamp(q, 0.3, 1.2), LIGHT, CHARCOAL, padx=28, pady=14)
    if 2.35 < t < 3.0:
        p = prog(t, 2.45, 2.95)
        bx, by = BTN[0] + 120, BTN[1] + 20
        c.circle(bx, by, 30, fill=(255, 255, 255), outline=TEAL, width=4)
        if p > 0: c.circle(bx, by, 30 + p * 120, outline=TEAL, width=8 * (1 - p) + 1)
    im2 = c.im
    base = c.frame()
    # lens path: enters -> on button -> travels to the phone screen -> leaves
    btn = (BTN[0] + 120, BTN[1] + 20)
    phs = (PH[0], PH[1] + 80)
    if 1.2 < t < 6.4:
        if t < 2.0: p = eo(prog(t, 1.2, 2.0)); pos = (lerp(W + 300, btn[0], p), lerp(800, btn[1], p)); zz = 1.6
        elif t < 3.9: pos = btn; zz = lerp(1.6, 1.9, eio(prog(t, 2.0, 2.4)))
        elif t < 4.6: p = eio(prog(t, 3.9, 4.6)); pos = (lerp(btn[0], phs[0], p), lerp(btn[1], phs[1], p)); zz = lerp(1.9, 1.35, p)
        else: pos = phs; zz = 1.35
        a = eo(prog(t, 1.2, 1.6)) * (1 - eo(prog(t, 5.9, 6.4)))
        # lens samples the 2x render, so its view tracks the scene behind it
        lens(im2, base, pos[0], pos[1], 200, zz, max(0.01, a))
    return grain(base, 4, t)

def audio():
    b = buf(DUR + 0.5)
    music(b, 0, DUR, 104, chords=((60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)), drums=True, amp=0.7,
          mel=[0, 4, 7, 12, 7, 4, 7, 11])
    add(b, whoosh(0.5, 0.25), 0.0); add(b, whoosh(0.5, 0.25), 0.3)
    add(b, whoosh(0.4, 0.2), 1.25)
    add(b, tick(0.5, 1800), 2.45); add(b, pop(0.35), 2.5)
    for i in range(8): add(b, sine(900 + i * 120, 0.06, 0.08, 0.03), 2.7 + i * 0.11)
    add(b, chime(0.8), 3.6)
    add(b, whoosh(0.5, 0.2), 3.9)
    add(b, pop(0.3), 5.3); add(b, pop(0.3), 5.5)
    add(b, chime(0.4), 6.7)
    return b

if __name__ == "__main__":
    main("style4_mockup", DUR, frame, audio)
