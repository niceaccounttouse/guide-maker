import numpy as np
from PIL import Image
for n in('2_clip_on','3_top_half','4_gps_half','5_finished'):
    L=lambda f:(np.asarray(Image.open('build/compare/'+f+n+'.png').convert('RGB').resize((960,540)),float)/255)**2.2
    c,b=L('cycles_'),L('spec1_'); print(n,*['%s%s %s'%(nm,sd,(b[ys,xs].mean((0,1))-c[ys,xs].mean((0,1))).round(3)) for nm,ys in(('far',slice(60,200)),('mid',slice(200,380)),('near',slice(380,540))) for sd,xs in(('L',slice(0,120)),('R',slice(840,960)))],sep='\n   ')
