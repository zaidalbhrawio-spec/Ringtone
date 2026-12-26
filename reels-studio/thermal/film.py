import sys, subprocess, multiprocessing as mp
import numpy as np, skia, cv2
from PIL import Image, ImageDraw
from scenes import *; from look import *; from tl import *
FPS = 30; B = '/mnt/project-files/brand/'
LOGO = Image.open(B+'vertical_light.png').convert('RGBA').resize((366, 576), Image.LANCZOS)
ICON = Image.open(B+'icon.png').convert('RGBA').resize((104, 104), Image.LANCZOS)
def cam(c, z, x=W/2, y=1050): c.translate(x, y); c.scale(z, z); c.translate(-x, -y)
def card():
    im = Image.new('RGBA', (760, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 759, 189), 46, fill=(255, 255, 255, 250)); im.paste(ICON, (614, 43), ICON)
    a = word('رنّة', 38, (42, 107, 107), 500, False); put(im, a, 585-a[1], 78); a = word('طلبك جاهز، تفضّل استلمه', 46, TEAL, 500, False); put(im, a, 585-a[1], 138); return im
CARD = card()
def star(d, x, y, r, fill):
    d.polygon([(x+(r if i % 2 == 0 else r*.44)*math.sin(i*math.pi/5), y-(r if i % 2 == 0 else r*.44)*math.cos(i*math.pi/5)) for i in range(10)], fill=fill)
