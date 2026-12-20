import glob
import sys, os, json, subprocess, wave
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import lib
W, H, FPS = 1080, 1920, 24
FT = '/home/user/Ringtone/reels-studio/fonts/Tajawal-%d.ttf'
def font(s, w=900): return ImageFont.truetype(FT % w, s)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26); RED = (224, 52, 43)
R = sys.argv[1]; VD = f'/tmp/lk/{R}'
RED2 = (224, 52, 43)
CFG = {
 'ghayeb': dict(
   caps=["كان في زبون… كل يوم الصبح عندي.", "وفجأة… بطّل ييجي.", "رجعت بالكاميرات… أسبوع لورا.", "لقيته واقف عالكاونتر… ربع ساعة.", "نادوا اسمه وما سمع… وقهوته بردت.", "من يومها… حطّيت رنّة.", "الزبون بيقعد مرتاح، ولما يجهز طلبه… بيرن تليفونه.", "وزبوني… رجع.", "رنّة. جرّبها ببلاش لمحلك."],
   key=[{'زبون'}, {'بطّل'}, {'بالكاميرات'}, {'ربع', 'ساعة'}, {'بردت'}, {'رنّة'}, {'مرتاح', 'تليفونه'}, {'رجع'}, {'ببلاش'}],
   shots=[['S0'], ['EMPTY_T'], ['S1'], ['S1b'], ['B_CALL', 'COLD'], ['S8'], ['S5b'], ['S4']],
   badge={'S1b': ('دقيقة', '15')}, cctv={'S1', 'S1b'},
   chips={'B_CALL': ('محمد… محمد', 0.3, RED2)}, notif='طلبك رقم 27 جاهز!', endt='جرّبها ببلاش لمحلك'),
 'rateb': dict(
   caps=["كل ما يجهز طلب… الباريستا بيوقف ينادي.", "10 ثواني… على كل طلب.", "200 طلب باليوم… يعني أكثر من نص ساعة نداء.", "بالشهر؟ أكثر من 16 ساعة.", "يعني يومين شغل كاملين… بس صريخ.", "مع رنّة… كبسة وحدة، وجاهز.", "والزبون بيرن تليفونه.", "وموظفك… إيديه للشغل بس.", "رنّة. جرّبها ببلاش لمحلك."],
   key=[{'ينادي'}, {'10', 'ثواني'}, {'نص', 'ساعة'}, {'16', 'ساعة'}, {'يومين'}, {'كبسة', 'وحدة'}, {'تليفونه'}, {'للشغل'}, {'ببلاش'}],
   shots=[['B_CALL'], ['S1'], ['S0'], ['S1b'], ['MOH_TURN'], ['S5'], ['S5b'], ['S6']],
   badge={'S1': ('ثواني', '10'), 'S0': ('دقيقة باليوم', '33'), 'S1b': ('ساعة بالشهر', '+16'), 'MOH_TURN': ('يوم شغل', '2')}, cctv=set(),
   chips={'B_CALL': ('طلب رقم 27!', 0.4, RED2), 'S5': ('جاهز', 0.5, None)}, notif='طلبك رقم 27 جاهز!', endt='جرّبها ببلاش لمحلك'),
 'clinic2': dict(
   caps=["بالعيادة… أكثر سؤال بينسأل: مين الدور؟", "المريض قاعد ساعة… وعينه عالباب.", "والسكرتيرة كل شوي: مين بعده؟", "مع رنّة، المريض بيمسح الكود…", "وبيشوف رقم دوره، وقديش قبله.", "بيطلع يشرب قهوة، ولما يقرّب دوره… بيرن تليفونه.", "لا مين الدور… ولا زحمة.", "رنّة. جرّبها ببلاش لعيادتك."],
   key=[{'مين', 'الدور؟'}, {'ساعة'}, {'بعده؟'}, {'رنّة'}, {'دوره'}, {'قهوة', 'تليفونه'}, {'زحمة'}, {'ببلاش'}],
   shots=[['S1'], ['S1b'], ['S5'], ['S2', 'S2b'], ['S3'], ['S5b'], ['S0']],
   badge={'S1b': ('دقيقة انتظار', '60')}, cctv=set(),
   chips={'S1': ('مين الدور؟', 0.9, RED2), 'S5': ('مين بعده؟', 0.4, RED2), 'S2b': ('بدون تطبيق', 0.3, None)}, notif='دورك قرّب! رقم 14', endt='جرّبها ببلاش لعيادتك'),
 'amman': dict(
   caps=["بكل حارة بعمّان… في كافيه.", "وبكل كافيه… في زبون واقف عالكاونتر يستنى.", "وعينه عالباريستا… مين رح ينادي؟", "الحل بسيط… رنّة.", "الزبون بيمسح الكود، وبيقعد مرتاح.", "ولما يجهز طلبه… بيرن تليفونه.", "من عمّان… لكل كافيه بالأردن.", "رنّة. جرّبها ببلاش لمحلك."],
   key=[{'حارة', 'بعمّان'}, {'يستنى'}, {'ينادي؟'}, {'رنّة'}, {'مرتاح'}, {'تليفونه'}, {'عمّان', 'بالأردن'}, {'ببلاش'}],
   shots=[['S0'], ['S1'], ['S1b'], ['S8'], ['S2b', 'S4'], ['S5b'], ['S0E']],
   badge={}, cctv=set(), chips={'S2b': ('بدون تطبيق', 0.3, None)}, notif='طلبك رقم 27 جاهز!', endt='جرّبها ببلاش لمحلك')}[R]
