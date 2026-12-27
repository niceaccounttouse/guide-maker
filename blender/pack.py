# Turns the baked files into small web files. python blender/pack.py <build>  -> build/assets.json (base64)
import sys,os,json,io,base64,gzip,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
O=sys.argv[1]; ld=lambda n:np.load(os.path.join(O,n+'.npy')).astype(np.float32); A={}; meta={}
b64=lambda b:base64.b64encode(b).decode()
def webp(a,q=88,lossless=False,bits=None):      # rows stay bottom-first, the viewer expects that
    f=io.BytesIO(); Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f,'WEBP',quality=q,lossless=lossless,method=5); return b64(f.getvalue())
srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
rgb=lambda xy,z:np.dstack([xy,z])
half=lambda a:b64(gzip.compress(a.astype(np.float16).tobytes(),6))
def blur(a,k=1):      # light 3x3 smoothing that hides leftover noise, only inside each island
    w=(a.sum(2)>1e-5).astype(np.float32); num=np.zeros_like(a); den=np.zeros_like(w)
    for dy,wy in((-1,.25),(0,.5),(1,.25)):
        for dx,wx in((-1,.25),(0,.5),(1,.25)): num+=np.roll(a*w[...,None],(dy,dx),(0,1))*wy*wx; den+=np.roll(w,(dy,dx),(0,1))*wy*wx
    return np.where((w>0)[...,None],num/np.maximum(den,1e-6)[...,None],a)
def fill(a):      # spread island colors into the empty space, so blurry far views do not pick up black
    m=(np.abs(a).sum(2)>1e-4).astype(np.float32); st=[(a*m[...,None],m)]
    while st[-1][1].shape[0]>4:
        c,w=st[-1]; f=lambda x:x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2]; c2,w2=f(c),f(w); k=np.maximum(w2,1); st.append((c2/k[...,None],np.minimum(w2,1)))
    up=st[-1][0]
    for c,w in st[-2::-1]: up=np.repeat(np.repeat(up,2,0),2,1); up=c+up*(1-w)[...,None]
    return np.where(m[...,None]>0,a,up)
def soft(a,n):
    for _ in range(n*3): a=blur(a)
    return a
# ---- light pictures, stored as sqrt(light/range)
def lt(n):      # the cleaned copy if there is one that belongs to this bake
    c,r=os.path.join(O,'clean',n+'.npy'),os.path.join(O,n+'.npy')
    return np.load(c).astype(np.float32) if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(r) else blur(ld(n))
# faces thinner than one light pixel (a small rounded edge) got no light at all from Blender: give those pixels the light of the nearest spot that has some and faces the same way
def thin(M):      # M = pixels that have light in some picture. Returns pixels without light, and for each the 4 best pixels to copy from
    g=json.load(open(O+'/geo.json')); b=open(O+'/geo.bin','rb').read(); S=M.shape[0]; to=[]; fr=[]; from scipy.spatial import cKDTree
    by={}
    for d in g['draws']: by.setdefault(d['group'],[]).append(d)
    for ds in by.values():
        P_,N_,X_=[],[],[]
        for d in ds:
            f=lambda k,t:np.frombuffer(b,t,d[k][1],d[k][0]); I=f('idx',np.uint32).reshape(-1,3); p=f('pos',np.float32).reshape(-1,3)[I]; n=f('nor',np.int16).reshape(-1,3)[I]/32767.; u=f('uv',np.uint16).reshape(-1,2)[I]/65535.*S
            e=np.linalg.norm(u-np.roll(u,1,1),axis=2).max(1); v,w=u[:,1]-u[:,0],u[:,2]-u[:,0]; a=np.abs(v[:,0]*w[:,1]-v[:,1]*w[:,0])/2; k=np.ceil(np.maximum(a*8,e*4)).astype(int)+3; k[e<.05]=0      # labels borrow one spot of the face below: skip them
            i=np.repeat(np.arange(len(I)),k); j=np.arange(len(i))-np.repeat(np.cumsum(k)-k,k); x=(j*.7548776662+.5)%1; y=(j*.5698402910+.5)%1; s=np.sqrt(x); w=np.stack([1-s,s*(1-y),s*y],1)[:,:,None]
            P_.append((p[i]*w).sum(1)); N_.append((n[i]*w).sum(1)); X_.append((u[i]*w).sum(1))
        P_,N_,X_=map(np.vstack,(P_,N_,X_)); N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-9; Q=np.hstack([P_,N_]).astype(np.float32); at=lambda x:np.clip(x[:,1],0,S-1).astype(int)*S+np.clip(x[:,0],0,S-1).astype(int)
        own=at(X_); has=M.ravel()[own]; c,ix=np.unique(own[has],return_index=True)
        if len(c)<4: continue
        tree=cKDTree(Q[has][ix]); T_=[];R_=[]
        for o in((0,0),(-.5,-.5),(.5,-.5),(-.5,.5),(.5,.5)):      # the pixels the viewer mixes at this spot
            t=at(X_+o); q=~M.ravel()[t]; T_.append(t[q]); R_.append(Q[q])
        T_=np.concatenate(T_); R_=np.vstack(R_)
        if len(T_): t,ix=np.unique(T_,return_index=True); to.append(t); fr.append(c[tree.query(R_[ix],4)[1]])
    return (np.concatenate(to),np.vstack(fr)) if to else (np.zeros(0,int),np.zeros((0,4),int))
