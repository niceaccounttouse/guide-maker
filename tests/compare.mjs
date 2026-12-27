import {open} from './lib.mjs';import fs from 'fs'
const{b,p,err}=await open({viewport:{width:1920,height:1080}});const V=JSON.parse(fs.readFileSync(process.argv[2]||'tests/compare.json')).views;fs.mkdirSync('build/compare',{recursive:true})
for(const v of V){const u=await p.evaluate(v=>guide.shot(v),v);fs.writeFileSync(`build/compare/tool_${v.name}.png`,Buffer.from(u.split(',')[1],'base64'))}console.log('views',V.length,err.join('\n'));await b.close()
