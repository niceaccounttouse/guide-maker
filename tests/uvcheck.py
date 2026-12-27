# do any two parts share the same spot in the light picture?
import json,numpy as np
from PIL import Image,ImageDraw
g=json.load(open('build/gps-box/geo.json'));b=open('build/gps-box/geo.bin','rb').read();N=2048;tot={}
for d in g['draws']:
    uv=np.frombuffer(b,np.uint16,d['uv'][1],d['uv'][0]).reshape(-1,2)/65535*N; ix=np.frombuffer(b,np.uint32,d['idx'][1],d['idx'][0]).reshape(-1,3); p=np.frombuffer(b,np.float32,d['pos'][1],d['pos'][0]).reshape(-1,3)
    cnt=np.zeros((N,N),np.uint8); own=0; a3=np.linalg.norm(np.cross(p[ix[:,1]]-p[ix[:,0]],p[ix[:,2]]-p[ix[:,0]]),axis=1)/2; t=uv[ix]; a2=np.abs((t[:,1,0]-t[:,0,0])*(t[:,2,1]-t[:,0,1])-(t[:,2,0]-t[:,0,0])*(t[:,1,1]-t[:,0,1]))/2
    im=Image.new('L',(N,N));dr=ImageDraw.Draw(im)
    for q in t: dr.polygon([tuple(x) for x in q],fill=1)
    m=np.asarray(im)>0; k=d['group']+'/'+d['material']+'/'+d['object']; o=[(j,int((m&w).sum())) for j,w in tot.items() if (m&w).sum()>200]; tot[k]=m
    print(k.ljust(34),'fill',int(m.sum()),'uvarea/fill %.2f'%(a2.sum()/max(1,m.sum())),'px per cm %.1f'%np.sqrt(a2.sum()/a3.sum()),o[:3])