def lend(a,t,f): h=a.reshape(-1,3).copy(); h[t]=h[f].mean(1); return h.reshape(a.shape)
n=len([f for f in os.listdir(O) if f.startswith('light_') and f[6:8].isdigit()]); L=[lt('light_%02d'%i) for i in range(n)]; HOLE=thin(np.max([a.sum(2) for a in L],0)>1e-4); print('thin faces:',len(HOLE[0]),'light pixels filled'); L=[fill(lend(a,*HOLE)) for a in L]; T=[lt('table_%02d'%i) for i in range(n)]
rg=float(max(np.percentile(np.concatenate([a[::3,::3].ravel() for a in L+T]),99.98),1.)); enc=lambda a:np.sqrt(np.clip(a/rg,0,1)); meta['range']=rg; meta['layers']=n
with ThreadPoolExecutor(8) as ex: A['light']=list(ex.map(lambda a:webp(enc(a),90),L)); A['table']=list(ex.map(lambda a:webp(enc(a),90),T))
meta['size']=L[0].shape[0]; meta['tsize']=T[0].shape[0]
for k,q in(('light_table_far',85),('light_wall',85),('light_far',85)): A[k]=webp(enc(soft(ld(k),6 if k=='light_wall' else 1)),95,k=='light_wall')
NM=0
for f in sorted(os.listdir(O)):
    if f.startswith('normal_') and f.endswith('.npy'): NM=NM+ld(f[:-4])      # one file per group, they never overlap
A['normal']=webp(fill(NM),60,True)
for k in('woodnear','woodfar'): A[k]=webp(srgb(ld(k+'_color')*1.6),86); A[k+'_n']=webp(rgb(ld(k+'_normal')[...,:2],ld(k+'_rough')[...,0]),86)
# ---- reflections: blurred copies of the room picture for each roughness (GGX)
FULL=ld('pano'); H,W=FULL.shape[:2]; CUT=20.; P=np.minimum(ld('panoroom'),CUT); meta['area']=json.load(open(O+'/arealamps.json'))
def lamps():      # tiny very bright bulbs would only make noise in the blurred pictures, so the viewer draws them as lamps
    from scipy import ndimage as nd
    el=((np.arange(H)+.5)/H-.5)*np.pi; az=((np.arange(W)+.5)/W-.5)*2*np.pi; EL,AZ=np.meshgrid(el,az,indexing='ij'); D=np.stack([np.sin(AZ)*np.cos(EL),np.cos(AZ)*np.cos(EL),np.sin(EL)],-1); X=np.maximum(FULL-CUT,0)*(np.cos(EL)*(np.pi/H)*(2*np.pi/W))[...,None]
    lb,k=nd.label(nd.binary_dilation(FULL.max(2)>CUT,iterations=2)); r=[]
    for i in range(1,k+1):
        x=X[lb==i]; e=x.sum(0); d=(D[lb==i]*x.sum(1)[:,None]).sum(0)
        if e.max()>.02: r.append(dict(dir=[float(v) for v in d/np.linalg.norm(d)],power=[float(v) for v in e]))
    return sorted(r,key=lambda l:-sum(l['power']))[:4]
