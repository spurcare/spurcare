#!/usr/bin/env python3
"""Final logo kit, step 6: checks over the whole kit. Exits non-zero on the first failure list.

  python3 verify.py
"""
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
N = 'giorgos-keramidas'
ESP, BERRY, IVORY, ROSE, WHITE = '#2B2220', '#7A2E44', '#FAF6F1', '#D9A9A0', '#FFFFFF'
LOCKUPS = ['horizontal', 'horizontal-compact', 'stacked', 'monogram']
WAYS = {'colour': {ESP, BERRY}, 'colour-on-dark': {IVORY, ROSE}, 'mono-dark': {ESP}, 'mono-white': {WHITE}}
TILES = {'monogram-tile': {ESP, ROSE}, 'monogram-tile-dark': {IVORY, BERRY}, 'monogram-tile-mono': {ESP}}
WIDTHS = (512, 1024, 2048)
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def svg_info(path):
    root = ET.parse(path).getroot()
    ns = '{http://www.w3.org/2000/svg}'
    return root, [el for el in root if el.tag == ns + 'path'], list(root)


# ---------------------------------------------------------------- svg
expected = {f'{N}-{k}-{w}.svg': fills for k in LOCKUPS for w, fills in WAYS.items()}
expected.update({f'{N}-{k}.svg': fills for k, fills in TILES.items()})
have = sorted(f for f in os.listdir(os.path.join(ROOT, 'svg')) if f.endswith('.svg'))
check(sorted(expected) == have, f'svg set differs: missing {set(expected) - set(have)}, extra {set(have) - set(expected)}')
vbs = {}
for f, fills in expected.items():
    p = os.path.join(ROOT, 'svg', f)
    if not os.path.exists(p):
        continue
    root, paths, kids = svg_info(p)
    txt = open(p, encoding='utf-8').read()
    check(len(paths) == len(kids) and paths, f'{f}: only <path> children allowed')
    check(root.get('role') == 'img' and root.get('aria-label') == 'Giorgos Keramidas', f'{f}: role/aria-label')
    check(set(root.attrib) <= {'viewBox', 'width', 'height', 'role', 'aria-label'}, f'{f}: root attributes {root.attrib}')
    got = {el.get('fill') for el in paths}
    check(got == fills, f'{f}: fills {got} != {fills}')
    check(all(re.fullmatch(r'#[0-9A-F]{6}', el.get('fill')) for el in paths), f'{f}: fills must be upper-case hex')
    check(all(set(el.attrib) == {'fill', 'd'} for el in paths), f'{f}: path attributes')
    for bad in ('transform', 'style', '<text', 'stroke', 'mask', 'clip', 'filter', 'opacity', '<g'):
        check(bad not in txt, f'{f}: contains {bad}')
    vbs[f] = root.get('viewBox')
    if '-mono-' in f or f.endswith('-mono.svg'):
        check(len(paths) == 1, f'{f}: one-colour files are one path')
for k in LOCKUPS:
    v = {vbs.get(f'{N}-{k}-{w}.svg') for w in WAYS}
    check(len(v) == 1, f'{k}: colourways do not share one viewBox: {v}')


# one-colour construction: count subpaths. The monogram stroke keeps its own two pieces (lead-in + leg) apart
# from the K in one colour; the wordmark leg is merged into the K.
def subpaths(f):
    _, paths, _ = svg_info(os.path.join(ROOT, 'svg', f))
    return sum(len(re.findall(r'M', el.get('d'))) for el in paths)


for k in LOCKUPS:
    c, m = subpaths(f'{N}-{k}-colour.svg'), subpaths(f'{N}-{k}-mono-dark.svg')
    if k in ('monogram',):
        check(m == c, f'{k}: one-colour subpaths {m} != colour {c} (stroke merged with the K?)')
    elif k == 'stacked':
        check(m == c - 1, f'{k}: expected the wordmark leg merged (colour {c}, mono {m})')
    else:
        check(m == c - 1, f'{k}: expected the leg merged into the K (colour {c}, mono {m})')

