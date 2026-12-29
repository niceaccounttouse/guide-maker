import * as THREE from 'three'
import * as S from './shaders.js'
import {RectAreaLightTexturesLib} from 'three/examples/jsm/lights/RectAreaLightTexturesLib.js'
import {bytes,gunzip,bitmap,layers} from './load.js'
import {play,wake,setSound} from './sound.js'
import {makeVideo,timeline,picture,moment,keyViews,exactPicture,frames} from './video.js'
const $=s=>document.querySelector(s),clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,ease=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)},E=(t,a,b)=>ease((t-a)/(b-a))
const A=JSON.parse($('#assets').textContent),G=JSON.parse($('#steps').textContent),P=G.parts,PI=Object.fromEntries(P.map((p,i)=>[p.id,i])),M=A.meta
const phone=matchMedia('(pointer:coarse)').matches&&Math.min(screen.width,screen.height)<900
const log=[];const note=(type,o)=>{log.push({type,t:performance.now(),...o})}
// ---------- place of a part on its path, and what stops it
const pathAt=(p,d)=>{const q=p.path;let i=0;while(i<q.length-2&&d>q[i+1].at)i++;const a=q[i],b=q[i+1],t=(d-a.at)/(b.at-a.at);return[0,1,2].map(k=>lerp(a.move[k],b.move[k],t))}
const st=P.map(p=>({d:p.start,on:true,w:1,press:null,flex:0})),CO=A.collide,SP=CO.step
function blockedAt(i,d){ // returns the part that is in the way, or null. d is a grid place
  const n=Math.round(d/SP),near=(row,x)=>{const a=Math.floor(x+1e-6),b=Math.min(row.length-1,Math.ceil(x-1e-6));return row[a]==='#'||row[b]==='#'}
  if(n===0&&P.every((p,j)=>j===i||!st[j].on||st[j].d<1e-4||!CO.pairs[pk(i,j)]))return null
  if(n>0&&CO.fixed[P[i].id].row[n]==='#')return'box'
  for(let j=0;j<P.length;j++){if(j===i||!st[j].on)continue;const x=st[j].d/SP;if(i<j){const r=CO.pairs[pk(i,j)][n];if(r&&near(r,x)&&!(n===0&&x<1e-3))return P[j].id}
    else{const t=CO.pairs[pk(i,j)],a=Math.floor(x+1e-6),b=Math.min(t.length-1,Math.ceil(x-1e-6));if((t[a][n]==='#'||t[b][n]==='#')&&!(n===0&&x<1e-3))return P[j].id}}
  return null}
const pk=(i,j)=>i<j?P[i].id+'|'+P[j].id:P[j].id+'|'+P[i].id
function slide(i,to){ // walk in 1 mm steps, so nothing can be jumped over
  const s=st[i];to=clamp(to,0,P[i].max);let d=s.d;const dir=Math.sign(to-d);if(!dir)return null
  if(Math.abs(to-d)<1e-7){s.d=to;return null}
  while(Math.abs(to-d)>1e-9){let g=dir>0?Math.floor(d/SP+1e-6)+1:Math.ceil(d/SP-1e-6)-1;const nx=dir>0?Math.min(to,g*SP):Math.max(to,g*SP),by=blockedAt(i,clamp(g*SP,0,P[i].max));if(by){s.d=d;return by}d=nx}
  s.d=d;return null}
// ---------- drawing
const LT=RectAreaLightTexturesLib.init();for(const t of[LT.LTC_HALF_1,LT.LTC_HALF_2]){t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true}
const canvas=$('#view'),R=new THREE.WebGLRenderer({canvas,antialias:false,powerPreference:'high-performance'});R.toneMapping=THREE.NoToneMapping;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.autoClear=false
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(30,1,1,2000);cam.up.set(0,0,1);cam.matrixAutoUpdate=false
const U={uLight:{value:null},uEnv:{value:null},uRange:{value:M.range},uBase:{value:0},uBoost:{value:0},uMv:{value:P.map(()=>new THREE.Vector4())},uRef:{value:P.map(()=>0)},uHome:{value:P.map(()=>0)},uEye:{value:new THREE.Vector3()},uFwd:{value:new THREE.Vector3()},uNrm:{value:null},uCut:{value:0},uCen:{value:new THREE.Vector3(...G.scene.center)},uBall:{value:G.scene.lampDistance||52},uCutAt:{value:0},uTr:{value:0},uJ:{value:new THREE.Vector3()},uL1:{value:LT.LTC_HALF_1},uL2:{value:LT.LTC_HALF_2},uVn:{value:phone?12:18},uVo:{value:[0,...P].map(()=>new THREE.Vector4())},uVm:{value:[0,...P].map(()=>new THREE.Vector3())},uVs:{value:[0,...P].map(()=>new THREE.Vector4(1,1,1,0))},uVk:{value:[0,...P].map(()=>.12)},uVt:{value:new THREE.Vector3(1,1,1)},uV:{value:null},uGlowC:{value:new THREE.Vector3(1.6,.55,.08)}}
const COM=S.common(P.length,M.env.rough,M.lamps,M.area||[]),mat=(v,f,u={},o={})=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:v,fragmentShader:f,uniforms:{...U,uOwn:{value:-1},...u},...o})
const nodes={},partMats=P.map(()=>[]),allMats=[]
const tex=(b,srgb)=>{const t=new THREE.Texture(b);t.flipY=false;t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.anisotropy=phone?4:12;t.colorSpace=srgb?THREE.SRGBColorSpace:THREE.NoColorSpace;t.needsUpdate=true;return t}
const arr=(d,w,h,n,o={})=>{const t=new THREE.DataArrayTexture(d,w,h,n);t.format=THREE.RGBAFormat;t.minFilter=t.magFilter=THREE.LinearFilter;Object.assign(t,o);t.needsUpdate=true;return t}
function grow(src,{w,h,sizes}){const o=new Uint16Array(w*h*4*sizes.length).fill(15360),{fromHalfFloat:F,toHalfFloat:H2}=THREE.DataUtils;let p=0;sizes.forEach(([sh,sw],l)=>{const f=new Float32Array(sh*sw*3);for(let i=0;i<f.length;i++)f[i]=F(src[p+i]);p+=f.length
  for(let y=0;y<h;y++){const v=(y+.5)*sh/h-.5,y0=Math.floor(v),fy=v-y0,a=clamp(y0,0,sh-1)*sw,b=clamp(y0+1,0,sh-1)*sw;for(let x=0;x<w;x++){const u=(x+.5)*sw/w-.5,x0=Math.floor(u),fx=u-x0,c=(x0+sw)%sw,d=(x0+1)%sw,q=((l*h+y)*w+x)*4;for(let k=0;k<3;k++)o[q+k]=H2((f[(a+c)*3+k]*(1-fx)+f[(a+d)*3+k]*fx)*(1-fy)+(f[(b+c)*3+k]*(1-fx)+f[(b+d)*3+k]*fx)*fy)}}});return o}
