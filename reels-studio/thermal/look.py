"""Palette, sensor grain, HUD and captions."""
import json, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scenes import W, H, clamp, prog, ease, eo, lerp
P = '/home/user/Ringtone/reels-studio/fonts/'
LIME = (214, 255, 0); TEAL = (0, 70, 70)
STOPS = [(0, (2, 6, 22)), (.10, (6, 20, 62)), (.20, (16, 58, 150)), (.30, (52, 140, 232)), (.38, (92, 96, 214)), (.48, (124, 34, 150)), (.60, (206, 34, 98)), (.72, (246, 92, 34)), (.84, (255, 172, 34)), (.94, (255, 232, 120)), (1, (255, 252, 232))]
LUT = np.stack([np.interp(np.linspace(0, 1, 1024), [s for s, _ in STOPS], [c[k] for _, c in STOPS]) for k in range(3)], 1).astype(np.uint8)
_r = np.random.default_rng(3)
NOISE = [cv2.GaussianBlur(_r.normal(0, 1, (960, 540)).astype(np.float32), (0, 0), .7)*22 for _ in range(6)]
FPN = np.repeat(_r.normal(0, 1, (1, 540)), 960, 0).astype(np.float32)*2.2
_y, _x = np.mgrid[0:960, 0:540].astype(np.float32); VIG = 1-.32*np.clip(((_x/540-.5)**2*1.5+(_y/960-.5)**2)*2.2, 0, 1)
SCAN = np.ones((H, 1, 1), np.float32)
def colour(gray, f):
    a = cv2.GaussianBlur(gray, (0, 0), 1.5).astype(np.float32)*4.0118*VIG+NOISE[f % 6]+FPN
    return cv2.resize(LUT[np.clip(a, 0, 1023).astype(np.int16)], (W, H), interpolation=cv2.INTER_CUBIC)
_f = {}
def font(s, w=500):
    if (s, w) not in _f: _f[s, w] = ImageFont.truetype(P+f'Tajawal-{w}.ttf', s)
    return _f[s, w]
_sp = {}
def word(txt, size, col, w=500, sh=True):
    k = (txt, size, col, w, sh)
    if k not in _sp:
        ar = any('\u0600' <= ch <= '\u06ff' for ch in txt); f = font(size, w); kw = dict(direction='rtl', language='ar') if ar else {}
        L = f.getlength(txt, **kw); pad = 30; im = Image.new('RGBA', (int(L)+2*pad, int(size*1.7)+2*pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad, pad+size*1.15), txt, font=f, fill=col, anchor='ls', **kw)
        if sh:
            s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v*.75))); s.alpha_composite(im); im = s
        _sp[k] = (im, L, pad, pad+size*1.15)
    return _sp[k]
def put(im, sp, x, y, a=1.0):
    """x left of glyph run, y baseline."""
    s, L, px, py = sp
    if a <= 0: return
    if a < 1: s = s.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v*a)))
    im.paste(s, (int(round(x-px)), int(round(y-py))), s)
def caption(im, t, rows, t_out, y=330, size=60):
    """rows: [[(word, t_on, key)]]"""
    out = 1-prog(t, t_out-.18, t_out)
    for r, row in enumerate(rows):
        sps = [word(w, size, LIME if k else (255, 255, 255), 500) for w, _, k in row]; gap = size*.27
        x = W/2+(sum(s[1] for s in sps)+gap*(len(row)-1))/2
        for s, (_, on, _) in zip(sps, row):
            x -= s[1]; a = eo((t-on)/.22); put(im, s, x, y+r*size*1.42+(1-a)*14, a*out); x -= gap
def reticle(im, x, y, lx, ly, deg, label, a=1.):
    """Spot meter at (x,y); its reading is centred on (lx,ly)."""
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); c = (255, 255, 255, int(235*a)); r = 34
    for col, w in (((10, 14, 40, int(170*a)), 10), (c, 4)):
        for sx in (-1, 1):
            for sy in (-1, 1): d.line([(x+sx*r, y+sy*r*.4), (x+sx*r, y+sy*r), (x+sx*r*.4, y+sy*r)], fill=col, width=w)
        d.ellipse((x-w*.9, y-w*.9, x+w*.9, y+w*.9), fill=col)
    s = word(f'{deg}°', 100, (255, 255, 255)); put(im, s, lx-s[1]/2+10, ly, a)
    if label: s = word(label, 42, (255, 255, 255)); put(im, s, lx-s[1]/2, ly+58, a*.95)
_bar = Image.fromarray(np.repeat(LUT[np.linspace(1000, 40, 520).astype(int)][:, None], 12, 1))
def hud(im, a=1.):
    if a <= 0: return
    d = ImageDraw.Draw(im, 'RGBA'); c = (255, 255, 255, int(150*a)); m, L = 64, 56
    for x, y, sx, sy in ((m, 170, 1, 1), (W-m, 170, -1, 1), (m, H-330, 1, -1), (W-m, H-330, -1, -1)): d.line([(x+sx*L, y), (x, y), (x, y+sy*L)], fill=c, width=3)
    im.paste(_bar, (76, 700), Image.new('L', _bar.size, int(215*a)))
    for s, y in (('75°', 684), ('15°', 1258)): put(im, word(s, 28, (255, 255, 255)), 66, y, .8*a)
