"""Batch 04 / reel15 (chat UI): POV الشلة بتستناك وإنت لسا بتستنى القهوة"""
from common import *
DUR = 14.0
CHAT_BG = (232, 238, 236); ME = (214, 255, 170); THEM = WHITE
MSGS = [  # time, side (me/them), sender, text
    (0.3, "them", "سامر", "وينك يا زلمة؟ الفيلم بلّش"),
    (1.4, "me", None, "لسا بستنى القهوة"),
    (2.4, "them", "ليان", "من قديش؟"),
    (3.4, "me", None, "٢٠ دقيقة… ونادوا ٤ أسامي\nولا واحد إلي"),
    (4.9, "them", "سامر", "هههههههههه"),
    (5.9, "them", "ليان", "ليش ما بتروح عالمحلات اللي فيها رنّة؟\nبتطلب وبتقعد، وبيرنّ تلفونك لحاله"),
    (8.6, "me", None, "رنّ تلفوني!! جاي هلأ"),
    (9.6, "them", "سامر", "أخيراً"),
]
NAMECOL = {"سامر": (0, 140, 120), "ليان": (200, 90, 40)}
_c = {}
def sp(s, size, col, w=500):
    k = (s, size, col, w)
    if k not in _c: _c[k] = text_sprite(s, size, col, w=w, pad=4)
    return _c[k]

def bubble_img(side, sender, text):
    ls = [sp(l, 54, CHARCOAL) for l in text.split("\n")]
    body = Image.new("RGBA", (max(l.width for l in ls), sum(l.height for l in ls) + 8 * (len(ls) - 1)), (0, 0, 0, 0))
    yy = 0
    for l in ls: body.paste(l, (body.width - l.width, yy), l); yy += l.height + 8
    name = sp(sender, 32, NAMECOL[sender], 800) if sender else None
    bw = max(body.width, name.width if name else 0) + 60
    bh = body.height + 44 + (name.height + 6 if name else 0)
    c = rgba_canvas(bw + 20, bh + 10)
    c.rect(0, 0, bw, bh, ME if side == "me" else THEM, r=30)
    im = c.im.resize((bw + 20, bh + 10), Image.LANCZOS)
    y = 22
    if name: im.paste(name, (bw - 30 - name.width, y), name); y += name.height + 6
    im.paste(body, (bw - 30 - body.width, y), body)
    return im
BUB = [bubble_img(s, n, x) for _, s, n, x in MSGS]
HOOK = text_sprite("POV: الشلة بتستناك", 64, LIGHT)
LOGO = brand("vertical_light", 360); LOGO = LOGO.resize((360, int(360 * LOGO.height / LOGO.width)), Image.LANCZOS)
CTA1 = text_sprite("ابعته للشلة", 90, LIME)
CTA2 = text_sprite("اللي دايماً بتستناك", 70, LIGHT)

def frame(t):
    if t >= 11.6:
        u = t - 11.6
        im = Image.new("RGB", (W, H), TEAL)
        place(im, LOGO, W / 2, 700, lerp(0.8, 1, eo(u / 0.4)), alpha=clamp(u / 0.3))
        place(im, CTA1, W / 2, 1180, back(prog(u, 0.3, 0.6)))
        place(im, CTA2, W / 2, 1320, alpha=clamp((u - 0.5) / 0.3))
        return grain(im, 5, t)
    im = Image.new("RGB", (W, H), CHAT_BG); d = ImageDraw.Draw(im)
    # doodle pattern
    for yy in range(300, H, 160):
        for xx in range((yy // 160 % 2) * 80, W, 160): d.ellipse([xx, yy, xx + 14, yy + 14], fill=(220, 228, 226))
    # stack bubbles from bottom
    shown = [i for i, m in enumerate(MSGS) if t >= m[0]]
    y = 1620
    typing_next = next((m for m in MSGS if m[0] > t and m[0] - t < 0.7 and m[1] == "them"), None)
    if typing_next:
        tw = 170; d.rounded_rectangle([W - 60 - tw, y - 90, W - 60, y], 30, fill=WHITE)
        for k in range(3):
            a = 0.5 + 0.5 * math.sin(t * 10 - k)
            d.ellipse([W - 60 - tw + 40 + k * 36 - 10, y - 55 - a * 8, W - 60 - tw + 40 + k * 36 + 10, y - 35 - a * 8], fill=(150, 160, 158))
        y -= 110
    for i in reversed(shown):
        b = BUB[i]; side = MSGS[i][1]
        q = eo(prog(t, MSGS[i][0], MSGS[i][0] + 0.25))
        x = 60 if side == "me" else W - 60 - b.width
        place(im, b, x + b.width / 2, y - b.height / 2 + (1 - q) * 40, lerp(0.85, 1, q))
        y -= b.height + 24
        if y < 260: break
    # header
    d.rectangle([0, 0, W, 230], fill=TEAL)
    d.ellipse([W - 190, 80, W - 70, 200], fill=TEAL_G)
    place(im, sp("الشلّة", 56, LIGHT, 900), W - 300, 120)
    place(im, sp("سامر، ليان، إنت", 32, SAGE, 500), W - 310, 180)
    # input bar
    d.rectangle([0, 1690, W, H], fill=(246, 248, 247))
    d.rounded_rectangle([40, 1730, W - 160, 1830], 50, fill=WHITE)
    d.ellipse([W - 140, 1730, W - 40, 1830], fill=TEAL)
    # notification drop
    if 8.0 <= t < 9.4:
        q = eo(prog(t, 8.0, 8.3)) * (1 - eio(prog(t, 9.1, 9.4)))
        c = rgba_canvas(W, 260); notif(c, W / 2, 130, 1.15)
        n = c.im.resize((W, 260), Image.LANCZOS)
        place(im, n, W / 2, lerp(-150, 330, q))
    if t < 1.4:
        hk = text_sprite("الشلة بتستناك", 84, TEAL, pad=10); pv = text_sprite("POV", 48, CHARCOAL, pad=6)
        bg = Image.new("RGBA", (hk.width + 80, hk.height + pv.height + 50), LIME + (255,))
        bg.paste(pv, ((bg.width - pv.width) // 2, 18), pv); bg.paste(hk, (40, pv.height + 25), hk)
        bg = hard_shadow(bg, 12, 12, CHARCOAL)
        place(im, bg, W / 2, 900, back(prog(t, 0.0, 0.25)), rot=-3)
    return grain(im, 4, t)

def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 11.6, 100, chords=((60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)), drums=True, amp=0.55)
    for t0, side, _, _ in MSGS:
        add(b, pop(0.35) if side == "them" else sine(1200, 0.08, 0.2, 0.03), t0)
    add(b, chime(0.8), 8.0)
    music(b, 11.6, DUR, 100, drums=False, amp=0.7); add(b, chime(0.4), 11.7)
    return b
if __name__ == "__main__": main("b4_r15_chat", DUR, frame, audio)
