"""Captions, overlays, sound and end card for the New Year reel -> /tmp/lk/ny/out/final.mp4. STILLS="t,t" writes preview frames only."""
import json, os, subprocess, sys, wave
HERE = os.path.dirname(os.path.abspath(__file__)); RS = os.path.dirname(HERE); sys.path.insert(0, RS)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import lib
W, H, FPS = 1080, 1920, 24; VD = '/tmp/lk/ny'; OUT = VD + '/out'; os.makedirs(OUT, exist_ok=True)
def font(s, w=900): return ImageFont.truetype(RS + '/fonts/Tajawal-%d.ttf' % w, s)
TEAL = (0, 70, 70); BG = (0, 67, 76); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26); RED = (224, 52, 43)
P = json.load(open(VD + '/plan.json')); st, du, END, shots = P['starts'], P['durs'], P['end'], P['shots']
CAPS = {0: ('الليلة مسموح الكل يصرّخ!', 'يصرّخ'), 2: ('بس باقي السنة… ليش موظفك بيصرّخ؟', 'بيصرّخ'), 3: ('بسنة 2027… كبسة وحدة.', '2027'),
        4: ('وتليفون الزبون بيرنّ لحاله.', 'بيرنّ'), 5: ('كل سنة… ومحلّك أهدى.', 'أهدى')}
CHIPS = {'NY_SHOUT': ('يا محمد! يا محمد!', 0.35, RED), 'S5': ('جاهز', 0.9, None)}
def T(d, xy, s, f, fill, anchor='mm', **k): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar', **k)
_d = ImageDraw.Draw(Image.new('L', (1, 1)))
def tw(s, f): return _d.textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def back(x): x = max(0, min(1, x)); return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2
strip = lambda w: w.strip('.،:؟!…')
WORDS = {}
for i, (s, _) in CAPS.items():
    ws = s.replace('…', ' ').split(); tot = sum(map(len, ws)); a = 0; WORDS[i] = []
    for w in ws: WORDS[i].append((w, st[i] + du[i] * a / tot * 0.92)); a += len(w)
F5, F8 = font(62, 500), font(62, 800)
def caption(im, t):
    for i, ws in WORDS.items():
        if not st[i] - 0.05 <= t <= st[i] + du[i] + 0.25: continue
        d = ImageDraw.Draw(im); rows = [[]]
        for w in ws:
            if rows[-1] and tw(' '.join(x[0] for x in rows[-1] + [w]), F5) > 760: rows.append([])
            rows[-1].append(w)
        for r, row in enumerate(rows):
            gap = 22 + tw(' ', F5); widths = [tw(w, F8 if strip(w) == CAPS[i][1] else F5) for w, _ in row]
            x = W / 2 + (sum(widths) + gap * (len(row) - 1)) / 2; y = 310 + r * 96
            for (w, t0), wl in zip(row, widths):
                if t >= t0:
                    cx = x - wl / 2; yy = y + (1 - ease((t - t0) / 0.15)) * 25
                    if strip(w) == CAPS[i][1]:
                        d.rounded_rectangle((cx - wl / 2 - 14, yy - 42, cx + wl / 2 + 14, yy + 42), 16, fill=LIME); T(d, (cx, yy), w, F8, TEAL)
                    else: T(d, (cx, yy), w, F5, (255, 255, 255), stroke_width=5, stroke_fill=(10, 25, 25))
                x -= wl + gap
def pop(im, lay, x, y, a):
    if a <= 0: return
    s = back(a); lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s)))); im.paste(lay, (int(x - lay.width / 2), int(y - lay.height / 2)), lay)
def pill(s, col, fg, f):
    lay = Image.new('RGBA', (int(tw(s, f) + 100), 124), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lay.width - 1, 123), 62, fill=col + (255,)); T(d, (lay.width / 2, 64), s, f, fg); return lay
