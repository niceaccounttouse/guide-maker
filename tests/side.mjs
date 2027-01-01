// two videos of the same length next to each other, with a name above each. The sound comes from the first one.
// node tests/side.mjs left.mp4 "name left" right.mp4 "name right" out.mp4
import {chromium} from 'playwright-core';import fs from 'fs';import http from 'http';import {chrome} from '../find.mjs'
const [l,ln,r,rn,out]=process.argv.slice(2),F={'/l':fs.readFileSync(l),'/r':fs.readFileSync(r),'/m':fs.readFileSync('node_modules/mediabunny/dist/bundles/mediabunny.mjs')}
const s=http.createServer((q,a)=>{a.setHeader('content-type',q.url==='/m'?'text/javascript':q.url==='/'?'text/html':'video/mp4');a.end(F[q.url]||'<body></body>')}).listen(0,'127.0.0.1');await new Promise(r=>s.once('listening',r))
const b=await chromium.launch({executablePath:chrome(),headless:true}),p=await b.newPage();await p.goto(`http://127.0.0.1:${s.address().port}/`);const dl=p.waitForEvent('download',{timeout:0});dl.catch(()=>{})
const n=await p.evaluate(async([ln,rn])=>{const M=await import('/m'),op=async u=>{const i=new M.Input({source:new M.BlobSource(await(await fetch(u)).blob()),formats:M.ALL_FORMATS});return{i,v:await i.getPrimaryVideoTrack(),a:await i.getPrimaryAudioTrack()}}
 const L=await op('/l'),R=await op('/r'),W=1920,H=1080,B=90,c=new OffscreenCanvas(W*2,H+B),g=c.getContext('2d'),o=new M.Output({format:new M.Mp4OutputFormat({fastStart:'in-memory'}),target:new M.BufferTarget()})
 const vs=new M.CanvasSource(c,{codec:'avc',bitrate:30e6,keyFrameInterval:2});o.addVideoTrack(vs,{frameRate:30});let as;if(L.a){as=new M.EncodedAudioPacketSource(L.a.codec);o.addAudioTrack(as)}await o.start()
 if(as){const dc=await L.a.getDecoderConfig();let f=1;for await(const k of new M.EncodedPacketSink(L.a).packets()){await as.add(k,f?{decoderConfig:dc}:undefined);f=0}as.close()}
 // the chip mixes green from hidden rows into the last row, so that row is made from the raw picture data
 const put=async(z,x)=>{z.draw(g,x,B,W,H);const f=z.toVideoFrame(),w=f.visibleRect.width,h=f.visibleRect.height;if(h%16&&f.format){const a=new Uint8Array(f.allocationSize()),layout=await f.copyTo(a),n=new VideoFrame(a,{format:f.format,codedWidth:w,codedHeight:h,timestamp:0,layout,colorSpace:f.colorSpace.toJSON()});g.drawImage(n,0,h-1,w,1,x,B+H-1,W,1);n.close()}f.close()}
 const it=new M.VideoSampleSink(R.v).samples()[Symbol.asyncIterator]();let k=0;for await(const a of new M.VideoSampleSink(L.v).samples()){const z=(await it.next()).value;if(!z){a.close();break}if(Math.abs(z.timestamp-a.timestamp)>.02)throw Error('times differ at '+a.timestamp)
  g.fillStyle='#16181c';g.fillRect(0,0,W*2,B);g.fillStyle='#fff';g.font='600 44px Segoe UI, sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(ln,W/2,B/2);g.fillText(rn,W*1.5,B/2);await put(a,0);await put(z,W);g.fillRect(W-2,0,4,H+B);await vs.add(a.timestamp,1/30);a.close();z.close();k++}
 vs.close();await o.finalize();const e=document.createElement('a');e.href=URL.createObjectURL(new Blob([o.target.buffer],{type:'video/mp4'}));e.download='s.mp4';e.click();return k},[ln,rn])
await(await dl).saveAs(out);console.log(n,'pictures',(fs.statSync(out).size/1e6).toFixed(1)+' MB');await b.close();s.close()
