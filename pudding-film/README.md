# كيكة السعادة (Cake of Happiness)

A 45-second 3D animated short, generated entirely from code (Blender's Python module plus synthesised audio).

- `film.py`: all nine shots. The Arabic title, the only text on screen, is at the top of the file.
- `sound.py`: music and sound effects.

Setup: `pip install bpy numpy scipy uharfbuzz fonttools skia-pathops` (Python 3.13). Put a `arabic.ttf` (Lalezar, from Google Fonts) and a
square `photo.jpg` in a folder and point `ASSETS` at it.

    ASSETS=assets python film.py s8 frames --res 1280 --samples 10   # repeat for s1 to s9
    python sound.py sound.wav

Then join the PNGs (24 fps) and the WAV with ffmpeg.
