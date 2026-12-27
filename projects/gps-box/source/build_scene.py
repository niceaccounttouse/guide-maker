# Builds the whole GPS-dock tutorial scene (1 Blender unit = 1 cm). blender -b --factory-startup -P build_scene.py
import bpy, bmesh, json, math, os, sys
from mathutils import Matrix, Vector, Quaternion, Euler
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,'parts')
meta=json.load(open(os.path.join(P,'meta.json'))); C=meta['const']
FPS=30
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
T=Matrix.Translation
def R(a,ax): return Matrix.Rotation(math.radians(a),4,ax)
PX=C['PX']/10; PY=[y/10 for y in C['PY']]; XC,YC=C['XC']/10,C['YC']/10; S=-C['DECK']/10
OY0,OY1=C['OY0']/10,C['OY1']/10; ZB=C['ZB']/10; ZS=C['info'][2]/10; IX=C['info'][0]/10; LX=[x/10 for x in C['LX']]; HY,HZ,YP,ZP=[C[n]/10 for n in('HY','HZ','YP','ZP')]; PI=C['PITCH']/10

# ------------------------------------------------ materials
def newmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree
    b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); return m,nt,b
def simple(n,c,rough=.5,metal=0,coat=0,bump=0,bscale=60,emit=None,estr=0,bevel=.012):
    m,nt,b=newmat(n); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    N=nt.nodes; L=nt.links; bv=N.new('ShaderNodeBevel'); bv.samples=2; bv.inputs['Radius'].default_value=bevel
    if bump:
        tc=N.new('ShaderNodeTexCoord'); no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=bscale; no.inputs['Detail'].default_value=4
        bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.01
        L.new(tc.outputs['Object'],no.inputs['Vector']); L.new(no.outputs['Fac'],bu.inputs['Height']); L.new(bv.outputs[0],bu.inputs['Normal']); L.new(bu.outputs[0],b.inputs['Normal'])
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1.3; n2.inputs['Detail'].default_value=6
        mr=N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough-.08; mr.inputs['To Max'].default_value=rough+.1
        L.new(tc.outputs['Object'],n2.inputs['Vector']); L.new(n2.outputs['Fac'],mr.inputs['Value']); L.new(mr.outputs[0],b.inputs['Roughness'])
    else: L.new(bv.outputs[0],b.inputs['Normal'])
    return m