def on_palette(c, fills, tol=2.6):
    fl = list(fills)
    if any(max(abs(c[i] - f[i]) for i in range(3)) <= tol for f in fl):
        return True
    for i in range(len(fl)):
        for j in range(i + 1, len(fl)):
            p, q = fl[i], fl[j]
            d = [q[k] - p[k] for k in range(3)]
            t = sum((c[k] - p[k]) * d[k] for k in range(3)) / max(1e-9, sum(v * v for v in d))
            if 0 <= t <= 1 and max(abs(c[k] - (p[k] + t * d[k])) for k in range(3)) <= tol:
                return True
    return False


# ---------------------------------------------------------------- png exports
for f in expected:
    vb = [float(x) for x in vbs.get(f, '0 0 1 1').split()]
    fills = expected[f]
    allowed = {hexrgb(h) for h in fills}
    for w in WIDTHS:
        p = os.path.join(ROOT, 'png', f.replace('.svg', f'-{w}.png'))
        if not os.path.exists(p):
            check(False, f'missing {p}')
            continue
        im = Image.open(p)
        h = round(w * vb[3] / vb[2])
        check(im.size == (w, h), f'{os.path.basename(p)}: size {im.size} != {(w, h)}')
        check(im.mode == 'RGBA', f'{os.path.basename(p)}: mode {im.mode}')
        a = im.getchannel('A')
        hist = a.histogram()
        clear = hist[0] / (w * h)
        check(clear > (0.15 if 'tile' in f else 0.25), f'{os.path.basename(p)}: background not transparent ({clear:.0%} clear)')
        check(a.getpixel((0, 0)) == 0 if 'tile' in f else True, f'{os.path.basename(p)}: tile corner not transparent')
        # every fully opaque pixel is one of the file's fills, or an anti-aliased blend of two of them where one
        # layer meets another (stroke edge on the tile, the leg against the K); nothing else
        rgba = im.convert('RGBA')
        counts = {}
        for n_, c in rgba.getcolors(maxcolors=1 << 22):
            if c[3] == 255:
                counts[c[:3]] = counts.get(c[:3], 0) + n_
        bad = [c for c in counts if not on_palette(c, allowed)]
        check(not bad, f'{os.path.basename(p)}: off-palette opaque colours {bad[:4]}')
        main = max(counts, key=counts.get) if counts else None
        check(main in allowed, f'{os.path.basename(p)}: dominant colour {main} is not a fill')
check(len([f for f in os.listdir(os.path.join(ROOT, 'png')) if f.endswith('.png')]) == len(expected) * 3, 'png count')

# ---------------------------------------------------------------- favicon
FAV = os.path.join(ROOT, 'favicon')
for s in (16, 32, 48):
    im = Image.open(os.path.join(FAV, f'favicon-{s}.png'))
    check(im.size == (s, s) and im.mode == 'RGBA', f'favicon-{s}.png: {im.size} {im.mode}')
    check(im.getpixel((0, 0))[3] == 0, f'favicon-{s}.png: tile corner should be transparent')
ico = Image.open(os.path.join(FAV, 'favicon.ico'))
check(sorted(ico.ico.sizes()) == [(16, 16), (32, 32), (48, 48)], f'favicon.ico sizes {ico.ico.sizes()}')
for s in (16, 32, 48):
    check(ico.ico.getimage((s, s)).convert('RGBA').tobytes() ==
          Image.open(os.path.join(FAV, f'favicon-{s}.png')).convert('RGBA').tobytes(), f'favicon.ico {s} != png')
