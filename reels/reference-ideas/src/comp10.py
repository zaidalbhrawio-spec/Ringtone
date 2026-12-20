import sys, os, json, subprocess, wave, glob
sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import lib
W, H, FPS = 1080, 1920, 24
D = '/tmp/lk/w10'; FR = D+'/frames'; OUT = D+'/out'; os.makedirs(OUT, exist_ok=True)
FD = '/tmp/lk/fonts/Tajawal-%s.ttf'
def fnt(w, s): return ImageFont.truetype(FD % w, s)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); RED = (235, 70, 60)
plan = json.load(open(D+'/plan.json')); tm = json.load(open(D+'/timing.json')); seg = tm['seg']; END = tm['END']
NV = 12
def wdur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()
durs = [wdur(D+'/vo/t%02d.wav' % i) for i in range(NV)]
vo_at = [s[3] for s in seg]  # 0..10 items, 11 = END
LABELS = ['الصريخ', 'المايك', 'النداء بالاسم', 'جرس الكاونتر', 'البيجر', 'شاشة الأرقام', 'تلف عالطاولات', 'خلّيهم واقفين', 'الكاسة بتبرد', 'رنّة']
def T(d, xy, s, f, fill, anchor='mm'): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar')
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')

# ---- frame sequence of 3D shots
seq = []
for name, nf in plan:
    for k in range(1, nf+1): seq.append((name, k))
sh_start = {}; acc = 0
for name, nf in plan: sh_start[name] = acc/FPS; acc += nf
END3D = acc/FPS; N = int(round(END*FPS))
def shot_img(fi):
    name, k = seq[min(fi, len(seq)-1)]
    fp = f'{FR}/{name}_{k:04d}.png'
    while not os.path.exists(fp) and k > 1: k -= 1; fp = f'{FR}/{name}_{k:04d}.png'
    if not os.path.exists(fp): return Image.new('RGB', (540, 760), (40, 40, 40)), name, k
    return Image.open(fp).convert('RGB'), name, k

