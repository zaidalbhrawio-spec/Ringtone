import sys, os, subprocess, wave, math, random
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import lib
W, H, FPS, SR = 1080, 1920, 24, 44100
FD = '/tmp/lk/fonts/'; VD = '/tmp/lk/sound'; S = '/tmp/lk/stock/'
fReg = ImageFont.truetype(FD+'Tajawal-Regular.ttf', 62); fBold = ImageFont.truetype(FD+'Tajawal-Bold.ttf', 62)
fLight = ImageFont.truetype(FD+'Tajawal-Light.ttf', 40); fMed = ImageFont.truetype(FD+'Tajawal-Medium.ttf', 50)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26); RED = (235, 70, 55)
caps = ["سكّر عيونك… واسمع كافيهك.", "هاد صوت الكاونتر… كل يوم.", "وهاد… صوت رنّة.", "الزبون قاعد مرتاح… وطلبه بيرن على تليفونه.", "إنت… شو بدك تسمع بكافيهك؟", "رنّة. جرّبها ببلاش لمحلك."]
keys = [{'واسمع', 'كافيهك'}, {'الكاونتر'}, {'رنّة'}, {'مرتاح', 'تليفونه'}, {'تسمع'}, {'رنّة', 'ببلاش'}]
def rw(p):
    with wave.open(p) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
vo = [rw(VD+'/vo/t%02d.wav' % i) for i in range(6)]; dur = [len(x)/SR for x in vo]
sh = [rw(VD+'/sh/s%d.wav' % i) for i in range(6)]
# timeline
st = [0.5]; st.append(st[0]+dur[0]+0.6)          # line1 at chaos start
CH0 = st[1]-0.3; SH_T = [st[1]+dur[1]+0.1+i*0.8 for i in range(6)]
CH1 = max(SH_T[-1]+len(sh[-1])/SR, st[1]+dur[1])+0.2  # chaos end
SIL = CH1; RING = SIL+0.7; st.append(RING+0.5)
CALM0 = st[2]+dur[2]+0.3; st.append(CALM0+0.2)
SPLIT = st[3]+dur[3]+0.4; st.append(SPLIT+0.3)
ENDV = st[4]+dur[4]+0.6; st.append(ENDV+0.4); END = st[5]+dur[5]+1.2
# audio
b = lib.buf(END+0.5)
n0, n1 = int(1.0*SR), int(CH1*SR)
noise = np.random.randn(n1-n0); k = np.ones(40)/40; noise = np.convolve(noise, k, 'same')*0.9
env = np.clip(np.linspace(0, 1, len(noise))*3, 0, 1); b[n0:n1] += noise*env*0.5
for i in range(40):
    t = random.uniform(CH0, CH1-0.3); lib.add(b, lib.tick(0.12, random.choice([1800, 2600, 3400])), t)
for i, x in enumerate(sh): lib.add(b, x*1.1, SH_T[i])
lib.add(b, lib.chime(0.6), RING)
lib.music(b, CALM0-0.3, END, bpm=84, amp=0.35, drums=False)
lib.add(b, lib.chime(0.35), CALM0+2.0)
for i in range(6): lib.add(b, vo[i]*1.7, st[i])
lib.add(b, lib.whoosh(0.4, 0.06), SPLIT-0.1)
lib.write_wav(VD+'/audio.wav', b)
rms = np.array([np.sqrt(np.mean(b[int(i/FPS*SR):int((i+1)/FPS*SR)]**2)+1e-9) for i in range(int(END*FPS)+2)])
rms = rms/rms.max()
def T(d, xy, s, f, fill, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.6; return 1+(c+1)*(x-1)**3+c*(x-1)**2
strip = lambda w: w.strip('.،:؟!…')
words = []
for i, L in enumerate(caps):
    ws = L.replace('…', '… ').split(); tot = sum(len(w) for w in ws); acc = 0
    for w in ws: words.append((i, w, st[i]+dur[i]*acc/tot*0.9)); acc += len(w)
def caption(im, t, y0=300, dark=False):
    cur = None
    for i in range(6):
        if st[i]-0.05 <= t <= st[i]+dur[i]+0.5: cur = i
    if cur is None: return
    allw = [w for w in words if w[0] == cur]; rows = [[]]
    for w in allw:
        if tw(' '.join(x[1] for x in rows[-1]+[w]), fBold) > 780 and rows[-1]: rows.append([w])
        else: rows[-1].append(w)
    lay = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); sp = tw(' ', fReg)+6
    for r, row in enumerate(rows):
        y = 80+r*95; fs = [fBold if strip(w[1]) in keys[cur] else fReg for w in row]
        full = sum(tw(w[1], f) for w, f in zip(row, fs))+sp*(len(row)-1); x = W/2+full/2
        for w, f in zip(row, fs):
            wl = tw(w[1], f); a = ease((t-w[2])/0.25)
            if a > 0:
                col = (TEAL if dark else LIME) if f is fBold else (CH if dark else (255, 255, 255))
                T(d, (x-wl/2, y+(1-a)*14), w[1], f, col+(int(255*a),))
            x -= wl+sp
    if not dark:
        s_ = Image.new('RGBA', lay.size, (0, 0, 0, 0)); s_.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v*0.8)))
        im.alpha_composite(s_, (0, y0+3))
    im.alpha_composite(lay, (0, y0))
