# Super Wilma Fighter

> ℹ️ Claude's Sonnet 5.5 model is that I have to thank most for helping throwing this together in short time, compared to the game [Wilmut Invader](https://github.com/engdan77/wilmut_invader) the last year that took way longer time, but also taught me way more about PyGame.

## Here we go again ...
Yet another fighting game inspired by Super Street Fighter from those good old SNES days 🤓💥 ... the characters being myself and my daughter throwing punches and kicks at each other on the rear side of our house...

<center>
<img src="https://raw.githubusercontent.com/engdan77/project_images/master/pics/50234.png" alt="50234" style="zoom: 33%;" />



### Player 1 - Wilma (Keyboard)
- Movement: Arrow Keys
- Attacks: Space, Left Ctrl, Left Shift, Left Alt, E, T
  - Space (A): Low Punch
  - Left Ctrl (B): Medium Punch
  - Left Shift (X): High Punch
  - Left Alt (Y): Low Kick
  - E (L1): Medium Kick
  - T (R1): High Kick
- Special Move (Hadouken): Down, Down-Forward, Forward + Punch

### Player 2 - Daniel (Keyboard)
- Movement: WASD
- Attacks: UIOJKL
  - U: Low Punch
  - I: Medium Punch
  - O: High Punch
  - J: Low Kick
  - K: Medium Kick
  - L: High Kick
- Special Move (Hadouken): Down, Down-Forward, Forward + Punch

### Controller Support
- Up to two Bluetooth/USB controllers are detected at launch.
- Controller 1 controls Wilma.
- Controller 2 controls Daniel in 2-player mode.
- In 1-player mode Daniel stays computer-controlled.
- Left stick or D-pad: Movement
- X/Square, Y/Triangle, RB/R1: Punches
- A/Cross, B/Circle, LB/L1: Kicks
- A/Cross or Start/Menu: menu select
- B/Circle or Back/Select: menu back
- Special moves work the same as keyboard.

## Run this game from within your browser

Works best using Chrome, but should support any modern browser with support for WASM.
Go to https://engdan77.github.io/super_wilma_fighter/

## Quick start (one line, no clone needed)

Install [uv](https://docs.astral.sh/uv/) once:

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then start the game with a single line:

```bash
uvx --from git+https://github.com/engdan77/super_wilma_fighter super-wilma-fighter
```

## Running (uv)

The source code lives in `src/`. Assets are loaded relative to the working directory, so run from there:

```
uv sync
cd src && uv run game.py
```

## Web (WASM via pygbag)

`src/` is the line that is built for the browser (and later Android). It runs under [pygbag](https://pygame-web.github.io):

```
uv sync
uv run pygbag src          # build and serve on http://localhost:8000
uv run pygbag --build src  # build only, output in src/build/web
```

The game starts after a click or key press (browsers require a user gesture for audio).

On-screen touch controls (Wilma only: D-pad, 3 punches, 3 kicks, MENU) are in `src/touch.py`. They stay hidden on desktop and appear on the first touch on a phone/tablet. A small corner button (top right) or `F2` toggles them on or off.

## OnionOS port

The OnionOS port (Python 2 / old PyGame) is built from the frozen copy in `onionos_src/`, which must not receive WASM/Android changes (see `onionos_src/FROZEN.md`). The git tag `onionos-last-working` marks the original state.

```
uv run src/build_onionos_port.py /path/to/sdcard
```

## Publishing to GitHub Pages

`.github/workflows/pages.yml` builds the pygbag bundle and deploys it on every push to `main`.
One-time setup: GitHub repo -> Settings -> Pages -> Source: **GitHub Actions**.
The site is served at `https://<user>.github.io/<repo>/` (relative paths, so the sub-path works).

The deployed site is an installable PWA (manifest, icons and service worker are added by `tools/make_pwa.py`). See `docs/android.md` for building an Android app from it.