icon = Image.open(RS + '/brand/icon.png').convert('RGBA').resize((130, 130)); logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
logo = logo.resize((int(logo.width * 448 / logo.height), 448), Image.LANCZOS)
def notif():
    lay = Image.new('RGBA', (900, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.rounded_rectangle((0, 10, 899, 229), 50, fill=(250, 250, 250, 245)); lay.paste(icon, (730, 55), icon)
    T(d, (700, 85), 'رنّة', font(56), CH, 'rm'); T(d, (60, 85), 'الآن', font(36, 500), (120, 120, 120), 'lm'); T(d, (700, 160), 'طلبك رقم 27 جاهز!', font(54, 800), TEAL, 'rm'); return lay
NOTIF = notif(); CHIP = {k: pill(s, c or LG, LG if c else TEAL, font(50, 800)) for k, (s, _, c) in CHIPS.items()}
BTN = pill('اكتب رنّة بالكومنت', LG, TEAL, font(56, 800))
SHADE = Image.fromarray(np.repeat((np.clip((600 - np.arange(H)) / 110, 0, 1) * 255).astype(np.uint8)[:, None], W, 1))
CLOCK = pill('31 ديسمبر، الساعة 11:59', RED, LG, font(46, 800))
rng = np.random.default_rng(27); CF = [(rng.uniform(0, W), rng.uniform(-900, 1700), rng.uniform(150, 330), rng.uniform(0, 6), [LIME, (255, 194, 58), (255, 90, 69), LG][k % 4]) for k in range(60)]
def endcard(t):
    im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
    for x, y, v, ph, col in CF:  # light confetti drifting behind the text
        yy = y + v * t; w = 13 * abs(np.cos(ph + t * 4)) + 3; xx = x + 18 * np.sin(ph + t * 2)
        if not (170 < xx < 910 and 330 < yy < 1330): d.rectangle((xx - w, yy - 8, xx + w, yy + 8), fill=col)
    pop(im, logo, W / 2, 590, min(1, 0.35 + t / 0.6)); a = ease((t - 0.45) / 0.4)
    if a > 0: T(d, (W / 2, 950 + (1 - a) * 30), 'جرّبها شهر ببلاش لمحلّك', font(76, 800), LIME)
    a = ease((t - 0.75) / 0.4)
    if a > 0: T(d, (W / 2, 1050 + (1 - a) * 30), 'وخلّي سنة 2027 بلا صريخ', font(52, 500), LG)
    pop(im, BTN, W / 2, 1190, (t - 1.15) / 0.4); return im
seq = [(n, k) for n, nf in shots for k in range(1, nf + 1)]; t0 = {}; a = 0
for n, nf in shots: t0[n] = a / FPS; a += nf
END3D = a / FPS; N = round(END * FPS)
def frame(fi):
    t = fi / FPS
    if fi >= len(seq): return endcard(t - END3D)
    n, k = seq[fi]; p = f'{VD}/frames/{n}_{k:04d}.png'
    if not os.path.exists(p): p = f'{VD}/frames/{n}_{k - 1:04d}.png'
    im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS); lt = t - t0[n]
    if n == 'NY_HOOK':  # tighter crop, and the clock that sets the scene from frame 1
        cw, chh = int(W / 1.14), int(H / 1.14); x0 = (W - cw) // 2; y0 = int((H - chh) * 0.62); im = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + chh))
        pop(im, CLOCK, W / 2, 440, 1)
    if n == 'NY_SHOUT':  # soften the wall sign behind the captions
        im = Image.composite(Image.blend(im.resize((90, 160), Image.BILINEAR).resize((W, H), Image.BICUBIC), Image.new('RGB', (W, H), (8, 30, 30)), 0.6), im, SHADE)
    if n in CHIPS: pop(im, CHIP[n], W / 2, 1330, (lt - CHIPS[n][1]) / 0.3)
    if n == 'S5b': pop(im, NOTIF, W / 2, 1130, (lt - 0.45) / 0.3)
    if n == 'NY_ZERO' and 10 <= k <= 14: im = Image.blend(im, Image.new('RGB', im.size, (255, 246, 220)), 0.45 * (15 - k) / 5)
    caption(im, t); return im
if os.environ.get('STILLS'):
    for s in os.environ['STILLS'].split(','): frame(int(float(s) * FPS)).save(f'{OUT}/s_{float(s):05.2f}.jpg')
    sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', OUT + '/video.mp4'], stdin=subprocess.PIPE)
for fi in range(N): ff.stdin.write(frame(fi).tobytes())
ff.stdin.close(); assert ff.wait() == 0
# ---------- sound
SR = 44100; b = lib.buf(END + 0.5)
def rd(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
lib.music(b, 0.0, END, bpm=104, amp=0.42, drums=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VD + '/cheer.mp3', '-ar', str(SR), '-ac', '1', VD + '/cheer.wav'], check=True); ch = rd(VD + '/cheer.wav'); ch = ch / np.abs(ch).max()
def cheer(at, dur, amp, fade=0.5):
    x = ch[:int(dur * SR)].copy(); k = min(int(fade * SR), len(x) // 2); x[:int(.05 * SR)] *= np.linspace(0, 1, int(.05 * SR)); x[-k:] *= np.linspace(1, 0, k); lib.add(b, x * amp, at)
cheer(0, st[1], 0.16); cheer(st[1], t0['NY_ZERO'] - st[1], 0.1); cheer(t0['NY_ZERO'], 2.3, 0.75, 0.9)
for o in P['onsets']: lib.add(b, lib.pop(0.3), st[1] + o)
for i in range(7): lib.add(b, rd(VD + '/vo/t%02d.wav' % i) * 1.6, st[i])
lib.add(b, lib.chime(0.45), t0['S5b'] + 0.45); lib.add(b, lib.chime(0.3), END3D + 0.1)
for n, (s, d0, c) in CHIPS.items(): lib.add(b, lib.pop(0.22), t0[n] + d0)
for n, amp in (('S5', 0.035), ('NY_CALM', 0.03)): lib.add(b, lib.whoosh(0.35, amp), t0[n] - 0.15)
lib.write_wav(OUT + '/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + '/video.mp4', '-i', OUT + '/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', '-movflags', '+faststart', OUT + '/final.mp4'], check=True)
print('OK', END, t0)