def duo(img, c0, c1):
    g = np.asarray(ImageOps.grayscale(img), dtype=np.float32)/255.0; g = np.clip((g-0.08)/0.84, 0, 1)
    c0 = np.array(c0, np.float32); c1 = np.array(c1, np.float32)
    return Image.fromarray((c0+(c1-c0)*g[..., None]).astype(np.uint8))
CALM = ((0, 34, 36), (226, 250, 170)); CHAOS = ((28, 8, 8), (255, 150, 120))
def clip(name, off, n, w=W, h=H):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-i', S+name+'.mp4', '-frames:v', str(n), '-vf',
        f'fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8); k = len(a)//(w*h*3)
    fr = [Image.fromarray(a[i*w*h*3:(i+1)*w*h*3].reshape(h, w, 3)) for i in range(k)]
    while len(fr) < n: fr.append(fr[-1])
    return fr
def wave_line(d, fi, y, col, jag=False, width=5, amp_scale=1.0):
    a = rms[min(fi, len(rms)-1)]*amp_scale; pts = []
    for x in range(60, W-59, 8):
        u = (x-60)/(W-120); win = math.sin(math.pi*u)**1.5
        if jag: v = (random.random()*2-1)*a*260*win
        else: v = math.sin(u*14+fi*0.35)*a*170*win*math.sin(u*5+fi*0.1)
        pts.append((x, y+v))
    d.line(pts, fill=col, width=width, joint='curve')
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
def bubble(im, s, x, y, a):
    if a <= 0: return
    wl = tw(s, fMed); lay = Image.new('RGBA', (int(wl+70), 110), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, lay.width-1, 96), 40, fill=(255, 255, 255, 235)); d.polygon([(lay.width-70, 94), (lay.width-40, 94), (lay.width-50, 110)], fill=(255, 255, 255, 235))
    T(d, (lay.width/2, 50), s, fMed, RED)
    sc = back(a); lay = lay.resize((max(1, int(lay.width*sc)), max(1, int(lay.height*sc)))); im.alpha_composite(lay, (int(x-lay.width/2), int(y-lay.height/2)))
SHTXT = ['محمد! محمد!', 'طلب رقم 27!', 'مين الكابتشينو؟', 'أحمد! وين أحمد؟', 'لاتيه بارد! لمين؟', 'طلبي جاهز؟']
SHPOS = [(330, 820), (740, 1000), (360, 1180), (720, 1360), (380, 1540), (700, 1700)]
def notif(im, a, y):
    if a <= 0: return
    cw, chh = 860, 190; lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 46, fill=(250, 250, 250, 240)); ic = icon.resize((115, 115)); lay.paste(ic, (cw-150, 38), ic)
    T(d, (cw-180, 66), 'رنّة', fBold, CH, 'rm'); T(d, (50, 66), 'الآن', fLight, (120, 120, 120), 'lm'); T(d, (cw-180, 134), 'طلبك رقم 27 جاهز!', fMed, TEAL, 'rm')
    s = back(a); lay = lay.resize((int(cw*s), int(chh*s))); im.alpha_composite(lay, (int(W/2-lay.width/2), int(y-lay.height/2)))
