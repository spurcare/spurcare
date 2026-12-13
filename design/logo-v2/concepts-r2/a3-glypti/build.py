#!/usr/bin/env python3
"""a3-glypti «Αγκαλιά · Γλυπτή»: a heavy first letter wraps around the K like a wrap coat around
the body, with one even channel between them.

Construction (unit: mark height S = 100):
- The block: a rounded square (corner radius R). The first letter is a heavy band (stroke W) along
  its inside: G = the whole ring; Γ = its shoulder (top-left corner, top bar and stem).
- The K stands inside. Its arm leaves through the block's top-right corner and stops on the block's
  outline, so the silhouette stays one rounded square. The G's (and the Γ's) top bar is cut on the
  bias, parallel to the arm, one channel c away: the same top half in both scripts.
- Latin only: the G's bar is a plain rectangle that runs in from the right side and ends in a vertical
  face, placed so both its corners sit exactly one channel c from the K's arm and leg.
- Greek only: the Γ's inner corner is crisp (radius below c), so the Κ's stem gets a square top.
- In both, the K's leg ends in a square cut perpendicular to the leg, tangent to the corner curve.
- The K is drawn first as a full letter and then cut back by the first letter grown by c:
  K = K_raw within the block, minus (first letter dilated by c). So the channel is even everywhere
  by construction, and the Latin K's stem takes the G's inner curve.
All geometry lives here; run `python3 build.py` to regenerate every SVG.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
BIG = 400.0


def f(v):
    return gk._fmt(v)


# ------------------------------------------------------------------ primitives

def rrect(x0, y0, x1, y1, r=(0, 0, 0, 0)):
    """Rounded rectangle with true circular arcs, radii (tl, tr, br, bl)."""
    tl, tr, br, bl = r
    d = f'M{f(x0 + tl)} {f(y0)}H{f(x1 - tr)}'
    if tr:
        d += f'A{f(tr)} {f(tr)} 0 0 1 {f(x1)} {f(y0 + tr)}'
    d += f'V{f(y1 - br)}'
    if br:
        d += f'A{f(br)} {f(br)} 0 0 1 {f(x1 - br)} {f(y1)}'
    d += f'H{f(x0 + bl)}'
    if bl:
        d += f'A{f(bl)} {f(bl)} 0 0 1 {f(x0)} {f(y1 - bl)}'
    d += f'V{f(y0 + tl)}'
    if tl:
        d += f'A{f(tl)} {f(tl)} 0 0 1 {f(x0 + tl)} {f(y0)}'
    return d + 'Z'


def U(deg_up):
    a = math.radians(deg_up)
    return (math.cos(a), -math.sin(a))


def band(p, u, w, side=+1):
    """Infinite band: one edge is the line through p along u; it extends w to the left-hand normal
    (side=+1, n = (u.y, -u.x)) or the right-hand normal (side=-1)."""
    n = (u[1], -u[0]) if side > 0 else (-u[1], u[0])
    a = (p[0] - BIG * u[0], p[1] - BIG * u[1])
    b = (p[0] + BIG * u[0], p[1] + BIG * u[1])
    return gk.polygon([a, b, (b[0] + w * n[0], b[1] + w * n[1]), (a[0] + w * n[0], a[1] + w * n[1])])


def halfplane(p, u, side=+1):
    return band(p, u, BIG, side)


def dilate(d, r):
    return gk.union(d, gk.stroke(d, 2 * r, 'round', 'round'))


def erode(d, r):
    return gk.subtract(d, gk.stroke(d, 2 * r, 'round', 'round'))


# ------------------------------------------------------------------ the K

def kgeom(x0, ws, wd, q, vy, arm, leg):
    """K whose notch apex Q sits q right of the stem's right edge at height vy; the arm's lower edge
    and the leg's upper edge both pass through Q (arm `arm` degrees above, leg `leg` below horizontal)."""
    Q = (x0 + ws + q, vy)
    ua, ul = U(arm), U(-leg)
    return dict(x0=x0, ws=ws, wd=wd, Q=Q, ua=ua, ul=ul, na=(ua[1], -ua[0]), nl=(-ul[1], ul[0]))


