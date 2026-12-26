"""Paper-cut kit: every shape is a sheet of textured paper with a cut edge and a drop shadow. COLD (0..1) chills all colours."""
import math, random
import numpy as np, skia
W, H = 1080, 1920
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def prog(t, a, b): return clamp((t-a)/(b-a))
def ease(x): x = clamp(x); return x*x*x*(x*(6*x-15)+10)
def eo(x): x = clamp(x); return 1-(1-x)**3
def back(x, s=1.5): x = clamp(x)-1; return x*x*((s+1)*x+s)+1
def lerp(a, b, x): return a+(b-a)*x
def hx(s): return tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
INK, TEAL, LIME, CREAM = hx('0A3636'), (0, 70, 70), (214, 255, 0), hx('FFF4DF')
APR, SUN, PEACH, WOOD, WOOD2 = hx('F7C68B'), hx('FCE3B8'), hx('F2AE70'), hx('9A5530'), hx('7D4023')
TERRA, COFFEE, BUN, BUN2, PATTY, CHEESE, LEAF, TOMATO, FRY, RED = hx('CF6238'), hx('4B2615'), hx('E2963F'), hx('F0B45E'), hx('6A3420'), hx('FFC22E'), hx('74A63A'), hx('DB4630'), hx('FFD05A'), hx('D9432F')
SKIN, SKIN2, HAIR, SHIRT, STEAM = hx('E9AC80'), hx('D9936A'), hx('3A231A'), hx('2F7F78'), hx('FFFDF6')
class St: cold = 0.; f = 0; n = 0
def chill(c, k=None):
    k = St.cold if k is None else k
    if k <= 0: return c
    l = .3*c[0]+.59*c[1]+.11*c[2]; g = [lerp(c[i], l, .72)*m+a for i, m, a in ((0, .74, 12), (1, .84, 18), (2, .93, 30))]
    return tuple(int(clamp(lerp(c[i], g[i], k), 0, 255)) for i in range(3))
def col(c, a=1.): return skia.Color(*[int(clamp(v, 0, 255)) for v in c], int(255*clamp(a)))
def shade(c, k): return tuple(clamp(v*k, 0, 255) for v in c)
def _tex():
    import cv2
    r = np.random.default_rng(5); n = r.normal(0, 1, (512, 512)).astype(np.float32)
    w = lambda s, m=cv2.BORDER_WRAP: (lambda q: q/q.std())(cv2.GaussianBlur(np.tile(n, (3, 3)), (0, 0), s)[512:1024, 512:1024])
    fib = cv2.GaussianBlur(np.tile(r.normal(0, 1, (512, 512)).astype(np.float32), (3, 3)), (0, 0), sigmaX=6, sigmaY=.7)[512:1024, 512:1024]; fib /= fib.std()
    v = np.clip(236+4.5*w(.8)+2.2*w(5)+3.5*fib, 195, 255).astype(np.uint8)
    return skia.Image.fromarray(np.dstack([v, v, v, np.full_like(v, 255)]), skia.kRGBA_8888_ColorType)
TEX = _tex().makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat, skia.SamplingOptions(skia.FilterMode.kLinear))
def P(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: {2: p.lineTo, 4: p.quadTo, 6: p.cubicTo}[len(q)](*q)
    if close: p.close()
    return p
def R(x, y, w, h, r=0): p = skia.Path(); p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r) if r else p.addRect(skia.Rect.MakeXYWH(x, y, w, h)); return p
def E(x, y, rx, ry): p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x-rx, y-ry, 2*rx, 2*ry)); return p
def pap(c, path, color, d=10, seed=None, rough=1.3, raw=False, a=1.):
    """d = height above the sheet below (drives the shadow)."""
    St.n += 1; seed = St.n if seed is None else seed; rgb = color if raw else chill(color)
    if rough:                                               # hand-cut edge; it 'boils' a little like real stop motion
        q = skia.Path(); eff = skia.DiscretePathEffect.Make(26, rough, seed*7+(St.f//3) % 3)
        rec = skia.StrokeRec(skia.StrokeRec.InitStyle.kFill_InitStyle) if hasattr(skia, 'StrokeRec') else None
    p = skia.Paint(AntiAlias=True)
    if rough: p.setPathEffect(eff)
    if d:
        for o, b, al in ((d*.9, d*.95, .30), (d*.22, 2.2, .26)):
            s = skia.Paint(p); s.setColor(skia.Color(48, 22, 10, int(255*al*a))); s.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1, b)))
            c.save(); c.translate(o*.35, o); c.drawPath(path, s); c.restore()
    p.setColor(col(shade(rgb, 1.13), a)); c.save(); c.translate(-1.2, -2.2); c.drawPath(path, p); c.restore()      # lit edge of the sheet
    p.setColor(col(shade(rgb, 1.07), a)); c.drawPath(path, p)
    t = skia.Paint(p); t.setShader(TEX); t.setBlendMode(skia.BlendMode.kMultiply); t.setAlphaf(a)
    c.drawPath(path, t)
