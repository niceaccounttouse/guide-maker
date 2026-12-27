# blender -b -P blender/denoise.py -- <build> <a-b>   cleans the noise in the baked light (Open Image Denoise, inside Blender)
# reads light_XX.npy / table_XX.npy, writes them to <build>/clean/. The raw bakes are kept.
import bpy,sys,os,time,numpy as np
A=sys.argv[sys.argv.index('--')+1:]; O=A[0]; a,b=map(int,(A[1].split('-')*2)[:2]); C=os.path.join(O,'clean'); os.makedirs(C,exist_ok=True)
sc=bpy.context.scene; sc.render.threads_mode='FIXED'; sc.render.threads=4; sc.render.resolution_percentage=100; sc.render.use_compositing=True
s=sc.render.image_settings; s.file_format='OPEN_EXR'; s.color_depth='32'; s.color_mode='RGBA'
def fill(a):
    m=(np.abs(a).sum(2)>1e-5).astype(np.float32); st=[(a*m[...,None],m)]
    while min(st[-1][1].shape)>4:
        c,w=st[-1]; f=lambda x:x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2]; c2,w2=f(c),f(w); st.append((c2/np.maximum(w2,1)[...,None],np.minimum(w2,1)))
    up=st[-1][0]
    for c,w in st[-2::-1]: up=np.repeat(np.repeat(up,2,0),2,1); up=c+up*(1-w)[...,None]
    return np.where(m[...,None]>0,a,up),m
def img(n,x):
    h,w=x.shape[:2]; i=bpy.data.images.new(n,w,h,float_buffer=True); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.dstack([x,np.ones((h,w),np.float32)]).astype(np.float32).ravel()); i.update(); i.pack(); return i
def run(x,nrm=None):
    h,w=x.shape[:2]; t=bpy.data.node_groups.new('c','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); sc.compositing_node_group=t
    N=t.nodes.new; i=N('CompositorNodeImage'); i.image=img('l',x); d=N('CompositorNodeDenoise'); o=N('NodeGroupOutput'); t.links.new(i.outputs[0],d.inputs['Image']); t.links.new(d.outputs[0],o.inputs[0])
    # a plain white color picture tells the denoiser there is no texture here, so all grain is noise
    v=N('CompositorNodeImage'); v.image=img('a',np.full_like(x,.8)); t.links.new(v.outputs[0],d.inputs['Albedo'])
    if nrm is not None: j=N('CompositorNodeImage'); j.image=img('n',nrm); t.links.new(j.outputs[0],d.inputs['Normal'])
    sc.render.resolution_x,sc.render.resolution_y=w,h; f=os.path.abspath(os.path.join(C,'tmp_%s.exr'%A[1])); sc.render.filepath=f; bpy.ops.render.render(write_still=True)
    r=bpy.data.images.load(f); r.colorspace_settings.name='Non-Color'; p=np.empty(w*h*4,np.float32); r.pixels.foreach_get(p); p=p.reshape(h,w,4)[...,:3].copy()
    for im in list(bpy.data.images): bpy.data.images.remove(im)
    bpy.data.node_groups.remove(t); os.remove(f); return p
NM=sum(np.load(os.path.join(O,f)).astype(np.float32) for f in sorted(os.listdir(O)) if f.startswith('normal_') and f.endswith('.npy'))
for i in range(a,b+1):
    t0=time.time(); x=np.load(O+'/light_%02d.npy'%i).astype(np.float32); y,m=fill(x); k=NM.shape[0]//x.shape[0]; n=NM[k//2::k,k//2::k]*2-1; n=np.where((np.abs(NM[k//2::k,k//2::k]).sum(2)>1e-4)[...,None],np.round(n*4)/4,0)
    r=run(y,n); np.save(C+'/light_%02d.npy'%i,np.where(m[...,None]>0,np.maximum(r,2e-4),0).astype(np.float16))
    x2=np.load(O+'/table_%02d.npy'%i).astype(np.float32); f2=np.zeros_like(x2); f2[...,2]=1; r2=run(x2,f2); np.save(C+'/table_%02d.npy'%i,np.maximum(r2,0).astype(np.float16))
    print('CLEAN',i,'mean before/after',x[m>0].mean().round(4),r[m>0].mean().round(4),'table',x2.mean().round(4),r2.mean().round(4),round(time.time()-t0,1),'s',flush=True)
