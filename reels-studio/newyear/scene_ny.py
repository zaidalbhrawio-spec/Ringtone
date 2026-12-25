"""New Year 2027 reel: party shots added on top of the shared 3D cafe (b10/scene.py).
Env as in b10: SHOTS, OUT, MODE=still|anim, SPP, RX, RY, STEP, ONLY. COUNT = json list of the 5 digit frames."""
import os
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'b10', 'scene.py')).read()
_head, _tail = _src.split("plan = json.load(open(", 1)
exec(compile(_head, 'b10/scene.py', 'exec'))
import random
sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'BALANCED'
FONT = D.fonts.load(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Tajawal-900.ttf')))
HIDE = (0, 0, -50)
GOLD = mat('ballgold', '#FFA800', 0.25, emit=0.22, metal=0.5)
LIMEG = mat('digitlime', '#D6FF00', 0.4, emit=1.6)

def text3d(name, s, size, m, depth=0.09, bevel=0.035):
    c = D.curves.new(name, 'FONT'); c.body = s; c.font = FONT; c.size = size
    c.extrude = depth / 2; c.bevel_depth = bevel; c.bevel_resolution = 3
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(m)
    e = empty(name, HIDE)
    o = D.objects.new(name + '_t', c); sc.collection.objects.link(o); o.parent = e; o.rotation_euler = (R(90), 0, 0)
    return e

BX, BY, BZ = -1.5, 2.45, 2.95
BAL = [text3d('bal%d' % i, ch, 1.1, GOLD) for i, ch in enumerate('20267')]
BPOS = [(BX - 0.9, BY, BZ), (BX - 0.3, BY, BZ), (BX + 0.3, BY, BZ), (BX + 0.9, BY, BZ), (BX + 0.9, BY, BZ)]
DIG = [text3d('dig%d' % k, str(k), 2.3, LIMEG, 0.22, 0.04) for k in (5, 4, 3, 2, 1)]

# string lights: back wall swags + two lines crossing the room
BULBS = [mat('bulbw', '#FFD08A', 0.4, emit=9.0), mat('bulbl', '#D6FF00', 0.4, emit=5.0)]
STR = empty('strings')
def swag(tag, a, b, sag, n):
    a, b = Vector(a), Vector(b)
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t)
        sphere('%s_%d' % (tag, i), 0.032, BULBS[i % 3 == 0], p, STR, seg=8)
for j in range(4): swag('swb%d' % j, (-4.4 + j * 2.2, 3.9, 3.05), (-2.2 + j * 2.2, 3.9, 3.05), 0.3, 11)
for j, y in enumerate((-0.6, -2.4, -4.2)): swag('swr%d' % j, (-4.4, y, 3.3), (4.4, y - 0.5, 3.3), 0.45, 26)

# party hats
def hat(P, tag, col, z, tilt=0):
    e = empty('hat' + tag, (0, 0.0, z), P['head']); e.rotation_euler = (0, R(tilt), 0)
    cyl('hat%s_c' % tag, 0.13, 0.008, 0.32, mat('hat' + col, col, 0.5), (0, 0, 0.16), e, seg=24)
    for k in (0.06, 0.16): cyl('hat%s_b%.2f' % (tag, k), 0.13 * (1 - k / 0.33) + 0.004, 0.13 * (1 - (k + 0.03) / 0.33) + 0.004, 0.03, WHITE, (0, 0, k + 0.015), e, seg=24)
    sphere('hat%s_p' % tag, 0.04, WHITE, (0, 0, 0.33), e, seg=10)
    return e
HATS = [hat(C, 'C', '#D6FF00', 0.5, 8), hat(E1, 'E1', '#FF7A3D', 0.5, -7), hat(E2, 'E2', '#FFC23A', 0.52, 6), hat(F, 'F', '#D6FF00', 0.53, -8), hat(B, 'B', '#FFC23A', 0.53, 10)]