const TS={value:1},VX={}
const useVox=(i,v)=>{U.uVm.value[i].set(...v.min);U.uVs.value[i].set(...v.size,v.z);U.uVk.value[i]=v.step}
async function load(){
  const D=A.data;let n=0;const total=D.light.length*2+6,tick=()=>{$('#bar').style.width=(++n/total*100)+'%'},ls=phone?Math.min(512,M.size):M.size
  const [lig,tab]=[await layers(D.light,ls,tick),await layers(D.table,M.tsize,tick)];U.uLight.value=arr(lig,ls,ls,M.layers);const tabT=arr(tab,M.tsize,M.tsize,M.layers)
  const ev=grow(new Uint16Array((await gunzip(D.env)).buffer),M.env);U.uEnv.value=arr(ev,M.env.w,M.env.h,M.env.sizes.length,{type:THREE.HalfFloatType,wrapS:THREE.RepeatWrapping});tick()
  const small=async(s,max)=>{let b=await bitmap(s);if(phone&&b.width>max){const k=max/b.width;b=await bitmap(s,{resizeWidth:max,resizeHeight:Math.round(b.height*k),resizeQuality:'high'})}return b}
  U.uNrm.value=tex(await small(D.normal,2048));tick();const wt={};for(const k of['woodnear','woodfar']){wt[k]=tex(await small(D[k],2048),true);wt[k+'n']=tex(await small(D[k+'_n'],2048))}tick()
  const lut=new THREE.Data3DTexture(await gunzip(D.lut),48,48,48);lut.minFilter=lut.magFilter=THREE.LinearFilter;lut.unpackAlignment=1;lut.needsUpdate=true;fin.uniforms.lut.value=lut;tick()
  const geo=(await gunzip(D.geo)).buffer,dm={}
  for(const d of A.geo.draws){const g=new THREE.BufferGeometry(),n=d.pos[1]/3,at=(k,T,s,norm)=>g.setAttribute(k,new THREE.BufferAttribute(T,s,norm));at('position',new Float32Array(geo,d.pos[0],d.pos[1]),3);at('normal',new Int16Array(geo,d.nor[0],d.nor[1]),3,true);at('luv',new Uint16Array(geo,d.uv[0],d.uv[1]),2,true);at('flex',d.flex?new Float32Array(geo,d.flex[0],d.flex[1]):new Float32Array(n*3),3);g.setIndex(new THREE.BufferAttribute(new Uint32Array(geo,d.idx[0],d.idx[1]),1))
    const m=A.geo.materials[d.material],i=PI[d.group]??-1,o=d.toObject?new THREE.Matrix4().set(...d.toObject.flat()):new THREE.Matrix4(),mt=mat(S.partV,S.partF(COM),{uOwn:{value:i},uCol:{value:new THREE.Vector3(...m.color)},uRo:{value:m.rough},uMetal:{value:m.metal},uCoat:{value:m.coat},uPrinted:{value:+m.printed},uObj:{value:o},uFlex:{value:0},uGlow:{value:0}})
    const me=new THREE.Mesh(g,mt);me.frustumCulled=false;me.userData={group:d.group,object:d.object,sticker:(P[i]?.stickers||[]).includes(d.material)};(nodes[d.group]??=new THREE.Group()).add(me);allMats.push(mt);if(i>=0)partMats[i].push(mt)}
  for(const k in nodes)scene.add(nodes[k])
  const quad=(pts,m,col=[1,1,1])=>{const g=new THREE.BufferGeometry();const[a,b,c]=pts.map(p=>new THREE.Vector3(...p)),n=b.clone().sub(a).cross(c.clone().sub(a)).normalize();g.setAttribute('position',new THREE.Float32BufferAttribute(pts.flat(),3));g.setAttribute('normal',new THREE.Float32BufferAttribute([n,n,n,n].flatMap(v=>v.toArray()),3));g.setAttribute('luv',new THREE.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));g.setAttribute('tint',new THREE.Float32BufferAttribute([...col,...col,...col,...col],3));g.setIndex([0,1,2,0,2,3]);const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=1e4;scene.add(o);return o}
  const v4=a=>({value:new THREE.Vector4(...a)}),ff=async k=>{const t=tex(await bitmap(D[k]));t.generateMipmaps=false;t.minFilter=THREE.LinearFilter;return t}
  const tu={uTab:{value:tabT},uWn:{value:wt.woodnear},uWnN:{value:wt.woodnearn},uWf:{value:wt.woodfar},uWfN:{value:wt.woodfarn},uFar:{value:await ff('light_table_far')},uNear:v4([-26,-28,26,24]),uWood:v4([-20,-20,20,16]),uAll:v4([-90,-60,90,70]),uBoost:{value:0},uTs:TS}
  quad([[-90,-60,0],[90,-60,0],[90,70,0],[-90,70,0]],mat(S.flatV,S.tableF(COM),tu))
  const fm=async k=>mat(S.flatV,S.farF(COM),{uMap:{value:await ff(k)},uBoost:{value:0}});quad([[-200,105,-60],[200,105,-60],[200,105,160],[-200,105,160]],await fm('light_wall'),[.1,.115,.13])
  const f=new Float32Array((await gunzip(D.far)).buffer),g=new THREE.BufferGeometry(),b=new THREE.InterleavedBuffer(f,11);[['position',3,0],['normal',3,3],['luv',2,6],['tint',3,8]].forEach(([k,s,o])=>g.setAttribute(k,new THREE.InterleavedBufferAttribute(b,s,o)));const fo=new THREE.Mesh(g,await fm('light_far'));fo.frustumCulled=false;fo.renderOrder=5e3;scene.add(fo)
  const sky=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),mat(S.skyV,S.skyF,{uMap:{value:await ff('bg')}},{side:THREE.BackSide,depthWrite:false}));sky.frustumCulled=false;sky.renderOrder=2e4;scene.add(sky);tick()
  const bx=new THREE.Box3();for(const k in nodes)for(const m of nodes[k].children)if(m.userData.object||PI[k]!==undefined){m.geometry.computeBoundingBox();bx.union(m.geometry.boundingBox)}const c=$('#cut');c.min=bx.min.y.toFixed(2);c.max=bx.max.y.toFixed(2);c.value=cutAt=lerp(bx.min.y,bx.max.y,.42)
  if(A.vox){const l=Object.keys(A.vox),X=Math.max(...l.map(k=>A.vox[k].size[0])),Y=Math.max(...l.map(k=>A.vox[k].size[1])),Z=l.reduce((a,k)=>a+A.vox[k].size[2],0),o=new Uint8Array(X*Y*Z*4);let z=0;for(const k of l){const v=A.vox[k],[a,b,c]=v.size,d=await gunzip(v.data);for(let q=0;q<c;q++)for(let y=0;y<b;y++)o.set(d.subarray((q*b+y)*a*4,(q*b+y+1)*a*4),((z+q)*Y+y)*X*4);VX[k]={min:v.min,size:v.size,step:v.step,z};z+=c}
    const t=new THREE.Data3DTexture(o,X,Y,Z);t.format=THREE.RGBAFormat;t.minFilter=t.magFilter=THREE.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;U.uV.value=t;U.uVt.value.set(X,Y,Z);P.forEach((p,i)=>useVox(i+1,VX[p.id]));useVox(0,VX.routed);delete A.vox}
  delete A.data;$('#assets').remove()}
