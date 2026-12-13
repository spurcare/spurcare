#!/usr/bin/env python3
"""c1-maison «Maison»: couture-didone wordmark + woven GK / ΓΚ monogram.

Run:  python3 build.py   (writes every SVG + concept.json next to this file)

Idea: the K of the surname is the taller letter and is fastened to the initial of the
first name like a seam. One geometry in both scripts: the K/Κ is centred on the initial
and its stem passes through the initial's horizontal. Latin: K stem over the G's top arc,
under the G's jaw and over the bowl (over-under-over). Greek: the Γ's lengthened arm runs
under the Κ's stem and over its upper diagonal, ending in the Γ's beak (under-over).
Letters: GFS Didot (OFL). First name: Manrope 600 (OFL). Units: font size 1000, y down.
"""
import json
import os
import re
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ESP, GOLD = '#2B2220', '#C6A76E'
DIDOT = 'GFSDidot-Regular.ttf'
SANS = 'Manrope--wght.ttf'
U = 1000                      # working font size; GFS Didot cap height = 689

# ------------------------------------------------------------------ geometry helpers

def dilate(d, r, join='round'):
    """Grow a shape by r on every side (used for the optical small version)."""
    return gk.union(d, gk.stroke(d, 2 * r, join=join)) if r > 0 else d


def erode(d, r):
    """Shrink a shape by r on every side."""
    return gk.subtract(d, gk.stroke(d, 2 * r, join='round')) if r > 0 else d


def subpaths(d):
    return [p for p in re.split(r'(?=M)', d) if p.strip()]


def components(d):
    """Group contours into connected shapes (outer contour + the holes inside its bbox)."""
    parts = subpaths(d)
    bbs = [gk.bbox(p) for p in parts]
    order = sorted(range(len(parts)), key=lambda i: -(bbs[i][2] - bbs[i][0]) * (bbs[i][3] - bbs[i][1]))
    used, out = [False] * len(parts), []
    for i in order:
        if used[i]:
            continue
        used[i] = True
        grp = [parts[i]]
        for j in order:
            a, b = bbs[i], bbs[j]
            if not used[j] and b[0] >= a[0] and b[1] >= a[1] and b[2] <= a[2] and b[3] <= a[3]:
                grp.append(parts[j])
                used[j] = True
        out.append(''.join(grp))
    return out


def weave(A, B, gap, anchors, minarea=40):
    """Over-under: every crossing of A and B takes the nearest anchor (x, y, 'A'|'B');
    the letter that goes under is cut back by `gap` around the one that goes over."""
    I = gk.intersect(A, B)
    comps = [c for c in components(I) if gk.area(c) > minarea] if I else []
    dA, dB = dilate(A, gap), dilate(B, gap)
    A2, B2, log = A, B, []
    for c in comps:
        x0, y0, x1, y1 = gk.bbox(c)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        over = min(anchors, key=lambda a: (a[0] - cx) ** 2 + (a[1] - cy) ** 2)[2]
        zone = dilate(c, gap * 1.6 + 4)    # just the cut band around this crossing, nothing else
        if over == 'A':
            B2 = gk.subtract(B2, gk.intersect(dA, zone))
        else:
            A2 = gk.subtract(A2, gk.intersect(dB, zone))
        log.append((round(cx), round(cy), over))
    return A2, B2, log


def stretch_x(d, xc, delta, y0, y1):
    """Lengthen a horizontal stroke: inside the band y0..y1 everything right of xc moves
    right by delta and the cut cross-section is extruded to fill the gap."""
    big = 1e5
    band = gk.rect(xc, y0, big, y1 - y0)
    right, rest = gk.intersect(d, band), gk.subtract(d, band)
    sl = gk.intersect(d, gk.rect(xc - 0.25, y0, 0.5, y1 - y0))
    fills = [gk.rect(xc - 0.5, gk.bbox(c)[1], delta + 1, gk.bbox(c)[3] - gk.bbox(c)[1]) for c in components(sl)]
    return gk.union(rest, gk.translate(right, delta, 0), *fills)