def petg(n,c,rough=.36):
    """3D-printed look: 0.2 mm layer lines on the sides, 0.42 mm raster on flat faces; fades with distance (no moire)."""
    m,nt,b=newmat(n); N=nt.nodes; L=nt.links
    def nd(t,**k):
        x=N.new(t)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def mth(op,a,bb=None):
        x=nd('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,bb)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    tc=nd('ShaderNodeTexCoord'); sx=nd('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sx.inputs[0])
    nx=nd('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'],nx.inputs[0])
    wob=nd('ShaderNodeTexNoise'); wob.inputs['Scale'].default_value=1.7; L.new(tc.outputs['Object'],wob.inputs['Vector'])
    zz=mth('ADD',sx.outputs[2],mth('MULTIPLY',wob.outputs['Fac'],.004))
    side=mth('ABSOLUTE',mth('SINE',mth('MULTIPLY',zz,math.pi/.02)))
    top=mth('ABSOLUTE',mth('SINE',mth('MULTIPLY',mth('ADD',sx.outputs[0],sx.outputs[1]),math.pi/.042/1.414)))
    flat=mth('GREATER_THAN',mth('ABSOLUTE',nx.outputs[2]),.9)
    h=nd('ShaderNodeMix'); L.new(flat,h.inputs[0]); L.new(side,h.inputs[2]); L.new(mth('MULTIPLY',top,.45),h.inputs[3])
    cam=nd('ShaderNodeCameraData'); fd=nd('ShaderNodeMapRange'); fd.inputs['From Min'].default_value=14; fd.inputs['From Max'].default_value=48
    fd.inputs['To Min'].default_value=.42; fd.inputs['To Max'].default_value=.05; L.new(cam.outputs['View Distance'],fd.inputs['Value'])
    bv=nd('ShaderNodeBevel',samples=2); bv.inputs['Radius'].default_value=.022
    bu=nd('ShaderNodeBump'); bu.inputs['Distance'].default_value=.011; L.new(fd.outputs[0],bu.inputs['Strength']); L.new(h.outputs[0],bu.inputs['Height']); L.new(bv.outputs[0],bu.inputs['Normal']); L.new(bu.outputs[0],b.inputs['Normal'])
    n2=nd('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=.9; n2.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n2.inputs['Vector'])
    mr=nd('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=rough-.04; mr.inputs['To Max'].default_value=rough+.06; L.new(n2.outputs['Fac'],mr.inputs['Value']); L.new(mr.outputs[0],b.inputs['Roughness'])
    hs=nd('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*c,1)
    mv=nd('ShaderNodeMapRange'); mv.inputs['To Min'].default_value=.94; mv.inputs['To Max'].default_value=1.06; L.new(n2.outputs['Fac'],mv.inputs['Value']); L.new(mv.outputs[0],hs.inputs['Value']); L.new(hs.outputs[0],b.inputs['Base Color'])
    b.inputs['Subsurface Weight'].default_value=.0; b.inputs['Specular IOR Level'].default_value=.5
    return m
def wood():
    m,nt,b=newmat('Oak'); N=nt.nodes; L=nt.links
    def nd(t,**k):
        x=N.new(t)
        for a,v in k.items(): setattr(x,a,v)
        return x
    def mth(op,a,bb=None):
        x=nd('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,bb)):
            if v is None: continue
            if isinstance(v,(int,float)): x.inputs[i].default_value=v
            else: L.new(v,x.inputs[i])
        return x.outputs[0]
    W=13.0; tc=nd('ShaderNodeTexCoord'); sp=nd('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0])
    yy=mth('DIVIDE',mth('ADD',sp.outputs[1],5.2),W); bid=mth('FLOOR',yy); fr=mth('FRACT',yy)
    wn=nd('ShaderNodeTexWhiteNoise',noise_dimensions='1D'); L.new(bid,wn.inputs['W'])
    co=nd('ShaderNodeCombineXYZ'); L.new(mth('ADD',sp.outputs[0],mth('MULTIPLY',wn.outputs['Value'],170)),co.inputs[0]); L.new(sp.outputs[1],co.inputs[1]); L.new(mth('MULTIPLY',wn.outputs['Value'],60),co.inputs[2])
    def noise(scale,sc3,det,dist=0,rgh=.55):
        mp=nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc3; L.new(co.outputs[0],mp.inputs[0])
        n=nd('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dist; n.inputs['Roughness'].default_value=rgh; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    big=noise(1,(.022,.22,.22),4,.6); ring=mth('ABSOLUTE',mth('SINE',mth('MULTIPLY',big,42)))      # cathedral growth rings
    fib=noise(1,(.55,9,9),6,.0,.65); pore=noise(1,(1.6,34,34),3,0,.6)
    f=mth('ADD',mth('MULTIPLY',ring,.34),mth('MULTIPLY',fib,.66))
    cr=nd('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.22; e[0].color=(.13,.062,.026,1); e[1].position=.78; e[1].color=(.40,.235,.118,1); x=e.new(.5); x.color=(.27,.145,.066,1); L.new(f,cr.inputs[0])
    pr=nd('ShaderNodeMapRange'); pr.inputs['From Min'].default_value=.34; pr.inputs['From Max'].default_value=.47; pr.inputs['To Min'].default_value=.45; L.new(pore,pr.inputs['Value'])
    seam=nd('ShaderNodeMapRange'); seam.inputs['From Min'].default_value=.0; seam.inputs['From Max'].default_value=.011; edge=mth('MINIMUM',fr,mth('SUBTRACT',1,fr)); L.new(edge,seam.inputs['Value'])
    tone=mth('ADD',mth('MULTIPLY',wn.outputs['Value'],.34),.80)
    hs=nd('ShaderNodeHueSaturation'); L.new(cr.outputs[0],hs.inputs['Color']); L.new(mth('MULTIPLY',mth('MULTIPLY',tone,pr.outputs[0]),mth('ADD',mth('MULTIPLY',seam.outputs[0],.85),.15)),hs.inputs['Value']); hs.inputs['Saturation'].default_value=.92; L.new(hs.outputs[0],b.inputs['Base Color'])
    mr=nd('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.62; mr.inputs['To Max'].default_value=.40; L.new(fib,mr.inputs['Value']); L.new(mr.outputs[0],b.inputs['Roughness'])
    h=mth('ADD',mth('MULTIPLY',seam.outputs[0],6),mth('ADD',pr.outputs[0],mth('MULTIPLY',fib,.6)))
    bu=nd('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.012; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    return m
M=dict(box=petg('PETG grey',(.27,.285,.30),.42), org=petg('PETG orange',(.80,.115,.006),.40), cut=simple('Cut box',(.74,.73,.69),.6,bump=.1), cutg=simple('Cut GPS',(.10,.16,.24),.55,bump=.1), cuth=simple('Cut holder',(.95,.42,.12),.6,bump=.1), tape=simple('Cloth tape',(.72,.74,.72),.9,bump=.8,bscale=60),
  gps=simple('GPS shell',(.018,.018,.02),.5,bump=.35,bscale=120), glass=simple('GPS glass',(.004,.004,.005),.07,coat=1), rub=simple('Flap rubber',(.02,.02,.022),.62,bump=.2,bscale=140),
  white=simple('White print',(.75,.75,.74),.55), black=simple('Label ink',(.01,.01,.01),.6), steel=simple('Steel',(.62,.62,.64),.22,1), gold=simple('Gold',(.9,.6,.22),.25,1),
  cable=simple('Cable',(.013,.013,.014),.42,bump=.08,bscale=30), plug=simple('Plug TPE',(.017,.017,.019),.47,bump=.18,bscale=150,bevel=.02), dark=simple('Port black',(.006,.006,.006),.5), wood=wood(),
  wall=simple('Wall',(.10,.115,.13),.9,bump=.3,bscale=.8), paint=simple('Paint pen',(.72,.74,.74),.5))
LED={}
for n,c in (('GPS',(.02,.2,1)),('PWR',(1,.015,.005)),('CEL',(.01,1,.04))): LED[n]=simple('LED '+n,(.03,.03,.03),.3,emit=c,estr=0)

# ------------------------------------------------ geometry helpers
def link(me,name,mat,parent=None,ml=None):
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if mat: me.materials.clear(); me.materials.append(mat)
    if parent: o.parent=parent
    if ml is not None: o.matrix_local=ml
    return o
def smooth(o,a=32):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(a))
def rbox(name,a,b,r,mat,seg=5,parent=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); a=Vector(a); b=Vector(b); c=(a+b)/2; d=b-a
    for v in bm.verts: v.co=Vector((v.co.x*d.x,v.co.y*d.y,v.co.z*d.z))+c
    if r: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=r,segments=seg,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(me,name,mat,parent); smooth(o,40); return o
def rr(w,h,r,n=8):      # rounded rectangle loop
    r=min(r,w/2-1e-4,h/2-1e-4); out=[]
    for cx,cy,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            a=math.radians(a0+90*i/n); out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return out
def loft(name,secs,mat,parent=None,ml=None,hole=None,ang=35):
    """secs: (z,w,h,r) list. hole=(w,h,r,depth) opens a pocket in the +z end."""
    bm=bmesh.new(); loops=[[bm.verts.new((x,y,z)) for x,y in rr(w,h,r)] for z,w,h,r in secs]; n=len(loops[0])
    if hole:
        w,h,r,d=hole; zt=secs[-1][0]
        loops+=[[bm.verts.new((x,y,zt)) for x,y in rr(w,h,r)],[bm.verts.new((x,y,zt-d)) for x,y in rr(w,h,r)]]
    for a,b in zip(loops,loops[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    bm.faces.new(loops[0][::-1]); bm.faces.new(loops[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(me,name,mat,parent,ml); smooth(o,ang); return o
def cyl(name,r,z0,z1,mat,parent=None,ml=None,n=48):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r,radius2=r,depth=z1-z0)
    for v in bm.verts: v.co.z+=(z0+z1)/2
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=link(me,name,mat,parent,ml); smooth(o); return o
def boolean(o,cutter,op='DIFFERENCE',rm=True):
    md=o.modifiers.new('b','BOOLEAN'); md.object=cutter; md.operation=op; md.solver='EXACT'
    try: md.material_mode='TRANSFER'
    except Exception: pass
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    if rm: bpy.data.objects.remove(cutter)
FONT=None
for f in ('arialbd.ttf','segoeuib.ttf'):
    if os.path.exists('C:/Windows/Fonts/'+f): FONT=bpy.data.fonts.load('C:/Windows/Fonts/'+f); break
def text(s,size,mat,parent,org,xd,yd,depth=.002,font=None):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.extrude=depth; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.font=font or FONT
    o=bpy.data.objects.new('txt_'+s,cu); col.objects.link(o); cu.materials.append(mat); o.parent=parent
    x=Vector(xd); y=Vector(yd); z=x.cross(y); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=Vector(org); o.matrix_local=m; return o
CT={}
def ctrl(name):
    o=bpy.data.objects.new('C_'+name,None); o.empty_display_size=.3; col.objects.link(o); o.rotation_mode='QUATERNION'; CT[name]=o; return o
def stl(k):
    bpy.ops.wm.stl_import(filepath=os.path.join(P,k+'.stl'),global_scale=.1); o=bpy.context.selected_objects[0]
    o.data.transform(o.matrix_world); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.dissolve_limit(bm,angle_limit=.002,verts=bm.verts,edges=bm.edges); bm.to_mesh(o.data); bm.free()
    me=o.data; bpy.data.objects.remove(o); return me
def inv(k):
    m=Matrix(meta[k]); m[3][3]=1
    for i in range(3): m[i][3]/=10
    return m
exec(open(os.path.join(HERE,'parts_check.py'),encoding='utf8').read())
# ------------------------------------------------ GPS tracker (slot frame: port down -z, back +y, bottom end +x)
def make_gps(k):
    c=ctrl('gps%d'%k); py=PY[0]
    full=rbox('shell%d'%k,(.04,.04,0),(7.83,2.71,3.99),.26,M['gps'],8,c)
    boolean(full,rbox('q',(PX-.59,py-.32,-.5),(PX+.89,py+.32,.2),.05,M['gps'],3))
    boolean(full,loft('q',[(-.5,.92,.34,.17),(.92,.92,.34,.17)],M['dark'],None,T((PX,py,0))))
    boolean(full,rbox('q',(-1,1.095,-1),(9,1.115,5),0,M['dark']),rm=True) if False else None
    # seam: thin ring groove
    ring=rbox('q',(-1,1.09,-1),(9,1.112,5),0,M['dark']); core=rbox('q2',(.075,1,.035),(7.795,1.3,3.955),.2,M['dark'],4); boolean(ring,core); boolean(full,ring); smooth(full,35)
    loft('usbshell%d'%k,[(.19,.90,.32,.16),(.88,.90,.32,.16)],M['steel'],c,T((PX,py,0))@R(180,'X')@T((0,0,-1.07)),hole=(.845,.262,.13,.66))
    rbox('tongue%d'%k,(PX-.33,py-.035,.27),(PX+.33,py+.035,.86),.01,M['dark'],2,c)
    for i in range(8):
        x=PX-.25+i*.0714
        for s in (-1,1): rbox('pin',(x-.013,py+s*.036-.003,.29),(x+.013,py+s*.036+.003,.7),0,M['gold'],1,c)
    # SIM door + screws
    rbox('sim%d'%k,(2.55,py-.29,-.008),(5.2,py+.29,.05),.02,M['gps'],2,c); rbox('simicon',(3.8,py-.1,-.012),(3.97,py+.1,.02),.01,M['dark'],1,c)
    for x in (2.83,4.92):
        cyl('screw',.17,-.022,.05,M['steel'],c,T((x,py,0)))
        for a in (20,110): o=rbox('x',(-.1,-.018,-.026),(.1,.018,-.02),0,M['dark'],1,c); o.matrix_local=T((x,py,0))@R(a,'Z')
    # front glass, button, texts
    g=rbox('glass%d'%k,(.55,.015,.28),(7.32,.12,3.71),.045,M['glass'],3,c)
    b=rbox('btn%d'%k,(5.05,-.002,1.3),(6.45,.05,2.7),.02,M['glass'],3,c); b.data.materials.clear(); b.data.materials.append(M['gps'])
    rbox('tape%d'%k,(3.05,-.012,.75),(4.3,.05,3.45),.008,M['tape'],2,c)
    for i,n in enumerate(('GPS','PWR','CEL')):
        text(n,.30,M['white'],c,(1.15+i*.62,.013,1.35),(0,0,1),(-1,0,0)); cyl('led_'+n,.055,0,.012,LED[n],c,T((1.15+i*.62,.015,.8))@R(90,'X'))
    # back label
    rbox('label%d'%k,(1.2,2.70,.65),(6.6,2.716,3.35),.004,M['white'],1,c); text('GL320MG',.42,M['black'],c,(1.75,2.718,2.0),(0,0,-1),(-1,0,0))
    x=2.4
    for i in range(34): w=.02+.03*((i*7)%3); rbox('bar',(2.3,2.712,.95+i*.062),(2.75,2.7185,.95+i*.062+w*.8),0,M['black'],1,c)
    for i in range(5): rbox('ln',(3.2+i*.42,2.712,.95),(3.3+i*.42,2.7185,2.2+.35*((i*5)%3)),0,M['black'],1,c)
    try: f=bpy.data.fonts.load('C:/Windows/Fonts/segoeprb.ttf',check_existing=True)
    except Exception: f=None
    text(str(k+1),.85,M['paint'],c,(6.9,.6,-.002),(1,0,0),(0,-1,0),.003,f)
    fl=ctrl('flap%d'%k); rbox('flapm%d'%k,(-1.46,-.305,.005),(-.02,.305,.17),.05,M['rub'],4,fl); text('USB',.26,M['gps'],fl,(-.74,0,.004),(1,0,0),(0,-1,0),.008)
    rbox('hinge',(-.12,-.08,.02),(.05,.08,.1),.02,M['rub'],2,fl)
for k in range(3): make_gps(k)

# ------------------------------------------------ cable + plugs
def make_plug(name):
    c=ctrl(name)
    secs=[(-2.75,.42,.42,.21)]
    z=-2.7
    for i in range(4): secs+=[(z,.56,.50,.24),(z+.09,.56,.50,.24),(z+.10,.47,.44,.21),(z+.17,.47,.44,.21)]; z+=.18
    secs+=[(-1.95,.62,.48,.2),(-1.6,.94,.5,.2),(-1.45,1.0,.5,.17),(.14,1.0,.5,.17),(.185,.97,.47,.16),(.2,.92,.42,.14)]
    loft(name+'_h',secs,M['plug'],c,ang=28)
    loft(name+'_s',[(.15,.826,.24,.12),(.80,.826,.24,.12),(.835,.80,.215,.107)],M['steel'],c,hole=(.70,.13,.064,.55))
    rbox(name+'_mark',(-.02,-.253,-1.0),(.02,-.248,-.5),.003,M['gps'],1,c); return c
for k in range(3): make_plug('plug%d'%k)
make_plug('chg')
soc=ctrl('socket')      # local +z = mating face at z=0
loft('soc_h',[(-3.15,1.05,.46,.2),(-3.1,1.12,.5,.2),(-2.55,1.12,.5,.2),(-2.5,1.3,.7,.17),(-.05,1.3,.7,.17),(-.015,1.27,.67,.16),(0,1.22,.62,.15)],M['plug'],soc,hole=(.90,.32,.16,.8))
loft('soc_s',[(-.85,.895,.315,.157),(-.02,.895,.315,.157)],M['steel'],soc,hole=(.845,.262,.13,.78)); rbox('soc_t',(-.33,-.035,-.8),(.33,.035,-.12),.01,M['dark'],2,soc)
for i in range(4):
    for s in (-1,1): rbox('rg',(-.28+i*.16,s*.352-.012,-2.3),(-.2+i*.16,s*.352+.012,-1.7),.01,M['plug'],2,soc)
def cable(name,a,pa,b,pb,mids,rad=.19,ha=1.6):
    """bezier with hooked points: a/b = (ctrl, local pos, local dir)"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=8; cu.resolution_u=40; cu.materials.append(M['cable']); cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(mids)+1); o=bpy.data.objects.new(name,cu); col.objects.link(o)
    hooks=[]
    for i,(par,loc,d,h) in enumerate([(a,pa[0],pa[1],ha)]+[(m,(0,0,0),(1,0,0),1.9) for m in mids]+[(b,pb[0],pb[1],ha)]):
        e=bpy.data.objects.new(name+'_e%d'%i,None); e.empty_display_size=.1; col.objects.link(e); e.parent=par
        x=Vector(d).normalized(); q=x.to_track_quat('X','Z'); e.matrix_local=T(loc)@q.to_matrix().to_4x4()
        bp=sp.bezier_points[i]; bp.handle_left_type=bp.handle_right_type='FREE'; bp.co=(0,0,0); bp.handle_left=(-h,0,0); bp.handle_right=(h,0,0); hooks.append(e)
    o.cycles.use_motion_blur=False
    for i,e in enumerate(hooks):
        md=o.modifiers.new('h%d'%i,'HOOK'); md.object=e; md.vertex_indices_set([i*3,i*3+1,i*3+2]); md.matrix_inverse=Matrix.Identity(4)
    return o
for k in range(3):
    m1,m2=ctrl('m%da'%k),ctrl('m%db'%k)
    cable('cable%d'%k,soc,(((k-1)*.33,0,-3.0),(0,0,-1)),CT['plug%d'%k],((0,0,-2.7),(0,0,1)),[m1,m2])
cm=ctrl('cm'); ce=ctrl('ce'); cable('cable_chg',CT['chg'],((0,0,-2.7),(0,0,-1)),ce,((0,0,0),(1,0,0)),[cm],.2,3)

# ------------------------------------------------ set
tbl=rbox('table',(-90,-60,-3),(90,70,0),.3,M['wood'],3)
rbox('wall',(-200,105,-60),(200,108,160),0,M['wall'],1)
def spool(x,y,mat,rot):
    e=ctrl('spool%d'%int(x)); e.matrix_world=T((x,y,10))@R(rot,'Z')@R(90,'X')
    for z in (-3.2,2.9):
        o=cyl('sp',10,z,z+.3,M['gps'],e,n=96)
        for a in range(6): boolean(o,cyl('q',1.7,-5,5,M['gps'],e,T((6.2*math.cos(a*math.pi/3),6.2*math.sin(a*math.pi/3),0))))
    for o in e.children: o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons))
    bm=bmesh.new(); n=160; rows=36; vs=[]
    for i in range(rows):
        for q in range(5):
            z=-2.9+5.8*(i+q/5)/rows; r=8.4+.075*math.sin(math.pi*q/5); vs.append([bm.verts.new((r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),z)) for j in range(n)])
    for a,b in zip(vs,vs[1:]):
        for j in range(n): bm.faces.new((a[j],a[(j+1)%n],b[(j+1)%n],b[j]))
    me=bpy.data.meshes.new('fil'); bm.to_mesh(me); bm.free(); o=link(me,'fil',mat,e); smooth(o,60)
spool(-27,34,M['org'],25); spool(33,44,M['box'],-30)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles','studiolights','world','interior.exr'))
mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(60)); tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],env.inputs[0]); nt.links.new(env.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.45
def area(n,loc,tgt,sx,sy,pw,c):
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=pw; l.color=c; o=bpy.data.objects.new(n,l); col.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area('key',(-38,-6,36),(0,0,3),30,30,15500,(1,.93,.84)); area('rim',(30,40,30),(0,0,3),34,12,12000,(.8,.9,1)); area('fill',(28,-40,24),(0,0,3),40,24,4200,(1,.97,.93)); area('wallwash',(0,70,60),(0,106,20),90,10,9000,(1,.82,.62))
camd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',camd); col.objects.link(cam); sc.camera=cam; cam.rotation_mode='QUATERNION'; camd.dof.use_dof=True; camd.clip_end=1000; camd.clip_start=.1; camd.dof.aperture_fstop=.11

exec(open(os.path.join(HERE,'animate_check.py'),encoding='utf8').read())
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=20; cy.use_adaptive_sampling=False; cy.use_denoising=True; cy.max_bounces=5; cy.glossy_bounces=3; cy.diffuse_bounces=2; cy.transmission_bounces=2; cy.sample_clamp_indirect=6
try: cy.denoiser='OPTIX'
except Exception as e: print(e)
sc.render.use_persistent_data=True; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.3
try: sc.view_settings.look='AgX - Medium High Contrast'
except Exception as e: print(e)
sc.render.resolution_x=1920; sc.render.resolution_y=1080; sc.render.fps=FPS; sc.render.image_settings.file_format='PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'check.blend')); print('SAVED',sc.frame_end)
