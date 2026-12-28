# Test files: writes the parts of a small tool cabinet as STL files in mm, like a slicer or Fusion would.
# blender -b --factory-startup -P make_stl.py
import bpy,bmesh,os,math
from mathutils import Vector
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stl')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def obj(n,bm):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
def box(n,x0,x1,y0,y1,z0,z1,b=.3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=3,affect='EDGES')
    return obj(n,bm)
def rod(n,r,z0,z1,b=.3,s=96):
    bm=bmesh.new(); R=[[bm.verts.new((q*math.cos(2*math.pi*i/s),q*math.sin(2*math.pi*i/s),z)) for i in range(s)] for q,z in((r-b,z0),(r,z0+b),(r,z1-b),(r-b,z1))]
    for a,c in zip(R,R[1:]):
        for i in range(s): bm.faces.new((a[i],a[(i+1)%s],c[(i+1)%s],c[i]))
    bm.faces.new(R[0]); bm.faces.new(R[-1]); return obj(n,bm)
def do(a,b,op):
    m=a.modifiers.new('b','BOOLEAN'); m.operation=op; m.object=b; m.solver='EXACT'; bpy.context.view_layer.objects.active=a; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(b)
def xrod(n,r,x0,x1,y,z): o=rod(n,r,x0,x1,.2,48); o.data.transform(__import__('mathutils').Matrix.Translation((0,y,z))@__import__('mathutils').Matrix.Rotation(math.pi/2,4,'Y')); return o
ROW=((3,34),(37,68),(71,102)); COL=((-67,-1.5),(1.5,67)); ALL=[]
cab=box('cabinet',-70,70,-45,45,0,105,1)
for z0,z1 in ROW:
    for x0,x1 in COL: do(cab,box('c',x0,x1,-60,42,z0,z1,0),'DIFFERENCE')
for s in(-1,1):
    for y in(-20,20): do(cab,xrod('c',2.7,*sorted((s*66,s*75)),y,70),'DIFFERENCE')
ALL.append(cab)
for r,(z0,z1) in enumerate(ROW):
    for c,(x0,x1) in enumerate(COL):
        m=(x0+x1)/2; d=box('drawer%d'%(r*2+c+1),x0+.5,x1-.5,-45,41,z0+.3,z1-.7,.6); do(d,box('c',x0+2.5,x1-2.5,-42,39,z0+2.3,z1+9,0),'DIFFERENCE'); do(d,box('c',m-11,m+11,-50,-39,z1-10,z1+9,2),'DIFFERENCE'); ALL.append(d)
tr=box('tray',-70,70,-45,45,105.2,130,1); do(tr,box('c',-67,67,-42,42,108,140,0),'DIFFERENCE'); ALL.append(tr)
dv=box('divider',-12,-10,-41.5,41.5,108.2,127,.3); do(dv,box('c',-11,66.5,-1,1,108.2,127,.3),'UNION'); ALL.append(dv)
cup=rod('cup',21,108.3,175,1); do(cup,rod('c',19,111,190,0.01),'DIFFERENCE'); cup.data.transform(__import__('mathutils').Matrix.Translation((-39,0,0))); ALL.append(cup)
b=box('bin',-6,62,-38,-5,108.3,124,1); do(b,box('c',-4,60,-36,-7,110.5,140,0),'DIFFERENCE'); do(b,box('c',27,29,-36.5,-6.5,109,122,0),'UNION'); ALL.append(b)
d=rod('dish',15,108.3,121,1); do(d,rod('c',13,110.5,140,.01),'DIFFERENCE'); d.data.transform(__import__('mathutils').Matrix.Translation((11,21,0))); ALL.append(d)
k=box('block',32,62,7,36,108.3,134,1.5)
for x in(39.5,47,54.5):
    for y in(14.5,28.5): h=rod('c',2.6,114,150,.01,48); h.data.transform(__import__('mathutils').Matrix.Translation((x,y,0))); do(k,h,'DIFFERENCE')
ALL.append(k)
for n,s in(('shelf_left',-1),('shelf_right',1)):
    X=lambda a,b:sorted((s*a,s*b)); q=box(n,*X(70.3,73),-32,32,48,84,.5); do(q,box('c',*X(70.3,96),-32,32,48,51,.5),'UNION'); do(q,box('c',*X(93.5,96),-32,32,48,60,.5),'UNION')
    for y in(-20,20): do(q,xrod('c',2.4,*X(66.5,72),y,70),'UNION')
    ALL.append(q)
for o in ALL:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.wm.stl_export(filepath=os.path.join(OUT,o.name+'.stl'),export_selected_objects=True); print('STL',o.name,[round(x,1) for x in o.dimensions],len(o.data.polygons))
