#!/usr/bin/env python3
"""Final logo kit, step 3: favicon.ico, site.webmanifest, opaque icons.

  python3 make_icons.py      (after node render.js)

- favicon.ico holds the three real-size renders favicon-16/32/48.png as they are (no resampling).
- apple-touch-icon / icon-* / social images are flattened to RGB (they are full-bleed, so opaque).
"""
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAV = os.path.join(ROOT, 'favicon')
SOCIAL = os.path.join(ROOT, 'social')

MANIFEST = {
    'name': 'Giorgos Keramidas',
    'short_name': 'Keramidas',
    'icons': [
        {'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        {'src': 'icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
    ],
    'theme_color': '#FAF6F1',
    'background_color': '#FAF6F1',
    'display': 'browser',
}


def flatten(path):
    im = Image.open(path).convert('RGBA')
    a = im.getchannel('A')
    assert a.getextrema() == (255, 255), f'{path}: expected a full-bleed opaque render'
    im.convert('RGB').save(path, optimize=True)


def main():
    for f in ('apple-touch-icon.png', 'icon-192.png', 'icon-512.png', 'icon-maskable-512.png'):
        flatten(os.path.join(FAV, f))
    for f in ('og-image-1200x630.png', 'avatar-1080.png', 'avatar-dark-1080.png'):
        flatten(os.path.join(SOCIAL, f))
    frames = {s: Image.open(os.path.join(FAV, f'favicon-{s}.png')).convert('RGBA') for s in (16, 32, 48)}
    for s, im in frames.items():
        assert im.size == (s, s), (s, im.size)
    ico = os.path.join(FAV, 'favicon.ico')
    frames[48].save(ico, format='ICO', sizes=[(16, 16), (32, 32), (48, 48)],
                    append_images=[frames[16], frames[32]])
    # read back: three sizes, each identical to its PNG
    im = Image.open(ico)
    sizes = sorted(im.ico.sizes())
    assert sizes == [(16, 16), (32, 32), (48, 48)], sizes
    for s in (16, 32, 48):
        got = im.ico.getimage((s, s)).convert('RGBA')
        assert got.tobytes() == frames[s].tobytes(), f'ico frame {s} differs from favicon-{s}.png'
    with open(os.path.join(FAV, 'site.webmanifest'), 'w') as fh:
        json.dump(MANIFEST, fh, indent=2)
        fh.write('\n')
    print('favicon.ico (16, 32, 48 = the PNG renders), site.webmanifest, 7 opaque images flattened')


if __name__ == '__main__':
    main()
