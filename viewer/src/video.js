// Make video: every video picture is a mix of many live pictures (lens blur + motion blur + smooth edges), saved as MP4 in the browser.
import {Quality,Output,Mp4OutputFormat,BufferTarget,CanvasSource,AudioBufferSource,canEncodeAudio,canEncodeVideo} from 'mediabunny'
import {clicksAt} from './sound.js'
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=x=>{x=clamp(x);return x*x*x*(x*(6*x-15)+10)},lerp=(a,b,t)=>a+(b-a)*t
const FADE=.6,IN=1.5,AFTER=2.4,END=6
// where the part is while it goes in: slow approach, a little resistance, then a fast click (same feel as the Blender video)
export const approach=(t,T)=>{const h=.86,E=(a,b)=>ease((t-a*T)/((b-a)*T));return t>=T*.72+.1?1:t/T<=.72?h*E(0,.62)+.03*E(.55,.72):lerp(h+.03,1,ease((t-.72*T)/.1))}
export function timeline(G,seconds){ // seconds: wanted length. Extra time goes to looking before and after each move
  const n=G.steps.length,base=G.steps.reduce((a,s)=>a+IN+s.seconds*.72+.1+AFTER,0)+END,extra=Math.max(0,(seconds||base)-base)/(n+1),L=[];let t=0
  G.steps.forEach((s,k)=>{const go=IN+extra*.3,click=go+s.seconds*.72+.1,len=click+AFTER+extra*.7;L.push({k,s,start:G.parts.find(p=>p.id===s.part).start,t0:t,go,click,len});t+=len});L.push({k:n,end:true,t0:t,len:END+extra});return{shots:L,length:t+END+extra,clicks:L.filter(x=>!x.end).map(x=>({t:x.t0+x.click,sound:G.parts.find(p=>p.id===x.s.part).sound}))}}
const shotAt=(T,t)=>{let i=T.shots.length-1;while(i>0&&t<T.shots[i].t0)i--;return i}
// put the scene in the state of shot i at local time u
function pose(E,x,u){const{G,P,PI,st,cs,arrow}=E,cur=Math.min(x.k,G.steps.length-1),s=G.steps[cur],k=clamp(u/x.len,-.1,1.1);E.set(s.show);P.forEach((_,i)=>{const z=st[i];z.on=false;z.w=1;z.ring=0;z.d=0});G.steps.forEach((q,j)=>{if(j<=cur)st[PI[q.part]].on=true})
  const c=x.end?{...G.try.camera,target:[-.6,.5,5],distance:52}:s.camera;Object.assign(cs,c,{target:[...c.target]});cs.around+=x.end?lerp(-26,26,k):lerp(-3.5,3.5,k)*(cur%2?-1:1);cs.distance*=x.end?1:lerp(1.03,.97,k);arrow.visible=false;E.glow(-1,0);if(x.end)return
  const i=PI[s.part],p=P[i],z=st[i],a=u-x.go;z.d=a<=0?p.start:p.start*(1-approach(a,s.seconds));const c2=u-x.click;if(c2>=0){z.d=0;z.ring=c2<.18?Math.exp(-26*c2)*Math.cos(60*c2)*.5:0}
  const v=clamp(u/.4)*(1-clamp((u-x.click)/.4));E.glow(i,v*(.3+.2*Math.sin(u*4)));if(u<x.go+.25)E.placeArrow(s,pathOf(E,i),u)}
const pathOf=(E,i)=>E.pathAt(E.P[i],E.st[i].d)
// ---------- the text card, drawn once per state
const FONT='"Segoe UI",Roboto,system-ui,sans-serif'
function card(G,x,ok,W,H){const c=new OffscreenCanvas(W,H),g=c.getContext('2d'),k=H/1080,w=700*k,pad=34*k;g.scale(1,1);const wrap=(t,m)=>{const o=[];let l='';for(const q of t.split(' ')){if(g.measureText(l+' '+q).width>m&&l){o.push(l);l=q}else l=l?l+' '+q:q}o.push(l);return o}
  const s=x.end?{title:G.title,text:'All parts are in place.'}:x.s,rows=[];g.font=`600 ${50*k}px ${FONT}`;const T=wrap(s.title,w-2*pad);g.font=`400 ${31*k}px ${FONT}`;const B=wrap(s.text,w-2*pad);const h=pad*2+(x.end?0:44*k)+T.length*58*k+14*k+B.length*42*k+(x.end?0:20*k+2*56*k),X=48*k,Y=H-48*k-h
  g.fillStyle='rgba(24,25,27,.80)';g.strokeStyle=ok?'#37a866':'rgba(255,255,255,.14)';g.lineWidth=(ok?3:1.5)*k;g.beginPath();g.roundRect(X,Y,w,h,30*k);g.fill();g.stroke();let y=Y+pad;g.textBaseline='top';if(!x.end){g.fillStyle='#ff7a2e';g.font=`600 ${30*k}px ${FONT}`;g.fillText(`Step ${x.k+1} of ${G.steps.length}`,X+pad,y);y+=44*k}
  g.fillStyle='#f6f4f1';g.font=`600 ${50*k}px ${FONT}`;for(const l of T){g.fillText(l,X+pad,y);y+=58*k}y+=14*k;g.fillStyle='#c9c5bf';g.font=`400 ${31*k}px ${FONT}`;for(const l of B){g.fillText(l,X+pad,y);y+=42*k}
  if(!x.end){y+=20*k;for(const[good,t]of[[1,s.good],[0,s.bad]]){const cx=X+pad+20*k,cy=y+21*k,r=20*k;g.fillStyle=good?'#37a866':'#d9463f';g.beginPath();g.arc(cx,cy,r,0,7);g.fill();g.strokeStyle='#fff';g.lineWidth=4.4*k;g.lineCap=g.lineJoin='round';g.beginPath();if(good){g.moveTo(cx-8.5*k,cy+.8*k);g.lineTo(cx-2.3*k,cy+7*k);g.lineTo(cx+9.2*k,cy-6*k)}else{g.moveTo(cx-7*k,cy-7*k);g.lineTo(cx+7*k,cy+7*k);g.moveTo(cx+7*k,cy-7*k);g.lineTo(cx-7*k,cy+7*k)}g.stroke();g.fillStyle='#f6f4f1';g.font=`400 ${30*k}px ${FONT}`;g.fillText(t,X+pad+56*k,y+4*k);y+=56*k}}return c}
