// All light comes from Blender: baked light pictures + a blurred room for reflections + Blender's own color table.
export const common=(NM,LV,LA=[],AR=[])=>/* glsl */`
precision highp float; precision highp sampler2DArray; precision highp sampler3D;
#define NM ${NM}
uniform sampler2DArray uLight,uEnv; uniform float uRange,uBase,uBoost; uniform vec4 uMv[NM]; uniform float uRef[NM],uHome[NM]; uniform vec4 uVo[NM+1]; uniform int uOwn; uniform vec3 uEye,uFwd;
const float RO[${LV.length}]=float[${LV.length}](${LV.map(x=>x.toFixed(3)).join()});
vec3 sq(vec3 c){return c*c*uRange;}
float lost=0.,dark=0.; // how much the saved shadows of the other parts do not fit here, because this part is pulled away from its place
vec3 lightAt(sampler2DArray t,vec2 uv,int own,float away){ // light now = own light x (light with part / light without it) for every later part
  vec3 E=own<0?sq(texture(t,vec3(uv,uBase)).rgb):vec3(0.);
  for(int j=0;j<NM;j++){ if(j<own||uMv[j].w<=0.) continue; vec4 m=uMv[j]; float far=away; if(j!=own&&away>0.){ float r=smoothstep(.1,.5,distance(uVo[own+1].xyz,uVo[j+1].xyz)); /* moved together: as if both were at home */ if(r<.5) m.xy=vec2(uHome[j]); far*=r; } vec3 a=mix(sq(texture(t,vec3(uv,m.x)).rgb),sq(texture(t,vec3(uv,m.y)).rgb),m.z);
    if(j==own) E=a; else { vec3 b=sq(texture(t,vec3(uv,uRef[j])).rgb); /* almost black without the part: the ratio would be mostly storage noise, and many parts multiply it */ float l=dot(b,vec3(.2126,.7152,.0722)),k=smoothstep(.03,.2,l)*(1.-far); lost=max(lost,(1.-k)*far*m.w); if(j!=own) dark=max(dark,(1.-smoothstep(.03,.2,l))*(away-far)*m.w) /* moved together, but inside the model there was no light to compare: look live too */; E*=mix(vec3(1.),clamp((a+.006)/(b+.006),0.,4.),m.w*k); } }
  return E; }
vec2 sph(vec3 d){return vec2(.5+atan(d.x,d.y)/6.2831853,.5+asin(clamp(d.z,-1.,1.))/3.14159265);}
bool farRay=false; // this ray goes past the table and the wall into the far room: use the room picture without them, for mirrors
vec3 env(vec3 d,float r){ vec2 p=sph(d); bool fr=farRay&&r<.15; int i=0; for(int k=0;k<${LV.length-2};k++) if(r>=RO[k+1]) i=k+1; float f=clamp((r-RO[i])/(RO[i+1]-RO[i]),0.,1.); if(fr) f=0.; return mix(textureLod(uEnv,vec3(p,fr?${LV.length+1}.:float(i)),0.).rgb,textureLod(uEnv,vec3(p,float(i+1)),0.).rgb,f); }
vec3 irr(vec3 d){return textureLod(uEnv,vec3(sph(d),${LV.length}.),0.).rgb;}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec2 brdf(float r,float nv){ vec4 c0=vec4(-1.,-.0275,-.572,.022),c1=vec4(1.,.0425,1.04,-.04); vec4 q=r*c0+c1; float a=min(q.x*q.x,exp2(-9.28*nv))*q.x+q.y; return vec2(-1.04,1.04)*a+q.zw; }
// lamps are about half a metre away: aim the reflection at a ball of that size, not at infinity
uniform vec3 uCen; uniform float uBall;
float hitT(vec3 P,vec3 d){ float t=1e9; if(d.z<-1e-4){ float k=-P.z/d.z; vec2 h=P.xy+d.xy*k; if(k>0.&&abs(h.x)<90.&&h.y>-60.&&h.y<70.) t=k; }
  if(d.y>1e-4){ float k=(105.-P.y)/d.y; vec2 h=P.xz+d.xz*k; if(k>0.&&k<t&&abs(h.x)<200.&&h.y>-60.&&h.y<160.) t=k; } return t; }
vec3 near(vec3 P,vec3 d){ // the 360 picture was taken at uCen: the table and the wall are close, so find the true spot there. The room behind them is far away
  float t=hitT(P,d); farRay=t>1e8&&(d.y<.2||hitT(uCen,d)<1e8); return t<1e8?normalize(P+d*t-uCen):d; }
// live reflections of the parts: walk along a ray through the parts' distance maps. A wide cone gives a soft result for rough plastic
const int NV=${NM+1}; uniform vec4 uVs[NV]; uniform vec3 uVm[NV],uVt; uniform float uVk[NV],uTr; uniform int uVn; uniform sampler3D uV; bool traceOn=true; int noV=-1;
vec4 seen(vec3 P,vec3 d,float tn){ vec4 h=vec4(0.,0.,0.,1.); vec3 iv=1./(d+vec3(equal(d,vec3(0.)))*1e-6);
  for(int i=0;i<NV;i++){ if(uVo[i].w<.5||noV>=0&&(i==0||i==noV||dark<.5&&distance(uVo[i].xyz,uVo[noV].xyz)<.3)) continue; float vk=uVk[i]; vec3 q=P-uVo[i].xyz-uVm[i],a=-q*iv,b=(uVs[i].xyz*vk-q)*iv,lo=min(a,b),hi=max(a,b); float t=max(max(lo.x,max(lo.y,lo.z)),.12),t1=min(hi.x,min(hi.y,hi.z));
    for(int k=0;k<uVn;k++){ if(t>=t1) break; vec3 c=clamp((q+d*t)/vk,vec3(.5),uVs[i].xyz-.5); c.z+=uVs[i].w; vec4 s=textureLod(uV,c/uVt,0.); float D=s.a*1.6,v=clamp((D-.075)/(tn*t*.3+.03),0.,1.); if(v<h.a) h=vec4(s.rgb*s.rgb*2.,v); if(v<=0.) break; t+=max(D*.85,.07); } if(h.a<=0.) break; }
  return h; }
// how much of the light from above and around reaches this spot past the other moving parts: seven wide looks
float open(vec3 P,vec3 N,int own){ noV=own; vec3 T=normalize(abs(N.z)<.9?cross(N,vec3(0.,0.,1.)):cross(N,vec3(1.,0.,0.))),B=cross(N,T); float s=0.,w=0.; for(int i=0;i<7;i++){ float a=float(i)*1.0472,c=i==0?1.:.55; vec3 d=i==0?N:N*c+(T*cos(a)+B*sin(a))*.835; float k=c*(i==0?.6:1.)*lum(env(d,.6)); s+=k*seen(P,d,.45).a; w+=k; } noV=-1; return s/max(w,1e-5); }
// soft lamps, from their true place and size (linearly transformed cosines, Heitz et al. 2016)
uniform sampler2D uL1,uL2;
${(()=>{const v=a=>`vec3(${a.map(x=>x.toFixed(4))})`,A=(n,l)=>`const vec3 ${n}[${Math.max(1,l.length)}]=vec3[${Math.max(1,l.length)}](${(l.length?l:[[0,0,0]]).map(v)});`,c=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],R=AR.map(l=>{const n=c(l.x,l.y);return n[0]*l.dir[0]+n[1]*l.dir[1]+n[2]*l.dir[2]>0?l:{...l,x:l.y,y:l.x}});return `const int NA=${AR.length},NL=${LA.length};`+A('AC',R.map(l=>l.pos))+A('AX',R.map(l=>l.x))+A('AY',R.map(l=>l.y))+A('AD',R.map(l=>l.dir))+A('AL',R.map(l=>l.light))+A('LD',LA.map(l=>l.dir))+A('LP',LA.map(l=>l.power))})()}
vec3 lampsOn(vec3 n){ vec3 s=vec3(0.); for(int i=0;i<NL;i++) s+=LP[i]*max(dot(n,LD[i]),0.); return s/3.14159265; }
vec3 edge(vec3 a,vec3 b){ float x=dot(a,b),y=abs(x),v=(.8543985+(.4965155+.0145206*y)*y)/(3.4175940+(4.1616724+y)*y); return cross(a,b)*(x>0.?v:.5*inversesqrt(max(1.-x*x,1e-7))-v); }
float rect(mat3 M,vec3 p,vec3 X,vec3 Y){ vec3 a=normalize(M*(p-X-Y)),b=normalize(M*(p+X-Y)),c=normalize(M*(p+X+Y)),d=normalize(M*(p-X+Y)),f=edge(a,b)+edge(b,c)+edge(c,d)+edge(d,a); float l=length(f); return max((l*l+f.z)/(l+1.),0.); }
float bulb(vec3 N,vec3 V,vec3 L,float ro){ vec3 H=normalize(L+V); float nl=dot(N,L); if(nl<=0.) return 0.; float nv=clamp(dot(N,V),.02,1.),a=ro*ro+.012,a2=a*a,nh=max(dot(N,H),0.),d=nh*nh*(a2-1.)+1.; return nl*a2/(3.14159265*d*d)*.5/mix(2.*nl*nv,nl+nv,a); }
mat3 ltc(vec3 N,vec3 V,float ro,out vec4 t2){ vec2 uv=vec2(ro,sqrt(1.-clamp(dot(N,V),0.,1.)))*(63./64.)+.5/64.; vec4 a=textureLod(uL1,uv,0.); t2=textureLod(uL2,uv,0.); vec3 T=normalize(V-N*dot(V,N)),B=-cross(N,T); return mat3(vec3(a.x,0.,a.y),vec3(0.,1.,0.),vec3(a.z,0.,a.w))*transpose(mat3(T,B,N)); }
// one true scattered mirror ray per picture sample (GGX visible normals, Dupuy and Benyoub 2023). Mixed over many samples this is what Cycles does
uniform vec3 uJ;
vec3 scatter(vec3 N,vec3 V,vec3 Ng,float ro,vec3 R){ vec2 g=floor(gl_FragCoord.xy); float n1=fract(52.9829189*fract(dot(g,vec2(.06711056,.00583715)))),n2=fract(52.9829189*fract(dot(g+vec2(47.,17.),vec2(.00583715,.06711056)))); vec2 u=fract(vec2(n1,n2)+uJ.xy);
  float a=max(ro*ro,.0004); vec3 T=normalize(abs(N.z)<.9?cross(N,vec3(0.,0.,1.)):cross(N,vec3(1.,0.,0.))),B=cross(N,T),v=vec3(dot(V,T),dot(V,B),max(dot(V,N),.02)); vec3 w=normalize(vec3(a*v.xy,v.z)); float z=(1.-u.y)*(1.+w.z)-w.z,q=sqrt(max(0.,1.-z*z)),f=6.2831853*u.x; vec3 h=vec3(q*cos(f),q*sin(f),z)+w; h=normalize(vec3(a*h.xy,max(h.z,1e-4)));
  vec3 d=reflect(-V,T*h.x+B*h.y+N*h.z); return dot(d,Ng)>.01?d:R; }
// the mirror ray missed this lamp: take a random spot on it, where the shine is strong more often. Always taking the nearest edge gave sharp lines in soft shine. Not in exact mode: Blender's correction already does this there
vec2 onLamp(vec3 N,vec3 V,vec3 p,vec3 X,vec3 Y,vec3 D,float ro,float s){ vec2 g=floor(gl_FragCoord.xy)+s*vec2(23.,41.),u=vec2(fract(52.9829189*fract(dot(g,vec2(.06711056,.00583715)))),fract(52.9829189*fract(dot(g+vec2(31.,67.),vec2(.00583715,.06711056)))))+uJ.xy,e=vec2(0.); float a=max(ro*ro,.02),a2=a*a,W=0.,z=fract(u.x*7.13+u.y*3.71);
  for(int k=0;k<4;k++){ vec2 c=fract(u+float(k)*vec2(.7548776662,.5698402910))*2.-1.; vec3 q=p+X*c.x+Y*c.y; float l2=dot(q,q); vec3 L=q*inversesqrt(l2); float nl=dot(N,L); if(nl<=0.) continue; float nh=max(dot(N,normalize(L+V)),0.),t=nh*nh*(a2-1.)+1.,w=nl/(nl+a)*max(-dot(L,D),0.)/(l2*t*t); W+=w; float r=w/max(W,1e-20); if(z<r){ e=c; z/=r; } else z=(z-r)/(1.-r); }
  return e; }
vec3 shade(vec3 P,vec3 Ng,vec3 N,vec3 V,vec3 alb,float ro,float metal,float coat,vec3 E,float sk){
  vec3 ig=irr(Ng),lg=lampsOn(Ng),bg=max(ig-lg,.02); float ll=lum(lg),ao=clamp(lum(E)/max(lum(ig),1e-3),0.,1.),lit=smoothstep(.1,.75,(lum(E)-.7*lum(bg))/max(ll,.05)); // lit: guess if this spot sees the bulbs
  vec3 ln=lampsOn(N); E*=clamp((max(irr(N)-ln,.02)+ln*lit+.02)/(bg+lg*lit+.02),.35,2.5); E+=uBoost*irr(N);
  float nv=clamp(dot(N,V),.02,1.); vec3 F0=mix(vec3(.04),alb,metal),R=reflect(-V,N); R=normalize(R+Ng*max(0.,-dot(R,Ng))*1.02);
  float so=clamp(pow(nv+ao,exp2(-16.*ro-1.))-1.+ao,0.,1.); vec2 b=brdf(ro,nv); vec3 s=F0*b.x+b.y,Rn=near(P,R); bool tr=traceOn&&uTr>.5,ct=coat>0.; float tn=ct?.02:ro*ro*1.1+.02,fc=ct?(.04+.96*pow(1.-nv,5.))*coat:0.;
  vec4 t2,u2; mat3 M=ltc(N,V,ro,t2),Mc=ct?ltc(N,V,.08,u2):M; vec3 F=F0*t2.x+(1.-F0)*t2.y,Fc=vec3(.04*u2.x+.96*u2.y)*coat;
  vec3 spec=vec3(0.),top=vec3(0.),S=P+Ng*.14,Q=R; if(uJ.z>.5&&tr&&!ct){ Q=scatter(N,V,Ng,ro,R); tn=.03; }
  for(int r=0;r<1+NL+NA;r++){ vec3 d=Q,k=s,kc=vec3(fc); float w=tn; // one loop for every ray: the reflection, the bulbs, the soft lamps
    if(r==0){ k=s*env(Rn,ro); if(ct) kc=fc*env(Rn,.05); }
    else if(r<=NL){ d=LD[r-1]; float vh=pow(1.-max(dot(V,normalize(d+V)),0.),5.); k=LP[r-1]*(F0+(1.-F0)*vh)*bulb(N,V,d,ro); kc=ct?LP[r-1]*(.04+.96*vh)*bulb(N,V,d,.08)*coat:vec3(0.); w=.024; }
    else { int i=r-1-NL; vec3 p=AC[i]-P; if(dot(AD[i],p)>=0.) continue; k=AL[i]*F*rect(M,p,AX[i],AY[i]); kc=ct?AL[i]*Fc*rect(Mc,p,AX[i],AY[i]):vec3(0.); float den=dot(Q,AD[i]); vec3 q=den<-.05?Q*(dot(p,AD[i])/den)-p:Q*length(p)-p; vec2 e=vec2(dot(q,AX[i])/dot(AX[i],AX[i]),dot(q,AY[i])/dot(AY[i],AY[i])); if(uJ.z>1.5&&tr&&!ct&&(den>=-.05||max(abs(e.x),abs(e.y))>1.)) e=onLamp(N,V,p,AX[i],AY[i],AD[i],ro,float(i)); d=normalize(p+AX[i]*clamp(e.x,-1.,1.)+AY[i]*clamp(e.y,-1.,1.)); }
    vec3 kk=k+kc; if(r>0&&max(kk.x,max(kk.y,kk.z))<.0015) continue;
    vec4 h=vec4(0.,0.,0.,r>0&&r<=NL?lit:so); if(tr){ if(r>0&&dot(d,Ng)<=0.) continue; h=seen(S,d,w); }
    spec+=k*h.a; top+=kc*h.a; if(r==0&&tr){ spec+=s*h.rgb*(1.-h.a); top+=fc*h.rgb*(1.-h.a); } }
  return (alb*(1.-metal)*(1.-lum(s))*E+spec*sk)*(1.-fc)+top; }
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
`
export const partV=/* glsl */`
in vec2 luv; in vec3 flex; uniform float uFlex; uniform mat4 uObj; out vec2 vUv; out vec3 vP,vN,vO,vX;
void main(){ vX=flex; vec3 p=position+flex*uFlex; vUv=luv; vO=(uObj*vec4(position,1.)).xyz; vN=normal; vec4 w=modelMatrix*vec4(p,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`
export const partF=c=>c+/* glsl */`

uniform sampler2D uNrm; uniform mat4 uObj; uniform vec3 uCol,uGlowC; uniform float uRo,uMetal,uCoat,uPrinted,uGlow,uCut,uCutAt; in vec2 vUv; in vec3 vP,vN,vO; out vec4 o;
void main(){
  if(uCut>.5&&vP.y<uCutAt) discard;
  vec3 V=normalize(uEye-vP); float z=dot(vP-uEye,uFwd);
  if(uCut>.5&&!gl_FrontFacing){ o=vec4((uCol+.06)*(1.-uMetal*.5)*.5*irr(vec3(0,-1,0)),z); return; } // solid cut face
  vec3 Ng=normalize(vN),n=texture(uNrm,vUv).rgb*2.-1.,N=length(n)>.5&&dot(n,Ng)>.1?normalize(n):Ng; N=normalize(mix(Ng,N,smoothstep(.0002,.002,1.-dot(N,Ng)))); vec3 col=uCol; float ro=uRo;
  if(uPrinted>.5){ // 0.2 mm layer lines on the sides, 0.42 mm lines on flat faces, like the Blender material
    mat3 M=mat3(uObj); vec3 on=normalize(M*Ng); float d=distance(vP,uEye),st=mix(.42,.05,clamp((d-14.)/34.,0.,1.));
    float nz=vn(vO*.9)*.5+vn(vO*2.1)*.28+vn(vO*4.7)*.22; col*=mix(.94,1.06,nz); ro+=mix(-.05,.05,nz);
    vec3 dir; float ph,am; float per; if(abs(on.z)>.9){dir=vec3(.7071,.7071,0.);per=.042;ph=(vO.x+vO.y)/1.41421;am=.45;}else{dir=vec3(0,0,1);per=.02;ph=vO.z+.004*vn(vO*1.7);am=1.;}
    float fw=max(length(vec2(dFdx(ph),dFdy(ph)))/per,1e-4),k=1.-smoothstep(.22,.6,fw),x=ph*3.14159265/per,sl=.011*am*3.14159265/per; float g=cos(x)*sign(sin(x))*sl*st;
    vec3 wd=normalize(transpose(M)*dir); wd-=N*dot(wd,N); N=normalize(N-wd*g*k); float a=ro*ro; a=sqrt(a*a+(1.-k)*st*st*sl*sl*.35); ro=sqrt(min(a,1.));
  }
  float away=uOwn<0||uCut>.5?0.:smoothstep(.3,1.5,length(uVo[uOwn+1].xyz)); vec3 E=lightAt(uLight,vUv,uOwn,away); lost=max(lost,dark); if(lost>.01) E*=mix(1.,open(vP+Ng*.14,Ng,uOwn+1),lost); vec3 c=shade(vP,Ng,N,V,col,ro,uMetal,uCoat,E,1.);
  float f=pow(1.-clamp(dot(Ng,V),0.,1.),2.); c=c*(1.+.28*uGlow)+uGlowC*uGlow*(.012+.55*f*f); o=vec4(c,z); }`
