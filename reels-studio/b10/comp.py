import sys, os, json, subprocess, wave
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import lib
W, H, FPS = 1080, 1920, 24
FT = '/home/user/Ringtone/reels-studio/fonts/Tajawal-%d.ttf'
def font(s, w=900): return ImageFont.truetype(FT % w, s)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26); RED = (224, 52, 43)
R = sys.argv[1]; VD = f'/tmp/lk/{R}'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reels import R as REELS, END as ENDL
C0 = REELS[R]; LINES = C0['lines'] + [ENDL]
CFG = dict(caps=[l[1] for l in LINES], key=[l[2] for l in LINES], chips=C0['chips'], notif=C0['notif'], cal={})
caps = CFG['caps']; NL = len(caps)
P = json.load(open(VD + '/plan.json')); starts, durs, END, shots = P['starts'], P['durs'], P['end'], [tuple(x) for x in P['shots']]
STEP = 2
FR = VD+'/frames'; OUT = VD+'/out'; os.makedirs(OUT, exist_ok=True)
words = []
for i, L in enumerate(caps):
    ws = L.replace('…', ' ').replace('...', ' ').split(); tot = sum(len(w) for w in ws); acc = 0
    for j, w in enumerate(ws):
        words.append((i, j, w, starts[i]+durs[i]*acc/tot*0.92)); acc += len(w)
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
def T(d, xy, s, f, fill, anchor='mm', **k): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar', **k)
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
strip = lambda w: w.strip('.،:؟!…«»')
def caption(im, t):
    cur = None
    for i in range(NL-1):
        if starts[i]-0.05 <= t <= starts[i]+durs[i]+0.4: cur = i
    if cur is None: return
    ws = [w for w in words if w[0] == cur and w[3] <= t]
    if not ws: return
    f = font(62, 500); d = ImageDraw.Draw(im)
    allw = [w[2] for w in words if w[0] == cur]; rows = [[]]
    for w in allw:
        if tw(' '.join(rows[-1]+[w]), f) > 780 and rows[-1]: rows.append([w])
        else: rows[-1].append(w)
    k = 0
    for r, row in enumerate(rows):
        y = 540+r*92; full = tw(' '.join(row), f)+22*(len(row)-1); x = W/2+full/2
        for w in row:
            if k < len(ws):
                a = ease((t-ws[k][3])/0.15); wl = tw(w, f); cx = x-wl/2; yy = y+(1-a)*25
                if strip(w) == strip(CFG['key'][cur]):
                    d.rounded_rectangle((cx-wl/2-12, yy-40, cx+wl/2+12, yy+40), 16, fill=LIME); T(d, (cx, yy), w, font(62, 800), TEAL)
                else: T(d, (cx, yy), w, f, (255, 255, 255), stroke_width=5, stroke_fill=(10, 25, 25))
                x -= wl+tw(' ', f)+22
            k += 1
def chip(im, s, x, y, a, col=None):
    if a <= 0: return
    f = font(50, 800); wl = tw(s, f); sc = back(a)
    lay = Image.new('RGBA', (int(wl+100), 124), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lay.width-1, 123), 62, fill=(col or LG)+(255,))
    T(d, (lay.width/2, 64), s, f, LG if col else TEAL)
    lay = lay.resize((max(1, int(lay.width*sc)), max(1, int(124*sc))))
    im.paste(lay, (int(x-lay.width/2), int(y-lay.height/2)), lay)
def calendar(im, val, a, flip):
    if a <= 0: return
    cw, chh = 250, 270
    lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 34, fill=(250, 250, 248, 255))
    d.rounded_rectangle((0, 0, cw-1, 78), 34, fill=RED+(255,)); d.rectangle((0, 44, cw-1, 78), fill=RED+(255,))
    for x in (70, 180): d.ellipse((x-9, -9, x+9, 9), fill=CH)
    T(d, (cw/2, 42), 'يوم', font(46), LG)
    vf = font(150) if val != '∞' else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 140) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else font(150)
    d.text((cw/2, 178), val, font=vf, fill=CH, anchor='mm')
    sy = 1.0 if flip >= 1 else max(0.05, abs(1-2*ease(flip)))
    s = back(a)
    lay = lay.resize((max(1, int(cw*s)), max(1, int(chh*s*sy))))
    im.paste(lay, (int(W/2-lay.width/2), int(330-lay.height/2)), lay)
