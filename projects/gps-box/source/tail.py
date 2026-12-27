# ------------------------------------------------ bake
HID=T((0,0,-400)); frame=1; tracks={n:[] for n in CT if not n.startswith('spool')}; camtr=[]; flx={n:[] for n in FX}; ledt=[]; info=[]
for s in SH:
    n=round(s['d']*FPS); info.append(dict(name=s['n'],start=frame,frames=n,cap=s['cap'],clicks=[frame+c*FPS for c in s['clicks']]))
    for i in range(-1,n+1):          # one extra sample each side keeps motion blur right at the cuts
        t=i/FPS; fr=frame+i
        if i==-1: fr=frame-.5; t=-.5/FPS
        if i==n: fr=frame+n-.56; t=(n-.56)/FPS
        for k in tracks:
            m=s['p'].get(k,HID); m=m(t) if callable(m) else m; tracks[k].append((fr,m))
        camtr.append((fr,s['c'](t)))
        for k in flx: f=s['f'].get(k); flx[k].append((fr,f(t) if f else 0))
        l=s['led']; l=l(t) if callable(l) else [l]*3; ledt.append((fr,l))
    frame+=n
sc.frame_start=1; sc.frame_end=frame-1
def bag(idb,name):
    ad=idb.animation_data_create(); ac=bpy.data.actions.new(name); sl=ac.slots.new(idb.id_type,name); ad.action=ac; ad.action_slot=sl
    return ac.layers.new('L').strips.new(type='KEYFRAME').channelbag(sl,ensure=True)
def curve(cb,path,idx,pts):
    # drop repeated values to keep the file small
    fc=cb.fcurves.new(path,index=idx); keep=[p for i,p in enumerate(pts) if i in (0,len(pts)-1) or abs(p[1]-pts[i-1][1])>1e-7 or abs(p[1]-pts[i+1][1])>1e-7]
    fc.keyframe_points.add(len(keep)); fc.keyframe_points.foreach_set('co',[v for p in keep for v in p]); fc.keyframe_points.foreach_set('interpolation',[1]*len(keep)); fc.update()
def xform(o,tr):
    cb=bag(o,o.name); L=[]; Q=[]; pq=None
    for fr,m in tr:
        l,q,_=m.decompose()
        if pq and pq.dot(q)<0: q.negate()
        pq=q.copy(); L.append((fr,l)); Q.append((fr,q))
    for i in range(3): curve(cb,'location',i,[(f,v[i]) for f,v in L])
    for i in range(4): curve(cb,'rotation_quaternion',i,[(f,v[i]) for f,v in Q])
for k,tr in tracks.items(): xform(CT[k],tr)
def look(eye,tg): return T(eye)@(tg-eye).to_track_quat('-Z','Y').to_matrix().to_4x4()
xform(cam,[(f,look(c[0],c[1])) for f,c in camtr])
cb=bag(camd,'camd'); curve(cb,'lens',0,[(f,c[2]) for f,c in camtr]); curve(cb,'dof.focus_distance',0,[(f,(c[3]-c[0]).length) for f,c in camtr])
for k,v in flx.items(): cb=bag(FX[k].id_data,k+'_fx'); curve(cb,'key_blocks["flex"].value',0,v)
for k in FX: FX[k].slider_min=-1; FX[k].slider_max=1.5
for i,n in enumerate(('GPS','PWR','CEL')):
    nt=LED[n].node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); cb=bag(nt,'led'+n); curve(cb,b.inputs['Emission Strength'].path_from_id('default_value'),0,[(f,22*l[i]) for f,l in ledt])
json.dump(dict(fps=FPS,frames=frame-1,shots=info),open(os.path.join(HERE,'shots.json'),'w'),indent=1)