export const flatV=/* glsl */`in vec2 luv; in vec3 tint; out vec2 vUv; out vec3 vP,vN,vC,vX; void main(){ vX=vec3(0); vUv=luv; vN=normal; vC=tint; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`
export const tableF=c=>c+/* glsl */`
uniform float uTs; uniform sampler2D uWn,uWnN,uWf,uWfN,uFar; uniform sampler2DArray uTab; uniform float uCut; uniform vec4 uNear,uWood,uAll; in vec2 vUv; in vec3 vP,vN,vC; out vec4 o;
float inside(vec2 p,vec4 r,float e){vec2 a=(p-r.xy)/e,b=(r.zw-p)/e;return clamp(min(min(a.x,a.y),min(b.x,b.y)),0.,1.);}
void main(){ vec2 p=vP.xy,a=(p-uAll.xy)/(uAll.zw-uAll.xy),w=(p-uWood.xy)/(uWood.zw-uWood.xy),l=(p-uNear.xy)/(uNear.zw-uNear.xy); float kw=inside(p,uWood,2.),kl=inside(p,uNear,4.);
  vec3 cf=texture(uWf,a).rgb,cn=texture(uWn,w).rgb,nf=texture(uWfN,a).rgb,nn=texture(uWnN,w).rgb; vec3 col=mix(cf,cn,kw)/1.6,q=mix(nf,nn,kw); vec3 N=vec3(q.xy*2.-1.,0.); N.z=sqrt(max(.05,1.-dot(N.xy,N.xy)));
  vec3 ff=texture(uFar,a).rgb; vec3 E=ff*ff*uRange; vec3 open=E*.62; if(kl>0.) E=mix(E,lightAt(uTab,l,-1,0.),kl); if(uCut>.5) E=max(E,open);
  vec3 V=normalize(uEye-vP); float save=uBoost; o=vec4(shade(vP,vec3(0,0,1),normalize(N),V,col,q.z,0.,0.,E,uTs),dot(vP-uEye,uFwd)); }`