def heat(t):
    a = np.zeros((H//2, W//2, 4), np.uint8); sf = skia.Surface(a); c = sf.getCanvas(); c.clear(g(.05)); c.scale(S, S); c.translate(W/2, H/2); c.scale(1.012, 1.012); c.translate(-W/2, -H/2); hudl = []
    n = max(i for i in range(7) if t >= CUT[i]); u = t-CUT[n]; dr = math.sin(t*.9)*5
    c.translate(dr, math.cos(t*.7)*4)
    if n == 0:                                               # one cup, cooling in place, then collected
        cam(c, 1.0+.022*u); T = 1-ease(prog(t, 3.75, 5.3)); h = ease(prog(t, 5.0, 5.75)); up = ease(prog(t, 6.15, 7.0))
        hx = lerp(760, 0, h); y = 1430-70*up; x = 540+60*up
        room(c, 1350); steam(c, x, y-500, t, T, 460, 1.15)
        if h > 0: arm(c, x+190+hx, y-240, x+760+hx, y+90, 1.25, .8)
        cup(c, x, y, 1.25, T, shadow=up < .02)
        if h > 0: glow(c, x+180+hx, y-245, 80, 120, .76, 1, 14); fingers(c, x+hx, y-245, 1.2, .85)
        hudl.append((540, 935, 250, 960, round(lerp(31, 68, T)), 'سخنة' if T > .6 else 'باردة' if T < .25 else '', prog(t, .15, .5)*(1-prog(t, 6.1, 6.4))))
    elif n == 1:
        cam(c, 1.0+.022*u); T = 1-ease(prog(t, ST[2]+2.75, ST[2]+3.75)); room(c, 1350, 5); plate(c, 540, 1420, 1.03, T, t)
        hudl.append((735, 1165, 875, 725, round(lerp(24, 72, T)), 'سخن' if T > .6 else 'بارد' if T < .25 else '', prog(u, .1, .4)))
    elif n == 2:
        cam(c, 1.0+.02*u, y=850); up = ease(prog(u, .1, .8))*(1-ease(prog(u, 1.55, 2.2))); k = prog(u, .95, 3.0); bad = ease(prog(u, 1.6, 2.3))
        room(c, 0, 9); drink(c, 540, 830, 1.02, t, up, 0, (k, .17), brow=.62*bad, mouth=-.62*bad, eye=1-.85*prog(u, .7, .9)*(1-prog(u, 1.6, 1.85)), look=-1.2*bad*prog(u, 2.3, 2.6), tilt=-4*bad)
    elif n == 3:
        on = ease(prog(t, DING-.05, DING+.2)); sh = math.sin(t*70)*7*(1-prog(t, DING+.1, DING+.75))*(t > DING)
        cam(c, 1.0+.02*u); room(c, 1350, 2); T = ease(prog(u, .2, .9))
        c.save(); c.translate(190, 1370); cup(c, 0, 0, .56, 1); steam(c, 0, -250, t, T, 260, .6); c.restore()
        r = ease(prog(u, 0, .7)); phone(c, 600+sh, lerp(1500, 1080, r), 1.0, t, on)
    elif n == 4:
        sp = ease(prog(t, 22.0, 22.5))                       # split screen, then the hot half takes over
        ex = lerp(540, 0, sp); up = ease(prog(t, 20.45, 21.0))*(1-ease(prog(t, 21.45, 22.0)))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-20, -20, ex+20, H+40)); bad = ease(prog(t, 21.45, 22))
        room(c, 0, 3); drink(c, ex-270, 1000, .60, t, up, 0, (prog(t, 21.0, 22.2), .17), brow=.62*bad, mouth=-.62*bad, eye=1-.85*up, shirt=.46); c.restore()
        c.save(); c.clipRect(skia.Rect.MakeXYWH(ex, -20, W+20-ex, H+40)); z = lerp(.60, 1.0, sp); up2 = up+(1-up)*ease(prog(t, 22.35, 22.8))*(1-ease(prog(t, 23.1, 23.6)))
        room(c, 0, 9); drink(c, lerp(810, 540, sp), lerp(1000, 800, sp), z, t, up2, 1, (prog(t, 21.0, 22.9), .99), mouth=1*ease(prog(t, 21.5, 22)), eye=1-.85*up2); 
        r = ease(prog(t, 22.55, 23.15))
        if r > 0: c.drawRect(skia.Rect.MakeXYWH(-40, lerp(2000, 1640, r), W+80, 500), paint(.13, .96, 10)); plate(c, 420, lerp(2080, 1660, r), .74, 1, t)
        c.restore()
    elif n == 5:                                             # warm footprints lead back to the counter
        c.drawRect(skia.Rect.MakeWH(W, H), paint(.06)); room(c, 1010, 12)
        for i in range(-9, 10): c.drawPath(poly([(540+i*70, 1010), (540+i*330, 2000)], False), paint(.20, .6, 4, 4))
        for q in (1060, 1140, 1270, 1480, 1800): c.drawRect(skia.Rect.MakeXYWH(-40, q, W+80, 4), paint(.20, .6, 4))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-40, 0, W+80, 1002)); person(c, 770, 800, .54, t, mouth=1, shirt=.40, long_hair=True); c.restore()
        c.drawRect(skia.Rect.MakeXYWH(-40, 1000, W+80, 150), paint(shader=lin(0, 1000, 0, 1150, [(0, .24), (.08, .17), (1, .09)])))
        steam(c, 330, 815, t, 1, 230, .55); cup(c, 330, 1015, .5, 1)
        z = lambda q: 1.02*(.46/1.02)**q                     # scale along the walk
        pos = lambda q: (lerp(600, 545, q), lerp(1830, 1260, (1-z(q)/1.02)/(1-.46/1.02)))
        def trail(t0, t1, dx, steps, v):
            q1 = prog(t, t0, t1)
            for k in range(steps):
                q = k/steps
                if q > q1-.02: break
                x, y = pos(q); s = z(q); sd = 1 if k % 2 else -1; age = (q1-q)
                for oy, rx, ry in ((0, 30, 34), (44, 22, 22)): glow(c, x+dx*s+sd*48*s, y+oy*s*.62, rx*s, ry*s*.55, v-.12*age, .95, 5*s)
            return q1
        trail(CUT[5]-3, CUT[5]-.1, -330, 9, .34)
        q = trail(CUT[5]-.35, CUT[6]-.3, 0, 10, .74)
        x, y = pos(q); walker(c, x, y, z(q), q*10*math.pi, .62)
    return a[..., 0].copy(), hudl, n