# open shouting mouths (dark ellipse, teeth, tongue); replace the closed mouth in shouting shots
_mdark = mat('mdark', '#2B0B0B', 0.6); _mtong = mat('mtongue', '#D9574F', 0.5)
SM = {}
for _t, _p in (('C', C), ('B', B), ('F', F), ('E1', E1), ('E2', E2)):
    _e = empty('sm' + _t, HIDE, _p['head']); SM[_p['root'].name] = _e
    sphere('sm%s_d' % _t, 0.062, _mdark, (0, 0, 0), _e, scale=(1.0, 0.3, 1.0), seg=24)
    rbox('sm%s_t' % _t, 0.07, 0.012, 0.018, 0.005, WHITE, (0, -0.014, 0.036), _e)
    sphere('sm%s_g' % _t, 0.03, _mtong, (0, -0.012, -0.034), _e, scale=(1.1, 0.4, 0.6), seg=16)
SMPOS = Vector((0, -0.207, 0.105))
def shout(P, f, a):
    e = SM[P['root'].name]; e.location = SMPOS; P['mouth'].location = HIDE; K(e, 'scale', f, (1.0, 1, 0.45 + 0.75 * a))

# confetti
random.seed(27); CONF = []
_cm = [mat('cf%d' % i, c, 0.5, emit=0.25) for i, c in enumerate(('#D6FF00', '#FFC23A', '#FF5A45', '#F5F7F6', '#38B6A8'))]
for i in range(170): CONF.append(rbox('cf_%d' % i, 0.05, 0.004, 0.032, 0, _cm[i % 5], HIDE))
# fireworks on the window side
FW = []
for k, (y, z, m) in enumerate([(1.9, 1.95, BULBS[0]), (-0.9, 1.75, BULBS[1]), (2.3, 1.5, _cm[2])]):
    e = empty('fw%d' % k, HIDE); FW.append((e, (4.58, y, z)))
    for a in range(12):
        for q in (0.16, 0.27, 0.36):
            t = a * math.pi / 6; sphere('fw%d_%d_%.2f' % (k, a, q), 0.008 + 0.03 * q, m if m in BULBS else mat('fwr', '#FF7A5A', 0.4, emit=8.0), (0, q * math.cos(t), q * math.sin(t)), e, seg=6)

for o in sc.objects:
    if o.name not in DEF: DEF[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()); ALL.append(o)
_skyb = SKY.node_tree.nodes['Principled BSDF']
def sky(col, s):
    for k in ('Base Color', 'Emission Color'): _skyb.inputs[k].default_value = lin(col)
    _skyb.inputs['Emission Strength'].default_value = s
_reset3 = reset
def reset():
    _reset3(); sky('#CFE8F0', 1.6); STR.location = HIDE
    for h in HATS: h.location = HIDE
def balloons(digits):
    for i in digits: BAL[i].location = BPOS[i]
def party():
    """Night light, decorations on, wall sign and lamps out of the way."""
    hide_mic(); sky('#0C1C40', 0.6); STR.location = (0, 0, 0)
    for h in HATS: h.location = DEF[h.name][0]
    for n_ in ('sign', 'menu', 'menuframe'): D.objects[n_].location = HIDE
    for o in list(sc.objects):
        if o.name.startswith('lc'): o.location = HIDE
    D.objects['Atop'].data.energy = 430; D.objects['Awin'].data.energy = 90; D.objects['Afill'].data.energy = 330
def cheer(P, n, x, y, face, ph, jump=0.1, start=1, base=1.0):
    P['root'].rotation_euler = (0, 0, face); P['elL'].rotation_euler = (R(-18), 0, 0); P['elR'].rotation_euler = (R(-18), 0, 0)
    for f in range(start, n + 3, 3):
        s = math.sin((f + ph) * 2 * math.pi / 15)
        K(P['root'], 'location', f, (x, y, max(0, s) * jump))
        K(P['shL'], 'rotation_euler', f, (R(-158 + 14 * s), 0, R(14))); K(P['shR'], 'rotation_euler', f, (R(-158 - 14 * s), 0, R(-14)))
        K(P['head'], 'rotation_euler', f, (R(-8 + 5 * s), 0, R(7 * math.cos((f + ph) / 9))))
        shout(P, f, 0.5 + 0.5 * s)
