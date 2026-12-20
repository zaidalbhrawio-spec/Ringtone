import sys, os, json, subprocess, wave, math
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import lib
W, H, FPS = 1080, 1920, 24
FD = '/tmp/lk/fonts/'
fReg = ImageFont.truetype(FD+'Tajawal-Regular.ttf', 60); fBold = ImageFont.truetype(FD+'Tajawal-Bold.ttf', 60)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26)
R = sys.argv[1]; VD = f'/tmp/lk/{R}'; S = '/tmp/lk/stock/'
CFG = {'pager_reel': dict(
  caps=["هاد… آخر بيجر بعمّان.", "كان كل كافيه عنده منه… وكل يوم بيضيع واحد.", "والزبون واقف… ما بيعرف إمتى طلبه بيجهز.",
        "اليوم… تليفون الزبون هو البيجر.", "بيمسح الكود بدون تطبيق… وبيقعد مع صحابه.", "ولما يجهز طلبه… بيرن تليفونه.",
        "خلّي البيجر… للذكريات.", "رنّة. من عمّان، لكل كافيه بالأردن."],
  key=[{'بيجر', 'بعمّان'}, {'بيضيع'}, {'إمتى'}, {'تليفون', 'البيجر'}, {'تطبيق'}, {'تليفونه'}, {'للذكريات'}, {'رنّة', 'عمّان', 'بالأردن'}],
  segs=[('a_37000419', 1.0, 'pager'), ('c_13737099', 1.0, ''), ('c_7339417', 4.0, ''), ('UI', 0, 'phone'),
        ('c_5359028', 1.0, ''), ('c_8060394', 2.0, 'notif'), ('a_41471890', 0.5, 'memory'), ('a_18128769', 0.5, '')])}[R]
caps = CFG['caps']; NL = len(caps)
def wdur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()
durs = [wdur(VD+'/vo/t%02d.wav' % i) for i in range(NL)]
starts = [0.4]
for i in range(NL-1): starts.append(starts[-1]+durs[i]+0.4)
ENDV = starts[-1]+durs[-1]+0.5; ENDC = 2.8; END = ENDV+ENDC
bounds = [0]+[starts[i]-0.12 for i in range(1, NL)]+[ENDV]
cut = lambda x: int(round(x*FPS))
def T(d, xy, s, f, fill, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.5; return 1+(c+1)*(x-1)**3+c*(x-1)**2
strip = lambda w: w.strip('.،:؟!…')
words = []
for i, L in enumerate(caps):
    ws = L.replace('…', '… ').split(); tot = sum(len(w) for w in ws); acc = 0
    for w in ws: words.append((i, w, starts[i]+durs[i]*acc/tot*0.9)); acc += len(w)
def caption(im, t, dark=False):
    cur = None
    for i in range(NL):
        if starts[i]-0.05 <= t <= starts[i]+durs[i]+0.35: cur = i
    if cur is None: return
    allw = [w for w in words if w[0] == cur]
    lay = Image.new('RGBA', (W, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    rows = [[]]
    for w in allw:
        if tw(' '.join(x[1] for x in rows[-1]+[w]), fBold) > 800 and rows[-1]: rows.append([w])
        else: rows[-1].append(w)
    sp = tw(' ', fReg)+6
    for r, row in enumerate(rows):
        y = 120+r*92
        fs = [fBold if strip(w[1]) in CFG['key'][cur] else fReg for w in row]
        full = sum(tw(w[1], f) for w, f in zip(row, fs))+sp*(len(row)-1); x = W/2+full/2
        for w, f in zip(row, fs):
            wl = tw(w[1], f); a = ease((t-w[2])/0.25)
            if a > 0:
                key = f is fBold
                col = (LIME if not dark else TEAL) if key else ((255, 255, 255) if not dark else CH)
                T(d, (x-wl/2, y+(1-a)*14), w[1], f, col+(int(255*a),))
            x -= wl+sp
    if not dark:
        sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v*0.75)))
        im.alpha_composite(sh, (0, 262)); im.alpha_composite(sh, (0, 262))
    im.alpha_composite(lay, (0, 260))
def topgrad():
    g = Image.new('L', (1, H)); 
    for y in range(H): g.putpixel((0, y), int(150*max(0, 1-y/900)**1.5))
    g = g.resize((W, H)); o = Image.new('RGBA', (W, H), (0, 0, 0, 255)); o.putalpha(g); return o
TG = topgrad()
pager = [Image.open('/tmp/lk/pager/p_%04d.png' % i).convert('RGBA') for i in range(1, 49)]
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
order = Image.open('/tmp/lk/tex/order.png').convert('RGBA')
def phone_img(scr, w=420):
    h = int(w*2.08); ph = Image.new('RGBA', (w+30, h+30), (0, 0, 0, 0)); d = ImageDraw.Draw(ph)
    d.rounded_rectangle((0, 0, w+29, h+29), 70, fill=(24, 26, 28, 255))
    s = scr.resize((w, h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w-1, h-1), 56, fill=255)
    ph.paste(s, (15, 15), m); ImageDraw.Draw(ph).rounded_rectangle((w//2-60, 30, w//2+75, 62), 16, fill=(10, 10, 10, 255)); return ph
PHONE = phone_img(order, 540)
def clip_frames(name, off, n):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-i', S+name+'.mp4', '-frames:v', str(n), '-vf',
        f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); k = len(a)//(W*H*3)
    fr = [Image.fromarray(a[i*W*H*3:(i+1)*W*H*3].reshape(H, W, 3)) for i in range(k)]
    while len(fr) < n: fr.append(fr[-1])
    return fr
def notif(im, a, y=1180):
    if a <= 0: return
    cw, chh = 880, 200
    lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 46, fill=(250, 250, 250, 240))
    ic = icon.resize((120, 120)); lay.paste(ic, (cw-160, 40), ic)
    T(d, (cw-190, 70), 'رنّة', fBold, CH, 'rm'); T(d, (50, 70), 'الآن', ImageFont.truetype(FD+'Tajawal-Light.ttf', 36), (120, 120, 120), 'lm')
    T(d, (cw-190, 140), 'طلبك رقم 27 جاهز!', ImageFont.truetype(FD+'Tajawal-Medium.ttf', 50), TEAL, 'rm')
    s = back(a); lay = lay.resize((int(cw*s), int(chh*s)))
    im.alpha_composite(lay, (int(W/2-lay.width/2), int(y-lay.height/2-(1-ease(a))*60)))
