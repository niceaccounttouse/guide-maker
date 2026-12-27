M['blue']=petg('PETG blue',(.02,.16,.55),.42); M['green']=petg('PETG green',(.03,.33,.10),.42); M['yel']=petg('PETG yellow',(.85,.45,.02),.42)
# video name -> (stl, colour). Colours only help the eye, the real parts are all gray
VP={'cradle':('body','blue'),'base':('base','box'),'lid':('lid','box'),'pin':('pin','yel'),'cap':('cap','yel'),'hold1':('hold1','org'),'hold2':('hold2','org'),'hold3':('hold3','org'),'holdB':('holdB','org'),
    'wallA':('wallA','green'),'wallB':('wallB','green'),'cbase':('cbase','box'),'clidA':('clidA','org'),'clidB':('clidB','org'),'clidC':('clidC','org')}
FX={}
def flex(o,fn):
    o.shape_key_add(name='Basis'); sk=o.shape_key_add(name='flex'); ml=o.matrix_local; mi=ml.inverted().to_3x3()
    for i,v in enumerate(o.data.vertices): sk.data[i].co=v.co+mi@Vector(fn(ml@v.co))
    return sk
def part(name,k,mat):
    c=ctrl(name); o=link(stl(k),name,None,c,inv(k)); o.data.materials.clear(); o.data.materials.append(M[mat]); smooth(o,30); return o
OB={n:part(n,*a) for n,a in VP.items()}
def fcap(p):
    q=max(0,(ZS+.7-p.z)); return (math.copysign(.085*(q/.75)**1.4,p.x-IX) if abs(p.x-IX)>.9 else 0,0,0)
FX['cap']=flex(OB['cap'],fcap)
def farm(p):        # the two side arms of a click-test lid bend inwards
    if abs(p.x)>1.71 and p.y>1.35: return (-math.copysign(.075*((p.y-1.35)/2.8)**1.7,p.x),0,0)
    return (0,0,0)
for k in 'ABC': FX['clid'+k]=flex(OB['clid'+k],farm)
def fwall(p):       # the two posts of a wall bend inwards
    if abs(p.x)>1.0 and p.y>-.1: return (-math.copysign(.06*((p.y+.1)/1.1)**1.5,p.x),0,0)
    return (0,0,0)
for k in 'AB': FX['wall'+k]=flex(OB['wall'+k],fwall)
def fbase(p):       # the click arms of the base bend outwards
    f=max(0,p.z+1.8)/2.3
    if p.z<-1.8: return (0,0,0)
    if p.x<OX0-.04 and 6.4<p.y<8.3: return (-.12*f**1.5,0,0)
    if p.x>OX1+.04 and 6.4<p.y<8.3: return (.12*f**1.5,0,0)
    if p.y>OY1+.04 and min(abs(p.x-x) for x in LX)<.85: return (0,.12*f**1.5,0)
    return (0,0,0)
OX0,OX1=C['OX0']/10,C['OX1']/10
FX['base']=flex(OB['base'],fbase)
