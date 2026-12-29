# Start here

1. Get this folder on your computer: `gh repo clone niceaccounttouse/guide-maker C:/guide-maker`, or the green Code button, then Download ZIP.
2. Open Claude Code and choose the `guide-maker` folder.
3. Paste prompt 1 from `PROMPTS.md`. Claude checks what is missing and sets it up with you.

Finished videos are under **Releases** on the GitHub page.

**Only want to look?** Double-click `dist/gps-box.html`, `dist/night-light.html` `dist/desk-box.html` or `dist/tool-cabinet.html`. No internet needed. "Make video" inside works too.

**What it needs**
| For | Needs |
|---|---|
| Opening guides | Chrome or Edge |
| Making videos from commands | + Node.js 20 or newer |
| Exact videos with Blender's look | + Blender 5.0 |
| New models | + Python and Git for Windows |

**Good to know:** the engine draws about 175 pictures with Blender instead of about 1000, for a 32-second video. But a weaker laptop still needs longer than a strong PC.

**On a laptop:** run `node laptop.mjs` first. It draws a few pictures and tells you how long a video takes there, with this engine and with Blender alone. For a long video, plug in the charger and turn off sleep. If it stops halfway, it can go on where it was.