// arrow, same shape as in the video
const arrow=(()=>{const s=new THREE.Shape([[0,0],[-.55,.75],[-.22,.75],[-.22,2],[.22,2],[.22,.75],[.55,.75]].map(p=>new THREE.Vector2(...p))),g=new THREE.ExtrudeGeometry(s,{depth:.12,bevelEnabled:false});g.translate(0,0,-.06);g.rotateX(Math.PI/2);const m=new THREE.Mesh(g,mat(S.arrowV,S.arrowF(COM)));m.visible=false;scene.add(m);return m})()
// the arrow points the way the part goes home, with its flat side to the viewer
function setArrow(s,p,t){const m=P[PI[s.part]].path.at(-1).move,z=new THREE.Vector3(...m).normalize(),a=cs.around*Math.PI/180,h=cs.up*Math.PI/180,k=.35+.25*Math.sin(t*6),y=Math.abs(z.z)>.99?new THREE.Vector3(-Math.sin(a),Math.cos(a),0):new THREE.Vector3(-Math.sin(a)*Math.cos(h),Math.cos(a)*Math.cos(h),-Math.sin(h));y.addScaledVector(z,-y.dot(z)).normalize();arrow.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3().crossVectors(y,z),y,z));arrow.scale.setScalar(s.arrow.size||1);arrow.position.set(s.arrow.at[0]+p[0]+z.x*k,s.arrow.at[1]+p[1]+z.y*k,s.arrow.at[2]+p[2]+z.z*k)}
const qs=new THREE.Scene(),qc=new THREE.Camera(),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm)
const pass=(f,u)=>new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:S.quadV,fragmentShader:f,uniforms:u,depthTest:false,depthWrite:false}),V=v=>({value:v})
const acc=pass(S.accF,{a:V(null),b:V(null),k:V(1),cap:V(1e9)}),fin=pass(S.finF,{t:V(null),prev:V(null),lut:V(null),uLens:V(0),uFocus:V(40),uPx:V(1),uMix:V(0),uDim:V(1),uTaps:V(phone?14:28),uFx:V(null),uFw:V(null),uFix:V(0),res:V(new THREE.Vector2())})
let rt,rs,ra,rb,hist,W=0,H=0,pr=1,full=1,low=false,calm=0 /* pr = sharpness while something moves, full = at rest */
const quad=(m,t)=>{qm.material=m;R.setRenderTarget(t);R.render(qs,qc)}
function size(){const w=forced?.w||innerWidth,h=forced?.h||innerHeight,p=forced?1:phone||low?pr:full;W=Math.round(w*p);H=Math.round(h*p);R.setPixelRatio(1);R.setSize(W,H,false);canvas.style.width=forced&&!forced.film?w+'px':'100%';canvas.style.height=forced&&!forced.film?h+'px':'100%';canvas.style.objectFit=forced?.film?'contain':''
  for(const t of[rt,rs,ra,rb,hist])t?.dispose();const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false};rt=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:4});rs=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:true,samples:0});ra=new THREE.WebGLRenderTarget(W,H,{...o,type:THREE.FloatType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});rb=ra.clone();hist=new THREE.WebGLRenderTarget(W,H,o);fin.uniforms.res.value.set(W,H);dirty()}
let forced=null
// ---------- camera: turn, zoom, move
const cs={target:[0,0,5],distance:50,around:-20,up:20,lens:50},ct={...cs,target:[...cs.target]};let shift=0,shiftT=0,side=0,sideT=0
const setCam=(c,now)=>{Object.assign(ct,c,{target:[...c.target]});if(now){Object.assign(cs,c,{target:[...c.target]})}dirty()}
const APER=.11
function placeCam(lx=0,ly=0,jx=0,jy=0){const a=cs.around*Math.PI/180,h=cs.up*Math.PI/180,f=new THREE.Vector3(-Math.sin(a)*Math.cos(h),Math.cos(a)*Math.cos(h),-Math.sin(h)),r=new THREE.Vector3(Math.cos(a),Math.sin(a),0),u=new THREE.Vector3().crossVectors(r,f),t=new THREE.Vector3(...cs.target),e=t.clone().addScaledVector(f,-cs.distance)
  const asp=W/H;let th=18/cs.lens,tv=th*9/16;if(asp<16/9){const need=1.12;tv=asp<need?th*(9/16)*need/asp:tv}else tv=th*9/16;const ty=tv,tx=tv*asp,ap=cs.lens/1000/APER/2;lx*=ap;ly*=ap;e.addScaledVector(r,lx).addScaledVector(u,ly)
  const n=1,fr=2000;cam.projectionMatrix.set(1/tx,0,-lx/tx/cs.distance+jx*2/W-side,0,0,1/ty,-ly/ty/cs.distance+jy*2/H-shift,0,0,0,-(fr+n)/(fr-n),-2*fr*n/(fr-n),0,0,-1,0);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert()
  cam.matrix.makeBasis(r,u,f.clone().negate()).setPosition(e);cam.matrixWorld.copy(cam.matrix);cam.matrixWorldInverse.copy(cam.matrix).invert();cam.position.copy(e);U.uEye.value.copy(e);U.uFwd.value.copy(f);cam.userData={r,u,f,tx,ty};fin.uniforms.uLens.value=ap;fin.uniforms.uFocus.value=cs.distance;fin.uniforms.uPx.value=H/2/ty/cs.distance}
