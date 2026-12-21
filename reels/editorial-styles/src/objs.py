import bpy, bmesh, math, sys, os
from mathutils import Vector
OUT='/tmp/w/obj/'
which = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=48; s.cycles.use_denoising=True
    try: s.cycles.denoiser='OPENIMAGEDENOISE'
    except: pass
    s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=900
    s.view_settings.view_transform='AgX' if 'AgX' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Filmic'
    s.view_settings.look='AgX - Punchy' if 'AgX' in s.view_settings.view_transform else 'None'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    w.node_tree.nodes['Background'].inputs[0].default_value=(0.06,0.06,0.065,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
    return s
def mat(name,col,metal=0,rough=0.4,emit=None,trans=0,tex=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if trans: b.inputs['Transmission Weight'].default_value=trans; b.inputs['IOR'].default_value=1.5
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=10
    if tex:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex)
        m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); m.node_tree.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.2; b.inputs['Roughness'].default_value=0.08
    return m
GOLD=lambda: mat('gold',(1.0,0.56,0.16),1,0.17)
def assign(o,m): o.data.materials.clear(); o.data.materials.append(m); return o
def smooth(o,sub=2):
    for p in o.data.polygons: p.use_smooth=True
    if sub: md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=sub
    return o
def lathe(name,prof,steps=96):
    me=bpy.data.meshes.new(name); bm=bmesh.new()
    vs=[bm.verts.new((r,0,z)) for r,z in prof]
    for a,b in zip(vs,vs[1:]): bm.edges.new((a,b))
    bmesh.ops.spin(bm,geom=bm.verts[:]+bm.edges[:],cent=(0,0,0),axis=(0,0,1),angle=2*math.pi,steps=steps,use_duplicate=False)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return smooth(o,1)
def box(name,sx,sy,sz,loc=(0,0,0),bev=0.05,seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(scale=True)
    md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=seg
    for p in o.data.polygons: p.use_smooth=True
    return o
def cyl(name,r,h,loc=(0,0,0),rot=(0,0,0),v=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v); o=bpy.context.object; o.name=name
    md=o.modifiers.new('b','BEVEL'); md.width=min(r,h)*0.12; md.segments=3
    for p in o.data.polygons: p.use_smooth=True
    return o
def lights(dark=True):
    def area(loc,size,energy,cam_vis=False):
        bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.size=size; l.data.energy=energy
        d=Vector((0,0,0.4))-l.location; l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    area((3,-3,4),3,900); area((-4,-1,2.5),4,350); area((0,4,3),3,500)
    # softbox strips for reflections
    for x,z,sc in ((-2.2,1.2,1),(2.4,1.8,1)):
        bpy.ops.mesh.primitive_plane_add(size=1,location=(x,-1.5,z)); p=bpy.context.object; p.scale=(0.5,3,1)
        p.rotation_euler=(math.radians(90),0,math.radians(-40 if x<0 else 40)); assign(p,mat('sb',(0,0,0),emit=(1,1,1)))
        p.visible_camera=False; p.visible_shadow=False
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,0)); g=bpy.context.object; g.is_shadow_catcher=True
def camera(target_h, elev=18, lens=70, dist=None, aim_z=None):
    s=bpy.context.scene; deps=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for o in s.objects:
        if o.type in ('MESH','CURVE') and not (o.type=='MESH' and o.is_shadow_catcher) and o.visible_camera:
            pts+= [o.matrix_world@Vector(c) for c in o.bound_box]
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    c=(mn+mx)/2; size=max((mx-mn).x,(mx-mn).z,(mx-mn).y)
    if aim_z is not None: c.z=aim_z
    dist=dist or size*lens/36*1.25
    e=math.radians(elev); loc=c+Vector((0,-math.cos(e)*dist,math.sin(e)*dist))
    bpy.ops.object.camera_add(location=loc); cam=bpy.context.object; cam.data.lens=lens
    cam.rotation_euler=(c-loc).to_track_quat('-Z','Y').to_euler(); s.camera=cam
def render(name): bpy.context.scene.render.filepath=OUT+name+'.png'; bpy.ops.render.render(write_still=True); print('DONE',name,flush=True)

def bell(gold=True):
    base=cyl('base',0.62,0.16,(0,0,0.08)); assign(base,mat('wood',(0.006,0.006,0.006),0,0.45))
    d=lathe('dome',[(0,0.72),(0.12,0.715),(0.3,0.68),(0.45,0.58),(0.54,0.44),(0.58,0.3),(0.6,0.2),(0.6,0.17),(0,0.17)])
    assign(d,GOLD()); st=cyl('stem',0.035,0.18,(0,0,0.8)); assign(st,GOLD())
    k=cyl('knob',0.09,0.05,(0,0,0.9)); assign(k,GOLD())
