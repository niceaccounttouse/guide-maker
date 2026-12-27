# Shots: every controller gets a world matrix per frame (baked, so motion is perfectly smooth).
def clamp(x,a=0,b=1): return max(a,min(b,x))
def E(t,a,b):
    x=clamp((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def lerp(a,b,t): return a+(b-a)*t
EV=[]; CAP=[]; SH=[]
class Press:
    """slow approach -> resistance -> fast click. p(t)=0..1, f(t)=how far the arms are bent"""
    def __init__(s,a,d,hold=.86): s.a,s.d,s.h=a,d,hold
    def p(s,t):
        x=(t-s.a)/s.d
        if x<=.72: return s.h*E(x,0,.62)+.03*E(x,.55,.72)
        return lerp(s.h+.03,1,E(x,.72,.72+.10/s.d))
    def f(s,t):
        x=(t-s.a)/s.d; tc=.72+.06/s.d
        if x<tc: return E(x,.42,.70)
        y=(x-tc)*s.d; return math.exp(-26*y)*math.cos(60*y)
    @property
    def click(s): return s.a+s.d*.72+.08
def dirM(loc,d,up='Z'): return T(loc)@Vector(d).normalized().to_track_quat('X',up).to_matrix().to_4x4()
def mix(a,b,t):
    la,qa,_=a.decompose(); lb,qb,_=b.decompose()
    if qa.dot(qb)<0: qb.negate()
    return T(la.lerp(lb,t))@qa.slerp(qb,t).to_matrix().to_4x4()
U=T((-XC,-YC,-ZB)); F=T((-XC,YC,3.99))@R(180,'X'); U2=R(180,'Z')@U
YM=(OY0+OY1)/2
Lh=[T((PX,PY[k],0)) for k in range(3)]; Lg=[T((0,PI*k,0)) for k in range(3)]
Lsoc=T((IX,OY1,ZS+.35))@R(-90,'X'); Lchg=T((IX,OY1+.2,ZS+.35))@R(90,'X')
BK=T((XC,YM,0))@R(180,'Z')@T((-XC,-YM,0)); Llat=[T((LX[0],0,0)),T((LX[1],0,0)),BK@T((LX[0],0,0)),BK@T((LX[1],0,0))]
gy=[.3,3.85,7.3]
PI_=0; Lma=[dirM((3.85,gy[k],-3.88+.0*k),(1,0,0)) for k in range(3)]; Lmb=[dirM((6.95,PY[k]-.95,-3.86),(.1,1,.05)) for k in range(3)]
FO=-173
def Lflap(k,a=FO): return Lg[k]@T((PX+.87,PY[0],0))@R(a,'Y')
PV=(0,OY0-.12,S+.5)
def charger(root,off=0):
    m=root@Lchg; s=1 if root is not U2 else -1; o=root@Vector((IX,OY1+.2,ZS+.35))
    return {'chg':(lambda t: root@T((0,off(t),0))@Lchg) if callable(off) else m, 'cm':dirM((o.x+3*s,o.y+11*s,.21),(.8*s,.6*s,0)), 'ce':dirM((o.x+34*s,o.y+16*s,.21),(1*s,.0,0))}
def shot(name,dur,poses,cam,flexs={},led=0,clicks=(),cap=None):
    SH.append(dict(n=name,d=dur,p=poses,c=cam,f=flexs,led=led,clicks=list(clicks),cap=cap))
def orbit(tgt,r,az0,az1,el0,el1,dur,lens=50,r1=None,tgt1=None,foc=None,lens1=None):
    def f(t):
        e=t/dur; e=.65*e+.35*(e*e*(3-2*e)); a=math.radians(lerp(az0,az1,e)); h=math.radians(lerp(el0,el1,e)); q=lerp(r,r1 or r,e)
        c=Vector(tgt).lerp(Vector(tgt1 or tgt),e); eye=c+Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h)))*q
        return eye,c,lerp(lens,lens1 or lens,e),Vector(foc) if foc else c
    return f
def HX(a): return T((0,HY,HZ))@R(-a,'X')@T((0,-HY,-HZ))
def HR(a): return T((0,YP,ZP))@R(a,'X')@T((0,-YP,-ZP))
HID0=T((0,0,-400)); 
PW=lambda a,b=1e9: (lambda t:[0,(1 if (t%.42)<.21 else .04) if a<t<b else (1 if t>=b else 0),0])      # PWR light: blinks, then stays on
