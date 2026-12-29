# Prompts to paste

Open this folder in Claude Code first. Then paste one of these.

## 1. Set everything up (paste this first)
```
Use the guide-maker skill. Set up everything on this laptop so the engine works. Run node restore.mjs and npm install. Then run node check.mjs, tell me what is missing, and ask me before you install a program. Then test that it works, run node laptop.mjs to measure how fast this laptop is, and tell me in simple words what I can make here and how long a video with Blender's look will take.
```

## 2. Make a video
```
Use the guide-maker skill. Make an exact video of the night-light project, with slow moves (120). First run node laptop.mjs night-light 120 and tell me how long it will take, normal, light and small, and ask me which one to use. When it is done, check the frames and show me.
```

## 3. Make a quick video
```
Use the guide-maker skill. Make a quick video of the gps-box project, without Blender.
```

## 4. Change the text or the camera
```
Use the guide-maker skill. In the gps-box project, change step 1: [say what to change]. Then rebuild the guide and show me.
```

## 5. A new model
```
Use the guide-maker skill. Make a new guide from my model. The files are in [folder]. The steps are: 1. [first step] 2. [second step] 3. [third step]. Show me one picture before you bake. Then make the guide, test it, and show me before you make a long video.
```

## 6. Something looks wrong
```
Use the guide-maker skill. In [video or guide] this looks wrong: [say what and at what time]. Compare that moment with a real Blender picture, find the cause, fix it, and show me before and after.
```
