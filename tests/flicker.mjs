// Is a black or dark picture ever shown while the model moves on a slow computer? The page gets a slow clock (40 ms per picture), so the engine lowers its sharpness, like on a weak laptop.
// PRJ=gps-box node tests/flicker.mjs
import {open} from './lib.mjs'
const{b,p}=await open({viewport:{width:960,height:540}})
await p.addInitScript(()=>{const real=window.requestAnimationFrame.bind(window);let n=0,seen=0;window.requestAnimationFrame=f=>real(t=>{if(t!==seen){seen=t;n++}f(n*(window.slowMs||16))});window.realFrame=real})
await p.reload();await p.waitForFunction(()=>window.guideReady,null,{timeout:120000})
await p.mouse.move(480,200);await p.mouse.down();await p.mouse.move(490,200)
const run=p.evaluate(async()=>{const c=document.querySelector('#view'),g=c.getContext('webgl2'),px=new Uint8Array(4),o={frames:0,black:0,dark:0,sizes:[c.width],light:[]};window.slowMs=40
 await new Promise(done=>{const f=()=>{ // comes after the engine's own turn, so it sees what goes to the screen
   const B=g.getParameter(g.FRAMEBUFFER_BINDING);g.bindFramebuffer(g.FRAMEBUFFER,null);let s=0;for(let i=0;i<16;i++){g.readPixels(c.width*(.1+.2*(i%4))|0,c.height*(.1+.25*(i>>2))|0,1,1,g.RGBA,g.UNSIGNED_BYTE,px);s+=px[0]+px[1]+px[2]}g.bindFramebuffer(g.FRAMEBUFFER,B)
   const still=guide.still,idle=still>0&&(still<10||still>=guide.STILL)&&c.width===o.sizes.at(-1);/* nothing was drawn this time: the screen keeps the last picture */if(o.frames++>5&&!idle)o.light.push(s);if(c.width!==o.sizes.at(-1))o.sizes.push(c.width);if(o.frames===60){guide.goStep(1);guide.setMode('build')}if(o.frames<400)requestAnimationFrame(f);else done()};requestAnimationFrame(f)});return o})
let on=true;run.finally(()=>on=false);for(let i=0;on;i++){/* with pauses, so it also sees the change back to full sharpness */if(i%120<70)await p.mouse.move(490+60*Math.sin(i/15),200).catch(()=>0);await p.waitForTimeout(12)}
const r=await run,L=r.light;L.forEach((v,i)=>{if(!v)r.black++;else if(i&&i<L.length-1&&v<.75*Math.min(L[i-1]||v,L[i+1]||v))r.dark++});delete r.light
const bad=r.black+r.dark,tested=r.sizes.length>1;console.log(!tested?'NOT TESTED: the sharpness never changed':bad?'BLACK PICTURES':'ALL OK',JSON.stringify(r));await b.close();process.exit(bad||!tested?1:0)
