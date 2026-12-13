#!/usr/bin/env python3
"""Final logo kit, step 1: the vector files.

Giorgos Keramidas, concept p2-eleftheri «Πινελιά 2 · Ελεύθερη πινελιά», Latin version.

The approved drawing is NOT redrawn here. Every shape comes from the concept's own build.py
(design/logo-v2/concepts-r2/p2-eleftheri/build.py: pair(), surname(), first_name(), tile(), REG, SMALL,
STACK ...) and is checked byte for byte against the approved SVGs before anything is written.
This script only recolours, unions (one-colour files) and composes (icons, social images).

  python3 make_svgs.py            -> ../svg/*.svg, <scratch>/compose/*.svg, <scratch>/metrics.json

One-colour rule: the berry stroke in the monogram (and in the monogram of the stacked lock-up) is already
the knock-out construction of monogram-latin-mono.svg (build.py cuts it back by the 3.2 halo around the
K), so the one-colour file is the union of the same two shapes: the gap stays, the stroke never merges
with the K. In the wordmark the K's brush leg butts against the arm and stem, so the one-colour files
union it with the K into one outline (a 0.02-unit bridge closes the 2-decimal rounding seam).
"""
import sys
sys.dont_write_bytecode = True   # importing the approved build.py must not write __pycache__ into concepts-r2

import importlib.util
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOGO_V2 = os.path.normpath(os.path.join(ROOT, '..', 'logo-v2'))
SRC = os.path.join(LOGO_V2, 'concepts-r2', 'p2-eleftheri')
TOOLS = os.path.join(LOGO_V2, 'tools')
# intermediate files (compositions, metrics); override with LOGO_SCRATCH
SCRATCH = os.environ.get('LOGO_SCRATCH', os.path.join(HERE, '.scratch'))

# the logo font travels with the kit (build/fonts), so the wordmark can be regenerated anywhere
os.environ.setdefault('GK_FONTS', os.path.join(HERE, 'fonts'))
sys.path.insert(0, TOOLS)
import gk  # noqa: E402

_spec = importlib.util.spec_from_file_location('p2_eleftheri_build', os.path.join(SRC, 'build.py'))
BD = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(BD)          # defines the functions only; build() is never called (it would write into SRC)

F = gk._fmt
ESP, BERRY, IVORY, ROSE, WHITE = '#2B2220', '#7A2E44', '#FAF6F1', '#D9A9A0', '#FFFFFF'
LABEL = 'Giorgos Keramidas'
NAME = 'giorgos-keramidas'
SVG_DIR = os.path.join(ROOT, 'svg')
COMPOSE = os.path.join(SCRATCH, 'compose')

COLOURWAYS = {                      # suffix: (letters, stroke) or one ink
    'colour': (ESP, BERRY),
    'colour-on-dark': (IVORY, ROSE),
    'mono-dark': ESP,
    'mono-white': WHITE,
}


# ---------------------------------------------------------------- svg writing

def svg_doc(layers, vb, extra=''):
    """layers: [(d, fill)] -> an SVG of <path fill d> only, role img, aria-label."""
    x, y, w, h = vb
    body = ''.join(f'<path fill="{fill}" d="{d}"/>' for d, fill in layers if d)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{F(x)} {F(y)} {F(w)} {F(h)}" '
            f'width="{F(w)}" height="{F(h)}" role="img" aria-label="{LABEL}">{extra}{body}</svg>\n')


def tight_vb(layers):
    boxes = [gk.bbox(d) for d, _ in layers if d]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    return (x0, y0, x1 - x0, y1 - y0)


def square_vb(layers, side):
    """build.py's square(): a square of `side` centred on the ink."""
    x0, y0, x1, y1 = gk.bbox(gk.union(*[d for d, _ in layers]))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return (cx - side / 2, cy - side / 2, side, side)


def vb_str(vb):
    return ' '.join(F(v) for v in vb)


def read_src(name):
    s = open(os.path.join(SRC, name), encoding='utf-8').read()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    return vb, re.findall(r'<path fill="(#[0-9A-Fa-f]{6})" d="([^"]+)"/>', s)


def seam_bridge(a, b, r=0.02):
    """the sliver where two shapes that were cut to butt against each other almost touch (2-decimal rounding
    leaves a < 0.01 gap): within r of both. Adding it lets a union merge them into one outline; it changes
    the outer contour by at most r (0.02 units, about 0.05 px at 2048 px)."""
    return gk.intersect(BD.offset(a, r), BD.offset(b, r))


# ---------------------------------------------------------------- geometry, from build.py

