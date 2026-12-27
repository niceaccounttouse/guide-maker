// node check.mjs   says what is installed and what is missing
import {spawnSync} from 'child_process';import fs from 'fs';import {blender,chrome} from './find.mjs'
const run=(c,a)=>{const r=spawnSync(c,a,{encoding:'utf8',maxBuffer:1e8});return r.status===0?(r.stdout+r.stderr):''},say=(ok,n,t)=>console.log((ok?'  ok       ':'  MISSING  ')+n+': '+t)
say(+process.versions.node.split('.')[0]>=20,'Node.js',process.version+' (needs 20 or newer)')
say(fs.existsSync('node_modules/playwright-core'),'npm packages',fs.existsSync('node_modules/playwright-core')?'installed':'run: npm install')
const c=chrome();say(c,'Chrome or Edge',c||'install Google Chrome')
const py=run('python',['-c','import numpy,scipy,PIL;print("numpy, scipy, Pillow")']).trim();say(py,'Python packages',py||'only for new models: install Python, then  pip install -r requirements.txt')
const b=blender();say(b,'Blender',b?run(b,['--version']).split('\n')[0].trim():'only for exact videos and new models: install Blender 5.0 from blender.org')
if(b){const o=run(b,['-b','--factory-startup','--python-expr',`import bpy
p=bpy.context.preferences.addons['cycles'].preferences
r=''
for t in('OPTIX','CUDA','HIP','ONEAPI'):
    try: p.compute_device_type=t; p.get_devices()
    except Exception: continue
    n=[d.name for d in p.devices if d.type==t]
    if n: r=t+' '+n[0]; break
print('CARD='+(r or 'none, Blender will use the processor (much slower)'))`]);console.log('  Blender draws with: '+((o.match(/CARD=(.*)/)||[])[1]||'?').trim())}