export const farF=c=>c.replace('h=seen(S,d,w);','')+/* glsl */`uniform sampler2D uMap; in vec2 vUv; in vec3 vP,vN,vC; out vec4 o; void main(){ traceOn=false; vec3 e=texture(uMap,vUv).rgb; vec3 V=normalize(uEye-vP); o=vec4(shade(vP,normalize(vN),normalize(vN),V,vC,.6,0.,0.,e*e*uRange,1.),dot(vP-uEye,uFwd)); }`
export const skyV=/* glsl */`out vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*viewMatrix*vec4(cameraPosition+position*900.,1.); gl_Position=p.xyww; }`
export const skyF=/* glsl */`precision highp float; uniform sampler2D uMap; in vec3 vD; out vec4 o; void main(){ vec3 d=normalize(vD); vec3 c=texture(uMap,vec2(.5+atan(d.x,d.y)/6.2831853,.5+asin(clamp(d.z,-1.,1.))/3.14159265)).rgb; o=vec4(c*c*6.,400.); }`
// the room picture behind everything: a place 400 cm away in the same direction, so it can carry Blender's look too
export const skyFixV=/* glsl */`uniform vec3 uFwdF; out vec3 vD,vX; void main(){ vX=vec3(0); vD=position; vec4 p=projectionMatrix*viewMatrix*vec4(cameraPosition+position*900.,1.); gl_Position=p.xyww; }`
export const arrowV=/* glsl */`out vec3 vN,vP; void main(){ vN=mat3(modelMatrix)*normal; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`
export const arrowF=c=>c+/* glsl */`in vec3 vN,vP; uniform float uA; out vec4 o; void main(){ vec3 N=normalize(vN); o=vec4(vec3(.75,.01,.01)*irr(N)*.95+vec3(.35,.0035,.002)+env(reflect(normalize(vP-uEye),N),.6)*.04,dot(vP-uEye,uFwd)); }`
export const quadV=/* glsl */`out vec2 q; void main(){ q=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`
// Blender's exact look, carried from two key pictures onto every surface in between.
// vP is where a spot is now, D0/D1 bring it to where it was in the key picture, M0/M1 find it in that picture
export const difF=/* glsl */`precision highp float; uniform sampler2D cyc,live,z; in vec2 q; out vec4 o; void main(){ o=vec4(texture(cyc,q).rgb-texture(live,q).rgb,texture(z,q).a); }`
// a small key picture (laptops): take only the difference to Blender from it, spread by surface: the same depth and the same colour in my own picture. The sharp details are mine
export const upF=/* glsl */`precision highp float; uniform sampler2D cyc,lo,loz,hi,hiz; uniform vec2 lr; uniform float uZf,uK; in vec2 q; out vec4 o; void main(){ vec3 h=texture(hi,q).rgb; float z=texture(hiz,q).a,tol=.11+.02*max(0.,abs(z-uZf)-6.); vec2 p=q*lr-.5,b=floor(p); vec4 s=vec4(0); for(int y=-1;y<3;y++) for(int x=-1;x<3;x++){ vec2 c=b+vec2(x,y),d=c-p; ivec2 i=ivec2(clamp(c,vec2(0),lr-1.)); vec3 l=texelFetch(lo,i,0).rgb,e=l-h; float dz=(texelFetch(loz,i,0).a-z)/tol; s+=vec4(texelFetch(cyc,i,0).rgb-l,1.)*exp(-dot(d,d)*1.1)*(exp(-min(dz*dz,30.)*.5-dot(e,e)*uK)+1e-5); } o=vec4(clamp(h+s.rgb/s.a,0.,1.),1.); }`
const FIX=/* glsl */`precision highp float; uniform sampler2D C0,C1,T0,T1; uniform mat4 M0,M1; uniform vec3 E0,E1,F0,F1,D0,D1,G0,G1; uniform float w,uZf; uniform mat4 Mc; uniform vec2 uRes; uniform float X0,X1; uniform sampler2D ZA; FIXIN layout(location=0) out vec4 o; layout(location=1) out vec4 ow; vec3 q0,q1;
// the key pictures are already smooth: read them as seen through the middle of the pixel and of the lens
vec2 of; void mid(){ vec4 c=Mc*vec4(vP,1.); of=c.xy/c.w*.5+.5-gl_FragCoord.xy/uRes; }
// hidden in the key picture (deep in a narrow gap)? Then borrow from the closest pixels that show something at the same depth
vec4 one(sampler2D C,mat4 M,vec3 E,vec3 F,vec3 p){ vec4 c=M*vec4(p,1.); vec2 q=c.xy/c.w*.5+.5-of; vec2 e=min(q,1.-q); vec4 t=textureLod(C,q,0.); float z=dot(p-E,F),tol=.11+.02*max(0.,abs(z-uZf)-6.),ed=min(e.x,e.y),in_=max(smoothstep(-.001,.012,ed),.002*smoothstep(-.03,-.001,ed)) /* just outside the key picture: its border is still the best guess */,k=1.-smoothstep(1.,3.,abs(t.a-z)/tol); if(k>.5) return vec4(t.rgb,in_*k);
  float oc=smoothstep(2.,4.,(z-t.a)/tol); if(oc<=0.) return vec4(t.rgb,in_*max(k,.004)); // not hidden: this is a smooth edge, and it needs its own mix
  vec4 s=vec4(0); float near=t.a; for(int i=0;i<16;i++){ float r=1.5+float(i)*.45,a=float(i)*2.39996; vec4 x=textureLod(C,q+vec2(cos(a),sin(a))*r/uRes,0.); if(r<3.6) near=min(near,x.a); s+=vec4(x.rgb,1.)*(1.-smoothstep(1.,2.,abs(x.a-z)/tol))/(r*r); }
  oc*=1.-smoothstep(.5,1.5,(t.a-near)/tol); return vec4(mix(t.rgb,s.rgb/max(s.a,1e-4),oc*smoothstep(0.,.02,s.a)),in_*max(k,.004)); }
// Blender's own colour at a place, and how sure we are that this surface is there
vec4 see(sampler2D C,sampler2D T,mat4 M,vec3 E,vec3 F,vec3 p){ vec4 c=M*vec4(p,1.); return vec4(texture(T,c.xy/c.w*.5+.5-of).rgb,one(C,M,E,F,p).a); }
void main(){ PLACE mid(); q0=vP+D0+vX*X0; q1=vP+D1+vX*X1; vec4 a=one(C0,M0,E0,F0,q0),b=one(C1,M1,E1,F1,q1); float x=a.a*(1.-w),y=b.a*w,s=x+y; o=vec4((a.rgb*x+b.rgb*y)/max(s,1e-6)*smoothstep(0.,.0003,s),0.);
  // a part slides: light that stays in place (a shadow at a hole) must not travel with it. Both key pictures show the same colour here? Then take that colour
  if(any(notEqual(G0,D0))||any(notEqual(G1,D1))){ vec3 m=(D1-D0)-(G1-G0); float k=1.; vec3 T=vec3(0); for(int i=-1;i<=1;i++){ vec3 p=vP+m*(float(i)*.06); vec4 c=see(C0,T0,M0,E0,F0,p+G0),d=see(C1,T1,M1,E1,F1,p+G1); vec3 u=abs(c.rgb-d.rgb); float h=smoothstep(.3,.8,min(c.a,d.a)); k=min(k,1.-smoothstep(.02,.06,max(u.r,max(u.g,u.b)))*h); if(i==0){ T=mix(c.rgb,d.rgb,w); k=min(k,h); } } // but a mark that travels with the part (letters, edges) stays
    vec4 c=see(C0,T0,M0,E0,F0,q0),d=see(C1,T1,M1,E1,F1,q1); vec3 u=abs(c.rgb-d.rgb),v=abs(mix(c.rgb,d.rgb,w)-T); k*=1.-smoothstep(.3,.8,min(c.a,d.a))*(1.-smoothstep(.04,.1,max(u.r,max(u.g,u.b))))*smoothstep(.01,.04,max(v.r,max(v.g,v.b)));
    o=vec4(mix(o.rgb,T,k),k); }
  // on a soft edge the surface in front decides: its key pixel already holds the same mix of front and back
  vec4 cc=Mc*vec4(vP,1.); float zd=cc.w-texelFetch(ZA,ivec2(gl_FragCoord.xy),0).a,zt=.11+.02*max(0.,abs(cc.w-uZf)-6.),wt=mix(1.,.04,smoothstep(1.,3.,zd/zt)); o*=wt; ow=vec4(wt); }`
