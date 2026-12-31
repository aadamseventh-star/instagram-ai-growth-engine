# The One Who Stayed (New Year 2026 to 2027)

- `final/`: YouTube, Instagram and master MP4s, plus the soundtrack
- `cover/`: Instagram cover and YouTube thumbnail
- `docs/`: research, concepts, script, metadata, QC, publishing status
- `project/`: the editable animation

## Edit and re-render

    pip install skia-python numpy scipy pillow     # also needs ffmpeg
    cd project
    python3 render.py bake
    python3 render.py sheet 0,5,12.6,24.8 preview.png
    python3 render.py full .cache/video.mp4 1.3334   # about 5 minutes on 4 cores
    python3 audio.py .cache/mix.wav
    python3 cover.py

`film.py` holds the scenes, text and timing. `rig.py` is the character rig. `audio.py` is the score and effects. `patch.py` re-renders chosen segments.

Fonts: Caveat and Kalam, SIL Open Font License. All artwork, music and effects are original.