cam.matrixWorldAutoUpdate=false
// ---------- which light pictures to blend
const K=P.map(p=>p.bakeAt.length);let setName='routed',cut=false,cutAt=0,glow=-1,glowV=0
const L0=1+K[0],start=P.map((_,i)=>L0+1+K.slice(0,i).reduce((a,b)=>a+b,0))
function lightNow(){const loose=setName==='loose';U.uBase.value=loose?0:L0
  P.forEach((p,i)=>{const s=st[i],b=p.bakeAt;let k=0;while(k<b.length-2&&s.d>b[k+1])k++;const t=clamp((s.d-b[k])/(b[k+1]-b[k])),o=loose&&i===0?1:start[i];U.uMv.value[i].set(o+k,o+k+1,t,s.on?s.w:0);U.uHome.value[i]=o;U.uRef.value[i]=loose&&i===0?0:i===0?L0:start[i-1]
    if(nodes[p.id]){nodes[p.id].visible=s.on;nodes[p.id].position.set(...pathAt(p,s.d))}})
  if(VX.routed){useVox(0,VX[loose&&VX.loose?'loose':'routed']);U.uVo.value[0].w=1;P.forEach((p,i)=>U.uVo.value[i+1].set(...pathAt(p,st[i].d),+st[i].on));U.uTr.value=+(!cut&&trace)}
  if(nodes.loose){nodes.loose.visible=loose;nodes.routed.visible=!loose}
  P.forEach((p,i)=>{const f=p.flex;if(!f)return;const d=st[i].d,x=clamp((f.from-d)/(f.from-f.full)),v=st[i].on?(d<=1e-4?st[i].ring||0:x*x*(3-2*x)*clamp(d/.12)):0;for(const m of nodes[f.part]?partMats[PI[f.part]]||[]:nodes.fixed.children.filter(o=>o.userData.object===f.part).map(o=>o.material))m.uniforms.uFlex.value=v})
  partMats.forEach((l,i)=>l.forEach(m=>m.uniforms.uGlow.value=i===glow?glowV:0));for(const k in nodes)for(const m of nodes[k].children)if(m.userData.sticker)m.visible=!(cut&&cutAt>+$('#cut').min+.5);for(const m of allMats)m.side=cut?THREE.DoubleSide:THREE.FrontSide;U.uCut.value=+cut;U.uCutAt.value=cutAt;U.uBoost.value=cut?.3:0}
// ---------- frame loop: draw only when needed, sharpen when nothing moves
let trace=true,need=true,still=0,mixT=0,last=performance.now(),slow=0,fast=0;const STILL=phone?32:64
const dirty=()=>{need=true;still=0}
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r}
// near parts first, so hidden spots behind them are skipped
R.setOpaqueSort((a,b)=>a.object.renderOrder-b.object.renderOrder||a.id-b.id)
const mid=new THREE.Vector3();function nearFirst(){for(const k in nodes)for(const m of nodes[k].children){const g=m.geometry;if(!g.boundingSphere)g.computeBoundingSphere();mid.copy(g.boundingSphere.center).add(nodes[k].position);m.renderOrder=mid.distanceTo(cam.position)-g.boundingSphere.radius*.5}}
// one of n pictures that together make a finished one: each looks through another spot of the lens
// edges are smoothed exactly like Blender does it: Blackman-Harris, 1.5 pixels wide
const SOFT=(()=>{const n=512,c=[0];for(let i=0;i<n;i++){const v=2*Math.PI*(i+.5)/n;c.push(c[i]+.35875-.48829*Math.cos(v)+.14128*Math.cos(2*v)-.01168*Math.cos(3*v))}return c.map(x=>x/c[n])})()
function soft(u){let a=0,b=SOFT.length-1;while(b-a>1){const m=(a+b)>>1;SOFT[m]<=u?a=m:b=m}return((a+(u-SOFT[a])/(SOFT[b]-SOFT[a]))/(SOFT.length-1)-.5)*3}
// exact mode: one lucky mirror ray into a lamp must not leave a white dot. Blender's correction brings the missing light back smoothly
const CAP=1;let cap=1e9
function sample(k,n){lightNow();if(k===0)nearFirst();const a=2.39996*k,r=Math.sqrt((k+.5)/n);placeCam(r*Math.cos(a),r*Math.sin(a),soft(halton(k+1,2)),soft(halton(k+1,3)));U.uJ.value.set((.5+k*.7548776662)%1,(.5+k*.5698402910)%1,cap<1e8?1:2);R.setRenderTarget(rs);R.clear();R.render(scene,cam);U.uJ.value.z=0;acc.uniforms.a.value=ra.texture;acc.uniforms.b.value=rs.texture;acc.uniforms.k.value=1/(k+1);acc.uniforms.cap.value=cap;quad(acc,rb);if(film.slow&&k%8===7)rest();[ra,rb]=[rb,ra]}
// slow graphics chips (laptops): wait until the chip has done its work. Too much waiting work makes Windows or Chrome stop the page
const one=new Float32Array(4),rest=()=>{const g=R.getContext();g.readPixels(0,0,1,1,g.RGBA,g.FLOAT,one)}
function draw(){lightNow();const moving=need;if(moving){if(weak)U.uTr.value=0;placeCam();R.setRenderTarget(rt);R.clear();R.render(scene,cam);fin.uniforms.t.value=rt.texture;fin.uniforms.uTaps.value=weak?14:28}
  else{sample(still,STILL);still++;fin.uniforms.t.value=ra.texture;fin.uniforms.uTaps.value=0;if(still<10&&!forced)return}
  fin.uniforms.uMix.value=mixT;fin.uniforms.prev.value=hist.texture;quad(fin,null)}
const keep=()=>{fin.uniforms.t.value=still>=10?ra.texture:rt.texture;const u=fin.uniforms;acc.uniforms.a.value=acc.uniforms.b.value=u.t.value;acc.uniforms.k.value=1;quad(acc,hist);mixT=1;dirty()}
let anims=[];const animate=(sec,f,done)=>{const a={t:0,sec,f,done};anims.push(a);return a}
function tick(now){requestAnimationFrame(tick);if(forced)return;const raw=now-last,dt=Math.min(.05,raw/1000);last=now;let act=false
  for(const a of[...anims]){a.t+=dt;a.f(Math.min(a.t,a.sec),dt);act=true;if(a.t>=a.sec){anims.splice(anims.indexOf(a),1);a.done?.()}}
  const k=1-Math.exp(-dt*9);let mv=0;for(const q of['distance','around','up','lens']){const e=ct[q]-cs[q];cs[q]+=e*k;mv+=Math.abs(e)}for(let i=0;i<3;i++){const e=ct.target[i]-cs.target[i];cs.target[i]+=e*k;mv+=Math.abs(e)}{const e=shiftT-shift;shift+=e*k;mv+=Math.abs(e)*20;const f=sideT-side;side+=f*k;mv+=Math.abs(f)*20}
  if(mv>.004)act=true;if(mixT>0){mixT=Math.max(0,mixT-dt/.35);act=true}if(hint(now))act=true;if(drag)act=true
  if(act){if(moved)adapt(raw);moved=true;calm=0;if(!phone&&!low&&pr<full&&mixT<=0){low=true;size()} /* before drawing: a new size wipes the screen */;need=true;still=0;draw();need=false}else if(moved=false,low&&(calm+=raw)>250){low=false;size();draw();need=false}else if(need){draw();need=false}else if(still<STILL)draw()}