def geometry():
    g = {}
    # free monogram (regular construction), on the source's common square
    side = BD.common_side(BD.REG)
    E, S, info = BD.pair('latin', BD.REG)
    g['monogram'] = dict(letters=E, stroke=S, vb=square_vb([(E, ESP), (S, BERRY)], side),
                         src='monogram-latin.svg', mono_src='monogram-latin-mono.svg')
    # wordmark
    sur, fst = BD.NAMES['latin']
    sd, leg, cap = BD.surname(sur)
    fd = BD.first_name(fst, gk.bbox(gk.union(sd, leg)), cap)
    letters = gk.union(sd, fd)
    g['horizontal'] = dict(letters=letters, stroke=leg, mono=gk.union(letters, leg, seam_bridge(sd, leg)),
                           src='primary-latin.svg')
    cd, cleg, ccap = BD.surname(sur, track=BD.COMPACT['track'])
    g['horizontal-compact'] = dict(letters=cd, stroke=cleg, mono=gk.union(cd, cleg, seam_bridge(cd, cleg)),
                                   src='header-compact-latin.svg')
    # stacked: build.py's own placement (STACK mark 2.8 caps, gap 0.95 caps); the wordmark's K leg is espresso
    k = cap * BD.STACK['mark'] / BD.H
    Em, Sm = gk.scale(E, k), gk.scale(S, k)
    wb = gk.bbox(gk.union(sd, leg, fd))
    bb = gk.bbox(gk.union(Em, Sm))
    dx = (wb[0] + wb[2]) / 2 - (bb[0] + bb[2]) / 2
    dy = wb[1] - cap * BD.STACK['gap'] - bb[3]
    Em, Sm = gk.translate(Em, dx, dy), gk.translate(Sm, dx, dy)
    st_letters = gk.union(Em, sd, leg, fd)
    g['stacked'] = dict(letters=st_letters, stroke=Sm,
                        mono=gk.union(Em, sd, leg, fd, seam_bridge(sd, leg), Sm), src='stacked-latin.svg',
                        mark_box=gk.bbox(gk.union(Em, Sm)), word_box=gk.bbox(gk.union(sd, leg, fd)))
    # small tile (16-32 px construction)
    Es, Ss, infos = BD.pair('latin', BD.SMALL)
    T, sq, sside = BD.tile(Es, Ss)
    g['tile'] = dict(letters=Es, stroke=Ss, tile=T, square=sq, vb=square_vb([(T, ESP), (Ss, ROSE)], sside))
    g['_cap'] = cap
    g['_first_box'] = gk.bbox(fd)
    g['_sur_box'] = gk.bbox(gk.union(sd, leg))
    g['_ccap'] = ccap
    for key in ('horizontal', 'horizontal-compact', 'stacked'):
        g[key]['vb'] = tight_vb([(g[key]['letters'], ESP), (g[key]['stroke'], BERRY)])
    g['monogram']['mono'] = gk.union(E, S)
    return g


def lockup_files(g):
    out = {}
    for key in ('horizontal', 'horizontal-compact', 'stacked', 'monogram'):
        L = g[key]
        for cw, ink in COLOURWAYS.items():
            if isinstance(ink, tuple):
                layers = [(L['letters'], ink[0]), (L['stroke'], ink[1])]
            else:
                layers = [(L['mono'], ink)]
            out[f'{NAME}-{key}-{cw}.svg'] = (svg_doc(layers, L['vb']), layers, L['vb'])
    t = g['tile']
    tiles = {
        f'{NAME}-monogram-tile.svg': ([(t['tile'], ESP), (t['stroke'], ROSE)], 'monogram-latin-small.svg'),
        f'{NAME}-monogram-tile-dark.svg': ([(t['tile'], IVORY), (t['stroke'], BERRY)], 'monogram-latin-small-dark.svg'),
        f'{NAME}-monogram-tile-mono.svg': ([(gk.subtract(t['tile'], t['stroke']), ESP)], 'monogram-latin-small-mono.svg'),
    }
    for fn, (layers, _) in tiles.items():
        out[fn] = (svg_doc(layers, t['vb']), layers, t['vb'])
    return out, tiles


# ---------------------------------------------------------------- checks against the approved files

