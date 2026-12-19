# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "pygame-ce",
# ]
# ///
"""Post-build step: turn the pygbag output (src/build/web) into an installable PWA.

Usage: uv run tools/make_pwa.py [build_dir]

All URLs are relative, so it works under a sub-path such as /wilma-fighter/.
"""
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
import pygame

ROOT = Path(__file__).resolve().parent.parent
ICON_SRC = ROOT / 'assets' / 'screen.png'  # 256x360 portrait; cropped to a square
ICON_CROP_TOP = 30
NAME = 'Super Wilma Fighter'

SW = """const CACHE = 'wilma-fighter-%(version)s';
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

// Cache-first with background refresh (bundle, runtime and assets)
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.open(CACHE).then((cache) =>
      cache.match(e.request).then((hit) => {
        const net = fetch(e.request).then((res) => {
          if (res && (res.ok || res.type === 'opaque')) cache.put(e.request, res.clone());
          return res;
        }).catch(() => hit);
        return hit || net;
      })
    )
  );
});
"""


def make_icon(size: int, out: Path):
    pygame.init()
    img = pygame.image.load(str(ICON_SRC))
    side = img.get_width()
    square = img.subsurface(pygame.Rect(0, ICON_CROP_TOP, side, side))
    pygame.image.save(pygame.transform.smoothscale(square.copy(), (size, size)), str(out))


def main():
    build = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'src' / 'build' / 'web'
    index = build / 'index.html'
    if not index.exists():
        sys.exit(f'{index} not found; run pygbag --build first')

    for size in (192, 512):
        make_icon(size, build / f'icon-{size}.png')

    manifest = {
        'name': NAME,
        'short_name': 'Wilma Fighter',
        'start_url': './',
        'scope': './',
        'display': 'fullscreen',
        'orientation': 'landscape',
        'background_color': '#000000',
        'theme_color': '#000000',
        'icons': [
            {'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        ],
    }
    (build / 'manifest.webmanifest').write_text(json.dumps(manifest, indent=2))
    (build / 'sw.js').write_text(SW % {'version': str(int(time.time()))})

    html = index.read_text()
    if 'manifest.webmanifest' not in html:
        head = ('<link rel="manifest" href="manifest.webmanifest">'
                '<link rel="apple-touch-icon" href="icon-192.png">'
                '<meta name="theme-color" content="#000000">')
        reg = ("<script>if('serviceWorker' in navigator){window.addEventListener('load',"
               "()=>navigator.serviceWorker.register('sw.js'));}</script>")
        html = html.replace('<html lang="en-us">', '<html lang="en-us">' + head, 1)
        html = html.rstrip() + '\n' + reg + '\n'
        index.write_text(html)
    print(f'PWA files written to {build}')


if __name__ == '__main__':
    main()
