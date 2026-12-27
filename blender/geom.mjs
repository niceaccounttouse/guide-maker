// Shared: reads the parts, builds crash meshes, asks "do these two touch?"
import fs from 'fs';import * as THREE from 'three';import {MeshBVH} from 'three-mesh-bvh'
const PRJ=process.env.GM_PRJ||'projects/gps-box',OUT=process.env.GM_OUT||'build/gps-box',G=JSON.parse(fs.readFileSync(PRJ+'/steps.json')),geo=JSON.parse(fs.readFileSync(OUT+'/geo.json')),bin=fs.readFileSync(OUT+'/geo.bin'),ab=bin.buffer.slice(bin.byteOffset,bin.byteOffset+bin.length)
export const SKIN=.02, STEP=.1
export const P=G.parts, move=(p,d)=>{const q=p.path;let i=0;while(i<q.length-2&&d>q[i+1].at)i++;const a=q[i],b=q[i+1],t=(d-a.at)/(b.at-a.at);return new THREE.Vector3(...a.move).lerp(new THREE.Vector3(...b.move),t)}
export const flexAt=(p,d)=>{const f=p.flex;if(!f)return 0;const x=Math.min(1,Math.max(0,(f.from-d)/(f.from-f.full)));return x*x*(3-2*x)}
export function build(filter,flex=0,skin=SKIN){ // welded mesh, pulled in by the skin so that faces that only touch do not count
  const pos=[],nor=[],idx=[],map=new Map()
  for(const d of geo.draws.filter(filter)){const p=new Float32Array(ab,d.pos[0],d.pos[1]),n=new Int16Array(ab,d.nor[0],d.nor[1]),x=new Uint32Array(ab,d.idx[0],d.idx[1]),f=d.flex&&new Float32Array(ab,d.flex[0],d.flex[1]),loc=[]
    for(let i=0;i<p.length/3;i++){const v=[0,1,2].map(k=>p[i*3+k]+(f?f[i*3+k]*flex:0)),key=d.object+d.material+v.map(a=>Math.round(a*2e3)).join();let j=map.get(key);if(j===undefined){j=pos.length;map.set(key,j);pos.push(v);nor.push([])}loc.push(j);const m=[n[i*3],n[i*3+1],n[i*3+2]].map(a=>a/32767);if(!nor[j].some(q=>q[0]*m[0]+q[1]*m[1]+q[2]*m[2]>.98))nor[j].push(m)}
    for(const i of x)idx.push(loc[i])}
  const out=new Float32Array(pos.length*3);pos.forEach((v,i)=>{const o=[0,0,0];for(const n of nor[i])for(let k=0;k<3;k++)o[k]+=n[k];const l=Math.hypot(...o)||1,s=nor[i].length>1?Math.min(nor[i].length,3)**.5:1;for(let k=0;k<3;k++)out[i*3+k]=v[k]-o[k]/l*skin*s})
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(out,3));g.setIndex(idx);g.boundsTree=new MeshBVH(g);return g}
export const hit=(a,b,v)=>a.boundsTree.intersectsGeometry(b,new THREE.Matrix4().makeTranslation(v.x,v.y,v.z))
export const STATIC=d=>['fixed','routed'].includes(d.group)&&d.material!=='Cable', ONE=id=>d=>d.group===id