def glyph(ch, font=DIDOT, size=U, var=None):
    return gk.text(ch, font, size, variations=var)['glyphs'][0]['d']


def place(d, s, xc, dy, stem_c):
    """Scale a glyph by s and move it so its stem centre (stem_c, unscaled) lands on xc."""
    return gk.translate(gk.scale(d, s), xc - stem_c * s, dy)


def bb(d):
    return gk.bbox(d)


# ------------------------------------------------------------------ monogram

K_SCALE = {'latin': 1.46, 'greek': 1.46}   # the K/Κ (surname) is taller than the initial
K_STEM_C = {'latin': 170.5, 'greek': 184.0}   # GFS Didot K stem 124..217, Κ stem 138..230
JAW_OVER = 30                 # Latin: the G's jaw runs this far past the K stem's left edge
GREEK_XC = 640                # Κ stem centre in the Greek monogram
GREEK_STEMS = 400             # Γ stem centre sits this far left of the Κ stem centre
GREEK_DROP = 25               # Γ sits 25 u below the exact centre, so the arm crosses the Κ's diagonal
                              # on its straight part, not on the bracket of its top serif
GREEK_BEAK_R = 640            # the Γ's beak (right edge) sits this far right of the Κ stem centre


def slice_x(d, y):
    """x-intervals of shape d along the horizontal line y."""
    sl = gk.intersect(d, gk.rect(-1e5, y - 0.25, 2e5, 0.5))
    return sorted((gk.bbox(c)[0], gk.bbox(c)[2]) for c in components(sl)) if sl else []


def monogram(script, small=False):
    """Woven monogram. small=True: optical 16-32 px cut (hairlines thickened, wider gaps).

    Both scripts share one geometry: the taller K/Κ is centred on the initial (the same
    height above and below it) and its stem passes through the initial's horizontal.
    Latin: the K stem goes over the G's top arc, under the G's jaw (lengthened so it crosses
    the whole stem) and over the G's bowl: over-under-over.
    Greek: the Γ's arm, lengthened, goes under the Κ's stem and over the Κ's upper diagonal,
    then ends in the Γ's full beak, hanging in the Κ's upper notch: under-over.
    """
    gap = GAP_SMALL if small else 24   # the visible cut where one letter passes under the other
    if script == 'latin':
        xc = 385
        ks = K_SCALE['latin']
        dy = (ks - 1) * 696 / 2 - 7               # centres the K on the G (incl. overshoot)
        K = place(glyph('K'), ks, xc, dy, K_STEM_C['latin'])
        jaw_left = xc - 0.5 * 93 * ks - JAW_OVER
        X = gk.union(glyph('G'), gk.rect(jaw_left, -271, 420 - jaw_left, 32))
        anchors = [(xc, -685, 'B'), (xc, -255, 'A'), (xc, -10, 'B')]
    else:
        ks = K_SCALE['greek']
        xc = GREEK_XC
        K = place(glyph('Κ'), ks, xc, (ks - 1) * 689 / 2, K_STEM_C['greek'])   # centred on the Γ
        g = gk.union(glyph('Γ'), gk.rect(239, -659, 250, 16))     # arm 31 -> 47 u, into the beak
        dx = xc - GREEK_STEMS - 192.5                               # Γ stem centre 192.5
        g = stretch_x(g, 350, GREEK_BEAK_R + GREEK_STEMS + 192.5 - 616, -700, -430)
        X = gk.translate(g, dx, GREEK_DROP)
        anchors = [(xc, -666 + GREEK_DROP, 'B'), (xc + 460, -666 + GREEK_DROP, 'A')]
    if small:
        X, K = small_cut(script, X, K, xc)
    A2, B2, log = weave(X, K, gap, anchors)
    if small and script == 'greek':
        # the bit of the Κ's diagonal left between its top serif and the arm's cut is too short to
        # read at 16-32 px (it thickens the serif): take it out, one clean gap under the serif
        sb = -656 * ks + (ks - 1) * 689 / 2 + GROW
        B2 = gk.subtract(B2, gk.rect(xc + 300, sb + 1, 400, -700 + GREEK_DROP - sb))
    if small:
        A2, B2 = clean(A2), clean(B2)
    return gk.union(A2, B2), log


