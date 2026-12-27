# Reads steps.json + the scene, joins every group into one object, makes light UVs, writes build/<project>/bake.blend and geometry.
# blender -b <scene.blend> -P prep.py -- <project folder> <build folder>
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
PRJ,OUT=sys.argv[sys.argv.index('--')+1:][:2]; os.makedirs(OUT,exist_ok=True)
G=json.load(open(os.path.join(PRJ,'steps.json'),encoding='utf8')); sc=bpy.context.scene
# a copied .blend loses its relative links: find fonts and the room picture again
for f in bpy.data.fonts:
    n=f.filepath.replace('\\','/').split('/')[-1]; q='C:/Windows/Fonts/'+n
    if n and n!='<builtin>' and os.path.exists(q):
        new=bpy.data.fonts.load(q)
        for c in bpy.data.curves:
            if getattr(c,'font',None)==f: c.font=new
for i in bpy.data.images:
    n=i.filepath.replace('\\','/').split('/')[-1]; q=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','studiolights','world',n)
    if n and not os.path.exists(bpy.path.abspath(i.filepath)):
        if os.path.exists(q): i.filepath=q; i.reload(); print('IMAGE',q,i.size[:])
        else: print('MISSING IMAGE',i.name,i.filepath)
DECAL=('txt_','bar','ln','rg','tk','pin','x.','simicon','plug0_mark','plug1_mark','plug2_mark')
def root(o):
    while o.parent: o=o.parent
    return o.name
def isdecal(n): return n=='x' or any(n.startswith(d) for d in DECAL)
def grab(controllers,objects,frame):
    sc.frame_set(frame); dg=bpy.context.evaluated_depsgraph_get(); out=[]
    for o in list(sc.objects):
        if o.type not in('MESH','FONT','CURVE') or not (root(o) in controllers or o.name in objects): continue
        e=o.evaluated_get(dg); mw=e.matrix_world.copy()
        if mw.translation.z<-100: continue
        me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); fx=None
        if o.type=='MESH' and o.data.shape_keys and 'flex' in o.data.shape_keys.key_blocks:
            k=o.data.shape_keys.key_blocks; n=len(o.data.vertices); a=np.empty(n*3); b=a.copy(); k['Basis'].data.foreach_get('co',a); k['flex'].data.foreach_get('co',b)
            fx=(b-a).reshape(-1,3)@np.array(mw.to_3x3()).T; me.vertices.foreach_set('co',a)
        N=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',N)
        me.transform(mw); wn=N.reshape(-1,3)@np.array(mw.to_3x3().inverted())      # normals go with inverse transpose
        out.append(dict(name=o.name,me=me,mw=mw,fx=fx,N=wn/np.maximum(1e-9,np.linalg.norm(wn,axis=1))[:,None]))
    return out
groups={k:grab(v['controllers'],v.get('objects',[]),G['scene']['sets'][v.get('set','routed')]) for k,v in G['groups'].items()}
for p in G['parts']: groups[p['id']]=grab(p['controllers'],p.get('objects',[]),G['scene']['sets']['routed'])
# ---- one receiver object per source object, UVs packed together, small labels borrow the UV of what they sit on
col=bpy.data.collections.new('BAKE'); sc.collection.children.link(col); R=[]
for g,items in groups.items():
    for it in items:
        me=it['me']; [me.uv_layers.remove(u) for u in list(me.uv_layers)]; me.uv_layers.new(name='LM'); o=bpy.data.objects.new('R|%s|%s'%(g,it['name']),me); col.objects.link(o); it['o']=o; it['fx'] is not None and np.abs(it['fx']).max()>1e-5 and me.attributes.new('flex','FLOAT_VECTOR','POINT').data.foreach_set('vector',it['fx'].astype(np.float32).ravel()); it['decal']=isdecal(it['name']); R.append((g,it))
        try: o.cycles.use_motion_blur=False
        except Exception: pass
H=[it['o'] for g,it in R if not it['decal']]
def unwrap(objs,ang):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(ang),island_margin=.002,area_weight=0,correct_aspect=True,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
it_print=lambda o:any(m and m.name.startswith('PETG') for m in o.data.materials)
def selfoverlap(o,N=2048):
    # drawn area against true area: if faces of one piece land on each other, some of it goes missing
    me=o.data; me.calc_loop_triangles(); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['LM'].data.foreach_get('uv',uv); lp=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('loops',lp); t=uv.reshape(-1,2)[lp].reshape(-1,3,2); t=(t-t.min((0,1)))/np.ptp(t,axis=(0,1)).max()*(N-1)
    c=np.zeros((N,N),np.uint8)
    for q in t:
        x0,y0=np.floor(q.min(0)).astype(int); x1,y1=np.ceil(q.max(0)).astype(int)+1; X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); e=[(q[(i+1)%3,0]-q[i,0])*(Y-q[i,1])-(q[(i+1)%3,1]-q[i,1])*(X-q[i,0]) for i in range(3)]
        m=((e[0]>1e-3)&(e[1]>1e-3)&(e[2]>1e-3))|((e[0]<-1e-3)&(e[1]<-1e-3)&(e[2]<-1e-3)); w=c[y0:y1,x0:x1]; w+=m[:w.shape[0],:w.shape[1]].astype(np.uint8)
    return (c>1).sum()/max(1,(c>0).sum())
