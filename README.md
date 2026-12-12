# LIFE OS PRIME

A private phone app (PWA) for training and vitals. Static files only: no framework, no server.

- **Home:** live vitals from your Garmin (a 3D anatomical heart that beats at your resting heart rate, drag to rotate, body battery, sleep, HRV, readiness), a daily "train / ease off / rest" verdict, and today's sessions.
- **Training:** a 26-week programme (4 Jan to 4 Jul 2027) that adjusts to your recovery, plus weigh-ins and settings.
- **Other tabs:** habits, schedule, Swinburne, vision (original dashboard).

## Garmin sync (on your Mac)
```
pip install -r requirements.txt
python3 garmin_login.py          # once, and whenever login fails
python3 sync_garmin.py --push    # pulls vitals and publishes garmin_data.json
```
The sync only reads from Garmin. A failed endpoint keeps the last good value. Tokens are stored in `~/.garminconnect`.

## Private hosting
See `docs/HOSTING.md`.

## Development
```
python3 -m pytest -q            # Garmin parsers
npm test                        # readiness and training logic (Node 20+, no dependencies)
./tools/build-css.sh            # rebuild css/app.css after changing classes
python3 -m http.server 8800 &   # then: node tools/smoke.mjs   (needs Playwright)
node tools/make-icons.mjs       # regenerate PNG icons from icon.svg
# tools/heart-demo.html shows the 3D heart on its own (js/heart3d.js is plain WebGL, no model files)
```
- `data/program.json` is the whole training programme. Edit it to change sessions, blocks or dates.
- No third-party scripts load at runtime. Fonts come from Google Fonts. See the Content-Security-Policy in `index.html` and `_headers`.
- Design and plan: `docs/superpowers/`.