export const fixF=FIX.replace('FIXIN','in vec3 vP,vX;').replace('PLACE',''),fixSkyF=FIX.replace('FIXIN','in vec3 vD,vX; uniform vec3 uFwdF; vec3 vP;').replace('PLACE','vec3 dd=normalize(vD); vP=cameraPosition+dd*400./max(dot(dd,uFwdF),.05);')
export const accF=/* glsl */`precision highp float; uniform sampler2D a,b; uniform float k,cap; in vec2 q; out vec4 o; void main(){ vec4 s=texture(b,q); float m=max(s.r,max(s.g,s.b)); if(m>cap) s.rgb*=cap/m; o=mix(texture(a,q),s,k); }`
// quick lens blur while things move (the still picture uses a real lens instead)
export const finF=/* glsl */`precision highp float; precision highp sampler3D; uniform sampler2D t,prev,uFx,uFw; uniform float uFix; uniform sampler3D lut; uniform float uLens,uFocus,uPx,uMix,uDim; uniform int uTaps; uniform vec2 res; in vec2 q; out vec4 o;
float coc(float z){return clamp(uLens*abs(z-uFocus)/max(z,1.)*uPx,0.,14.);}
vec3 agx(vec3 c){ vec3 l=(log2(max(c,vec3(1e-6)))+10.)/16.; return texture(lut,clamp(l,0.,1.)*(47./48.)+.5/48.).rgb; }
void main(){ vec4 c=texture(t,q); vec3 s=c.rgb; if(uTaps>0){ float r0=coc(c.a),w=1.; vec3 m=min(s,vec3(12.)); float R=0.; for(int i=0;i<6;i++){float a=float(i)*1.0472; R=max(R,coc(texture(t,q+vec2(cos(a),sin(a))*6./res).a));} R=max(R,r0);
    if(R>.7){ for(int i=0;i<uTaps;i++){ float f=(float(i)+.5)/float(uTaps),a=float(i)*2.39996; float r=sqrt(f)*R; vec4 x=texture(t,q+vec2(cos(a),sin(a))*r/res); float cr=x.a>c.a+.5?min(coc(x.a),r0*1.0+.5):coc(x.a); float k=smoothstep(r-1.,r+.5,cr); m+=min(x.rgb,vec3(12.))*k; w+=k; } s=m/w; } }
  if(uMix>0.) s=mix(s,texture(prev,q).rgb,uMix); vec3 g=agx(s); if(uFix>.5) { vec4 f=texture(uFx,q)/max(texture(uFw,q).r,1e-4); g=clamp(g*(1.-f.a)+f.rgb,0.,1.); }; g*=uDim; float n=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); o=vec4(g+(n-.5)/255.,1.); }`
