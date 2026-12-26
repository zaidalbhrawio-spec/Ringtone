"""Thermal-camera scenes: every shape is painted with a temperature (0 cold .. 1 hot), colour comes later from the palette."""
import math, random
import numpy as np, skia
W, H, S = 1080, 1920, 0.5

def clamp(x, a=0., b=1.): return max(a, min(b, x))
def prog(t, a, b): return clamp((t-a)/(b-a))
def ease(x): x = clamp(x); return x*x*x*(x*(6*x-15)+10)
def eo(x): x = clamp(x); return 1-(1-x)**3
def lerp(a, b, x): return a+(b-a)*x
def g(v, a=1.0):
    k = int(255*clamp(v)); return skia.Color(k, k, k, int(255*clamp(a)))
def paint(v=0, a=1.0, blur=0, stroke=0, shader=None):
    p = skia.Paint(AntiAlias=True, Color=g(v, a))
    if shader: p.setShader(shader); p.setAlphaf(clamp(a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def lin(x0, y0, x1, y1, stops):
    return skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], [g(v) for _, v in stops], [p for p, _ in stops])
def rad(x, y, r, stops):
    return skia.GradientShader.MakeRadial((x, y), r, [g(v) for _, v in stops], [p for p, _ in stops])
def oval(x, y, rx, ry): return skia.Rect.MakeXYWH(x-rx, y-ry, 2*rx, 2*ry)
def path(d):
    return skia.Path() if not d else skia.ParsePath.FromSVGString(d) if hasattr(skia.ParsePath, 'FromSVGString') else skia.Path()
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 2: p.lineTo(*q)
        elif len(q) == 4: p.quadTo(*q)
        else: p.cubicTo(*q)
    if close: p.close()
    return p
def glow(c, x, y, rx, ry, v, a, blur): c.drawOval(oval(x, y, rx, ry), paint(v, a, blur))

# ---------------------------------------------------------------- props
def room(c, counter=1330, seed=1, lamps=True):
    c.drawRect(skia.Rect.MakeWH(W, H), paint(shader=lin(0, 0, 0, counter, [(0, .035), (1, .085)])))
    rnd = random.Random(seed)
    for y in (620, 830):                                     # shelves with cups, out of focus
        c.drawRect(skia.Rect.MakeXYWH(-40, y, W+80, 14), paint(.14, 1, 8))
        x = 20
        while x < W:
            w = rnd.randint(34, 70); h = rnd.randint(50, 110)
            c.drawRect(skia.Rect.MakeXYWH(x, y-h, w, h), paint(rnd.uniform(.09, .17), 1, 9)); x += w+rnd.randint(16, 60)
    c.drawRect(skia.Rect.MakeXYWH(690, 960, 430, 380), paint(.17, 1, 18))   # espresso machine
    for x in (770, 900, 1030): glow(c, x, 1070, 34, 26, .55, .8, 22)
    if lamps:
        for x in (190, 560, 930): glow(c, x, 70, 60, 40, .5, .75, 34)
    if counter: 
        c.drawRect(skia.Rect.MakeXYWH(-60, counter, W+120, H), paint(shader=lin(0, counter, 0, H, [(0, .17), (.12, .12), (1, .05)])))
        c.drawRect(skia.Rect.MakeXYWH(-60, counter, W+120, 5), paint(.24, 1, 3))

def steam(c, x, y, t, T, h=420, w=1.0):
    if T < .35: return
    k = (T-.35)/.65
    for i in range(3):
        p = skia.Path(); bx = x+(i-1)*62*w; n = 22
        for j in range(n+1):
            q = j/n; px = bx+math.sin(q*5.2-t*2.6+i*1.9)*(12+58*q)*w; py = y-q*h*(.8+.2*math.sin(i*2.1))
            p.moveTo(px, py) if j == 0 else p.lineTo(px, py)
        c.saveLayer(None, None)
        c.drawPath(p, paint(.60, .7*k, 24, 50*w)); c.drawPath(p, paint(.78, .5*k, 13, 20*w))
        c.drawRect(skia.Rect.MakeXYWH(bx-260, y-h-60, 520, h+90), skia.Paint(BlendMode=skia.BlendMode.kDstIn, Shader=skia.GradientShader.MakeLinear([(0, y-h), (0, y)], [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 255)])))
        c.restore()

