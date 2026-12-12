"""Style 2: Neon glow kinetic text. Dark screen, words pop one by one on the beat inside glowing boxes."""
from common import *

DUR, BPM = 7.5, 120
BEAT = 60 / BPM
BG = (8, 18, 18)

def glow(base, neon, strength=1.0):
    small = neon.resize((W // 2, H // 2), Image.BILINEAR)
    wide = np.asarray(small.filter(ImageFilter.GaussianBlur(26)).resize((W, H), Image.BILINEAR), np.float32)
    tight = np.asarray(small.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32)
    out = np.asarray(base, np.float32) + wide * 0.9 * strength + tight * 0.45 + np.asarray(neon, np.float32) * 0.85
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

def flicker(t, t0):
    """Neon tube switching on: quick on/off then steady."""
    u = t - t0
    if u < 0: return 0.0
    if u > 0.22: return 1.0
    return 1.0 if int(u * 45) % 3 != 1 else 0.15

WORDS_A = [("كم مرة", LIGHT, 120), ("نادوا اسمك", LIGHT, 120), ("غلط؟", LIME, 210)]
WORDS_B = [("مع رنّة", LIME, 150), ("تلفونك", LIGHT, 130), ("بناديك", LIME, 210)]
SPR_A = [text_sprite(s, z, c) for s, c, z in WORDS_A]
SPR_B = [text_sprite(s, z, c) for s, c, z in WORDS_B]
TAG = text_sprite("رنّة… طلبك بناديلك", 70, LIME)
LOGO = brand("vertical_light", 400)
LOGO = LOGO.resize((400, int(400 * LOGO.height / LOGO.width)), Image.LANCZOS)

def word_stack(neon, sprites, t, t0, ys, box_last=True):
    d = ImageDraw.Draw(neon)
    for i, sp in enumerate(sprites):
        ts = t0 + i * BEAT * 2
        f = flicker(t, ts)
        if f <= 0: continue
        q = back(prog(t, ts, ts + 0.2))
        place(neon, sp, W / 2, ys[i], lerp(1.4, 1.0, clamp(q)), alpha=f)
        if box_last and i == len(sprites) - 1:
            bw, bh = sp.width + 90, sp.height + 30
            k = eo(prog(t, ts + 0.1, ts + 0.45))
            col = tuple(int(v * f) for v in LIME)
            x0, y0 = W / 2 - bw / 2, ys[i] - bh / 2
            # box draws itself around the word
            per = 2 * (bw + bh) * k
            segs = [((x0, y0), (x0 + bw, y0)), ((x0 + bw, y0), (x0 + bw, y0 + bh)), ((x0 + bw, y0 + bh), (x0, y0 + bh)), ((x0, y0 + bh), (x0, y0))]
            for (a, b) in segs:
                L = math.dist(a, b)
                if per <= 0: break
                r = min(1, per / L)
                d.line([a, (a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)], fill=col, width=7)
                per -= L

def waveform(neon, t, y=1660, energy=1.0):
    d = ImageDraw.Draw(neon)
    n = 41
    for i in range(n):
        x = 140 + i * (W - 280) / (n - 1)
        beatp = math.exp(-((t % BEAT) / BEAT) * 4)
        h = (20 + 90 * abs(math.sin(i * 0.9 + t * 7)) * (0.4 + 0.6 * beatp) * math.exp(-((i - n / 2) / 13) ** 2)) * energy
        col = mix(TEAL_G, LIME, 1 - abs(i - n / 2) / (n / 2))
        d.rounded_rectangle([x - 6, y - h, x + 6, y + h], 6, fill=col)
    # playhead + time
    px = 140 + ((t / DUR) % 1) * (W - 280)
    d.line([(px, y - 130), (px, y + 130)], fill=LIGHT, width=4)

def grid(base, t):
    d = ImageDraw.Draw(base)
    off = (t * 40) % 90
    for x in range(0, W + 90, 90):
        d.line([(x, 0), (x, H)], fill=(14, 34, 34), width=2)
    for y in range(-90, H + 90, 90):
        d.line([(0, y + off), (W, y + off)], fill=(14, 34, 34), width=2)

def frame(t):
    base = Image.new("RGB", (W, H), BG)
    grid(base, t)
    neon = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(neon)
    if t < 3.2:
        top = text_sprite("وانت مستني قهوتك…", 52, TEAL_G, w=800) if False else None
        word_stack(neon, SPR_A, t, 0.15, [H / 2 - 300, H / 2 - 120, H / 2 + 130])
        waveform(neon, t, energy=0.6)
    elif t < 5.8:
        u = t - 3.2
        word_stack(neon, SPR_B, t, 3.35, [H / 2 - 500, H / 2 - 310, H / 2 + 520])
        # phone outline with ring pulses
        cx, cy = W / 2, H / 2 + 130
        k = eo(prog(t, 3.3, 3.7))
        pw, ph = 250 * k, 470 * k
        if k > 0.01:
            d.rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], 40, outline=LIGHT, width=7)
            d.rounded_rectangle([cx - 40 * k, cy - ph / 2 + 22, cx + 40 * k, cy - ph / 2 + 36], 7, fill=LIGHT)
        if t > 4.2:
            for i in range(3):
                p = ((t - 4.2) * 1.2 + i / 3) % 1
                r = 160 + p * 300
                d.arc([cx - r, cy - r, cx + r, cy + r], -50, 50, fill=tuple(int(v * (1 - p)) for v in LIME), width=8)
                d.arc([cx - r, cy - r, cx + r, cy + r], 130, 230, fill=tuple(int(v * (1 - p)) for v in LIME), width=8)
            # notification bar inside phone
            q = back(prog(t, 4.2, 4.5))
            nw = 210 * clamp(q)
            d.rounded_rectangle([cx - nw / 2, cy - 150, cx + nw / 2, cy - 60], 20, outline=LIME, width=5)
            if q > 0.8:
                place(neon, text_sprite("طلبك جاهز!", 34, LIME), cx, cy - 105)
        waveform(neon, t, energy=1.0)
    else:
        u = t - 5.8
        f = flicker(t, 5.85)
        place(base, LOGO, W / 2, 820, lerp(0.8, 1, eo(prog(u, 0, 0.4))), alpha=f)
        place(neon, TAG, W / 2, 1260, alpha=flicker(t, 6.2))
        waveform(neon, t, energy=0.5)
    out = glow(base, neon, 1.0)
    # glitch hits on the scene changes
    g = max(0, 1 - abs(t - 3.2) / 0.12) + max(0, 1 - abs(t - 5.8) / 0.12)
    out = glitch(out, min(1, g), int(t * 30))
    return grain(out, 8, t)

def audio():
    b = buf(DUR + 0.5)
    t = 0.0
    while t < DUR - 0.3:   # dark synthwave pulse
        add(b, kick(0.6), t)
        add(b, hat(0.06), t + BEAT / 2)
        if int(t / BEAT) % 2 == 1: add(b, clap(0.14), t)
        t += BEAT
    for k in range(int(DUR / (BEAT / 2))):  # bass arpeggio
        tt = k * BEAT / 2
        m = [33, 33, 45, 33, 36, 36, 48, 36][k % 8]
        add(b, sine(note(m), 0.3, 0.22, 0.18), tt)
    for i in range(3): add(b, tick(0.3, 3000), 0.15 + i * BEAT * 2)
    for i in range(3): add(b, tick(0.3, 3000), 3.35 + i * BEAT * 2)
    add(b, whoosh(0.3, 0.4), 3.08); add(b, whoosh(0.3, 0.4), 5.68)
    add(b, chime(0.6), 4.2)
    add(b, pad((57, 60, 64), 1.8, 0.05), 5.8)
    return b

if __name__ == "__main__":
    main("style2_neon", DUR, frame, audio)
