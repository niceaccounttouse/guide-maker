// node restore.mjs   puts the guide files back together from parts/ and takes the baked light out of them into build/
import fs from 'fs';import crypto from 'crypto'
if(fs.existsSync('parts/list.json'))for(const g of JSON.parse(fs.readFileSync('parts/list.json','utf8'))){const o='dist/'+g.file;if(fs.existsSync(o)){console.log(g.file,'already there');continue}
  const miss=g.parts.filter(p=>!fs.existsSync('parts/'+p));if(miss.length){console.log(g.file,'MISSING parts:',miss.join(', '));continue}
  const d=Buffer.concat(g.parts.map(p=>fs.readFileSync('parts/'+p)));if(crypto.createHash('sha256').update(d).digest('hex')!==g.sha256){console.log(g.file,'is damaged, download its emails again');continue}
  fs.mkdirSync('dist',{recursive:true});fs.writeFileSync(o,d);console.log(g.file,'put together')}
for(const f of fs.existsSync('dist')?fs.readdirSync('dist').filter(f=>f.endsWith('.html')):[]){const n=f.slice(0,-5),o=`build/${n}/assets.json`;if(fs.existsSync(o)){console.log(n,'light data already there');continue}
  const h=fs.readFileSync('dist/'+f,'utf8'),t='<script type="application/json" id="assets">',a=h.indexOf(t),b=h.indexOf('</script>',a);if(a<0){console.log(n,'no data found in',f);continue}
  JSON.parse(h.slice(a+t.length,b));fs.mkdirSync(`build/${n}`,{recursive:true});fs.writeFileSync(o,h.slice(a+t.length,b));console.log(n,'light data restored')}
