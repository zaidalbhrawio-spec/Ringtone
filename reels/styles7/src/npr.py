import numpy as np, OpenEXR
from PIL import Image, ImageFilter
def load(path):
    f = OpenEXR.File(path, separate_channels=True); ch = {}
    for p in f.parts:
        for k, v in p.channels.items(): ch[k.split('ViewLayer.')[-1]] = v.pixels
    g = lambda n, cs: np.stack([ch[f'{n}.{c}'] for c in cs], -1).astype(np.float32)
    return dict(col=g('Diffuse Color', 'RGB'), comb=g('Combined', 'RGB'), N=g('Normal', 'XYZ'),
                Z=ch['Depth.Z'].astype(np.float32), idx=ch['Object Index.X'].astype(np.float32))
def srgb(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, 12.92*x, 1.055*np.power(x, 1/2.4)-0.055)
def lum(x): return x[..., 0]*0.2126+x[..., 1]*0.7152+x[..., 2]*0.0722
def boxblur(a, r):
    from scipy.ndimage import uniform_filter; return uniform_filter(a.astype(np.float32), 2*r+1)
def shade(d, blur=3):
    s = lum(d['comb'])/(lum(d['col'])+0.02)
    return boxblur(s, blur)
def edges(d, zt=0.04, nt=0.8):
    idx, Z, N = d['idx'], d['Z'], d['N']
    e = np.zeros(idx.shape, bool)
    for ax in (0, 1):
        di = np.abs(np.diff(idx, axis=ax)) > 0.5
        dz = np.abs(np.diff(Z, axis=ax))/(np.minimum(np.take(Z, range(Z.shape[ax]-1), axis=ax), np.take(Z, range(1, Z.shape[ax]), axis=ax))+1e-3) > zt
        dn = (np.take(N, range(N.shape[ax]-1), axis=ax)*np.take(N, range(1, N.shape[ax]), axis=ax)).sum(-1) < nt
        m = di | dz | dn
        if ax == 0: e[:-1] |= m
        else: e[:, :-1] |= m
    return e
def dilate(e, r):
    if r <= 0: return e
    from scipy.ndimage import maximum_filter; return maximum_filter(e.astype(np.uint8), 2*r+1) > 0
def toon(d, levels=(0.35,), tones=(0.72, 1.0), tint=(1, 1, 1)):
    s = shade(d); col = srgb(d['col'])
    k = np.full(s.shape, tones[-1], np.float32)
    for th, tv in sorted(zip(levels, tones[:-1]), reverse=True):
        pass
    k = np.full(s.shape, tones[0], np.float32)
    for i, th in enumerate(levels): k = np.where(s > th, tones[i+1], k)
    out = col*k[..., None]
    sh = (k < tones[-1])[..., None]
    out = np.where(sh, out*np.array(tint, np.float32), out)
    return out, s

rng = np.random.default_rng(7)
PAPER = None
def paper(h, w, base=(244, 236, 214), amt=10):
    n = rng.normal(0, 1, (h//4+1, w//4+1)).astype(np.float32)
    n = np.asarray(Image.fromarray(n).resize((w, h), Image.BILINEAR))
    return np.clip(np.array(base, np.float32)/255 + (n[..., None]*amt/255), 0, 1)
def tones(d, rel=(0.55,), vals=(0.7, 1.0)):
    s = shade(d, 5); m = np.median(s[d['idx'] > 0]) if (d['idx'] > 0).any() else 1.0
    k = np.full(s.shape, vals[0], np.float32)
    for i, th in enumerate(rel): k = np.where(s > th*m, vals[i+1], k)
    return k
def sat(x, f):
    l = lum(x)[..., None]; return np.clip(l+(x-l)*f, 0, 1)
def halftone(mask_amt, cell=6, angle=0.0):
    h, w = mask_amt.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s_ = np.cos(angle), np.sin(angle); u = (xx*c-yy*s_)/cell; v = (xx*s_+yy*c)/cell
    du = u-np.round(u); dv = v-np.round(v); r = np.sqrt(du*du+dv*dv)
    return r < (0.62*np.sqrt(np.clip(mask_amt, 0, 1)))
def sky(d, top, bot):
    h, w = d['idx'].shape; t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    return np.array(top, np.float32)/255*(1-t)+np.array(bot, np.float32)/255*t*np.ones((1, w, 1), np.float32)
def finish(x, bgmask, bg):
    return np.where(bgmask[..., None], bg, x)

def vector(d):
    col = sat(srgb(d['col']), 1.15); k = tones(d, (0.5,), (0.8, 1.0))
    out = col*k[..., None]
    e = edges(d, 0.05, 0.75)
    out = np.where(e[..., None], out*0.5, out)
    out = finish(out, d['idx'] == 0, sky(d, (190, 232, 240), (240, 248, 245)))
    return out
def anime(d):
    col = sat(srgb(d['col']), 1.3); k = tones(d, (0.45, 1.3), (0.7, 1.0, 1.12))
    tint = np.where((k < 0.8)[..., None], np.array([0.82, 0.85, 1.1], np.float32), 1.0)
    out = np.clip(col*k[..., None]*tint, 0, 1)
    e = dilate(edges(d, 0.03, 0.7), 1)
    out = np.where(e[..., None], np.array([0.14, 0.1, 0.2], np.float32), out)
    out = finish(out, d['idx'] == 0, sky(d, (110, 180, 245), (230, 244, 252)))
    return out
def comic(d):
    col = srgb(d['col']); col = np.round(sat(col, 1.3)*5)/5
    k = tones(d, (0.6,), (0.0, 1.0))
    out = col.copy()
    ht = halftone(np.where(k < 0.5, 0.55, 0.0), 5, 0.6)
    out = np.where(ht[..., None], out*0.25, out)
    e = dilate(edges(d, 0.035, 0.7), 1)
    out = np.where(e[..., None], 0.05, out)
    p = paper(*out.shape[:2], (246, 240, 225), 8)
    out = np.where((d['idx'] == 0)[..., None], p, out)
    return out*0.15+out*p*0.85
def sunday(d):
    col = sat(srgb(d['col']), 0.72)*np.array([1.0, 0.95, 0.84], np.float32)
    k = tones(d, (0.6,), (0.8, 1.0)); out = col*k[..., None]
    dots = halftone(np.where(k < 0.9, 0.35, 0.12), 4, 0.25)
    out = np.where(dots[..., None], out*0.86, out)
    out[..., 0] = np.roll(out[..., 0], 1, axis=1)
    e = dilate(edges(d, 0.04, 0.72), 1)
    out = np.where(e[..., None], np.array([0.2, 0.13, 0.09], np.float32), out)
    p = paper(*out.shape[:2], (240, 230, 204), 10)
    out = np.where((d['idx'] == 0)[..., None], np.array([0.78, 0.86, 0.88], np.float32), out)
    return np.clip(out*(0.25+0.8*p), 0, 1)
PAL = None
def pixel(d, palette):
    col = sat(srgb(d['col']), 1.2); k = tones(d, (0.5,), (0.72, 1.0)); out = col*k[..., None]
    e = edges(d, 0.06, 0.6)
    out = np.where(e[..., None], out*0.35, out)
    out = finish(out, d['idx'] == 0, np.array([0.06, 0.08, 0.14], np.float32))
    # quantize to palette
    flat = out.reshape(-1, 3); dd = ((flat[:, None, :]-palette[None])**2).sum(-1); q = palette[dd.argmin(1)]
    return q.reshape(out.shape)
def to8(x): return (np.clip(x, 0, 1)*255+0.5).astype(np.uint8)
