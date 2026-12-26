import sys, subprocess, multiprocessing as mp
from paper import *; from ptl import *
from PIL import Image, ImageDraw, ImageFont
FPS = 12; FP = '/home/user/Ringtone/reels-studio/fonts/'; B = '/mnt/project-files/brand/'
sk = lambda im: skia.Image.fromarray(np.asarray(im.convert('RGBA')), skia.kRGBA_8888_ColorType, skia.kUnpremul_AlphaType)
LOGO = sk(Image.open(B+'vertical_light.png').resize((356, 560), Image.LANCZOS)); ICON = sk(Image.open(B+'icon.png').convert('RGBA').resize((96, 96), Image.LANCZOS))
_c = {}
def word(s, size, color, w=500):
    k = (s, size, color, w)
    if k not in _c:
        f = ImageFont.truetype(FP+f'Tajawal-{w}.ttf', size); L = f.getlength(s, direction='rtl', language='ar'); im = Image.new('RGBA', (int(L)+40, int(size*1.9)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((20, size*1.25), s, font=f, fill=color, anchor='ls', direction='rtl', language='ar'); _c[k] = (sk(im), L, size*1.25)
    return _c[k]
def text(c, s, x, y, size, color=INK, w=500, a=1., center=True):
    im, L, by = word(s, size, color, w); c.drawImage(im, x-(L/2 if center else 0)-20, y-by, skia.SamplingOptions(), skia.Paint(Alphaf=clamp(a))); return L
def caption(c, t, y=310, size=62):
    for rows, a, b in CAPS:
        if not a <= t < b: continue
        for r, row in enumerate(rows):
            gap = size*.36; ws = [word(w, size, INK, 800 if k else 500)[1] for w, _, k in row]; x = W/2+(sum(ws)+gap*(len(row)-1))/2; yy = y-(42 if len(rows) == 3 else 0)+r*size*1.5
            for (w, on, k), L in zip(row, ws):
                x -= L; q = back(prog(t, on, on+.25)) if t > on else 0
                if t > on:
                    if k: c.save(); c.translate(x+L, yy); c.scale(max(.05, q), 1); pap(c, P([(12, -size*.84), (-L-15, -size*.80), (-L-10, size*.36), (16, size*.31)]), LIME, 5, seed=5, raw=True); c.restore()
                    text(c, w, x, yy+(1-min(1, q))*14, size, INK, 800 if k else 500, min(1, prog(t, on, on+.17)*1.2), False)
                x -= gap
def steam3(c, x, y, t, up, wilt, k=1., n=3, gap=80, w=62):
    for i in range(n):
        o = i-(n-1)/2; ribbon(c, x+o*gap*k, y, (430+70*math.cos(i*2.3))*k, t, clamp(up*1.25-.12*i), 1 if o > 0 or (o == 0 and n % 2) else -1, w*k, i*1.7, clamp(wilt*1.35-.17*i))
def people(c, x, y, k, step, shirt, hair, style, skin=SKIN):
    with at(c, x, y-abs(math.sin(step))*16*k, k, math.sin(step)*3.2):
        for s in (-1, 1): sw = math.sin(step)*s*26; pap(c, P([(s*46-34, -300), (s*46+34, -300), (s*40+26+sw, -14), (s*40-26+sw, -14)]), hx('3E4C5C'), 8); pap(c, R(s*40-32+sw, -24, 72, 26, 12), HAIR, 4)
        pap(c, P([(-104, -560), (0, -600, 104, -560), (118, -280), (-118, -280)]), shirt, 12); 
        sw = math.sin(step)*34; pap(c, P([(70, -548), (112, -548), (104+sw, -330), (66+sw, -330)]), shade(shirt, .85), 7); pap(c, E(86+sw, -322, 23, 23), skin, 4)
        face(c, 0, -700, .60, .9, style=style, hair=hair, skin=skin, body=False, look=1)
def scene(c, t, n):
    u = t-CUT[n]
    if n == 0:                                               # the steam IS the taste; when it falls, everything greys
        cold = ease(prog(t, ST[1]+.3, ST[1]+2.0)); St.cold = cold; wilt = ease(prog(t, ST[1]+.15, ST[1]+2.1)); up = lerp(.35, 1, back(prog(t, 0, .8), 1.1)); z = 1+.012*u
        c.save(); c.translate(540, 1100); c.scale(z, z); c.translate(-540, -1100)
        wall(c, t, (540, 960, 420)); wood(c, 1400)
        steam3(c, 265, 1085, t, up, wilt, .92); steam3(c, 740, 1072, t+1, up, wilt, 1.0)
        plate(c, 690, 1470, .80, .30*cold, cold); cup(c, 262, 1545, 1.12); c.restore()
    elif n == 1:
        j = 2 if t >= SUB[2] else 1 if t >= SUB[1] else 0
        def pic(j):
            v = t-SUB[j]; k = ease(prog(v, .45, 1.35))
            St.cold = .30+.6*k; tone = (hx('E9B98C'), hx('F3C36B'), hx('E8A27A'))[j]
            pap(c, R(-40, -80, W+120, H+160), tone, 26, rough=0); pap(c, E(540, 1060, 470, 470), tuple(lerp(tone[i], 255, .42) for i in range(3)), 9)
            if j == 0:                                       # latte heart breaks
                pap(c, E(540, 1060, 400, 400), CREAM, 26); pap(c, R(890, 1010, 170, 100, 44), CREAM, 14); pap(c, E(540, 1060, 340, 340), shade(COFFEE, 1.25), 0); pap(c, E(540, 1060, 318, 318), tuple(lerp((150, 86, 46)[i], (66, 44, 36)[i], k) for i in range(3)), 0)
                for s in (-1, 1):
                    c.save(); c.translate(540+s*36*k, 1240+40*k); c.rotate(s*13*k); half = [(0, 0), (s*230, -140, s*215, -330, s*90, -330), (s*30, -330, 0, -285, 0, -262), (s*(-26), -215), (s*24, -165), (s*(-22), -110), (s*16, -55)]
                    zig = [(0, -262), (-26, -215), (24, -165), (-22, -110), (16, -55), (0, 0)]
                    pap(c, P([(0, -262), (0, -285, s*30, -330, s*90, -330), (s*215, -330, s*230, -140, 0, 0)]+zig[::-1][1:-1]), shade(CREAM, 1-.12*k), 5*k+1, seed=11, rough=.8); c.restore()
            elif j == 1: wood(c, 1430); fries(c, 540, 1470, 2.0, .85*k, t)
            else: wood(c, 1430); pap(c, E(540, 1452, 470, 62), CREAM, 16); burger(c, 540, 1440, 1.72, k)
        if j and t-SUB[j] < .3: pic(j-1); c.save(); c.translate((1-ease((t-SUB[j]+.08)/.34))*1150, 0); pic(j); c.restore()
        else: pic(j)
    elif n == 2:                                             # what left the kitchen / what arrived
        St.cold = 0; q = ease(prog(t, ST[3]+1.9, ST[3]+2.75)); ed = lambda y: P([(-60, y)]+[(i*54-20, y+(13 if i % 2 else -11)) for i in range(22)]+[(1160, 2100), (-60, 2100)])
        pap(c, R(-80, -80, W+160, H+160), APR, 0, rough=0); pap(c, R(120, 520, 840, 480, 40), SUN, 9); pap(c, R(80, 930, 920, 60, 10), WOOD, 14)
        for x in (300, 540, 780): pap(c, P([(x-4, 516), (x+4, 516), (x+4, 566), (x+56, 614), (x-56, 614), (x-4, 566)]), TERRA, 9)
        St.cold = .92; pap(c, ed(1040), APR, 22, rough=1); pap(c, E(540, 1330, 330, 330), SUN, 6)
        m = lerp(.12, -.55, ease(prog(t, ST[3]+2.7, ST[3]+3.1))); St.cold = .42; face(c, 540, 1270, .72, m, look=0, blink=1 if 13.0 < t < 13.15 else 0)
        St.cold = .92; pap(c, R(-60, 1700, W+120, 400), WOOD, 18)
        St.cold = .92*ease(prog(q, .3, .8)); py = lerp(935, 1745, q); a = 1-ease(prog(q, 0, .55))
        if a > .05: steam3(c, 330, py-215, t, a, 1-a, .60, w=70); steam3(c, 610, py-225, t+1, a, 1-a, .60, w=70)
        plate(c, 540, py, lerp(.60, .72, q)+.05*math.sin(q*math.pi), .75*ease(prog(q, .3, 1)), ease(prog(q, .3, 1)))
        a1 = eo(prog(t, ST[3]+1.05, ST[3]+1.3)); a2 = eo(prog(t, ST[3]+2.75, ST[3]+3.0)); St.cold = 0
        for a, x, y, s, k, r in ((a1, 850, 640, 'طلع هيك', CREAM, 5), (a2, 860, 1190, 'وصل هيك', CREAM, -5)):
            if a > 0:
                with at(c, x, y, back(a), r): pap(c, R(-128, -48, 256, 96, 16), k, 10); text(c, s, 0, 16, 50, INK, 500)
    elif n == 3:                                             # the ring brings the warmth back
        q = ease(prog(t, DING, DING+.95)); r = 1500*q
        def bg(cold): St.cold = cold; wall(c, t, (540, 1080, 420)); wood(c, 1520); 
        bg(.9)
        if q > 0: c.save(); c.clipPath(E(540, 1010, r, r), True); bg(0); c.restore(); St.cold = 0; ink(c, E(540, 1010, r, r), LIME, 26, 1-q, True)
        sg = ease(prog(t, DING+.25, DING+1.1)); St.cold = .9*(1-ease(prog(t, DING+.1, DING+.6)))
        steam3(c, 200, 1230, t, sg, 0, .74); cup(c, 200, 1600, .86); 
        St.cold = 0; sh = math.sin(t*41)*9*(DING < t < DING+.8); rise = lerp(1300, 0, back(prog(u, 0, .55), 1.0))
        for i in range(3):
            v = prog(t, DING+.1*i, DING+.5+.1*i)*(1-prog(t, DING+1.5+.1*i, DING+1.9+.1*i))
            if v > 0:
                for s in (-1, 1): d = 300+i*62; ink(c, P([(610+s*d*.93, 1010-120*v-i*22), (610+s*(d+50), 1010, 610+s*d*.93, 1010+120*v+i*22)], False), LIME, 24, 1, True)
        with at(c, 610+sh, 1060+rise, 1, 4+sh*.25):
            pap(c, P([(-70, 330), (-150, 600, -130, 1200), (260, 1200), (270, 560, 210, 330)]), SKIN, 12)
            pap(c, R(-215, -430, 430, 850, 58), hx('20292B'), 24); pap(c, R(-192, -406, 384, 802, 40), TEAL, 0, raw=True)
            for i in range(4): pap(c, R(-250, 110+i*78, 88, 58, 28), SKIN, 7, seed=70+i)
            pap(c, P([(262, 420), (300, 200, 236, 20), (196, -20, 160, 20), (190, 200, 150, 400)]), SKIN, 9)
            v = back(prog(t, DING, DING+.35), 1.8) if t > DING else 0
            if v > 0:
                c.save(); c.translate(0, -210); c.scale(v, v); pap(c, R(-330, -88, 660, 176, 34), CREAM, 18, raw=True); c.drawImage(ICON, 206, -48, skia.SamplingOptions(skia.FilterMode.kLinear))
                L = word('رنّة', 38, (42, 107, 107))[1]; text(c, 'رنّة', 182-L, -18, 38, (42, 107, 107), 500, 1, False); L = word('طلبك جاهز وسخن', 50, INK)[1]; text(c, 'طلبك جاهز وسخن', 182-L, 44, 50, INK, 500, 1, False); c.restore()
    elif n == 4:
        St.cold = 0; wall(c, t, (540, 900, 440)); sip = ease(prog(u, .15, .55))*(1-ease(prog(u, 1.25, 1.65)))
        face(c, 540, 850, .98, lerp(.9, .2, sip), blink=1 if sip > .5 or u > 1.9 else 0, tilt=-3*sip+2*math.sin(t*2)); wood(c, 1590)
        cx, cy = lerp(800, 555, sip), lerp(1590, 1270, sip); steam3(c, 270, 1255, t, 1, 0, .72); plate(c, 330, 1640, .70)
        if sip < .4: steam3(c, cx, cy-290, t+2, 1-sip*2.4, 0, .56, w=70)
        ax, ay = cx+88, cy-150; pap(c, P([(ax-30, ay-70), (1130, lerp(1500, 1420, sip)), (1130, lerp(1790, 1690, sip)), (ax-20, ay+90)]), SHIRT, 16)
        cup(c, cx, cy, .78, -5*sip); hand(c, cx+14, cy-140, .80)
    elif n == 5:                                             # the smell of it pulls them back in
        St.cold = 0; pap(c, R(-80, -80, W+160, H+160), hx('BFE0DB'), 0, rough=0); pap(c, E(230, 720, 130, 130), SUN, 8)
        for x, y, k in ((60, 800, 1), (880, 560, .8)): pap(c, P([(x-120*k, y), (x-130*k, y-60*k, x-60*k, y-60*k), (x-40*k, y-120*k, x+40*k, y-80*k), (x+130*k, y-80*k, x+120*k, y)]), CREAM, 9)
        pap(c, P([(-60, 1240), (200, 1130, 480, 1220), (800, 1140, 1140, 1230), (1140, 2000), (-60, 2000)]), hx('8DB96A'), 12); pap(c, R(-60, 1580, W+120, 500), hx('E8CFA4'), 14)
        L = 1; 
        steam3(c, 760, 770, t, 1, 0, 1.0, 3, 92, 66)
        pap(c, R(500, 860, 700, 730), CREAM, 24); pap(c, R(470, 760, 760, 120, 14), TERRA, 16); 
        with at(c, 760, 822, .20, 0, 0): cup(c, 0, 160, 1.0)
        pap(c, R(560, 1080, 220, 510, 12), TEAL, 0); pap(c, R(580, 1100, 180, 490, 8), hx('FFDF8E'), 0); pap(c, R(840, 1090, 260, 250, 10), hx('FFDF8E'), 0); ink(c, P([(970, 1090), (970, 1340)], False), CREAM, 10)
        for i in range(8): pap(c, P([(500+i*82, 880), (582+i*82, 880), (582+i*82, 980), (541+i*82, 1022, 500+i*82, 980)]), TERRA if i % 2 else CREAM, 9, seed=30+i)
        who = [(-.0, SHIRT, HAIR, 0, SKIN), (.75, hx('E0A030'), hx('5A3320'), 1, hx('F0BE96')), (1.45, hx('B5503C'), hx('1F1A1A'), 0, hx('C98A5E'))]
        for i, (d, s, h, st, skn) in reversed(list(enumerate(who))):
            v = prog(u, d-.55, d+1.55); x = lerp(-160, 672-i*0, v); en = ease(prog(v, .86, 1))
            if v < 1:
                c.save()
                if en > 0: c.clipRect(skia.Rect.MakeXYWH(-50, 1000, 830, 700))
                people(c, x, 1690-en*95, .86-.13*en, u*9+i*1.3, s, h, st, skn); c.restore()
    else:
        St.cold = 0; pap(c, R(-80, -80, W+160, H+160), TEAL, 0, rough=0, raw=True)
        for i, k in ((3, .82), (2, 1.0), (1, 1.2)): q = back(prog(u, .04*(3-i), .45+.04*(3-i)), 1.2); pap(c, E(540, 720, (300+i*95)*q, (300+i*95)*q), shade((8, 84, 82), k), 16, raw=True)
        q = back(prog(u, .15, .6)); 
        if q > 0: c.save(); c.translate(540, 700); c.scale(q, q); c.drawImage(LOGO, -178, -280, skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
        v = back(prog(t, ST[7]+.6, ST[7]+.95)) if t > ST[7]+.6 else 0
        if v > 0:
            with at(c, 540, 1240, v, -1.5): pap(c, R(-330, -62, 660, 124, 22), LIME, 16, raw=True); text(c, 'جرّبها ببلاش لمحلك', 0, 22, 66, INK, 500)
        text(c, 'شهر كامل، بدون التزام', 540, 1392, 46, (255, 255, 255), 500, prog(t, ST[7]+1.4, ST[7]+1.7))
def frame(f):
    t = f/FPS; St.f = f; St.n = 0; n = max(i for i in range(7) if t >= CUT[i]-1e-6); a = np.zeros((H, W, 4), np.uint8); s = skia.Surface(a); c = s.getCanvas(); c.clear(0xFF000000)
    v = prog(t, CUT[n], CUT[n]+.34)
    if n and v < 1:                                          # next sheet slides over the last one
        scene(c, CUT[n]-.001, n-1); St.n = 0; e = ease(clamp(v+.12)); c.save(); y = (1-e)*(H+60)
        c.drawRect(skia.Rect.MakeXYWH(-40, y-26, W+80, H), skia.Paint(Color=skia.Color(30, 15, 5, 110), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22)))
        c.translate(0, y); c.clipRect(skia.Rect.MakeWH(W, H)); scene(c, t, n); c.restore()
    else: scene(c, t, n)
    St.cold = 0; caption(c, t); s.flushAndSubmit()
    return cvt(a)
def cvt(a):
    return (a[..., [2, 1, 0]] if skia.kN32_ColorType == skia.kBGRA_8888_ColorType else a[..., :3]).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[3:]]
        with mp.Pool(4) as p: ims = [Image.frombytes('RGB', (W, H), b).resize((405, 720), Image.LANCZOS) for b in p.map(frame, [int(t*FPS) for t in ts])]
        o = Image.new('RGB', (405*len(ims), 720)); [o.paste(i, (405*k, 0)) for k, i in enumerate(ims)]; o.save(sys.argv[2], quality=88)
    else:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/w/p/audio.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '6M', '-bufsize', '10M', '-vf', 'fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-t', str(END), '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with mp.Pool(4) as pool:
            for b in pool.imap(frame, range(int(END*FPS)+1), 2): p.stdin.write(b)
        p.stdin.close(); sys.exit(p.wait())