def confetti(n, start, x0, x1, y0, y1, ztop=3.2):
    rnd = random.Random(5)
    for o in CONF:
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); f0 = start + rnd.randint(0, 5); v = rnd.uniform(0.028, 0.05); peak = rnd.uniform(1.9, ztop)
        K(o, 'location', max(1, f0 - 1), HIDE); K(o, 'location', f0, (BX + (x - BX) * 0.25, y, 1.2)); K(o, 'location', f0 + 6, (x, y, peak))
        K(o, 'location', n + 2, (x + rnd.uniform(-0.25, 0.25), y, max(0.02, peak - v * (n - f0 - 4))))
        K(o, 'rotation_euler', 1, (rnd.uniform(0, 6), rnd.uniform(0, 6), 0)); K(o, 'rotation_euler', n + 2, (rnd.uniform(6, 16), rnd.uniform(6, 16), 3))
        o.animation_data.action  # keyed

def NY_HOOK(n):  # faces: the whole cafe shouting
    party()
    cheer(C, n, -1.35, 1.25, R(180), 0); cheer(E1, n, -2.12, 0.6, R(186), 5); cheer(F, n, -0.6, 0.6, R(174), 9); cheer(E2, n, -1.4, -0.1, R(180), 3, 0.16)
    TAB.location = HIDE; D.objects['Awin'].data.energy = 220
    fl = D.objects['Afill']; fl.location = (-1.4, 3.7, 3.0); fl.rotation_euler = (R(-65), 0, 0); fl.data.energy = 420; D.objects['Atop'].data.energy = 650
    camk(1, (-1.35, 3.8, 1.8), (-1.38, 0.8, 1.98), 26); camk(n, (-1.35, 3.2, 1.76), (-1.38, 0.8, 1.9), 26)
def NY_COUNT(n):  # from behind the crowd: 5 4 3 2 1 under the 2026 balloons
    party(); balloons((0, 1, 2, 3))
    cheer(C, n, -2.4, 0.5, R(176), 0, 0.05); cheer(F, n, -0.6, 0.45, R(184), 9, 0.05); cheer(E1, n, -2.05, -0.7, R(180), 5, 0.04); cheer(E2, n, -0.9, -0.75, R(180), 2, 0.04)
    for P in (E1, E2): P['root'].scale = (0.8, 0.8, 0.8)
    fr = json.loads(os.environ.get('COUNT', '[1,20,41,62,84]'))
    for k, e in enumerate(DIG):
        a = max(1, fr[k]); b = fr[k + 1] if k < 4 else n + 1; pos = (BX, 1.55, 1.75)
        if a > 1: K(e, 'location', a - 1, HIDE)
        K(e, 'location', a, pos); K(e, 'location', b - 1, pos); K(e, 'location', b, HIDE)
        K(e, 'scale', a, (0.35,) * 3); K(e, 'scale', a + 3, (1.18,) * 3); K(e, 'scale', a + 6, (1.0,) * 3); K(e, 'scale', max(a + 7, b - 1), (0.94,) * 3)
        for fc_o in (e,): constant_loc(fc_o)
    camk(1, (-1.5, -2.9, 2.1), (-1.5, 2.2, 2.0), 27); camk(n, (-1.5, -2.0, 2.12), (-1.5, 2.2, 2.08), 27)