function adapt(ms){if(document.hidden||ms>1000||mixT>0)return; /* not during a fade: a new size also wipes the old picture */ if(ms>26)slow++;else if(ms<18.5)fast++;const min=phone?.75:.6,top=Math.min(devicePixelRatio,phone?1.75:2);if(slow>=12&&slow>fast*.66){capUp=false;if(!weak)weak=true;else if(pr>min){pr=Math.max(min,pr*(ms>60?.7:.85));low=true;size()}slow=fast=0}else if(slow+fast>=45){if(slow<2&&pr<top&&capUp){pr=Math.min(top,pr*1.1);size()}slow=fast=0}}
// weak computer: simpler shadows and reflections, but only while something moves. The finished picture stays the same
let weak=phone
let capUp=true,moved=false
// glow and arrow: move for a few seconds, then rest so the picture can sharpen
let hintAt=0;const poke=()=>{hintAt=performance.now()}
function hint(now){const s=mode==='build'&&step<G.steps.length?G.steps[step]:null,i=s?PI[s.part]:-1,show=s&&!done&&st[i].d>1e-4&&!playing;glow=show?i:-1;arrow.visible=!!(show&&!(drag&&drag.i===i));if(!show){return false}
  const t=(now-hintAt)/1000,m=t<6;const a=m?t:6,p=pathAt(P[i],st[i].d);glowV=.55+.35*Math.cos(a*3.1416*2/2);setArrow(G.steps[step],p,a);return m||(hint.l!==m&&(hint.l=m,true))||(hint.l=m,false)}
// ---------- hands
let drag=null;const ptr=new Map(),ray=new THREE.Raycaster()
const toRay=(x,y)=>{const r=canvas.getBoundingClientRect();ray.ray.origin.copy(cam.position);const n=new THREE.Vector3((x-r.left)/r.width*2-1,1-(y-r.top)/r.height*2,.5).applyMatrix4(cam.projectionMatrixInverse).applyMatrix4(cam.matrixWorld);ray.ray.direction.copy(n.sub(cam.position).normalize());return ray}
function pick(x,y,rad=0){placeCam();let best=null;for(const[a,b]of rad?[[0,0],[1,0],[-1,0],[0,1],[0,-1],[.7,.7],[-.7,.7],[.7,-.7],[-.7,-.7]]:[[0,0]]){toRay(x+a*rad,y+b*rad);ray.near=0;ray.far=1e4;const vis=Object.values(nodes).filter(o=>o.visible);vis.forEach(o=>o.updateMatrixWorld());const h=ray.intersectObjects(vis,true).find(q=>!(cut&&q.point.y<cutAt));if(h){const i=PI[h.object.userData.group]??-1;if(i>=0&&(mode==='try'||!playing)){best={i,point:h.point};break}if(!a&&!b&&rad===0)break}}return best}
const screenOf=v=>{const q=v.clone().project(cam),r=canvas.getBoundingClientRect();return[(q.x+1)/2*r.width,(1-q.y)/2*r.height]}
function dragTo(x,y){const g=drag,i=g.i,s=st[i],p=P[i];placeCam()
  // how far along the path is the finger?
  const a0=pathAt(p,g.v),a1=pathAt(p,g.v+.5),o=new THREE.Vector3(...a0).add(g.grip),q=new THREE.Vector3(...a1).add(g.grip),A0=screenOf(o),A1=screenOf(q),dx=(A1[0]-A0[0])*2,dy=(A1[1]-A0[1])*2,l=Math.max(dx*dx+dy*dy,60);const r=canvas.getBoundingClientRect(),want=g.v+clamp(((x-r.left-A0[0])*dx+(y-r.top-A0[1])*dy)/l,-3,3);g.v=clamp(want,-2,p.max+1)
  if(s.d<1e-4&&!s.snap){if(g.v<1.0)return dirty();s.d=.0;note('release',{part:p.id})}
  if(s.snap)return
  const to=clamp(g.v,s.d>1e-4?p.snapAt*.96:0,p.max),by=slide(i,to)   // never jump past the snap, however fast the hand is
  ;if(by){if(!g.by){play('bump');note('blocked',{part:p.id,by,d:s.d});say(by==='box'?'It stops here.':`The ${P[PI[by]].name.replace(/^(Top|Socket)/,m=>m.toLowerCase())} is in the way.`)}g.by=by}else g.by=null
  if(!by&&s.d<=p.snapAt&&g.v<=p.snapAt)snap(i);dirty()}
const freeHome=i=>{for(let n=Math.floor(st[i].d/SP);n>=0;n--)if(blockedAt(i,n*SP))return false;return true}
function snap(i){const s=st[i],p=P[i],d0=s.d,T=.03+.09*d0/p.snapAt;if(d0<1e-4||s.snap||!freeHome(i))return;s.snap=true;animate(T,t=>{const d=d0*(1-(t/T)**1.6);if(t<T)s.d=Math.max(d,1e-3)},()=>{s.d=0;s.snap=false;land(i)})}
function land(i){st[i].d=0;play(P[i].sound);navigator.vibrate?.(P[i].sound==='big'?[12,30,12]:14);note('click',{part:P[i].id,d:st[i].d});animate(.18,t=>{st[i].ring=Math.exp(-26*t)*Math.cos(60*t)*.5*(t<.18?1:0)},()=>{st[i].ring=0;dirty()});if(mode==='build'&&G.steps[step]?.part===P[i].id)finish();ui()}
canvas.addEventListener('pointerdown',e=>{wake();canvas.setPointerCapture(e.pointerId);ptr.set(e.pointerId,{x:e.clientX,y:e.clientY});poke();if(ptr.size===2){endDrag();pinch=null;return}if(ptr.size>1)return
  if(e.button===0&&!e.shiftKey){const h=pick(e.clientX,e.clientY,0)||(e.pointerType==='touch'?pick(e.clientX,e.clientY,16):null);if(h){const s=st[h.i];if(mode==='build'&&G.steps[step]?.part!==P[h.i].id&&h.i!==PI[G.steps[Math.min(step,G.steps.length-1)].part])return ptr.get(e.pointerId).orbit=true;const o=pathAt(P[h.i],s.d);drag={i:h.i,v:s.d,grip:h.point.clone().sub(new THREE.Vector3(...o))};canvas.style.cursor='grabbing';note('grab',{part:P[h.i].id});return}}})
let pinch=null
canvas.addEventListener('pointermove',e=>{const p=ptr.get(e.pointerId);if(!p){if(e.pointerType==='mouse'&&!drag)canvas.style.cursor=pick(e.clientX,e.clientY)?'grab':'default';return}const dx=e.clientX-p.x,dy=e.clientY-p.y;p.x=e.clientX;p.y=e.clientY
  if(ptr.size===2){const[a,b]=[...ptr.values()],c={x:(a.x+b.x)/2,y:(a.y+b.y)/2,l:Math.hypot(a.x-b.x,a.y-b.y)};if(pinch){zoom(pinch.l/c.l);pan(c.x-pinch.x,c.y-pinch.y)}pinch=c;return}
  if(drag)return dragTo(e.clientX,e.clientY);if(e.buttons&6||e.shiftKey)return pan(dx,dy);ct.around-=dx*.32;ct.up=clamp(ct.up+dy*.28,4,88);dirty()})