GAP_SMALL = 40                # small cut: gap width (24 u in the master)
GROW = 16                     # small cut: every letter grows by this (hairlines ~31 -> ~63 u, 1 px at 16 px)
FRAG = 4000                   # u^2: smaller pieces are removed from the small cut
OPEN = 12                     # u: small cut opening (erode then dilate) that removes spikes and chips
SERIF_TRIM = 0.15             # small cut: the K's top and foot serifs are shortened by this share
SERIFS = {                    # K / Κ serif slabs in font units: (band y0, y1, [(x0, x1), ...])
    'latin': [(-700, -645, [(31, 310), (433, 683)]), (-45, 10, [(31, 308), (451, 747)])],
    'greek': [(-700, -645, [(44, 324), (447, 697)]), (-45, 10, [(44, 323), (466, 760)])],
}


def trim_serifs(d, script, s, xc, dy):
    """Shorten the placed K's serifs by SERIF_TRIM (half from each end)."""
    c = K_STEM_C[script]
    for y0, y1, spans in SERIFS[script]:
        for x0, x1 in spans:
            t = (x1 - x0) * SERIF_TRIM / 2
            for a, b in ((x0 - 10, x0 + t), (x1 - t, x1 + 10)):
                d = gk.subtract(d, gk.rect(xc + (a - c) * s, y0 * s + dy, (b - a) * s, (y1 - y0) * s))
    return d


def small_cut(script, X, K, xc):
    """Optical 16-32 px cut: shorter K serifs, every stroke grown by GROW (sharp corners kept)."""
    ks = K_SCALE[script]
    dy = (ks - 1) * 696 / 2 - 7 if script == 'latin' else (ks - 1) * 689 / 2
    K = trim_serifs(K, script, ks, xc, dy)
    if script == 'latin':
        X = gk.subtract(X, gk.rect(613, -290, 100, 70))   # jaw tip flush with the spur (else it nicks the K's leg)
        X = gk.subtract(X, gk.rect(xc + 60, -BEAK_LOW, 300, 200))   # shorter beak on the G's top terminal
    return dilate(X, GROW, 'miter'), dilate(K, GROW, 'miter')


BEAK_LOW = 565                # small cut: the G's beak ends here (y = -565)
SPUR_LOW = 120


def clean(d):
    """Small cut clean-up: drop slivers, then an opening that removes spikes and chips."""
    d = drop_fragments(gk.simplify(d), FRAG)
    return gk.simplify(dilate(erode(d, OPEN), OPEN))


def drop_fragments(d, minarea):
    keep = [c for c in components(d) if abs(gk.area(c)) >= minarea]
    return gk.union(*keep) if len(keep) > 1 else (keep[0] if keep else '')


# ------------------------------------------------------------------ wordmark

SURNAME = {'latin': 'KERAMIDAS', 'greek': 'ΚΕΡΑΜΙΔΑΣ'}
FIRST = {'latin': 'GIORGOS', 'greek': 'ΓΙΩΡΓΟΣ'}
TRACK = 0.20                  # em, surname
# optical kerning by eye at 0.20 em, px at size 1000, extra space after glyph i
KERN = {
    #          K-E   E-R   R-A   A-M   M-I   I-D   D-A   A-S
    'latin': {0: -15, 1: -15, 2: 4, 3: -42, 4: -10, 5: 8, 6: -45, 7: -8},
    #          Κ-Ε   Ε-Ρ   Ρ-Α   Α-Μ   Μ-Ι   Ι-Δ   Δ-Α   Α-Σ
    'greek': {0: -10, 1: -15, 2: -160, 3: -42, 4: -10, 5: -20, 6: -45, 7: -32},
}
FIRST_TRACK = 0.45
FIRST_KERN = {             # at size 1000, by eye at 1200 px wide
    #          G-I   I-O  O-R  R-G   G-O  O-S
    'latin': {0: -25, 1: 10, 2: 10, 3: -15, 4: 0, 5: -20},
    #          Γ-Ι   Ι-Ω  Ω-Ρ  Ρ-Γ   Γ-Ο   Ο-Σ
    'greek': {0: -70, 1: 12, 2: 15, 3: -20, 4: -95, 5: -35},
}
FIRST_CAP_RATIO = 0.40        # first-name cap height / surname cap height
FIRST_WGHT = 600
FIRST_GAP = 0.32             # gap first name -> surname, in surname cap heights


