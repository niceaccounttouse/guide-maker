# blender -b build/<p>/bake.blend -P bake.py -- <project> <build> <job[,job]> [--spp N] [--size N] [--table N] [--gpu] [--threads N]
# jobs: info | wood | normal | pano | lut | far | light:<a>-<b>  (light layers a..b, see layers())
import bpy, sys, os, json, math, time, numpy as np
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index('--')+1:]; PRJ,OUT,JOBS=A[0],A[1],A[2].split(',')
def opt(n,d): return type(d)(A[A.index('--'+n)+1]) if '--'+n in A else d
SPP=opt('spp',32); SIZE=opt('size',512); TAB=opt('table',256); sc=bpy.context.scene; cy=sc.cycles
G=json.load(open(os.path.join(PRJ,'steps.json'),encoding='utf8')); P=G['parts']; FAR=json.load(open(os.path.join(OUT,'far.json')))
def card():        # the fastest graphics card Blender can use, or none
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA','HIP','ONEAPI'):
        try: p.compute_device_type=t; p.get_devices()
        except Exception: continue
        if any(d.type==t for d in p.devices):
            for d in p.devices: d.use=d.type==t
            return t
if '--gpu' in A and card(): cy.device='GPU'
else: cy.device='CPU'; sc.render.threads_mode='FIXED'; sc.render.threads=opt('threads',max(1,(os.cpu_count() or 4)-1))
cy.samples=SPP; cy.use_adaptive_sampling=False; cy.use_denoising=False; sc.render.use_motion_blur=False
cy.sample_clamp_indirect=6; cy.max_bounces=6; cy.diffuse_bounces=4
# table patch that gets moving shadows (cm) and the one with sharp wood
NEAR=(-26,-28,26,24); WOOD=(-20,-20,20,16)
def layers():
    """order of the light pictures: 'loose' first, then 'routed'. Each = (set, {part: distance})"""
    L=[('loose',{})]+[('loose',{P[0]['id']:d}) for d in P[0]['bakeAt']]+[('routed',{})]; home={}
    for p in P:
        L+=[('routed',dict(home,**{p['id']:d})) for d in p['bakeAt']]; home[p['id']]=0
    return L
def move(p,d):
    q=p['path']
    for a,b in zip(q,q[1:]):
        if d<=b['at'] or b is q[-1]: t=(d-a['at'])/(b['at']-a['at']); return Vector(a['move']).lerp(Vector(b['move']),t)
R=[o for o in sc.objects if o.name.startswith('R|')]; grp=lambda o:o.name.split('|')[1]; MV={p['id']:p for p in P}
def joined():      # one object per group: Blender prepares the scene once per object, so many small ones are slow
    global R
    by={}
    for o in R: by.setdefault(grp(o),[]).append(o)
    for g,q in by.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in q: o.hide_render=False; o.hide_set(False); o.select_set(True); o.location=(0,0,0)
        for o in q:
            if o.data.users>1: o.data=o.data.copy()
        bpy.context.view_layer.objects.active=q[0]
        if len(q)>1: bpy.ops.object.join()
    R=[o for o in sc.objects if o.name.startswith('R|')]
def setstate(st,off,hide=False):
    for o in R:
        g=grp(o); on=not hide
        if g in MV: on=on and g in off; o.location=move(MV[g],off[g]) if g in off else (0,0,0)
        elif g in('loose','routed'): on=on and g==st
        o.hide_render=not on; o.hide_set(False)
def plane(n,r,z=0):
    me=bpy.data.meshes.new(n); me.from_pydata([(r[0],r[1],z),(r[2],r[1],z),(r[2],r[3],z),(r[0],r[3],z)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='LM')
    for l,c in zip(u.data,((0,0),(1,0),(1,1),(0,1))): l.uv=c
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def image(n,w,h,flt=True):
    i=bpy.data.images.new(n,w,h,alpha=False,float_buffer=flt,is_data=True); return i
def target(objs,img):
    for m in {s.material for o in objs for s in o.material_slots if s.material}:
        nt=m.node_tree; n=nt.nodes.get('BAKETO') or nt.nodes.new('ShaderNodeTexImage'); n.name='BAKETO'; n.image=img
        for x in nt.nodes: x.select=False
        n.select=True; nt.nodes.active=n
def bake(objs,img,kind,margin=6,**k):
    target(objs,img); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_render=False; o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.bake(type=kind,margin=margin,margin_type='EXTEND',use_clear=True,**k)
def arr(img):
    a=np.empty(img.size[0]*img.size[1]*4,np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1],img.size[0],4)[...,:3]
