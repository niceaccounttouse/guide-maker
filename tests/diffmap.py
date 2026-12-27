# where does it differ from Cycles? gray = same. python tests/diffmap.py views.json -> build/compare/diff.png
import sys,json,os,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
D='build/compare/';o=[]
for v in json.load(open(sys.argv[1]))['views']:
    f=[D+k+v['name']+'.png' for k in('cycles_','tool_')]
    if not all(map(os.path.exists,f)): continue
    A,B=[np.asarray(Image.open(x).convert('RGB').resize((960,540),Image.LANCZOS),float) for x in f]; o.append(np.clip(128+3*np.dstack([G(B[...,k]-A[...,k],1.5) for k in range(3)]),0,255).astype('u1'))
if len(o)%2: o.append(o[-1]*0)
Image.fromarray(np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)])).save(D+'diff.png')