for o in H:
    best=None
    for ang in (60,40,25,12,5):
        unwrap([o],ang); r=selfoverlap(o)
        if r<(.0005 if it_print(o) else .04): break
    if ang<60: print('UV',o.name,'angle',ang,'overlap %.4f'%r)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in H]; bpy.context.view_layer.objects.active=H[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0022,rotate=True,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
for g,items in groups.items():
    V=[];F=[];U=[]
    for it in items:
        if it['decal']: continue
        me=it['me']; me.calc_loop_triangles(); k=len(V); V+=[v.co.copy() for v in me.vertices]; uv=me.uv_layers['LM'].data
        for t in me.loop_triangles: F.append([k+i for i in t.vertices]); U.append([uv[l].uv.copy() for l in t.loops])
    tree=BVHTree.FromPolygons(V,F) if F else None
    for it in items:
        if not it['decal']: continue
        me=it['me']; uv=me.uv_layers['LM'].data
        for p in me.polygons:
            hit=tree.find_nearest(p.center); a,b,c=[V[i] for i in F[hit[2]]]; ua,ub,uc=U[hit[2]]
            e1,e2=b-a,c-a; d11,d12,d22=e1.dot(e1),e1.dot(e2),e2.dot(e2); D=d11*d22-d12*d12 or 1e-12
            q=hit[0]-a; x,y=q.dot(e1),q.dot(e2); v=(d22*x-d12*y)/D; w=(d11*y-d12*x)/D
            for l in p.loop_indices: uv[l].uv=ua*(1-v-w)+ub*v+uc*w       # one light value for the whole tiny face
# ---- geometry file: groups by object (printed parts need their own layer direction) or by material
def mats(o): return [m.name if m else 'none' for m in o.data.materials] or ['none']
blob=bytearray(); draws=[]
def put(a):
    while len(blob)%4: blob.append(0)
    s=len(blob); blob.extend(a.tobytes()); return [s,a.size]
acc={}
for g,it in R:
    me=it['me']; me.calc_loop_triangles(); T=me.loop_triangles; n=len(T)
    if not n: continue
    lp=np.empty(n*3,int); T.foreach_get('loops',lp); mi=np.empty(n,int); T.foreach_get('material_index',mi); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi)
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['LM'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); nm=mats(it['o'])
    fx=it['fx'] if it['fx'] is not None else np.zeros_like(co)
    for m in np.unique(mi):
        L=lp.reshape(-1,3)[mi==m].ravel(); name=nm[min(m,len(nm)-1)]; printed=name.startswith('PETG')
        key=(g,name,it['name'] if printed else ''); acc.setdefault(key,dict(rows=[],mw=it['mw'],flex=it['fx'] is not None))['rows'].append(np.hstack([co[vi[L]],it['N'][L],uv[L],fx[vi[L]]]).astype(np.float32))
for (g,name,ob),d in acc.items():
    A=np.vstack(d['rows']); q=np.round(A*np.array([5e3]*3+[200]*3+[2e4]*2+[5e3]*3)).astype(np.int64); _,ix,iv=np.unique(q,axis=0,return_index=True,return_inverse=True); B=A[ix]; iv=iv.ravel()
    tri=iv.reshape(-1,3); tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
    r=dict(group=g,material=name,object=ob,pos=put(B[:,:3].copy()),nor=put(np.round(B[:,3:6]*32767).astype(np.int16)),uv=put(np.round(np.clip(B[:,6:8],0,1)*65535).astype(np.uint16)),idx=put(tri.astype(np.uint32).ravel()))
    if d['flex'] and np.abs(B[:,8:]).max()>1e-5: r['flex']=put(B[:,8:].copy())
    if ob: r['toObject']=[list(x) for x in d['mw'].inverted()]
    draws.append(r); print('DRAW',g,name,ob,len(B),len(tri))
M={}
for n in {d['material'] for d in draws}:
    b=next(x for x in bpy.data.materials[n].node_tree.nodes if x.type=='BSDF_PRINCIPLED'); I=b.inputs; hs=[x for x in bpy.data.materials[n].node_tree.nodes if x.type=='HUE_SAT']; mr=[l.from_node for l in I['Roughness'].links]
    c=hs[0].inputs['Color'].default_value if hs else I['Base Color'].default_value
    ro=(mr[0].inputs['To Min'].default_value+mr[0].inputs['To Max'].default_value)/2 if mr else I['Roughness'].default_value
    M[n]=dict(color=list(c)[:3],rough=ro,metal=I['Metallic'].default_value,coat=I['Coat Weight'].default_value,printed=n.startswith('PETG'))
open(os.path.join(OUT,'geo.bin'),'wb').write(blob); json.dump(dict(draws=draws,materials=M),open(os.path.join(OUT,'geo.json'),'w'))
# ---- simple stand-ins for the far spools, then hide the originals
keep={'table','wall'}; far=[]
for o in list(sc.objects):
    if o.type not in('MESH','FONT','CURVE') or o.name.startswith('R|'): continue
    if o.name in keep: continue
    if root(o).startswith('C_spool'):
        if o.name.startswith('fil'):
            bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=False,segments=96,radius1=8.44,radius2=8.44,depth=5.8); mt=o.data.materials[0]; me=bpy.data.meshes.new('filsimple'); bm.to_mesh(me); bm.free(); me.materials.append(mt); me.shade_smooth(); q=bpy.data.objects.new('S|'+o.name,me); col.objects.link(q); q.matrix_world=o.matrix_world.copy(); far.append(q); o.hide_render=True
        else: far.append(o)
        continue
    o.hide_render=True
json.dump([o.name for o in far],open(os.path.join(OUT,'far.json'),'w'))
sc.frame_set(G['scene']['sets']['routed']); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(OUT),'bake.blend')); print('PREP OK',len(R),'objects',len(blob)/1e6,'MB')