def k_raw(k, arm_right=None):
    x0, ws, wd, Q = k['x0'], k['ws'], k['wd'], k['Q']
    stem = gk.rect(x0, -BIG, ws, 2 * BIG)
    arm = gk.intersect(band(Q, k['ua'], wd, +1), gk.rect(x0, -BIG, (arm_right or BIG) - x0, 2 * BIG))
    leg = gk.intersect(band(Q, k['ul'], wd, -1), gk.rect(x0, -BIG, BIG, 2 * BIG))
    return gk.union(stem, arm, leg)


def bias_cut(k, c, xmin):
    """Everything on the arm's side of the line parallel to the arm's upper edge, pushed c further out
    (right of xmin, so the letter's stem is never touched)."""
    Q, ua, na, wd = k['Q'], k['ua'], k['na'], k['wd']
    P = (Q[0] + (wd + c) * na[0], Q[1] + (wd + c) * na[1])
    return gk.intersect(halfplane(P, ua, -1), gk.rect(xmin, -BIG, BIG, 2 * BIG))


# ------------------------------------------------------------------ monograms

# Unit: mark height 100. W = stroke of the first letter (17 %; its horizontals Wh = 0.92 W), c = the channel (8 %), R = the block's
# corner radius, ws/wd = the K's stem and diagonal weights, q = the K's notch apex right of the stem,
# vk = the K's vertex as a fraction of its height, arm/leg = angles, bar = the G's bar.
MARK = dict(S=100, W=17, Wh=15.6, c=8, R=36, ws=15, wd=13, q=4, vk=0.53, arm=42, leg=40, bar=15)
# optical cut for 16-32 px: heavier strokes and a wider channel so it stays open at 1.6 px
SMALL = dict(MARK, W=18, Wh=16.6, c=11, wd=13.5, q=6, bar=13, vk=0.5)
# Greek: crisp inner Γ corner (ri < c), the Κ's vertex a touch higher so its arm leaves the corner
# close to where the Latin's does, and the leg's square toe cut tangent to the Latin's corner radius R
GREEK = dict(MARK, vk=0.48, ri=5, toe=True)
GREEK_SMALL = dict(SMALL, vk=0.46, ri=5, toe=True)


def bar_face_x(k, c, yb, bar):
    """x of the G bar's vertical end face: the point where the bar's top and bottom edges each sit exactly
    one channel c from the K's arm and leg (the bar stays a clean rectangle; the channel opens only at the
    notch's apex)."""
    Q, ua, ul, na, nl = k['Q'], k['ua'], k['ul'], k['na'], k['nl']
    PA = (Q[0] - c * na[0], Q[1] - c * na[1])
    PL = (Q[0] - c * nl[0], Q[1] - c * nl[1])
    xa = PA[0] + (yb - PA[1]) / ua[1] * ua[0]
    xl = PL[0] + (yb + bar - PL[1]) / ul[1] * ul[0]
    return max(xa, xl)


def mono_latin(S=100, W=17, Wh=None, c=8, R=36, ws=15, wd=13, q=4, vk=0.53, arm=42, leg=40, bar=15,
               toe=True, parts=False):
    Wh = W if Wh is None else Wh          # horizontals a touch lighter than verticals (optical)
    block = rrect(0, 0, S, S, (R, R, R, R))
    inner = rrect(W, Wh, S - W, S - Wh, (R - W,) * 4)
    ring = gk.subtract(block, inner)
    x0 = W + c
    vy = (Wh + c) + vk * (S - 2 * Wh - 2 * c)
    k = kgeom(x0, ws, wd, q, vy, arm, leg)
    xs = x0 + ws
    yb = vy - bar / 2
    # the bar: a plain rectangle that ends in a vertical face, one channel from the arm and the leg
    jaw = gk.intersect(gk.rect(bar_face_x(k, c, yb, bar), yb, S, bar), block)
    G = gk.subtract(ring, gk.intersect(bias_cut(k, c, xs), gk.rect(-1, -BIG, BIG, BIG + yb)))
    G = gk.union(G, jaw)
    K = gk.subtract(gk.intersect(k_raw(k), block), dilate(G, c))
    if toe:
        # the leg ends in a square cut, perpendicular to the leg and tangent to the G's inner curve
        # (grown by the channel), so the foot is a deliberate terminal and not a bite out of the curve
        ri = R - W - c
        C = (S - R, S - Wh - (R - W))
        ul = k['ul']
        T = (C[0] + ri * ul[0], C[1] + ri * ul[1])
        K = gk.subtract(K, halfplane(T, (-ul[1], ul[0]), +1))
    if parts:
        return G, K
    return gk.union(G, K)