const hal=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r}
// the same moment as a list of places, so Blender can render it too
export function moment(E,T,t){const i=shotAt(T,t),x=T.shots[i];pose(E,x,t-x.t0);E.arrow.visible=false;return{t,set:E.name(),parts:Object.fromEntries(E.P.flatMap((p,j)=>E.st[j].on?[[p.id,E.st[j].d]]:[])),camera:{target:[...E.cs.target],distance:E.cs.distance,around:E.cs.around,up:E.cs.up,lens:E.cs.lens},side:.24}}
// draw one finished video picture at time t. n = live pictures mixed into it
export function picture(E,T,t,{fps=30,n=48,shutter=.5,finish=true}){const i0=shotAt(T,t);for(let k=0;k<n;k++){const q=clamp(t+(hal(k+1,5)-.5)*shutter/fps,0,T.length);let i=shotAt(T,q),x=T.shots[i],u=q-x.t0;if(i>0&&u<FADE&&hal(k+1,7)>ease(u/FADE)){i--;x=T.shots[i];u=q-x.t0}pose(E,x,u);E.sample(k,n)}if(finish)E.finish();return i0}
// ---------- exact mode: Blender draws a few key moments, the engine carries their look to every picture in between
const TURN=3 // mirror shine moves with the camera: a new key picture at least every 3 degrees of turning
// while a part moves, keys are spread by distance, not by time: one each `move` % of the camera distance (about .15 cm, much less near home), and at least every .4 s
function moveKeys(x,move){const S=x.s,p=x.start,N=600,a=x.go,b=x.click,gap=S.camera.distance*move/100,c=[0];let d=p;for(let i=1;i<=N;i++){const e=p*(1-approach((b-a)*i/N,S.seconds));c.push(c[i-1]+Math.max(Math.abs(e-d)/(gap*(.1+.9*Math.min(1,(e+d)/2))),(b-a)/N/.4));d=e}const n=Math.max(1,Math.ceil(c[N]-.01)),u=[];let i=0;for(let k=0;k<n;k++){const w=c[N]*k/n;while(c[i+1]<=w)i++;u.push(a+(b-a)*(i+(w-c[i])/(c[i+1]-c[i]))/N)}return u}
export function keyTimes(T,every=1,move=.3){const L=[];T.shots.forEach((x,i)=>{const end=x.len+(i<T.shots.length-1?FADE:0),cut=x.end?[0,end]:[0,x.go,x.click,end],u=[],mid=new Set;for(let j=0;j+1<cut.length;j++){const a=cut[j],b=cut[j+1];if(!x.end&&j===1){u.push(...moveKeys(x,move).map((q,k)=>{if(k)mid.add(q);return q}));continue}const n=Math.max(1,Math.ceil((b-a)/(x.end?Math.min(every,TURN*x.len/52):every)-.01));for(let k=0;k<n;k++)u.push(a+(b-a)*k/n)}u.push(end);for(const q of u)L.push({name:`k${i}_${q.toFixed(3)}`,i,u:q,mid:mid.has(q)})});return L}
const still=E=>{E.arrow.visible=false;E.glow(-1,0);for(const z of E.st)z.ring=0}
export function keyViews(E,T,every,move){return keyTimes(T,every,move).map(k=>{pose(E,T.shots[k.i],k.u);still(E);return{...k,set:E.name(),parts:Object.fromEntries(E.P.flatMap((p,j)=>E.st[j].on?[[p.id,E.st[j].d]]:[])),camera:{target:[...E.cs.target],distance:E.cs.distance,around:E.cs.around,up:E.cs.up,lens:E.cs.lens},side:.24}})}
async function fixFor(E,T,t,F,n=48){F.have??=new Map();const i=shotAt(T,t),x=T.shots[i],u=t-x.t0,k=i>0&&u<FADE?ease(u/FADE):1,todo=[[i,u,k]];if(k<1)todo.push([i-1,u+T.shots[i-1].len,1-k]);const want=new Set,work=[]
  for(const[j,v,part]of todo){if(part<1e-3)continue;const l=F.keys.filter(q=>q.i===j);let a=0;while(a<l.length-2&&v>l[a+1].u)a++;const A=l[a],B=l[a+1];want.add(A.name).add(B.name);work.push([j,v,part,A,B])}
  for(const[k,v]of F.have)if(!want.has(k)){v.free();F.have.delete(k)}
  for(const[j,,,A,B]of work)for(const q of[A,B])if(!F.have.has(q.name)){const bmp=await F.load(q.name);pose(E,T.shots[j],q.u);still(E);F.have.set(q.name,E.fixKey(bmp,F.n||64))}
  return()=>{let s=0;for(const[j,v,part,A,B]of work){pose(E,T.shots[j],v);s=E.fixDraw(F.have.get(A.name),F.have.get(B.name),clamp((v-A.u)/(B.u-A.u)),s,F.lens||16,part)}}}
