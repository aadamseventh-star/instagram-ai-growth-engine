# Editable project

The film is code: 3D scenes, edit lists, score and subtitles can all be changed and rendered again.

| To change | Edit |
|---|---|
| Cut lengths, scene order, narration timing | `film/cuts.js` |
| On-screen words | `TX` near the top of `film/film.js` |
| Phone screens | PNG files in `film/assets/` (780 px wide) |
| Subtitles | `audio/lines.json`, `audio/lines_en.json` |
| Music, effects, mix levels | `audio/score.py` |

**Needs:** Node with Playwright and Chromium, FFmpeg, and Python with numpy, scipy, soundfile and pyloudnorm. English narration also needs sherpa-onnx and the Kokoro v1.0 model.

1. `film/render_all.sh <render folder> 3 A60:16x9:1` renders a cut (`:2` renders native 4K).
2. `python audio/score.py A60` writes the mix and stems to `audio/stems/`.
3. `python finish/finish.py <render folder> <output folder>` adds subtitles and exports the MP4s.

To preview, serve `film/` with any local web server, open `film.html?cut=A60`, and run `frame(12.5)` in the browser console to see second 12.5.
