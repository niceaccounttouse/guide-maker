# Test files: writes the parts of a small desk box as STL files in mm, like a slicer or Fusion would.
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
base=box('base',-60,60,-40,40,0,50,1); do(base,box('c',-57,57,-37,37,27,60,0),'DIFFERENCE'); do(base,box('c',-57,57,-45,37,3,24,0),'DIFFERENCE')
dr=box('drawer',-56,56,-44,36,3.2,23,.6); do(dr,box('c',-54,54,-41,34,5.2,30,0),'DIFFERENCE'); do(dr,box('c',-14,14,-46,-39,15,30,2),'DIFFERENCE')
dv=box('divider',-56,56,-1,1,27.1,48,.3); do(dv,box('c',-1,1,-36,36,27.1,48,.3),'UNION'); do(dv,box('c',27,29,-36,1,27.1,48,.3),'UNION')
lid=box('lid',-60,60,-40,40,50.1,53.5,1); do(lid,box('c',-56,56,-36,36,48.5,51,.3),'UNION'); do(lid,rod('c',3.6,40,60),'DIFFERENCE')
kn=rod('knob',10,53.6,66,2); do(kn,rod('c',3.2,49,55),'UNION')
for o in(base,dr,dv,lid,kn):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.wm.stl_export(filepath=os.path.join(OUT,o.name+'.stl'),export_selected_objects=True); print('STL',o.name,[round(x,1) for x in o.dimensions],len(o.data.polygons))
