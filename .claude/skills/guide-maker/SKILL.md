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
| The best video | `node exact.mjs <name> <seconds> out.mp4 4 384 64` | yes |
| A faster exact video | `node exact.mjs <name> <seconds> out.mp4` (64 samples, a bit more noise) | yes |
| New text, camera, times or sounds | edit `steps.json`, then `P=<name> sh make.sh text` | no |
| Changed or new model | `P=<name> sh make.sh` | yes |

`tests/video.mjs` and `exact.mjs` read `dist/<name>.html`, so build first. The quick video is less exact than the exact one.

## Speed: measure, do not guess
On an RTX 2080 SUPER, a 2-minute 1080p video at best quality took 80 to 90 minutes. The quick exact one took about 10 with fewer key pictures (not timed again since). Every picture at 96 samples in Blender would take about 9 hours (estimate).
Most of the time is Blender drawing 200 to 245 key pictures, so a weaker card needs more time in proportion. Before a long run:
1. Draw one key picture and time it (see "One picture" below).
2. Tell the user: time for one x number of keys, plus the engine part. Keys in the middle of a move take about half as long. Then ask if they want best or quick. `MOVE=.6` in front of the command gives about 130 key pictures instead of 205: about 1 hour (estimate), more wrong spots while a part moves.
Run long jobs in the background. Do not start two jobs that use the graphics card at once.
If a run stopped halfway, run the same command with `KEEP=1` in front: finished key pictures are used again. Never use `KEEP=1` after the model, camera, times or steps changed.
On a very weak laptop: use the guide's own video maker, or draw exact videos on the strong PC.

One picture: write a file named `keys1.json` with `{"views":[ one view from tests/worst-night-light.json ]}`, then
`time "$(node find.mjs blender)" -b build/night-light/bake.blend -P blender/reference.py -- projects/night-light build/keys1.json build/onepic 384 gpu 100`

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
- `scene.center` and `scene.lampDistance`: copy from night-light and change the height to the middle of the model.

## What is known and what is not
- Three models were made: the GPS box, the night light, and a desk box from STL files with 4 steps (see `projects/desk-box`). 3MF and GLB files were never tried. More than 4 steps was never tried. Tell the user this.
- One room, one set of lamps. Other rooms were never tried.
- See-through and glowing parts are not supported well.
- The average difference from a perfect picture is smaller than Blender at 96 samples. On the GPS box and the desk box clearly wrong spots are also rarer than in Blender, even in the worst moments. On the night light they are about as common as in Blender (0.09 to 0.10% of the picture), and the stronger ones are a little more common (0.011 to 0.015%, Blender 0.008 to 0.012%), mostly in narrow gaps. A thin, very bright reflection can look slightly uneven up close. Look at frames with a moving part before you hand over a video: `node tests/frames.mjs out.mp4 build/shots/f_ 10 20 30`.
- Tested on Windows with an NVIDIA card. AMD, Intel and no card should work, but were not tested. A real Android phone was not tested.

## Rules
- Do not say it is better than Blender without a comparison for that model.
- Keep the licenses (`LICENSE`, `THIRD_PARTY.md`).