# ---- static background
yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
top = np.array([6, 44, 44]); bot = np.array([10, 22, 24])
g = top*(1-yy[..., None])+bot*yy[..., None]
vig = 1-0.35*(xx**2)[..., None]
BG = Image.fromarray(np.clip(g*vig, 0, 255).astype(np.uint8)[:, :, :] if False else np.clip(np.broadcast_to(g, (H, W, 3))*vig, 0, 255).astype(np.uint8))
FX, FY, FW, FH = 70, 450, 540, 760
mask = Image.new('L', (FW, FH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, FW-1, FH-1), 30, fill=255)
shadow = Image.new('RGBA', (FW+80, FH+80), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle((40, 50, FW+40, FH+50), 30, fill=(0, 0, 0, 150))
shadow = shadow.filter(ImageFilter.GaussianBlur(22))

fT1 = fnt('Regular', 58); fT1b = fnt('Bold', 64); fT2 = fnt('Light', 42)
fNum = fnt('Medium', 40); fL = fnt('Regular', 40); fLb = fnt('Bold', 44)

def cur_item(t):
    c = -1
    for i in range(1, 11):
        if t >= seg[i][1]: c = i
    return c

def title(d, t):
    a = ease((t-0.1)/0.5)
    if a <= 0: return
    al = int(255*a); y = 250+(1-a)*20
    s2 = 'طرق بتنادي فيها زبونك'; w2 = tw(s2, fT1); w1 = tw('10 ', fT1b)
    x0 = W/2+(w1+w2)/2
    d.text((x0, y), '10', font=fT1b, fill=LIME+(al,), anchor='rm')
    T(d, (x0-w1, y), s2, fT1, LG+(al,), 'rm')
    a2 = ease((t-0.9)/0.5)
    if a2 > 0: T(d, (W/2, 330+(1-a2)*14), 'أي وحدة عندك؟', fT2, (190, 205, 203, int(255*a2)))

def list_draw(d, lay, t):
    c = cur_item(t)
    for i in range(10):
        n = i+1; y = FY+40+i*74
        a = ease((t-0.3-i*0.05)/0.4)
        if a <= 0: continue
        xr = 1010
        if n == c:
            k = ease((t-seg[n][1])/0.25)
            col = LIME
            d.text((xr, y), f'{n}', font=fLb, fill=col+(int(255*a),), anchor='rm')
            T(d, (xr-62+(1-k)*20, y), LABELS[i], fLb, col+(int(255*k),), 'rm')
            # little lime bar
            d.rounded_rectangle((xr+18, y-18, xr+24, y+18), 3, fill=LIME+(int(255*k),))
        elif n < c:
            col = (175, 190, 188)
            d.text((xr, y), f'{n}', font=fNum, fill=col+(int(200*a),), anchor='rm')
            T(d, (xr-62, y), LABELS[i], fL, col+(200,), 'rm')
            if n <= 9 and c == 10:  # strike old ways when رنّة arrives
                k = ease((t-seg[10][1]-0.3-i*0.04)/0.3)
                if k > 0:
                    wl = tw(LABELS[i], fL)
                    d.line((xr-62-wl*k, y+2, xr-62, y+2), fill=RED+(230,), width=4)
        else:
            d.text((xr, y), f'{n}', font=fNum, fill=(120, 140, 138, int(170*a)), anchor='rm')

def notif_small(base, a):
    if a <= 0: return
    cw, chh = 470, 118
    lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 28, fill=(250, 250, 250, 245))
    ic = icon.resize((72, 72)); lay.paste(ic, (cw-92, 23), ic)
    T(d, (cw-108, 38), 'رنّة', fnt('Bold', 32), (26, 26, 26), 'rm'); T(d, (28, 38), 'الآن', fnt('Regular', 24), (120, 120, 120), 'lm')
    T(d, (cw-108, 82), 'طلبك رقم 27 جاهز!', fnt('Medium', 32), TEAL, 'rm')
    s = back(a); lay = lay.resize((max(1, int(cw*s)), max(1, int(chh*s))))
    base.alpha_composite(lay, (int(FX+FW/2-lay.width/2), int(FY+90-lay.height/2-(1-ease(a))*40)))

def compose(fi, t):
    im = BG.copy().convert('RGBA')
    if t < END3D:
        sh, name, k = shot_img(fi)
        if k <= 4 and fi > 4:  # quick crossfade from previous shot
            prev, _, _ = shot_img(fi-k)
            sh = Image.blend(prev, sh, k/4)
        c = cur_item(t)
        # frame pop on item change
        lt = t-(seg[c][1] if c > 0 else 0); s = 1.0 if c <= 0 else 0.96+0.04*back(lt/0.3)
        fw, fh = int(FW*s), int(FH*s); fx, fy = int(FX+(FW-fw)/2), int(FY+(FH-fh)/2)
        im.alpha_composite(shadow.resize((fw+80, fh+80)), (fx-40, fy-40))
        im.paste(sh.resize((fw, fh), Image.LANCZOS), (fx, fy), mask.resize((fw, fh)))
        d = ImageDraw.Draw(im)
        if c == 10:
            ka = ease((t-seg[10][1])/0.3)
            d.rounded_rectangle((fx-4, fy-4, fx+fw+3, fy+fh+3), 33, outline=LIME+(int(255*ka),), width=5)
        if name == 'S5b': notif_small(im, (t-sh_start['S5b']-0.35)/0.3)
        # number badge on frame
        if c > 0:
            bx, by = fx+24, fy+24
            d.rounded_rectangle((bx, by, bx+70, by+56), 18, fill=(0, 0, 0, 150))
            d.text((bx+35, by+29), str(c), font=fnt('Bold', 36), fill=LIME if c == 10 else LG, anchor='mm')
        title(d, t); list_draw(d, im, t)
    else:
        endcard(im, t)
    return im.convert('RGB')

