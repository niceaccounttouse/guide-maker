// how many live pictures must be mixed into one video picture? compares with 768
import {open} from './lib.mjs';import fs from 'fs';const{b,p,err}=await open();const T=[1.2,2.85,7,8.35,13.2,20]
console.log(await p.evaluate(async T=>{const W=1920,H=1080,c=new OffscreenCanvas(W,H),g=c.getContext('2d',{willReadFrequently:true}),get=(t,n)=>{guide.picture(t,{n});g.drawImage(guide.film.canvas,0,0);return g.getImageData(0,0,W,H).data},ref=T.map(t=>get(t,768)),o=[]
 for(const n of[8,12,16,24,48,64])o.push('mix '+n+': PSNR '+T.map((t,k)=>{const d=get(t,n),a=ref[k];let s=0;for(let i=0;i<a.length;i+=4)for(let j=0;j<3;j++){const e=a[i+j]-d[i+j];s+=e*e}return(10*Math.log10(65025/(s/(a.length*.75)))).toFixed(1)}).join(' '));return o.join('\n')},T))
for(const n of[24,96])for(const t of[8.35,13.2]){const u=await p.evaluate(([t,n])=>guide.picture(t,{n}),[t,n]);fs.writeFileSync(`build/shots/n${n}_${t}.png`,Buffer.from(u.split(',')[1],'base64'))}console.log(err.slice(0,3).join('\n'));await b.close()
