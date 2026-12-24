# Could a knight's armor stop a train?

Source of the 28 s short (zach-d-films engine). From this folder, after the kit is set up:

```bash
ln -s ../../.claude/kit/node_modules node_modules
GL=swiftshader node render.mjs video silent.mp4 30     # split with [from] [to] to run in parallel
../../.claude/kit/.venv/bin/python sfx.py              # voice + sound effects + music -> audio/mix.wav (needs scipy)
```
New props (train, track, car, snail, question box, dust) are in `src/trainprops.js`.