fsvg = open(os.path.join(FAV, 'favicon.svg'), encoding='utf-8').read()
ET.fromstring(fsvg)
check(fsvg.count('<style>') == 1 and 'prefers-color-scheme:dark' in fsvg, 'favicon.svg: one <style> with the dark switch')
for f, s in (('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512), ('icon-maskable-512.png', 512)):
    im = Image.open(os.path.join(FAV, f))
    check(im.size == (s, s) and im.mode == 'RGB', f'{f}: {im.size} {im.mode} (expected opaque {s})')
    check(im.getpixel((1, 1)) == hexrgb(ESP), f'{f}: corner is not espresso')


def ink_box(im, bg):
    """bounding box of pixels that differ from the background."""
    bgim = Image.new('RGB', im.size, bg)
    from PIL import ImageChops
    return ImageChops.difference(im.convert('RGB'), bgim).getbbox()


for f, share in (('apple-touch-icon.png', .62), ('icon-192.png', .62), ('icon-512.png', .62), ('icon-maskable-512.png', .52)):
    im = Image.open(os.path.join(FAV, f))
    b = ink_box(im, hexrgb(ESP))
    w = (b[2] - b[0]) / im.width
    check(abs(w - share) < 0.02, f'{f}: mark {w:.2f} wide, expected {share}')
    cx, cy = (b[0] + b[2]) / 2 / im.width, (b[1] + b[3]) / 2 / im.height
    check(abs(cx - .5) < .01 and abs(cy - .5) < .01, f'{f}: mark not centred ({cx:.3f}, {cy:.3f})')
    if 'maskable' in f:
        r = max(math.hypot(x - im.width / 2, y - im.height / 2) for x in (b[0], b[2]) for y in (b[1], b[3]))
        check(r <= 0.4 * im.width, f'{f}: mark corner at {r:.0f} px from centre, outside the safe circle')
man = json.load(open(os.path.join(FAV, 'site.webmanifest')))
check(man.get('name') == 'Giorgos Keramidas' and man.get('short_name') == 'Keramidas', 'manifest names')
check(man.get('theme_color') == '#FAF6F1' and man.get('background_color') == '#FAF6F1' and man.get('display') == 'browser', 'manifest colours/display')
for ic in man['icons']:
    im = Image.open(os.path.join(FAV, ic['src']))
    check(ic['sizes'] == f'{im.width}x{im.height}' and ic['type'] == 'image/png', f'manifest icon {ic}')
check({ic['purpose'] for ic in man['icons']} == {'any', 'maskable'}, 'manifest purposes')

# ---------------------------------------------------------------- social
SOC = os.path.join(ROOT, 'social')
og = Image.open(os.path.join(SOC, 'og-image-1200x630.png'))
check(og.size == (1200, 630) and og.mode == 'RGB', f'og: {og.size} {og.mode}')
b = ink_box(og, hexrgb(IVORY))
check(b[0] >= 300 and b[2] <= 900 and b[1] >= 15 and b[3] <= 615, f'og: lock-up {b} outside the central 600 x 600 square')
check(b[0] >= 300 + 40 and b[2] <= 900 - 40, f'og: margins inside the square under 40 px: {b}')
for f, bg in (('avatar-1080.png', IVORY), ('avatar-dark-1080.png', ESP)):
    im = Image.open(os.path.join(SOC, f))
    check(im.size == (1080, 1080) and im.mode == 'RGB', f'{f}: {im.size} {im.mode}')
    b = ink_box(im, hexrgb(bg))
    w = (b[2] - b[0]) / 1080
    check(abs(w - .58) < .02, f'{f}: mark {w:.2f} wide, expected 0.58')
    r = max(math.hypot(x - 540, y - 540) for x in (b[0], b[2]) for y in (b[1], b[3]))
    check(r < 540 * 0.8, f'{f}: mark corner at {r:.0f} px from centre (round crop safety)')

# ---------------------------------------------------------------- brand sheet
BS = os.path.join(ROOT, 'brand-sheet')
for f in ('brand-sheet.html', 'brand-sheet.pdf', 'brand-sheet.png'):
    check(os.path.exists(os.path.join(BS, f)), f'missing brand-sheet/{f}')
try:
    import pypdf
    r = pypdf.PdfReader(os.path.join(BS, 'brand-sheet.pdf'))
    sizes = {(round(float(p.mediabox.width) / 72 * 25.4), round(float(p.mediabox.height) / 72 * 25.4)) for p in r.pages}
    check(sizes == {(297, 210)}, f'brand-sheet.pdf page sizes {sizes}')
    check(len(r.pages) == 8, f'brand-sheet.pdf has {len(r.pages)} pages')
except ImportError:
    pass

if errors:
    print('FAILED:\n  ' + '\n  '.join(errors))
    sys.exit(1)
print(f'OK: {len(expected)} SVGs, {len(expected) * 3} PNG exports, favicons + ico + manifest, social images, brand sheet')
