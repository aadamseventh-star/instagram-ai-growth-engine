# Rebuilding a film

Each film folder holds its scene code. `tools/render.sh <film> 4` draws the frames (set `FPS=60` for the stickman films), and `tools/finish.sh <film>` adds captions and sound and runs the checks. You need Node with Playwright and three.js 0.169, Python with numpy, and ffmpeg.

Video 3 has the reusable parts: mirror water with waves, a falling water sheet, mist, hills, fractal trees and grass.
