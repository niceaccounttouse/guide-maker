// any project: drag every part home in the live guide, then Show me on every step. PRJ=name node tests/any.mjs
import {open} from './lib.mjs';const{b,p,err}=await open();let bad=0;const ok=(c,t)=>{console.log((c?'  ok   ':'  FAIL ')+t);c||bad++}
const ids=await p.evaluate(()=>guide.P.map(x=>x.id));await p.evaluate(()=>guide.setMode('build'))
const S=()=>p.evaluate(()=>({d:guide.st.map(s=>s.d),done:guide.done,clicks:guide.log.filter(x=>x.type==='click').length,blocked:guide.log.some(x=>x.type==='blocked')}))
for(let i=0;i<ids.length;i++){const id=ids[i];await p.evaluate(i=>{guide.goStep(i);guide.log.length=0},i);await p.waitForTimeout(1300);await p.screenshot({path:`build/shots/any_${ids.length}_${id}.png`})
  // where the part is now, and where it is on screen a bit closer to home: that is the way to pull
  const a=await p.evaluate(id=>{const o=[];for(let y=60;y<innerHeight-60;y+=6)for(let x=20;x<innerWidth-20;x+=6)if(guide.pick(x,y)===id&&document.elementFromPoint(x,y)?.id==='view')o.push([x,y]);return o[o.length>>1]},id);if(!a){ok(false,id+': cannot be grabbed');continue}
  let s;const d0=(await S()).d[i];let way=null;for(const w of [[0,1],[1,0],[-1,0],[0,-1]]){await p.evaluate(i=>guide.goStep(i),i);await p.waitForTimeout(900);await p.mouse.move(...a);await p.mouse.down();await p.mouse.move(a[0]+w[0]*50,a[1]+w[1]*50,{steps:10});s=await S();await p.mouse.up();if(s.d[i]<d0-.2){way=w;break}}
  if(!way){ok(false,id+': does not follow the mouse');continue}
  await p.evaluate(i=>{guide.goStep(i);guide.log.length=0},i);await p.waitForTimeout(1300);await p.mouse.move(...a);await p.mouse.down();await p.mouse.move(a[0]+way[0]*620,a[1]+way[1]*620,{steps:60});await p.waitForTimeout(400);s=await S();await p.mouse.up();ok(s.d[i]===0&&s.done&&s.clicks===1,`${id}: dragged home, at ${s.d[i]}, clicks ${s.clicks}`)
  await p.evaluate(i=>{guide.goStep(i);guide.log.length=0},i);await p.waitForTimeout(300);await p.click('#play');await p.waitForFunction(()=>guide.done,null,{timeout:6000}).catch(()=>{});s=await S();ok(s.d[i]===0&&s.clicks===1&&!s.blocked,`${id}: Show me works`)}
ok(!err.length,'no browser errors '+err.slice(0,2));console.log(bad?bad+' FAILED':'ALL OK');await b.close();process.exit(bad?1:0)
