import {open} from './lib.mjs';import fs from 'fs'
const{b,p,err,load}=await open();console.log('load ms',load);console.log(err.slice(0,6).join('\n'));
console.log(await p.evaluate(()=>{const g=document.querySelector('#view').getContext('webgl2'),e=g.getExtension('WEBGL_debug_renderer_info');return g.getParameter(e.UNMASKED_RENDERER_WEBGL)}))
await p.waitForTimeout(2500);await p.screenshot({path:'build/shots/try.png'})
for(let i=0;i<3;i++){await p.evaluate(i=>{guide.setMode('build');guide.goStep(i)},i);await p.waitForTimeout(1500);await p.screenshot({path:`build/shots/step${i+1}.png`})}
console.log('ms per frame at 1280x720:',await p.evaluate(()=>guide.bench(60)));await b.close()