def surname(script):
    return gk.text(SURNAME[script], DIDOT, U, tracking=TRACK, adjust=KERN[script])['d']


def firstname(script, cap_target):
    m = gk.font_metrics(SANS, U, {'wght': FIRST_WGHT})
    size = U * cap_target / m['cap_height']
    return gk.text(FIRST[script], SANS, size, tracking=FIRST_TRACK, variations={'wght': FIRST_WGHT},
                   adjust={k: v * size / U for k, v in FIRST_KERN[script].items()})['d']


def centre_over(top, base, gap):
    """Centre `top` horizontally on `base`, its bottom `gap` above base's top."""
    t, b = bb(top), bb(base)
    return gk.translate(top, (b[0] + b[2]) / 2 - (t[0] + t[2]) / 2, b[1] - gap - t[3])


HEADER_GROW = 7               # header cut: surname hairlines +14 u, for the 26-38 px site header
RULE = 24                     # stacked: gold hairline rule thickness (u)


def primary(script, header=False):
    s = surname(script)
    if header:
        s = dilate(s, HEADER_GROW, 'miter')
    cap = -bb(s)[1]
    f = firstname(script, cap * FIRST_CAP_RATIO)
    f = centre_over(f, s, cap * FIRST_GAP)
    return [(s, ESP), (f, ESP)]


def stacked(script):
    layers = primary(script)
    word = gk.union(*[d for d, _ in layers])
    w = bb(word)
    cap = -bb(layers[0][0])[1]
    m, _ = monogram(script)
    mb = bb(m)
    sc = (cap * 2.6) / (mb[3] - mb[1])
    m = gk.scale(m, sc)
    m = centre_over(m, word, cap * 0.85)
    # one gold detail: a hairline rule across the surname's width, broken by the first name
    f = bb(layers[1][0])
    yc, gap = (f[1] + f[3]) / 2, (f[3] - f[1]) * 1.1
    s = bb(layers[0][0])
    rule = gk.union(gk.rect(s[0], yc - RULE / 2, f[0] - gap - s[0], RULE),
                    gk.rect(f[2] + gap, yc - RULE / 2, s[2] - f[2] - gap, RULE))
    return [(m, ESP)] + layers + [(rule, GOLD)]


# ------------------------------------------------------------------ outputs

