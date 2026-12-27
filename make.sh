#!/bin/sh
# make.sh [text]  builds dist/gps-box.html. Another project: P=night-light sh make.sh
set -e
export P=${P:-gps-box}; S=$(node -p "JSON.parse(require('fs').readFileSync('projects/$P/steps.json')).scene.blend"); GR=$(node -p "const g=JSON.parse(require('fs').readFileSync('projects/$P/steps.json'));[...Object.keys(g.groups),...g.parts.map(p=>p.id)].sort().join()"); N=$(node -p "const g=JSON.parse(require('fs').readFileSync('projects/$P/steps.json'));1+g.parts[0].bakeAt.length+g.parts.reduce((a,p)=>a+p.bakeAt.length,0)")
B="${BLENDER:-$(node find.mjs blender)}"
if [ "$1" != text ]; then
  "$B" -b projects/$P/$S -P blender/prep.py -- projects/$P build/$P 2>&1 | grep -E "PREP OK|Error"
  node blender/collide.mjs projects/$P build/$P | grep FIXED | cut -c1-70
  rm -f build/$P/light_[0-9]*.npy build/$P/table_[0-9]*.npy build/$P/normal*.npy
  for j in lut pano panobg wood far; do sh blender/run.sh $j --spp 256 --size 4096 --gpu; done   # one run each: some of them hide lamps and objects
  sh blender/run.sh normal --spp 8 --size 4096 --gpu --group $GR
  sh blender/run.sh light:0-$N --spp ${SPP:-128} --size 1024 --table 768 --gpu
  "$B" -b --factory-startup -P blender/denoise.py -- build/$P 0-$N 2>&1 | grep -E "CLEAN|Error"
  python blender/pack.py build/$P
  node blender/voxels.mjs projects/$P build/$P
fi
node build.mjs $P