caps = CFG['caps']; NL = len(caps)
def wdur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()
durs = [wdur(VD + '/vo/t%02d.wav' % i) for i in range(NL)]
starts = [0.35]
for i in range(NL-1): starts.append(starts[-1]+durs[i]+(0.45 if i < NL-2 else 0.7))
END = starts[-1]+durs[-1]+1.8
cut = lambda x: round(x*FPS)
shots = []
for i, grp in enumerate(CFG['shots']):
    a = 0 if i == 0 else starts[i]-0.15; b = starts[i+1]-0.15
    if len(grp) == 1: shots.append((grp[0], cut(b)-cut(a)))
    else:
        m = a+(b-a)*0.45; shots += [(grp[0], cut(m)-cut(a)), (grp[1], cut(b)-cut(m))]
json.dump(shots, open(VD+'/shots.json', 'w'))
if os.environ.get('SHOTSONLY'): print(shots, sum(x for _, x in shots)/FPS, END); sys.exit(0)
FR = VD+'/frames'; OUT = VD+'/out'; os.makedirs(OUT, exist_ok=True)
words = []
for i, L in enumerate(caps):
    ws = L.replace('…', '… ').split(); tot = sum(len(w) for w in ws); acc = 0
    for j, w in enumerate(ws):
        words.append((i, j, w, starts[i]+durs[i]*acc/tot*0.92)); acc += len(w)
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
def T(d, xy, s, f, fill, anchor='mm', **k): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar', **k)
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
strip = lambda w: w.strip('.،:؟!…')
fReg = ImageFont.truetype('/tmp/lk/fonts/Tajawal-Regular.ttf', 60); fBold = ImageFont.truetype('/tmp/lk/fonts/Tajawal-Bold.ttf', 60)
from PIL import ImageFilter
def caption(im, t):
    cur = None
    for i in range(NL-1):
        if starts[i]-0.05 <= t <= starts[i]+durs[i]+0.4: cur = i
    if cur is None: return
    allw = [w for w in words if w[0] == cur]; rows = [[]]
    for w in allw:
        if tw(' '.join(x[2] for x in rows[-1]+[w]), fBold) > 780 and rows[-1]: rows.append([w])
        else: rows[-1].append(w)
    lay = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); ghost = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); gd = ImageDraw.Draw(ghost); sp = tw(' ', fReg)+6
    for r, row in enumerate(rows):
        y = 80+r*92; fs = [fBold if strip(w[2]) in CFG['key'][cur] else fReg for w in row]
        full = sum(tw(w[2], f) for w, f in zip(row, fs))+sp*(len(row)-1); x = W/2+full/2
        for w, f in zip(row, fs):
            wl = tw(w[2], f); a = ease((t-w[3])/0.25)
            if a > 0: T(d, (x-wl/2, y+(1-a)*14), w[2], f, (LIME if f is fBold else (255, 255, 255))+(int(255*a),))
            T(gd, (x-wl/2, y), w[2], f, (255, 255, 255, 255))
            x -= wl+sp
    s_ = Image.new('RGBA', lay.size, (0, 0, 0, 0)); s_.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v*0.85)))
    if R == 'clinic2':
        bb = ghost.getchannel('A').getbbox(); fa = ease((t-starts[cur]+0.05)/0.25)
        if bb:
            pl = Image.new('RGBA', (W, 320), (0, 0, 0, 0)); ImageDraw.Draw(pl).rounded_rectangle((bb[0]-36, bb[1]-22, bb[2]+36, bb[3]+26), 36, fill=(0, 40, 40, int(150*fa)))
            s_ = pl
    base = im.convert('RGBA'); base.alpha_composite(s_, (0, 503)); base.alpha_composite(s_, (0, 503)); base.alpha_composite(lay, (0, 500)); im.paste(base.convert('RGB'))
