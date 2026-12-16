"""Style sample v2: cinematic documentary + Arabic voice-over (piper ar_JO-kareem) (story captions + dark illustrated cutaways + one lime thread line)."""
from common import *
from b5_common import endcard
DUR = 18.0
SEG = [0, 3.5, 7.0, 12.8, 14.7]
ys, xs = np.mgrid[0:H, 0:W]
VIG = np.clip(1 - (((xs - W / 2) / (W * 0.75)) ** 2 + ((ys - H / 2) / (H * 0.62)) ** 2), 0, 1)[..., None].astype(np.float32)
def bg(top, bot):
    g = np.linspace(0, 1, H)[:, None, None]; a = np.array(top, np.float32) * (1 - g) + np.array(bot, np.float32) * g
    return np.broadcast_to(a, (H, W, 3)).copy()
BASE = bg((34, 88, 88), (10, 32, 34))
SIL = (6, 10, 11)
CAP = [  # (t0, t1, words)
    (0.3, 3.4, "كل يوم الساعة ٨ الصبح"), (3.7, 6.9, "نفس المشهد بيتكرر عند الكاونتر"),
    (7.1, 9.9, "وزبون جديد بيفوت، بيشوف الزحمة"), (9.9, 12.7, "وبيطلع… وما بيرجع"), (12.9, 14.6, "إلا إذا…"),
]
def person(d, x, y, s):
    d.ellipse([x - 34 * s, y - 230 * s, x + 34 * s, y - 160 * s], fill=SIL)
    d.rounded_rectangle([x - 62 * s, y - 165 * s, x + 62 * s, y + 40 * s], int(40 * s), fill=SIL)
    d.rectangle([x - 40 * s, y + 20 * s, x - 8 * s, y + 200 * s], fill=SIL); d.rectangle([x + 8 * s, y + 20 * s, x + 40 * s, y + 200 * s], fill=SIL)
def scene(t):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    if t < 3.5:  # empty cafe, morning light through window
        d.polygon([(620, 300), (980, 300), (1080, 1400), (500, 1400)], fill=(30, 70, 70, 90))
        d.rectangle([0, 1250, W, 1330], fill=SIL); d.rectangle([60, 1330, 140, 1700], fill=SIL); d.rectangle([W - 140, 1330, W - 60, 1700], fill=SIL)
        for k in range(3): d.rounded_rectangle([200 + k * 200, 1150, 300 + k * 200, 1250], 20, fill=SIL)
    elif t < 7.0:  # crowd at counter
        d.rectangle([120, 500, W - 120, 1100], fill=(120, 170, 160, 255)); d.rectangle([0, 1100, W, 1180], fill=SIL)
        for k in range(9): person(d, 90 + k * 115 + 20 * math.sin(k * 3), 1500 + (k % 2) * 60, 1.15 + (k % 3) * 0.08)
    elif t < 12.8:  # one person leaving through door
        d.rectangle([330, 500, 750, 1700], fill=(40, 90, 90)); d.rectangle([350, 520, 730, 1700], fill=(170, 200, 190))
        p = prog(t, 9.6, 12.4); person(d, 540, 1500 - p * 80, 1.4 - p * 0.6)
    return im
def thread_pts(t):
    """One lime line that travels through all scenes."""
    if t < 3.5:   pts = [(W * (1 - u), 1230 + 30 * math.sin(u * 9)) for u in np.linspace(0, prog(t, 0.2, 3.0), 60)]
    elif t < 7.0: pts = [(60 + u * 960, 1050 - 90 * math.sin(u * 7) ** 2) for u in np.linspace(0, prog(t, 3.6, 6.4), 60)]
    elif t < 12.8: pts = [(540 + 160 * math.sin(u * 5), 1750 - u * 1250) for u in np.linspace(0, prog(t, 7.1, 12.2), 60)]
    else:
        p = prog(t, 12.8, 13.9); pts = [(540 + 230 * math.cos(a), 600 + 230 * math.sin(a)) for a in np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * p, 80)]
    return pts
