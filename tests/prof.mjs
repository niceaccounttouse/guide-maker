// milliseconds per mixed sample at 1080p for each test view: node tests/prof.mjs
import {open} from './lib.mjs';import fs from 'fs'
const{b,p,err}=await open({viewport:{width:1920,height:1080}});const V=JSON.parse(fs.readFileSync('tests/video.json')).views;const r=[]
for(const v of[V[0],...V]){const t=await p.evaluate(async v=>{guide.shot({...v,n:8});const t=performance.now();guide.shot({...v,n:200});return(performance.now()-t)/200},v);r.push(+t.toFixed(2))}
console.log('ms per sample',r.slice(1).join(' '),'mean',(r.slice(1).reduce((a,b)=>a+b)/(r.length-1)).toFixed(2),err.join());await b.close()
