ID=Matrix.Identity(4); Z180=R(180,'Z')
Rl=R(90,'Z')@R(-90,'X'); Rr=R(-90,'Z')@R(-90,'X')
def kf(t,ks):
    for (a,p),(b,q) in zip(ks,ks[1:]):
        if t<=b: return lerp(p,q,E(t,a,b)) if t>a else p
    return ks[-1][1]
# ---- extra things on the table
fat=ctrl('fat'); secs=[(-2.95,.46,.46,.22)]; z=-2.9
for i in range(4): secs+=[(z,.62,.58,.26),(z+.09,.62,.58,.26),(z+.10,.52,.5,.23),(z+.17,.52,.5,.23)]; z+=.18
secs+=[(-2.0,.72,.62,.25),(-1.65,1.14,.7,.25),(-1.5,1.2,.7,.2),(.14,1.2,.7,.2),(.2,1.1,.6,.16)]
loft('fat_h',secs,M['plug'],fat,ang=28); loft('fat_s',[(.15,.826,.24,.12),(.835,.80,.215,.107)],M['steel'],fat,hole=(.70,.13,.064,.55))
fm,fe=ctrl('fm'),ctrl('fe'); cable('cable_fat',fat,((0,0,-2.9),(0,0,-1)),fe,((0,0,0),(1,0,0)),[fm],.21,2.2)
M['red']=simple('Arrow',(.75,.01,.01),.6,emit=(1,.01,.005),estr=.35)
def arrow(n):        # points along local -z, flat side to local y
    c=ctrl(n); bm=bmesh.new(); P2=[(0,0),(-.55,.75),(-.22,.75),(-.22,2.0),(.22,2.0),(.22,.75),(.55,.75)]
    a=[bm.verts.new((x,-.06,z)) for x,z in P2]; b=[bm.verts.new((x,.06,z)) for x,z in P2]; bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(7): bm.faces.new((a[i],b[i],b[(i+1)%7],a[(i+1)%7]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); link(me,n,M['red'],c)
for i in range(4): arrow('arr%d'%i)
rul=ctrl('ruler'); rbox('rulb',(0,-2.4,0),(12,0,.15),.03,M['white'],2,rul)
for i in range(0,111):
    h=.62 if i%10==0 else (.45 if i%5==0 else .3); rbox('tk',(.5+i*.1-.012,-h,.149),(.5+i*.1+.012,-.01,.154),0,M['black'],1,rul)
for i in range(12): text(str(i),.42,M['black'],rul,(.5+i,-.95,.152),(1,0,0),(0,1,0),.001)
text('cm',.34,M['black'],rul,(.95,-1.75,.152),(1,0,0),(0,1,0),.001)
def lab(n,items):
    c=ctrl(n)
    for tx,x,y,s in items: text(tx,s,M['white'],c,(x,y,.012),(1,0,0),(0,1,0),.002)
# ---- where things go
HO={1:.42,2:.50,3:.58}
Lho=lambda i: T((PX,PY[2]+HO[i],S-1.4))@R(180,'Z')           # holder in the box
Wup=lambda Y: T((0,Y,.14)); Wdn=lambda Y: T((0,Y,1.38))@R(180,'Y')   # wall in a holder, posts up / posts down
Y1=.88; YB=1.14
MA=[dirM((1.0+.55*k,5.7,-3.75),(-.2,-1,0)) for k in range(2)]
PU=[T((-9.5,-3.2-2.4*k,.27))@Rl for k in range(2)]; MU=[dirM((-4.4+.6*k,-2.0-1.9*k,.24),(-.8,-.7,0)) for k in range(2)]
def ts(root,top=True,gps=True,hold=True,W=ID):
    d={'base':root,'cap':root,'socket':root@Lsoc,'m2a':root@Lma[2],'m2b':root@Lmb[2],'plug2':root@Lh[2]}
    if hold: d['hold1']=root@Lho(1); d['wallA']=root@Lho(1)@Wdn(Y1)
    if top: d['cradle']=root
    if gps: d['gps2']=root@Lg[2]; d['flap2']=root@Lflap(2)
    for k in range(2): d['m%da'%k]=root@MA[k]; d['plug%d'%k]=W@PU[k]; d['m%db'%k]=W@MU[k]
    return d
def down(x,y,z,t=0): return T((x,y,z+.25*math.sin(t*6)))      # arrow pointing down at (x,y,z)
HOLD=lambda x,y: T((x,y,.55))@R(90,'X')                        # holder standing on its back, open side up
# 1 overview
lab('lab0',[('AT HOME',-14.6,9.6,1.7),('AT WORK',9.6,9.6,1.7),('CLICK TEST  +  LIDS A, B, C',-14.6,-.9,.95),('BIG HOLDER',-21.4,-8.9,.95),('2 WALLS',-12.2,-8.9,.95),('BOX: BOTTOM',2.6,-.9,.95),('BOX: TOP',17.4,-.9,.95),('3 HOLDERS',2.6,-8.9,.95),('LID, PIN, CLIP (FIRST PRINT)',17.0,-11.6,.85)])
rbox('div',(-5.0,-12,.0),(-4.85,11,.01),0,M['white'],1,CT['lab0'])
L=[('cbase',T((-23.2,1.0,0))),('clidA',T((-18.0,1.0,0))),('clidB',T((-13.0,1.0,0))),('clidC',T((-8.0,1.0,0))),
   ('holdB',T((-21.4,-6.8,0))),('wallA',T((-14.2,-6.6,0))),('wallB',T((-10.4,-6.6,0))),
   ('base',T((2.6-XC,3.6-8.6,-ZB))),('cradle',T((17.4-XC,3.6-8.8,-S))),('hold1',T((-2.0,-6.8,0))),('hold2',T((2.6,-6.8,0))),('hold3',T((7.2,-6.8,0))),
   ('lid',T((17.0-XC,-6.6-8.6,-2.05))),('pin',T((15.6-4.1,-9.9-HY,-(HZ-.1414)))),('cap',T((25.2-IX,-3.6-C['info'][1]/10,-(ZS-.29))))]
d={'lab0':T((0,0,0))}
for i,(n,m) in enumerate(L): d[n]=(lambda m,i: lambda t: T((0,0,2.4*(1-E(t,.1*i,.1*i+.8))))@m)(m,i)
def c1(t): e=E(t,-2,9); x=lerp(-1.6,1.6,e); return Vector((x+.7,-34,72)),Vector((x*.3+.7,-2.6,0)),51,Vector((0,-1.6,0))
shot('parts',8,d,c1,cap=('WHAT YOU HAVE','Left: check at home. Right: take to work. Colors are only for the video, yours are gray.','','',''))
# 2 click test
pr=Press(1.3,2.2,.86); CB=T((-1.5,-2.5,0)); LH=T((0,0,.42))
d={'cbase':CB,'clidB':lambda t: CB@LH@T((0,7.0*(1-pr.p(t)),0)),'clidA':T((6.2,-2.6,0)),'clidC':T((11.4,-2.6,0)),'arr0':lambda t: T((-1.5,6.2+2.6*(1-pr.p(t))+.2*math.sin(t*6),.9))@R(-90,'X') if t<pr.click else HID0}
shot('click',7,d,orbit((1.2,-.2,.4),24,14,24,46,42,7,50,r1=22),{'clidB':pr.f},clicks=[pr.click],cap=('CLICK TEST: LID B','Slide lid B in from the open side, until both sides click.','HOME 1','You hear or feel a click','It slides in with no click'))
def sh(t):       # open side ends up pointing at the table, lid towards the camera
    e=E(t,.2,1.6); k=E(t,1.8,2.1)*(1-E(t,4.0,4.3)); return T((-1.0+.25*k*math.sin(t*17),0,.4+4.6*e+.5*k*math.sin(t*23)))@R(180*e,'Y')@R(90*e,'X')@T((0,-2.5,-.35))
d={'cbase':sh,'clidB':lambda t: sh(t)@LH,'clidA':T((6.2,-1.6,0)),'clidC':T((11.4,-1.6,0))}
shot('shake',5.8,d,orbit((1.6,0,3.6),24,8,-4,17,14,5.8,50),cap=('OPEN SIDE DOWN AND SHAKE','Then do the same with lid A (soft) and lid C (strong). Which one is best? Do not force C.','HOME 1','The lid stays in','The lid falls out'))
# 3 holder at home
BH=HOLD(0,.7); zp=1.3
RT=[(1.9+.16*i) for i in range(11)]
def Yw(t):           # drops in, then goes down tooth by tooth
    if t<RT[0]: return YB+1.1+3.6*(1-E(t,.9,1.85))
    n=sum(t>=r for r in RT); r=RT[n-1]; return YB+1.1-.1*(n-1)-.1*E(t,r,r+.09)
def fw(t): return sum(.8*math.exp(-((t-r-.03)/.035)**2) for r in RT)
FE=dirM((3.5,13,.21),(.5,1,0)); FM=dirM((.3,6.2,.5),(.1,1,-.12))
plg=BH@T((0,.56,zp))
d={'holdB':BH,'fat':lambda t: T((0,0,3.6*(1-E(t,.1,1.0))))@plg,'wallA':lambda t: BH@Wdn(Yw(t+0)) if t>.5 else HID0,'fe':FE,'fm':lambda t: T((0,0,2.0*(1-E(t,.1,1.0))))@FM,'arr0':lambda t: down(0,-.2,.55+Yw(t)+.65,t) if .9<t<3.8 else HID0,'wallB':T((6,-1.0,0))}
shot('hold',6.6,d,orbit((.2,-.3,1.9),17,-24,-12,24,30,6.6,52,r1=14.5),{'wallA':fw},clicks=RT[::2]+[RT[-1]],cap=('BIG CABLE HOLDER','Lay a home cable plug flat in it. Posts of the wall point to the cable. Push it down until tight.','HOME 2','The wall locks on the teeth','The plug is too big for the wall'))
def pl(t): return 0.9*(E(t,.6,1.0)-E(t,1.3,1.6)+E(t,1.7,2.1)-E(t,2.4,2.7))
def Yo(t): return YB+4.2*E(t,4.1,5.2)
d={'holdB':lambda t: T((0,pl(t)*.8,0))@BH,'fat':lambda t: T((0,pl(t)*.8,2.6*E(t,5.1,5.9)))@plg,'wallA':lambda t: T((0,pl(t)*.8,0))@BH@Wdn(Yo(t)),'fe':lambda t: T((0,pl(t),0))@FE,'fm':lambda t: T((0,pl(t),1.6*E(t,5.1,5.9)))@FM,'wallB':T((6,-1.0,0)),
   'arr0':lambda t: T((-3.0,1.4+pl(t),2.6))@R(90,'X') if t<2.9 else HID0,
   'arr1':lambda t: BH@Wdn(Yo(t))@T((1.42+.1*math.sin(t*7),1.25,1.8))@R(90,'Y')@R(90,'Z') if 3.1<t<5.2 else HID0,'arr2':lambda t: BH@Wdn(Yo(t))@T((-1.42-.1*math.sin(t*7),1.25,1.8))@R(-90,'Y')@R(90,'Z') if 3.1<t<5.2 else HID0}
shot('pull',6.4,d,orbit((.3,.9,2.1),17.5,206,214,30,33,6.4,50),{'wallA':lambda t: 1.5*E(t,3.4,3.9)*(1-E(t,5.0,5.5))},cap=('PULL, THEN OPEN','Pull the cable gently. To open: squeeze the two posts together and lift the wall.','HOME 2','The plug does not slide out','It slips: try the wall with 2 dots'))
# 4 measure
d={'ruler':T((-6,-.6,0)),'plug0':T((-3.0,-1.3,.42))@R(90,'X'),'plug1':T((2.25,-1.3,.67))@R(90,'X')@R(90,'Z'),'plug2':HID0,'socket':T((9,14,.36))@R(-90,'X')}
for k,x in((0,-3.0),(1,2.25)): d['m%db'%k]=dirM((x+.4,5.2,.21),(-.1,-1,0)); d['m%da'%k]=dirM((x+2.6,9.5,.21),(-.6,-1,0))
d['m2a']=dirM((14,12,.3),(1,0,0)); d['m2b']=dirM((22,14,.3),(1,0,0)); d['plug2']=T((27,14,.27))@Rr
shot('size',6.4,d,orbit((-.4,-.3,.2),20,-8,4,62,68,6.4,50,r1=18),cap=('MEASURE THE GPS CABLE PLUG','Any ruler is fine. Measure the black plastic part, not the metal tip: how wide, and how thick on its side.','WORK 1','',''))
# 5 small holder on the GPS cable
H1=HOLD(-1.0,.7); R5=[1.9+.17*i for i in range(6)]
def Y5(t):
    if t<R5[0]: return Y1+.6+3.2*(1-E(t,.9,1.85))
    n=sum(t>=r for r in R5); r=R5[n-1]; return Y1+.6-.1*(n-1)-.1*E(t,r,r+.09)
pg=H1@T((0,.42,zp)); SOC=T((8.5,13,.36))@R(-60,'X')
def cbl(d,far=0):
    d['socket']=T((9,16,.36))@R(-90,'X')
    d['m2a']=dirM((5.5,11.2,.21),(-1,-.35,0)); d['m2b']=dirM((-.7,6.4,.35),(-.05,-1,.1))
    for k in range(2): d['m%da'%k]=dirM((9.3+.8*k,10.6,.21),(.1,-1,0)); d['m%db'%k]=dirM((10+1.4*k,7.5,.21),(.1,-1,0)); d['plug%d'%k]=T((10.6+1.8*k,3.2,.27))@R(90,'X')
d={'hold1':H1,'hold2':HOLD(4.0,.7),'hold3':HOLD(8.6,.7),'wallA':lambda t: H1@Wdn(Y5(t)) if t>.5 else HID0,'arr0':lambda t: down(-1.0,-.2,.55+Y5(t)+.65,t) if .9<t<3.0 else HID0}; cbl(d)
_m=d['m2b']; d['plug2']=lambda t: T((0,0,3.2*(1-E(t,.1,1.0))))@pg; d['m2b']=lambda t: T((0,0,1.8*(1-E(t,.1,1.0))))@_m
shot('gpsplug',7,d,orbit((1.6,-.2,1.6),21,-16,-6,24,30,7,50,r1=18),{'wallA':lambda t: sum(.8*math.exp(-((t-r-.03)/.035)**2) for r in R5)},clicks=R5[::2]+[R5[-1]],cap=('HOLDER ON ONE SMALL PLUG','Thin plug: 1 dot. Medium: 2 dots. Thick: 3 dots. The posts of the wall point to the cable.','WORK 2','Pull gently: it stays','It slips or will not close'))
# 6 socket in the back
p5=Press(3.4,2.0); d={'base':U}; sl=lambda t: 6.5*(1-E(t,.5,2.7))
d['socket']=lambda t: U@T((0,sl(t),0))@Lsoc; d['cap']=lambda t: T((0,0,5.5*(1-p5.p(t))))@U
for k in range(3):
    d['m%da'%k]=dirM((IX-XC+.27*(k-1),2.2,(.92,1.16,.92)[k]),(.02*(k-1),-1,-.12)); d['m%db'%k]=dirM((-2.7+1.5*(k-1),-4.2,.24),(.12*(k-1),-1,0)); d['plug%d'%k]=T((-2.6+2.2*(k-1),-10.5-.4*k,.27))@R(6*(k-1),'Z')@R(90,'X')
shot('socket',6.6,d,orbit((-2.2,2.4,1.6),30,30,18,34,42,6.6,58,r1=22,foc=(-2.6,3.4,1.4)),{'cap':p5.f},clicks=[2.65,p5.click],cap=('BIG SOCKET INTO THE BACK','Push the 3 small plugs through the hole first. Then press the old socket clip on top.','WORK 3','The socket is level with the wall','It is loose or sticks out'))
# 7 holder in the base
d=ts(U,top=False,gps=False); dz=lambda t: 6.5*(1-E(t,.5,2.6)); wb=lambda t: .06*math.sin((t-3.1)*9)*E(t,3.0,3.2)*(1-E(t,4.6,4.9))
g=lambda t: T((wb(t),0,dz(t)))
for n in('hold1','wallA','plug2'): d[n]=(lambda m: lambda t: g(t)@m)(d[n])
d['m2b']=(lambda m: lambda t: T((0,0,.45*dz(t)))@m)(d['m2b']); hp=U@Lh[2].translation
d['arr0']=lambda t: down(hp.x+3.2,hp.y-.4,4.6+dz(t),t) if t<2.6 else HID0
shot('inbase',6,d,orbit((.6,4.0,3.2),30,-34,-22,34,40,6,55,r1=25),clicks=[2.55],cap=('HOLDER INTO THE BOTTOM','Plug tip up, posts of the wall down. Drop it in its place.','WORK 4','It wobbles a little. That is right','It is stuck or falls over'))
# 8 top on
p8=Press(1.0,2.2,.9); d=ts(U,gps=False); d['cradle']=lambda t: T((0,0,7*(1-p8.p(t))))@U
d['arr0']=lambda t: down(-3.0,4.2,8.4+7*(1-p8.p(t)),t) if t<p8.click else HID0
d['arr1']=lambda t: down(4.6,4.2,8.4+7*(1-p8.p(t)),t) if t<p8.click else HID0
shot('topon',5.6,d,orbit((-.6,3.0,5.0),44,-36,-26,20,24,5.6,52,r1=37),{'base':p8.f},clicks=[p8.click-.05,p8.click,p8.click+.06],cap=('PRESS THE TOP ON','Push straight down until all 4 arms click: 2 at the back, 1 on each side.','WORK 5','Lift by the top: it holds','One arm does not click'))
# 9 GPS in
d=ts(U); a7=Press(1.2,1.8,.93); b7=Press(4.4,1.6,.93)
def h7(t): return 9*((1-a7.p(t)) if t<3.3 else E(t,3.4,4.4)*(1-b7.p(t)))
g7=lambda t: U@T((0,-1.0*clamp(h7(t)/9*1.3-.3),h7(t)))
d['gps2']=lambda t: g7(t)@Lg[2]; d['flap2']=lambda t: g7(t)@Lflap(2)
shot('gpsin',6.6,d,orbit((-.8,2.0,7.0),44,-22,-12,15,21,6.6,54,r1=41),clicks=[a7.click,b7.click],cap=('PUT THE GPS IN','Open its rubber flap. USB side down, screen to you. Do it 5 times without looking at the plug.','WORK 6','It goes onto the plug by itself','It misses: photo from the front'))
# 10 charger
U2=Z180@U
d=ts(U2,W=Z180); q=Press(.6,1.8,.9); d.update(charger(U2,lambda t: 6.5*(1-q.p(t)))); o=U2@Vector((IX,OY1,ZS+.35))
shot('charger',3.4,d,orbit((o.x-.2,o.y+.6,1.9),24,40,28,15,19,3.4,56,r1=20,foc=(o.x,o.y,1.2)),clicks=[q.click],cap=('CONNECT A CHARGER','Plug a USB-C charger into the back.','WORK 7','',''))
d=ts(U); d.update(charger(U))
shot('light',4,d,orbit((-1.6,1.6,5.4),30,-14,-4,18,22,4,58,r1=20,foc=(-1.8,2.0,5.2)),led=PW(.5),cap=('DOES IT CHARGE?','Look at the PWR light. Take a photo of it for me.','WORK 7','The PWR light comes on','No light'))
# 11 lid
ph=Press(2.1,1.9,.94); d=ts(U2,W=Z180)
d['lid']=lambda t: T((0,0,8*(1-E(t,.2,1.9))))@U2@HX(108*E(t,4.5,6.0)); d['pin']=lambda t: U2@T((-9.5*(1-ph.p(t)),0,0)) if t>.9 else HID0
shot('lid',6.6,d,orbit((0,-4.0,6.2),36,30,34,22,28,6.6,56,r1=32,tgt1=(.2,-4.6,7.2)),clicks=[1.8,ph.click],cap=('LID AND HINGE PIN','Use the lid and the pin from your first test print. Push the pin in, then open and close.','WORK 8','It opens and closes freely','It touches something: photo'))
# 12 all three
d=ts(U); d.update(charger(U)); d['lid']=U@HX(110); d['pin']=U; ck=[]
gw=[T((-10.4,-9.8,2.72))@Rl,T((10.4,2.0,2.72))@Rr]; MT=[dirM((-3.8,-2.7,.24),(-.6,-1,0)),dirM((-.2,-2.9,.24),(1,-.55,0))]
for k in range(2):
    q=Press(.5+1.4*k,1.7,.9); s_=(-1,1)[k]; w=gw[k]@T((PX,PY[0],0))
    d['gps%d'%k]=gw[k]; d['flap%d'%k]=gw[k]@Lflap(0); d['m%db'%k]=MT[k]; ck.append(q.click)
    d['plug%d'%k]=(lambda q,s_,w: lambda t: T((-s_*2.0*(1-q.p(t)),0,-.27*(1-E(t,q.a,q.a+q.d*.45))))@w)(q,s_,w)
shot('three',6.4,d,orbit((0,-1.0,3.0),54,-8,8,33,38,6.4,50,r1=50),led=PW(ck[1]+.3),clicks=ck,cap=('ALL 3 TOGETHER','Connect the two loose plugs to the other GPS units.','WORK 9','All 3 lights come on','One stays dark: which one?'))
d=ts(U); d.update(charger(U)); d['lid']=U@HX(110); d['pin']=U
shot('end',9,d,orbit((-8.4,1.5,4.2),50,14,24,22,19,9,54,r1=53),led=PW(0),cap=('SEND ME THIS','end','','',''))
