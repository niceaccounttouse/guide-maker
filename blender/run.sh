#!/bin/sh
P=${P:-gps-box}
# run.sh <jobs> [options]   e.g. run.sh light:0-3 --spp 32
"${BLENDER:-$(node find.mjs blender)}" -b build/$P/bake.blend -P blender/bake.py -- projects/$P build/$P "$@" 2>&1 | grep -E "^(LAYER|JOB|PANO|LUT|FAR|Traceback|  File|[A-Za-z]*Error)|Error:"
