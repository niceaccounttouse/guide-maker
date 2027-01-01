---
name: guide-maker
description: Use when the user wants an animation, a video, an assembly video, or an interactive 3D guide of a 3D model or 3D-printed thing, or asks to set up, install, run, change or speed up the guide-maker engine in this folder. Makes offline HTML guides and MP4 videos with a look close to Blender Cycles, much faster than drawing every picture in Blender.
---

# guide-maker

One steps file (`projects/<name>/steps.json`) plus one Blender scene gives:
1. a live guide, one offline HTML file (`dist/<name>.html`): Try it, How to build, Make video
2. an exact video: Blender draws a few key pictures, the engine makes all the others from them

Talk to the user in plain, friendly English with short sentences. Say honestly what worked, what did not, and what was not tested. Run commands in Git Bash, in the main folder (the one with `exact.mjs`).

## Set up a new computer (first time)
1. Run `node check.mjs`. If `node` is missing, the user needs Node.js 20 or newer (nodejs.org).
2. Run `node restore.mjs`. It takes the baked light out of the guides in `dist/` (big data is not stored twice).
   Then run `npm install`.
3. For exact videos and new models: Blender 5.0 (blender.org, tested with 5.0.1). For new models also Python and `pip install -r requirements.txt`, and Git for Windows (gives `sh`).
4. Ask the user before you install a program. Use official sites or `winget` only.
5. Run `node check.mjs` again. It also says which graphics card Blender will use.
6. If a program is in an unusual place, set `BLENDER` or `CHROME` to its full path.
7. Prove it works: `node build.mjs night-light`, then `PRJ=night-light node tests/any.mjs` (must say ALL OK).

## What to use
| The user wants | Do | Blender needed |
|---|---|---|
| Look, turn, drag, learn the steps | open `dist/<name>.html` | no |
| A quick video | "Make video" in the guide, or `PRJ=<name> node tests/video.mjs <seconds, 0 = normal> 24 out.mp4` | no |
| An exact video (the normal choice) | `node exact.mjs <name> <seconds> out.mp4` | yes |
| A bit cleaner, at least 1.6 times slower | `MOVE=.3 node exact.mjs <name> <seconds> out.mp4 4 384 64` | yes |
| Small, for laptops: about an eighth of the Blender time, a little less exact on thin edges | `node exact.mjs <name> <seconds> out.mp4 small` | yes |
| Light: half the Blender time | `node exact.mjs <name> <seconds> out.mp4 4 128` | yes |
| Is this computer fast enough? | `node laptop.mjs <name> <seconds>` | yes |
| Faster, less exact than Blender at 96 samples | `MOVE=.6 node exact.mjs <name> <seconds> out.mp4 4 128 64` | yes |
| A race against Blender | `node full.mjs <name> <seconds> blender.mp4`, then `tests/side.mjs`. Takes hours. Run the same command again to go on after a stop | yes |
| New text, camera, times or sounds | edit `steps.json`, then `P=<name> sh make.sh text` | no |
| Changed or new model | `P=<name> sh make.sh` | yes |

`tests/video.mjs` and `exact.mjs` read `dist/<name>.html`, so build first. The quick video is less exact than the exact one.

## Speed: measure, do not guess
The length: `<seconds>` is the longest the user wants. A video is never filled up with waiting. Each step takes about 7.5 seconds at the slowest, so 3 steps give about 32 seconds and 4 steps about 39. A real 2-minute video needs about 14 steps. Tell the user this when they ask for a length.
Measured on an RTX 2080 SUPER at 1080p: GPS box (32 s) 45 minutes, night light (32 s) 42 minutes, desk box (39 s) 51 minutes, tool cabinet (114 s, 582 keys) 2 hours 21 minutes. On the processor only (i9-9900, estimates) the GPS box at normal speed (23 s) takes about 15 hours, light about 8 hours, small about 1.9 hours (Blender alone 41 hours). On a real laptop without a graphics card for Blender (i5-8365U, Intel UHD 620) the same 23 s takes about 51 hours, light about 29 hours (estimates), small 6 hours 34 minutes (really run), so one night. There, use `small`, or make a quick video: 16 minutes (measured, 24 mixed pictures). Blender drawing every picture of the GPS box video took 2 hours 38 minutes, so the engine is about 3.5 times faster. Tool cabinet: 9 hours 28 minutes with Blender alone (really drawn), so 4 times faster.
Most of the time is Blender drawing 170 to 210 key pictures, so a weaker card needs more time in proportion. Before a long run:
1. Run `node laptop.mjs <name> <seconds>` in the background. It works on every computer, not only laptops. It draws a few pictures and prints the time for Blender alone, the normal, light and small settings. `DEVICE=cpu` in front tests Blender on the processor only.
2. Tell the user the times and ask if they want normal, light or small. Light was scored on the desk box: about as exact as Blender at 96 samples, but a little worse while parts move. Small was scored on all four projects: clearly wrong spots cover about 0.07% of the picture, mostly thin edges, 0.18% on the tool cabinet (Blender at 96 samples 0.01 to 0.02%, quick video 4%). The `MOVE=.6` one takes about 20 minutes for the GPS box, with more noise and more wrong spots than Blender at 96 samples.
Run long jobs in the background. Do not start two jobs that use the graphics card at once.
If a run stopped halfway, run the same command with `KEEP=1` in front: finished key pictures are used again. With `small`, write `small` again. Never use `KEEP=1` after the model, camera, times, steps or samples changed.
On a laptop: ask the user to plug in the charger and turn off sleep before a long run. Do not change these settings yourself. If the first key pictures take much longer than the speed test said, look at the processor speed: on one laptop it was stuck at 0.6 GHz until a restart. Then go on with `KEEP=1`.
If even small takes too long: use the guide's own video maker, or draw exact videos on a stronger PC.