def mono_greek(S=100, W=17, Wh=None, c=8, R=36, ws=15, wd=13, q=4, vk=0.53, arm=42, leg=40, bar=15,
               ri=5, br=None, toe=False, parts=False):
    """Same block, same outer shoulder, same bias cut and the same K angles as the Latin; the Κ stands on
    the baseline, so it is taller. The Γ's inner corner is crisp (ri, smaller than the channel), as in
    every Greek sans, so the Γ never reads as a lower-case r and the Κ's stem gets a square top.
    Bottom-right corner: with toe=True the Κ's leg ends in the Latin's square cut, tangent to a corner of
    radius br (default R), so both silhouettes soften that corner the same way; with toe=False the block
    corner itself is rounded to br. Only the Γ's foot stays square."""
    br = R if br is None else br
    block = rrect(0, 0, S, S, (R, R, 0 if toe else br, 0))
    shoulder = rrect(0, 0, S + BIG, S + BIG, (R, 0, 0, 0))
    Wh = W if Wh is None else Wh
    inner = rrect(W, Wh, S + BIG, S + BIG, (ri, 0, 0, 0))
    gam = gk.intersect(gk.subtract(shoulder, inner), block)
    x0 = W + c
    vy = (Wh + c) + vk * (S - Wh - c)
    k = kgeom(x0, ws, wd, q, vy, arm, leg)
    gam = gk.subtract(gam, bias_cut(k, c, x0 + ws))
    K = gk.subtract(gk.intersect(k_raw(k), block), dilate(gam, c))
    if toe:
        # as in the Latin: the leg ends in a square cut, perpendicular to the leg and tangent to the
        # block's rounded bottom-right corner
        C = (S - br, S - br)
        ul = k['ul']
        T = (C[0] + br * ul[0], C[1] + br * ul[1])
        K = gk.subtract(K, halfplane(T, (-ul[1], ul[0]), +1))
    if parts:
        return gam, K
    return gk.union(gam, K)


# ------------------------------------------------------------------ wordmark

WM = dict(font='Syne', var={'wght': 700}, tracking=0.14)
FN = dict(font='Syne', var={'wght': 600}, tracking=0.42)
# optical kerning, units of 1/100 cap, index = glyph before the gap (judged at cap 100, then at 38/26 px)
KERN = {
    'KERAMIDAS': {0: -4, 1: -8, 2: -3, 3: -6, 4: -3, 5: -3, 6: 0, 7: -2},
    'ΚΕΡΑΜΙΔΑΣ': {0: -4, 1: -8, 2: -5, 3: -6, 4: -4, 5: -6, 6: -2, 7: -9},
}
# desktop header: the surname a little over half the mark's height, Syne 700 so its stem holds up
# beside the mark, and a wide gap so the mark reads as an emblem, not as typed initials
LOCK = dict(H=100, cap=55.5, gap=44)
# 26 px mobile header: the sturdier small-cut mark (wider channel); the cap stays at 13 px, the gap opens
# and the width comes back from the tracking, so the logo still fits the 190 px slot (≤ 7.3:1)
COMPACT = dict(H=100, cap=50, gap=36, tracking=0.13)


def word(s, cap, font='Syne', var=None, tracking=0.14, kern=None):
    """Outlined text with its left ink edge at x=0 and the baseline at y=0. kern: {index: units of
    1/100 cap} added after glyph `index`."""
    m = gk.font_metrics(font, 100, var)
    size = cap * 100 / m['cap_height']
    adj = {i: v * cap / 100 for i, v in (kern or {}).items()}
    t = gk.text(s, font, size, tracking=tracking, variations=var, adjust=adj)
    return gk.translate(t['d'], -t['bbox'][0], 0), t['bbox'][2] - t['bbox'][0]