meta['lamps']=lamps()
def down(a): return (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4
MIP=[P]
while MIP[-1].shape[0]>16: MIP.append(down(MIP[-1]))
def look(a,d):
    h,w=a.shape[:2]; u=(.5+np.arctan2(d[...,0],d[...,1])/(2*np.pi))*w-.5; v=(.5+np.arcsin(np.clip(d[...,2],-1,1))/np.pi)*h-.5
    x0=np.floor(u).astype(int); y0=np.floor(v).astype(int); fx=(u-x0)[...,None]; fy=(v-y0)[...,None]; y1=np.clip(y0+1,0,h-1); y0=np.clip(y0,0,h-1)
    return (a[y0,x0%w]*(1-fx)+a[y0,(x0+1)%w]*fx)*(1-fy)+(a[y1,x0%w]*(1-fx)+a[y1,(x0+1)%w]*fx)*fy
def dirs(h,w):
    v,u=np.meshgrid((np.arange(h)+.5)/h,(np.arange(w)+.5)/w,indexing='ij'); el=(v-.5)*np.pi; az=(u-.5)*2*np.pi; return np.stack([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)],-1)
RO=[.05,.1,.2,.3,.4,.5,.65,.8,1.]; EW,EH=512,256; out=[]
def basis(N):
    up=np.where(np.abs(N[...,2:])<.95,np.array([0,0,1.]),np.array([1.,0,0])); t=np.cross(up,N); t/=np.linalg.norm(t,axis=-1,keepdims=True); return t,np.cross(N,t)
def ggx(r,S=384):
    h,w=(256,512) if r<.15 else (128,256); N=dirs(h,w); t,b=basis(N); al=r*r; i=np.arange(S); u1=(i+.5)/S; u2=(i*0.6180339887)%1; ct=np.sqrt((1-u1)/(1+(al*al-1)*u1)); st=np.sqrt(1-ct*ct); acc=0; ws=0
    D=al*al/np.pi/((ct*ct*(al*al-1)+1)**2); lod=np.clip(.5*np.log2((4*np.pi/(S*D/4+1e-9))/(4*np.pi/(W*H)))+.5,0,len(MIP)-1).astype(int)
    for k in range(S):
        a=2*np.pi*u2[k]; Hh=N*ct[k]+t*(st[k]*np.cos(a))+b*(st[k]*np.sin(a)); l=2*ct[k]*Hh-N; nl=2*ct[k]**2-1
        if nl>0: acc=acc+look(MIP[lod[k]],l)*nl; ws+=nl
    return acc/ws
with ThreadPoolExecutor(8) as ex: lv=list(ex.map(ggx,RO))
NAT=[(256,512),(256,512),(128,256),(128,256),(64,128),(64,128),(32,64),(32,64),(32,64),(32,64)]   # blurry levels need few pixels
out+=lv
FM=[FULL]
for _ in range(3): FM.append(down(FM[-1]))
s=FM[3]; sd=dirs(*s.shape[:2]); sw=np.cos((np.arange(s.shape[0])+.5)/s.shape[0]*np.pi-np.pi/2)[:,None]*(np.pi/s.shape[0])*(2*np.pi/s.shape[1])
q=dirs(32,64); irr=np.maximum(q.reshape(-1,3)@sd.reshape(-1,3).T,0)@((s*sw[...,None]).reshape(-1,3))/np.pi; out.append(irr.reshape(32,64,3))
ROOM=np.minimum(ld('panobg'),CUT); MIP=[ROOM]
while MIP[-1].shape[0]>16: MIP.append(down(MIP[-1]))
out.append(ggx(.05)); NAT.append((256,512))   # the room without table and wall, for mirrors
A['env']=half(np.concatenate([look(a,dirs(*n)).ravel() for a,n in zip(out,NAT)])); meta['env']=dict(w=EW,h=EH,rough=RO,sizes=NAT)
bg=ld('panobg') if os.path.exists(os.path.join(O,'panobg.npy')) else P; A['bg']=webp(np.sqrt(np.clip(bg/6,0,1)),84)
lut=(np.clip(ld('lut'),0,1)*255+.5).astype(np.uint8); A['lut']=b64(gzip.compress(np.dstack([lut,np.full(lut.shape[:2],255,np.uint8)]).tobytes()))
geo=json.load(open(O+'/geo.json')); A['geo']=b64(gzip.compress(open(O+'/geo.bin','rb').read())); far=np.load(O+'/far_mesh.npy'); A['far']=b64(gzip.compress(far.astype(np.float32).tobytes())); meta['farverts']=len(far)
wb=json.load(open(O+'/scene.json')) if os.path.exists(O+'/scene.json') else {}
json.dump(dict(meta=meta,geo=geo,collide=json.load(open(O+'/collide.json')),data=A),open(O+'/assets.json','w'))
for k,v in A.items(): print(k.ljust(16),round((sum(map(len,v)) if isinstance(v,list) else len(v))/1e6,2),'MB')
print('range',rg,'layers',n)
