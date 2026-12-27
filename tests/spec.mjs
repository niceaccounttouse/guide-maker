// how strong should the table reflection be? try a few strengths and compare with Cycles
import {open} from './lib.mjs';import fs from 'fs';const{b,p}=await open({viewport:{width:1920,height:1080}});const V=JSON.parse(fs.readFileSync('tests/compare.json')).views
for(const k of[0,1])for(const v of V.slice(1,5)){const u=await p.evaluate(([v,k])=>{guide.tune(k);return guide.shot({...v,w:960,h:540,n:24})},[v,k]);fs.writeFileSync(`build/compare/spec${k}_${v.name}.png`,Buffer.from(u.split(',')[1],'base64'))}await b.close()
