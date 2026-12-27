// finds the programs on this PC. node find.mjs blender | chrome   (or set BLENDER / CHROME to the full path)
import fs from 'fs'
const E=process.env,ok=f=>f&&fs.existsSync(f)
export function blender(){if(ok(E.BLENDER))return E.BLENDER.replace(/\\/g,'/');const d='C:/Program Files/Blender Foundation';const l=ok(d)?fs.readdirSync(d).filter(n=>/^Blender \d/.test(n)).sort((a,b)=>parseFloat(b.slice(8))-parseFloat(a.slice(8))):[];
  const v=l.includes('Blender 5.0')?'Blender 5.0':l.find(n=>parseFloat(n.slice(8))>=5);const f=v&&`${d}/${v}/blender.exe`;return ok(f)?f:''}
export function chrome(){const L=[E.CHROME];for(const r of[E.ProgramFiles,E['ProgramFiles(x86)'],E.LOCALAPPDATA])if(r)L.push(r+'/Google/Chrome/Application/chrome.exe');for(const r of[E['ProgramFiles(x86)'],E.ProgramFiles])if(r)L.push(r+'/Microsoft/Edge/Application/msedge.exe');return(L.find(ok)||'').replace(/\\/g,'/')}
const w=process.argv[2];if(/find\.mjs$/.test(process.argv[1]||'')&&w){const f=w==='blender'?blender():chrome();if(!f){console.error(w+' not found');process.exit(1)}console.log(f)}