const endDrag=()=>{if(drag){const s=st[drag.i];if(s.d>0&&!s.snap&&s.d<=P[drag.i].snapAt&&!s.snap)snap(drag.i);drag=null;canvas.style.cursor='default';poke();dirty()}}
for(const k of['pointerup','pointercancel'])canvas.addEventListener(k,e=>{ptr.delete(e.pointerId);pinch=null;endDrag()})
canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(clamp(e.deltaY,-120,120)*.0014))},{passive:false});canvas.addEventListener('contextmenu',e=>e.preventDefault())
const zoom=k=>{ct.distance=clamp(ct.distance*k,14,95);dirty()},pan=(dx,dy)=>{const{r,u,ty}=cam.userData,k=2*ty*cs.distance/canvas.clientHeight;const v=r.clone().multiplyScalar(-dx*k).addScaledVector(u,dy*k),b=[[-14,14],[-12,12],[0,20]];ct.target=ct.target.map((x,i)=>clamp(x+v.getComponent(i),...b[i]));dirty()}
// ---------- the two modes
let mode='try',step=0,done=false,playing=null,sayT
const say=t=>{const e=$('#say');e.textContent=t;e.classList.add('on');clearTimeout(sayT);sayT=setTimeout(()=>e.classList.remove('on'),1900)}
const order=(to)=>{ // move parts one by one without hitting anything: open from the outside, close from the inside
  const up=P.map((_,i)=>i).filter(i=>to[i]>st[i].d+1e-6).reverse(),dn=P.map((_,i)=>i).filter(i=>to[i]<st[i].d-1e-6);return[...up,...dn]}
function moveAll(to,sec=.75){stopPlay();anims=[];st.forEach(s=>{s.snap=false;s.ring=0});const o=order(to);const go=()=>{const i=o.shift();if(i===undefined)return ui();const a=st[i].d;animate(sec,t=>{slide(i,lerp(a,to[i],ease(t/sec)))},()=>{if(!slide(i,to[i])&&to[i]===0)land(i);go()})};go();ui()}
const stopPlay=()=>{if(playing){anims=anims.filter(a=>a!==playing);playing=null}}
function setMode(m){if(mode===m&&booted)return;keepIf();mode=m;stopPlay();anims=[];cut=false;st.forEach(s=>{s.on=true;s.w=1;s.snap=false;s.ring=0});if(m==='try'){setName=G.try.show;P.forEach((p,i)=>st[i].d=p.explode);setCam(G.try.camera,!booted)}else goStep(0,true);ui()}
const keepIf=()=>{if(booted&&!forced)keep()}
function goStep(n,quiet){if(!quiet)keepIf();stopPlay();anims=[];step=clamp(n,0,G.steps.length);done=step===G.steps.length;const cur=done?G.steps.length-1:step,s=G.steps[cur];setName=s.show;G.steps.forEach((q,k)=>{const i=PI[q.part],z=st[i];z.snap=false;z.ring=0;z.on=k<=cur;z.w=1;z.d=k<cur||done?0:P[i].start});setCam(done?{...G.try.camera,target:[-.6,.5,5],distance:48}:s.camera);poke();note('step',{step});ui()}
function finish(){done=true;stopPlay();ui()}
function showMe(){wake();const s=G.steps[step],i=PI[s.part],p=P[i],T=s.seconds;if(done||st[i].d<P[i].start*.5){keepIf();st[i].d=p.start;done=false}anims=[];st[i].snap=false;const d0=st[i].d,h=.86; // slow approach, resistance, then a fast click - same feel as the video
  const pr=t=>{const x=t/T;return x<=.72?h*E(x,0,.62)+.03*E(x,.55,.72):lerp(h+.03,1,E(x,.72,.72+.10/T))},end=T*.72+.1;playing=animate(end,t=>{const by=slide(i,t>=end?0:Math.max(d0*(1-pr(t)),1e-3));if(by)note('blocked',{part:p.id,by,d:st[i].d})},()=>{playing=null;land(i)});note('play',{part:p.id});ui()}
function ui(){document.body.dataset.mode=mode;$('#mTry').setAttribute('aria-pressed',mode==='try');$('#mBuild').setAttribute('aria-pressed',mode==='build');$('#cutrow').hidden=!(cut&&mode==='try');$('#bCut').setAttribute('aria-pressed',cut);const portrait=innerWidth<innerHeight;shiftT=portrait?(mode==='build'?.34:.08):0;sideT=mode==='build'&&!portrait?.24:0
  if(mode==='build'){const end=step===G.steps.length,s=G.steps[Math.min(step,G.steps.length-1)];$('#num').textContent=end?'Done':`Step ${step+1} of ${G.steps.length}`;$('#title').textContent=end?'The box is ready':s.title;$('#text').textContent=end?'Go to "Try it" to take it apart, or start again.':s.text;$('#signs').hidden=end;$('#good').textContent=s.good;$('#bad').textContent=s.bad;$('#card').classList.toggle('ok',done&&!end)
    $('#play').hidden=end;$('#play').textContent=playing?'Playing…':done?'Show again':'Show me';$('#play').disabled=!!playing;$('#next').textContent=end?'Start again':step===G.steps.length-1?'Finish':'Next step';$('#next').classList.toggle('main',done);$('#play').classList.toggle('main',!done);$('#back').disabled=step===0}dirty()}
