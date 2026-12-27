import {open} from './lib.mjs';const{b,p,err}=await open();let bad=0;const ok=(c,t)=>{console.log((c?'  ok   ':'  FAIL ')+t);c||bad++}
const drag=async(id,dy,steps=40,dx=0)=>{const[x,y]=await p.evaluate(id=>guide.partPoint(id),id);let q=null;for(const[a,c]of[[0,0],[0,-8],[0,8],[-14,0],[14,0],[-24,-10],[24,-10],[-30,0],[30,0],[0,-20],[0,18],[-45,5],[45,5],[0,30],[60,20],[-60,20]]){if(await p.evaluate(([x,y])=>guide.pick(x,y),[x+a,y+c])===id){q=[x+a,y+c];break}}if(!q)throw Error('cannot grab '+id);await p.mouse.move(...q);await p.mouse.down();await p.mouse.move(q[0]+dx,q[1]+dy,{steps});return q}
const S=()=>p.evaluate(()=>({d:guide.st.map(s=>s.d),log:guide.log.slice(),done:guide.done,step:guide.step}))
await p.evaluate(()=>guide.setMode('build'))
for(let i=0;i<3;i++){const id=['clip','top','gps'][i];await p.evaluate(i=>{guide.goStep(i);guide.log.length=0},i);await p.waitForTimeout(1300)
  await drag(id,60,20);await p.waitForTimeout(150);let s=await S();ok(s.d[i]>0&&!s.done,`${id}: follows the mouse, now ${s.d[i].toFixed(2)} cm`);await p.mouse.up()
  await drag(id,620,60);await p.waitForTimeout(400);s=await S();const c=s.log.filter(x=>x.type==='click');ok(c.length===1&&c[0].d===0,`${id}: one click, exactly at home (d=${c[0]?.d})`);ok(s.d[i]===0&&s.done,`${id}: ends at ${s.d[i]} and the step is done`);await p.mouse.up()}
for(let i=0;i<3;i++){await p.evaluate(i=>{guide.goStep(i);guide.log.length=0},i);await p.waitForTimeout(300);await p.click('#play');const t0=Date.now();await p.waitForFunction(()=>guide.done,null,{timeout:6000});const s=await S();ok(s.d[i]===0&&s.log.filter(x=>x.type==='click').length===1&&!s.log.some(x=>x.type==='blocked'),`Show me ${i+1}: plays ${(Date.now()-t0)/1000}s, clicks once, nothing blocked`)}
// Try it: wrong order must be stopped
await p.click('#mTry');await p.waitForTimeout(1500);await p.evaluate(()=>{guide.log.length=0});await drag('gps',640,60);let s=await S();await p.mouse.up();ok(s.log.some(x=>x.type==='blocked'&&x.by==='top')&&s.d[2]>=s.d[1],`GPS is stopped by the raised top (GPS ${s.d[2].toFixed(2)}, top ${s.d[1].toFixed(2)})`)
await drag('top',500,60);s=await S();await p.mouse.up();ok(s.d[1]>2&&s.log.some(x=>x.part==='top'&&x.by==='clip'),`Top is stopped by the loose clip at ${s.d[1].toFixed(2)} cm`)
await p.screenshot({path:'build/shots/blocked.png'})
await p.click('#bClose');await p.waitForFunction(()=>guide.st.every(s=>s.d===0),null,{timeout:12000}).catch(()=>{});s=await S();ok(s.d.every(x=>x===0),'Put together: all home '+s.d);await p.waitForTimeout(900);await p.screenshot({path:'build/shots/closed.png'})
await p.click('#bCut');await p.waitForTimeout(1500);await p.screenshot({path:'build/shots/cut.png'});await p.click('#bCut')
await p.click('#bExplode');await p.waitForTimeout(3200);s=await S();ok(s.d.join()==='5.5,8,15','Explode: '+s.d)
const c0=await p.evaluate(()=>({...guide.cs}));await p.mouse.move(120,500);await p.mouse.down();await p.mouse.move(320,440,{steps:10});await p.mouse.up();await p.mouse.wheel(0,-600);await p.waitForTimeout(900);const c1=await p.evaluate(()=>({...guide.cs}));ok(Math.abs(c1.around-c0.around)>20&&c1.distance<c0.distance,`Turn ${(c1.around-c0.around).toFixed(0)} deg and zoom ${c0.distance.toFixed(0)} -> ${c1.distance.toFixed(0)}`)
ok(!err.length,'no browser errors '+err.slice(0,2));console.log(bad?`${bad} FAILED`:'MOUSE ALL OK');await b.close();process.exit(bad?1:0)
