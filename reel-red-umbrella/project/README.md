# Editable project

The film is painted in code (Canvas 2D in Chromium), so every shot, line and colour can be changed.

| File (in `film/`) | Purpose |
|---|---|
| `script.py` | The 30 spoken lines |
| `voice2.py` | Final voice, recorded phrase by phrase; writes `tl_C.json` timings |
| `engine.js` | Character rig, umbrella, rain, painted textures |
| `scenes.js` | The 25 shots, timed from the voice |
| `score.py`, `mix.py` | Original score, sound effects, final mix |
| `caps.py`, `caps.mjs`, `burn.py` | Subtitles and SRT |
| `cover.mjs` | Cover image |

Needs Node with Playwright/Chromium, ffmpeg, and Python with edge-tts, numpy, scipy, pillow. Some scripts contain paths from the machine they were made on; check these first.

Order: `voice2.py` → `score.py` → `mix.py` → `caps.py` → `caps.mjs cp/` → `renderall.sh` → `finish.sh`.
`voice-takes/` holds the three first performances (A, B, C) that were compared.