One picture: write a file named `keys1.json` with `{"views":[ one view from tests/worst-night-light.json ]}`, then
`time "$(node find.mjs blender)" -b build/night-light/bake.blend -P blender/reference.py -- projects/night-light build/keys1.json build/onepic 256 gpu 100`

## Make a guide for a new model
Copy the way `projects/night-light` is made, or `projects/desk-box` if the model is STL files. Read its `source/scene.py` and `steps.json` first.
1. Make `projects/<name>/source/scene.py`. It opens `projects/gps-box/source/check.blend` (table, lamps, room, materials), removes the GPS box, adds the new parts, saves `scene.blend`:
   `"$(node find.mjs blender)" -b projects/gps-box/source/check.blend -P projects/<name>/source/scene.py -- projects/<name>/source/scene.blend`
2. Write `projects/<name>/steps.json`.
3. Draw one quick Blender picture and look at it before you bake.
4. `P=<name> sh make.sh` (about 8 minutes on an RTX 2080 SUPER).
5. `PRJ=<name> node tests/any.mjs`, look at the pictures in `build/shots`, then show the user the guide before you make a long video.

Rules the scene must follow:
- Units are cm, Z is up, the table top is z = 0, the model stands near x = 0, y = 0. An STL in mm must be scaled by 0.1. Load it with `bpy.ops.wm.stl_import`.
- Every part is at its finished place in the scene. Movement comes only from steps.json.
- Each group of objects hangs under one empty with a name such as `C_base`. steps.json names these empties in `controllers`.
- Objects with these names must stay: `table`, `wall`, the lamps, and everything under `C_spool...`.
- Object names that start with `txt_ bar ln rg tk pin x. simicon` are treated as tiny labels. Do not use them for real parts.
- Materials need a Principled BSDF. A name that starts with `PETG` gets printed layer lines. Ready to use: PETG blue, green, grey, orange, yellow, Steel, Gold, GPS shell, GPS glass, Cable, Plug TPE, Port black, White print, Label ink, Oak.

steps.json:
- `groups`: `fixed` never moves. `routed` and `loose` are two states of loose things such as a cable; use the same one twice if there is only one state.
- `parts`, in build order: `id`, `name`, `controllers`, `path` (first point is home at 0, `at` is the distance in cm), `start`, `max`, `explode`, `snapAt`, `touchAt`, `bakeAt` (distances where the light is baked, close together near home), `sound` (`small`, `plug`, `big`).
- `steps`: `part`, short `title` and `text`, `good` and `bad` signs, `seconds`, `camera` (target, distance, around, up, lens), `arrow`.
- `end`: optional, `target` and `distance` of the last turn. Needed when the model is bigger than the GPS box.
- `scene.center` and `scene.lampDistance`: copy from night-light and change the height to the middle of the model.

## What is known and what is not
- Four models were made: the GPS box, the night light, the tool cabinet, and a desk box from STL files with 4 steps (see `projects/desk-box`). 3MF and GLB files were never tried. The tool cabinet has 14 steps and gives a real 2-minute video (see `projects/tool-cabinet`). Models with more than 99 light pictures (parts x bake distances) were never tried. Tell the user this.
- One room, one set of lamps. Other rooms were never tried.
- See-through and glowing parts are not supported well.
- The average difference from a perfect picture is smaller than Blender at 96 samples on all four models, and wrong spots are rarer or equal. Exceptions: on the tool cabinet stronger wrong spots cover 0.020%, Blender 0.016%. On the night light the stronger wrong spots are a little more common while a part moves or rests (0.009 to 0.013% of the picture, Blender 0.008%), mostly in narrow gaps. These scores leave out the arrow and the text card. A thin, very bright reflection can look slightly uneven up close. Look at frames with a moving part before you hand over a video: `node tests/frames.mjs out.mp4 build/shots/f_ 5 10 20`.
- Tested on Windows with an NVIDIA card. The processor only (`DEVICE=cpu`) and Chrome without a graphics card (`SOFTWARE=1`, very slow) were tried on that PC and work. On one real laptop (Intel UHD 620) the guide, quick videos, the speed test and one exact video with `small` (GPS box, 23 s) were tried and work; that video was checked by eye, not compared with Blender. AMD cards were not tested. A real Android phone was not tested.

## Rules
- Do not say it is better than Blender without a comparison for that model.
- Keep the licenses (`LICENSE`, `THIRD_PARTY.md`).