def cup(c, x, base, s, T, lid=False, tilt=0, shadow=True):
    """Takeaway cup, base centre at (x, base). T: 0 cold .. 1 fresh."""
    core = lerp(.27, .93, T); edge = lerp(.19, .60, clamp(T*1.25-.25)); sl = lerp(.16, .70, clamp(T*1.1-.1)); top = lerp(.30, 1.0, T)
    if shadow:
        glow(c, x, base+8, 190*s, 26*s, lerp(.1, .55, T), .8, 24*s)
        glow(c, x, base+70*s, 130*s, 60*s, lerp(.12, .4, T), .55*T+.1, 30*s)
    c.save(); c.translate(x, base); c.rotate(tilt); c.scale(s, s)
    body = poly([(-105, 0), (-150, -400), (150, -400), (105, 0), (0, 26, -105, 0)])
    c.drawPath(body, paint(shader=lin(-150, 0, 150, 0, [(0, edge), (.3, core), (.62, core*.97), (1, edge*.92)])))
    c.save(); c.clipPath(body, True)
    c.drawRect(skia.Rect.MakeXYWH(-160, -60, 320, 100), paint(edge, .45, 24))
    slv = poly([(-160, -290), (0, -262, 160, -290), (160, -110), (0, -82, -160, -110)])
    c.drawPath(slv, paint(shader=lin(-150, 0, 150, 0, [(0, sl*.78), (.35, sl), (.65, sl*.96), (1, sl*.74)])))
    c.drawCircle(0, -186, 44, paint(sl*.72, .9, 2)); c.drawCircle(0, -186, 32, paint(sl*1.05, .9, 2))
    c.restore()
    if lid:
        lv = lerp(.22, .84, T)
        c.drawRoundRect(skia.Rect.MakeXYWH(-160, -424, 320, 34), 14, 14, paint(shader=lin(-160, 0, 160, 0, [(0, lv*.75), (.4, lv), (1, lv*.7)])))
        c.drawPath(poly([(-138, -422), (-122, -466), (122, -466), (138, -422)]), paint(shader=lin(-140, 0, 140, 0, [(0, lv*.8), (.45, lv*1.06), (1, lv*.75)])))
        c.drawOval(oval(-60, -464, 22, 7), paint(top, 1, 2))
    else:
        c.drawOval(oval(0, -400, 158, 34), paint(edge*1.02)); c.drawOval(oval(0, -398, 140, 26), paint(shader=rad(0, -398, 140, [(0, top), (.7, top*.98), (1, top*.86)])))
    c.restore()

def fingers(c, x, y, s, v, side=1, n=4):
    """Fingertips wrapped over the front of something; the hand comes from `side`."""
    for i in range(n):
        yy = y+(i-(n-1)/2)*62*s; L = (150+18*math.sin((i+.6)*1.1))*s; a = -.10+.06*i
        x0, x1 = x+side*118*s, x+side*(118*s-L); y1 = yy+a*L*.4
        p = skia.Path(); p.moveTo(x0+side*30*s, yy); p.lineTo(x1, y1)
        c.drawPath(p, paint(v-.26, .8, 5*s, 64*s))
        c.drawPath(p, paint(shader=lin(x0, 0, x1, 0, [(0, v), (.7, v-.04), (1, v-.16)]), stroke=52*s))
        q = skia.Path(); q.moveTo(x0, yy-6*s); q.lineTo(lerp(x0, x1, .7), lerp(yy, y1, .7)-6*s); c.drawPath(q, paint(v+.06, .55, 7*s, 14*s))

