# Design: guide-maker, step 1 (approved 2026-12-26)

**Why.** Rendering a Blender video takes about 1.5 hours, and again after each small change. A live guide
lets people click, drag and test the parts themselves.

**Goal of step 1.** One offline HTML file with the GPS box and 3 steps (clip, top, GPS), with "Try it" and
"How to build". Then a side-by-side with Cycles, and stop for the user to judge.
**Added on 2026-12-26 (asked by the user).** Make video: an MP4 from the same steps, much faster than Blender.
**Not now.** Checklist, other projects, accounts, servers, modelling tools.

**Limits.** Opens by double-click, no internet. About 60 fps on an RTX 2080 SUPER, 30+ on an Android phone.
Parts never pass through each other. Clicks happen when the part arrives. Open licenses only.

## Approaches
| Way | Trade-off |
|---|---|
| Bake each part's own shadows, live shadows between parts | small file, weak bounced light |
| **Bake the light per build stage (picked by the user)** | close to Cycles, bigger file |
| Path tracer in the browser | most exact when still, slow on phones; try it as an extra |

## How it works
- `projects/<name>/steps.json` is the only list of steps. Viewer, tests and Blender all read it.
- Every moving part has one path. Its place is one number: distance from home in cm.
- Blender bakes the light for each moving part at several distances, with the earlier parts at home.
  The viewer blends the two nearest distances. For parts in any other order it multiplies the changes
  (light with the part / light without it). In build order this is exact at the baked distances.
- Reflections use a 360 picture rendered by Cycles at the box. Colors use a table made by Blender's own AgX.
- Crash test: worked out before, not live. `blender/collide.mjs` tries every place of the parts on a 1 mm grid with
  the real triangles (three-mesh-bvh) and saves a small stop map. The viewer walks in 1 mm steps and stops at
  the last free place. Overlaps up to 0.2 mm count as touching, because printed parts touch at home.
- Shadows are in the baked light, blended between the baked distances. One exception: a part that is pulled away from its
  place while other parts are there too ("Explode"). The saved shadows of the others do not fit there, so the viewer looks
  in seven wide directions through the distance maps of the other parts. Parts that moved together keep their saved shadows,
  except where it was dark inside the model. Where the light without a part is almost black, light/light is only storage
  noise and is not used (14 parts multiplied it into coloured blotches).
- The bake noise is cleaned with Open Image Denoise inside Blender (`blender/denoise.py`).
- Three big soft lamps are reflected from their true place and size (linearly transformed cosines), two small bulbs
  as points. The rest of the room comes from the 360 picture.
- Parts show up in each other's shine: each part has a small 3D distance map (`blender/voxels.mjs`) and the
  viewer walks along the mirror ray through these maps.
- Video and still pictures mix many samples. Each sample has its own time (motion blur), lens point (blur),
  and scattered mirror ray. The browser's own encoder makes H.264 at a fixed quality, with the click sounds.
- Exact mode (`exact.mjs`): Blender draws key pictures (at least every 4 s, one for each 0.45% of the camera distance that a
  part moves, up to 10 times closer together near home, every 1.5 degrees while the camera circles). In the middle of a move
  a key gets half the samples, because two close keys are mixed there. For each key the engine keeps (Blender - engine) and
  the depth. Every other picture projects the two nearest corrections back onto the moving surfaces and blends them.
  On a sliding part, shadows from other parts must stay in place. Where both key pictures show the same colour at
  the same place, that colour is used directly, except for marks that travel with the part, such as letters.
  Corrections are read at the middle of each pixel, because Blender's pictures are already smooth. The engine mixes its
  own samples with the same edge filter as Blender (Blackman-Harris, 3 pixels wide by measurement).
- The correction gets the same motion blur as the moving part. On a soft edge, where front and back mix in one pixel,
  the front surface decides. A key picture that shows a place only at its very edge counts very little there.
- Exact videos have no glow on the moving part. The correction knows no glow, and mixing the two gave purple streaks.
- A video has no waiting to fill time: 1.5 s to read, the move, 2.4 s to see the result. Asking for a longer video
  only slows the moves (up to 2.2 times) and the last turn.
- Parts that bend (a clip, an arm) are bent by the same amount in Blender's key pictures as in the engine.
- The room picture behind everything carries the correction too, as a place 400 cm away.
- A spot that is hidden in a key picture, deep in a narrow gap, borrows the correction of close pixels at the same depth.
- Faces thinner than one light pixel, such as a small rounded edge, get no light from Blender's bake. `blender/pack.py` gives
  them the light of the nearest spot that faces the same way. Without this they are black.
- The arrow points the way the part really moves on the screen.
- When nothing moves, the picture sharpens over 64 frames (32 on a phone) with real lens blur.

- On a slow graphics chip the engine waits after every few samples until the chip is done. Without it, too much work
  piles up: Chrome without a graphics card crashed at full size, now it finishes. Fast cards skip the waiting.
- Exact mode limits how bright one sample can be. Without it, a lucky mirror ray into a lamp left white dots on thin
  shiny edges. The correction from Blender brings the missing light back.

- Small key pictures (`exact.mjs ... small`, half size): the engine draws the same key picture in the same small size and in
  full size. The difference to Blender comes from the small pair and is spread over the full picture, but only between spots
  with the same depth and the same colour. Sharp details are the engine's own.
- A slow computer gets a less sharp picture only while something moves. After a quarter of a second of rest it goes back to
  full size (phones keep one size).

## Tried and dropped
Open Image Denoise in place of OptiX for the key pictures: slower and not closer to a clean picture (3 pictures, 48 to 256 samples).

Path tracer in the browser (three-gpu-pathtracer 0.0.23, same parts, 1280x720, RTX 2080 SUPER while another
render was running): it finished 1 sample per pixel in 49 seconds. A clean picture needs hundreds.