def check_against_source(g, files, tiles):
    """the colour files must carry the approved geometry and viewBox exactly."""
    problems = []
    pairs = {f'{NAME}-{k}-colour.svg': g[k]['src'] for k in ('horizontal', 'horizontal-compact', 'stacked', 'monogram')}
    for fn, src in pairs.items():
        vb, paths = read_src(src)
        _, layers, myvb = files[fn]
        if vb != vb_str(myvb):
            problems.append(f'{fn}: viewBox {vb_str(myvb)} != source {vb}')
        mine = [(fill.upper(), d) for d, fill in layers]
        theirs = [(fill.upper(), d) for fill, d in paths]
        if mine != theirs:
            problems.append(f'{fn}: paths differ from {src}')
    for fn, (layers, src) in tiles.items():
        vb, paths = read_src(src)
        if vb != vb_str(files[fn][2]):
            problems.append(f'{fn}: viewBox differs from {src}')
        if [(f.upper(), d) for d, f in layers] != [(f.upper(), d) for f, d in paths]:
            problems.append(f'{fn}: paths differ from {src}')
    # the monogram's one-colour file is the approved knock-out construction, unchanged
    vb, paths = read_src('monogram-latin-mono.svg')
    if paths[0][1] != g['monogram']['mono']:
        problems.append('monogram mono: not identical to monogram-latin-mono.svg')
    if problems:
        raise SystemExit('geometry drift:\n  ' + '\n  '.join(problems))


def contours(d):
    return len(list(gk.d_to_path(d).contours))


def check_one_colour(g):
    """mono files: the stroke keeps its knock-out gap in the monogram, the wordmark leg merges with its K."""
    m = g['monogram']
    n_sep = contours(m['letters']) + contours(m['stroke'])
    assert contours(m['mono']) == n_sep, 'monogram: stroke merged with the K in one colour'
    gap = gk.area(gk.intersect(BD.offset(m['stroke'], BD.REG['halo'] * 0.9), m['letters']))
    assert gap < 0.01, 'monogram: the knock-out gap is narrower than the approved halo'
    for key in ('horizontal', 'horizontal-compact'):
        L = g[key]
        assert contours(L['mono']) == contours(L['letters']), f'{key}: leg not merged into the K'
        assert abs(gk.area(L['mono']) - gk.area(L['letters']) - gk.area(L['stroke'])) < 1.0, f'{key}: area drift'
    st = g['stacked']
    assert contours(st['mono']) == contours(st['letters']) - 1 + contours(st['stroke']), 'stacked: merge count'


def validate_svg(path, allowed):
    tree = ET.parse(path)
    root = tree.getroot()
    ns = '{http://www.w3.org/2000/svg}'
    assert root.tag == ns + 'svg', path
    assert set(root.attrib) <= {'viewBox', 'width', 'height', 'role', 'aria-label'}, (path, root.attrib)
    assert root.get('role') == 'img' and root.get('aria-label') == LABEL, path
    kids = list(root)
    assert kids, path
    for el in kids:
        assert el.tag == ns + 'path', (path, el.tag)
        assert set(el.attrib) == {'fill', 'd'}, (path, el.attrib)
        assert re.fullmatch(r'#[0-9A-F]{6}', el.get('fill')), (path, el.get('fill'))
        assert el.get('fill') in allowed, (path, el.get('fill'), allowed)
    txt = open(path, encoding='utf-8').read()
    for bad in ('transform', 'style', '<text', 'stroke=', 'mask', 'clip', 'filter', 'opacity'):
        assert bad not in txt, (path, bad)


# ---------------------------------------------------------------- compositions for the raster icons and social images

def place(d, ink_box, cx, cy, width):
    """scale d so the ink box is `width` wide and centre it on (cx, cy)."""
    x0, y0, x1, y1 = ink_box
    s = width / (x1 - x0)
    return gk.transform(d, s, 0, 0, s, cx - s * (x0 + x1) / 2, cy - s * (y0 + y1) / 2)


