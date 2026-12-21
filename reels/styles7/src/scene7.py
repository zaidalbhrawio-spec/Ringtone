import bpy, bmesh, math, json, sys, os
from mathutils import Vector
D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
V = os.environ.get('VENUE', 'cafe')
TEX = '/tmp/lk/tex/' if V == 'cafe' else f'/tmp/lk/{V}/tex/'
WALLC = {'cafe': '#0E5654', 'rest': '#7A3326', 'clinic': '#CFE3DF'}[V]
R = math.radians

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c) + (1.0,)

MATS = {}
def mat(name, col, rough=0.6, emit=0.0, metal=0.0):
    if name in MATS: return MATS[name]
    m = D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(col)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = lin(col)
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

def imgmat(name, path, emit=1.0, seq=0):
    m = D.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tx = nt.nodes.new('ShaderNodeTexImage')
    img = D.images.load(path)
    if seq:
        img.source = 'SEQUENCE'
        tx.image_user.frame_duration = seq; tx.image_user.frame_start = 1
        tx.image_user.frame_offset = 0; tx.image_user.use_auto_refresh = True
    tx.image = img
    nt.links.new(tx.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.35
    if emit:
        nt.links.new(tx.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    MATS[name] = m; return m

def obj_from_bm(name, bm, m, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    me = D.meshes.new(name); bm.to_mesh(me); bm.free()
    if m: me.materials.append(m)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o

def rbox(name, sx, sy, sz, bev, m, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), segs=3):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    if bev > 0:
        res = bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, min(sx, sy, sz)*0.49), segments=segs,
                              profile=0.5, affect='EDGES', clamp_overlap=True)
        nf = set(res['faces'])
        for f in bm.faces: f.smooth = f in nf
    return obj_from_bm(name, bm, m, loc, parent, rot)

def sphere(name, r, m, loc=(0, 0, 0), parent=None, scale=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg//2+2, radius=r)
    for f in bm.faces: f.smooth = True
    o = obj_from_bm(name, bm, m, loc, parent); o.scale = scale; return o

def cyl(name, r1, r2, d, m, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), seg=24):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=d)
    for f in bm.faces: f.smooth = len(f.verts) == 4
    return obj_from_bm(name, bm, m, loc, parent, rot)