CONCEPT = {
    'key': 'c1-maison',
    'name': 'Maison',
    'idea_el': ('Τα δύο αρχικά πλέκονται σαν ραφή: το ψηλό Κ του επωνύμου περνά μέσα από το αρχικό του '
                'ονόματος, μία φορά από πάνω και μία από κάτω. Η εναλλαγή λεπτής και χοντρής γραμμής θυμίζει '
                'διακριτικά πινελιά, και το επώνυμο γράφεται σε κλασικά, αραιά κεφαλαία, όπως στις ετικέτες '
                'των οίκων μόδας.'),
    'fonts': [
        {'family': 'GFS Didot', 'settings': 'Regular; surname tracking 0.20 em with optical kerning per pair; '
                                            'monogram K/Κ at 1.46x the initial', 'license': 'OFL'},
        {'family': 'Manrope', 'settings': 'wght 600, tracking 0.45 em, cap height 40% of the surname, kerned per '
                                          'pair; first name above the surname', 'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': GOLD},
    'construction': (
        'Wordmark: GFS Didot Regular capitals, tracking 0.20 em, kerned by eye pair by pair at 1300 px and checked '
        'blurred (units/1000: K-E -15, E-R -15, A-M -42, M-I -10, D-A -45; Ε-Ρ -15, Ρ-Α -160, Μ-Ι -10, Ι-Δ -20, '
        'Δ-Α -45, Α-Σ -32); the first name in Manrope 600 at 40% of the surname cap height, 0.45 em, centred above, '
        'gap 0.32 cap (about 6 px first name, 15 px surname cap in the 26 px mobile header). primary-*-header.svg: '
        'the same lock-up with the surname grown 7 u (hairlines about 1 px at 26 px) for the site header. '
        'Monogram, one geometry for both scripts: the K/Κ at 1.46x is centred on the initial (about 155 u above '
        'and below) and its stem passes through the initial\'s horizontal; 24 u gaps are cut from the letter '
        'underneath. Latin: K stem over the G\'s top arc, under the G\'s jaw (lengthened 30 u past the stem) and '
        'over the bowl: over-under-over. Greek: the Γ\'s arm (31 to 47 u) is lengthened so it runs under the Κ '
        'stem and over the Κ\'s upper diagonal, ending in the Γ\'s full beak (about 190 u) in the Κ\'s upper '
        'notch: under-over; the Γ sits 25 u below centre so the arm crosses the straight part of the diagonal. '
        'Small cut (-small.svg, 16-32 px): K serifs 15% shorter, every stroke grown 16 u with sharp corners '
        '(hairlines about 1 px at 16 px), gaps 40 u, the G\'s beak shortened, the Κ diagonal stub under its top '
        'serif removed, pieces under 4000 u2 dropped and a 12 u opening that removes spikes and chips. Stacked: '
        'monogram above the lock-up and the one gold detail, a 24 u champagne hairline rule broken by the first '
        'name. Marks and headers are espresso only.'),
    'weaknesses': [
        'At a real 16 px both marks are recognisable monograms (a G/Γ shape with a big K) but the over-under gaps '
        'close to grey; the weave itself only shows from about 24-32 px.',
        'Greek: the Γ\'s arm is about twice a normal Γ arm so it can reach the Κ\'s diagonal; the Κ stem covers '
        'its middle, but side by side the Greek mark is wider (about 1.37:1) than the Latin (1.15:1), so it '
        'looks slightly smaller in a square avatar.',
        'Greek at 16 px: the Κ\'s top serifs and the Γ\'s arm, 50-80 u apart, merge into one grey band at the '
        'top of the mark.',
        'The wordmark itself is restrained typography (didone + spaced sans); the design content sits in the '
        'monogram, the kerning and the stacked gold rule, which a client who rejected "just the name in a font" '
        'may still find quiet in the header.',
        'The surname cap is about 15 px in the 26 px mobile header (the first name now takes a larger share); a '
        'surname-only header would give 26 px if the client prefers.',
    ],
}


def write_all():
    out = {}
    for sc in ('latin', 'greek'):
        p = primary(sc)
        gk.write(os.path.join(HERE, f'primary-{sc}.svg'), gk.svg(p, pad=0))
        gk.write(os.path.join(HERE, f'primary-{sc}-header.svg'), gk.svg(primary(sc, header=True), pad=0))
        m, log = monogram(sc)
        gk.write(os.path.join(HERE, f'monogram-{sc}.svg'), gk.square_svg([(m, ESP)], 0.04))
        ms, logs = monogram(sc, small=True)
        gk.write(os.path.join(HERE, f'monogram-{sc}-small.svg'), gk.square_svg([(ms, ESP)], 0.04))
        st = stacked(sc)
        gk.write(os.path.join(HERE, f'stacked-{sc}.svg'), gk.svg(st, pad=0))
        pb = bb(gk.union(*[d for d, _ in p]))
        fb = bb(p[1][0])
        out[sc] = {'crossings': log, 'crossings_small': logs, 'primary_aspect': round((pb[2] - pb[0]) / (pb[3] - pb[1]), 2),
                   'first_cap_px_at_26': round(26 * (fb[3] - fb[1]) / (pb[3] - pb[1]), 2),
                   'surname_cap_px_at_26': round(26 * -bb(p[0][0])[1] / (pb[3] - pb[1]), 2)}
    with open(os.path.join(HERE, 'concept.json'), 'w', encoding='utf-8') as fh:
        json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    print(json.dumps(out, ensure_ascii=False))


if __name__ == '__main__':
    write_all()
