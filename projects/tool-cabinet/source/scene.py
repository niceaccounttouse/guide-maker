# Fourth test model, with 14 steps: a small tool cabinet from STL files in mm. Same table, lamps and materials as the GPS box scene.
# blender -b projects/gps-box/source/check.blend -P scene.py -- <out.blend>
import bpy,sys,math,os
OUT=os.path.abspath(sys.argv[sys.argv.index('--')+1]); D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stl'); sc=bpy.context.scene; sc.frame_set(1)
def root(o):
    while o.parent: o=o.parent
    return o.name
for o in list(sc.objects):
    if o.type in('LIGHT','CAMERA') or o.name in('table','wall') or root(o).startswith('C_spool'): continue
    bpy.data.objects.remove(o)
def ctrl(n): e=bpy.data.objects.new(n,None); sc.collection.objects.link(e); return e
def part(n,mat):
    bpy.ops.object.select_all(action='DESELECT'); bpy.ops.wm.stl_import(filepath=os.path.join(D,n+'.stl'),global_scale=.1); o=bpy.context.object; o.name=n; bpy.ops.object.transform_apply(scale=True,rotation=True,location=True)
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials[mat]); o.parent=ctrl('C_'+n)
    for f in o.data.polygons: f.use_smooth=True
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(35)
for n,m in (('cabinet', 'PETG grey'), ('drawer1', 'PETG orange'), ('drawer2', 'PETG blue'), ('drawer3', 'PETG green'), ('drawer4', 'PETG yellow'), ('drawer5', 'PETG blue'), ('drawer6', 'PETG orange'), ('tray', 'PETG blue'), ('divider', 'PETG green'), ('cup', 'PETG orange'), ('bin', 'PETG yellow'), ('dish', 'PETG grey'), ('block', 'PETG orange'), ('shelf_left', 'PETG green'), ('shelf_right', 'PETG yellow')): part(n,m)
W=ctrl('C_wire'); cu=bpy.data.curves.new('pencil','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.35; cu.bevel_resolution=6; cu.use_fill_caps=True; s=cu.splines.new('POLY'); s.points.add(1); s.points[0].co=(-13,-9,.35,1); s.points[1].co=(-11.5,0,.35,1)
o=bpy.data.objects.new('pencil',cu); sc.collection.objects.link(o); o.parent=W; cu.materials.append(bpy.data.materials['Steel'])
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SCENE OK',[(o.name,[round(x,2) for x in o.dimensions]) for o in sc.objects if o.type=='MESH' and o.parent and o.parent.name[2:]==o.name])
