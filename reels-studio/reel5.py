import sys, math
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from lib import *

DUR = 20.0
DARK = (24, 26, 22)
rng = np.random.RandomState(3)
CHAOS = rng.rand(400)

def wave_bars(c, y, t, amp, col, calm=False):
    n = 36
    for i in range(n):
        x = 90 + i * (W - 180) / (n - 1)
        if calm:
            h = 20 + 60 * (0.5 + 0.5 * math.sin(i * 0.4 + t * 3)) * amp
        else:
            h = 20 + 380 * CHAOS[(i * 7 + int(t * 20)) % 400] * amp
        c.rect(x - 9, y - h / 2, 18, h, col, r=9)

def frame(t):
    if t >= 17.0:
        c = C(OLIVE); endcard(c, t - 17.0, "محلك بيقدر يكون أهدى.", "رنّة لأصحاب الكافيهات والمطاعم والعيادات", cta="تواصل معنا وجرّبها بمحلك"); return c
    if t < 8.0:
        c = C(DARK)
        wave_bars(c, 1150, t, eo(prog(t, 0.5, 2.0)), mix(DARK, CLAY, 0.9))
        caption(c, 420, "سكّر عيونك.", t, 0.2, 90, IVORY, DARK, dur=2.0)
        caption(c, 420, "هاد صوت محلك\nالساعة 9 الصبح.", t, 2.6, 80, IVORY, DARK, dur=2.6)
        caption(c, 420, "وهاد اللي بيسمعه\nزبونك كمان.", t, 5.5, 80, (240, 190, 170), DARK, dur=2.2)
        return c
    if t < 9.0:
        c = C(DARK)
        q = eo(prog(t, 8.1, 8.6))
        c.text(W / 2, 960, "…", 120, mix(DARK, IVORY, q), 900)
        return c
    u = t - 9.0
    c = C(IVORY)
    # calm shop scene revealed by circle
    c.rect(0, 1250, W, 670, SAGE)
    pressed = u > 1.0
    person(c, 450, 1180, 0.75, OLIVE_D, SKIN[1], face="smile", look=1)
    c.rect(100, 900, 880, 360, CLAY, r=20)
    qr(c, 190, 900, 0.7)
    c.rect(560, 640, 340, 250, CHAR, r=24); c.rect(575, 655, 310, 220, WHITE, r=16)
    c.text(730, 700, "طلب 41", 36, CHAR, 800)
    c.pill_text(730, 800, "جاهز", 48, TEAL, (180, 215, 0) if pressed else LIME, padx=60)
    if pressed and u < 2.5: rings(c, 730, 800, u, OLIVE, 2, 140, 6)
    # customer comes calmly
    cx = lerp(1250, 900, eo(prog(u, 1.4, 2.6)))
    person(c, cx, 1700, 0.75, (120, 120, 160), SKIN[3], face="smile", look=-1)
    if u > 2.8: cup(c, 340, 900, 0.7, OLIVE, steam=1, t=t)
    wave_bars(c, 1830, t, 1.0, OLIVE, calm=True)
    if u > 3.5:
        items = ["زحمة أقل عالكاونتر", "بدون تطبيق للزبون", "ولا مناداة بالأسماء"]
        for i, s in enumerate(items):
            q = eo(prog(u, 3.5 + i * 0.6, 3.9 + i * 0.6))
            if q > 0: c.pill_text(W / 2 + (1 - q) * 200, 180 + i * 130, s, 54, IVORY, mix(IVORY, OLIVE, q))
    # iris reveal
    r = lerp(0, 1300, eio(prog(u, 0.0, 0.7)))
    if r < 1290:
        mask = Image.new("L", (W * S, H * S), 255)
        ImageDraw.Draw(mask).ellipse([(W / 2 - r) * S, (H / 2 - r) * S, (W / 2 + r) * S, (H / 2 + r) * S], fill=0)
        c.im.paste(DARK, (0, 0, W * S, H * S), mask)
    return c

def audio():
    b = buf(DUR)
    r = np.random.RandomState(5)
    # chaos 0.5 - 8: clatter, beeps, crowd-like noise
    n = int(7.5 * SR)
    noise = r.randn(n); crowd = np.convolve(noise, np.ones(120) / 120, mode="same") * 2.2
    crowd *= 0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 7))
    ramp = np.minimum(1, np.arange(n) / SR / 1.5)
    add(b, 0.35 * crowd * ramp, 0.5)
    tt = 0.8
    while tt < 7.8:
        k = r.randint(4)
        if k == 0: add(b, sine(r.choice([1800, 2400, 3100]), 0.15, 0.12, 0.05), tt)  # cup clink
        elif k == 1: add(b, sine(880, 0.25, 0.1, 0.2) + 0, tt)  # beep
        elif k == 2:
            m = int(0.35 * SR); ts = np.arange(m) / SR; f = 180 + 80 * r.rand() + 40 * np.sin(ts * 25)
            add(b, 0.13 * np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(m, 0.02, 0.15), tt)  # "shout"
        else: add(b, 0.2 * r.randn(int(0.08 * SR)) * env(int(0.08 * SR), 0.001, 0.02), tt)
        tt += 0.08 + r.rand() * 0.22
    # milk steamer hiss
    m = int(2 * SR); add(b, 0.12 * np.diff(np.concatenate([[0], r.randn(m)])) * np.hanning(m), 3.5)
    # silence 8-9, then chime
    add(b, chime(0.6), 9.05)
    add(b, pop(0.3), 10.0)
    music(b, 9.8, 17.2, 92, drums=False, amp=0.9)
    for i in range(3): add(b, pop(0.25), 12.5 + i * 0.6)
    music(b, 17.0, DUR, 92, drums=False, amp=0.8)
    add(b, chime(0.45), 17.1)
    return b

if __name__ == "__main__":
    write_wav("/tmp/r5.wav", audio())
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            frame(float(ts)).frame().save(f"/tmp/r5_{ts}.png")
    else:
        render(HERE + "/out/reel5.mp4", DUR, frame, "/tmp/r5.wav")
