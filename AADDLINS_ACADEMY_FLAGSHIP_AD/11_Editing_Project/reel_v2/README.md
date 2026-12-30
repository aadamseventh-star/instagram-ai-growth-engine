# 70-second vertical re-edit (HyperFrames)

`gen.py` writes `index.html` and one file per scene in `compositions/`. Change words, times or colours there.

Rebuild:
1. Plates: in `../film`, `PLATE=1 node render.cjs R70 9x16 1 out.mp4 0-858 30` and `... 1368-1767 30`; save as `assets/plate_a.mp4` and `assets/plate_b.mp4`.
2. Sound: `python3 ../audio/score.py R70`, then copy `../audio/stems/R70_MIX.wav` to `assets/mix.wav`.
3. `python3 gen.py`. If you changed any words: `node measure.cjs && python3 gen.py`, which fits each line to the safe width.
4. `hyperframes check`, then `hyperframes render --fps 30 --quality high`. For the version with English lines add `--variables '{"en":"block","mlsub":"none"}'`.

The plates and the mix are left out of git because they are large and can be rebuilt.
Set `HYPERFRAMES_NO_TELEMETRY=1` to keep HyperFrames from sending usage data.
