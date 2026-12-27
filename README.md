# guide-maker

New here? Read `START-HERE.md`. Prompts for Claude are in `PROMPTS.md`.

Turns a 3D model and a list of steps into one HTML file you can open, turn, drag and test. No internet needed.

This is a test version. It has three projects: the GPS charging box (3 steps), a small night light (3 steps) and a desk box made from STL files (4 steps).

- Open a guide: double-click `dist/gps-box.html`, `dist/night-light.html` or `dist/desk-box.html`.
- The steps: `projects/<name>/steps.json`. Everything reads this file.

- Make a video: press "Make video" in the guide. You get an MP4 with sound, made from the same steps.
  Or without opening the guide: `node tests/video.mjs 0 16 my-video.mp4` (16 = fast, 48 = best quality).

- Make a video with Blender's exact look (needs Blender on this PC): `node exact.mjs gps-box 120 my-video.mp4`.
  Use 0 for the normal length. For the cleanest result (80 to 90 minutes for 2 minutes of video on an RTX 2080 SUPER): `node exact.mjs gps-box 120 my-video.mp4 4 384 64`. Blender draws 200 to 245 key pictures, the engine makes all the others from them. For a faster, slightly less exact video put `MOVE=.6` in front: about 130 key pictures, about 1 hour (estimate).

## Make it again
Needs Blender 5, Node.js, and Python with numpy, scipy and Pillow. `node check.mjs` shows what is missing. Run in Git Bash, in this folder:

```
npm install
sh make.sh          # everything, final quality, on the graphics card
P=night-light sh make.sh   # the same for another project (about 8 minutes)
sh make.sh text     # only text, cameras or sounds changed: a few seconds
```

## Test it
```
node tests/mouse.mjs    # real mouse in Chrome
node tests/touch.mjs    # touch and phone size (simulated)
node tests/crash.mjs    # thousands of random pushes, checked with the real triangles
PRJ=night-light node tests/any.mjs   # any project: drag every part home, then Show me
node tests/speed.mjs    # pictures per second
python tests/quality.py  # how far from a very clean Blender picture (first: node tests/exact.mjs)
node tests/film_ui.mjs   # the Make video panel
node tests/compare.mjs  # same views as Blender, then: python tests/sheet.py
```

License: MIT. See `THIRD_PARTY.md` for the parts made by others.