def notif(im, a, y=1240):
    if a <= 0: return
    cw, chh = 900, 220
    lay = Image.new('RGBA', (cw, chh+20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 10, cw-1, chh+9), 50, fill=(250, 250, 250, 245))
    ic = icon.resize((130, 130)); lay.paste(ic, (cw-170, 55), ic)
    T(d, (cw-200, 85), 'رنّة', font(56), CH, 'rm'); T(d, (60, 85), 'الآن', font(36, 500), (120, 120, 120), 'lm')
    T(d, (cw-200, 160), CFG['notif'], font(54, 800), TEAL, 'rm')
    sc = back(a); lay = lay.resize((int(cw*sc), int((chh+20)*sc)))
    im.paste(lay, (int(W/2-lay.width/2), int(y-lay.height/2-(1-ease(a))*80)), lay)
def endcard(t0, t):
    im = Image.new('RGB', (W, H), TEAL); d = ImageDraw.Draw(im)
    lg = logo.resize((int(logo.width*448/logo.height), 448)); s = 0.85+0.15*back((t-t0)/0.6)
    lg2 = lg.resize((max(1, int(lg.width*s)), max(1, int(lg.height*s)))); im.paste(lg2, (int(W/2-lg2.width/2), int(600-lg2.height/2)), lg2)
    a2 = ease((t-t0-0.5)/0.4)
    if a2 > 0: T(d, (W/2, 1020+(1-a2)*30), 'جرّبها ببلاش لمحلك', font(92), LIME)
    a3 = back((t-t0-1.0)/0.4)
    if t-t0 > 1.0:
        bw = 640*a3; d.rounded_rectangle((W/2-bw/2, 1150, W/2+bw/2, 1270), 60, fill=LG)
        if a3 > 0.8: T(d, (W/2, 1212), 'اكتب «رنّة» بالكومنت', font(58, 800), TEAL)
    return im
seq = []
for name, nf in shots:
    for k in range(1, nf+1): seq.append((name, k))
sh_start = {}; acc = 0
for name, nf in shots: sh_start[name] = acc/FPS; acc += nf
END3D = acc/FPS; N = int(round(END*FPS))
cal_events = sorted((sh_start[k], v) for k, v in CFG['cal'].items())
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
pops = []
for fi in range(N):
    t = fi/FPS
    if fi < len(seq):
        name, k = seq[fi]
        kk = k if k % STEP == 1 or STEP == 1 else k-1
        im = Image.open(f'{FR}/{name}_{kk:04d}.png').convert('RGB').resize((W, H), Image.LANCZOS)
        lt = t-sh_start[name]
        if name in CFG['chips']:
            s, t0, col = CFG['chips'][name]; chip(im, s, W/2, 1350, (lt-t0)/0.3, col)
        if name == 'S5b': notif(im, (lt-0.45)/0.3)
        past = [e for e in cal_events if e[0] <= t+1e-6]
        if past:
            t0, v = past[-1]; first = cal_events[0][0]
            calendar(im, v, (t-first)/0.35, (t-t0)/0.35 if t0 != first else 1)
        if k <= 2 and fi > 0: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.12 if k == 1 else 0.05)
        caption(im, t)
    else: im = endcard(END3D, t)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
b = lib.buf(END+0.5)
lib.music(b, 0.0, END, bpm=92, amp=0.5, drums=True)
for i in range(NL):
    with wave.open(VD+'/vo/t%02d.wav' % i) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
    lib.add(b, x*1.6, starts[i])
if 'S5b' in sh_start: lib.add(b, lib.chime(0.45), sh_start['S5b']+0.45)
lib.add(b, lib.chime(0.35), END3D+0.1)
for name, nf in shots[1:]: lib.add(b, lib.whoosh(0.35, 0.05), sh_start[name]-0.15)
for t0, v in cal_events: lib.add(b, lib.pop(0.35), t0+0.05)
for name, (s, t0, col) in CFG['chips'].items(): lib.add(b, lib.pop(0.25), sh_start[name]+t0)
lib.write_wav(OUT+'/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', OUT+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', END)