g = Image.new('L', (1, H))
for y in range(H): g.putpixel((0, y), int(170*max(0, 1-y/750)**1.4))
TG = Image.new('RGBA', (W, H), (0, 20, 20, 255)); TG.putalpha(g.resize((W, H)))
OUT = VD+'/out'; os.makedirs(OUT, exist_ok=True)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
cut = lambda x: int(round(x*FPS)); NF = cut(END)
chaosA = clip('c_13737109', 0.5, cut(CH1)-cut(CH0)); calmA = clip('c_5359028', 1.0, cut(SPLIT)-cut(CALM0))
splitT = clip('c_13737099', 2.0, cut(ENDV)-cut(SPLIT), W, H//2); splitB = clip('c_13929624', 1.0, cut(ENDV)-cut(SPLIT), W, H//2)
for fi in range(NF):
    t = fi/FPS
    if t < CH0:
        im = Image.new('RGBA', (W, H), (0, 32, 34, 255)); d = ImageDraw.Draw(im)
        wave_line(d, fi, 1150, LIME+(255,), jag=t > 1.4, width=4, amp_scale=1.2)
        caption(im, t, 620)
    elif t < CH1:
        k = fi-cut(CH0); im = duo(chaosA[min(k, len(chaosA)-1)], *CHAOS).convert('RGBA')
        if random.random() < 0.25: im = im.transform(im.size, Image.AFFINE, (1, 0, random.randint(-12, 12), 0, 1, random.randint(-8, 8)))
        d = ImageDraw.Draw(im); wave_line(d, fi, 1250, (255, 255, 255, 220), jag=True, width=4, amp_scale=1.3)
        for i, ts in enumerate(SHTXT):
            if t >= SH_T[i]: bubble(im, ts, *SHPOS[i], (t-SH_T[i])/0.2)
        caption(im, t, 300)
    elif t < CALM0:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
        if t >= RING:
            lt = t-RING
            for j in range(3):
                r = ease((lt-j*0.25)/1.3)*900
                if r > 0: d.ellipse((W/2-r, 1050-r, W/2+r, 1050+r), outline=LIME+(int(255*(1-r/900)),), width=6)
            ic = icon.resize((200, 200)); a_ = ease(lt/0.3); ic.putalpha(ic.getchannel('A').point(lambda v: int(v*a_))); im.alpha_composite(ic, (W//2-100, 950))
        caption(im, t, 520)
    elif t < SPLIT:
        k = fi-cut(CALM0); im = duo(calmA[min(k, len(calmA)-1)], *CALM).convert('RGBA'); d = ImageDraw.Draw(im)
        wave_line(d, fi, 1700, LIME+(230,), width=4, amp_scale=0.8)
        im.alpha_composite(TG); notif(im, (t-CALM0-2.0)/0.35, 1250); caption(im, t, 300)
    elif t < ENDV:
        k = fi-cut(SPLIT); im = Image.new('RGBA', (W, H)); 
        im.paste(duo(splitT[min(k, len(splitT)-1)], *CHAOS), (0, 0)); im.paste(duo(splitB[min(k, len(splitB)-1)], *CALM), (0, H//2))
        d = ImageDraw.Draw(im); d.line((0, H//2, W, H//2), fill=LIME, width=6)
        for lbl, y, c in (('بدون رنّة', 860, (255, 255, 255)), ('مع رنّة', 1060, LIME)):
            wl = tw(lbl, fMed); d.rounded_rectangle((W/2-wl/2-30, y-40, W/2+wl/2+30, y+40), 40, fill=(0, 0, 0, 150)); T(d, (W/2, y), lbl, fMed, c)
        im.alpha_composite(TG); caption(im, t, 300)
    else:
        lt = t-ENDV; im = Image.new('RGBA', (W, H), TEAL+(255,)); d = ImageDraw.Draw(im)
        lg = logo.resize((int(logo.width*360/logo.height), 360)); s = 0.85+0.15*back(lt/0.6)
        lg2 = lg.resize((max(1, int(lg.width*s)), max(1, int(lg.height*s)))); im.alpha_composite(lg2, (int(W/2-lg2.width/2), int(620-lg2.height/2)))
        wave_line(d, fi, 1350, LIME+(200,), width=4, amp_scale=0.6)
        a3 = ease((lt-1.2)/0.4)
        if a3 > 0:
            d.rounded_rectangle((W/2-280, 1500, W/2+280, 1600), 50, outline=LG+(int(255*a3),), width=3)
            T(d, (W/2, 1552), 'اكتب «رنّة» بالكومنت', ImageFont.truetype(FD+'Tajawal-Regular.ttf', 48), LG+(int(255*a3),))
        caption(im, t, 920)
    ff.stdin.write(im.convert('RGB').tobytes())
ff.stdin.close(); ff.wait()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', VD+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', END, 'chaos', CH0, CH1, 'ring', RING, 'calm', CALM0, 'split', SPLIT, 'end', ENDV)