def arm(c, x, y, ex, ey, s, v, sleeve=.45):
    """Forearm from the wrist (x,y) to off-body elbow (ex,ey)."""
    a = math.atan2(ey-y, ex-x); L = math.hypot(ex-x, ey-y)
    c.save(); c.translate(x, y); c.rotate(math.degrees(a))
    c.drawPath(poly([(-30*s, -78*s), (60*s, -70*s, 150*s, -58*s), (L, -84*s), (L, 84*s), (150*s, 58*s), (60*s, 74*s, -30*s, 84*s)]),
               paint(shader=lin(0, -80*s, 0, 80*s, [(0, v-.2), (.35, v+.02), (.6, v), (1, v-.24)])))
    if sleeve and L > 230*s:
        c.drawPath(poly([(230*s, -92*s), (L, -120*s), (L, 120*s), (230*s, 92*s), (250*s, 0, 230*s, -92*s)]), paint(shader=lin(0, -100*s, 0, 100*s, [(0, sleeve-.13), (.4, sleeve+.03), (1, sleeve-.15)])))
        c.drawPath(poly([(230*s, -92*s), (250*s, 0, 230*s, 92*s)], False), paint(sleeve-.16, .9, 3, 8*s))
    c.restore()

def plate(c, x, y, s, T, t):
    v = lambda lo, hi, lag=0: lerp(lo*1.12, hi, clamp(T*(1+lag)-lag))
    c.save(); c.translate(x, y); c.scale(s, s)
    glow(c, 0, 40, 430, 60, v(.1, .42), .8, 30)
    c.drawOval(oval(0, 10, 420, 74), paint(shader=rad(0, 0, 420, [(0, v(.24, .66, .2)), (.6, v(.2, .5, .2)), (1, v(.17, .34, .2))])))
    c.drawOval(oval(0, 4, 330, 50), paint(v(.15, .5, .2), .7, 8))
    # fries
    rnd = random.Random(4)
    for i in range(13):
        fx = -330+i*15+rnd.uniform(-5, 5); top = -330-rnd.uniform(-30, 75); fv = v(.25, .86, .15)+rnd.uniform(-.06, .06); dx = (i-6)*9
        c.drawPath(poly([(fx, -120), (fx+dx, top)], False), paint(fv-.12, 1, 2, 30)); c.drawPath(poly([(fx, -120), (fx+dx-3, top+4)], False), paint(fv+.03, 1, 2, 18))
    cart = poly([(-368, -190), (-240, -160, -118, -190), (-146, 0), (-240, 12, -338, 0)])
    c.drawPath(cart, paint(shader=lin(-368, 0, -118, 0, [(0, v(.15, .44, .2)), (.45, v(.2, .68, .2)), (1, v(.14, .42, .2))])))
    # burger
    b = lambda lo, hi, lag=0: lin(-60, 0, 380, 0, [(0, v(lo*.75, hi*.72, lag)), (.35, v(lo, hi, lag)), (.7, v(lo, hi*.97, lag)), (1, v(lo*.7, hi*.68, lag))])
    c.drawRoundRect(skia.Rect.MakeXYWH(-52, -78, 424, 76), 34, 34, paint(shader=b(.25, .74, .2)))
    c.drawRoundRect(skia.Rect.MakeXYWH(-70, -138, 460, 70), 32, 32, paint(shader=b(.33, 1.0)))
    ch = [(-66, -146)]+[(-66+q*57, -104 if q % 2 else -140) for q in range(1, 8)]+[(390, -146), (380, -166), (-60, -166)]
    c.drawPath(poly(ch), paint(shader=b(.28, .9)))
    lp = [(-82, -168)]
    for q in range(8): lp.append((-82+q*60+30, -132 if q % 2 else -146, -82+(q+1)*60, -170))
    lp += [(398, -196), (-82, -196)]
    c.drawPath(poly(lp), paint(shader=b(.13, .52, .2)))
    bun = poly([(-62, -196), (-66, -372, 60, -396, 160, -396), (260, -396, 386, -372, 382, -196), (160, -178, -62, -196)])
    c.drawPath(bun, paint(shader=rad(140, -270, 260, [(0, v(.29, .84, .15)), (.6, v(.25, .74, .2)), (1, v(.17, .5, .3))])))
    for sx, sy in ((40, -330), (110, -358), (190, -350), (260, -320), (150, -300), (80, -280), (220, -276), (310, -268), (10, -270)):
        c.save(); c.translate(sx, sy); c.rotate((sx*7) % 60-30); c.drawOval(oval(0, 0, 15, 8), paint(v(.2, .62, .2), .95, 1.5)); c.restore()
    c.restore()
    steam(c, x+160*s, y-400*s, t, T, 330*s, 1.1*s); steam(c, x-245*s, y-400*s, t+2, T*.92, 230*s, .7*s)

