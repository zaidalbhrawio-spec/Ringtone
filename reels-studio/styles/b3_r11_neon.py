"""Batch 03 / reel11 (neon): POV ٧:٥٠ الصبح ودوامك ٨"""
from common import *
from style2_neon import glow, flicker, grid, waveform, word_stack, BG, LOGO, BEAT
import style2_neon; style2_neon.DUR = 11.0
DUR = 11.0
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
POV = text_sprite("POV:", 70, TEAL_G)
SA = [text_sprite(s, z, c) for s, c, z in [("دوامك الساعة ٨", LIGHT, 100), ("و٦ قدامك بالدور", LIGHT, 100), ("وما حدا سامع اسمك", LIME, 110)]]
SB = [text_sprite(s, z, c) for s, c, z in [("بس إنت طلبت", LIGHT, 110), ("ونزلت للسيارة", LIGHT, 110), ("ورنّ تلفونك", LIME, 150)]]
OK = text_sprite("وصلت عالوقت", 120, LIME)
TAG = text_sprite("رنّة… طلبك بناديلك", 70, LIME)
def clock_txt(t):
    m = 50 + min(9, int(eio(prog(t, 0.3, 4.2)) * 9))
    return f"07:{m:02d}"
def frame(t):
    base = Image.new("RGB", (W, H), BG); grid(base, t)
    neon = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(neon)
    if t < 4.4:
        place(neon, POV, W / 2, 230, alpha=flicker(t, 0.05))
        col = LIME if t < 2.5 else mix(LIME, (255, 70, 70), prog(t, 2.5, 4.0))
        place(neon, text_sprite(clock_txt(t), 230, col), W / 2, 480, alpha=flicker(t, 0.1))
        word_stack(neon, SA, t, 0.7, [H / 2 - 60, H / 2 + 110, H / 2 + 300])
        waveform(neon, t, energy=0.6 + 0.6 * prog(t, 2, 4.4))
    elif t < 8.6:
        u = t - 4.4
        word_stack(neon, SB, t, 4.5, [330, 500, 1500])
        cx, cy = W / 2, 1010; k = eo(prog(t, 4.5, 4.9)); pw, ph = 250 * k, 470 * k
        if k > 0.01:
            d.rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], 40, outline=LIGHT, width=7)
        if t > 6.0:
            for i in range(3):
                p = ((t - 6.0) * 1.2 + i / 3) % 1; r = 160 + p * 300; f = tuple(int(v * (1 - p)) for v in LIME)
                d.arc([cx - r, cy - r, cx + r, cy + r], -50, 50, fill=f, width=8); d.arc([cx - r, cy - r, cx + r, cy + r], 130, 230, fill=f, width=8)
            q = back(prog(t, 6.0, 6.3)); nw = 210 * clamp(q)
            d.rounded_rectangle([cx - nw / 2, cy - 150, cx + nw / 2, cy - 60], 20, outline=LIME, width=5)
            if q > 0.8: place(neon, text_sprite("طلبك جاهز!", 34, LIME), cx, cy - 105)
            place(neon, text_sprite("7:52", 60, LIGHT), cx, cy + 60, alpha=flicker(t, 6.3))
        if t > 7.3:
            f = flicker(t, 7.3); place(neon, OK, W / 2, 1720, lerp(1.3, 1, eo(prog(t, 7.3, 7.6))), alpha=f)
        waveform(neon, t, y=1850, energy=0.5)
    else:
        u = t - 8.6
        place(base, LOGO, W / 2, 820, lerp(0.8, 1, eo(prog(u, 0, 0.4))), alpha=flicker(t, 8.65))
        place(neon, TAG, W / 2, 1260, alpha=flicker(t, 9.0))
        waveform(neon, t, energy=0.5)
    out = glow(base, neon, 1.0)
    g = max(0, 1 - abs(t - 4.4) / 0.14) + max(0, 1 - abs(t - 8.6) / 0.12) + 0.5 * max(0, 1 - abs(t - 3.6) / 0.1)
    out = glitch(out, min(1, g), int(t * 30))
    return grain(out, 8, t)
def audio():
    b = buf(DUR + 0.5); t = 0.0
    while t < DUR - 0.3:
        add(b, kick(0.6), t); add(b, hat(0.06), t + BEAT / 2)
        if int(t / BEAT) % 2 == 1: add(b, clap(0.14), t)
        t += BEAT
    for k in range(int(DUR / (BEAT / 2))):
        m = [33, 33, 45, 33, 36, 36, 48, 36][k % 8] if k * BEAT / 2 < 4.4 else [38, 38, 50, 38, 41, 41, 53, 41][k % 8]
        add(b, sine(note(m), 0.3, 0.22, 0.18), k * BEAT / 2)
    for i in range(9): add(b, tick(0.3, 2200), 0.3 + i * 0.43)
    for i in range(3): add(b, tick(0.3, 3000), 0.7 + i * BEAT * 2); add(b, tick(0.3, 3000), 4.5 + i * BEAT * 2)
    add(b, whoosh(0.3, 0.4), 4.25); add(b, whoosh(0.3, 0.4), 8.45)
    add(b, chime(0.7), 6.0); add(b, pad((57, 60, 64), 2.2, 0.05), 8.6)
    return b
if __name__ == "__main__": main("b3_r11_neon", DUR, frame, audio)
