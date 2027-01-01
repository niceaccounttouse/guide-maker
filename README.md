# guide-maker

New here? Read `START-HERE.md`. Prompts for Claude are in `PROMPTS.md`.

Turns a 3D model and a list of steps into one HTML file you can open, turn, drag and test. No internet needed.

This is a test version. It has four projects: the GPS charging box (3 steps), a small night light (3 steps), a desk box made from STL files (4 steps) and a tool cabinet (14 steps, a real 2-minute video).

- Open a guide: double-click `dist/gps-box.html`, `dist/night-light.html`, `dist/desk-box.html` or `dist/tool-cabinet.html`.
- The steps: `projects/<name>/steps.json`. Everything reads this file.

- Make a video: press "Make video" in the guide. You get an MP4 with sound, made from the same steps.
  Or without opening the guide: `node tests/video.mjs 0 16 my-video.mp4` (16 = fast, 48 = best quality).

- Make a video with Blender's exact look (needs Blender on this PC): `node exact.mjs gps-box 120 my-video.mp4`.
  120 is the longest you want, in seconds. Use 0 for the normal speed. The video is never filled up with waiting: 3 steps give about 32 seconds, 4 steps about 39, 14 steps about 114.
  Blender draws 170 to 210 key pictures (582 for the 2-minute video), the engine makes all the others from them. Small, for laptops: put `small` at the end (`node exact.mjs gps-box 0 my-video.mp4 small`). Blender draws the key pictures at half size and the engine adds the sharp details, so Blender needs about an eighth of the time. Light: put `4 128` at the end, half the Blender time. Slower and a bit cleaner: put `MOVE=.3` in front and `4 384 64` at the end. Faster and less exact: `MOVE=.6` in front and `4 128 64` at the end.

## The race against Blender
Same video, same PC (RTX 2080 SUPER), 1920x1080, 30 pictures per second. Blender uses 96 samples and its own motion blur.

| Video | This engine | Blender draws every picture |
|---|---|---|
| GPS box, 32 s | 45 minutes | 2 hours 38 minutes |
| Night light, 32 s | 42 minutes | about 2 hours 33 minutes (estimate from 27 pictures) |
| Desk box, 39 s | 51 minutes | about 3 hours 8 minutes (estimate from 33 pictures) |
| Tool cabinet, 1 min 54 s | 2 hours 21 minutes | 9 hours 28 minutes |

That is about 3.5 to 4 times faster. On average the engine's pictures are also a little closer to a very clean Blender picture (1024 samples) than Blender at 96 samples. One exception: on the night light, stronger wrong spots are a little more common than in Blender while a part moves or rests. They cover about 0.01% of the picture. The same is true for the tool cabinet: 0.020%, Blender 0.016%. In the finished videos of the tool cabinet this difference is gone: both are equally close to the clean picture. All 3423 pictures of both videos were also compared with each other. Outside the fades between steps, 0.02% of the picture differs in a way you could notice. During the half-second fades they differ more, because the engine mixes light and the Blender video mixes finished pictures. The Blender video has no red arrow.
The finished GPS video files were compared too, at 38 moments: this engine's file was closer to the clean picture at all 38. The arrow, the text card and the crossfades were left out.
The time to make a new model ready is not in the table: about 8 minutes, 24 minutes for the tool cabinet.
Run the race yourself: `node full.mjs gps-box 120 blender.mp4`, then `node tests/side.mjs mine.mp4 "Engine" blender.mp4 "Blender" both.mp4`.

## On a laptop
`node laptop.mjs gps-box` draws a few pictures and tells you how long a video takes on that computer, with this engine and with Blender alone. The test itself takes 3 to 30 minutes, longer on a very slow laptop.

Measured on this PC with Blender on the processor only, like a computer without a strong graphics card (Intel i9-9900, GPS box at normal speed, 23 s). All are estimates from a few pictures:

| | Time | Faster than Blender alone |
|---|---|---|
| Blender draws every picture | 41 hours | |
| This engine, normal | 15 hours | 2.7 times |
| This engine, light (`4 128`) | 8 hours | 5 times |
| This engine, small (`small`) | 1.9 hours | 21 times |

- "Small" was compared with very clean pictures at 131 moments of all four projects, fades left out. Spots that are clearly wrong cover about 0.07% of the picture, mostly thin edges (tool cabinet: 0.18%). Blender at 96 samples: 0.01 to 0.02%. A quick video without Blender: about 4%. So it is close to Blender, but not as exact as normal or light.
- On the strong PC with its graphics card, `small` made the 23 s video in 8 minutes.
- "Light" was compared with very clean pictures on the desk box: about as close as Blender at 96 samples, a little worse while a part moves.
- Without Blender, "Make video" in the guide is much faster. The look is close, but less exact.
- In this test the engine's own part still ran on a strong graphics card. On a real laptop (Dell Latitude 5400, i5-8365U, Intel UHD 620) the same 23 s video would take about 122 hours with Blender alone, 51 hours normal and 29 hours light (estimates). **Small was really run there, on the processor only: 6 hours 34 minutes**, plus 15 minutes for one picture drawn before a restart. So that is one night, and about 18 times faster than Blender alone. Its speed test had said 6.7 hours. The finished video was checked by eye, not compared with Blender. A quick video without Blender took 16 minutes there (measured). Drawing without any graphics card was tried too: it works, but very slowly.
- Much slower than the speed test said? Restart the laptop and run the test again. Once its processor was stuck at a third of its speed, and a restart fixed it.
- Plug in the charger and turn off sleep. Stopped halfway? Put `KEEP=1` in front of the same command.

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
node tests/flicker.mjs   # slow computer: no black pictures while moving (PRJ=... for another project)
node tests/sharp.mjs     # slow computer: fully sharp again after moving
node tests/compare.mjs  # same views as Blender, then: python tests/sheet.py
```

License: MIT. See `THIRD_PARTY.md` for the parts made by others.
