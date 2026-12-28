# guide-maker

New here? Read `START-HERE.md`. Prompts for Claude are in `PROMPTS.md`.

Turns a 3D model and a list of steps into one HTML file you can open, turn, drag and test. No internet needed.

This is a test version. It has three projects: the GPS charging box (3 steps), a small night light (3 steps) and a desk box made from STL files (4 steps).

- Open a guide: double-click `dist/gps-box.html`, `dist/night-light.html` or `dist/desk-box.html`.
- The steps: `projects/<name>/steps.json`. Everything reads this file.

- Make a video: press "Make video" in the guide. You get an MP4 with sound, made from the same steps.
  Or without opening the guide: `node tests/video.mjs 0 16 my-video.mp4` (16 = fast, 48 = best quality).

- Make a video with Blender's exact look (needs Blender on this PC): `node exact.mjs gps-box 120 my-video.mp4`.
  120 is the longest you want, in seconds. Use 0 for the normal speed. The video is never filled up with waiting: 3 steps give about 32 seconds, 4 steps about 39.
  Blender draws 170 to 210 key pictures, the engine makes all the others from them. Slower and a bit cleaner: put `MOVE=.3` in front and `4 384 64` at the end. Faster and less exact: `MOVE=.6` in front and `4 128 64` at the end.

## The race against Blender
Same video, same PC (RTX 2080 SUPER), 1920x1080, 30 pictures per second. Blender uses 96 samples and its own motion blur.

| Video | This engine | Blender draws every picture |
|---|---|---|
| GPS box, 32 s | 45 minutes | 2 hours 38 minutes |
| Night light, 32 s | 42 minutes | about 2 hours 33 minutes (estimate from 27 pictures) |
| Desk box, 39 s | 51 minutes | about 3 hours 8 minutes (estimate from 33 pictures) |

That is about 3.5 times faster. On average the engine's pictures are also a little closer to a very clean Blender picture (1024 samples) than Blender at 96 samples. One exception: on the night light, stronger wrong spots are a little more common than in Blender while a part moves or rests. They cover about 0.01% of the picture.
The finished GPS video files were compared too, at 38 moments: this engine's file was closer to the clean picture at all 38. The arrow, the text card and the crossfades were left out.
The time to make a new model ready (about 8 minutes) is not in the table.
Run the race yourself: `node full.mjs gps-box 120 blender.mp4`, then `node tests/side.mjs mine.mp4 "Engine" blender.mp4 "Blender" both.mp4`.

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
