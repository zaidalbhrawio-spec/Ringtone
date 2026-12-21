import sys, os, json, subprocess, wave, math
sys.path.insert(0, '/tmp/s7/py'); sys.path.insert(0, '/home/user/Ringtone/reels-studio')
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import lib, npr
from cfg import R
K = sys.argv[1]; C = R[K]; ST = C['style']
W, H, FPS = 1080, 1920, 24
D = f'/tmp/s7/r/{K}'; FR = D+'/frames'; OUT = D+'/out'; os.makedirs(OUT, exist_ok=True)
TM = json.load(open(D+'/timing.json')); SEG = TM['seg']; END = TM['END']; PLAN = TM['plan']; DUR = TM['durs']
FD = '/tmp/lk/fonts/Tajawal-%s.ttf'
def fnt(w, s): return ImageFont.truetype(FD % w, s)
TEAL = (0, 70, 70); LIME = (214, 255, 0); LG = (245, 247, 246); CH = (26, 26, 26); RED = (230, 50, 45)
def T(d, xy, s, f, fill, anchor='mm', **k): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl', language='ar', **k)
def tw(s, f): return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=f, direction='rtl', language='ar')
def ease(x): x = max(0, min(1, x)); return 1-(1-x)**3
def back(x): x = max(0, min(1, x)); c = 1.7; return 1+(c+1)*(x-1)**3+c*(x-1)**2
icon = Image.open('/home/user/Ringtone/reels-studio/brand/icon.png').convert('RGBA')
logo = Image.open('/mnt/project-files/brand/vertical_light.png').convert('RGBA')
rng = np.random.default_rng(3)
PALETTE = np.array([[13, 16, 30], [40, 44, 70], [90, 60, 50], [140, 90, 60], [200, 140, 90], [240, 200, 160], [255, 240, 220],
                    [0, 70, 70], [20, 110, 105], [60, 160, 140], [214, 255, 0], [150, 190, 40], [230, 60, 50], [160, 30, 40],
                    [250, 210, 60], [245, 247, 246], [170, 175, 180], [100, 105, 115], [50, 90, 160], [120, 170, 230], [200, 110, 60], [110, 60, 35]], np.float32)/255

# ---------- frame index
seq = []
for nm, n, al in PLAN:
    for k in range(1, n+1): seq.append((al, k, nm))
sh_start = {}; acc = 0
for nm, n, al in PLAN: sh_start[al] = acc/FPS; acc += n
END3D = acc/FPS; N = int(round(END*FPS))
cache = {}
def src(fi):
    al, k, nm = seq[min(fi, len(seq)-1)]
    if ST == 'clay': k = k-((k-1) % 2)
    key = (al, k)
    if key in cache: return cache[key], al, k, nm
    ext = 'exr' if ST in ('vector', 'anime', 'comic', 'sunday', 'pixel') else 'png'
    p = f'{FR}/{al}_{k:04d}.{ext}'
    kk = k
    while not os.path.exists(p) and kk > 1: kk -= 1; p = f'{FR}/{al}_{kk:04d}.{ext}'
    if not os.path.exists(p): im = Image.new('RGB', (W, H), (30, 30, 30))
    elif ext == 'exr':
        d = npr.load(p)
        if ST == 'pixel':
            a = npr.pixel(d, PALETTE); im = Image.fromarray(npr.to8(a)).resize((W, H), Image.NEAREST)
        else:
            a = getattr(npr, ST)(d); im = Image.fromarray(npr.to8(a)).resize((W, H), Image.LANCZOS)
    else:
        im = Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)
    cache.clear(); cache[key] = im
    return im, al, k, nm
def seg_at(t):
    c = 0
    for s in SEG:
        if t >= s['t']: c = s['i']
    return c

# ---------- captions
CAPF = {'pixel': ('Bold', 58), 'comic': ('Bold', 46), 'vector': ('Medium', 50), 'sunday': ('Bold', 46), 'anime': ('Bold', 50), 'clay': ('Medium', 50), 'feature': ('Regular', 52)}
def wrap(s, f, maxw=820):
    ws = s.split(); rows = [[]]
    for w in ws:
        if rows[-1] and tw(' '.join(rows[-1]+[w]), f) > maxw: rows.append([w])
        else: rows[-1].append(w)
    return [' '.join(r) for r in rows]
