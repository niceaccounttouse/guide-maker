# finished MP4s against the clean Blender pictures. Text card and arrow are left out. first draw clean pictures: DIR=<race dir>/truth node full.mjs <project> <seconds> none 1024 (PICK=... for some of them). python tests/vidscore.py <race dir> <name>=<mp4> ...
import sys,json,subprocess,os,numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
R=sys.argv[1];V=json.load(open(R+'/truth/frames.json'))['views'];V=[v for v in V if v['name'][0]=='f']
F=dict(a.split('=') for a in sys.argv[2:]);os.makedirs('build/vs',exist_ok=True)
T=['%.5f'%(v['f']/30+.0167) for v in V];ps=[subprocess.Popen(['node','tests/frames.mjs',f,'build/vs/'+n,*T],stdout=subprocess.DEVNULL) for n,f in F.items()];[p.wait() for p in ps]
g=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.int16);tot={n:[] for n in F}
for v,t in zip(V,T):
    tr=g(f"{R}/truth/cycles_{v['name']}.png");im={n:g(f'build/vs/{n}_{t}.png') for n in F};m=np.ones(tr.shape[:2],bool);m[600:,:780]=0
    for a in im.values(): m&=~binary_dilation((a[...,0]>190)&(a[...,1]<105)&(a[...,2]<100)&(np.abs(a-tr).max(2)>40),iterations=12)
    r=[]
    for n,a in im.items():
        d=np.abs(a-tr).max(2)[m];s=(d.mean(),(d>8).mean()*100,(d>16).mean()*100,(d>40).mean()*100);tot[n].append(s);r.append('%s %.2f/%.3f/%.4f'%(n,s[0],s[1],s[2]))
    print(v['name'],' | '.join(r))
for n,l in tot.items(): print(n.ljust(10),'mean %.3f off>8 %.3f off>16 %.4f off>40 %.5f'%tuple(np.mean(l,0)))