BG = None
def frame(f):
    t = f/FPS; T_E = CUT[6]; im = None
    if t < T_E+.45:
        gr, hudl, n = heat(min(t, T_E-.01))
        fl = max([1-prog(t, c, c+.22) for c in CUT[1:6] if t >= c] or [0])   # sensor re-calibration flash at each cut
        if fl > 0: gr = np.clip(gr.astype(np.int16)+int(60*fl*fl), 0, 255).astype(np.uint8)
        im = Image.fromarray(colour(gr, f)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle((0, 0, W, 0), fill=0); hud(im)
        for h in hudl: reticle(im, *h)
        if n == 2:
            a = eo(prog(t, ST[3]+2.95, ST[3]+3.25))
            if a > 0:
                y = 1330+(1-a)*40; d.rounded_rectangle((210, y, 870, y+190), 44, fill=(255, 255, 255, int(245*a)))
                for i in range(5): star(d, 372+i*84, y+66, 33, (26, 26, 26, int(255*a)) if i == 4 else (205, 210, 208, int(255*a)))
                w = word('أكلهم مش زاكي', 46, (26, 26, 26), 500, False); put(im, w, 540-w[1]/2, y+154, a)
        if n == 3:
            for i in range(3):
                q = prog(t, DING+i*.28, DING+1.3+i*.28)
                if 0 < q < 1: r = 200+430*eo(q); d.rounded_rectangle((600-r*.8, 1040-r, 600+r*.8, 1040+r), 90, outline=LIME+(int(210*(1-q)),), width=7)
            a = eo(prog(t, DING, DING+.28))
            if a > 0:
                s = lerp(.86, 1, a); k = CARD.resize((int(760*s), int(190*s)), Image.LANCZOS)
                if a < 1: k.putalpha(k.getchannel('A').point(lambda v: int(v*a)))
                im.paste(k, (int(585-k.width/2), int(840-k.height/2-(1-a)*50)), k)
        if n == 4:
            a = 1-prog(t, 22.0, 22.25)
            if a > 0:
                d.rectangle((538, 520, 542, H), fill=(255, 255, 255, int(200*a)))
                for x, w1, dg in ((270, 'بدون رنّة', '31°'), (810, 'مع رنّة', '68°')):
                    w = word(w1, 46, LIME if x > 540 else (255, 255, 255)); put(im, w, x-w[1]/2, 640, a); w = word(dg, 92, (255, 255, 255)); put(im, w, x-w[1]/2+8, 750, a)
        for rows, a, b in CAPS:
            if a <= t < b: caption(im, t, rows, b)
    if t >= T_E:                                             # end card
        e = Image.new('RGB', (W, H), TEAL); d = ImageDraw.Draw(e, 'RGBA'); u = t-T_E
        for i in range(3):
            r = 330+i*95+10*math.sin(t*2-i); d.ellipse((540-r, 700-r, 540+r, 700+r), outline=LIME+(int((95-28*i)*eo(prog(u, .1+i*.12, .7+i*.12))),), width=3)
        a = eo(prog(u, .1, .6)); L = LOGO.copy(); L.putalpha(L.getchannel('A').point(lambda v: int(v*a))); e.paste(L, (540-183, int(412+(1-a)*30)), L)
        for txt, sz, col, y, o in (('جرّبها ببلاش لمحلك', 66, LIME, 1200, ST[7]+.65-T_E), ('شهر كامل، بدون التزام', 46, (255, 255, 255), 1286, ST[7]+1.5-T_E)):
            q = eo(prog(u, o, o+.3)); w = word(txt, sz, col, 500, False); put(e, w, 540-w[1]/2, y+(1-q)*16, q)
        im = e if im is None else Image.blend(im, e, ease(prog(u, 0, .4)))
    return np.asarray(im).tobytes()
if __name__ == '__main__':
    if sys.argv[1] == 'still':
        ts = [float(x) for x in sys.argv[3:]]; ims = [Image.frombytes('RGB', (W, H), frame(int(t*FPS))).resize((405, 720), Image.LANCZOS) for t in ts]
        o = Image.new('RGB', (405*len(ims), 720)); [o.paste(i, (405*k, 0)) for k, i in enumerate(ims)]; o.save(sys.argv[2], quality=88)
    else:
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', '/tmp/w/audio.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-maxrate', '5M', '-bufsize', '8M', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', sys.argv[2]], stdin=subprocess.PIPE)
        with mp.Pool(4) as pool:
            for b in pool.imap(frame, range(int(END*FPS)), 4): p.stdin.write(b)
        p.stdin.close(); sys.exit(p.wait())
