"""Batch 06 / reel23 (chat UI): جروب شغيلة الكافيه"""
from common import *
from b5_common import endcard
DUR = 13.0
BGC = (236, 241, 239); MINE = (220, 248, 140)
NAMECOL = {"سامي": (0, 120, 110), "رنا": (190, 70, 120)}
MSGS = [  # (t, sender, text)  sender None = me (owner)
    (0.6, "سامي", "الكاونتر مسكّر من الزحمة"), (1.7, "رنا", "صوتي راح من كثر ما بنادي"),
    (2.8, "سامي", "وواحد أخذ طلب غيره"), (3.9, None, "طيب شو الحل؟"),
    (5.0, "رنا", "في إشي اسمه رنّة"), (5.9, "رنا", "الزبون بيمسح QR عالطاولة"),
    (6.8, "رنا", "وإحنا بنكبس «جاهز» وتلفونه برن"), (7.8, None, "يلا نجربها"),
    (8.6, "DAY", "بعد أسبوع"), (9.2, "سامي", "الكاونتر فاضي"), (9.9, "رنا", "وصوتي رجع"),
]
def bubble(sender, text):
    t = text_sprite(text, 50, CHARCOAL, w=500 if False else 800)
    if sender == "DAY":
        sp = text_sprite(text, 38, (90, 100, 100)); im = Image.new("RGBA", (sp.width + 50, sp.height + 16), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 20, fill=(215, 226, 222)); im.paste(sp, (25, 8), sp); return im
    nm = text_sprite(sender, 36, NAMECOL[sender]) if sender else None
    w = max(t.width, nm.width if nm else 0) + 60; h = t.height + (nm.height - 6 if nm else 0) + 30
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=MINE if sender is None else WHITE)
    y = 12
    if nm: im.paste(nm, (w - nm.width - 26, y - 6), nm); y += nm.height - 12
    im.paste(t, (w - t.width - 30, y), t); return sticker(im, border=0, shadow=(0, 4), shadow_alpha=30)
B = [bubble(s, x) for _, s, x in MSGS]
HDR1 = text_sprite("شغيلة الكافيه", 54, WHITE); HDR2 = text_sprite("سامي، رنا، إنت", 34, (200, 225, 220))
HOOK = text_sprite("يا صاحب الكافيه،", 50, CHARCOAL); HOOK2 = text_sprite("هاد جروب موظفينك الساعة ٨ الصبح", 44, CHARCOAL)
TYP = text_sprite("بيكتب…", 34, (200, 225, 220))
def frame(t):
    if t >= 10.8:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - 10.8); return grain(im, 5, t)
    im = Image.new("RGBA", (W, H), BGC + (255,)); d = ImageDraw.Draw(im)
    for gy in range(260, H, 90):
        for gx in range(40 + (gy // 90 % 2) * 45, W, 90): d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(222, 230, 227))
    # stack bubbles bottom-up
    shown = [(i, m) for i, m in enumerate(MSGS) if t >= m[0]]
    y = 1700; pos = []
    for i, m in reversed(shown):
        sp = B[i]; y -= sp.height / 2; pos.append((i, m, y)); y -= sp.height / 2 + 22
    for i, (t0, s, _), yy in pos:
        sp = B[i]; q = back(prog(t, t0, t0 + 0.25))
        x = W / 2 if s == "DAY" else (W - 50 - sp.width / 2 if s is None else 50 + sp.width / 2)
        place(im, sp, x, yy + (1 - clamp(q)) * 40, max(0.05, q), alpha=clamp(q * 2))
    d.rectangle([0, 0, W, 250], fill=TEAL); d.ellipse([W - 190, 110, W - 70, 230], fill=LIME)
    place(im, text_sprite("ش", 60, TEAL), W - 130, 168)
    nxt = [m for m in MSGS if m[0] > t and m[0] - t < 0.5 and m[1] not in (None, "DAY")]
    place(im, HDR1, W - 230 - HDR1.width / 2, 140); place(im, TYP if nxt else HDR2, W - 230 - (TYP if nxt else HDR2).width / 2, 205)
    d.rectangle([0, 1790, W, H], fill=(240, 244, 242)); d.rounded_rectangle([40, 1815, W - 170, 1895], 40, fill=WHITE)
    d.ellipse([W - 150, 1810, W - 50, 1910], fill=TEAL)
    if t < 2.6:
        a = eo(prog(t, 0, 0.3)) * (1 - eo(prog(t, 2.3, 2.6)))
        d.rounded_rectangle([90, 290, W - 90, 490], 40, fill=LIME); place(im, HOOK, W / 2, 345); place(im, HOOK2, W / 2, 430)
    return grain(im, 4, t)
def audio():
    b = buf(DUR + 0.5)
    music(b, 0, 10.8, 96, chords=((57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 55, 59)), drums=True, amp=0.5)
    for t0, s, _ in MSGS: add(b, sine(1320 if s is None else 990, 0.08, 0.22, 0.08), t0); add(b, sine(1760, 0.06, 0.12, 0.06), t0 + 0.05)
    add(b, whoosh(0.3, 0.3), 8.5); add(b, chime(0.7), 9.2)
    music(b, 10.8, DUR, 116, amp=0.7)
    return b
if __name__ == "__main__": main("b6_r23_chat", DUR, frame, audio)