// a phone browser can now and then swallow the click after a clean tap: if none came, press the button ourselves
let tapB=null,tapAt=0;addEventListener('pointerdown',e=>{tapB=e.pointerType==='touch'?e.target.closest?.('button'):null;tapAt=performance.now()},true);addEventListener('click',()=>{tapB=null},true)
addEventListener('pointerup',e=>{const b=tapB;if(!b||performance.now()-tapAt>600||document.elementFromPoint(e.clientX,e.clientY)?.closest('button')!==b)return;setTimeout(()=>{if(tapB===b){tapB=null;b.click()}},80)},true);addEventListener('pointercancel',()=>{tapB=null},true)
$('#mTry').onclick=()=>setMode('try');$('#mBuild').onclick=()=>setMode('build');$('#back').onclick=()=>goStep(step-1);$('#next').onclick=()=>goStep(step===G.steps.length?0:step+1);$('#play').onclick=showMe
$('#bReset').onclick=()=>{wake();cut=false;setCam(G.try.camera);moveAll(P.map(p=>p.explode))};$('#bExplode').onclick=()=>{wake();moveAll(P.map(p=>p.explode))};$('#bClose').onclick=()=>{wake();moveAll(P.map(()=>0),.9)}
$('#bCut').onclick=()=>{keep();cut=!cut;if(cut){const open=st.some(s=>s.d>1e-4);setCam({target:[-.2,0,open?ct.target[2]:4.2],distance:open?ct.distance:42,around:-14,up:14,lens:50})}ui()};$('#cut').oninput=e=>{cutAt=+e.target.value;dirty()};$('#snd').onclick=e=>{const b=e.currentTarget,v=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',v);b.title=v?'Sound is on':'Sound is off';setSound(v)}
addEventListener('resize',()=>{if(!forced){size();ui()}});addEventListener('keydown',e=>{if(mode!=='build'||e.target.tagName==='INPUT')return;if(e.key==='ArrowRight')goStep(step===G.steps.length?0:step+1);if(e.key==='ArrowLeft')goStep(step-1)})
let booted=false
// ---------- make video
const film={G,P,PI,st,cs,arrow,pathAt,canvas,set:n=>setName=n,name:()=>setName,glow:(i,v)=>{glow=i;glowV=v},sample,
  placeArrow(s,p,t){arrow.visible=true;setArrow(s,p,t)},
  // ---- Blender key pictures (see tests/exact.mjs)
  rt4:null,FM:null,slow:false,
  fixOpen(){cap=window.CAPTEST||CAP;const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter};film.fr=new THREE.WebGLRenderTarget(W,H,{...o,samples:4,count:2});film.fa=new THREE.WebGLRenderTarget(W,H,{...o,depthBuffer:false});film.fb=film.fa.clone();film.wa=film.fa.clone();film.wb=film.fa.clone();film.li=film.fa.clone();film.dif=pass(S.difF,{cyc:V(null),live:V(null),z:V(null)});film.sh={ZA:V(null),C0:V(null),C1:V(null),T0:V(null),T1:V(null),M0:V(null),M1:V(null),E0:V(null),E1:V(null),F0:V(null),F1:V(null),w:V(0),uZf:V(40),Mc:V(new THREE.Matrix4()),uRes:V(new THREE.Vector2())};film.FM=new Map()},
  // the scene stands as in the key picture: keep (Blender - mine) and where everything was
  fixKey(bmp,n){const small=bmp.width<W,tex=()=>{const x=new THREE.Texture(bmp);x.flipY=false;x.generateMipmaps=false;x.minFilter=x.magFilter=THREE.LinearFilter;x.colorSpace=THREE.NoColorSpace;x.needsUpdate=true;return x};if(small)film.lowKey(bmp.width,bmp.height,n);
    for(let k=0;k<n;k++)sample(k,n);fin.uniforms.uFix.value=0;fin.uniforms.t.value=ra.texture;fin.uniforms.uTaps.value=0;fin.uniforms.uMix.value=0;quad(fin,film.li);placeCam();const x=small?film.bigKey(tex()):tex();const c=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false});film.dif.uniforms.cyc.value=x;film.dif.uniforms.live.value=film.li.texture;film.dif.uniforms.z.value=ra.texture;quad(film.dif,c);if(!small)R.initTexture(x);bmp.close();
    return{c,x,M:cam.projectionMatrix.clone().multiply(cam.matrixWorldInverse),E:cam.position.clone(),F:cam.userData.f.clone(),off:P.map((p,i)=>new THREE.Vector3(...pathAt(p,st[i].d))),bend:new Map(allMats.filter(m=>m.uniforms.uFlex).map(m=>[m,m.uniforms.uFlex.value])),free(){c.dispose();(x.renderTarget||x).dispose()}}},
  // small key pictures: my own picture in the same small size, made in the same way as Blender's
  lowKey(w,h,n){if(!film.lo){const o={type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false},f={...o,type:THREE.FloatType,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter},T=(o)=>new THREE.WebGLRenderTarget(w,h,o);film.lo=[T(o),T({...o,depthBuffer:true}),T(f),T(f)];film.up=pass(S.upF,{cyc:V(null),lo:V(null),loz:V(null),hi:V(null),hiz:V(null),lr:V(new THREE.Vector2(w,h)),uZf:V(40),uK:V(window.UPK||150)})}
    const was=[W,H,rs,ra,rb];[W,H,rs,ra,rb]=[w,h,...film.lo.slice(1)];for(let k=0;k<n;k++)sample(k,n);fin.uniforms.uFix.value=0;fin.uniforms.t.value=ra.texture;fin.uniforms.uTaps.value=0;fin.uniforms.uMix.value=0;quad(fin,film.lo[0]);film.loz=ra.texture;[W,H,rs,ra,rb]=was},
  bigKey(t){const u=film.up.uniforms,x=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:false});u.cyc.value=t;u.lo.value=film.lo[0].texture;u.loz.value=film.loz;u.hi.value=film.li.texture;u.hiz.value=ra.texture;u.uZf.value=cs.distance;quad(film.up,x);t.dispose();x.texture.renderTarget=x;return x.texture},
  // the scene stands as it is now: draw the correction for it. part = how much of the finished picture this shot is
  fixDraw(a,b,w,k0,m,part){lightNow();const s=film.sh;s.ZA.value=ra.texture;s.C0.value=a.c.texture;s.C1.value=b.c.texture;s.T0.value=a.x;s.T1.value=b.x;s.M0.value=a.M;s.M1.value=b.M;s.E0.value=a.E;s.E1.value=b.E;s.F0.value=a.F;s.F1.value=b.F;s.w.value=w;s.uZf.value=cs.distance;placeCam();s.Mc.value.copy(cam.projectionMatrix).multiply(cam.matrixWorldInverse);s.uRes.value.set(W,H);const sw=[],hid=[],mv=P.findIndex((p,i)=>a.off[i].distanceTo(b.off[i])>1e-4);
    scene.traverse(o=>{if(!o.isMesh||!o.visible)return;const vs=o.material.vertexShader,sky=vs===S.skyV;if(vs!==S.partV&&vs!==S.flatV&&!sky){hid.push(o);return}let f=film.FM.get(o);if(!f){f=mat(sky?S.skyFixV:vs,sky?S.fixSkyF:S.fixF,{...o.material.uniforms,...s,uFwdF:V(new THREE.Vector3()),D0:V(new THREE.Vector3()),D1:V(new THREE.Vector3()),G0:V(new THREE.Vector3()),G1:V(new THREE.Vector3()),X0:V(0),X1:V(0)});film.FM.set(o,f)}const fx=o.material.uniforms.uFlex?.value||0;f.uniforms.X0.value=(a.bend.get(o.material)||0)-fx;f.uniforms.X1.value=(b.bend.get(o.material)||0)-fx;const i=PI[o.userData.group];f.uniforms.D0.value.set(0,0,0);f.uniforms.D1.value.set(0,0,0);if(i!==undefined){const p=nodes[o.userData.group].position;f.uniforms.D0.value.copy(a.off[i]).sub(p);f.uniforms.D1.value.copy(b.off[i]).sub(p)}if(sky){f.side=o.material.side;f.depthWrite=o.material.depthWrite;f.depthFunc=o.material.depthFunc;f.uniforms.uFwdF.value.copy(cam.userData.f);f.uniforms.D0.value.copy(a.E).sub(cam.position);f.uniforms.D1.value.copy(b.E).sub(cam.position)}f.uniforms.G0.value.copy(f.uniforms.D0.value);f.uniforms.G1.value.copy(f.uniforms.D1.value);if(mv>=0&&i===mv){f.uniforms.G0.value.set(0,0,0);f.uniforms.G1.value.set(0,0,0)}sw.push([o,o.material]);o.material=f});for(const o of hid)o.visible=false
    for(let k=0;k<m;k++){const g=2.39996*k,r=Math.sqrt((k+.5)/m);placeCam(r*Math.cos(g),r*Math.sin(g),soft(halton(k+1,2)),soft(halton(k+1,3)));R.setRenderTarget(film.fr);const ca=R.getClearAlpha();R.setClearAlpha(0);R.clear();R.render(scene,cam);R.setClearAlpha(ca);acc.uniforms.a.value=film.fa.texture;acc.uniforms.b.value=film.fr.textures[0];const seen=k0+part*(k+1)/m;acc.uniforms.k.value=part/m/seen;acc.uniforms.cap.value=1e9;quad(acc,film.fb);[film.fa,film.fb]=[film.fb,film.fa];acc.uniforms.a.value=film.wa.texture;acc.uniforms.b.value=film.fr.textures[1];quad(acc,film.wb);if(film.slow&&k%4===3)rest();[film.wa,film.wb]=[film.wb,film.wa]}
    for(const[o,q]of sw)o.material=q;for(const o of hid)o.visible=true;fin.uniforms.uFx.value=film.fa.texture;fin.uniforms.uFw.value=film.wa.texture;fin.uniforms.uFix.value=1;return k0+part},
  fixClose(){cap=1e9;fin.uniforms.uFix.value=0;fin.uniforms.uFx.value=fin.uniforms.uFw.value=null;for(const t of[film.fr,film.fa,film.fb,film.wa,film.wb,film.li])t?.dispose();film.FM?.forEach(m=>m.dispose());film.FM=null;for(const t of film.lo||[])t.dispose();film.lo=null},
  finish(){fin.uniforms.t.value=ra.texture;fin.uniforms.uTaps.value=0;fin.uniforms.uMix.value=0;quad(fin,null)},
  begin(w,h){stopPlay();anims=[];cut=false;forced={w,h,film:true};size();shift=0;side=.24;need=false},
  end(){forced=null;side=sideT;const m=mode,k=Math.min(step,G.steps.length-1);size();mode='';setMode(m==='build'?'build':'try');if(m==='build')goStep(k,true)}}
