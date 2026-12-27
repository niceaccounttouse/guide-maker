# Real Cycles pictures of the views in tests/compare.json, from the untouched scene materials.
# blender -b build/<p>/bake.blend -P reference.py -- <project> <views.json> <out> [spp] [gpu|cpu] [percent] [names]
import bpy,sys,json,math,os
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; G=json.load(open(A[0]+'/steps.json',encoding='utf8')); V=json.load(open(A[1]))['views']; OUT=os.path.abspath(A[2]); PRE='' if os.path.basename(A[1]).startswith('keys') else 'cycles_'; sc=bpy.context.scene; cy=sc.cycles
cy.samples=int(A[3]); cy.use_denoising=True; sc.render.resolution_percentage=int(A[5]); sc.render.use_motion_blur=False; sc.render.use_persistent_data=True
def card():        # the fastest graphics card Blender can use, or none
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA','HIP','ONEAPI'):
        try: p.compute_device_type=t; p.get_devices()
        except Exception: continue
        if any(d.type==t for d in p.devices):
            for d in p.devices: d.use=d.type==t
            return t
T=card() if A[4]=='gpu' else None
if T:
    cy.device='GPU'
    if T!='OPTIX': cy.denoiser='OPENIMAGEDENOISE'
else: cy.device='CPU'; cy.denoiser='OPENIMAGEDENOISE'; sc.render.threads_mode='FIXED'; sc.render.threads=max(1,(os.cpu_count() or 4)-1)
MV={p['id']:p for p in G['parts']}; cd=bpy.data.cameras.new('ref'); c=bpy.data.objects.new('ref',cd); sc.collection.objects.link(c); sc.camera=c; cd.clip_end=2000; cd.dof.use_dof=True; cd.dof.aperture_fstop=.11
R=[o for o in sc.objects if o.name.startswith('R|')]
for v in V:
    if len(A)>6 and v['name'] not in A[6].split(','): continue
    for o in R:
        g=o.name.split('|')[1]; on=True
        if g in MV:
            on=g in v['parts']
            if on: d=v['parts'][g]; q=MV[g]['path']; o.location=Vector(q[0]['move']).lerp(Vector(q[-1]['move']),d/q[-1]['at'])
        elif g in('loose','routed'): on=g==v['set']
        o.hide_render=not on
    k=v['camera']; a,h=math.radians(k['around']),math.radians(k['up']); t=Vector(k['target']); e=t+Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h)))*k['distance']
    c.location=e; c.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); cd.lens=k['lens']; cd.shift_x=-v.get('side',0)/2; cd.dof.focus_distance=k['distance']; sc.render.filepath=os.path.join(OUT,PRE+v['name']+'.png'); bpy.ops.render.render(write_still=True); print('REF',v['name'],flush=True)