export async function exactPicture(E,o,t){const T=timeline(E.G,o.seconds),F={keys:keyTimes(T,o.every,o.move),load:o.load};E.begin(1920,1080);E.fixOpen();const d=await fixFor(E,T,t,F);const i=shotAt(T,t);if(o.plain){pose(E,T.shots[i],t-T.shots[i].t0);still(E);for(let k=0;k<96;k++)E.sample(k,96)}else picture(E,T,t,{n:o.n||48,finish:false});if(!window.NOFIX)d();if(o.plain){}E.finish();const u=E.canvas.toDataURL('image/png');for(const v of F.have.values())v.free();E.fixClose();return u}
export async function makeVideo(E,{w=1920,h=1080,fps=30,n=48,q=17,from=0,to=1e9,seconds,exact,onProgress=()=>{},signal={}}){
  const G=E.G,T=timeline(G,seconds),N=Math.round(T.length*fps),out=new OffscreenCanvas(w,h),g=out.getContext('2d',{alpha:false,desynchronized:true}),rate=Math.round(w*h*fps*.4)
  if(!await canEncodeVideo('avc',{width:w,height:h,bitrate:rate}))throw new Error('no video')
  const target=new BufferTarget(),o=new Output({format:new Mp4OutputFormat({fastStart:'in-memory'}),target}),vs=new CanvasSource(out,{codec:'avc',quality:new Quality({quantizer:q,bitrate:rate,bitrateMode:'variable'}),keyFrameInterval:2,latencyMode:'quality',hardwareAcceleration:'prefer-hardware'});o.addVideoTrack(vs,{frameRate:fps});const sound=await canEncodeAudio('aac',{numberOfChannels:2,sampleRate:48000,bitrate:160000}),as=sound&&new AudioBufferSource({codec:'aac',quality:new Quality({bitrate:192000})});if(as)o.addAudioTrack(as);await o.start()
  if(as){await as.add(await clicksAt(T.clicks,T.length));as.close()}
  const cards=T.shots.map(x=>[0,1].map(ok=>x.end&&ok?null:card(G,x,ok,w,h))),t0=performance.now();E.begin(w,h);const F=exact&&{...exact,keys:keyTimes(T,exact.every,exact.move)};if(F)E.fixOpen()
  try{for(let f=Math.floor(from*fps);f<Math.min(N,to*fps);f++){if(signal.stop){await o.cancel();return null}const t=(f+.5)/fps;if(F){const d=await fixFor(E,T,t,F);picture(E,T,t,{fps,n,finish:false});d();E.finish()}else picture(E,T,t,{fps,n});g.globalAlpha=1;g.drawImage(E.canvas,0,0);const i=shotAt(T,t),x=T.shots[i],u=t-x.t0,a=i===0?ease(u/.5):ease((u-.2)/.4);const last=ease((T.length-t)/.5)
      if(i>0&&u<.3){g.globalAlpha=1-ease(u/.3);const y=T.shots[i-1];g.drawImage(cards[i-1][1]||cards[i-1][0],0,0)}
      const okv=x.end?0:clamp((u-x.click)/.15);if(okv<1){g.globalAlpha=a*(1-okv);g.drawImage(cards[i][0],0,0)}if(okv>0){g.globalAlpha=a*okv;g.drawImage(cards[i][1],0,0)}
      g.globalAlpha=1;await vs.add(f/fps-from,1/fps);if(f%5===0){onProgress((f+1)/N,(performance.now()-t0)/1000);if(f%10===0)await new Promise(r=>{const c=new MessageChannel();c.port1.onmessage=r;c.port2.postMessage(0)})}}
    await o.finalize()}finally{if(F){for(const v of F.have?.values()||[])v.free();E.fixClose()}E.end()}
  return{blob:new Blob([target.buffer],{type:'video/mp4'}),pictures:N,length:T.length,seconds:(performance.now()-t0)/1000,sound:!!sound}}
