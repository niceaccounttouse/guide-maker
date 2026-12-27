// makes a real MP4 with the page's own video maker. node tests/video.mjs [seconds] [mixed pictures] [out] [w] [h] [fps]
import {open} from './lib.mjs';import fs from 'fs'
const [sec,n,out,w,h,fps]=[+process.argv[2]||0,+process.argv[3]||24,process.argv[4]||'build/video.mp4',+process.argv[5]||1920,+process.argv[6]||1080,+process.argv[7]||30];const{b,p,err}=await open()
const dl=p.waitForEvent('download',{timeout:0});dl.catch(()=>{});let last=0;await p.exposeFunction('prog',(k,s)=>{if(s-last>20){last=s;console.log((k*100).toFixed(0)+'%',s.toFixed(0)+'s')}})
const r=await p.evaluate(async o=>{const r=await guide.makeVideo({...o,onProgress:window.prog});const a=document.createElement('a');a.href=URL.createObjectURL(r.blob);a.download='v.mp4';a.click();return{...r,blob:r.blob.size}},{seconds:sec||undefined,n,w,h,fps}).catch(e=>console.log('ERR',String(e).slice(0,600)))
if(r){await(await dl).saveAs(out);console.log(`${out}: ${r.length.toFixed(1)} s of video, ${r.pictures} pictures, made in ${r.seconds.toFixed(1)} s, ${(r.seconds*1000/r.pictures).toFixed(1)} ms each, ${(r.blob/1e6).toFixed(1)} MB, sound ${r.sound}`)}console.log(err.slice(0,5).join('\n'));await b.close()