def surname(s, cap, tracking=None):
    wm = dict(WM) if tracking is None else dict(WM, tracking=tracking)
    return word(s, cap, kern=KERN.get(s), **wm)


def lockup(mono, sur, H=100, cap=50, gap=30, tracking=None):
    """Horizontal header lock-up: the monogram, then the surname with its cap height centred on it."""
    d, _ = surname(sur, cap, tracking)
    b = gk.bbox(mono)
    s = H / (b[3] - b[1])
    m = gk.scale(gk.translate(mono, -b[0], -b[1]), s)
    d = gk.translate(d, (b[2] - b[0]) * s + gap, H / 2 + cap / 2)
    return [(m, ESP), (d, ESP)]


def stacked(mono, sur, first, H=140, cap=40, fcap=14, g1=38, g2=18, nudge=0.0):
    """Label / packaging version: monogram, surname, first name small in berry. nudge: optical shift of the
    mark to the right, as a fraction of its width (the Greek mark's mass sits on its left)."""
    d, wd = surname(sur, cap)
    fd, fw = word(first, fcap, **FN)
    b = gk.bbox(mono)
    s = H / (b[3] - b[1])
    mw = (b[2] - b[0]) * s
    m = gk.translate(gk.scale(gk.translate(mono, -b[0], -b[1]), s), wd / 2 - mw / 2 + nudge * mw, 0)
    d = gk.translate(d, 0, H + g1 + cap)
    fd = gk.translate(fd, wd / 2 - fw / 2, H + g1 + cap + g2 + fcap)
    return [(m, ESP), (d, ESP), (fd, BERRY)]