let stopFilm=null
const mmss=s=>s<90?`${Math.max(1,Math.round(s))} seconds`:`${Math.round(s/60)} minutes`
async function film1(o,name){const sig=stopFilm={};document.body.classList.add('filming');$('#film').hidden=false;$('#filmgo').hidden=true;$('#filmrun').hidden=false;$('#filmmsg').textContent='Making the video'
  try{const r=await makeVideo(film,{...o,signal:sig,onProgress:(p,s)=>{$('#filmbar').style.width=p*100+'%';$('#filmmsg').textContent=s>2?`About ${mmss(s/p-s)} left`:'Making the video'}});if(!r){$('#film').hidden=true;return null}const a=document.createElement('a');a.href=URL.createObjectURL(r.blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),6e4);$('#filmmsg').textContent=`Saved. ${mmss(r.length)} of video, made in ${mmss(r.seconds)}.`;return r}
  catch(e){console.error(e);$('#filmmsg').textContent=e.message==='no video'?'This browser cannot save video. Use Chrome or Edge on a computer.':'The video stopped. Close other heavy programs and try again.';return null}
  finally{document.body.classList.remove('filming');stopFilm=null;$('#filmgo').hidden=false;$('#filmrun').hidden=true}}
$('#mFilm').onclick=()=>{wake();$('#film').hidden=!$('#film').hidden;$('#filmmsg').textContent='MP4 with the steps, text and click sounds.'}
const fname=()=>G.title.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'.mp4';$('#filmFast').onclick=()=>film1({w:1920,h:1080,n:16},fname());$('#filmBest').onclick=()=>film1({w:1920,h:1080,n:48},fname());$('#filmStop').onclick=()=>{if(stopFilm)stopFilm.stop=true};$('#filmX').onclick=()=>{if(!stopFilm)$('#film').hidden=true}
// for tests and for the side-by-side with Blender
window.guide={trace:v=>{trace=v;dirty()},makeVideo:o=>makeVideo(film,o),timeline:s=>timeline(G,s),film,frames:s=>frames(film,timeline(G,s)),moment:(t,s)=>moment(film,timeline(G,s),t),keys:(s,e,m)=>keyViews(film,timeline(G,s),e,m),exact:(o,t)=>exactPicture(film,o,t),picture:(t,o={},s)=>{const T=timeline(G,s);film.begin(o.w||1920,o.h||1080);picture(film,T,t,{n:96,...o});return canvas.toDataURL('image/png')},tune:k=>{TS.value=k},log,st,P,cs,G,setMode,goStep,showMe,slide,snap,moveAll,screenOf,get mode(){return mode},get step(){return step},get done(){return done},get pr(){return phone||low?pr:full},get still(){return still},STILL,info:R.info,
  shot({parts,camera,set,side:sd=0,w=1920,h=1080,n=96}){forced={w,h};anims=[];size();setName=set||'routed';P.forEach((p,i)=>{st[i].on=parts[p.id]!==undefined;st[i].w=1;st[i].d=parts[p.id]??0});glow=-1;arrow.visible=false;cut=false;Object.assign(cs,camera);shift=0;side=sd;need=false;still=0;for(let k=0;k<n;k++)sample(k,n);film.finish();return canvas.toDataURL('image/png')},
  free(){forced=null;size();mode='';setMode('try')},
  bench(n=60){const g=R.getContext(),px=new Uint8Array(4);placeCam();const t=performance.now();for(let i=0;i<n;i++){cs.around+=.5;need=true;draw();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,px)}dirty();return(performance.now()-t)/n},
  partPoint(id){const i=PI[id],b=new THREE.Box3();nodes[id].updateMatrixWorld(true);b.setFromObject(nodes[id]);placeCam();return screenOf(b.getCenter(new THREE.Vector3()))},pick:(x,y)=>{const h=pick(x,y);return h&&P[h.i].id}}
pr=full=Math.min(devicePixelRatio,phone?1.5:2);size();load().then(()=>{setMode('try');booted=true;return R.compileAsync(scene,cam)}).then(()=>{requestAnimationFrame(t=>{last=t;tick(t);$('#load').classList.add('off');window.guideReady=true})}).catch(e=>{console.error(e);$('#load').innerHTML='<p>This browser cannot open the guide. Try a newer Chrome.</p>'})