def save(n,a): np.save(os.path.join(OUT,n+'.npy'),a.astype(np.float16))
def bsdf(m): return next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
def plainmats(bevel=False):
    """no print lines or bumps while baking light. The viewer adds them on top."""
    for m in bpy.data.materials:
        if not m.use_nodes or m.name=='Oak': continue
        nt=m.node_tree; b=next((x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if not b: continue
        hs=next((x for x in nt.nodes if x.type=='HUE_SAT'),None); bv=next((x for x in nt.nodes if x.type=='BEVEL'),None)
        for n in('Normal','Base Color','Roughness'):
            for l in list(b.inputs[n].links): nt.links.remove(l)
        if hs: b.inputs['Base Color'].default_value=hs.inputs['Color'].default_value
        if b.inputs['Metallic'].default_value>.5: b.inputs['Metallic'].default_value=0
        if bevel and bv: bv.samples=8; nt.links.new(bv.outputs[0],b.inputs['Normal'])
        for x in('Emission Strength',): 
            if b.inputs[x].links==(): b.inputs[x].default_value=0
def solid(name,c,r=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=bsdf(m); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
LIGHT=dict(pass_filter={'DIRECT','INDIRECT'})
t0=time.time(); L=layers()
if any(j=='normal' or j.startswith('light:') for j in JOBS): joined()
for job in JOBS:
    if job=='info':
        for i,l in enumerate(L): print('LAYER',i,l)
    if job=='normal':
        plainmats(True); setstate('routed',{p['id']:0 for p in P}); im=image('n',SIZE,SIZE); cy.samples=1 if SPP<8 else 8
        for o in R: o.hide_render=False
        # bevel looks at neighbours, so bake each group far away from the others
        gs=opt('group',','.join(sorted({grp(o) for o in R}))).split(','); tot=None
        for g in gs:
            q=[o for o in R if grp(o)==g]
            for o in R: o.hide_render=grp(o)!=g
            bake(q,im,'NORMAL',margin=0,normal_space='OBJECT'); a=arr(im).copy(); hit=np.abs(a).sum(2)>1e-4
            tot=a if tot is None else np.where(hit[...,None],a,tot)
        save('normal' if '--group' not in A else 'normal_'+'_'.join(gs),tot)
    if job=='wood':
        for r,n,w,h in((WOOD,'woodnear',SIZE,int(SIZE*(WOOD[3]-WOOD[1])/(WOOD[2]-WOOD[0]))),((-90,-60,90,70),'woodfar',1536,1109)):
            q=plane(n,r); mt=bpy.data.materials['Oak'].copy(); q.data.materials.append(mt); sc.objects['table'].hide_render=True; setstate('routed',{},True); b=bsdf(mt); nt=mt.node_tree
            im=image(n,w,h); cy.samples=4
            bake([q],im,'DIFFUSE',margin=0,pass_filter={'COLOR'}); save(n+'_color',arr(im))
            bake([q],im,'NORMAL',margin=0,normal_space='OBJECT'); save(n+'_normal',arr(im))
            bake([q],im,'ROUGHNESS',margin=0); save(n+'_rough',arr(im)[...,:1]); bpy.data.objects.remove(q)
        sc.objects['table'].hide_render=False
    if job=='far':
        # light on the whole table, the wall and the spools, never changes
        plainmats(); setstate('routed',{},True); q=plane('tf',(-90,-60,90,70),.002); q.data.materials.append(bpy.data.materials['Oak'].copy()); im=image('tf',720,520); bake([q],im,'DIFFUSE',margin=0,**LIGHT); save('light_table_far',arr(im)); bpy.data.objects.remove(q)
        q=plane('wf',(0,0,1,1)); q.data.from_pydata if False else None
        for v,c in zip(q.data.vertices,((-200,104.99,-60),(200,104.99,-60),(200,104.99,160),(-200,104.99,160))): v.co=c
        q.data.materials.append(bpy.data.materials['Wall'].copy()); im=image('wf',256,140); bake([q],im,'DIFFUSE',margin=0,**LIGHT); save('light_wall',arr(im)); bpy.data.objects.remove(q)
        objs=[sc.objects[n] for n in FAR]; col=[]; tri=[]
        for o in objs:      # the filament is an open tube: through the spool holes you see its inside, so give it an inner wall
            if o.name.startswith('S|'):
                m=o.data; n=len(m.vertices); vs=[tuple(v.co) for v in m.vertices]; fs=[tuple(f.vertices) for f in m.polygons]; k=bpy.data.meshes.new('filboth'); k.from_pydata(vs+[(x*.995,y*.995,z) for x,y,z in vs],[],fs+[tuple(i+n for i in reversed(f)) for f in fs]); k.materials.append(m.materials[0]); k.shade_smooth(); o.data=k
        for o in objs:
            if o.data.users>1: o.data=o.data.copy()
            for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
            o.data.uv_layers.new(name='LM')
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.1,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
        im=image('sp',512,512); bake(objs,im,'DIFFUSE',margin=4,**LIGHT); a=arr(im); rows=[]
        for o in objs:
            me=o.data; me.calc_loop_triangles(); m=o.matrix_world; n3=m.to_3x3().inverted().transposed(); c=bpy.data.materials[me.materials[0].name]; cc=bsdf(c).inputs['Base Color'].default_value
            for t in me.loop_triangles:
                for l in t.loops: uv=me.uv_layers['LM'].data[l].uv; rows.append((*(m@me.vertices[me.loops[l].vertex_index].co),*(n3@Vector(me.corner_normals[l].vector)).normalized(),*uv,*cc[:3]))
        np.save(os.path.join(OUT,'far_mesh.npy'),np.array(rows,np.float32)); save('light_far',a); print('FAR',len(rows)//3)
    if job.startswith('light:'):
        a,b=(job[6:].split('-')*2)[:2]; plainmats(); q=plane('tn',NEAR,.002); q.data.materials.append(bpy.data.materials['Oak'].copy()); im=image('l',SIZE,SIZE); it=image('t',TAB,TAB)
        for i in range(int(a),int(b)+1):
            st,off=L[i]; setstate(st,off); vis=[o for o in R if not o.hide_render]; q.hide_render=True; cy.seed=i*7+1; t=time.time()
            bake(vis,im,'DIFFUSE',margin=0,**LIGHT); q.hide_render=False; setstate(st,off); bake([q],it,'DIFFUSE',margin=0,**LIGHT); save('light_%02d'%i,arr(im)); save('table_%02d'%i,arr(it)); print('LAYER',i,st,off,round(time.time()-t,1),flush=True)
    if job=='pano':
        # what a shiny part "sees" from the middle of the scene
        setstate('routed',{},True); c=bpy.data.cameras.new('p'); o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=G['scene']['center']; o.rotation_euler=(math.pi/2,0,0)
        c.type='PANO'
        try: c.panorama_type='EQUIRECTANGULAR'
        except Exception: c.cycles.panorama_type='EQUIRECTANGULAR'
        c.clip_end=2000; sc.camera=o
        for l in sc.objects:
            if l.type=='LIGHT': l.visible_camera=True
        sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1024,512,100; cy.samples=max(SPP,64); cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
        s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='32'; f=os.path.join(os.path.abspath(OUT),'pano.exr'); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(f); i.colorspace_settings.is_data=True; save('pano',arr(i)); print('PANO max',arr(i).max(),arr(i).mean())
        # the same room without the soft lamps: the viewer reflects those from their real place and size
        lm=[]
        for l in sc.objects:
            if l.type!='LIGHT' or l.hide_render or l.data.type!='AREA' or l.data.shape not in('SQUARE','RECTANGLE'): continue
            l.visible_camera=False; m=l.matrix_world; w,h=l.data.size,l.data.size_y if l.data.shape=='RECTANGLE' else l.data.size; k=l.data.energy*2**l.data.exposure/(w*h*math.pi if l.data.normalize else 1); d=-(m.to_3x3().col[2]).normalized()
            if d.dot(o.location-m.translation)>0: lm.append(dict(name=l.name,pos=list(m.translation),x=list(m.to_3x3().col[0].normalized()*w/2),y=list(m.to_3x3().col[1].normalized()*h/2),dir=list(d),light=[k*c for c in l.data.color]))
        json.dump(lm,open(os.path.join(OUT,'arealamps.json'),'w')); f=os.path.join(os.path.abspath(OUT),'panoroom.exr'); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(f); i.colorspace_settings.is_data=True; save('panoroom',arr(i)); print('PANO room max',arr(i).max(),arr(i).mean(),'lamps',[l['name'] for l in lm])
    if job=='panobg':
        for o in sc.objects:
            if o.type in('MESH','FONT','CURVE','LIGHT'): o.hide_render=True
        c=bpy.data.cameras.new('p'); o=bpy.data.objects.new('p',c); sc.collection.objects.link(o); o.location=G['scene']['center']; o.rotation_euler=(math.pi/2,0,0); c.type='PANO'
        try: c.panorama_type='EQUIRECTANGULAR'
        except Exception: c.cycles.panorama_type='EQUIRECTANGULAR'
        sc.camera=o; sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1024,512,100; cy.samples=8
        s=sc.render.image_settings; s.file_format='OPEN_EXR'; f=os.path.join(os.path.abspath(OUT),'panobg.exr'); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
        i=bpy.data.images.load(f); i.colorspace_settings.is_data=True; save('panobg',arr(i)); print('PANO bg lights visible to camera:',[(l.name,l.visible_camera) for l in sc.objects if l.type=='LIGHT'])
    if job=='lut':
        # colors exactly like Blender's own view (AgX + contrast look): log2 grid -> picture
        N=48; lo,hi=-10.,6.; g=2**(lo+(hi-lo)*np.arange(N)/(N-1)); g[0]=0; b_,g_,r_=np.meshgrid(g,g,g,indexing='ij'); px=np.stack([r_,g_,b_,np.ones_like(r_)],-1).reshape(N,N*N,4) if False else np.stack([r_,g_,b_,np.ones_like(r_)],-1).reshape(N*N,N,4)
        i=bpy.data.images.new('lut',N,N*N,float_buffer=True); i.pixels.foreach_set(px.astype(np.float32).ravel()); i.update()
        s=sc.render.image_settings; s.file_format='PNG'; s.color_mode='RGB'; s.color_depth='16'; f=os.path.join(os.path.abspath(OUT),'lut.png'); i.save_render(f,scene=sc)
        j=bpy.data.images.load(f); j.colorspace_settings.is_data=True; save('lut',arr(j)); print('LUT exposure',sc.view_settings.exposure,sc.view_settings.look,arr(j).min(),arr(j).max())
    print('JOB',job,round(time.time()-t0,1),'s',flush=True)
