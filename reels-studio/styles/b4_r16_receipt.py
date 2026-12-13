"""Batch 04 / reel16 (thermal receipt): فاتورة الانتظار"""
from common import *
DUR = 14.0
PAPER = (250, 249, 244); INK = (40, 40, 40); STAMP_R = (200, 40, 40)
ITEMS = [("وقوف عند الكاونتر", "٩ دقايق"), ("شو اسمك؟", "×٣"), ("اسمك غلط عالكاسة", "×١"),
         ("ناداوا حمّودة", "×٥"), ("قهوة باردة", "×١"), ("أعصاب", "صفر")]
ITEMS2 = [("وقوف", "٠ دقايق"), ("صريخ", "٠"), ("إشعار عالتلفون", "×١"), ("قهوة سخنة", "×١")]
_c = {}
def sp(s, size, col=INK, w=800):
    k = (s, size, col, w)
    if k not in _c: _c[k] = text_sprite(s, size, col, w=w, pad=4)
    return _c[k]

def receipt(items, title, total, n_show, width=900):
    rows = 3 + len(items) + 3
    h = 210 + 120 * len(items) + 380
    im = Image.new("RGBA", (width, h), PAPER + (255,)); d = ImageDraw.Draw(im)
    # zigzag bottom
    for x in range(0, width, 30): d.polygon([(x, h), (x + 15, h - 18), (x + 30, h)], fill=(0, 0, 0, 0))
    ic = brand("icon", 84).resize((84, 84), Image.LANCZOS); im.paste(ic, (width // 2 - 42, 24), ic)
    t1 = sp(title, 64, INK, 900); im.paste(t1, ((width - t1.width) // 2, 116), t1)
    d.line([(40, 215), (width - 40, 215)], fill=INK, width=3)
    y = 250
    for i, (a, b) in enumerate(items[:n_show]):
        sa, sb = sp(a, 54), sp(b, 54, INK, 900)
        im.paste(sa, (width - 50 - sa.width, y), sa); im.paste(sb, (50, y), sb)
        for x in range(50 + sb.width + 14, width - 60 - sa.width, 16): d.ellipse([x, y + 42, x + 6, y + 48], fill=(150, 150, 150))
        y += 120
    if n_show > len(items):
        d.line([(40, y + 10), (width - 40, y + 10)], fill=INK, width=3)
        st = sp("المجموع:", 60, INK, 900); im.paste(st, (width - 50 - st.width, y + 40), st)
        tt = sp(total, 64, INK, 900); im.paste(tt, (50, y + 40), tt)
        for k in range(36):  # barcode
            bw = 3 + (k * 7 % 5) * 2
            d.rectangle([150 + k * 16, y + 170, 150 + k * 16 + bw, y + 260], fill=INK)
    return im

def stamp(text, col, rot):
    s = text_sprite(text, 110, col, pad=10)
    im = Image.new("RGBA", (s.width + 80, s.height + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, im.width - 6, im.height - 6], 20, outline=col, width=10)
    im.paste(s, (40, 30), s)
    a = np.asarray(im).copy(); m = np.random.default_rng(4).random(a.shape[:2]) > 0.82
    a[m, 3] = (a[m, 3] * 0.3).astype(np.uint8)
    return Image.fromarray(a).rotate(rot, expand=True, resample=Image.BICUBIC)
ST1 = stamp("مرفوض", STAMP_R, 14); ST2 = stamp("مع رنّة ✓".replace("✓", "").strip(), TEAL, -10)
HOOK1 = text_sprite("طلعتلك", 90, LIGHT); HOOK2 = text_sprite("فاتورة الانتظار", 130, LIME)
LOGO = brand("vertical_light", 360); LOGO = LOGO.resize((360, int(360 * LOGO.height / LOGO.width)), Image.LANCZOS)
CTA = text_sprite("ابعته لصاحبك اللي دايماً بيستنى", 60, LIME)

def printer(d, y=330):
    d.rounded_rectangle([50, y - 150, W - 50, y + 20], 40, fill=CHARCOAL)
    d.rectangle([80, y - 10, W - 80, y + 8], fill=(10, 10, 10))
    d.ellipse([W - 200, y - 110, W - 160, y - 70], fill=LIME)

def frame(t):
    im = Image.new("RGB", (W, H), TEAL); d = ImageDraw.Draw(im)
    if t < 1.5:
        place(im, HOOK1, W / 2, 820, back(prog(t, 0.0, 0.25))); place(im, HOOK2, W / 2, 980, back(prog(t, 0.25, 0.55)))
        return grain(im, 6, t)
    if t < 7.5:
        u = t - 1.5
        n = min(len(ITEMS) + 1, int(u / 0.6) + 1)
        r = receipt(ITEMS, "فاتورة الانتظار", "يوم خربان", n)
        shown_h = min(r.height, 300 + n * 120 + (380 if n > len(ITEMS) else 0))
        crop = r.crop((0, 0, r.width, shown_h))
        jit = math.sin(t * 60) * 2 if u < len(ITEMS) * 0.6 + 0.6 else 0
        im.paste(crop, (int((W - r.width) / 2 + jit), 340), crop)
        printer(d)
        if t > 5.9:
            q = back(prog(t, 5.9, 6.15)); place(im, ST1, W / 2 + 60, 1200, lerp(2.0, 1.0, clamp(q)), alpha=clamp(q * 2))
        if t > 7.2: im = glitch(im, prog(t, 7.2, 7.5), int(t * 40))
        return grain(im, 6, t)
    if t < 11.8:
        u = t - 7.5
        n = min(len(ITEMS2) + 1, int(u / 0.55) + 1)
        r = receipt(ITEMS2, "مع رنّة", "أعصاب هادية", n)
        shown_h = min(r.height, 300 + n * 120 + (380 if n > len(ITEMS2) else 0))
        crop = r.crop((0, 0, r.width, shown_h))
        im.paste(crop, (int((W - r.width) / 2), 340), crop)
        printer(d)
        if t > 10.6:
            q = back(prog(t, 10.6, 10.85)); place(im, ST2, W / 2 - 40, 1560, lerp(2.0, 1.0, clamp(q)), alpha=clamp(q * 2))
        return grain(im, 6, t)
    u = t - 11.8
    place(im, LOGO, W / 2, 760, lerp(0.8, 1, eo(u / 0.4)), alpha=clamp(u / 0.3))
    place(im, CTA, W / 2, 1250, back(prog(u, 0.3, 0.6)))
    return grain(im, 6, t)

def audio():
    b = buf(DUR + 0.5)
    add(b, pop(0.4), 0.0); add(b, pop(0.4), 0.25)
    music(b, 1.5, 7.5, 96, chords=((57, 60, 64), (53, 57, 60)), drums=True, amp=0.5)
    for k in range(int(6 / 0.6)):
        for j in range(6): add(b, tick(0.09, 1500 + j * 90), 1.5 + k * 0.6 + j * 0.05)
    add(b, kick(0.9), 5.95); add(b, sine(90, 0.4, 0.4, 0.15), 5.95)
    add(b, whoosh(0.4, 0.35), 7.2)
    music(b, 7.5, 11.8, 108, chords=((60, 64, 67), (65, 69, 72)), drums=True, amp=0.6)
    for k in range(int(4 / 0.55)):
        for j in range(5): add(b, tick(0.08, 1700 + j * 90), 7.5 + k * 0.55 + j * 0.05)
    add(b, chime(0.7), 10.6)
    music(b, 11.8, DUR, 100, drums=False, amp=0.7); add(b, chime(0.4), 11.9)
    return b
if __name__ == "__main__": main("b4_r16_receipt", DUR, frame, audio)
