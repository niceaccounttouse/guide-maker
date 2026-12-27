// Finds where parts block each other. node blender/collide.mjs <project> <build>  -> build/collide.json
import fs from 'fs';import {Worker,isMainThread,workerData,parentPort} from 'worker_threads'
if(isMainThread){[process.env.GM_PRJ,process.env.GM_OUT]=process.argv.slice(2)}
const {SKIN,STEP,P,move,flexAt,build,hit,STATIC,ONE}=await import('./geom.mjs'),OUT=process.env.GM_OUT
const N=p=>Math.round(p.max/STEP)+1
if(isMainThread){
  const jobs=[];P.forEach((p,i)=>{jobs.push({k:'s',i});P.slice(i+1).forEach((q,j)=>{for(let c=0;c<3;c++)jobs.push({k:'p',i,j:i+1+j,c})})})
  const res={step:STEP,skin:SKIN,fixed:{},pairs:{}};const run=j=>new Promise((ok,no)=>{const w=new Worker(new URL(import.meta.url),{workerData:{j}});w.on('message',ok);w.on('error',no)})
  const R=[];const q=[...jobs];await Promise.all([...Array(6)].map(async()=>{while(q.length){const j=q.shift();R.push([j,await run(j)])}}))
  for(const[j,r]of R){const a=P[j.i].id;if(j.k==='s')res.fixed[a]=r;else{const key=a+'|'+P[j.j].id;const t=res.pairs[key]??=[];r.forEach(([n,row])=>t[n]=row)}}
  for(const p of P)console.log('FIXED',p.id,'first touch',res.fixed[p.id].first,'fine hits near home',res.fixed[p.id].fine.map(x=>x.join(':')).join(' '),'| coarse',res.fixed[p.id].row)
  for(const k in res.pairs){const t=res.pairs[k];console.log('PAIR',k);for(let i=0;i<t.length;i+=10)console.log(String((i*STEP).toFixed(1)).padStart(5),t[i])}
  fs.writeFileSync(OUT+'/collide.json',JSON.stringify(res))
}else{const{j}=workerData,p=P[j.i]
  if(j.k==='s'){const me=build(ONE(p.id)),flexed=new Map(),st=f=>{f=Math.round(f*20)/20;if(!flexed.has(f))flexed.set(f,build(STATIC,f));return flexed.get(f)}
    const own=p.flex?.part===p.id;const meAt=d=>own?build(ONE(p.id),flexAt(p,d)):me;const test=d=>hit(st(own?0:flexAt(p,d)),meAt(d),move(p,d))
    let row='';for(let n=0;n<N(p);n++)row+=test(n*STEP)?'#':'.';const fine=[];let first=0;for(let d=2;d>=-1e-9;d-=.025)if(test(d)){first=Math.max(first,d);}for(const d of[0,.025,.05,.1,.2,.3,.4,.5,.7,1,1.5])fine.push([d,test(d)?'#':'.'])
    parentPort.postMessage({row,first,fine})}
  else{const q=P[j.j],a=build(ONE(p.id)),b=build(ONE(q.id)),r=[];for(let n=j.c;n<N(p);n+=3){let row='';const vp=move(p,n*STEP);for(let m=0;m<N(q);m++)row+=hit(a,b,move(q,m*STEP).sub(vp))?'#':'.';r.push([n,row])}parentPort.postMessage(r)}}