def ink(c, path, color, w=7, a=1., raw=False):
    c.drawPath(path, skia.Paint(AntiAlias=True, Color=col(color if raw else chill(color), a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
class at:
    def __init__(s, c, x, y, k=1., r=0., jit=1.):
        s.c = c; rn = random.Random((St.f//3)*31+int(x*3+y)); s.a = (x+rn.uniform(-1, 1)*jit, y+rn.uniform(-1, 1)*jit, k, r+rn.uniform(-.25, .25)*jit)
    def __enter__(s): x, y, k, r = s.a; s.c.save(); s.c.translate(x, y); s.c.rotate(r); s.c.scale(k, k)
    def __exit__(s, *a): s.c.restore()

# ------------------------------------------------------------- objects
def ribbon(c, x, y, L, t, up, side=1, w=58, ph=0., wilt=0.):
    """A curling strip of paper steam. up 0..1 = how much has grown, wilt 0..1 = limp and falling."""
    if up <= .02: return
    n = 34; L = L*up*lerp(1, .62, wilt); pts = [(x, y)]; th = []; tip = lerp(1, .15, wilt)
    for i in range(n):
        s = i/n; a = -90+side*(26*math.sin(s*6.2+ph+t*1.5)*(1-wilt)+(s**4)*430*tip*up+lerp(0, 205, wilt)*min(1, s*1.9)**1.3)
        a = math.radians(a); th.append(a); px, py = pts[-1]; pts.append((px+math.cos(a)*L/n, py+math.sin(a)*L/n))
    th.append(th[-1]); l, r = [], []
    for i, (px, py) in enumerate(pts):
        ww = w*(.62+.38*math.sin(min(1, i/n*1.5)*math.pi/2))*(1-.62*(i/n)**3)/2*lerp(1, .8, wilt); nx, ny = -math.sin(th[i]), math.cos(th[i]); l.append((px+nx*ww, py+ny*ww)); r.append((px-nx*ww, py-ny*ww))
    out = P(l+r[::-1]); base = tuple(lerp(STEAM[i], (150, 160, 170)[i], wilt*.75) for i in range(3))
    for o, b, al in ((13, 10, .26), (4, 2.5, .22)):
        s = skia.Paint(AntiAlias=True, Color=skia.Color(60, 30, 15, int(255*al)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, b)); c.save(); c.translate(o*.4, o); c.drawPath(out, s); c.restore()
    for i in range(n):                                       # shade by facing, so the curl reads as bent paper
        k = 1.03-.13*(.5+.5*math.sin(th[i]*side+.6)); q = P([l[i], l[i+1], r[i+1], r[i]]); pt = skia.Paint(AntiAlias=True, Color=col(shade(base, k)), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=1); c.drawPath(q, pt)
    c.drawPath(out, skia.Paint(AntiAlias=True, Shader=TEX, BlendMode=skia.BlendMode.kMultiply, Alphaf=.45))
def cup(c, x, y, k=1., r=0.):
    with at(c, x, y, k, r):
        pap(c, P([(-108, 0), (-150, -372), (150, -372), (108, 0)]), CREAM, 16)
        pap(c, P([(-141, -292), (141, -292), (122, -104), (-122, -104)]), TERRA, 5)
        pap(c, P([(0, -160), (-58, -196, -44, -250, 0, -222), (44, -250, 58, -196, 0, -160)]), CREAM, 3)
        pap(c, E(0, -372, 160, 34), shade(CREAM, .95), 5); pap(c, E(0, -369, 136, 24), COFFEE, 0)
def fries(c, x, y, k=1., droop=0., t=0.):
    rn = random.Random(3)
    with at(c, x, y, k):
        for i in range(11):
            bx = -92+i*18.4; L = 250+rn.uniform(-40, 50); lean = (i-5)*3.2+rn.uniform(-3, 3); d = 1 if i >= 5 else -1; pts = [(bx, -110)]; n = 12
            for j in range(n):
                a = math.radians(-90+lean+d*droop*(130+rn.uniform(-3, 3))*(j/n)**1.1*(1-.35*abs(math.sin(i*2.1)))); pts.append((pts[-1][0]+math.cos(a)*L/n, pts[-1][1]+math.sin(a)*L/n))
            nrm = [(-(pts[min(j+1, n)][1]-pts[max(j-1, 0)][1]), pts[min(j+1, n)][0]-pts[max(j-1, 0)][0]) for j in range(n+1)]; w = 13
            l = [(p[0]+q[0]/math.hypot(*q)*w, p[1]+q[1]/math.hypot(*q)*w) for p, q in zip(pts, nrm)]; r_ = [(p[0]-q[0]/math.hypot(*q)*w, p[1]-q[1]/math.hypot(*q)*w) for p, q in zip(pts, nrm)]
            pap(c, P(l+r_[::-1]), shade(FRY, .93+.12*(i % 3)/2), 7, seed=60+i, rough=.8)
        pap(c, P([(-128, -190), (0, -142, 128, -190), (100, 0), (-100, 0)]), RED, 13); pap(c, P([(-60, -152), (-52, 0), (-22, 0), (-24, -148)]), CREAM, 0); pap(c, P([(60, -152), (52, 0), (22, 0), (24, -148)]), CREAM, 0)
def burger(c, x, y, k=1., stiff=0.):
    with at(c, x, y, k):
        pap(c, P([(-206, -66), (206, -66), (212, -10, 160, 0), (-160, 0), (-212, -10, -206, -66)]), BUN, 14)
        pap(c, R(-222, -122, 444, 66, 30), PATTY, 9)
        dr = lerp(1, .35, stiff); ch = [(-216, -134), (216, -134), (196, -112), (150, -112), (112, -112+72*dr), (70, -112), (0, -112), (-46, -112+100*dr), (-96, -112), (-196, -112)]
        cc = tuple(lerp(CHEESE[i], (226, 178, 84)[i], stiff) for i in range(3)); pap(c, P(ch), cc, 7)
        if stiff > .15:
            for a, b, s in ((-150, -30, 1), (20, 120, -1)):
                q = stiff; ink(c, P([(a, -132), (lerp(a, b, .4*q), -120), (lerp(a, b, .6*q), -128), (lerp(a, b, q), -116)], False), (120, 80, 30), 4)
        pap(c, P([(-220, -150)]+[z for i in range(8) for z in ((-220+i*55+27, -122 if i % 2 else -134, -220+(i+1)*55, -150),)]+[(220, -176), (-220, -176)]), LEAF, 7)
        pap(c, R(-190, -194, 380, 30, 13), TOMATO, 5)
        pap(c, P([(-212, -188), (-216, -372, -90, -392, 0, -392), (90, -392, 216, -372, 212, -188), (0, -174, -212, -188)]), BUN2, 13)
        for sx, sy, a in ((-110, -300, 20), (-50, -346, -14), (24, -352, 12), (96, -318, 34), (-20, -294, -30), (58, -276, 8), (142, -262, 28), (-150, -250, -20)):
            c.save(); c.translate(sx, sy); c.rotate(a); pap(c, E(0, 0, 14, 7.5), CREAM, 2, rough=0); c.restore()
def plate(c, x, y, k=1., droop=0., stiff=0.):
    with at(c, x, y, k, jit=0):
        pap(c, E(0, 6, 420, 66), CREAM, 18); pap(c, E(0, 0, 340, 44), shade(CREAM, .93), 0)
        fries(c, -210, -2, 1, droop); burger(c, 120, 2, .98, stiff)
def face(c, x, y, k, mood, blink=0., look=0., shirt=SHIRT, hair=HAIR, skin=SKIN, style=0, body=True, tilt=0.):
    """mood -1..1, head centre at (x,y)."""
    sk2 = shade(skin, .89)
    with at(c, x, y, k, 0, .8):
        if body:
            pap(c, P([(-96, 206), (-250, 250, -372, 290, -416, 420), (-452, 600, -460, 900, -460, 1500), (460, 1500), (460, 900, 452, 600, 416, 420), (372, 290, 250, 250, 96, 206)]), shirt, 20)
            pap(c, P([(-108, 214), (0, 350, 108, 214), (76, 190), (-76, 190)]), shade(shirt, .8), 4)
        pap(c, P([(-72, 100), (-76, 236), (0, 306, 76, 236), (72, 100)]), sk2, 4)
        c.save(); c.rotate(tilt)
        if style == 1: pap(c, P([(-180, -60), (-226, 150, -196, 290), (196, 290), (226, 150, 180, -60)]), hair, 8)
        for s in (-1, 1): pap(c, E(s*154, 14, 27, 42), sk2, 5)
        pap(c, P([(-154, -80), (-160, -210, -70, -232, 0, -232), (70, -232, 160, -210, 154, -80), (158, 70, 130, 130, 80, 176), (40, 206, -40, 206, -80, 176), (-130, 130, -158, 70, -154, -80)]), skin, 12)
        for s in (-1, 1):
            c.drawPath(E(s*92, 72, 34, 24), skia.Paint(AntiAlias=True, Color=col(chill((232, 116, 84)), .55*clamp(.55+.6*mood)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 5)))
            ey = -8
            if blink > .5: ink(c, P([(s*64-26, ey), (s*64, ey+(14 if mood >= 0 else -4), s*64+26, ey)], False), HAIR, 8)
            else: pap(c, E(s*64, ey, 27, 21), CREAM, 2, rough=0); pap(c, E(s*64+look*9, ey+1, 13, 14), HAIR, 0, rough=0)
            i, o = -62-6*mood+20*max(0, -mood), -66+8*min(0, mood)
            pap(c, P([(s*28, i), (s*68, i-22, s*108, o), (s*106, o+13), (s*68, i-5, s*30, i+15)]), hair if style < 2 else HAIR, 2)
        pap(c, P([(-4, -4), (-26, 60, -18, 66), (0, 76, 20, 64), (8, 30, 6, -4)]), sk2, 3)
        if mood > .35: pap(c, P([(-54, 108), (0, 126, 54, 108), (36, 168, 0, 168), (-36, 168, -54, 108)]), hx('7A2A1E'), 0); pap(c, P([(-46, 112), (0, 128, 46, 112), (0, 142, -46, 112)]), CREAM, 0)
        else: ink(c, P([(-44, 130-12*mood), (0, 130+26*mood, 44, 130-12*mood)], False), hx('7A2A1E'), 9)
        if style == 1: pap(c, P([(-172, 30), (-196, -160, -130, -268, 0, -268), (130, -268, 196, -160, 172, 30), (160, -80, 90, -150, 10, -166), (-70, -150, -150, -90, -172, 30)]), hair, 8)
        else: pap(c, P([(-164, 0), (-196, -120, -180, -200, -120, -232), (-80, -286, 60, -308, 122, -262), (196, -236, 192, -110, 164, 0), (150, -60, 146, -90, 130, -124), (60, -168, -20, -140, -80, -164), (-130, -140, -148, -80, -164, 0)]), hair, 8)
        c.restore()
def hand(c, x, y, k, skin=SKIN):
    """Fingers over the front of a cup, wrist to the right."""
    with at(c, x, y, k, jit=.6):
        for i in range(4): pap(c, R(-62+4*i, -118+i*55, 190-6*i, 50, 25), shade(skin, 1-.03*(i % 2)), 6, seed=90+i, rough=.7)
def wood(c, y):
    pap(c, R(-60, y, W+120, H), WOOD, 20)
    for i, yy in enumerate((70, 190, 340)): ink(c, P([(-20, y+yy), (300+i*90, y+yy+14, 620, y+yy), (900, y+yy-12, 1110, y+yy+4)], False), WOOD2, 5, .6)
def wall(c, t, sun=(540, 930, 430)):
    pap(c, R(-80, -80, W+160, H+160), APR, 0, rough=0)
    pap(c, E(*sun[:2], sun[2]+95, sun[2]+95), tuple(lerp(APR[i], SUN[i], .5) for i in range(3)), 9); pap(c, E(*sun[:2], sun[2], sun[2]), SUN, 9)
