# Frozen OnionOS source

This directory is a frozen copy of the game as it worked on OnionOS
(Python 2 and old PyGame). `src/build_onionos_port.py` builds the OnionOS
port from here.

Do NOT make WASM/web/Android changes here; do them in `src/`.
Only OnionOS bug fixes belong in this directory.
The git tag `onionos-last-working` marks the commit this was copied from.