def cup(gold=True):
    m=GOLD() if gold else mat('cer',(0.93,0.92,0.9),0,0.18)
    s=lathe('saucer',[(0,0.02),(0.55,0.02),(0.75,0.09),(0.78,0.1),(0.72,0.1),(0.5,0.05),(0,0.05)]); assign(s,m)
    c=lathe('cup',[(0,0.06),(0.25,0.06),(0.33,0.1),(0.42,0.3),(0.46,0.6),(0.47,0.64),(0.44,0.64),(0.43,0.6),(0.39,0.3),(0.3,0.12),(0,0.12)]); assign(c,m)
    cf=cyl('coffee',0.425,0.01,(0,0,0.56)); assign(cf,mat('cof',(0.035,0.012,0.004),0,0.3))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14,minor_radius=0.035,location=(0.56,0,0.38),rotation=(math.radians(90),0,0)); h=bpy.context.object; smooth(h,1); assign(h,m)
def pager():
    b=box('body',1.1,0.22,1.1,(0,0,0.55),0.12,6); assign(b,mat('blk',(0.01,0.01,0.012),0,0.5))
    r=box('ring',0.9,0.05,0.9,(0,-0.11,0.55),0.06,4); assign(r,mat('gry',(0.012,0.012,0.014),0,0.45))
    import random; random.seed(3)
    for i in range(10):
        a=i/10*2*math.pi; x,z=math.cos(a)*0.34,0.55+math.sin(a)*0.34
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035,location=(x,-0.135,z)); l=bpy.context.object; smooth(l,0); assign(l,mat('led',(1,0.1,0.05),emit=(1,0.02,0.0)))
    sc=box('scr',0.32,0.02,0.18,(0,-0.14,0.55),0.02,2); assign(sc,mat('lcd',(0.6,0.75,0.55),0,0.3,emit=(0.35,0.55,0.3)))
def phone():
    b=box('body',0.78,0.07,1.6,(0,0,0.8),0.09,6); assign(b,mat('alu',(0.08,0.09,0.1),1,0.28))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-0.0365,0.8),rotation=(math.radians(90),0,0)); p=bpy.context.object; p.scale=(0.72,1.54,1)
    bpy.ops.object.transform_apply(scale=True); p.data.uv_layers.new()
    assign(p,mat('scr',(1,1,1),tex=OUT+'screen.png'))
    # flip uv x because plane faces -y
def megaphone():
    c=lathe('horn',[(0.12,0),(0.14,0),(0.62,0.95),(0.66,1.0),(0.6,1.0),(0.1,0.04),(0.1,0)]); assign(c,mat('teal',(0.0,0.24,0.24),0,0.3))
    c.rotation_euler=(0,math.radians(90),0)
    r=cyl('rim',0.66,0.06,(1.0,0,0),(0,math.radians(90),0)); assign(r,mat('lime',(0.75,1,0),0,0.35))
    h=box('handle',0.14,0.14,0.45,(0.22,0,-0.3),0.05); assign(h,mat('blk',(0.03,0.03,0.03),0,0.4))
    m=cyl('mouth',0.15,0.18,(-0.05,0,0),(0,math.radians(90),0)); assign(m,mat('blk2',(0.03,0.03,0.03),0,0.4))
    for o in bpy.context.scene.objects:
        if o.type=='MESH': o.location.z+=0.7
def magnifier():
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5,minor_radius=0.045,location=(0,0,0.9),rotation=(math.radians(90),0,0)); t=bpy.context.object; smooth(t,1); assign(t,GOLD())
    g=cyl('glass',0.47,0.03,(0,0,0.9),(math.radians(90),0,0)); assign(g,mat('gl',(1,1,1),0,0.0,trans=1))
    h=cyl('handle',0.06,0.6,(0.5,0,0.4),(0,math.radians(-45),0)); assign(h,mat('wd',(0.12,0.05,0.02),0,0.35))
def coins():
    import random; random.seed(7); m=GOLD()
    for st,(x,y,n) in enumerate([(0,0,9),(0.62,0.25,6),(-0.6,0.3,4)]):
        for i in range(n):
            o=cyl(f'c{st}{i}',0.3,0.055,(x+random.uniform(-.02,.02),y+random.uniform(-.02,.02),0.03+i*0.058),v=64); assign(o,m)
    o=cyl('lay',0.3,0.055,(0.15,-0.55,0.03)); o.rotation_euler=(0.1,0.05,0); assign(o,m)
def frame():
    m=GOLD(); w,h,t=1.2,1.5,0.16
    for (x,z,sx,sz) in ((0,h/2,w+t,t),(0,-h/2,w+t,t),(w/2,0,t,h+t),(-w/2,0,t,h+t)):
        o=box('f',sx,0.12,sz,(x,0,z+1),0.05,4); assign(o,m)
        o2=box('f2',sx*0.98 if sx>t else t*0.45,0.16,sz*0.98 if sz>t else t*0.45,(x,0,z+1),0.03,3); assign(o2,m)
    bk=box('back',w,0.04,h,(0,0.04,1),0.0,1); assign(bk,mat('mat',(0.0,0.18,0.18),0,0.6))