def plane(name, w, h, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    me = D.meshes.new(name)
    me.from_pydata([(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new();
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    # normal must face -y: vertex order gives +? flip if needed
    me.polygons[0].flip() if me.polygons[0].normal.y > 0 else None
    if me.polygons[0].normal.y > 0: pass
    me.materials.append(m)
    o = D.objects.new(name, me); sc.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = D.objects.new(name, None); sc.collection.objects.link(o)
    if parent: o.parent = parent
    o.location = loc; return o

# ---------------- materials
TEAL = mat('teal', '#004646', 0.7); LIME = mat('lime', '#D6FF00', 0.5, emit=0.0)
LIMEE = mat('limeE', '#D6FF00', 0.5, emit=2.0)
WOOD = mat('wood', '#8A5A3B', 0.65); WOODD = mat('woodd', '#5E3B26', 0.7); WOODL = mat('woodl', '#C79A6B', 0.6)
WHITE = mat('white', '#F2F2EE', 0.5); DARK = mat('dark', '#1A1A1A', 0.4); BLACK = mat('black', '#0A0A0A', 0.3)
STEEL = mat('steel', '#B9C0C2', 0.25, metal=0.8); TGREY = mat('tgrey', '#2A6B6B', 0.7)
GREEN = mat('green', '#3E7D3A', 0.7); POT = mat('pot', '#C46A3C', 0.7); SKY = mat('sky', '#CFE8F0', 0.5, emit=1.6)
WARM = mat('warm', '#FFD9A0', 0.5, emit=8.0); CERAM = mat('ceram', '#EDEDE8', 0.3)

# floor with plank texture
def wood_floor():
    m = D.materials.new('floor'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 1, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    br.inputs['Color1'].default_value = lin('#9A6A45' if V != 'clinic' else '#DADFDE'); br.inputs['Color2'].default_value = lin('#B07D52' if V != 'clinic' else '#CBD2D1')
    br.inputs['Mortar'].default_value = lin('#4A2E1C'); br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.008; br.inputs['Brick Width'].default_value = 1.2 if V != 'clinic' else 0.6; br.inputs['Row Height'].default_value = 0.18 if V != 'clinic' else 0.6
    br.offset = 0.5
    nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55
    return m
FLOOR = wood_floor()
def plank_mat(name, c1, c2, vertical=True):
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick'); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
    if vertical: mp.inputs['Rotation'].default_value = (R(90), 0, R(90))
    br.inputs['Color1'].default_value = lin(c1); br.inputs['Color2'].default_value = lin(c2)
    br.inputs['Mortar'].default_value = lin('#2E1D12'); br.inputs['Mortar Size'].default_value = 0.01
    br.inputs['Brick Width'].default_value = 3.0; br.inputs['Row Height'].default_value = 0.12
    br.offset = 0.0; br.offset_frequency = 1
    nt.links.new(br.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6
    return m
PANEL = plank_mat('panel', '#7A4E33', '#86583A') if V != 'clinic' else plank_mat('panel', '#F2F4F3', '#E8ECEB')

# ---------------- room
rbox('floor', 10, 12, 0.1, 0, FLOOR, (0, -1, -0.05))
rbox('ceil', 10, 12, 0.1, 0, mat('ceilm', '#3A2A20' if V != 'clinic' else '#E8ECEB', 0.8), (0, -1, 3.45))
rbox('wallB', 10, 0.2, 3.5, 0, mat('wallup', WALLC, 0.85), (0, 4.1, 1.75))
rbox('wallBp', 10, 0.06, 1.1, 0, PANEL, (0, 3.98, 0.55))
rbox('wallL', 0.2, 12, 3.5, 0, mat('wallup', WALLC), (-4.6, -1, 1.75))
rbox('wallLp', 0.06, 12, 1.1, 0, PANEL, (-4.48, -1, 0.55))
rbox('wallF', 10, 0.2, 3.5, 0, mat('wallup', WALLC), (0, -7, 1.75))
# right wall with windows
for i, y in enumerate([-4.6, -1.6, 1.4]):
    pass
rbox('wallR_low', 0.2, 12, 0.9, 0, PANEL, (4.6, -1, 0.45))
rbox('wallR_top', 0.2, 12, 0.9, 0, mat('wallup', WALLC), (4.6, -1, 3.05))
for i, y in enumerate([-5.5, -2.5, 0.5, 3.5]):
    rbox('wallR_col%d' % i, 0.2, 0.8, 1.7, 0, mat('wallup', WALLC), (4.6, y, 1.75))
for i, y in enumerate([-4.0, -1.0, 2.0]):
    rbox('win%d' % i, 0.05, 2.2, 1.7, 0, SKY, (4.66, y, 1.75))
    rbox('winframe%d' % i, 0.08, 0.06, 1.7, 0, DARK, (4.5, y, 1.75))
    rbox('winframeh%d' % i, 0.08, 2.2, 0.06, 0, DARK, (4.5, y, 1.75))

# counter
CX0, CX1, CY = -3.6, 0.6, 2.2
rbox('counter', CX1-CX0, 0.7, 1.0, 0.02, PANEL, ((CX0+CX1)/2, CY, 0.5))
rbox('countertop', CX1-CX0+0.1, 0.8, 0.06, 0.02, mat('top', '#E9E4DA', 0.35), ((CX0+CX1)/2, CY, 1.03))
rbox('counterkick', CX1-CX0, 0.66, 0.1, 0, TEAL, ((CX0+CX1)/2, CY-0.03, 0.05))
# back counter
rbox('bcounter', 6.5, 0.6, 0.95, 0.02, TEAL, (-1.2, 3.7, 0.475))
rbox('bcountertop', 6.6, 0.65, 0.05, 0.02, mat('top', '#E9E4DA'), (-1.2, 3.68, 0.97))
if V == 'cafe':
    # espresso machine
    rbox('esp', 0.9, 0.5, 0.55, 0.06, STEEL, (-1.9, 3.7, 1.27))
    rbox('esp_top', 0.92, 0.5, 0.06, 0.02, DARK, (-1.9, 3.7, 1.57))
    for i, x in enumerate([-2.15, -1.65]):
        cyl('esp_g%d' % i, 0.06, 0.06, 0.12, DARK, (x, 3.4, 1.1))
        cyl('esp_c%d' % i, 0.045, 0.035, 0.08, CERAM, (x, 3.4, 1.0))
    rbox('grinder', 0.25, 0.25, 0.5, 0.04, DARK, (-0.9, 3.7, 1.2))
    cyl('grinder_h', 0.11, 0.07, 0.25, mat('glass', '#6B4A30', 0.2), (-0.9, 3.7, 1.55))
elif V == 'rest':
    rbox('grill', 1.3, 0.55, 0.3, 0.04, STEEL, (-1.9, 3.7, 1.12))
    rbox('grill_hot', 1.2, 0.45, 0.02, 0.0, mat('hot', '#FF6A1A', 0.5, emit=6.0), (-1.9, 3.7, 1.28))
    for i, x in enumerate([-0.75, -0.25]):
        cyl('spit%d' % i, 0.012, 0.012, 1.0, STEEL, (x, 3.7, 1.45))
        cyl('shaw%d' % i, 0.12, 0.17, 0.6, mat('shaw', '#A8622E', 0.6), (x, 3.7, 1.35), rot=(math.pi, 0, 0), seg=16)
    rbox('hood', 2.0, 0.7, 0.4, 0.04, STEEL, (-1.3, 3.65, 2.95))
else:
    rbox('mon', 0.5, 0.04, 0.32, 0.02, DARK, (-2.4, 2.35, 1.35))
    rbox('mon_s', 0.06, 0.06, 0.2, 0.01, DARK, (-2.4, 2.38, 1.12))
    rbox('mon_scr', 0.46, 0.01, 0.28, 0.0, mat('scrn', '#BFE3E0', 0.3, emit=1.5), (-2.4, 2.325, 1.35))
    for j in range(10):
        rbox('bind%d' % j, 0.07, 0.25, 0.3, 0.01, mat('bind%d' % (j % 3), ['#004646', '#D6FF00', '#2A6B6B'][j % 3], 0.6), (-2.2+j*0.09, 3.75, 1.13))
    sphere('mascot', 0.0001, WHITE, (0, 0, -60))
# cups stack, jars on shelves
for k in range(3):
    rbox('shelf%d' % k, 2.6, 0.3, 0.05, 0.01, WOODD, (1.4 if k < 2 else -3.2, 3.85, 1.55+0.45*k if k < 2 else 1.7))
import random; random.seed(3)
if V != 'clinic':
    jarcols = ['#C46A3C', '#E9C46A', '#2A6B6B', '#F2F2EE', '#8A5A3B', '#D6FF00']
    for k in range(2):
        for j in range(7):
            c = jarcols[random.randrange(len(jarcols))]
            h = random.uniform(0.18, 0.3)
            cyl('jar%d_%d' % (k, j), 0.07, 0.07, h, mat('jar'+c, c, 0.4), (0.4+j*0.33, 3.85, 1.575+0.45*k+h/2))
    for j in range(6):
        cyl('mug%d' % j, 0.06, 0.05, 0.11, mat('mugw', '#F2F2EE', 0.3) if j % 2 else TEAL, (-4.1+j*0.18, 3.85, 1.78))
# sign + menu board
plane('sign', 2.4, 0.6, imgmat('signm', TEX+'sign.png', emit=0.6), (-1.6, 3.97, 2.95), (0, 0, 0))
plane('menu', 2.4, 1.2, imgmat('menum', TEX+'menu.png', emit=0.35), (-1.6, 3.97, 2.05), (0, 0, 0))
rbox('menuframe', 2.5, 0.04, 1.3, 0.01, WOODD, (-1.6, 4.0, 2.05))
# wall art left
for i, y in enumerate([-3.5, -1.5]):
    rbox('art%d' % i, 0.04, 0.9, 1.1, 0.01, WOODD, (-4.47, y, 1.9))
    rbox('artin%d' % i, 0.05, 0.75, 0.95, 0.0, mat('art%d' % i, ['#D6FF00', '#E9C46A'][i], 0.6), (-4.45, y, 1.9))
# pendant lamps
def lamp(name, x, y, z=2.4):
    cyl(name+'_w', 0.005, 0.005, 3.45-z, DARK, (x, y, (3.45+z)/2))
    cyl(name+'_s', 0.06, 0.2, 0.18, LIME if 'c' in name else TEAL, (x, y, z))
    sphere(name+'_b', 0.06, WARM, (x, y, z-0.08))
    L = D.lights.new(name+'_L', 'POINT'); L.energy = 35; L.color = (1, 0.82, 0.6); L.shadow_soft_size = 0.15
    lo = D.objects.new(name+'_L', L); sc.collection.objects.link(lo); lo.location = (x, y, z-0.2)
for i, x in enumerate([-2.8, -1.6, -0.4]): lamp('lc%d' % i, x, CY, 2.35)
for i, (x, y) in enumerate([(2.2, -0.5), (-2.4, -2.2), (2.2, -3.6)]): lamp('lt%d' % i, x, y, 2.2)
# tables/chairs
CHM = mat('chair', '#2A6B6B', 0.6)
def table(name, x, y):
    cyl(name+'_top', 0.48, 0.48, 0.05, WOODL, (x, y, 0.75), seg=32)
    cyl(name+'_leg', 0.04, 0.04, 0.72, DARK, (x, y, 0.37))
    cyl(name+'_base', 0.22, 0.22, 0.03, DARK, (x, y, 0.015))
def chair(name, x, y, face):
    e = empty(name, (x, y, 0)); e.rotation_euler = (0, 0, face)
    rbox(name+'_seat', 0.44, 0.44, 0.06, 0.02, CHM, (0, 0, 0.46), e)
    rbox(name+'_back', 0.44, 0.05, 0.45, 0.02, CHM, (0, 0.2, 0.72), e)
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            cyl(name+'_l%.1f%.1f' % (dx, dy), 0.018, 0.018, 0.44, DARK, (dx, dy, 0.22), e, seg=8)
    return e
table('t1', 2.2, -0.5); chair('c1a', 2.2, -1.15, R(180)); chair('c1b', 2.2, 0.15, 0)
if V != 'clinic':
    table('t2', -2.4, -2.2); chair('c2a', -2.4, -2.85, R(180)); chair('c2b', -2.4, -1.55, 0)
    table('t3', 2.2, -3.6); chair('c3a', 2.2, -4.25, R(180)); chair('c3b', 2.2, -2.95, 0)
    if V == 'rest':
        for i, (x, y) in enumerate([(-2.4, -2.4), (-2.4, -2.0), (2.2, -3.8), (2.2, -3.4)]):
            cyl('plate%d' % i, 0.13, 0.11, 0.02, WHITE, (x, y, 0.785))
            sphere('food%d' % i, 0.08, mat('food', '#C8893C', 0.7), (x, y, 0.8), scale=(1, 1, 0.45), seg=12)
else:
    for i, y in enumerate([-2.6, -1.9, -1.2, -0.5, 0.2]):
        chair('w%d' % i, -3.7, y, R(90))
# plants
for i, (x, y) in enumerate([(3.9, 3.3), (-3.9, -5.5), (3.9, -5.8), (1.2, 3.3)]):
    cyl('pot%d' % i, 0.22, 0.17, 0.4, POT, (x, y, 0.2))
    sphere('pl%d' % i, 0.38, GREEN, (x, y, 0.75), scale=(1, 1, 1.15), seg=12)
# QR stand on counter
QR = empty('QRstand', (-0.35, 1.98, 1.06))
rbox('qr_base', 0.26, 0.16, 0.025, 0.01, TEAL, (0, 0.02, 0.0125), QR)
qp = empty('qr_panel', (0, 0.03, 0.02), QR); qp.rotation_euler = (R(-12), 0, 0)
rbox('qr_back', 0.24, 0.02, 0.32, 0.01, TEAL, (0, 0.012, 0.16), qp)
plane('qr_face', 0.225, 0.3, imgmat('qrm', TEX+'qr.png', emit=0.25), (0, 0.0, 0.16), (0, 0, 0), qp)
# tablet on counter (barista side, screen facing +y/up)
TAB = empty('tablet', (-1.35, 2.3, 1.06))
tp = empty('tab_p', (0, 0, 0.02), TAB); tp.rotation_euler = (R(-62), 0, R(180))
rbox('tab_body', 0.3, 0.015, 0.21, 0.01, DARK, (0, 0, 0.1), tp)
TABSCR = plane('tab_scr', 0.28, 0.196, imgmat('tabm', TEX+'tab/0001.png', emit=1.0, seq=48), (0, -0.009, 0.1), (0, 0, 0), tp)
rbox('tab_stand', 0.1, 0.12, 0.03, 0.01, DARK, (0, 0, 0.015), TAB)

# cup
CUP = empty('cup', (-0.6, 2.4, 1.06))
if V == 'cafe':
    cyl('cup_b', 0.045, 0.036, 0.13, WHITE, (0, 0, 0.065), CUP)
    cyl('cup_sl', 0.047, 0.04, 0.06, mat('sleeve', '#004646', 0.6), (0, 0, 0.065), CUP)
    cyl('cup_l', 0.049, 0.049, 0.02, WHITE, (0, 0, 0.14), CUP)
elif V == 'rest':
    rbox('bag', 0.24, 0.14, 0.26, 0.01, mat('kraft', '#C49A6C', 0.8), (0, 0, 0.13), CUP)
    rbox('bag_logo', 0.08, 0.01, 0.08, 0.005, LIME, (0, -0.072, 0.15), CUP)
else:
    rbox('folder', 0.24, 0.02, 0.3, 0.01, TEAL, (0, 0, 0.15), CUP)
    rbox('folder_p', 0.21, 0.01, 0.26, 0.0, WHITE, (0, -0.012, 0.16), CUP)

# ---------------- phone
SCR = {}
for k, p, sq in [('order', 'order.png', 0), ('scan', 'scan.png', 0), ('rev', 'rev/0001.png', 60), ('lock', 'lock/0001.png', 48), ('dark', 'dark.png', 0)]:
    SCR[k] = imgmat('scr_'+k, TEX+p, emit=1.0, seq=sq)
def phone(name, parent=None):
    e = empty(name, (0, 0, 0), parent)
    rbox(name+'_body', 0.08, 0.011, 0.165, 0.008, mat('phoneb', '#20262A', 0.3), (0, 0, 0), e, segs=4)
    s = plane(name+'_scr', 0.072, 0.152, SCR['order'], (0, -0.0062, 0), (0, 0, 0), e)
    return e, s
PH, PHS = phone('phone')
# hand rig (for close-ups): forearm from bottom
HR = empty('handrig')
PH.parent = HR
SKINM = mat('skinC', '#C98B62', 0.55)
SHIRT_C = mat('shirtC', '#B23A3A', 0.7)
sphere('hr_hand', 0.045, SKINM, (0.01, 0.045, -0.06), HR, scale=(1.1, 0.7, 1.3))
sphere('hr_thumb', 0.016, SKINM, (0.047, -0.004, -0.045), HR, scale=(1, 1, 1.8))
for i in range(3):
    sphere('hr_f%d' % i, 0.016, SKINM, (-0.045, 0.004, -0.01-0.028*i), HR, scale=(1, 1, 1.2))
fa = empty('hr_fa', (0.015, 0.03, -0.09), HR); fa.rotation_euler = (R(-55), 0, R(-8))
rbox('hr_arm', 0.085, 0.08, 0.34, 0.035, SKINM, (0, 0, -0.17), fa)
rbox('hr_sleeve', 0.12, 0.115, 0.3, 0.05, SHIRT_C, (0, 0, -0.42), fa)

# ---------------- people
def person(name, shirt, pants, skin, hair, beard=True, apron=False, hairstyle='short'):
    P = {}
    sm = mat('shirt'+name, shirt, 0.75); pm = mat('pants'+name, pants, 0.75)
    km = mat('skin'+name, skin, 0.55); hm = mat('hair'+name, hair, 0.8)
    root = empty(name); P['root'] = root
    hip = empty(name+'_hip', (0, 0, 0.82), root); P['hip'] = hip
    rbox(name+'_torso', 0.46, 0.28, 0.6, 0.09, sm, (0, 0, 0.3), hip)
    if apron:
        rbox(name+'_apron', 0.42, 0.03, 0.78, 0.01, TEAL, (0, -0.145, 0.16), hip)
        rbox(name+'_apronlogo', 0.1, 0.01, 0.1, 0.01, LIME, (0, -0.162, 0.35), hip)
    for side, x in (('L', 0.115), ('R', -0.115)):
        th = empty(name+'_th'+side, (x, 0, 0), hip); P['th'+side] = th
        rbox(name+'_thigh'+side, 0.18, 0.2, 0.44, 0.07, pm, (0, 0, -0.2), th)
        kn = empty(name+'_kn'+side, (0, 0, -0.4), th); P['kn'+side] = kn
        rbox(name+'_shin'+side, 0.17, 0.19, 0.38, 0.07, pm, (0, 0, -0.18), kn)
        rbox(name+'_shoe'+side, 0.2, 0.3, 0.12, 0.05, WHITE, (0, -0.05, -0.37), kn)
    neck = empty(name+'_neck', (0, 0, 0.6), hip); P['neck'] = neck
    cyl(name+'_neckm', 0.07, 0.07, 0.1, km, (0, 0, 0.03), neck)
    head = empty(name+'_head', (0, 0, 0.06), neck); P['head'] = head
    rbox(name+'_headm', 0.42, 0.4, 0.46, 0.15, km, (0, 0, 0.24), head, segs=4)
    if hairstyle == 'short':
        rbox(name+'_hairm', 0.45, 0.43, 0.14, 0.06, hm, (0, 0.015, 0.45), head)
        rbox(name+'_hairb', 0.45, 0.12, 0.3, 0.05, hm, (0, 0.165, 0.33), head)
    elif hairstyle == 'cap':
        rbox(name+'_cap', 0.46, 0.44, 0.15, 0.07, TEAL, (0, 0.01, 0.47), head)
        rbox(name+'_capb', 0.3, 0.18, 0.03, 0.01, TEAL, (0, -0.26, 0.42), head)
    elif hairstyle == 'curly':
        for i in range(9):
            sphere(name+'_c%d' % i, 0.09, hm, (-0.16+0.04*i, 0.03*((i % 3)-1), 0.47+0.02*(i % 2)), head, seg=10)
        rbox(name+'_hairb', 0.45, 0.12, 0.3, 0.05, hm, (0, 0.165, 0.33), head)
    if beard:
        rbox(name+'_beard', 0.44, 0.4, 0.2, 0.1, hm, (0, 0.006, 0.1), head)
    # eyes
    eyes = []
    for sx in (0.09, -0.09):
        w = sphere(name+'_ew%.2f' % sx, 0.048, WHITE, (sx, -0.192, 0.28), head, scale=(1, 0.45, 1.1))
        p = sphere(name+'_ep%.2f' % sx, 0.026, BLACK, (sx, -0.212, 0.275), head)
        rbox(name+'_br%.2f' % sx, 0.09, 0.03, 0.022, 0.008, hm, (sx, -0.205, 0.355), head)
        eyes += [w, p]
    P['eyes'] = eyes
    sphere(name+'_nose', 0.038, km, (0, -0.215, 0.215), head, scale=(1, 0.9, 1))
    P['mouth'] = rbox(name+'_mouth', 0.1, 0.02, 0.026, 0.01, mat('mouth', '#3A1A14', 0.5), (0, -0.212 if not beard else -0.21, 0.135), head)
    for sx in (0.215, -0.215): sphere(name+'_ear%.2f' % sx, 0.05, km, (sx, 0.0, 0.25), head, scale=(0.6, 1, 1))
    for side, x in (('L', 0.3), ('R', -0.3)):
        sh = empty(name+'_sh'+side, (x, 0, 0.52), hip); P['sh'+side] = sh
        rbox(name+'_ua'+side, 0.13, 0.14, 0.32, 0.06, sm, (0, 0, -0.13), sh)
        el = empty(name+'_el'+side, (0, 0, -0.29), sh); P['el'+side] = el
        rbox(name+'_fa'+side, 0.11, 0.12, 0.26, 0.05, km, (0, 0, -0.12), el)
        sphere(name+'_hand'+side, 0.065, km, (0, 0, -0.27), el)
        P['hand'+side] = empty(name+'_hnd'+side, (0, 0, -0.3), el)
    return P

C = person('C', '#B23A3A', '#2B3A55', '#C98B62', '#2A1A12')
B = person('B', '#F2F2EE', '#26303A', '#A8714D', '#1E140E', beard=True, apron=(V != 'clinic'), hairstyle=('cap' if V != 'clinic' else 'short'))
F = person('F', '#E9B949', '#3B3B3B', '#D9A27A', '#3A2618', beard=False, hairstyle='curly')
E1 = person('E1', '#5C7C9C', '#2E2E2E', '#B07850', '#151010', beard=True)
E2 = person('E2', '#7A8F5A', '#3D3020', '#E0B08A', '#4A3020', beard=False, hairstyle='curly')
PEOPLE = [C, B, F, E1, E2]

# ---------------- camera, lights, world
cam_d = D.cameras.new('cam'); cam = D.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
tgt = empty('tgt'); con = cam.constraints.new('TRACK_TO'); con.target = tgt
con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
cam_d.sensor_width = 36
wd = D.worlds.new('w'); sc.world = wd; wd.use_nodes = True
bg = wd.node_tree.nodes['Background']; bg.inputs['Color'].default_value = lin('#1E3B3D'); bg.inputs['Strength'].default_value = 0.6
def area(name, loc, rot, size, energy, col):
    L = D.lights.new(name, 'AREA'); L.size = size; L.energy = energy; L.color = col
    o = D.objects.new(name, L); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
area('Atop', (0, -1, 3.3), (0, 0, 0), 7, 900, (1, 0.9, 0.78))
area('Awin', (4.3, -1, 1.8), (0, R(-90), 0), 4, 500, (0.8, 0.9, 1.0))
area('Afill', (-2, -5, 2.0), (R(70), 0, 0), 4, 250, (1, 0.92, 0.85))
LIGHTS = [o for o in sc.objects if o.type == 'LIGHT']
L0 = {o.name: o.data.energy for o in LIGHTS}

# ---------------- render settings
r = sc.render
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(os.environ.get('SPP', '12')); sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1
sc.cycles.transmission_bounces = 0; sc.cycles.transparent_max_bounces = 2; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.use_adaptive_sampling = True
r.resolution_x = int(os.environ.get('RX', '720')); r.resolution_y = int(os.environ.get('RY', '1280'))
r.fps = 24; r.use_persistent_data = True; r.use_overwrite = False
r.image_settings.file_format = 'PNG'
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except Exception as e:
    print('look fail', e)

# ---------------- shot helpers
ALL = list(sc.objects)
DEF = {o.name: (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in ALL}
def reset():
    cam_d.animation_data_clear()
    for a in list(D.actions): D.actions.remove(a)
    for o in ALL:
        o.animation_data_clear()
        l, rt, s = DEF[o.name]; o.location = l; o.rotation_euler = rt; o.scale = s
    for p in PEOPLE: p['root'].location = (0, 0, -50)
    HR.location = (0, 0, -50); PH.parent = HR; PH.location = (0, 0, 0); PH.rotation_euler = (0, 0, 0)
    PHS.data.materials[0] = SCR['order']
    for o in LIGHTS: o.data.energy = L0[o.name]
    bg.inputs['Strength'].default_value = 0.6
    cam_d.dof.use_dof = False; cam_d.lens = 30
    for m in MATS.values(): m.node_tree.animation_data_clear() if m.node_tree.animation_data else None

def K(o, path, f, v, interp=None):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)
def place(P, x, y, face=0.0):
    P['root'].location = (x, y, 0); P['root'].rotation_euler = (0, 0, face)
def seat(P):
    P['hip'].location = (0, 0.05, 0.53)
    P['thL'].rotation_euler = (R(-88), 0, 0); P['thR'].rotation_euler = (R(-88), 0, 0)
    P['knL'].rotation_euler = (R(88), 0, 0); P['knR'].rotation_euler = (R(88), 0, 0)
def camk(f, loc, at, lens=None):
    K(cam, 'location', f, loc); K(tgt, 'location', f, at)
    if lens: cam_d.lens = lens; cam_d.keyframe_insert('lens', frame=f)
def blink(P, f):
    for e in P['eyes']:
        s = e.scale.copy()
        K(e, 'scale', f-2, s); K(e, 'scale', f, (s[0], s[1], s[2]*0.1)); K(e, 'scale', f+2, s)
def idle(P, n, amp=4, ph=0.0, speed=1.0):
    # gentle head sway
    for f in range(1, n+1, 8):
        a = math.sin(f/10*speed+ph)
        K(P['head'], 'rotation_euler', f, (R(amp*0.5*a), 0, R(amp*math.cos(f/13*speed+ph))))
def talk(P, n, start=1, every=4):
    for f in range(start, n+1, every):
        K(P['mouth'], 'scale', f, (1.0, 1, 2.8 if (f//every) % 2 else 1.0))
def smile(P, f):
    K(P['mouth'], 'scale', f, (1.7, 1, 1.6))

# ---------------- shots
def S0(n):  # wide establishing
    place(C, -1.0, 1.35, R(180)); place(B, -1.0, 2.95); place(E1, -2.2, 1.3, R(180))
    place(F, 2.2, 0.15); seat(F); place(E2, -2.4, -2.85, R(180)); seat(E2)
    idle(B, n); idle(F, n, ph=1); talk(F, n)
    camk(1, (0.7, -5.6, 1.9), (-0.8, 1.6, 1.3), 22); camk(n, (0.5, -4.1, 1.75), (-0.8, 1.8, 1.3), 22)
def S1(n):  # waiting at counter, side
    place(C, -0.6, 1.4, R(180)); place(E1, -1.5, 1.35, R(180)); place(E2, -2.4, 1.45, R(180))
    place(B, -2.0, 2.95, R(160))
    K(B['shR'], 'rotation_euler', 1, (R(-50), 0, 0)); K(B['elR'], 'rotation_euler', 1, (R(-60), 0, 0))
    idle(C, n, 6); idle(E1, n, 5, 2); idle(E2, n, 5, 4)
    K(C['head'], 'rotation_euler', 1, (0, 0, R(-10))); K(C['head'], 'rotation_euler', n, (R(10), 0, R(-25)))
    camk(1, (1.9, -0.2, 1.55), (-1.3, 1.9, 1.3), 26); camk(n, (1.6, 0.2, 1.5), (-1.3, 1.9, 1.3), 26)
def S1b(n):  # close-up bored face + watch
    place(C, -0.6, 1.4, R(180)); place(B, -2.0, 2.95, R(170))
    K(C['shL'], 'rotation_euler', 1, (0, 0, 0)); K(C['elL'], 'rotation_euler', 1, (0, 0, 0))
    K(C['shL'], 'rotation_euler', 12, (R(-60), 0, R(-25))); K(C['elL'], 'rotation_euler', 12, (R(-80), 0, R(20)))
    K(C['head'], 'rotation_euler', 1, (0, 0, R(5))); K(C['head'], 'rotation_euler', 12, (R(18), 0, R(-15)))
    K(C['head'], 'rotation_euler', 26, (R(18), 0, R(-15))); K(C['head'], 'rotation_euler', n, (R(-8), R(8), R(0)))
    K(C['mouth'], 'scale', 1, (0.7, 1, 1)); blink(C, 30)
    for e in C['eyes']: e.scale = (e.scale[0], e.scale[1], e.scale[2]*0.6); e.keyframe_insert('scale', frame=1)
    camk(1, (-0.45, 2.75, 1.8), (-0.6, 1.4, 1.5), 34); camk(n, (-0.47, 2.6, 1.78), (-0.6, 1.4, 1.52), 38)
def S2(n):  # OTS hand with phone approaching QR
    HR.location = (-0.32, 1.45, 1.05); HR.rotation_euler = (R(-10), 0, 0)
    K(HR, 'location', 1, (-0.36, 1.45, 0.95)); K(HR, 'location', 22, (-0.34, 1.72, 1.2)); K(HR, 'location', n, (-0.34, 1.74, 1.21))
    PHS.data.materials[0] = SCR['scan']
    place(B, -1.4, 2.95, 0); idle(B, n)
    camk(1, (-0.2, 1.05, 1.42), (-0.34, 2.0, 1.15), 32); camk(n, (-0.22, 1.15, 1.4), (-0.34, 2.0, 1.17), 34)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = PH; cam_d.dof.aperture_fstop = 4
def S2b(n):  # 3/4 close: phone near QR, chip overlay
    HR.location = (-0.34, 1.74, 1.21); HR.rotation_euler = (R(-10), 0, 0)
    PHS.data.materials[0] = SCR['scan']
    place(B, -1.4, 2.95, 0)
    camk(1, (0.25, 1.35, 1.35), (-0.36, 1.9, 1.2), 40); camk(n, (0.15, 1.45, 1.32), (-0.36, 1.9, 1.2), 44)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = QR; cam_d.dof.aperture_fstop = 5
def S3(n):  # phone screen close-up (order + menu)
    HR.location = (0.0, 0.0, 1.3); HR.rotation_euler = (R(8), 0, R(180))
    place(C, 0, -0.0, 0)  # hidden-ish behind? keep away
    C['root'].location = (0, 0, -50)
    K(HR, 'rotation_euler', 1, (R(8), 0, R(186))); K(HR, 'rotation_euler', n, (R(4), 0, R(178)))
    # phone screen faces -y in rig; rig rotated 180 so screen faces +y -> camera at +y
    camk(1, (0.0, 0.42, 1.34), (0.0, 0.0, 1.3), 40); camk(n, (0.0, 0.34, 1.32), (0.0, 0.0, 1.3), 40)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = PH; cam_d.dof.aperture_fstop = 2.2
def S4(n):  # seated with friend, laughing
    place(C, 2.2, -1.15, R(180)); seat(C); place(F, 2.2, 0.15, 0); seat(F)
    PH.parent = None; PH.location = (2.05, -0.75, 0.785); PH.rotation_euler = (R(-90), 0, R(15))
    PHS.data.materials[0] = SCR['dark']
    for P in (C, F):
        P['shL'].rotation_euler = (R(-50), 0, R(10)); P['shR'].rotation_euler = (R(-50), 0, R(-10))
        P['elL'].rotation_euler = (R(-40), 0, 0); P['elR'].rotation_euler = (R(-40), 0, 0)
    for f in range(1, n+1, 6):
        a = (f//6) % 2
        K(C['head'], 'rotation_euler', f, (R(-12 if a else -4), 0, R(-15)))
        K(F['head'], 'rotation_euler', f, (R(-10 if not a else 0), 0, R(10)))
    smile(C, 1); smile(F, 1); talk(F, n, 1, 5)
    K(F['shR'], 'rotation_euler', 10, (R(-50), 0, R(-10))); K(F['shR'], 'rotation_euler', 22, (R(-100), 0, R(-30))); K(F['shR'], 'rotation_euler', 34, (R(-55), 0, R(-10)))
    camk(1, (4.5, -1.7, 1.65), (2.2, -0.5, 1.0), 24); camk(n, (4.3, -1.8, 1.6), (2.2, -0.5, 1.0), 26)
def S5(n):  # barista taps tablet
    place(B, -1.05, 2.92, 0); idle(B, n, 3)
    K(B['shR'], 'rotation_euler', 1, (R(-20), 0, 0)); K(B['elR'], 'rotation_euler', 1, (R(-30), 0, 0))
    K(B['shR'], 'rotation_euler', 14, (R(-55), 0, R(-15))); K(B['elR'], 'rotation_euler', 14, (R(-45), 0, R(10)))
    K(B['shR'], 'rotation_euler', 19, (R(-48), 0, R(-15))); K(B['elR'], 'rotation_euler', 19, (R(-60), 0, R(10)))
    K(B['shR'], 'rotation_euler', 26, (R(-50), 0, R(-10))); K(B['elR'], 'rotation_euler', 26, (R(-35), 0, 0))
    K(B['head'], 'rotation_euler', 1, (R(25), 0, 0)); smile(B, 22)
    camk(1, (-1.75, 3.35, 1.95), (-1.3, 2.3, 1.12), 36); camk(n, (-1.72, 3.2, 1.88), (-1.3, 2.3, 1.1), 40)
def S5b(n):  # phone on table lights up
    place(C, 2.2, -1.15, R(180)); seat(C); place(F, 2.2, 0.15, 0); seat(F)
    PH.parent = None; PH.location = (2.3, -0.55, 0.785); PH.rotation_euler = (R(-90), 0, R(160))
    PHS.data.materials[0] = SCR['lock']
    for P in (C, F):
        P['shL'].rotation_euler = (R(-50), 0, R(10)); P['shR'].rotation_euler = (R(-50), 0, R(-10))
        P['elL'].rotation_euler = (R(-40), 0, 0); P['elR'].rotation_euler = (R(-40), 0, 0)
    K(C['head'], 'rotation_euler', 1, (0, 0, R(-20))); K(C['head'], 'rotation_euler', 12, (0, 0, R(-20)))
    K(C['head'], 'rotation_euler', 20, (R(30), 0, R(5)))
    K(C['mouth'], 'scale', 14, (1, 1, 1)); K(C['mouth'], 'scale', 22, (1.6, 1, 2.2))
    camk(1, (2.47, -0.18, 1.06), (2.26, -0.78, 0.88), 30); camk(n, (2.45, -0.22, 1.03), (2.26, -0.78, 0.88), 33)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = PH; cam_d.dof.aperture_fstop = 3.2
def S6(n):  # takes coffee
    place(C, -0.6, 1.45, R(180)); place(B, -0.6, 2.92, 0)
    CUP.location = (-0.6, 2.55, 1.2)
    K(B['shR'], 'rotation_euler', 1, (R(-70), 0, R(-15))); K(B['elR'], 'rotation_euler', 1, (R(-20), 0, R(5)))
    K(CUP, 'location', 1, (-0.66, 2.35, 1.12)); K(CUP, 'location', 18, (-0.62, 2.0, 1.12)); K(CUP, 'location', 30, (-0.62, 1.98, 1.12))
    K(CUP, 'location', 44, (-0.66, 1.75, 1.3)); K(CUP, 'location', n, (-0.66, 1.72, 1.32))
    K(B['shR'], 'rotation_euler', 18, (R(-85), 0, R(-15))); K(B['shR'], 'rotation_euler', 32, (R(-30), 0, 0))
    K(C['shL'], 'rotation_euler', 18, (R(-20), 0, 0)); K(C['shL'], 'rotation_euler', 30, (R(-75), 0, R(-15)))
    K(C['elL'], 'rotation_euler', 30, (R(-20), 0, R(10))); K(C['shL'], 'rotation_euler', 44, (R(-55), 0, R(-25))); K(C['elL'], 'rotation_euler', 44, (R(-70), 0, R(10)))
    smile(C, 1); smile(B, 1); K(C['head'], 'rotation_euler', 1, (R(5), 0, 0)); K(C['head'], 'rotation_euler', n, (R(-5), 0, R(-8)))
    talk(B, 20, 1, 5)
    camk(1, (1.7, 0.9, 1.65), (-0.6, 2.15, 1.35), 26); camk(n, (1.5, 1.05, 1.62), (-0.6, 2.15, 1.35), 28)
def S7(n):  # Google review close-up
    HR.location = (0.0, -5.6, 1.3); HR.rotation_euler = (R(8), 0, R(180))
    PHS.data.materials[0] = SCR['rev']
    K(HR, 'rotation_euler', 1, (R(6), 0, R(176))); K(HR, 'rotation_euler', n, (R(4), 0, R(182)))
    camk(1, (0.0, -5.2, 1.36), (0.0, -5.6, 1.3), 40); camk(n, (0.0, -5.27, 1.34), (0.0, -5.6, 1.3), 40)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = PH; cam_d.dof.aperture_fstop = 2.2
def S8(n):  # dark, secret
    for o in LIGHTS: o.data.energy = L0[o.name]*0.08
    bg.inputs['Strength'].default_value = 0.05
    sp = D.objects.get('spot')
    sp.data.energy = 120
    camk(1, (0.35, 1.0, 1.45), (-0.35, 2.0, 1.2), 40); camk(n, (0.15, 1.3, 1.38), (-0.35, 2.0, 1.2), 46)
spd = D.lights.new('spot', 'SPOT'); spd.energy = 0; spd.spot_size = R(30); spd.color = (1, 0.95, 0.85)
spo = D.objects.new('spot', spd); sc.collection.objects.link(spo); spo.location = (-0.35, 1.4, 2.6)
spc = spo.constraints.new('TRACK_TO'); spc.target = D.objects['QRstand']; spc.track_axis = 'TRACK_NEGATIVE_Z'; spc.up_axis = 'UP_Y'
ALL.append(spo); DEF['spot'] = (spo.location.copy(), spo.rotation_euler.copy(), spo.scale.copy())
_reset0 = reset
def reset():
    _reset0(); D.objects['spot'].data.energy = 0

if V == 'clinic':
    _S0 = S0
    def S0(n):
        _S0(n); place(E2, -3.7, -1.2, R(90)); seat(E2); place(E1, -3.7, -0.5, R(90)); seat(E1); place(C, -1.0, 1.35, R(180))
    def S1(n):
        for P, y, ph in ((C, -1.2, 0), (E1, -0.5, 2), (E2, -1.9, 4)):
            place(P, -3.7, y, R(90)); seat(P); idle(P, n, 6, ph)
            P['shL'].rotation_euler = (R(-30), 0, R(10)); P['shR'].rotation_euler = (R(-30), 0, R(-10))
            P['elL'].rotation_euler = (R(-50), 0, 0); P['elR'].rotation_euler = (R(-50), 0, 0)
        place(B, -1.6, 2.95, 0)
        K(C['head'], 'rotation_euler', 1, (R(10), 0, 0)); K(C['head'], 'rotation_euler', n, (R(15), R(10), R(-10)))
        camk(1, (-1.1, -2.6, 1.6), (-3.6, -0.9, 1.05), 28); camk(n, (-1.3, -2.3, 1.55), (-3.6, -0.9, 1.05), 30)
    def S1b(n):
        place(C, -3.7, -1.2, R(90)); seat(C); place(E1, -3.7, -0.5, R(90)); seat(E1)
        C['shR'].rotation_euler = (R(-30), 0, R(-10)); C['elR'].rotation_euler = (R(-50), 0, 0)
        K(C['shL'], 'rotation_euler', 1, (R(-30), 0, R(10))); K(C['elL'], 'rotation_euler', 1, (R(-50), 0, 0))
        K(C['shL'], 'rotation_euler', 12, (R(-70), 0, R(-25))); K(C['elL'], 'rotation_euler', 12, (R(-80), 0, R(20)))
        K(C['head'], 'rotation_euler', 1, (0, 0, R(5))); K(C['head'], 'rotation_euler', 12, (R(18), 0, R(-15)))
        K(C['head'], 'rotation_euler', 26, (R(18), 0, R(-15))); K(C['head'], 'rotation_euler', n, (R(-8), R(8), 0))
        K(C['mouth'], 'scale', 1, (0.7, 1, 1)); blink(C, 30)
        for e in C['eyes']: e.scale = (e.scale[0], e.scale[1], e.scale[2]*0.6); e.keyframe_insert('scale', frame=1)
        camk(1, (-2.45, -1.15, 1.5), (-3.7, -1.15, 1.3), 30); camk(n, (-2.6, -1.15, 1.48), (-3.7, -1.15, 1.32), 34)

# ======== NEW: microphone prop + new shots
MIC = empty('mic', (-2.1, 2.42, 1.06))
cyl('mic_base', 0.07, 0.08, 0.025, DARK, (0, 0, 0.0125), MIC)
mp_ = empty('mic_pole', (0, 0, 0.02), MIC); mp_.rotation_euler = (R(-22), 0, 0)
cyl('mic_rod', 0.009, 0.009, 0.48, STEEL, (0, 0, 0.24), mp_, seg=10)
cyl('mic_head', 0.05, 0.035, 0.16, BLACK, (0, 0, 0.52), mp_, seg=20)
sphere('mic_grille', 0.05, mat('grille', '#3A3A3A', 0.35, metal=0.6), (0, 0, 0.6), mp_, seg=16)
MICLED_ON = mat('micledon', '#D6FF00', 0.4, emit=6.0); MICLED_OFF = mat('micledoff', '#E0342B', 0.4, emit=5.0)
MICLED = sphere('mic_led', 0.012, MICLED_ON, (0, -0.07, 0.02), MIC, seg=10)
spd2 = D.lights.new('spot2', 'SPOT'); spd2.energy = 0; spd2.spot_size = R(26); spd2.color = (1, 0.95, 0.85)
spo2 = D.objects.new('spot2', spd2); sc.collection.objects.link(spo2); spo2.location = (-1.7, 1.7, 2.7)
spc2 = spo2.constraints.new('TRACK_TO'); spc2.target = MIC; spc2.track_axis = 'TRACK_NEGATIVE_Z'; spc2.up_axis = 'UP_Y'
ALL.extend([o for o in sc.objects if o.name.startswith('mic') or o.name == 'spot2'])
for o in sc.objects:
    if o.name not in DEF: DEF[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
_reset1 = reset
def reset():
    _reset1(); D.objects['spot2'].data.energy = 0; MICLED.data.materials[0] = MICLED_ON
    MIC.location = DEF['mic'][0] if V != 'clinic' else (0, 0, -50)
def hide_mic(): MIC.location = (0, 0, -50)
def MIC_ON(n):  # barista shouting into mic
    place(B, -2.1, 2.95, 0); idle(B, n, 3)
    talk(B, n, 1, 3); K(B['head'], 'rotation_euler', 1, (R(-6), 0, 0))
    K(B['shR'], 'rotation_euler', 1, (R(-60), 0, R(-10))); K(B['elR'], 'rotation_euler', 1, (R(-70), 0, R(20)))
    for k in range(1, n+1, 6):
        K(B['eyes'][1], 'scale', k, (1.0, 1, 1.0))
    camk(1, (-1.55, 1.25, 1.62), (-2.1, 2.7, 1.55), 34); camk(n, (-1.65, 1.45, 1.62), (-2.1, 2.7, 1.55), 40)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = MIC; cam_d.dof.aperture_fstop = 4
def MIC_OFF(n):  # dark, spot on dead mic
    for o in LIGHTS: o.data.energy = L0[o.name]*0.08
    bg.inputs['Strength'].default_value = 0.05
    D.objects['spot2'].data.energy = 140; MICLED.data.materials[0] = MICLED_OFF
    camk(1, (-1.5, 1.2, 1.55), (-2.1, 2.55, 1.35), 32); camk(n, (-1.6, 1.4, 1.52), (-2.1, 2.55, 1.37), 38)
def S0E(n):  # wide: empty counter, everyone seated, calm
    place(B, -1.0, 2.95); idle(B, n); smile(B, 1)
    place(F, 2.2, 0.15); seat(F); place(C, 2.2, -1.15, R(180)); seat(C)
    place(E2, -2.4, -2.85, R(180)); seat(E2); place(E1, 2.2, -2.95, 0); seat(E1)
    idle(F, n, ph=1); talk(F, n); smile(C, 1); smile(E1, 1)
    camk(1, (-1.6, -5.4, 2.3), (0.4, 0.4, 0.95), 19); camk(n, (-1.4, -4.6, 2.15), (0.4, 0.6, 0.95), 19)
def S1M(n):  # three customers at counter (all Mohammad)
    S1(n)
def MOH_TURN(n):  # barista calls, all three step + raise hand
    place(B, -1.5, 2.95, R(10)); talk(B, min(n, 30), 1, 3)
    K(B['shR'], 'rotation_euler', 1, (R(-40), 0, 0)); K(B['elR'], 'rotation_euler', 1, (R(-60), 0, 0))
    base = [(C, -0.6, 1.4), (E1, -1.5, 1.35), (E2, -2.4, 1.45)]
    for j, (P, x, y) in enumerate(base):
        P['root'].rotation_euler = (0, 0, R(180))
        K(P['root'], 'location', 1, (x, y, 0)); K(P['root'], 'location', 12+j, (x, y+0.18, 0))
        K(P['shR'], 'rotation_euler', 1, (0, 0, 0)); K(P['shR'], 'rotation_euler', 12+j, (R(-165), 0, 0))
        K(P['head'], 'rotation_euler', 1, (0, 0, 0)); K(P['head'], 'rotation_euler', 14+j, (R(-10), 0, 0))
        if n > 34:
            K(P['shR'], 'rotation_euler', 30, (R(-165), 0, 0)); K(P['shR'], 'rotation_euler', 40, (R(-30), 0, 0))
            look = [R(-35), R(35), R(35)][j] if j != 1 else R(-35)
            K(P['head'], 'rotation_euler', 30, (R(-10), 0, 0)); K(P['head'], 'rotation_euler', 38, (0, 0, look))
        smile(P, 1)
    camk(1, (0.3, 3.55, 2.2), (-1.5, 1.3, 1.25), 20); camk(n, (0.2, 3.4, 2.15), (-1.5, 1.3, 1.27), 21)

def EMPTY_T(n):  # empty table, morning
    place(B, -1.0, 2.95); idle(B, n)
    CUP.location = (2.05, -0.55, 0.78)
    camk(1, (3.9, -2.3, 1.45), (2.2, -0.45, 0.75), 30); camk(n, (3.6, -2.0, 1.35), (2.2, -0.45, 0.75), 34)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = D.objects['t1_top']; cam_d.dof.aperture_fstop = 3.5
def COLD(n):  # forgotten cup on counter
    for o in LIGHTS: o.data.energy = L0[o.name]*0.55
    CUP.location = (-0.6, 2.0, 1.06); place(B, -2.3, 2.95, R(20)); idle(B, n)
    camk(1, (-0.35, 1.45, 1.2), (-0.6, 2.0, 1.13), 42); camk(n, (-0.4, 1.55, 1.18), (-0.6, 2.0, 1.13), 50)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = CUP; cam_d.dof.aperture_fstop = 2.4
def B_CALL(n):  # barista shouting with hands cupped
    hide_mic(); place(B, -1.5, 2.95, 0); talk(B, n, 1, 3)
    for sd, zz in (('R', -25), ('L', 25)):
        K(B['sh'+sd], 'rotation_euler', 1, (R(-75), 0, R(zz*2.2))); K(B['el'+sd], 'rotation_euler', 1, (R(-95), 0, 0))
    for f in range(1, n+1, 10):
        K(B['head'], 'rotation_euler', f, (R(-8 if (f//10) % 2 else -2), 0, R(6 if (f//10) % 2 else -6)))
    camk(1, (-0.95, 1.35, 1.65), (-1.5, 2.7, 1.62), 30); camk(n, (-1.05, 1.55, 1.65), (-1.5, 2.7, 1.62), 36)

SHOTS = {'S0': S0, 'S1': S1, 'S1b': S1b, 'S2': S2, 'S2b': S2b, 'S3': S3, 'S4': S4, 'S5': S5, 'S5b': S5b, 'S6': S6, 'S7': S7, 'S8': S8, 'MIC_ON': MIC_ON, 'MIC_OFF': MIC_OFF, 'S0E': S0E, 'S1M': S1M, 'MOH_TURN': MOH_TURN, 'EMPTY_T': EMPTY_T, 'COLD': COLD, 'B_CALL': B_CALL}


# ======== NEW (10 ways reel): counter bell, pager, TV, walk
BELL = empty('bell', (-0.75, 2.3, 1.06))
cyl('bell_base', 0.075, 0.08, 0.02, DARK, (0, 0, 0.01), BELL)
sphere('bell_dome', 0.065, mat('gold', '#D9B44A', 0.25, metal=0.9), (0, 0, 0.02), BELL, scale=(1, 1, 0.85))
cyl('bell_btn', 0.01, 0.01, 0.03, mat('gold', '#D9B44A'), (0, 0, 0.085), BELL, seg=10)
PG = empty('pager', (2.05, -0.62, 0.78))
cyl('pg_body', 0.085, 0.085, 0.03, DARK, (0, 0, 0.015), PG, seg=28)
PGON = mat('pgon', '#FF3B2F', 0.4, emit=9.0); PGOFF = mat('pgoff', '#4A1210', 0.5)
pg_leds = []
for i in range(8):
    a = i*math.pi/4
    pg_leds.append(sphere('pg_led%d' % i, 0.014, PGON, (0.066*math.cos(a), 0.066*math.sin(a), 0.033), PG, seg=8))
rbox('pg_top', 0.09, 0.09, 0.004, 0.002, mat('pgtop', '#2A2A2A', 0.3), (0, 0, 0.031), PG)
TV = empty('tv', (-0.45, 2.05, 2.45))
rbox('tv_body', 0.92, 0.05, 0.54, 0.02, BLACK, (0, 0, 0), TV)
TVS = plane('tv_scr', 0.86, 0.48, imgmat('tvm', '/tmp/lk/tex/tv1.png', emit=1.4), (0, -0.027, 0), (0, 0, 0), TV)
cyl('tv_rod', 0.01, 0.01, 1.0, DARK, (0, 0.0, 0.75), TV, seg=8)
for nm in ('bell', 'pager', 'tv'):
    pass
for o in sc.objects:
    if o.name not in DEF: DEF[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()); ALL.append(o)
_reset2 = reset
def reset():
    _reset2()
    for o in pg_leds:
        o.animation_data_clear(); o.hide_render = False
def BELL_S(n):  # barista slaps counter bell, customers waiting
    BELL.location = DEF['bell'][0]; QR.location = (0, 0, -50)
    hide_mic(); place(B, -0.95, 2.95, R(-8)); idle(B, n, 3); talk(B, n, 6, 5)
    place(C, -0.2, 1.45, R(180)); place(E1, -1.5, 1.4, R(180)); idle(E1, n, 5, 2)
    for k, f0 in enumerate(range(1, n, 12)):
        K(B['shR'], 'rotation_euler', f0, (R(-75), 0, R(30))); K(B['elR'], 'rotation_euler', f0, (R(-55), 0, 0))
        K(B['shR'], 'rotation_euler', f0+4, (R(-48), 0, R(30))); K(B['elR'], 'rotation_euler', f0+4, (R(-40), 0, 0))
        K(D.objects['bell_btn'], 'location', f0+3, (0, 0, 0.085)); K(D.objects['bell_btn'], 'location', f0+4, (0, 0, 0.075)); K(D.objects['bell_btn'], 'location', f0+7, (0, 0, 0.085))
    camk(1, (-0.35, 1.7, 1.38), (-0.85, 2.55, 1.35), 30); camk(n, (-0.4, 1.8, 1.36), (-0.85, 2.55, 1.35), 34)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = BELL; cam_d.dof.aperture_fstop = 4
def PAGER_S(n):  # pager buzzing on table
    hide_mic(); place(C, 2.2, -1.15, R(180)); seat(C); place(F, 2.2, 0.15, 0); seat(F)
    for P in (C, F):
        P['shL'].rotation_euler = (R(-50), 0, R(10)); P['shR'].rotation_euler = (R(-50), 0, R(-10))
        P['elL'].rotation_euler = (R(-40), 0, 0); P['elR'].rotation_euler = (R(-40), 0, 0)
    PG.location = DEF['pager'][0]; base = Vector(PG.location)
    for f in range(1, n+1, 2):
        j = 0.006 if (f//2) % 2 else -0.006
        K(PG, 'location', f, base+Vector((j, -j*0.5, 0))); K(PG, 'rotation_euler', f, (0, 0, R(4 if (f//2) % 2 else -4)))
    for f in range(1, n+1, 4):
        for o in pg_leds:
            o.hide_render = bool((f//4) % 2); o.keyframe_insert('hide_render', frame=f)
    K(C['head'], 'rotation_euler', 1, (R(25), 0, R(-10))); K(C['mouth'], 'scale', 1, (0.7, 1, 1)); talk(F, n, 1, 5)
    camk(1, (2.62, -0.35, 1.02), (2.05, -0.64, 0.8), 32); camk(n, (2.58, -0.4, 1.0), (2.05, -0.63, 0.8), 36)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = PG; cam_d.dof.aperture_fstop = 3.2
def TV_S(n):  # customers staring up at numbers screen
    TV.location = DEF['tv'][0]
    hide_mic(); place(B, -1.6, 2.95, 0); idle(B, n)
    for P, x, y, ph in ((C, -0.5, 1.2, 0), (E1, -1.3, 1.0, 2), (E2, 0.3, 1.05, 4)):
        place(P, x, y, R(180)); idle(P, n, 3, ph)
        K(P['head'], 'rotation_euler', 1, (R(-22), 0, 0))
    camk(1, (1.5, 0.2, 1.75), (-0.5, 1.6, 1.85), 22); camk(n, (1.35, 0.35, 1.75), (-0.5, 1.65, 1.9), 23)
def WALK_S(n):  # barista walks between tables holding cup, looking around
    hide_mic(); place(F, 2.2, 0.15); seat(F); place(C, 2.2, -1.15, R(180)); seat(C)
    place(E2, -2.4, -2.85, R(180)); seat(E2)
    B['root'].rotation_euler = (0, 0, R(0))
    K(B['root'], 'location', 1, (0.7, 1.2, 0)); K(B['root'], 'location', n, (0.85, -1.4, 0))
    for f in range(1, n+1, 6):
        s = 1 if (f//6) % 2 else -1
        K(B['thL'], 'rotation_euler', f, (R(25*s), 0, 0)); K(B['thR'], 'rotation_euler', f, (R(-25*s), 0, 0))
        K(B['shL'], 'rotation_euler', f, (R(-20*s), 0, 0))
    K(B['shR'], 'rotation_euler', 1, (R(-70), 0, 0)); K(B['elR'], 'rotation_euler', 1, (R(-30), 0, 0))
    for f in range(1, n+1, 14):
        K(B['head'], 'rotation_euler', f, (0, 0, R(40 if (f//14) % 2 else -40)))
    talk(B, n, 1, 4)
    CUP.parent = B['handR']; CUP.location = (0, 0, -0.03); CUP.rotation_euler = (R(70), 0, 0)
    camk(1, (0.2, -3.4, 1.6), (0.75, 0.6, 1.3), 28); camk(n, (0.1, -3.6, 1.55), (0.85, -0.9, 1.3), 28)
_reset3 = reset
def reset():
    _reset3(); CUP.parent = None
    for o in (TV, BELL, PG): o.location = (0, 0, -50)
SHOTS.update({'BELL_S': BELL_S, 'PAGER_S': PAGER_S, 'TV_S': TV_S, 'WALK_S': WALK_S})
# hide new props in old shots where not wanted? (bell/tv stay as decor; pager only on table t1)

# ================= 7-STYLES additions =================
STYLE = os.environ.get('STYLE', 'feature')
TINY = (0.001, 0.001, 0.001)
def hidden(o): o.scale = TINY; return o
# --- earbuds for C, E1, E2, F
BUDS = {}
for P, nm in ((C, 'C'), (E1, 'E1'), (E2, 'E2'), (F, 'F')):
    e = empty(nm+'_buds', (0, 0, 0), P['head'])
    for sx in (0.235, -0.235):
        sphere(nm+'_bud%.2f' % sx, 0.042, mat('bud', '#FAFAFA', 0.25), (sx*1.02, -0.03, 0.26), e, seg=14)
        cyl(nm+'_stem%.2f' % sx, 0.017, 0.015, 0.11, mat('bud', '#FAFAFA'), (sx*1.04, -0.05, 0.19), e, rot=(R(12), 0, 0), seg=10)
    hidden(e); BUDS[nm] = e
# --- helmets + delivery bags (drivers)
HELM = {}
for P, nm, col in ((C, 'C', '#E8572A'), (E1, 'E1', '#2A8FE8'), (E2, 'E2', '#E8C02A')):
    e = empty(nm+'_helm', (0, 0, 0), P['head'])
    sphere(nm+'_hshell', 0.28, mat('helm'+nm, col, 0.35), (0, 0.02, 0.3), e, scale=(1, 1.05, 1.0), seg=24)
    rbox(nm+'_visor', 0.34, 0.04, 0.16, 0.03, mat('visor', '#15191C', 0.1, metal=0.3), (0, -0.25, 0.27), e)
    b = empty(nm+'_bagE', (0, 0, 0), P['hip'])
    rbox(nm+'_bag', 0.46, 0.34, 0.46, 0.04, mat('bag'+nm, col, 0.6), (0, 0.32, 0.36), b)
    rbox(nm+'_bagl', 0.2, 0.01, 0.2, 0.01, WHITE, (0, 0.495, 0.4), b)
    hidden(e); hidden(b); HELM[nm] = (e, b)
# --- detective hat + coat (on E1)
DHAT = empty('dhat', (0, 0, 0), E1['head'])
cyl('dhat_brim', 0.34, 0.34, 0.025, mat('hatm', '#3B2E22', 0.7), (0, 0.0, 0.47), DHAT, seg=28)
cyl('dhat_top', 0.22, 0.2, 0.2, mat('hatm', '#3B2E22'), (0, 0.0, 0.58), DHAT, seg=24)
cyl('dhat_band', 0.225, 0.225, 0.05, BLACK, (0, 0, 0.51), DHAT, seg=24)
hidden(DHAT)
# --- hijab for F (mom)
HJ = mat('hijab', '#B85C7A', 0.8)
hj = empty('F_hijab', (0, 0, 0), F['head'])
rbox('F_hj_back', 0.5, 0.34, 0.6, 0.16, HJ, (0, 0.08, 0.26), hj, segs=4)
rbox('F_hj_top', 0.5, 0.46, 0.16, 0.07, HJ, (0, 0.0, 0.48), hj, segs=4)
rbox('F_hj_chin', 0.5, 0.44, 0.14, 0.06, HJ, (0, 0.02, 0.0), hj, segs=4)
rbox('F_hj_drape', 0.56, 0.4, 0.26, 0.1, HJ, (0, 0.05, -0.12), hj, segs=4)
for o in sc.objects:
    if o.name.startswith('F_c') and o.type == 'MESH': o.scale = (0.001, 0.001, 0.001)
F['mouth'].scale = (0.6, 1, 1)
for o in sc.objects:
    if (o.name.startswith('F_c') and o.type == 'MESH') or o.name == 'F_mouth':
        if o.name in DEF: DEF[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy())
F['mouth'].data.materials[0] = mat('lips', '#B5454F', 0.5)
# --- stroller + baby
STR = empty('stroller', (0, 0, -50))
SM = mat('strm', '#7FB8B0', 0.6)
rbox('str_body', 0.42, 0.75, 0.32, 0.1, SM, (0, 0, 0.55), STR)
sphere('str_hood', 0.3, SM, (0, 0.22, 0.68), STR, scale=(0.72, 0.6, 0.65), seg=20)
for dx in (-0.2, 0.2):
    for dy in (-0.28, 0.28):
        cyl('str_w%.1f%.1f' % (dx, dy), 0.11, 0.11, 0.04, DARK, (dx, dy, 0.11), STR, rot=(0, R(90), 0), seg=20)
    cyl('str_rail%.1f' % dx, 0.012, 0.012, 0.6, STEEL, (dx, -0.48, 0.7), STR, rot=(R(-35), 0, 0), seg=8)
cyl('str_handle', 0.018, 0.018, 0.44, DARK, (0, -0.65, 0.95), STR, rot=(0, R(90), 0), seg=8)
BABY = empty('baby', (0, -0.05, 0.77), STR)
BSK = mat('babysk', '#E8B996', 0.55)
sphere('baby_head', 0.12, BSK, (0, 0, 0.0), BABY, seg=20)
rbox('baby_blanket', 0.34, 0.4, 0.08, 0.04, mat('blank', '#F4D3E0', 0.8), (0, -0.25, -0.13), BABY)
BEYE = [rbox('baby_eye%d' % i, 0.035, 0.01, 0.008, 0.003, BLACK, (sx, -0.115, 0.02), BABY) for i, sx in enumerate((0.045, -0.045))]
BMOUTH = rbox('baby_mouth', 0.03, 0.01, 0.012, 0.004, mat('mouth', '#3A1A14'), (0, -0.118, -0.035), BABY)
# --- terrace set at X0
X0 = 30.0
TER = empty('terrace', (X0, 0, 0))
rbox('ter_ground', 14, 14, 0.02, 0, mat('stone', '#CDBFA6', 0.85), (0, 0, -0.01), TER)
for i in range(-6, 7):
    rbox('ter_gl%d' % i, 12, 0.02, 0.004, 0, mat('grout', '#B3A58C', 0.9), (0, i*0.9, 0.002), TER)
rbox('ter_facade', 12, 0.3, 4.0, 0.02, mat('facade', '#0E5654', 0.7), (0, 3.0, 2.0), TER)
rbox('ter_win', 2.6, 0.32, 1.8, 0.03, mat('winw', '#F4E7C9', 0.4, emit=1.2), (-2.2, 3.0, 1.6), TER)
rbox('ter_door', 1.2, 0.32, 2.3, 0.03, mat('door', '#5E3B26', 0.6), (0.6, 3.0, 1.15), TER)
plane('ter_sign', 2.4, 0.6, imgmat('signm2', TEX+'sign.png', emit=0.6), (-0.6, 2.84, 3.2), (0, 0, 0), TER)
cyl('ter_pole', 0.03, 0.03, 2.3, STEEL, (2.0, -0.6, 1.15), TER, seg=10)
cyl('ter_umb', 1.5, 0.02, 0.55, mat('umb', '#D6FF00', 0.6), (2.0, -0.6, 2.45), TER, seg=10)
for nm, x, y in (('tt1', 2.0, -0.6), ('tt2', -2.0, -1.2)):
    cyl(nm+'_top', 0.48, 0.48, 0.05, WOODL, (X0+x, y, 0.75), seg=32); cyl(nm+'_leg', 0.04, 0.04, 0.72, DARK, (X0+x, y, 0.37))
    chair(nm+'a', X0+x, y-0.65, R(180)); chair(nm+'b', X0+x, y+0.65, 0)
for i, (x, y) in enumerate([(-4.5, 2.2), (4.2, 2.2), (4.5, -3.0)]):
    cyl('tpot%d' % i, 0.25, 0.2, 0.45, POT, (X0+x, y, 0.22)); sphere('tpl%d' % i, 0.45, GREEN, (X0+x, y, 0.85), scale=(1, 1, 1.15), seg=12)
NEWS = rbox('newspaper', 0.38, 0.02, 0.28, 0.005, mat('news', '#EDE6D6', 0.8), (0, 0, -50))
SUN = D.lights.new('sun', 'SUN'); SUN.energy = 0; SUN.angle = R(3); SUN.color = (1, 0.95, 0.85)
SUNO = D.objects.new('sun', SUN); sc.collection.objects.link(SUNO); SUNO.rotation_euler = (R(50), R(10), R(-35))
for o in sc.objects:
    if o.name not in DEF: DEF[o.name] = (o.location.copy(), o.rotation_euler.copy(), o.scale.copy()); ALL.append(o)
_reset4 = reset
def reset():
    _reset4(); SUN.energy = 0; NEWS.parent = None; NEWS.location = (0, 0, -50)
    STR.location = (0, 0, -50); STR.rotation_euler = (0, 0, 0)
    BMOUTH.scale = (1, 1, 1); [setattr(e, 'scale', (1, 1, 1)) for e in BEYE]
def show(o): o.scale = (1, 1, 1)
def outdoor():
    SUN.energy = 2.6; bg.inputs['Color'].default_value = lin('#8FC8E8'); bg.inputs['Strength'].default_value = 0.45
    for o in LIGHTS: o.data.energy = 0
_reset5 = reset
def reset():
    _reset5(); bg.inputs['Color'].default_value = lin('#1E3B3D')

# ---------- new shots
def T_HEAD(n, P=None):  # close-up face of C (generic), slow push
    P = P or C
    place(P, -0.6, 1.4, R(180)); place(B, -2.0, 2.95, R(170)); idle(P, n, 3); blink(P, n//2)
    camk(1, (-0.5, 2.55, 1.75), (-0.6, 1.4, 1.62), 40); camk(n, (-0.52, 2.4, 1.74), (-0.6, 1.4, 1.62), 46)
def BUDS_CU(n):  # close-up of customer with earbuds, side-ish
    show(BUDS['C']); T_HEAD(n)
    camk(1, (0.35, 2.1, 1.74), (-0.6, 1.4, 1.64), 40); camk(n, (0.25, 2.0, 1.73), (-0.6, 1.4, 1.64), 46)
def BUDS_ROOM(n):  # seated customers: earbuds / phone call / chatting
    S0E(n); show(BUDS['C']); show(BUDS['E2'])
    K(E1['shR'], 'rotation_euler', 1, (R(-150), 0, R(-30))); K(E1['elR'], 'rotation_euler', 1, (R(-120), 0, 0)); talk(E1, n, 1, 4)
    camk(1, (3.9, -4.6, 1.9), (1.4, -1.2, 0.95), 26); camk(n, (3.6, -4.3, 1.85), (1.2, -1.0, 0.95), 26)
def DRIVERS(n):  # 3 drivers crowd counter
    for nm in ('C', 'E1', 'E2'): show(HELM[nm][0]); show(HELM[nm][1])
    S1(n)
    camk(1, (1.3, -1.6, 1.7), (-1.3, 1.6, 1.3), 24); camk(n, (1.0, -1.2, 1.65), (-1.3, 1.7, 1.3), 26)
def DRV_ASK(n):  # barista answering, drivers raise hands
    for nm in ('C', 'E1', 'E2'): show(HELM[nm][0]); show(HELM[nm][1])
    MOH_TURN(n); hide_mic()
def DRV_BLOCK(n):  # seated customer looks at crowded counter
    for nm in ('C', 'E1', 'E2'): show(HELM[nm][0]); show(HELM[nm][1])
    place(C, -0.6, 1.4, R(180)); place(E1, -1.5, 1.35, R(180)); place(E2, -2.4, 1.45, R(180))
    place(F, 2.2, 0.15, R(90)); seat(F); idle(F, n, 4)
    K(F['head'], 'rotation_euler', 1, (0, 0, R(30))); K(F['mouth'], 'scale', 1, (0.7, 1, 1))
    camk(1, (3.4, 0.9, 1.35), (-1.0, 1.4, 1.2), 30); camk(n, (3.3, 0.7, 1.32), (-1.0, 1.4, 1.2), 32)
def DRV_SCAN(n):  # helmeted hand-phone at QR (reuse S2b) + driver behind
    show(HELM['C'][0]); show(HELM['C'][1]); S2b(n)
def DRV_OUT(n):  # counter empty, drivers seated far waiting calmly
    S0E(n)
    for nm, P in (('E1', E1),): show(HELM[nm][0]); show(HELM[nm][1])
def MOM_SIT(n, cry=False):
    place(F, 2.2, 0.15, 0); seat(F); idle(F, n, 3)
    STR.location = (1.45, -0.15, 0); STR.rotation_euler = (0, 0, R(-90))
    F['shL'].rotation_euler = (R(-50), 0, R(10)); F['elL'].rotation_euler = (R(-40), 0, 0)
    place(B, -1.0, 2.95); idle(B, n)
def MOM_WIDE(n):
    MOM_SIT(n); smile(F, 1)
    camk(1, (3.9, -2.2, 1.6), (1.8, -0.1, 0.8), 28); camk(n, (3.6, -1.9, 1.5), (1.8, -0.1, 0.8), 30)
def BABY_CU(n, cry=False):
    MOM_SIT(n)
    if cry:
        K(BMOUTH, 'scale', 1, (1, 1, 1)); 
        for f in range(3, n+1, 5): K(BMOUTH, 'scale', f, (2.4, 1, 5.5 if (f//5) % 2 else 3.5))
        for e in BEYE: e.scale = (1, 1, 2.2); e.keyframe_insert('scale', frame=1)
        K(F['head'], 'rotation_euler', 1, (R(10), 0, R(-40))); K(F['mouth'], 'scale', 1, (0.8, 1, 2.0))
        for f in range(1, n+1, 4): K(BABY, 'rotation_euler', f, (0, R(6 if (f//4) % 2 else -6), 0))
    else:
        for f in range(1, n+1, 20): K(BABY, 'location', f, (0, -0.05, 0.77 + (0.006 if (f//20) % 2 else 0)))
    camk(1, (0.25, -0.35, 1.25), (1.4, -0.1, 0.72), 34); camk(n, (0.35, -0.32, 1.2), (1.4, -0.1, 0.72), 38)
    cam_d.dof.use_dof = True; cam_d.dof.focus_object = BABY; cam_d.dof.aperture_fstop = 3
def BABY_CRY(n): BABY_CU(n, True)
def MOM_LEAVE(n):
    place(F, 0, 0, 0)
    K(F['root'], 'location', 1, (1.6, -0.6, 0)); K(F['root'], 'location', n, (1.6, -3.4, 0))
    K(STR, 'location', 1, (1.6, -1.25, 0)); K(STR, 'location', n, (1.6, -4.05, 0))
    STR.rotation_euler = (0, 0, R(180))
    for f in range(1, n+1, 6):
        s = 1 if (f//6) % 2 else -1
        K(F['thL'], 'rotation_euler', f, (R(25*s), 0, 0)); K(F['thR'], 'rotation_euler', f, (R(-25*s), 0, 0))
    for sd in 'LR': K(F['sh'+sd], 'rotation_euler', 1, (R(-60), 0, 0))
    K(F['head'], 'rotation_euler', 1, (R(15), 0, 0)); K(F['mouth'], 'scale', 1, (0.8, 1, 1))
    for f in range(1, n+1, 3): K(BABY, 'rotation_euler', f, (0, R(5 if (f//3) % 2 else -5), 0))
    K(BMOUTH, 'scale', 1, (2.4, 1, 4.5))
    place(B, -1.0, 2.95); idle(B, n)
    camk(1, (0.4, -5.6, 1.5), (1.5, -1.6, 0.95), 26); camk(n, (0.5, -5.8, 1.45), (1.5, -3.2, 0.95), 26)
def MOM_PHONE(n):  # phone on table lights, baby asleep, mom smiles
    MOM_SIT(n); S5b_phone = True
    PH.parent = None; PH.location = (2.35, -0.3, 0.785); PH.rotation_euler = (R(-90), 0, R(160))
    PHS.data.materials[0] = SCR['lock']; smile(F, 14)
    K(F['head'], 'rotation_euler', 1, (R(25), 0, R(-10)))
    camk(1, (3.1, -1.1, 1.35), (2.0, -0.2, 0.8), 32); camk(n, (2.95, -0.95, 1.3), (2.0, -0.2, 0.8), 36)
def DET_IN(n):  # detective silhouette in dim cafe
    show(DHAT); E1['root'].location = (0, 0, 0)
    for o in LIGHTS: o.data.energy = L0[o.name]*0.15
    bg.inputs['Strength'].default_value = 0.1
    place(E1, 0.6, -2.0, R(-15)); idle(E1, n, 3); K(E1['mouth'], 'scale', 1, (0.9, 1, 1))
    D.objects['spot'].data.energy = 0
    camk(1, (0.2, -4.6, 1.4), (0.6, -2.0, 1.5), 30); camk(n, (0.25, -4.2, 1.45), (0.6, -2.0, 1.55), 34)
def DET_CU(n):  # detective close-up turning to camera
    show(DHAT); place(E1, 0.6, -2.0, R(180)); 
    K(E1['head'], 'rotation_euler', 1, (0, 0, R(-35))); K(E1['head'], 'rotation_euler', 18, (R(-4), 0, R(0)))
    K(E1['mouth'], 'scale', 1, (0.9, 1, 1)); smile(E1, 26)
    camk(1, (0.62, -1.0, 1.85), (0.6, -2.0, 1.85), 36); camk(n, (0.62, -1.12, 1.85), (0.6, -2.0, 1.85), 40)
def TER_WIDE(n):  # terrace: customer reading paper at outdoor table
    outdoor(); place(C, X0+2.0, -1.25, R(180)); seat(C)
    NEWS.location = (X0+2.0, -0.95, 1.05); NEWS.rotation_euler = (R(-15), 0, 0)
    C['shL'].rotation_euler = (R(-75), 0, R(20)); C['shR'].rotation_euler = (R(-75), 0, R(-20))
    C['elL'].rotation_euler = (R(-50), 0, 0); C['elR'].rotation_euler = (R(-50), 0, 0)
    place(E2, X0-2.0, -1.85, R(180)); seat(E2); show(BUDS['E2']); idle(E2, n, 4)
    camk(1, (X0+4.6, -5.2, 1.9), (X0+0.6, 0.4, 1.6), 24); camk(n, (X0+4.3, -4.8, 1.85), (X0+0.6, 0.6, 1.6), 24)
def TER_WAIT(n):  # close: customer checks watch, bored
    outdoor(); place(C, X0+2.0, -1.25, R(180)); seat(C)
    K(C['shL'], 'rotation_euler', 1, (R(-40), 0, 0)); K(C['shL'], 'rotation_euler', 12, (R(-80), 0, R(-25))); K(C['elL'], 'rotation_euler', 12, (R(-80), 0, R(20)))
    K(C['head'], 'rotation_euler', 1, (0, 0, 0)); K(C['head'], 'rotation_euler', 12, (R(20), 0, R(-15))); K(C['head'], 'rotation_euler', n, (R(-5), 0, R(25)))
    K(C['mouth'], 'scale', 1, (0.7, 1, 1)); blink(C, 30)
    camk(1, (X0+2.7, 0.15, 1.5), (X0+2.0, -1.25, 1.5), 36); camk(n, (X0+2.65, 0.0, 1.5), (X0+2.0, -1.25, 1.5), 42)
def TER_PHONE(n):  # phone on terrace table lights up, customer smiles
    outdoor(); place(C, X0+2.0, -1.25, R(180)); seat(C)
    C['shL'].rotation_euler = (R(-50), 0, R(10)); C['shR'].rotation_euler = (R(-50), 0, R(-10))
    C['elL'].rotation_euler = (R(-40), 0, 0); C['elR'].rotation_euler = (R(-40), 0, 0)
    PH.parent = None; PH.location = (X0+1.75, -0.8, 0.785); PH.rotation_euler = (R(-90), 0, R(160))
    PHS.data.materials[0] = SCR['lock']
    K(C['head'], 'rotation_euler', 1, (0, 0, R(-20))); K(C['head'], 'rotation_euler', 14, (R(28), 0, R(5))); smile(C, 18)
    camk(1, (X0+1.3, 0.05, 1.2), (X0+1.85, -0.95, 0.85), 30); camk(n, (X0+1.35, -0.05, 1.15), (X0+1.85, -0.95, 0.85), 34)
def ISO(n, crowd=True):  # isometric overhead view for pixel game
    cam_d.type = 'ORTHO'; cam_d.ortho_scale = 8.5
    if crowd:
        place(C, -0.6, 1.4, R(180)); place(E1, -1.5, 1.35, R(180)); place(E2, -2.4, 1.45, R(180)); place(B, -1.5, 2.95, 0)
        talk(B, n, 1, 4); idle(C, n, 6); idle(E1, n, 5, 2); idle(E2, n, 5, 4)
        place(F, 2.2, 0.15); seat(F)
    else:
        S0E(n); cam_d.type = 'ORTHO'
    camk(1, (6.0, -6.0, 7.0), (-0.9, 1.2, 1.0)); camk(n, (6.0, -6.0, 7.0), (-0.9, 1.2, 1.0))
    cam_d.lens = 50
    for o in ALL:
        if o.name.startswith(('ceil', 'wallF', 'wallR', 'win', 'lamp')) or o.name.endswith('_w'): o.location = (o.location[0], o.location[1], -50)
def ISO_CALM(n): ISO(n, False); camk(1, (6.0, -6.0, 7.0), (-0.3, 0.0, 0.6)); camk(n, (6.0, -6.0, 7.0), (-0.3, 0.0, 0.6))
_reset6 = reset
def reset():
    _reset6(); cam_d.type = 'PERSP'; cam_d.clip_start = 0.1
SHOTS.update({'BUDS_CU': BUDS_CU, 'BUDS_ROOM': BUDS_ROOM, 'DRIVERS': DRIVERS, 'DRV_ASK': DRV_ASK, 'DRV_BLOCK': DRV_BLOCK, 'DRV_SCAN': DRV_SCAN, 'DRV_OUT': DRV_OUT,
  'MOM_WIDE': MOM_WIDE, 'BABY_CU': BABY_CU, 'BABY_CRY': BABY_CRY, 'MOM_LEAVE': MOM_LEAVE, 'MOM_PHONE': MOM_PHONE, 'DET_IN': DET_IN, 'DET_CU': DET_CU,
  'TER_WIDE': TER_WIDE, 'TER_WAIT': TER_WAIT, 'TER_PHONE': TER_PHONE, 'ISO': ISO, 'ISO_CALM': ISO_CALM, 'T_HEAD': T_HEAD})

# ---------- style render settings
vl = sc.view_layers[0]
if STYLE in ('npr', 'pixel'):
    vl.use_pass_diffuse_color = True; vl.use_pass_normal = True; vl.use_pass_z = True; vl.use_pass_object_index = True
    for i, o in enumerate(sc.objects): o.pass_index = i+1
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
    sc.cycles.use_denoising = False
elif STYLE == 'clay':
    for m in D.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
        if not b: continue
        b.inputs['Roughness'].default_value = 0.92; b.inputs['Metallic'].default_value = 0.0
        try: b.inputs['Subsurface Weight'].default_value = 0.08; b.inputs['Subsurface Radius'].default_value = (0.05, 0.03, 0.02)
        except Exception: pass
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 140; nz.inputs['Detail'].default_value = 4
        bm_ = nt.nodes.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.12
        nt.links.new(nz.outputs['Fac'], bm_.inputs['Height']); nt.links.new(bm_.outputs['Normal'], b.inputs['Normal'])
plan = json.load(open(os.environ.get('SHOTS', '/tmp/lk/src/shots.json')))
mode = os.environ.get('MODE', 'still')
only = os.environ.get('ONLY', '')
outdir = os.environ.get('OUT', '/tmp/lk/frames')
os.makedirs(outdir, exist_ok=True)
for item in plan:
    name, nf = item[0], item[1]; alias = item[2] if len(item) > 2 else name
    if only and name not in only.split(','): continue
    reset(); SHOTS[name](nf)
    sc.frame_start = 1; sc.frame_end = nf; sc.frame_step = 2 if STYLE == 'clay' else 1
    if mode == 'still':
        for fr in [max(1, nf//2)] if os.environ.get('MID', '1') == '1' else [1, nf//2, nf]:
            sc.frame_set(fr); r.filepath = f'{outdir}/{name}_{fr:04d}'+('.exr' if STYLE in ('npr','pixel') else '.png')
            print('DBG',name,fr,'cam',tuple(round(x,2) for x in cam.matrix_world.translation),'ph',tuple(round(x,2) for x in PH.matrix_world.translation),'hr',tuple(round(x,2) for x in HR.matrix_world.translation),flush=True)
            if os.environ.get('NORENDER')!='1': bpy.ops.render.render(write_still=True)
    else:
        r.filepath = f'{outdir}/{alias}_'
        bpy.ops.render.render(animation=True)
    print('DONE', alias, flush=True)
