"""Batch 04 / reel14 (terminal console): لو الكافيه كان كمبيوتر"""
from common import *
DUR = 13.0
BG = (6, 16, 16)
GREEN = (120, 230, 170); RED_T = (255, 90, 80); DIM = (70, 110, 105)
LINES = [  # (start time, text, color, type speed chars/s)
    (1.6, "> تشغيل cafe.exe", DIM, 30),
    (2.3, "> طلب #١٢ جاهز", LIGHT, 30),
    (3.0, "> جاري المناداة: حمّوووودة!", LIGHT, 34),
    (4.0, "> ٥ زباين قاموا… ولا واحد حمّودة", RED_T, 34),
    (5.1, "> القهوة عم تبرد: ٣٨°", RED_T, 30),
    (5.9, "ERROR 404: الزبون مش موجود", RED_T, 60),
    (7.3, "> الحل: تثبيت رنّة", LIME, 30),
    (9.0, "> طلب #١٢ جاهز: إشعار للتلفون", LIGHT, 34),
    (9.9, "> الزبون وصل خلال ١٢ ثانية", LIME, 34),
    (10.6, "> صريخ: ٠  |  أعصاب: ١٠٠٪", LIME, 34),
]
TITLE1 = text_sprite("لو الكافيه", 130, LIGHT)
TITLE2 = text_sprite("كان كمبيوتر", 150, LIME)
LOGO = brand("vertical_light", 360); LOGO = LOGO.resize((360, int(360 * LOGO.height / LOGO.width)), Image.LANCZOS)
CTA = text_sprite("ابعتها لصاحبك اللي", 66, LIGHT); CTA2 = text_sprite("بيصلّح كل شي بـ Restart", 66, LIME)
_cache = {}
def tsp(s, col, size=54):
    k = (s, col, size)
    if k not in _cache: _cache[k] = text_sprite(s, size, col, w=800)
    return _cache[k]

def frame(t):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # scanlines
    for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(10, 22, 22))
    if t < 1.6:
        q1 = back(prog(t, 0.05, 0.35)); q2 = back(prog(t, 0.35, 0.65))
        place(im, TITLE1, W / 2, 820, q1); place(im, TITLE2, W / 2, 1010, q2)
        if t > 1.2: im = glitch(im, 1 - prog(t, 1.2, 1.6), int(t * 40))
        return grain(im, 6, t)
    if t < 11.6:
        # window chrome
        d.rounded_rectangle([50, 150, W - 50, 1780], 30, outline=TEAL_G, width=4)
        d.rectangle([52, 152, W - 52, 230], fill=(14, 40, 40))
        for i, col in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]): d.ellipse([W - 110 - i * 50, 175, W - 80 - i * 50, 205], fill=col)
        place(im, tsp("cafe — terminal", DIM, 36), 220, 192)
        y = 320; last = None
        for t0, s, col, sp in LINES:
            if t < t0: break
            n = min(len(s), int((t - t0) * sp) + 1)
            part = s[:n]
            if s.startswith("ERROR"):
                blink = int(t * 6) % 2 == 0 and t < t0 + 1.2
                d.rectangle([80, y - 45, W - 80, y + 45], fill=(90, 20, 20) if blink else (50, 14, 14))
            spr = tsp(part, col)
            im.paste(spr, (int(W - 90 - spr.width), int(y - spr.height / 2)), spr)
            last = (y, spr.width)
            if s.endswith("رنّة") and t > t0 + 0.6:
                # progress bar
                p = eio(prog(t, t0 + 0.6, t0 + 1.5)); by = y + 80
                d.rectangle([110, by - 20, W - 110, by + 20], outline=LIME, width=3)
                d.rectangle([W - 114 - (W - 228) * p, by - 16, W - 114, by + 16], fill=LIME)
                place(im, tsp(f"{int(p * 100)}٪", LIGHT, 40), 160, by + 60)
                y += 150
            y += 140
        if last and int(t * 3) % 2 == 0:
            ly, lw = last
            d.rectangle([W - 110 - lw - 30, ly - 30, W - 110 - lw - 8, ly + 30], fill=LIME)
        g = max(0, 1 - abs(t - 5.95) / 0.25)
        im = glitch(im, g, int(t * 50))
        return grain(im, 6, t)
    u = t - 11.6
    place(im, LOGO, W / 2, 800, lerp(0.8, 1, eo(u / 0.4)), alpha=clamp(u / 0.3))
    place(im, CTA, W / 2, 1260, alpha=clamp((u - 0.3) / 0.3)); place(im, CTA2, W / 2, 1360, alpha=clamp((u - 0.5) / 0.3))
    return grain(im, 6, t)

def audio():
    b = buf(DUR + 0.5)
    add(b, whoosh(0.3, 0.3), 0.0); add(b, kick(0.6), 0.05); add(b, kick(0.6), 0.35)
    for t0, s, col, sp in LINES:
        n = len(s)
        for k in range(0, n, 2): add(b, tick(0.10, 3200 + (k % 5) * 200), t0 + k / sp)
    for i in range(6): add(b, sine(220 if i % 2 else 180, 0.18, 0.25, 0.1), 5.9 + i * 0.2)
    music(b, 1.6, 5.9, 120, chords=((45, 48, 52), (43, 47, 50)), drums=True, amp=0.5)
    music(b, 7.3, 11.6, 120, chords=((57, 61, 64), (59, 62, 66)), drums=True, amp=0.6)
    add(b, chime(0.7), 9.0)
    music(b, 11.6, DUR, 100, drums=False, amp=0.7); add(b, chime(0.4), 11.7)
    return b
if __name__ == "__main__": main("b4_r14_terminal", DUR, frame, audio)