def qrstand():
    b=box('stand',0.8,0.12,1.2,(0,0,0.6),0.04,4); assign(b,mat('acr',(0.0,0.27,0.27),0,0.15))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-0.061,0.62),rotation=(math.radians(90),0,0)); p=bpy.context.object; p.scale=(0.62,1.02,1); bpy.ops.object.transform_apply(scale=True)
    assign(p,mat('qr',(1,1,1),tex=OUT+'qr.png'))
def phone47():
    phone()
    m=bpy.data.materials['scr']; m.node_tree.nodes['Image Texture'].image=bpy.data.images.load(OUT+'screen47.png')
def brain():
    import random; random.seed(11); m=GOLD()
    A=(0.27,0.4,0.31)
    def proj(p,cx):
        q=Vector(((p.x-cx)/A[0],p.y/A[1],(p.z-0.75)/A[2])); q.normalize(); return Vector((cx+q.x*A[0],q.y*A[1],0.75+q.z*A[2]))
    for cx in (-0.28,0.28):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,radius=1,location=(cx,0,0.75)); o=bpy.context.object; o.scale=(A[0]*0.93,A[1]*0.93,A[2]*0.93); smooth(o,1); assign(o,m)
        cu=bpy.data.curves.new('g'+str(cx),'CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.034; cu.bevel_resolution=4; cu.resolution_u=6
        for k in range(70):
            th=random.uniform(0,2*math.pi); ph=random.uniform(-1.3,1.3)
            pt=proj(Vector((cx+math.cos(th)*math.cos(ph),math.sin(th)*math.cos(ph),0.75+math.sin(ph))),cx)
            d=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1))).normalized()
            pts=[pt]
            for st in range(random.randint(6,12)):
                d=(d+Vector((random.uniform(-.9,.9),random.uniform(-.9,.9),random.uniform(-.9,.9)))).normalized()
                pt=proj(pt+d*0.06,cx); pts.append(pt)
            sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1)
            for i,q in enumerate(pts): sp.points[i].co=(q.x,q.y,q.z,1)
            sp.use_endpoint_u=True; sp.order_u=3
        ob=bpy.data.objects.new('gyri',cu); bpy.context.collection.objects.link(ob); cu.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2,location=(0,0.28,0.42)); cb=bpy.context.object; cb.scale=(1.3,0.8,0.55); smooth(cb,2); assign(cb,m)
    for o in bpy.context.scene.objects:
        if o.type in ('MESH','CURVE'): o.rotation_euler=(0,0,math.radians(-25))
def stopwatch():
    m=GOLD(); 
    b=cyl('body',0.6,0.2,(0,0,0.8),(math.radians(90),0,0)); assign(b,m)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.58,minor_radius=0.05,location=(0,-0.1,0.8),rotation=(math.radians(90),0,0)); r=bpy.context.object; smooth(r,1); assign(r,m)
    bpy.ops.mesh.primitive_circle_add(vertices=96,radius=0.53,fill_type='NGON',location=(0,-0.105,0.8),rotation=(math.radians(90),0,0)); f=bpy.context.object
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(); bpy.ops.object.mode_set(mode='OBJECT')
    me=f.data; uv=me.uv_layers.active
    for poly in me.polygons:
        for li in poly.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=(0.5+v.x/1.06,0.5+v.y/1.06)
    fm=mat('face',(1,1,1),0,0.25); tx=fm.node_tree.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(OUT+'swface.png'); fm.node_tree.links.new(tx.outputs[0],fm.node_tree.nodes['Principled BSDF'].inputs['Base Color']); assign(f,fm)
    g=cyl('glass',0.54,0.02,(0,-0.12,0.8),(math.radians(90),0,0)); assign(g,mat('gl',(1,1,1),0,0.02,trans=1))
    c=cyl('crown',0.08,0.14,(0,0,1.47)); assign(c,m); c2=cyl('stem',0.045,0.12,(0,0,1.38)); assign(c2,m)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.12,minor_radius=0.025,location=(0,0,1.62),rotation=(0,math.radians(90),0)); l=bpy.context.object; smooth(l,1); assign(l,m)
    for sx in (-1,1):
        p=cyl('btn',0.05,0.1,(sx*0.45,0,1.27),(0,math.radians(sx*-40),0)); assign(p,m)
JOBS={'phone47':(phone47,dict(elev=6)),'brain':(brain,dict(elev=16)),'stopwatch':(stopwatch,dict(elev=4)),'bell':(bell,dict(elev=14)),'cup_gold':(lambda:cup(True),dict(elev=20)),'cup_white':(lambda:cup(False),dict(elev=20)),
 'pager':(pager,dict(elev=8)),'phone':(phone,dict(elev=6)),'megaphone':(megaphone,dict(elev=10)),'magnifier':(magnifier,dict(elev=6)),
 'coins':(coins,dict(elev=28)),'frame':(frame,dict(elev=4)),'qrstand':(qrstand,dict(elev=6))}
for n in (which or JOBS):
    reset(); f,kw=JOBS[n]; f(); lights(); camera(1,**kw); render(n)