def chip(im, s, x, y, a, col=None):
    if a <= 0: return
    f = ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 52); wl = tw(s, f); sc = back(a)
    lay = Image.new('RGBA', (int(wl+100), 124), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lay.width-1, 123), 62, fill=(col or LG)+(255,))
    T(d, (lay.width/2, 64), s, f, LG if col else TEAL)
    lay = lay.resize((max(1, int(lay.width*sc)), max(1, int(124*sc))))
    im.paste(lay, (int(x-lay.width/2), int(y-lay.height/2)), lay)
def calendar(im, val, a, flip, head='يوم'):
    if a <= 0: return
    cw, chh = 300, 280
    lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 34, fill=(250, 250, 248, 245))
    d.rounded_rectangle((0, 0, cw-1, 74), 34, fill=TEAL+(255,)); d.rectangle((0, 40, cw-1, 74), fill=TEAL+(255,))
    T(d, (cw/2, 40), head, ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 40), LIME)
    d.text((cw/2, 180), val, font=ImageFont.truetype('/tmp/lk/fonts/Tajawal-Bold.ttf', 130), fill=CH, anchor='mm')
    s = back(a); lay = lay.resize((max(1, int(cw*s)), max(1, int(chh*s))))
    im.paste(lay, (int(W/2-lay.width/2), int(1080-lay.height/2)), lay)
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
    if a2 > 0: T(d, (W/2, 1020+(1-a2)*30), CFG['endt'], ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 78), LIME)
    a3 = back((t-t0-1.0)/0.4)
    if t-t0 > 1.0:
        bw = 640*a3; d.rounded_rectangle((W/2-bw/2, 1150, W/2+bw/2, 1270), 60, fill=LG)
        if a3 > 0.8: T(d, (W/2, 1212), 'اكتب «رنّة» بالكومنت', ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 52), TEAL)
    return im
seq = []
for name, nf in shots:
    for k in range(1, nf+1): seq.append((name, k))
sh_start = {}; acc = 0
for name, nf in shots: sh_start[name] = acc/FPS; acc += nf
END3D = acc/FPS; N = int(round(END*FPS))
cal_events = []
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
pops = []
PV=[int(float(x)*FPS) for x in os.environ.get('PREVIEW','').split(',') if x]
for fi in (PV or range(N)):
    t = fi/FPS
    if fi < len(seq):
        name, k = seq[fi]
        fp=f'{FR}/{name}_{k:04d}.png'
        if PV and not os.path.exists(fp): fp=sorted(glob.glob(FR+'/*.png'))[-1]
        im = Image.open(fp).convert('RGB').resize((W, H), Image.LANCZOS)
        lt = t-sh_start[name]
        if name in CFG['chips']:
            s, t0, col = CFG['chips'][name]; chip(im, s, W/2, 1400, (lt-t0)/0.3, col)
        if name == 'S5b': notif(im, (lt-0.45)/0.3)
        if name in CFG['badge']: calendar(im, CFG['badge'][name][1], (lt-0.3)/0.35, 1, CFG['badge'][name][0])
        if name in CFG['cctv']:
            im = ImageOps.grayscale(im).convert('RGB'); dd = ImageDraw.Draw(im)
            for yy in range(0, H, 6): dd.line((0, yy, W, yy), fill=(20, 20, 20))
            dd.ellipse((90, 1640, 120, 1670), fill=RED2 if (fi//8) % 2 else (90, 20, 20)); dd.text((140, 1655), 'REC', font=ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 46), fill=(255, 255, 255), anchor='lm'); T(dd, (W-90, 1655), 'قبل 7 أيام', ImageFont.truetype('/tmp/lk/fonts/Tajawal-Medium.ttf', 46), (255, 255, 255), 'rm')
        past = []
        if past:
            t0, v = past[-1]; first = cal_events[0][0]
            calendar(im, v, (t-first)/0.35, (t-t0)/0.35 if t0 != first else 1)
        if k <= 2 and fi > 0: im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.12 if k == 1 else 0.05)
        caption(im, t)
    else: im = endcard(END3D, t)
    if PV: im.save(f'{OUT}/pv_{fi}.png'); continue
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
if PV: sys.exit()
b = lib.buf(END+0.5)
lib.music(b, 0.0, END, bpm=92, amp=0.5, drums=True)
for i in range(NL):
    with wave.open(VD+'/vo/t%02d.wav' % i) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
    lib.add(b, x*1.6, starts[i])
lib.add(b, lib.chime(0.45), sh_start['S5b']+0.45)
lib.add(b, lib.chime(0.35), END3D+0.1)
for name, nf in shots[1:]: lib.add(b, lib.whoosh(0.35, 0.05), sh_start[name]-0.15)
for k_ in CFG['badge']: lib.add(b, lib.pop(0.35), sh_start[k_]+0.3)
for name, (s, t0, col) in CFG['chips'].items(): lib.add(b, lib.pop(0.25), sh_start[name]+t0)
lib.write_wav(OUT+'/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', OUT+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', END)