def caption(im, t):
    i = seg_at(t); s = SEG[i]
    if s['shot'] is None and i == len(SEG)-1 and ST != 'clay': return
    if ST == 'sunday' and i == 0: return
    a = ease((t-s['vo']+0.1)/0.3); 
    if a <= 0: return
    f = fnt(*CAPF[ST]); rows = wrap(s['txt'], f); y0 = 300
    lay = Image.new('RGBA', (W, 140+90*len(rows)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    hh = 78
    for r, row in enumerate(rows):
        y = 70+r*hh; wl = tw(row, f)
        if ST == 'comic':
            d.rectangle((W/2-wl/2-28, y-38, W/2+wl/2+28, y+40), fill=(255, 226, 60), outline=(10, 10, 10), width=5)
            T(d, (W/2, y), row, f, (10, 10, 10))
        elif ST == 'sunday':
            d.rounded_rectangle((W/2-wl/2-30, y-38, W/2+wl/2+30, y+40), 14, fill=(245, 236, 210), outline=(70, 45, 30), width=4)
            T(d, (W/2, y), row, f, (70, 45, 30))
        elif ST == 'vector':
            d.rounded_rectangle((W/2-wl/2-34, y-38, W/2+wl/2+34, y+40), 40, fill=(255, 255, 255, 235))
            T(d, (W/2, y), row, f, TEAL)
        elif ST == 'pixel':
            T(d, (W/2, y), row, f, (255, 255, 255), stroke_width=6, stroke_fill=(13, 16, 30))
        elif ST == 'anime':
            T(d, (W/2, y), row, f, (255, 255, 255), stroke_width=7, stroke_fill=(30, 20, 60))
        elif ST == 'clay':
            d.rounded_rectangle((W/2-wl/2-34, y-40, W/2+wl/2+34, y+42), 42, fill=(250, 240, 228, 240))
            T(d, (W/2, y), row, f, (90, 50, 35))
        else:
            sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); T(ImageDraw.Draw(sh), (W/2, y), row, f, (0, 0, 0, 200))
            lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
            T(d, (W/2, y), row, f, (255, 255, 255))
    if ST == 'pixel':
        lay = lay.resize((lay.width//3, lay.height//3), Image.NEAREST).resize(lay.size, Image.NEAREST)
    lay.putalpha(lay.getchannel('A').point(lambda v: int(v*a)))
    im.alpha_composite(lay, (0, int(y0-70+(1-a)*20)))

def notif(im, a, y=760, title='طلبك رقم 27 جاهز!'):
    if a <= 0: return
    cw, chh = 880, 200
    lay = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, cw-1, chh-1), 46, fill=(250, 250, 250, 245))
    ic = icon.resize((120, 120)); lay.paste(ic, (cw-160, 40), ic)
    T(d, (cw-185, 65), 'رنّة', fnt('Bold', 50), CH, 'rm'); T(d, (50, 65), 'الآن', fnt('Regular', 34), (120, 120, 120), 'lm')
    T(d, (cw-185, 138), title, fnt('Medium', 50), TEAL, 'rm')
    s = back(a); lay = lay.resize((max(1, int(cw*s)), max(1, int(chh*s))))
    if ST == 'pixel': lay = lay.resize((max(1, lay.width//5), max(1, lay.height//5)), Image.NEAREST).resize(lay.size, Image.NEAREST)
    im.alpha_composite(lay, (int(W/2-lay.width/2), int(y-lay.height/2-(1-ease(a))*60)))

def big(im, s, a, y, col, f, stroke=(0, 0, 0), sw=10, scale=1.0, pix=False):
    if a <= 0: return
    lay = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ar = any('\u0600' <= ch <= '\u06ff' for ch in s)
    if ar: T(d, (W/2, 150), s, f, col, stroke_width=sw, stroke_fill=stroke)
    else: d.text((W/2, 150), s, font=f, fill=col, anchor='mm', stroke_width=sw, stroke_fill=stroke)
    sc = back(a)*scale
    lay = lay.resize((max(1, int(W*sc)), max(1, int(300*sc))))
    if pix: lay = lay.resize((max(1, lay.width//6), max(1, lay.height//6)), Image.NEAREST).resize(lay.size, Image.NEAREST)
    im.alpha_composite(lay, (int(W/2-lay.width/2), int(y-lay.height/2)))

def speedlines(im, t, cx=W/2, cy=H/2, n=70, col=(255, 255, 255, 170)):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r2 = np.random.default_rng(int(t*12))
    for _ in range(n):
        a = r2.uniform(0, 2*math.pi); r0 = r2.uniform(380, 600); r1 = 1500; w = r2.uniform(2, 9)
        p0 = (cx+math.cos(a)*r0, cy+math.sin(a)*r0); p1 = (cx+math.cos(a)*r1, cy+math.sin(a)*r1)
        d.line([p0, p1], fill=col, width=int(w))
    im.alpha_composite(lay)

def rings(im, cx, cy, t, col=(214, 255, 0), n=3):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for j in range(n):
        ph = ((t*1.2)+j/n) % 1; r = 40+ph*260; al = int(255*(1-ph))
        d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=col+(al,), width=8)
    im.alpha_composite(lay)

# ---------- endcards
def endcard(im, t, t0):
    bgc = {'pixel': (13, 16, 30), 'comic': (250, 244, 228), 'vector': (0, 70, 70), 'sunday': (238, 226, 198), 'anime': (0, 70, 70), 'clay': (0, 70, 70), 'feature': (0, 70, 70)}[ST]
    base = Image.new('RGBA', (W, H), bgc+(255,)); d = ImageDraw.Draw(base)
    a = ease((t-t0)/0.5)
    if ST == 'pixel':
        big(base, 'LEVEL COMPLETE', ease((t-t0)/0.3), 420, LIME, fnt('Bold', 110), (0, 0, 0), 8, 0.9, True)
        for j in range(3):
            big(base, '★', back((t-t0-0.3-j*0.15)/0.3), 600, (250, 210, 60), fnt('Bold', 1), (0, 0, 0), 0, 1, True) if False else None
            sa = back((t-t0-0.3-j*0.15)/0.3)
            if sa > 0:
                cx = W/2+(j-1)*170; r_ = 60*sa
                pts = [(cx+r_*math.cos(-math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else 0.45), 600+r_*math.sin(-math.pi/2+k*math.pi/5)*(1 if k % 2 == 0 else 0.45)) for k in range(10)]
                d.polygon(pts, fill=(250, 210, 60), outline=(0, 0, 0))
        txtc, pillc, pilltxt = LG, LIME, TEAL
    elif ST == 'comic':
        d.rectangle((40, 40, W-40, H-40), outline=(10, 10, 10), width=12)
        s = back((t-t0)/0.35)
        if s > 0:
            st = Image.new('RGBA', (760, 220), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rounded_rectangle((10, 10, 750, 210), 20, outline=(200, 30, 30, 255), width=14)
            T(sd, (380, 112), 'القضية انحلّت', fnt('Bold', 96), (200, 30, 30))
            st = st.rotate(-8, expand=True, resample=Image.BICUBIC); st = st.resize((int(st.width*(2-s)), int(st.height*(2-s))))
            base.alpha_composite(st, (int(W/2-st.width/2), int(440-st.height/2)))
        txtc, pillc, pilltxt = (10, 10, 10), (255, 226, 60), (10, 10, 10)
    elif ST == 'sunday':
        d.rectangle((50, 50, W-50, H-50), outline=(70, 45, 30), width=6)
        T(d, (W/2, 200), 'جريدة الكافيه', fnt('Bold', 80), (70, 45, 30)); d.line((90, 270, W-90, 270), fill=(70, 45, 30), width=4)
        T(d, (W/2, 420), 'خبر سعيد: ولا زبون استنى', fnt('Bold', 64), (70, 45, 30, int(255*a)))
        txtc, pillc, pilltxt = (70, 45, 30), (0, 70, 70), LG
    else:
        txtc, pillc, pilltxt = LG, LIME, TEAL
    lg = logo.resize((int(logo.width*(280 if ST in ('comic', 'sunday') else 360)/logo.height), 280 if ST in ('comic', 'sunday') else 360)); s = 0.85+0.15*back((t-t0-0.2)/0.6)
    if ST in ('comic', 'sunday'):
        card = Image.new('RGBA', (lg.width+120, lg.height+100), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width-1, card.height-1), 50, fill=(0, 70, 70, 255))
        card.alpha_composite(lg, (60, 50)); lg = card
    lg2 = lg.resize((max(1, int(lg.width*s)), max(1, int(lg.height*s))))
    if t-t0 > 0.2: base.alpha_composite(lg2, (int(W/2-lg2.width/2), int(820-lg2.height/2)))
    a2 = ease((t-t0-0.6)/0.4)
    if a2 > 0: T(d, (W/2, 1080+(1-a2)*20), 'جرّبها ببلاش لمحلك', fnt('Medium', 66), txtc+(int(255*a2),))
    a3 = back((t-t0-1.0)/0.4)
    if t-t0 > 1.0:
        bw = 640*a3; d.rounded_rectangle((W/2-bw/2, 1180, W/2+bw/2, 1290), 55, fill=pillc)
        if a3 > 0.8: T(d, (W/2, 1236), 'اكتب «رنّة» بالكومنت', fnt('Medium', 50), pilltxt)
    im.alpha_composite(base)

# ---------- per-style overlays
def overlays(im, t, al, k, nm):
    i = seg_at(t); s = SEG[i]; lt = t-sh_start.get(al, 0); d = ImageDraw.Draw(im)
    if ST == 'pixel':
        # HUD
        hud = Image.new('RGBA', (W, 160), (13, 16, 30, 200)); hd = ImageDraw.Draw(hud)
        hd.text((60, 80), 'LV1' if i < 4 else 'LV2', font=fnt('Bold', 56), fill=LIME, anchor='lm')
        sec = min(int(t*30), 12*60) if i < 4 else int((t-SEG[4]['t'])*8)
        hd.text((W/2, 80), f'{sec//60:02d}:{sec % 60:02d}', font=fnt('Bold', 56), fill=(255, 255, 255), anchor='mm')
        hp = 1.0 if i >= 4 else max(0, 1-t/SEG[4]['t'])
        hd.rectangle((W-380, 55, W-60, 105), outline=(255, 255, 255), width=6)
        hd.rectangle((W-372, 63, W-372+int(304*hp), 97), fill=(230, 60, 50) if hp < 0.4 else LIME)
        hud = hud.resize((W//5, 32), Image.NEAREST).resize((W, 160), Image.NEAREST); im.alpha_composite(hud, (0, 0))
        if i == 0 or (i == 3 and lt > 0.6):
            ov = Image.new('RGBA', (W, H), (120, 0, 0, 90)); im.alpha_composite(ov)
            big(im, 'GAME OVER', ease((t-(s['t'] if i == 0 else s['t']+0.6))/0.25), 1000, (255, 60, 50), fnt('Bold', 150), (0, 0, 0), 10, 1.0, True)
        if i == 4:
            big(im, '> CONTINUE', ease((t-s['t'])/0.25) if (int(t*3) % 2 == 0 or t-s['t'] > 1.2) else 0, 1450, (255, 255, 255), fnt('Bold', 90), (0, 0, 0), 8, 1.0, True)
        if nm == 'S5b': notif(im, (lt-0.3)/0.3, 1250)
    elif ST == 'comic':
        # panel border + gutter
        d.rectangle((0, 0, W-1, H-1), outline=(250, 244, 228), width=40); d.rectangle((40, 40, W-41, H-41), outline=(10, 10, 10), width=10)
        if i == 0:
            st = Image.new('RGBA', (520, 140), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
            sd.rectangle((6, 6, 514, 134), outline=(200, 30, 30, 230), width=10); sd.text((260, 72), 'CASE #27', font=fnt('Bold', 80), fill=(200, 30, 30, 230), anchor='mm')
            st = st.rotate(10, expand=True, resample=Image.BICUBIC); sa = back((t-0.8)/0.3)
            if sa > 0: st = st.resize((int(st.width*sa), int(st.height*sa))); im.alpha_composite(st, (int(W/2-st.width/2), int(1350-st.height/2)))
        if nm == 'B_CALL':
            bub = Image.new('RGBA', (700, 360), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
            pts = [(350+math.cos(a_)*(330 if j % 2 == 0 else 250), 180+math.sin(a_)*(170 if j % 2 == 0 else 120)) for j, a_ in enumerate(np.linspace(0, 2*math.pi, 28, endpoint=False))]
            bd.polygon(pts, fill=(255, 255, 255), outline=(10, 10, 10), width=8); T(bd, (350, 185), 'محمد!! أحمد!!', fnt('Bold', 76), (200, 30, 30))
            sa = back(lt/0.25); bub = bub.resize((max(1, int(700*sa)), max(1, int(360*sa)))); im.alpha_composite(bub, (int(W/2-bub.width/2+60), int(1300-bub.height/2)))
        if i in (1, 2, 3):
            tag = Image.new('RGBA', (300, 110), (0, 0, 0, 0)); td = ImageDraw.Draw(tag)
            td.rectangle((4, 4, 296, 106), fill=(250, 244, 228), outline=(10, 10, 10), width=6); T(td, (150, 58), f'دليل #{i}', fnt('Bold', 54), (10, 10, 10))
            im.alpha_composite(tag, (W-370, 1500))
        if nm == 'DET_CU' and lt > 1.0:
            big(im, '!', back((lt-1.0)/0.2), 1560, (200, 30, 30), fnt('Bold', 260), (10, 10, 10), 10)
        if nm == 'S5b': notif(im, (lt-0.3)/0.3, 1250)
    elif ST == 'vector':
        if nm == 'B_CALL': rings(im, W/2, 1000, lt, (255, 255, 255), 3)
        if al == 'BUDS_CU~1':
            notif(im, (lt-0.4)/0.3, 1250); rings(im, 250, 790, lt, LIME, 3)
        if nm == 'BUDS_CU' and al == 'BUDS_CU' and lt > 1.2:
            big(im, '🎧', 0, 0, LIME, fnt('Bold', 10))
        if nm == 'BUDS_ROOM':
            for j, (lbl, x, y) in enumerate((('تليفون', 300, 1150), ('سماعات', 740, 1020), ('حكي', 820, 720))):
                a_ = back((lt-0.6-j*0.9)/0.3)
                if a_ > 0:
                    tg = Image.new('RGBA', (300, 100), (0, 0, 0, 0)); tgd = ImageDraw.Draw(tg)
                    tgd.rounded_rectangle((0, 0, 299, 99), 50, fill=(214, 255, 0)); T(tgd, (150, 52), lbl, fnt('Medium', 48), TEAL)
                    tg = tg.resize((max(1, int(300*a_)), max(1, int(100*a_)))); im.alpha_composite(tg, (int(x-tg.width/2), int(y-tg.height/2)))
    elif ST == 'sunday':
        d.rectangle((0, 0, W-1, H-1), outline=(238, 226, 198), width=36); d.rounded_rectangle((36, 36, W-37, H-37), 30, outline=(70, 45, 30), width=8)
        if i == 0:
            mh = Image.new('RGBA', (W-120, 330), (0, 0, 0, 0)); md = ImageDraw.Draw(mh)
            md.rectangle((0, 0, W-121, 329), fill=(245, 236, 210, 245), outline=(70, 45, 30), width=6)
            T(md, ((W-120)/2, 60), 'جريدة الكافيه · عدد الأحد', fnt('Bold', 44), (70, 45, 30)); md.line((30, 110, W-150, 110), fill=(70, 45, 30), width=3)
            T(md, ((W-120)/2, 175), 'عاجل: زبون عالتراس من 40 دقيقة', fnt('Bold', 58), (150, 30, 25))
            T(md, ((W-120)/2, 260), 'وطلبه جاهز من 35!', fnt('Bold', 58), (150, 30, 25))
            a_ = ease((t-0.1)/0.4); mh.putalpha(mh.getchannel('A').point(lambda v: int(v*a_)))
            im.alpha_composite(mh, (60, int(1300+(1-a_)*80)))
        if nm == 'B_CALL':
            bub = Image.new('RGBA', (620, 260), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
            bd.ellipse((0, 0, 619, 219), fill=(250, 244, 228), outline=(70, 45, 30), width=6); bd.polygon([(220, 200), (160, 258), (290, 210)], fill=(250, 244, 228), outline=(70, 45, 30))
            T(bd, (310, 110), 'طلب رقم 27!!', fnt('Bold', 64), (70, 45, 30))
            sa = back(lt/0.25); bub = bub.resize((max(1, int(620*sa)), max(1, int(260*sa)))); im.alpha_composite(bub, (int(W/2-bub.width/2), 1350))
        if nm == 'TER_WAIT':
            for j in range(4):
                a_ = ease((lt-0.3-j*0.25)/0.2)
                if a_ > 0: T(d, (300+j*60, 1250-j*50), 'z', fnt('Bold', 70+j*10), (70, 45, 30, int(255*a_)))
        if nm == 'TER_PHONE': notif(im, (lt-0.3)/0.3, 1300)
    elif ST == 'anime':
        if i == 0:
            speedlines(im, t, W/2, 1000)
            cnt = min(100, int(1+99*ease(t/max(0.5, SEG[1]['t']-0.3))))
            big(im, str(cnt), 1, 1350, (255, 255, 255), fnt('Bold', 230), (30, 20, 60), 12)
        if i == 1:
            if t-s['t'] < 1.0: big(im, '101', back((t-s['t'])/0.2), 1350, (255, 60, 60), fnt('Bold', 260), (30, 20, 60), 14)
            if 1.0 < t-s['t'] < 1.12: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 230)))
            if t-s['t'] >= 1.0: speedlines(im, t, W/2, 1100, 90, (255, 40, 40, 140))
        if nm == 'MOH_TURN':
            for j, nmx in enumerate(('محمد؟', 'أحمد؟', 'محمود؟')):
                a_ = back((lt-0.2-j*0.35)/0.25)
                if a_ > 0: big(im, nmx, a_, 1150+j*190, (255, 255, 255), fnt('Bold', 90), (30, 20, 60), 9, 0.9)
        if nm == 'S5':
            glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
            pulse = 0.6+0.4*math.sin(lt*8)
            gd.ellipse((W/2-420, 900-420, W/2+420, 900+420), fill=(214, 255, 0, int(90*pulse)))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60))); speedlines(im, t, W/2, 950, 50, (214, 255, 0, 120))
        if nm == 'S5b': notif(im, (lt-0.3)/0.3, 1300)
    elif ST == 'clay':
        if nm == 'BABY_CRY':
            for j in range(3):
                a_ = back((lt-0.1-j*0.2)/0.2)
                if a_ > 0: big(im, 'واااء', a_, 1250+j*170, (255, 255, 255), fnt('Bold', 150-j*25), (120, 40, 40), 10, 1.0)
        if nm == 'B_CALL': rings(im, W/2, 950, lt, (255, 255, 255), 3)
        if nm == 'MOM_PHONE': notif(im, (lt-0.6)/0.3, 1350)
        if al == 'BABY_CU~1':
            a4 = back((lt-1.2)/0.4)
            if a4 > 0:
                ic = icon.resize((max(1, int(170*a4)), max(1, int(170*a4)))); im.alpha_composite(ic, (int(W/2-ic.width/2), int(1330-ic.height/2)))
                pl = Image.new('RGBA', (620, 104), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl); pd.rounded_rectangle((0, 0, 619, 103), 52, fill=LIME)
                T(pd, (310, 54), 'اكتب «رنّة» بالكومنت', fnt('Medium', 48), TEAL); pl = pl.resize((max(1, int(620*a4)), max(1, int(104*a4))))
                im.alpha_composite(pl, (int(W/2-pl.width/2), int(1520-pl.height/2)))
            for j in range(3):
                a_ = ease((lt-0.3-j*0.3)/0.3)
                if a_ > 0: T(d, (700+j*55, 1150-j*60), 'z', fnt('Bold', 64+j*12), (255, 255, 255, int(230*a_)))
    elif ST == 'feature':
        if nm == 'DRIVERS':
            for j in range(5):
                a_ = back((lt-1.4-j*0.45)/0.25)
                if a_ > 0:
                    bub = Image.new('RGBA', (240, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
                    bd.rounded_rectangle((0, 0, 239, 95), 40, fill=(255, 255, 255, 240)); bd.polygon([(80, 90), (60, 110), (110, 92)], fill=(255, 255, 255, 240))
                    T(bd, (120, 48), 'جاهز؟', fnt('Medium', 50), TEAL)
                    bub = bub.resize((max(1, int(240*a_)), max(1, int(110*a_))))
                    im.alpha_composite(bub, (int([260, 560, 380, 700, 160][j]), int([1050, 980, 1250, 1180, 1300][j])))
        if nm == 'S5b': notif(im, (lt-0.3)/0.3, 1300)
        if nm == 'DRV_OUT': notif(im, (lt-0.5)/0.3, 1300, 'طلب التوصيل رقم 14 جاهز')

def grade(im):
    if ST == 'clay':
        dx, dy = rng.integers(-2, 3, 2)
        im = im.transform(im.size, Image.AFFINE, (1, 0, dx, 0, 1, dy))
    return im

def compose(fi):
    t = fi/FPS
    if t < END3D:
        src_im, al, k, nm = src(fi)
        im = grade(src_im).convert('RGBA')
        if ST == 'feature' or ST == 'clay':
            vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -200, W+300, H+200), fill=255)
            im = Image.composite(im, Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.35), vg.filter(ImageFilter.GaussianBlur(160)))
        if k <= 3 and fi > 3 and ST not in ('pixel', 'clay'):
            prev, _, _, _ = src(fi-k)
            im = Image.blend(grade(prev).convert('RGBA'), im, k/3) if False else im
        overlays(im, t, al, k, nm)
    else:
        im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); endcard(im, t, END3D)
    caption(im, t)
    return im.convert('RGB')

PV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
if PV:
    for t in PV: compose(int(t*FPS)).save(f'{OUT}/pv_{t:05.1f}.png')
    sys.exit()
if os.environ.get('AUDIO_ONLY'): pass
else:
  ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', OUT+'/video.mp4'], stdin=subprocess.PIPE)
  for fi in range(N): ff.stdin.write(compose(fi).tobytes())
  ff.stdin.close(); ff.wait()
# ---------- audio
b = lib.buf(END+0.5)
if ST == 'pixel':
    SR = lib.SR; notes = [64, 67, 71, 72, 71, 67, 64, 60]
    for j in range(int(END*6)):
        m = notes[j % 8] + (0 if (j//16) % 2 == 0 else 5); n_ = int(SR*0.14); tt = np.arange(n_)/SR
        sq = np.sign(np.sin(2*np.pi*lib.note(m)*tt))*0.05*np.exp(-tt*8); lib.add(b, sq, j/6)
        if j % 2 == 0:
            bs = np.sign(np.sin(2*np.pi*lib.note(m-24)*tt))*0.05*np.exp(-tt*5); lib.add(b, bs, j/6)
else:
    bpm = {'comic': 84, 'vector': 104, 'sunday': 96, 'anime': 120, 'clay': 88, 'feature': 92}[ST]
    lib.music(b, 0.0, END, bpm=bpm, amp=0.4, drums=ST not in ('clay', 'sunday'))
for i, s in enumerate(SEG):
    with wave.open(D+'/vo/t%02d.wav' % i) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64)/32768
    lib.add(b, x*1.6, s['vo'])
    if i > 0: lib.add(b, lib.whoosh(0.35, 0.05), s['t']-0.12)
for al in sh_start:
    if al.startswith(('S5b', 'MOM_PHONE', 'TER_PHONE', 'BUDS_CU~1', 'DRV_OUT')): lib.add(b, lib.chime(0.45), sh_start[al]+0.35)
lib.add(b, lib.chime(0.3), END3D+0.2)
lib.write_wav(OUT+'/audio.wav', b)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT+'/video.mp4', '-i', OUT+'/audio.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-shortest', OUT+'/final.mp4'], check=True)
print('OK', K, END)