CONCEPT = {
    'key': 'a3-glypti',
    'name': 'Αγκαλιά · Γλυπτή',
    'idea_el': ('Ένα βαρύ, γλυπτό G (ή Γ) τυλίγει το Κ σαν παλτό που κλείνει γύρω από το σώμα, με ένα '
                'ίσιο κανάλι ανάμεσά τους· το χέρι του Κ βγαίνει από τη γωνία και η άκρη του πρώτου '
                'γράμματος κόβεται λοξά, παράλληλα με αυτό. Μένει καθαρό από το μικρό εικονίδιο της '
                'καρτέλας ως την ταμπέλα.'),
    'fonts': [
        {'family': 'Syne', 'settings': 'wght 700, tracking 0.14 em (desktop lock-up) / 0.13 em (26 px compact), '
                                       'optical kerning per pair (surname)', 'license': 'OFL'},
        {'family': 'Syne', 'settings': 'wght 600, tracking 0.42 em (first name, stacked version only)',
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': (
        'Unit: mark height 100. Latin: a rounded square (R 36) is the block; the G is its inner band, '
        'stroke 17 (horizontals 15.6 for optical balance). The K stands inside: stem 15, arm and leg 13, '
        'vertex at 53 % of the inner height. The K is drawn whole and then cut back by the G grown by '
        'the channel c = 8, so the gap between the letters is the same everywhere. The K\'s arm leaves '
        'through the top-right corner and ends on the block\'s outline; the G\'s top bar is cut on the '
        'bias, parallel to the arm, one channel away (the one diagonal signature). The G\'s bar (15) is a '
        'plain rectangle that runs in from the right and ends in a vertical face placed so that both its '
        'corners sit exactly one channel from the K\'s arm and leg. The K\'s leg ends in a square cut, '
        'perpendicular to the leg and tangent to the G\'s inner curve grown by the channel. '
        'Greek: the same block and outer shoulder (R 36), the same bias cut and the same K angles. The Γ\'s '
        'inner corner is crisp (radius 5, smaller than the channel), so the Κ\'s stem gets a square top; '
        'the Κ stands on the baseline (vertex at 48 %, a touch higher, so its arm leaves the corner close to '
        'where the Latin\'s does), '
        'and its leg ends in the same square cut, tangent to an R 36 corner, so the bottom-right of both '
        'silhouettes is softened the same way; only the Γ\'s foot is square. A -small cut for 16-32 px '
        'opens the channel to 11 and thickens the strokes (W 18). Lock-up (desktop): surname in Syne 700, '
        'cap 0.555 of the mark, gap 0.44, ratio about 8:1. Compact (26 px): the -small mark, cap 0.5 '
        '(13 px), gap 0.36, tracking 0.13 em, ratio 7.1-7.3:1. Pair-by-pair optical kerning '
        '(K-E, E-R, R-A, A-M, I-D, D-A, A-S; Ρ-Α, Α-Μ, Δ-Α, Α-Σ). Stacked Greek: the mark is shifted '
        '2.5 % of its width to the right for optical centring.'
    ),
    'weaknesses': [
        'A heavy rounded square with a parallel diagonal can still lean sporty or 1970s rather than couture. '
        'The arrow-tipped bar is gone, which removes most of that; the premium feel rests on the espresso '
        'colour, the restraint and the wide, calm Syne wordmark.',
        'Latin and Greek share the top half and the K anatomy (arm exit, toe cut, channel), but not the '
        'bottom half: the G is a closed ring, the Γ stands open on a square foot, and the Greek Κ is taller '
        '(about 76 % of the mark against 53 % in the Latin). One family, not one shape.',
        'In the Latin mark the K is only about half the mark\'s height (42 % in the -small cut), so at 16 px '
        'the G dominates and the K reads by its stem and notch.',
        'In the header the mark\'s K still sits next to the surname\'s K (GK KERAMIDAS / ΓΚ ΚΕΡΑΜΙΔΑΣ). The '
        'wider gap makes the mark read as an emblem rather than initials, but the double K remains.',
        'The mark is still heavier than the wordmark (stroke 17 % of its height against a Syne 700 stem of '
        'about 11 %); at 38 px the emblem leads. Syne above 700 widens sharply, so the word cannot get much '
        'heavier without breaking the 9:1 header ratio.',
        'The bias-cut terminals are acute and will fill in slightly in embroidery or very small print.',
        'The surname letters are stock Syne 700, kerned by hand but not redrawn.',
        'No cold-read test with real people yet; GK and ΓΚ reading was judged by eye only. A 5-second test '
        'with 3-4 Greek speakers (32 px marks and the 26 px header) is still to do.',
    ],
}


def main():
    ml, mg = mono_latin(**MARK), mono_greek(**GREEK)
    sl, sg = mono_latin(**SMALL), mono_greek(**GREEK_SMALL)
    gk.write(f'{OUT}/monogram-latin.svg', gk.square_svg([(ml, ESP)], pad_ratio=0.04))
    gk.write(f'{OUT}/monogram-greek.svg', gk.square_svg([(mg, ESP)], pad_ratio=0.04))
    gk.write(f'{OUT}/monogram-latin-small.svg', gk.square_svg([(sl, ESP)], pad_ratio=0.02))
    gk.write(f'{OUT}/monogram-greek-small.svg', gk.square_svg([(sg, ESP)], pad_ratio=0.02))
    gk.write(f'{OUT}/primary-latin.svg', gk.svg(lockup(ml, 'KERAMIDAS', **LOCK)))
    gk.write(f'{OUT}/primary-greek.svg', gk.svg(lockup(mg, 'ΚΕΡΑΜΙΔΑΣ', **LOCK)))
    gk.write(f'{OUT}/stacked-latin.svg', gk.svg(stacked(ml, 'KERAMIDAS', 'GIORGOS')))
    gk.write(f'{OUT}/stacked-greek.svg', gk.svg(stacked(mg, 'ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ', nudge=0.025)))
    gk.write(f'{OUT}/header-compact-latin.svg', gk.svg(lockup(sl, 'KERAMIDAS', **COMPACT)))
    gk.write(f'{OUT}/header-compact-greek.svg', gk.svg(lockup(sg, 'ΚΕΡΑΜΙΔΑΣ', **COMPACT)))
    with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
        json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
        fh.write('\n')


if __name__ == '__main__':
    main()
