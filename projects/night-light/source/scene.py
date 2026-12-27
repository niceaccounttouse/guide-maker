# Second test model, made from nothing: a round night light. Uses the same table, lamps and materials as the GPS box scene.
# blender -b projects/gps-box/source/check.blend -P scene.py -- <out.blend>
import bpy,bmesh,sys,math,os
from mathutils import Vector
OUT=os.path.abspath(sys.argv[sys.argv.index('--')+1]); sc=bpy.context.scene; sc.frame_set(1)
def root(o):
    while o.parent: o=o.parent
    return o.name
for o in list(sc.objects):
    if o.type in('LIGHT','CAMERA') or o.name in('table','wall') or root(o).startswith('C_spool'): continue
    bpy.data.objects.remove(o)
M=lambda n:bpy.data.materials[n]
def ctrl(n): e=bpy.data.objects.new(n,None); sc.collection.objects.link(e); return e
def add(n,bm,m,p,smooth=35):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); o.parent=p; me.materials.append(M(m)); bpy.context.view_layer.objects.active=o
    for f in me.polygons: f.use_smooth=True
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(smooth); return o
def spin(prof,n=128):     # closed outline (radius, height) turned around z
    bm=bmesh.new(); R=[[bm.verts.new((r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z)) for r,z in prof] for i in range(n)]
    for i in range(n):
        for j in range(len(prof)): a,b=R[i],R[(i+1)%n]; k=(j+1)%len(prof); bm.faces.new((a[j],b[j],b[k],a[k]))
    return bm
def rod(r,z0,z1,x=0,y=0,n=64,b=.04): # solid round bar with small round edges
    bm=bmesh.new(); prof=[(r-b,z0),(r,z0+b),(r,z1-b),(r-b,z1)]; R=[[bm.verts.new((x+q*math.cos(2*math.pi*i/n),y+q*math.sin(2*math.pi*i/n),z)) for i in range(n)] for q,z in prof]
    for a,c in zip(R,R[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],c[(i+1)%n],c[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return bm
def box(x0,y0,z0,x1,y1,z1,b=.03):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES'); return bm
def cut(o,bm):
    c=add('cutter',bm,'Steel',None); m=o.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_move_to_index(modifier='b',index=0); bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
turn=lambda bm,M:(bmesh.ops.transform(bm,matrix=M,verts=bm.verts),bm)[1]
from mathutils import Matrix
X90=Matrix.Rotation(math.radians(90),4,'X')
B=ctrl('C_base'); b=add('base',spin([(0.01,0),(4.85,0),(5,.15),(5,3.95),(4.95,4),(4.75,4),(4.7,3.95),(4.7,.35),(4.65,.3),(.01,.3)]),'PETG blue',B)
cut(b,turn(rod(.86,3.5,6,0,1.3),X90))                       # round door for the battery, in front
for k,a in enumerate((90,210,330)): add('post%d'%k,rod(.38,.29,2.59,3.6*math.cos(math.radians(a)),3.6*math.sin(math.radians(a)),32),'PETG blue',B)
for k,x in enumerate((-.95,.95)): add('rail%d'%k,box(x-.1,-3.2,.29,x+.1,1.3,.9),'PETG blue',B)
W=ctrl('C_wire'); cu=bpy.data.curves.new('wire','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.19; cu.bevel_resolution=6; cu.resolution_u=20; s=cu.splines.new('BEZIER'); P=((-4.8,-.6,.75),(-7.5,-1.6,.3),(-8.6,-5.2,.2),(-11.5,-7.5,.2)); s.bezier_points.add(3)
for q,c in zip(s.bezier_points,P): q.co=c; q.handle_left_type=q.handle_right_type='AUTO'
o=bpy.data.objects.new('wire',cu); sc.collection.objects.link(o); o.parent=W; cu.materials.append(M('Cable'))
C=ctrl('C_board'); add('board',rod(4.3,2.6,2.76,n=96,b=.02),'PETG green',C); add('chip',box(-2.6,-.7,2.75,-1.2,.7,3.0),'GPS shell',C); add('ledfoot',rod(.8,2.75,2.95),'PETG grey',C); add('led',rod(.55,2.94,3.25,b=.12),'PETG yellow',C); add('can0',rod(.38,2.75,3.6,1.9,1.1,48),'Steel',C); add('can1',rod(.38,2.75,3.6,2.1,-.3,48),'Steel',C); add('sock',box(1.2,-2.6,2.75,2.6,-1.6,3.15),'GPS shell',C)
T=ctrl('C_cell'); add('cell',turn(rod(.72,-1.2,4.9,0,1.3,96,.07),X90),'PETG orange',T); add('cap',turn(rod(.725,4.2,4.92,0,1.3,96,.07),X90),'Steel',T); add('tip',turn(rod(.27,-1.4,-1.15,0,1.3,48),X90),'Gold',T)
D=ctrl('C_dome'); pr=[(4.62,4.03),(4.62,3.55),(4.58,3.5),(4.4,3.5),(4.36,3.55),(4.36,4.2)]; n=24
pr=[(4.6,3.5),(4.6,4.05),(5,4.05)]+[(5*math.cos(math.pi/2*i/n),4.2+4.6*math.sin(math.pi/2*i/n)) for i in range(n)]+[(.01,8.8),(.01,8.52)]+[(4.72*math.cos(math.pi/2*i/n),4.2+4.32*math.sin(math.pi/2*i/n)) for i in range(n-1,1,-1)]+[(4.35,4.6),(4.35,3.5)]
d=add('dome',spin(pr),'PETG orange',D)
for k in range(10): cut(d,turn(box(-.28,3.2,5.0,.28,6,7.4,.1),Matrix.Rotation(2*math.pi*k/10,4,'Z')))
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SCENE OK',[o.name for o in sc.objects if o.type=='MESH'][:40])
