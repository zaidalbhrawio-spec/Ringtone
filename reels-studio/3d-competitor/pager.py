import bpy, bmesh, math
from mathutils import Vector
D=bpy.data; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x+0.055)/1.055)**2.4 if x>0.04045 else x/12.92 for x in c)+(1.0,)
def mat(n,col,r=0.4,emit=0,metal=0):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    return m
root=D.objects.new('root',None); sc.collection.objects.link(root)
def box(n,sx,sy,sz,bev,m,loc,par=root):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co.x*=sx; v.co.y*=sy; v.co.z*=sz
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=6,profile=0.5,affect='EDGES',clamp_overlap=True)
    for f in bm.faces: f.smooth=True
    me=D.meshes.new(n); bm.to_mesh(me); me.materials.append(m); o=D.objects.new(n,me); sc.collection.objects.link(o); o.parent=par; o.location=loc; return o
def cyl(n,r,d,m,loc,par=root,seg=32):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r,depth=d)
    for f in bm.faces: f.smooth=len(f.verts)==4
    me=D.meshes.new(n); bm.to_mesh(me); me.materials.append(m); o=D.objects.new(n,me); sc.collection.objects.link(o); o.parent=par; o.location=loc; return o
BODY=mat('body','#1C1C1E',0.35); TOP=mat('top','#0E0E10',0.5); RED=mat('red','#FF1A1A',0.3,emit=3)
box('b',1.0,1.0,0.22,0.12,BODY,(0,0,0)); box('t',0.86,0.86,0.04,0.1,TOP,(0,0,0.11))
for i in range(12):
    a=i/12*2*math.pi; cyl('led%d'%i,0.035,0.03,RED,(0.36*math.cos(a),0.36*math.sin(a),0.13),seg=12)
cyl('dot',0.13,0.02,mat('logo','#3A3A3E',0.3),(0,0,0.13))
cd=D.cameras.new('c'); cam=D.objects.new('c',cd); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(0,-2.6,2.0); cd.lens=72
con=cam.constraints.new('TRACK_TO'); t=D.objects.new('t',None); sc.collection.objects.link(t); con.target=t; con.track_axis='TRACK_NEGATIVE_Z'; con.up_axis='UP_Y'
for loc,e in [((2,-2,3),350),((-2.5,-1,2),300),((0,2,2),400)]:
    L=D.lights.new('L','AREA'); L.size=2; L.energy=e; o=D.objects.new('L',L); sc.collection.objects.link(o); o.location=loc
    c=o.constraints.new('TRACK_TO'); c.target=t; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs['Strength'].default_value=0.3
r=sc.render; r.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; r.film_transparent=True
r.resolution_x=700; r.resolution_y=700; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
try: sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'
except: pass
sc.frame_start=1; sc.frame_end=48
root.rotation_euler=(0,0,0); root.keyframe_insert('rotation_euler',frame=1)
root.rotation_euler=(math.radians(8),math.radians(-6),math.radians(360)); root.keyframe_insert('rotation_euler',frame=49)
for fc in root.animation_data.action.fcurves if hasattr(root.animation_data.action,'fcurves') else []:
    for k in fc.keyframe_points: k.interpolation='LINEAR'
r.filepath='/tmp/lk/pager/p_'; bpy.ops.render.render(animation=True)