def compositions(g):
    """-> {name: (svg text, (w, h))}. Plain SVGs used only as raster sources (not deliverables)."""
    out = {}
    m = g['monogram']
    ink = gk.bbox(gk.union(m['letters'], m['stroke']))

    def bg(w, h, fill):
        return (gk.rect(0, 0, w, h), fill)

    def mark(w, h, share, letters_fill, stroke_fill, cy=None):
        cy = h / 2 if cy is None else cy
        return [(place(m['letters'], ink, w / 2, cy, w * share), letters_fill),
                (place(m['stroke'], ink, w / 2, cy, w * share), stroke_fill)]

    # app icons: espresso full bleed, ivory letters, dusty-rose stroke
    for nm, px, share in (('apple-touch-icon', 180, 0.62), ('icon-192', 192, 0.62), ('icon-512', 512, 0.62),
                          ('icon-maskable-512', 512, 0.52)):
        layers = [bg(px, px, ESP)] + mark(px, px, share, IVORY, ROSE)
        out[nm] = (svg_doc(layers, (0, 0, px, px)), (px, px))
    # favicon rasters: the tile with its letters filled ivory (a PNG/ICO cannot follow the tab colour, so
    # the cut-out letters would vanish on a dark tab); otherwise the same drawing
    t = g['tile']
    layers = [(t['square'], ESP), (t['letters'], IVORY), (t['stroke'], ROSE)]
    out['favicon-tile'] = (svg_doc(layers, t['vb']), None)
    # social avatars: 1080, monogram ~58 % wide
    out['avatar-1080'] = (svg_doc([bg(1080, 1080, IVORY)] + mark(1080, 1080, 0.58, ESP, BERRY), (0, 0, 1080, 1080)), (1080, 1080))
    out['avatar-dark-1080'] = (svg_doc([bg(1080, 1080, ESP)] + mark(1080, 1080, 0.58, IVORY, ROSE), (0, 0, 1080, 1080)), (1080, 1080))
    # og image: the stacked colour lock-up centred, inside the central 600 x 600 square
    st = g['stacked']
    sbox = st['vb'][0], st['vb'][1], st['vb'][0] + st['vb'][2], st['vb'][1] + st['vb'][3]
    W, Hh, share = 1200, 630, OG_WIDTH / 1200
    layers = [bg(W, Hh, IVORY), (place(st['letters'], sbox, W / 2, Hh / 2, OG_WIDTH), ESP),
              (place(st['stroke'], sbox, W / 2, Hh / 2, OG_WIDTH), BERRY)]
    out['og-image-1200x630'] = (svg_doc(layers, (0, 0, W, Hh)), (W, Hh))
    return out


OG_WIDTH = 460      # px of the stacked lock-up in the 1200 x 630 image (inside the central 600 x 600 square)


def favicon_svg(g):
    """favicon.svg: the tile; one <style> switches to the dark tile in a dark browser theme. The fill
    attributes are the light tile, so a renderer without CSS still shows the right thing."""
    t = g['tile']
    x, y, w, h = t['vb']
    css = ('<style>@media (prefers-color-scheme:dark){.t{fill:#FAF6F1}.s{fill:#7A2E44}}</style>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{F(x)} {F(y)} {F(w)} {F(h)}" '
            f'role="img" aria-label="{LABEL}">{css}'
            f'<path class="t" fill="{ESP}" d="{t["tile"]}"/><path class="s" fill="{ROSE}" d="{t["stroke"]}"/></svg>\n')


# ---------------------------------------------------------------- main

def main():
    g = geometry()
    files, tiles = lockup_files(g)
    check_against_source(g, files, tiles)
    check_one_colour(g)
    os.makedirs(SVG_DIR, exist_ok=True)
    for f in os.listdir(SVG_DIR):
        if f.endswith('.svg'):
            os.remove(os.path.join(SVG_DIR, f))
    for fn, (txt, layers, _) in files.items():
        gk.write(os.path.join(SVG_DIR, fn), txt)
        validate_svg(os.path.join(SVG_DIR, fn), {fill for _, fill in layers})
    fav_dir = os.path.join(ROOT, 'favicon')
    os.makedirs(fav_dir, exist_ok=True)
    gk.write(os.path.join(fav_dir, 'favicon.svg'), favicon_svg(g))
    ET.parse(os.path.join(fav_dir, 'favicon.svg'))
    os.makedirs(COMPOSE, exist_ok=True)
    comp = compositions(g)
    for nm, (txt, _) in comp.items():
        gk.write(os.path.join(COMPOSE, nm + '.svg'), txt)
    # metrics for the raster, contact-sheet and brand-sheet steps
    m = g['monogram']
    ink = gk.bbox(gk.union(m['letters'], m['stroke']))
    met = {
        'viewbox': {k: list(g[k]['vb']) for k in ('horizontal', 'horizontal-compact', 'stacked', 'monogram', 'tile')},
        'cap': g['_cap'], 'cap_compact': g['_ccap'],
        'first_name_box': list(g['_first_box']), 'surname_box': list(g['_sur_box']),
        'monogram_ink': list(ink),
        'stacked_mark_box': list(g['stacked']['mark_box']), 'stacked_word_box': list(g['stacked']['word_box']),
        'halo': BD.REG['halo'], 'halo_small': BD.SMALL['halo'],
        'og_width': OG_WIDTH,
        'compose': {nm: size for nm, (_, size) in comp.items()},
    }
    with open(os.path.join(SCRATCH, 'metrics.json'), 'w') as fh:
        json.dump(met, fh, indent=1)
    print(f'{len(files)} SVGs in {SVG_DIR}; geometry identical to the approved files; '
          f'{len(comp)} compositions in {COMPOSE}')


if __name__ == '__main__':
    main()