def ui_bg(lt):
    im = Image.new('RGBA', (W, H), LG+(255,)); d = ImageDraw.Draw(im)
    bl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
    bd.ellipse((-300+40*math.sin(lt), 900, 600, 1900), fill=LIME+(120,)); bd.ellipse((500, 200+30*math.cos(lt), 1400, 1100), fill=(0, 70, 70, 60))
    im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(160))); return im
def endcard(lt):
    im = Image.new('RGBA', (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
    lg = logo.resize((int(logo.width*380/logo.height), 380)); s = 0.85+0.15*back(lt/0.6)
    lg2 = lg.resize((max(1, int(lg.width*s)), max(1, int(lg.height*s)))); im.alpha_composite(lg2, (int(W/2-lg2.width/2), int(640-lg2.height/2)))
    a2 = ease((lt-0.4)/0.4)
    if a2 > 0: T(d, (W/2, 1000+(1-a2)*20), 'جرّبها ببلاش لمحلك', ImageFont.truetype(FD+'Tajawal-Medium.ttf', 72), LIME+(int(255*a2),))
    a3 = ease((lt-0.9)/0.4)
    if a3 > 0:
        d.rounded_rectangle((W/2-280, 1110, W/2+280, 1210), 50, outline=LG+(int(255*a3),), width=3)
        T(d, (W/2, 1162), 'اكتب «رنّة» بالكومنت', ImageFont.truetype(FD+'Tajawal-Regular.ttf', 48), LG+(int(255*a3),))
    return im
OUT = VD+'/out'; os.makedirs(OUT, exist_ok=True)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
segstart = []
for i, (src, off, fx) in enumerate(CFG['segs']):
    a, b = bounds[i], bounds[i+1]; n = cut(b)-cut(a); segstart.append(a)
    frames = clip_frames(src, off, n) if src != 'UI' else [None]*n
    for k in range(n):
        t = (cut(a)+k)/FPS; lt = k/FPS
        if src == 'UI':
            im = ui_bg(lt); y = 1120+(1-ease(lt/0.6))*800
            im.alpha_composite(PHONE, (int(W/2-PHONE.width/2), int(y-PHONE.height/2+120)))
            if lt > 0.2:
                p = pager[k % 48]; sa = max(0, 1-ease((lt-0.2)/0.6)); 
                if sa > 0.02:
                    pp = p.resize((int(420*sa+1), int(420*sa+1))); im.alpha_composite(pp, (int(W/2-pp.width/2-260), int(900-pp.height/2)))
            caption(im, t, dark=True)
        else:
            base = frames[k]
            if fx == 'memory': base = ImageOps.colorize(ImageOps.grayscale(base), (25, 20, 15), (235, 225, 205))
            im = base.convert('RGBA')
            if fx == 'pager':
                im = Image.blend(im, Image.new('RGBA', im.size, (0, 0, 0, 255)), 0.25)
                s = back((lt-0.2)/0.5); 
                if s > 0: pp = pager[k % 48].resize((int(760*s)+1, int(760*s)+1)); im.alpha_composite(pp, (int(W/2-pp.width/2), int(1150-pp.height/2)))
            if fx == 'memory':
                s = 0.75; a_ = 1-ease((lt-1.0)/1.0); pp = pager[0].resize((int(600*s), int(600*s)))
                pp.putalpha(pp.getchannel('A').point(lambda v: int(v*a_))); im.alpha_composite(pp, (int(W/2-pp.width/2), int(1200-pp.height/2+lt*40)))
            im.alpha_composite(TG)
            if fx == 'notif': notif(im, (lt-0.7)/0.35)
            caption(im, t)
        if k < 3 and i > 0: im = Image.blend(im, Image.new('RGBA', im.size, (255, 255, 255, 255)), [0.18, 0.08, 0.03][k])
        ff.stdin.write(im.convert('RGB').tobytes())
for k in range(cut(END)-cut(ENDV)):
    ff.stdin.write(endcard(k/FPS).convert('RGB').tobytes())
ff.stdin.close(); ff.wait()
b = lib.buf(END+0.5)
lib.music(b, 0.0, END, bpm=88, amp=0.4, drums=True)
for i in range(NL):
    with wave.open(VD+'/vo/t%02d.wav' % i) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
    lib.add(b, x*1.6, starts[i])
for i in range(1, NL): lib.add(b, lib.whoosh(0.3, 0.05), bounds[i]-0.1)
lib.add(b, lib.pop(0.3), 0.6)
si = [i for i, s in enumerate(CFG['segs']) if s[2] == 'notif'][0]; lib.add(b, lib.chime(0.45), segstart[si]+0.7)
lib.add(b, lib.chime(0.3), ENDV+0.1)
lib.write_wav(OUT+'/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', OUT+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', END)
