# Real Cycles pictures of the views in tests/compare.json, from the untouched scene materials.
# blender -b build/<p>/bake.blend -P reference.py -- <project> <views.json> <out> [spp] [gpu|cpu] [percent] [names]
import bpy,sys,json,math,os
import numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; G=json.load(open(A[0]+'/steps.json',encoding='utf8')); V=json.load(open(A[1]))['views']; OUT=os.path.abspath(A[2]); PRE='' if os.path.basename(A[1]).startswith('keys') else 'cycles_'; sc=bpy.context.scene; cy=sc.cycles
for i in bpy.data.images:      # the room picture comes with Blender: find it again if Blender is installed in another place on this computer
    if i.source!='FILE' or i.packed_file or not i.filepath or os.path.exists(bpy.path.abspath(i.filepath)): continue
    q=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','studiolights','world',i.filepath.replace('\\','/').split('/')[-1])
    if not os.path.exists(q): sys.exit('MISSING PICTURE '+i.filepath+' - the light would be wrong, so nothing was drawn')
    i.filepath=q; i.reload(); print('FOUND',q)
cy.samples=int(A[3]); cy.use_denoising=True; sc.render.resolution_percentage=int(A[5]) if A[5]!='auto' else 100; sc.render.use_motion_blur=False; sc.render.use_persistent_data=True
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
if A[5]=='auto' and not T: sc.render.resolution_percentage=50      # laptop.mjs: a short test on the processor
print('USES',T or 'CPU',sc.render.resolution_percentage,flush=True)
D=os.environ.get('DENOISE')      # OPTIX, OPENIMAGEDENOISE or NONE, to compare them
if D: cy.use_denoising=D!='NONE'
if D and D!='NONE': cy.denoiser=D
MV={p['id']:p for p in G['parts']}; cd=bpy.data.cameras.new('ref'); c=bpy.data.objects.new('ref',cd); sc.collection.objects.link(c); sc.camera=c; cd.clip_end=2000; cd.dof.use_dof=True; cd.dof.aperture_fstop=.11
R=[o for o in sc.objects if o.name.startswith('R|')]
FX=[]      # parts that bend while something snaps on: bend them by the same amount as the engine does
for o in R:
    a=o.data.attributes.get('flex'); g,n=o.name.split('|')[1:3]
    if not a: continue
    k=len(o.data.vertices); f=np.empty(k*3,np.float32); b=f.copy(); a.data.foreach_get('vector',f); o.data.vertices.foreach_get('co',b); FX.append((o,b,f,[p for p in G['parts'] if p.get('flex',{}).get('part') in((g,) if g in MV else (n,))]))
def bend(p,on):
    d=on.get(p['id']); f=p['flex']
    if d is None or d<=1e-4: return 0
    x=min(1,max(0,(f['from']-d)/(f['from']-f['full']))); return x*x*(3-2*x)*min(1,d/.12)
def cam(k): a,h=math.radians(k['around']),math.radians(k['up']); t=Vector(k['target']); e=t+Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h)))*k['distance']; return e,(t-e).to_track_quat('-Z','Y').to_euler()
def spot(g,d): q=MV[g]['path']; return Vector(q[0]['move']).lerp(Vector(q[-1]['move']),d/q[-1]['at'])
def blur(v):      # real motion blur: the camera and the moving parts travel from where the shutter opens to where it closes
    sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; sc.render.motion_blur_position='CENTER'; bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
    for o in[c]+[o for o in R if o.name.split('|')[1] in MV]:
        o.cycles.use_motion_blur=True; o.animation_data_clear(); g=None if o is c else o.name.split('|')[1]
        for w,f in((v['open'],9.75),(v['close'],10.25)):
            if g is None: o.location,o.rotation_euler=cam(w['camera']); o.keyframe_insert('rotation_euler',frame=f)
            elif g not in w['parts']: continue
            else: o.location=spot(g,w['parts'][g])
            o.keyframe_insert('location',frame=f)
    sc.frame_set(10)
for v in V:
    if 'open' in v and os.path.exists(os.path.join(OUT,PRE+v['name']+'.png')): continue      # a stopped full video goes on where it was
    if len(A)>6 and v['name'] not in A[6].split(','): continue
    for o in R:
        g=o.name.split('|')[1]; on=True
        if g in MV:
            on=g in v['parts']
            if on: d=v['parts'][g]; q=MV[g]['path']; o.location=Vector(q[0]['move']).lerp(Vector(q[-1]['move']),d/q[-1]['at'])
        elif g in('loose','routed'): on=g==v['set']
        o.hide_render=not on
    for o,b,f,ps in FX: o.data.vertices.foreach_set('co',b+f*sum(bend(p,v['parts']) for p in ps)); o.data.update()
    cy.samples=int(A[3])//(2 if v.get('mid') else 1)      # in the middle of a move the engine mixes two close pictures: half the samples are enough
    k=v['camera']; a,h=math.radians(k['around']),math.radians(k['up']); t=Vector(k['target']); e=t+Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h)))*k['distance']
    c.location=e; c.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler(); cd.lens=k['lens']; cd.shift_x=-v.get('side',0)/2; cd.dof.focus_distance=k['distance']
    if 'open' in v: blur(v)
    sc.render.filepath=os.path.join(OUT,PRE+v['name']+'.png'); bpy.ops.render.render(write_still=True); print('REF',v['name'],flush=True)
