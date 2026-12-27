# side by side + numbers. python tests/sheet.py
import sys,json,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
D='build/compare/'; f=ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf',30)
for v in json.load(open(sys.argv[1] if len(sys.argv)>1 else 'tests/compare.json'))['views']:
    n=v['name']; a,b=D+'cycles_%s.png'%n,D+'tool_%s.png'%n
    if not(os.path.exists(a) and os.path.exists(b)): continue
    A=Image.open(a).convert('RGB').resize((1920,1080),Image.LANCZOS); B=Image.open(b).convert('RGB'); o=Image.new('RGB',(3860,1080),'white'); o.paste(A,(0,0)); o.paste(B,(1940,0)); d=ImageDraw.Draw(o)
    for x,t in((20,'Blender Cycles'),(1960,'Guide maker (live)')): d.rectangle((x,20,x+d.textlength(t,font=f)+30,70),fill='black'); d.text((x+15,24),t,font=f,fill='white')
    o.save(D+'side_%s.png'%n); x=np.asarray(A,float)-np.asarray(B,float); print(n,'mean diff %.2f of 255'%np.abs(x).mean(),'color shift',x.mean((0,1)).round(1),'95%% of pixels within %.0f'%np.percentile(np.abs(x).max(2),95))