WORDS = {i: [text_sprite(w, 88, WHITE, stroke=4, stroke_color=(0, 0, 0), pad=6) for w in s.split(" ")] for i, (_, _, s) in enumerate(CAP)}
WORDS_L = {i: [text_sprite(w, 88, LIME, stroke=4, stroke_color=(0, 0, 0), pad=6) for w in s.split(" ")] for i, (_, _, s) in enumerate(CAP)}
def captions(im, t):
    for i, (t0, t1, s) in enumerate(CAP):
        if t0 <= t < t1:
            band = Image.new("RGBA", (W, 300), (0, 0, 0, 120)); im.alpha_composite(band, (0, 1000))
            ws = WORDS[i]; n = len(ws); per = (t1 - t0 - 0.6) / n; shown = int((t - t0) / per) + 1
            lines = [[]]; wsum = 0
            for k in range(min(n, shown)):
                if wsum + ws[k].width > 900: lines.append([]); wsum = 0
                lines[-1].append(k); wsum += ws[k].width + 18
            for li, line in enumerate(lines):
                tot = sum(ws[k].width + 18 for k in line); x = W / 2 + tot / 2
                for k in line:
                    sp = (WORDS_L[i] if k == shown - 1 else WORDS)[i] if False else (WORDS_L[i][k] if k == shown - 1 else ws[k])
                    q = back(prog(t, t0 + k * per, t0 + k * per + 0.15))
                    place(im, sp, x - ws[k].width / 2, 1120 + li * 120 - (1 - clamp(q)) * 20, max(0.05, q)); x -= ws[k].width + 18
def frame(t):
    if t >= 14.7:
        im = Image.new("RGBA", (W, H), TEAL + (255,)); endcard(im, t - 14.7); return grain(im, 8, t)
    seg = SEG; k = max(i for i in range(4) if t >= seg[i]); u = prog(t, seg[k], seg[k + 1])
    zoom = 1.0 + 0.08 * u  # slow push-in (Ken Burns)
    arr = BASE.copy()
    layer = scene(t); d = ImageDraw.Draw(layer)
    pts = thread_pts(t)
    if len(pts) > 1:
        d.line(pts, fill=LIME, width=9, joint="curve"); x, y = pts[-1]; d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=LIME)
    if t >= 12.8 and prog(t, 12.8, 13.9) >= 1:
        place(layer, text_sprite("رنّ", 200, LIME), W / 2, 600, max(0.01, back(prog(t, 13.9, 14.2))))
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA"); im.alpha_composite(layer)
    if zoom > 1:
        cw, ch = int(W / zoom), int(H / zoom); im = im.crop(((W - cw) // 2, (H - ch) // 2, (W + cw) // 2, (H + ch) // 2)).resize((W, H), Image.BICUBIC)
    a = np.asarray(im.convert("RGB"), np.float32) * (0.5 + 0.5 * VIG)
    fade = min(1, min(abs(t - s) for s in seg[1:]) / 0.25)  # dip to black between scenes
    a *= 0.15 + 0.85 * fade if t > 0.3 else prog(t, 0, 0.3)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    captions(im, t)
    d2 = ImageDraw.Draw(im); d2.rectangle([0, 0, W, 110], fill=(0, 0, 0)); d2.rectangle([0, H - 110, W, H], fill=(0, 0, 0))  # letterbox
    return grain(im, 12, t)
def audio():
    import wave as _w
    b = buf(DUR + 0.5)
    for k in range(9): add(b, pad(((50, 57, 60), (48, 55, 60), (45, 52, 57), (47, 54, 59))[k % 4], 2.2, 0.045), k * 2.0)
    for k in range(int(14.7 / 0.75)): add(b, sine(55, 0.4, 0.16, 0.35), k * 0.75)
    for x in (3.5, 7.0, 12.8): add(b, whoosh(0.6, 0.18), x - 0.3)
    add(b, chime(0.7), 13.9); music(b, 14.7, DUR, 110, amp=0.4)
    for i, t0 in enumerate((0.3, 3.7, 7.1, 12.9, 15.0)):
        with _w.open(f"{os.path.dirname(SDIR)}/vo/doc/vof{i}.wav") as f:
            v = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
        add(b, v * 0.9, t0)
    return b
if __name__ == "__main__": main("b7_doc_vo", DUR, frame, audio)