thumbs = None
def get_thumbs():
    global thumbs
    if thumbs is None:
        thumbs = []
        for i in range(1, 11):
            a, L = seg[i][1], seg[i][2]
            fi = int((a+L*(0.75 if i < 10 else 0.85))*FPS)
            thumbs.append(shot_img(min(fi, len(seq)-1))[0])
    return thumbs
def endcard(im, t):
    t0 = END3D; d = ImageDraw.Draw(im)
    a = ease((t-t0)/0.4)
    T(d, (W/2, 250), 'وانت… أي وحدة عندك؟', fT1, LG+(int(255*a),))
    tw_, th_, gap = 176, 248, 14
    x0 = (W-(5*tw_+4*gap))/2; y0 = 360
    tmask = Image.new('L', (tw_, th_), 0); ImageDraw.Draw(tmask).rounded_rectangle((0, 0, tw_-1, th_-1), 18, fill=255)
    for i, th in enumerate(get_thumbs()):
        k = back((t-t0-0.05*i)/0.35)
        if k <= 0: continue
        r, cidx = divmod(i, 5)
        x = x0+(4-cidx)*(tw_+gap); y = y0+r*(th_+gap+40)  # RTL order
        w2, h2 = max(1, int(tw_*k)), max(1, int(th_*k))
        im.paste(th.resize((w2, h2)), (int(x+(tw_-w2)/2), int(y+(th_-h2)/2)), tmask.resize((w2, h2)))
        dd = ImageDraw.Draw(im)
        if k > 0.9:
            if i == 9:
                dd.rounded_rectangle((x-4, y-4, x+tw_+3, y+th_+3), 21, outline=LIME, width=5)
                dd.text((x+tw_/2, y+th_+24), '10', font=fnt('Bold', 30), fill=LIME, anchor='mm')
            else:
                ov = Image.new('RGBA', (tw_, th_), (0, 0, 0, 110)); im.alpha_composite(ov, (int(x), int(y)))
                dd = ImageDraw.Draw(im)
                dd.text((x+tw_/2, y+th_+24), str(i+1), font=fnt('Medium', 28), fill=(150, 165, 163), anchor='mm')
    d = ImageDraw.Draw(im)
    a3 = back((t-t0-0.9)/0.4)
    if t-t0 > 0.9:
        bw = 600*a3; d.rounded_rectangle((W/2-bw/2, 1000, W/2+bw/2, 1100), 50, fill=LIME)
        if a3 > 0.8: T(d, (W/2, 1052), 'اكتب «رنّة» بالكومنت', fnt('Medium', 46), TEAL)
    a4 = ease((t-t0-1.4)/0.4)
    if a4 > 0:
        T(d, (W/2, 1160+(1-a4)*12), 'وجرّبها ببلاش لمحلك', fnt('Regular', 42), LG+(int(255*a4),))
        lg = logo.resize((int(logo.width*190/logo.height), 190)); lg.putalpha(lg.getchannel('A').point(lambda v: int(v*a4)))
        im.alpha_composite(lg, (int(W/2-lg.width/2), 1240))

PV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
if PV:
    for t in PV: compose(int(t*FPS), t).save(f'{OUT}/pv_{t:.1f}.png')
    sys.exit()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
for fi in range(N):
    ff.stdin.write(compose(fi, fi/FPS).tobytes())
ff.stdin.close(); ff.wait()
b = lib.buf(END+0.5)
lib.music(b, 0.0, END, bpm=96, amp=0.45, drums=True)
for i in range(NV):
    with wave.open(D+'/vo/t%02d.wav' % i) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
    lib.add(b, x*1.6, vo_at[i])
for i in range(1, 10): lib.add(b, lib.tick(0.22), seg[i][1])
lib.add(b, lib.whoosh(0.4, 0.06), seg[10][1]-0.1)
lib.add(b, lib.chime(0.45), sh_start['S5b']+0.35)
lib.add(b, lib.chime(0.3), END3D+0.9)
lib.write_wav(OUT+'/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', OUT+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', END)