def constant_loc(o):
    act = o.animation_data.action
    try: fcs = list(act.fcurves)
    except AttributeError: fcs = [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path == 'location':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def NY_ZERO(n):  # the 6 drops, the 7 lands, confetti
    party(); balloons((0, 1, 2)); cheer(B, n, -1.5, 2.95, 0, 0, 0.12)
    cheer(C, n, -2.35, 1.0, R(180), 3, 0.14); cheer(F, n, -0.65, 1.0, R(180), 8, 0.14)
    s, v = BAL[3], BAL[4]; x, y, z = BPOS[3]
    K(s, 'location', 1, (x, y, z)); K(s, 'location', 4, (x, y - 0.1, z + 0.08)); K(s, 'location', 9, (x + 0.12, y - 0.5, z - 0.7)); K(s, 'location', 14, (x + 0.2, y - 0.75, -0.6))
    K(s, 'rotation_euler', 3, (0, 0, 0)); K(s, 'rotation_euler', 14, (R(60), R(140), 0))
    K(v, 'location', 1, (x, y, 4.6)); K(v, 'location', 7, (x, y, 4.6)); K(v, 'location', 13, (x, y, z - 0.09)); K(v, 'location', 17, (x, y, z + 0.05)); K(v, 'location', 21, (x, y, z))
    K(v, 'scale', 11, (1, 1, 1.15)); K(v, 'scale', 13, (1.15, 1, 0.82)); K(v, 'scale', 17, (0.97, 1, 1.05)); K(v, 'scale', 21, (1, 1, 1))
    confetti(n, 11, -3.3, 0.4, 0.2, 2.0)
    camk(1, (-1.5, -1.75, 1.75), (-1.5, 2.3, 2.12), 25); camk(n, (-1.5, -1.4, 1.75), (-1.5, 2.3, 2.15), 25)
def NY_SHOUT(n):  # an ordinary day: the barista still shouting, customer right there not hearing
    hide_mic(); place(B, -1.5, 2.95, 0); 
    for sd, zz in (('R', -25), ('L', 25)):
        K(B['sh' + sd], 'rotation_euler', 1, (R(-75), 0, R(zz * -0.7))); K(B['el' + sd], 'rotation_euler', 1, (R(-95), 0, 0))
    for f in range(1, n + 1, 10):
        a = (f // 10) % 2; K(B['head'], 'rotation_euler', f, (R(-8 if a else -2), 0, R(6 if a else -6)))
    for f in range(1, n + 1, 3): shout(B, f, (f // 3) % 2)
    CUP.location = (-1.1, 2.1, 1.06); CUP2.location = (-1.9, 2.1, 1.06)
    camk(1, (-1.4, 0.95, 1.72), (-1.5, 2.8, 1.66), 27); camk(n, (-1.45, 1.4, 1.68), (-1.5, 2.8, 1.66), 30)
def NY_CALM(n):  # new year, quiet counter, everyone seated
    party(); balloons((0, 1, 2, 4)); D.objects['Atop'].data.energy = 700
    for h in HATS: h.location = HIDE
    place(B, -1.5, 2.95); idle(B, n, 3); smile(B, 1); B['shR'].rotation_euler = (R(-140), 0, R(-12)); B['elR'].rotation_euler = (R(-20), 0, 0)
    for f in range(1, n + 1, 5): K(B['shR'], 'rotation_euler', f, (R(-145), 0, R(-10 if (f // 5) % 2 else -32)))
    # move the right-hand table set beside the counter so it fits a 9:16 frame
    for nm in ('t1_top', 't1_leg', 't1_base'): o = D.objects[nm]; o.location = (-1.3, -0.3, o.location.z)
    for nm, x, a in (('c1a', -1.95, 90), ('c1b', -0.65, -90)):
        D.objects[nm].location = (x, -0.3, 0); D.objects[nm].rotation_euler = (0, 0, R(a))
    place(C, -1.95, -0.3, R(90)); place(F, -0.65, -0.3, R(-90))
    for P, t in ((C, 1), (F, -1)):
        seat(P); smile(P, 1)
        P['shL'].rotation_euler = (R(-50), 0, 0); P['shR'].rotation_euler = (R(-50), 0, 0); P['elL'].rotation_euler = (R(-35), 0, 0); P['elR'].rotation_euler = (R(-35), 0, 0)
        for f in range(1, n + 1, 8): K(P['head'], 'rotation_euler', f, (R(3 * math.sin(f / 6 + t)), 0, R(14 * t + 4 * math.cos(f / 8))))
    talk(F, n, 1, 5); CUP.location = (-1.5, -0.4, 0.775); CUP2.location = (-1.1, -0.2, 0.775)
    camk(1, (-1.35, -3.9, 1.75), (-1.35, 1.6, 1.72), 27); camk(n, (-1.4, -3.4, 1.72), (-1.4, 1.6, 1.78), 27)
SHOTS.update(NY_HOOK=NY_HOOK, NY_COUNT=NY_COUNT, NY_ZERO=NY_ZERO, NY_SHOUT=NY_SHOUT, NY_CALM=NY_CALM)
exec(compile("plan = json.load(open(" + _tail, 'b10/scene.py:render', 'exec'))