def person(c, x, y, s, t, brow=0., mouth=0., eye=1., look=0., inner=None, tilt=0., shirt=.5, long_hair=False):
    """Front bust. y = head centre. brow>0 worried/annoyed, mouth>0 smile. inner=(amount 0..1, temperature)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    br = 1+.006*math.sin(t*2)
    body = poly([(-118, 215), (-250, 262, -380, 300, -430, 420), (-478, 620, -480, 900, -480, 1900), (480, 1900), (480, 900, 478, 620, 430, 420), (380, 300, 250, 262, 118, 215)])
    c.save(); c.scale(br, 1)
    c.drawPath(body, paint(shader=rad(0, 560, 560, [(0, shirt+.08), (.55, shirt), (.85, shirt-.12), (1, shirt-.2)])))
    c.clipPath(body, True)
    for sx in (-1, 1):
        c.drawPath(poly([(sx*310, 480), (sx*285, 760, sx*318, 1900)], False), paint(shirt-.2, .8, 14, 24))
        c.drawPath(poly([(sx*150, 300), (sx*220, 420, sx*180, 640)], False), paint(shirt-.08, .7, 16, 22))
        glow(c, sx*380, 760, 40, 220, shirt+.1, .5, 34)
    c.drawPath(poly([(-150, 215), (-70, 330, 0, 335), (70, 330, 150, 215)], False), paint(shirt-.18, 1, 5, 30))
    c.restore()
    neck = poly([(-104, 90), (-100, 240, -122, 262), (0, 352, 122, 262), (100, 240, 104, 90)])
    c.drawPath(neck, paint(shader=lin(-120, 0, 120, 0, [(0, .62), (.3, .88), (.5, .8), (.72, .88), (1, .6)])))
    if inner:                                                # what he drinks travels down
        k, v = inner; yy = lerp(150, 640, ease(k)); al = clamp(k*4)
        p = poly([(0, 150), (0, yy)], False)
        c.drawPath(p, paint(v, .8*al, 22, 74)); c.drawPath(p, paint(v, .9*al, 7, 34))
        sp = ease(prog(k, .55, 1))
        if sp > 0: glow(c, 0, 610, 60+210*sp, 60+200*sp, v, .75*sp, 60); glow(c, 0, 600, 30+110*sp, 30+100*sp, v, .9*sp, 30)
    glow(c, 0, 225, 96, 34, .5, .75, 18)                       # chin shadow
    c.save(); c.translate(0, 120); c.rotate(tilt); c.translate(0, -120)
    for sx in (-1, 1): c.drawOval(oval(sx*160, 14, 28, 52), paint(.6, 1, 2)); c.drawOval(oval(sx*160, 14, 13, 30), paint(.78, 1, 6))
    if long_hair: c.drawPath(poly([(-178, -60), (-230, 160, -200, 330), (-120, 330), (-130, 0), (130, 0), (120, 330), (200, 330), (230, 160, 178, -60)]), paint(.36, 1, 3))
    head = poly([(-156, -70), (-160, -200, -80, -232, 0, -232), (80, -232, 160, -200, 156, -70), (160, 60, 140, 130, 84, 184), (40, 218, -40, 218, -84, 184), (-140, 130, -160, 60, -156, -70)])
    c.drawPath(head, paint(shader=rad(0, 0, 250, [(0, .86), (.45, .84), (.72, .75), (1, .56)])))
    c.save(); c.clipPath(head, True)
    glow(c, 0, -90, 110, 40, .93, .7, 24)                      # forehead
    for sx in (-1, 1):
        glow(c, sx*82, 74, 46, 42, .72, .8, 20)                # cheeks run cooler
        glow(c, sx*34, -4, 22, 16, .98, .9, 9)                 # eye corners run hot
        glow(c, sx*72, -6, 44, 28, .9, .6, 12)
    c.drawPath(poly([(0, -20), (10, 40, 0, 74)], False), paint(.66, .8, 9, 30)); glow(c, 0, 70, 32, 20, .5, .9, 9)
    glow(c, 0, 165, 90, 40, .66, .6, 20)
    c.restore()
    for sx in (-1, 1):                                       # eyes + brows
        ex = sx*70+look*8
        lidp = poly([(sx*70-38, 0), (sx*70, -30*eye, sx*70+38, 0), (sx*70, 20*eye+2, sx*70-38, 0)])
        c.drawPath(lidp, paint(.62, 1, 1.5))
        c.save(); c.clipPath(lidp, True); c.drawCircle(ex, -4, 15, paint(.3, 1, 2)); c.restore()
        c.drawPath(poly([(sx*70-40, 0), (sx*70, -32*eye+(1-eye)*14, sx*70+40, 0)], False), paint(.4, 1, 1.5, 7))
        inn, out = -50+22*brow, -52-10*brow
        c.drawPath(poly([(sx*30, inn), (sx*74, -72+4*brow, sx*118, out)], False), paint(.42, 1, 3, 17))
    m = 26*mouth
    c.drawPath(poly([(-50, 128-m*.6), (0, 128+m, 50, 128-m*.6)], False), paint(.4, 1, 2, 9))
    glow(c, 0, 146+m*.5, 32, 7, .92, .7, 5)
    if long_hair: hair = poly([(-172, 20), (-196, -180, -110, -272, 10, -272), (130, -272, 196, -180, 172, 20), (150, -90, 90, -160, 20, -172), (-60, -150, -140, -110, -172, 20)])
    else: hair = poly([(-160, 6), (-182, -70, -190, -150, -160, -206), (-130, -270, -70, -262, -40, -296), (30, -336, 150, -316, 186, -226), (206, -170, 176, -70, 160, 6), (150, -40, 150, -90, 138, -128), (110, -150, 70, -150, 40, -168), (0, -186, -60, -160, -96, -176), (-120, -150, -146, -100, -160, 6)])
    c.drawPath(hair, paint(shader=rad(20, -230, 230, [(0, .46), (.6, .39), (1, .29)]), blur=1.5))
    c.save(); c.clipPath(hair, True)
    for i in range(12):
        a = -170+i*31; c.drawPath(poly([(a, -120), (a+4, -210, a+58, -330)], False), paint(.52 if i % 2 else .32, .55, 4, 8))
    c.restore()
    c.restore(); c.restore()

def drink(c, x, y, s, t, up, T, inner, **kw):
    """Bust + cup in hand. up 0 = held at chest, 1 = at the mouth."""
    person(c, x, y, s, t, inner=inner, **kw)
    cx, cb = x+s*lerp(215, 0, up), y+s*lerp(900, 505, up); cs = s*.80; tl = lerp(4, -7, up)
    hx, hy = cx+s*6, cb-s*160
    arm(c, hx+s*150, hy+s*20, x+s*lerp(560, 470, up), y+s*lerp(1210, 1060, up), s*1.0, .78, .5)
    if up < .85: steam(c, cx, cb-s*380, t, T, 260*s, .7*s)
    cup(c, cx, cb, cs, T, lid=False, tilt=tl, shadow=False)
    glow(c, hx+s*150, hy+s*10, 62*s, 96*s, .74, 1, 12*s)
    fingers(c, hx, hy, s*.92, .84, 1)

def phone(c, x, y, s, t, on):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(poly([(-60, 380), (-190, 560, -210, 900), (300, 900), (330, 600, 250, 330)]), paint(shader=lin(-200, 0, 330, 0, [(0, .55), (.35, .84), (.7, .8), (1, .55)])))
    c.drawPath(poly([(190, 420), (300, 260, 262, 60)], False), paint(.78, 1, 4, 88))
    c.drawRoundRect(skia.Rect.MakeXYWH(-216, -420, 432, 880), 58, 58, paint(.10, .8, 14))
    c.drawRoundRect(skia.Rect.MakeXYWH(-210, -416, 420, 868), 54, 54, paint(shader=rad(40, 40, 520, [(0, .40), (.6, .30), (1, .22)])))
    c.drawRoundRect(skia.Rect.MakeXYWH(-190, -396, 380, 828), 40, 40, paint(shader=lin(0, -396, 0, 432, [(0, lerp(.14, .3, on)), (1, lerp(.18, .36, on))])))
    c.drawRoundRect(skia.Rect.MakeXYWH(-50, -378, 100, 26), 13, 13, paint(.08))
    for i in range(4):
        yy = 90+i*82; p = poly([(-262, yy+26), (-222, yy, -176, yy-2)], False); c.drawPath(p, paint(.5, .8, 5, 72)); c.drawPath(p, paint(.84-.03*i, 1, 3, 58))
    c.drawPath(poly([(286, 170), (262, 30, 176, -30)], False), paint(.55, .8, 5, 84)); c.drawPath(poly([(286, 170), (262, 30, 176, -30)], False), paint(.86, 1, 3, 68))
    c.restore()

def walker(c, x, y, s, ph, v=.6):
    """Back view, feet at (x,y)."""
    c.save(); c.translate(x, y); c.scale(s, s); sw = math.sin(ph); c.translate(0, -6*abs(math.cos(ph)))
    for sx in (-1, 1):
        lift = max(0, sx*sw)
        c.drawPath(poly([(sx*46, -420), (sx*50, -220), (sx*46, -20-70*lift)], False), paint(.44-.04*lift, 1, 5, 82-8*lift))
        c.drawOval(oval(sx*46, -10-74*lift, 36, 22+14*lift), paint(.34+.25*lift, 1, 4))
        ay = -470+sx*sw*30
        c.drawPath(poly([(sx*128, -720), (sx*170, -600), (sx*158, ay)], False), paint(.46, 1, 5, 62)); c.drawCircle(sx*158, ay+22, 30, paint(.8, 1, 5))
    c.drawPath(poly([(-140, -760), (-150, -560, -100, -390), (100, -390), (150, -560, 140, -760), (70, -812, -70, -812, -140, -760)]), paint(shader=rad(0, -620, 230, [(0, v), (.6, v-.08), (1, v-.24)]), blur=3))
    c.drawPath(poly([(0, -760), (6, -600, 0, -430)], False), paint(v+.1, .5, 14, 24))
    c.drawRect(skia.Rect.MakeXYWH(-34, -850, 68, 70), paint(.88, 1, 5))
    c.drawOval(oval(0, -905, 68, 84), paint(.40, 1, 3)); glow(c, 0, -852, 44, 24, .72, .8, 10)
    for sx in (-1, 1): c.drawOval(oval(sx*70, -892, 12, 22), paint(.7, 1, 3))
    c.restore()
