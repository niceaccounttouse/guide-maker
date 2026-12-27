# how far from a very clean Cycles picture (256 samples)? Blender with 20 samples, the engine alone, the engine with Blender key pictures
import json,os,sys,numpy as np; from PIL import Image
L=lambda p:np.asarray(Image.open(p).convert('RGB'),np.float32); S=[]
for v in json.load(open((sys.argv[1] if len(sys.argv)>1 else 'tests/video')+'.json'))['views']:
    n=v['name']; r=L(f'build/compare/cycles_{n}.png'); R=[]
    for f in(f'build/compare20/cycles_{n}.png',f'build/compare/tool_{n}.png',f'build/exact/{n}.png'):
        d=L(f)-r; R+=[abs(d).mean(),10*np.log10(65025/(d**2).mean())]
    S.append(R); print('%-15s Blender 20: %.2f  %.1f dB | engine: %.2f  %.1f dB | engine + keys: %.2f  %.1f dB'%(n,*R))
print('%-15s Blender 20: %.2f  %.1f dB | engine: %.2f  %.1f dB | engine + keys: %.2f  %.1f dB'%('mean',*np.mean(S,0)))
