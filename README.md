# Super Wilma Fighter

## Controls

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
- Left Stick: Movement
- ABXY + Bumpers: Attacks
- Special moves work the same as keyboard

## Running (uv)

The source code lives in `src/`. Assets are loaded relative to the working directory, so run from there:

```
uv sync
cd src && uv run game.py
```
