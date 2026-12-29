// On a slow computer the picture may be less sharp while the model moves, but it must be fully sharp again soon after. PRJ=gps-box node tests/sharp.mjs
import {open} from './lib.mjs'
const{b,p}=await open({viewport:{width:960,height:540}})
await p.addInitScript(()=>{const real=window.requestAnimationFrame.bind(window);let n=0,seen=0,t0=0;window.requestAnimationFrame=f=>real(t=>{if(t!==seen){seen=t;n++;t0+=window.slowMs||16}f(t0)})})
await p.reload();await p.waitForFunction(()=>window.guideReady,null,{timeout:120000});const w=()=>p.evaluate(()=>document.querySelector('#view').width),full=await w(),R=[]
await p.evaluate(()=>{window.slowMs=40})
for(let k=0;k<3;k++){await p.mouse.move(480,200);await p.mouse.down();let low=full;for(let i=0;i<(k?25:90);i++){await p.mouse.move(480+60*Math.sin(i/8),200);await p.waitForTimeout(25);low=Math.min(low,await w())}await p.mouse.up();await p.waitForFunction(()=>guide.still>=12,null,{timeout:60000});R.push([low,await w()])}
const shot=await p.evaluate(()=>{const c=document.querySelector('#view'),g=c.getContext('webgl2');return guide.pr});const ok=R.every(([a,z])=>a<full&&z===full);console.log(ok?'ALL OK':'NOT SHARP AGAIN',JSON.stringify({full,moving_then_rest:R,pr:shot}));await b.close();process.exit(ok?0:1)
