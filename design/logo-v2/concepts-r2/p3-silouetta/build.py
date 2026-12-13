#!/usr/bin/env python3
"""p3-silouetta «Πινελιά · Σιλουέτα»: the first letter is the solid shape, the K is cut out of it.

One rulebook for both scripts (round 4):
  * the same drawn K is cut out of the first letter: cap 107, one stroke 17.5, the arm at 50 deg leaving the stem at
    0.46 of the cap, the leg a brush-tip stroke (it swells gently, holds, then narrows over its last 40% into a fine
    round tip; the -small files keep a fuller tip for 16-32 px);
  * the K's cap line is the letter's opening line: the G's upper terminal and the Γ's arm sit on it, so the K hangs
    from it;
  * the two seals of the Πινελιά direction, each opened into its first letter by straight cuts: the Latin G is the
    disc (R 100); the Greek Γ is the square round that disc (side 200) with its three outer corners softly rounded
    (radius 36), so the two are one family (a circle and the soft square that holds it);
  * Latin: the G's mouth is the K's arm opened up (from the cap line down two strokes, right of the arm), its flat
    floor is the G's bar, its terminal ends in a vertical cut at x=55;
  * Greek: a clean Γ. The stem's inner edge runs straight from the arm's underside to the foot; the K's arm ends flat
    against the arm's underside inside the solid (no step, no opening);
  * the brush leg never leaves: its round tip stays at least 14 units (0.8 stroke) clear of every edge.
Wordmark: Inter Tight 400, spaced capitals (+0.23 em) kerned by eye; the K / Κ leg is the same brush stroke, laid on
the font's own leg angle. Header: a horizontal lock-up of the mark and the surname.

All geometry lives here: `python3 build.py` regenerates every SVG and concept.json."""
import json, math, os, sys
sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk

HERE = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
F = gk._fmt
def P(x, y): return f"{F(x)} {F(y)}"
def _u(dx, dy):
    l = math.hypot(dx, dy); return dx / l, dy / l

# ------------------------------------------------------------------ the brush-tip stroke

def brush_fine(S, T, w0, wm, tm=0.60, r=3.5, back=0.0, kin=0.48, ha=0.45, hb=0.36, af=1.4, ts=None):
    """The regular brush-tip stroke, S (spine start) -> T (front of the round tip), clean cubics, mirror-symmetric.
    Width w0 at S (kept `back` units behind S, hidden in the junction), swelling gently to wm at tm of the length,
    then narrowing over the rest (one smooth convex cubic per side, tangent to the spine at the swell) into a fine
    round tip of radius r. The sides meet the tip at af x their chord angle; ha / hb are the handle lengths at the
    swell and at the tip, as fractions of the chord. ts: the swell is reached at ts and held (straight, parallel
    sides) to tm, so the sides stay calm until the taper."""
    ux, uy = _u(T[0] - S[0], T[1] - S[1]); nx, ny = uy, -ux
    L = math.hypot(T[0] - S[0], T[1] - S[1])
    def g(s, o): return (S[0] + ux * s + nx * o, S[1] + uy * s + ny * o)
    p1 = (tm * L, wm / 2)
    a = 0.2
    for _ in range(30):
        p2 = (L - r + r * math.sin(a), r * math.cos(a))
        a = af * math.atan2(p1[1] - p2[1], p2[0] - p1[0])
    p2 = (L - r + r * math.sin(a), r * math.cos(a))
    ch = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    c3 = (p1[0] + ha * ch, p1[1])
    c4 = (p2[0] - hb * ch * math.cos(a), p2[1] + hb * ch * math.sin(a))
    kk = 4.0 / 3.0 * math.tan((math.pi / 2 - a) / 4) * r
    c5 = (p2[0] + kk * math.cos(a), p2[1] - kk * math.sin(a))
    fr, c6 = (L, 0.0), (L, kk)
    a0, a1 = (-back, w0 / 2), (0.0, w0 / 2)
    ps = (L * (tm if ts is None else ts), wm / 2)            # where the swell is reached (held to p1)
    beta = math.atan2(wm / 2 - w0 / 2, ps[0])
    dd = math.hypot(ps[0] - a1[0], ps[1] - a1[1]) * kin
    c1 = (a1[0] + dd * math.cos(beta), a1[1] + dd * math.sin(beta))
    c2 = (ps[0] - dd, ps[1])
    m = lambda p: (p[0], -p[1])
    pts = lambda *ps: ' '.join(P(*g(*p)) for p in ps)
    return (f"M{pts(a0)}L{pts(a1)}C{pts(c1, c2, ps)}L{pts(p1)}C{pts(c3, c4, p2)}C{pts(c5, c6, fr)}"
            f"C{pts(m(c6), m(c5), m(p2))}C{pts(m(c4), m(c3), m(p1))}L{pts(m(ps))}C{pts(m(c2), m(c1), m(a1))}"
            f"L{pts(m(a0))}Z")

def brush(S, T, w0, wm, tm=0.14, r=5.7, alpha=14.0, back=0.0, kap=0.2, kin=0.38):
    """The -small files' brush-tip stroke (a fuller tip for 16-32 px), S (centreline start) -> T (front of the
    tip), clean cubics, mirror-symmetric. Width w0 at S (kept `back` units behind S, hidden in the junction), swells
    to wm at tm of the length, then narrows with nearly straight sides (kap: 0.55 convex, 0 straight) into a round
    tip of radius r, met at half-angle alpha."""
    ux, uy = _u(T[0] - S[0], T[1] - S[1]); nx, ny = uy, -ux
    L = math.hypot(T[0] - S[0], T[1] - S[1])
    def g(s, o): return (S[0] + ux * s + nx * o, S[1] + uy * s + ny * o)
    phi = math.radians(90.0 - alpha)
    a0, a1 = (-back, w0 / 2), (0.0, w0 / 2)
    p1 = (tm * L, wm / 2)
    p2 = (L - r + r * math.cos(phi), r * math.sin(phi))
    k = (wm / 2 - p2[1]) / math.cos(phi)
    q = (p2[0] - k * math.sin(phi), wm / 2)
    c3 = (p1[0] + (q[0] - p1[0]) * kap, wm / 2)
    c4 = (p2[0] + (q[0] - p2[0]) * kap, p2[1] + (q[1] - p2[1]) * kap)
    beta = math.atan2(wm / 2 - w0 / 2, tm * L)    # the sides leave the root on a straight, slight flare
    dd = math.hypot(p1[0] - a1[0], p1[1] - a1[1]) * kin
    c1 = (a1[0] + dd * math.cos(beta), a1[1] + dd * math.sin(beta))
    c2 = (p1[0] - dd, p1[1])
    kk = 4.0 / 3.0 * math.tan(phi / 4) * r
    c5 = (p2[0] + kk * math.sin(phi), p2[1] - kk * math.cos(phi))
    fr, c6 = (L, 0.0), (L, kk)
    m = lambda p: (p[0], -p[1])
    pts = lambda *ps: ' '.join(P(*g(*p)) for p in ps)
    return (f"M{pts(a0)}L{pts(a1)}C{pts(c1, c2, p1)}C{pts(c3, c4, p2)}C{pts(c5, c6, fr)}"
            f"C{pts(m(c6), m(c5), m(p2))}C{pts(m(c4), m(c3), m(p1))}C{pts(m(c2), m(c1), m(a1))}L{pts(m(a0))}Z")

# ------------------------------------------------------------------ the K (drawn, not typed)

def build_K(x0, base, h, w, yc=0.46, alpha=50.0, leg=None):
    """A K from three strokes of one width w: stem x0..x0+w from base-h to base; the arm's lower edge leaves the
    stem at the crotch C=(x0+w, base-yc*h) at alpha deg and the arm ends on the cap line; the leg is the brush
    stroke, its lower edge leaving the stem e*h below the crotch and its round tip standing on the baseline, `tip`
    units right of the arm's end on the cap line. Cut out (white) in the monogram."""
    lg = dict(e=0.07, tip=2.0, wm=1.18, tm=0.40, r=0.32, alpha=14.0, kap=0.5)
    lg.update(leg or {})
    top = base - h
    stem = gk.rect(x0, top, w, h)
    C = (x0 + w, base - yc * h)
    a = math.radians(alpha)
    u = (math.cos(a), -math.sin(a)); n = (-math.sin(a), -math.cos(a))
    p0 = (C[0] - u[0] * 40, C[1] - u[1] * 40); p1 = (C[0] + u[0] * 600, C[1] + u[1] * 600)
    armd = gk.polygon([p0, p1, (p1[0] + n[0] * w, p1[1] + n[1] * w), (p0[0] + n[0] * w, p0[1] + n[1] * w)])
    armd = gk.intersect(armd, gk.rect(x0 + 0.5, top, 4000, 4000))
    arm_right = C[0] + (C[1] - top) / math.tan(a)          # the arm's lower edge on the cap line
    E = (x0 + w, C[1] + lg['e'] * h)
    legd, S, T = brush_leg(E, arm_right + lg['tip'], base, w, lg)
    legd = gk.intersect(legd, gk.rect(x0 + 0.5, -2000, 4000, 4000))
    return dict(K=gk.union(stem, armd, legd), stem=stem, arm=armd, leg=legd, C=C, u=u, n=n, w=w, h=h,
                top=top, base=base, arm_right=arm_right, tip=T, S=S, E=E, alpha=alpha, r=lg['r'] * w)

def brush_leg(E, xt, base, w, lg):
    """the brush stroke as a K's leg: its lower edge leaves the stem at E, its round tip stands on the baseline
    with its front at x=xt. -> (d, S, T)"""
    r = lg['r'] * w
    S = E; T = (xt, base)
    for _ in range(10):
        ux, uy = _u(T[0] - S[0], T[1] - S[1])
        T = (xt - r + r * ux, base - r + r * uy)            # the dome's front at x=xt, its bottom on the baseline
        ux, uy = _u(T[0] - S[0], T[1] - S[1])
        S = (E[0] + uy * w / 2, E[1] - ux * w / 2)          # the leg's lower edge passes through E
    if lg.get('fine'):
        d = brush_fine(S, T, w, lg['wm'] * w, tm=lg['tm'], r=r, back=w * 1.5, kin=lg['kin'], ha=lg['ha'],
                       hb=lg['hb'], af=lg['af'], ts=lg.get('ts'))
    else:
        d = brush(S, T, w, lg['wm'] * w, tm=lg['tm'], r=r, alpha=lg['alpha'], back=w * 1.5, kap=lg['kap'],
                  kin=lg.get('kin', 0.38))
    return d, S, T

def brush_leg_at(E, ang, base, w, lg):
    """the same stroke, its spine laid at angle `ang` (radians, y down): the tip's position follows the angle"""
    lo, hi = E[0], E[0] + 4 * abs(base - E[1])
    for _ in range(48):
        xt = (lo + hi) / 2
        d, S, T = brush_leg(E, xt, base, w, lg)
        if math.atan2(T[1] - S[1], T[0] - S[0]) > ang: lo = xt
        else: hi = xt
    return d, S, T

def halfplane(p, d, side=1, big=2000):
    ux, uy = _u(*d)
    nx, ny = uy * side, -ux * side
    a = (p[0] - ux * big, p[1] - uy * big); b = (p[0] + ux * big, p[1] + uy * big)
    return gk.polygon([a, b, (b[0] + nx * big, b[1] + ny * big), (a[0] + nx * big, a[1] + ny * big)])

# ------------------------------------------------------------------ monogram

# The K: cap h, stroke w, crotch at yc of the cap, arm at alpha deg, the brush leg. slot: the Latin opening's
# height under the K's cap line (two strokes). Latin: disc radius R, the K's stem at x0 and baseline base, the
# terminal's vertical end at x_t. Greek: the Γ is cut from the square round the disc (side H = 2R) with its three
# outer corners rounded rc; the K's stem lm right of the Γ's left edge; arm depth D (its underside is the K's cap
# line); the brush tip tip_m clear of the stem's inner edge, which runs straight down to the foot.
# The regular leg: swells gently to 1.10x by 45% of its length, holds to 60%, then narrows over the last 40%
# into a fine round tip (r 0.20 of the stroke).
LEG = dict(fine=True, e=0.07, tip=2.0, wm=1.10, ts=0.45, tm=0.60, r=0.20, kin=0.40, ha=0.55, hb=0.45, af=1.2)
REG = dict(h=107, w=17.5, yc=0.46, alpha=50, slot=35, leg=LEG,
           R=100, x0=-46, base=53.5, x_t=55,
           H=200, lm=27, D=60, tip_m=14, rc=36)
# -small (16-32 px): a heavier stroke (23), the fuller brush (1.12x at 36%, tip r 0.38), more clearance at the tip
SMALL = dict(REG, h=110, w=23, x0=-48, base=55, x_t=52, slot=35, lm=26, D=58, tip_m=17, rc=36,
             leg=dict(e=0.06, tip=4.0, wm=1.12, tm=0.36, r=0.38, alpha=14.0, kap=0.62, kin=0.55))

def K_of(s, x0, base):
    return build_K(x0, base, s['h'], s['w'], s['yc'], s['alpha'], leg=s['leg'])

def opening(k, slot, far=600):
    """the letter's opening: from the K's cap line down `slot`, everything right of the K's arm (right of the arm's
    upper edge and of the stem), out to the open. The K's arm opens into it."""
    C, u, n, w = k['C'], k['u'], k['n'], k['w']
    up = (C[0] + n[0] * w, C[1] + n[1] * w)
    return gk.intersect(gk.rect(C[0] - 0.01, k['top'], far, slot), halfplane(up, u, -1))

def latin(s):
    R = s['R']
    k = K_of(s, s['x0'], s['base'])
    beyond = gk.rect(s['x_t'], -2 * R, 2 * R, 2 * R + k['top'])       # past the terminal's end, above the cap line
    shape = gk.subtract(gk.ellipse(0, 0, R), gk.union(opening(k, s['slot']), beyond))   # the G, K filled in
    return gk.subtract(shape, k['K']), dict(k=k, shape=shape, bar=k['top'] + s['slot'],
                                            term=math.sqrt(R * R - s['x_t'] ** 2) + k['top'])

def round_corners(d, box, corners, r):
    """round the named corners ('tl', 'tr', 'bl', 'br') of the box (x0, y0, x1, y1) of d with radius r"""
    x0, y0, x1, y1 = box
    for c in corners:
        cx = x0 if c[1] == 'l' else x1 - r
        cy = y0 if c[0] == 't' else y1 - r
        ox = x0 + r if c[1] == 'l' else x1 - r
        oy = y0 + r if c[0] == 't' else y1 - r
        d = gk.subtract(d, gk.subtract(gk.rect(cx, cy, r, r), gk.ellipse(ox, oy, r)))
    return d

def greek(s):
    """the Γ: the square round the Latin disc (side H), its three outer corners rounded rc, the space under the arm
    cut away by two straight cuts (the stem's inner edge, straight from the arm's underside to the foot, and the
    arm's underside). The K hangs from the arm's underside: its arm ends flat against it, inside the solid."""
    x_l = top = -s['H'] / 2
    x_e, foot = x_l + s['H'], top + s['H']
    k = K_of(s, x_l + s['lm'], top + s['D'] + s['h'])
    xr = gk.bbox(k['leg'])[2] + s['tip_m']                               # the stem's inner edge
    seal = round_corners(gk.rect(x_l, top, s['H'], s['H']), (x_l, top, x_e, foot), ('tl', 'tr', 'bl'), s['rc'])
    shape = gk.subtract(seal, gk.rect(xr, top + s['D'], x_e - xr + 1, foot - top - s['D'] + 1))
    return gk.subtract(shape, k['K']), dict(k=k, shape=shape, xr=xr, xe=x_e, stem=xr - x_l)

def clearance(part, shape, hi=40.0):
    """the least solid between `part` (a piece of the cut) and the outside of `shape` (the letter, K filled in)"""
    lo = 0.0
    for _ in range(16):
        m = (lo + hi) / 2
        grown = gk.union(part, gk.stroke(part, 2 * m, cap='round', join='round'))
        out = gk.subtract(grown, shape)
        if out and gk.area(out) > 0.02: hi = m
        else: lo = m
    return lo

def _runs(d, y, x0, x1):
    """ink runs of d on the line y between x0 and x1, left to right -> list of (a, b)"""
    sl = gk.intersect(d, gk.rect(x0, y, x1 - x0, 0.25))
    if not sl: return []
    out = []
    for part in ('M' + p for p in sl.split('M') if p.strip()):
        b = gk.bbox(part); out.append((b[0], b[2]))
    return sorted(out)

def optical_cx(d, step=1.0):
    """halfway between the ink box's centre and the ink's centroid (the Γ is heavy on its stem side)"""
    b = gk.bbox(d); A = X = 0.0
    y = b[1] + step / 2
    while y < b[3]:
        for a, c in _runs(d, y, b[0] - 1, b[2] + 1):
            A += c - a; X += (a + c) / 2 * (c - a)
        y += step
    return ((b[0] + b[2]) / 2 + X / A) / 2

def mark_cx(script, d):
    return optical_cx(d) if script == 'greek' else (gk.bbox(d)[0] + gk.bbox(d)[2]) / 2

def monogram_svg(script, d, pad_ratio=0.04):
    """square viewBox (as gk.square_svg), centred optically across for the Γ"""
    b = gk.bbox(d)
    side = max(b[2] - b[0], b[3] - b[1]) * (1 + 2 * pad_ratio)
    pad = side * pad_ratio / (1 + 2 * pad_ratio)
    cx = min(max(mark_cx(script, d), b[2] + pad / 2 - side / 2), b[0] - pad / 2 + side / 2)   # keep half the pad
    cy = (b[1] + b[3]) / 2
    return gk.svg([(d, BERRY)], (cx - side / 2, cy - side / 2, side, side))

# ------------------------------------------------------------------ wordmark

WM = dict(font='Inter Tight', wght=400, track=0.23,
          first_wght=490, first_scale=0.40, first_track=0.46, first_gap=0.62)
# the wordmark K / Κ: the font's stem, arm and junction; the leg is the monogram's (regular) brush stroke at the
# font's leg width and on the font's own leg angle, narrowing over its last 40% into a fine round tip 1.2% of the
# cap below the baseline (overshoot)
WM_LEG = dict(fine=True, wm=1.08, ts=0.45, tm=0.60, r=0.22, kin=0.40, ha=0.55, hb=0.45, af=1.2, w=1.06, over=0.012)
# optical kerning (units at size 100, added after glyph i), judged by eye at large size
KERN = {
    'KERAMIDAS': {0: -2.5, 1: -4.0, 2: -2.5, 3: -1.5, 4: 0.0, 5: 0.0, 6: -1.5, 7: -4.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -2.5, 1: -4.0, 2: -2.5, 3: -1.5, 4: 0.0, 5: -1.0, 6: -4.0, 7: -4.0},
    'GIORGOS': {0: 0.0, 1: 0.0, 2: 0.0, 3: -1.0, 4: -2.5, 5: -2.5},
    'ΓΙΩΡΓΟΣ': {0: -3.0, 1: 0.0, 2: 0.0, 3: -1.0, 4: -3.0, 5: -5.0},
}

def _var(wght): return {'wght': wght}

def surname(s, size=100, track=None):
    v = _var(WM['wght'])
    track = WM['track'] if track is None else track
    r = gk.text(s, WM['font'], size, tracking=track, variations=v,
                adjust={i: a * size / 100 for i, a in KERN.get(s, {}).items()})
    cap = gk.font_metrics(WM['font'], size, v)['cap_height']
    parts = []
    for gl in r['glyphs']:
        if gl['char'] in 'KΚ':
            parts.append(wm_K(gl['d'], cap))
        elif gl['d']:
            parts.append(gl['d'])
    return gk.union(*parts), cap

def wm_K(font_d, cap):
    """the font's K / Κ keeps its stem, arm and junction; its leg is replaced by the brush stroke: the stroke's
    lower edge leaves the font's own counter top, its spine runs on the font's leg angle, its tip overshoots"""
    b = gk.bbox(font_d)
    lo = lambda y: _runs(font_d, y, b[0] - 1, b[2] + 1)
    sx = lo(-cap * 0.28)[0][1]                               # the stem's right edge (in the lower counter)
    lg = dict(WM_LEG)
    # the font leg's lower-left edge (two runs in the lower counter) and its width square to it
    f1 = (lo(-cap * 0.42)[1][0], -cap * 0.42); f2 = (lo(-cap * 0.10)[1][0], -cap * 0.10)
    ang = math.atan2(f2[1] - f1[1], f2[0] - f1[0])
    q = lo(-cap * 0.28)[1]
    lw = (q[1] - q[0]) * math.sin(ang)
    # the stroke's lower edge leaves the font's own counter top, so the junction stays the font's
    y = f1[1]
    while True:
        rs = lo(y - 0.1)
        if len(rs) < 2 or rs[1][0] < sx + 0.3: break
        y -= 0.1
    y += 0.3
    E = (lo(y)[1][0], y); ycut = y
    # the arm's upper-left edge (bounds the counter above the junction)
    a1 = (lo(-cap * 0.59)[1][0], -cap * 0.59); a2 = (lo(-cap * 0.70)[1][0], -cap * 0.70)
    # remove the font's leg: right of the stem, below the junction
    K0 = gk.subtract(font_d, gk.rect(sx + 0.02, ycut, cap * 3, cap * 2))
    legd, S, T = brush_leg_at(E, ang, lg['over'] * cap, lw * lg['w'], lg)
    na = _u(a2[1] - a1[1], -(a2[0] - a1[0]))
    a1i = (a1[0] - na[0] * 0.006 * cap, a1[1] - na[1] * 0.006 * cap)
    keep = gk.union(halfplane(a1i, (a2[0] - a1[0], a2[1] - a1[1]), -1), gk.rect(-cap, ycut - 0.5, cap * 4, cap * 2))
    legd = gk.intersect(gk.intersect(legd, keep), gk.rect(sx - 0.5, -cap * 2, cap * 3, cap * 2 + 5))
    return gk.union(K0, legd)

def first_name(s, size=100, scale=None, track=None):
    v = _var(WM['first_wght'])
    fs = size * (WM['first_scale'] if scale is None else scale)
    rf = gk.text(s, WM['font'], fs, tracking=WM['first_track'] if track is None else track, variations=v,
                 adjust={i: a * fs / 100 for i, a in KERN.get(s, {}).items()})
    return rf['d']

NAMES = {'latin': ('KERAMIDAS', 'GIORGOS'), 'greek': ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')}
# horizontal lock-up (the header logo): surname cap and mark-to-surname gap in mark heights
LOCK = dict(cap=0.43, gap=0.34, track=0.23)
# the 26 px mobile cut: the -small mark, a larger surname, tighter tracking
COMPACT = dict(cap=0.47, gap=0.30, track=0.20)
STACK = dict(mark=3.3, gap=0.80)        # monogram height and monogram-to-first-name gap, in surname caps

def lockup(script, mark, cfg):
    sur = NAMES[script][0]
    sd, cap = surname(sur, track=cfg['track'])
    mb = gk.bbox(mark)
    M = cap / cfg['cap']
    mk = gk.scale(mark, M / (mb[3] - mb[1]))
    mb = gk.bbox(mk)
    sb = gk.bbox(sd)
    mk = gk.translate(mk, sb[0] - cfg['gap'] * M - mb[2], -cap / 2 - (mb[1] + mb[3]) / 2)
    return mk, sd

def stacked(script, mark):
    sur, fst = NAMES[script]
    sd, cap = surname(sur)
    fd = first_name(fst)
    b, bf = gk.bbox(sd), gk.bbox(fd)
    fd = gk.translate(fd, (b[0] + b[2]) / 2 - (bf[0] + bf[2]) / 2, -cap - WM['first_gap'] * cap)
    words = gk.union(sd, fd)
    b = gk.bbox(words)
    mb = gk.bbox(mark)
    mk = gk.scale(mark, cap * STACK['mark'] / (mb[3] - mb[1]))
    mb = gk.bbox(mk)
    mk = gk.translate(mk, (b[0] + b[2]) / 2 - mark_cx(script, mk), b[1] - cap * STACK['gap'] - mb[3])
    return mk, words

def build(verbose=True):
    out, rep = {}, {}
    for script in ('latin', 'greek'):
        fn = latin if script == 'latin' else greek
        m, mi = fn(REG)
        ms, si = fn(SMALL)
        rep[script] = (m, mi, ms, si)
        out[f'monogram-{script}.svg'] = monogram_svg(script, m)
        out[f'monogram-{script}-small.svg'] = monogram_svg(script, ms)
        mk, sd = lockup(script, m, LOCK)
        out[f'primary-{script}.svg'] = gk.svg([(mk, BERRY), (sd, ESP)])
        mk2, sd2 = lockup(script, ms, COMPACT)
        out[f'header-compact-{script}.svg'] = gk.svg([(mk2, BERRY), (sd2, ESP)])
        mk3, wd = stacked(script, m)
        out[f'stacked-{script}.svg'] = gk.svg([(mk3, BERRY), (wd, ESP)])
        for nm, (a, b2) in (('primary', (mk, sd)), ('compact', (mk2, sd2))):
            bb = gk.bbox(gk.union(a, b2))
            rep[f'{script}-{nm}'] = (bb[2] - bb[0]) / (bb[3] - bb[1])
    for k, v in out.items():
        gk.write(os.path.join(HERE, k), v)
    gk.write(os.path.join(HERE, 'concept.json'), json.dumps(CONCEPT, ensure_ascii=False, indent=2) + '\n')
    if verbose:
        report(rep)
    return out

def report(rep):
    for script in ('latin', 'greek'):
        m, mi, ms, si = rep[script]
        for nm, d, i in (('reg', m, mi), ('small', ms, si)):
            k = i['k']; b = gk.bbox(d)
            lb = gk.bbox(k['leg'])
            tip = gk.intersect(k['leg'], gk.rect(lb[2] - 2.5 * k['r'], lb[1], 100, 200))
            line = (f"{script:5} {nm:5}: box {b[2]-b[0]:.0f}x{b[3]-b[1]:.0f} ink {gk.area(d):.0f} "
                    f"tip clear {clearance(tip, i['shape']):.1f}")
            if script == 'latin':
                vis = (k['C'][1] - i['bar']) / math.sin(math.radians(k['alpha']))
                line += f" bar top {i['bar']:.1f} terminal end {i['term']:.1f} tall, arm lower edge shows {vis:.1f}"
            else:
                s = REG if nm == 'reg' else SMALL
                # the solid between the K's arm end (on the arm's underside) and the inner corner of the Γ
                bridge = i['xr'] - k['arm_right']
                line += (f" stem {i['stem']:.1f} arm {s['D']} deep, overhang {i['xe'] - i['xr']:.0f}, "
                         f"arm end to inner corner {bridge:.1f}")
            print(line)
    a_l, a_g = gk.area(rep['latin'][0]), gk.area(rep['greek'][0])
    print(f"ink greek / latin {a_g / a_l:.3f}")
    for script in ('latin', 'greek'):
        print(f"{script} lock-up {rep[script + '-primary']:.2f}:1, compact {rep[script + '-compact']:.2f}:1")

def _kern_text():
    def one(word):
        return ', '.join(f"{word[i]}-{word[i + 1]} {F(a)}" for i, a in sorted(KERN[word].items()) if a)
    return '; '.join(f"{w} {one(w)}" for w in KERN)

CONCEPT = {
    'key': 'p3-silouetta',
    'name': 'Πινελιά · Σιλουέτα',
    'idea_el': ('Το πρώτο γράμμα, G ή Γ, είναι ένα γεμάτο μπορντό σχήμα και το Κ είναι κομμένο μέσα του, με το πόδι '
                'του να κλείνει σε λεπτή, στρογγυλή μύτη πινέλου. Στα λατινικά το G είναι κομμένο από κύκλο και στα '
                'ελληνικά το Γ από τετράγωνο με μαλακές γωνίες, με το ίδιο Κ, ώστε τα δύο να μοιάζουν αδέλφια.'),
    'fonts': [
        {'family': 'Inter Tight',
         'settings': ('wordmark: wght 400; surname tracking +0.23 em in primary-*.svg and stacked-*.svg, +0.20 em in '
                      'header-compact-*.svg; on top of the font\'s own kerning, optical kerning per pair judged by eye '
                      '(units at size 100, cap 72.8): ' + _kern_text() + '. K / Κ leg redrawn as the brush stroke '
                      '(fine round tip). First name (stacked only) wght 490, 0.40 of the surname size, tracking '
                      '+0.46 em. The monogram letters are drawn geometry, not font glyphs.'),
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': (
        'Figure and ground, one rulebook for both scripts. The berry shape is the first letter and the same drawn K is '
        'cut out of it: cap 107, one stroke 17.5, the arm at 50 deg leaving the stem at 0.46 of the cap, the leg a '
        'brush-tip stroke (clean cubics: root = the stroke, swelling gently to 1.10x by 45% of its length, holding '
        'to 60%, then narrowing over the last 40% with smooth convex sides into a fine round tip, radius 0.20 of the '
        'stroke, standing on the baseline 2 units past the arm\'s end). The two letters are the two seals of the Πινελιά '
        'direction, each opened into its first letter by straight cuts: the Latin G is the disc (R 100); the Greek Γ '
        'is the square that holds that disc (side 200) with its three outer corners softly rounded (radius 36), so '
        'the pair reads as a circle and the soft square around it. Rule 1: the K\'s cap line is the letter\'s opening '
        'line; the G\'s upper terminal and the Γ\'s arm sit on it, so the K hangs from it. Latin: the G\'s mouth is '
        'the K\'s arm opened up (from the cap line down two strokes, 35 units, everything right of the K\'s arm, out '
        'to the open); its flat floor is the G\'s bar (top 18.5 above the centre), so the K\'s arm leaves through the '
        'mouth and its lower edge still shows for 30 units; the terminal ends in a vertical cut at x 55 (about '
        '1 o\'clock, 30 units tall). Greek: a clean Γ with no step and no opening: the stem\'s inner edge runs '
        'straight from the arm\'s underside to the foot; the arm is 60 deep and reaches 91 past the stem; the stem is '
        '109 wide (the K\'s stem 27 from its left edge, the brush tip 14 from its inner edge); the K\'s arm ends flat '
        'against the arm\'s underside inside the solid, 16 units short of the Γ\'s inner corner. Only the seal\'s own '
        'outline is round: every cut corner (the Γ\'s inner corner, the arm\'s lower end, the foot\'s inner end, the '
        'G\'s mouth and terminal) is sharp. Rule 2: the brush leg never leaves; its round tip is at least 14 units '
        'clear of every edge (40 in the G, 14 in the Γ). The Greek carries 94% of the Latin\'s ink in the same '
        'square. monogram-greek.svg is centred optically across (halfway between the box centre and the ink '
        'centroid, keeping at least half the pad). -small versions for 16-32 px: stroke 23 (cap 110) and the fuller '
        'brush kept for small sizes (1.12x at 36%, tip radius 0.38); the same 35-unit Latin mouth; the Greek arm 58 '
        'deep, the K\'s arm end 21 units from the inner corner, the tip 17 clear. Wordmark in espresso: Inter Tight '
        '400, +0.23 em, kerned by eye pair by pair; the K / Κ keeps the font\'s stem, arm and junction and its leg is '
        'the brush stroke at 1.06x the font\'s leg width, laid on the font\'s own leg angle (about 53 deg), swelling '
        '1.08x and narrowing over its last 40% into a fine round tip (radius 0.22 of the leg), 1.2% of the cap below '
        'the baseline. primary-*.svg (header): a horizontal lock-up, berry mark and espresso surname, surname cap '
        '0.43 of the mark\'s height, gap 0.34 of the mark, 5.41:1 Latin and 5.32:1 Greek; surname cap 16.3 px in the '
        '38 px desktop header. header-compact-*.svg for the 26 px mobile header: the -small mark (it shows at about '
        '26 px), surname cap 0.47 (12.2 px), +0.20 em, gap 0.30, 5.59:1 and 5.50:1. stacked-*.svg (packaging): the '
        'mark 3.3 surname caps tall, optically centred, above the first name and the surname.'),
    'weaknesses': [
        'Not yet cold-read by people who do not know the name. The last cold read saw the square Greek as a gallows, '
        'crane, flag or Tetris piece; this round\'s Greek (a clean Γ with soft corners, no step, the K closed under '
        'its arm) was only checked by me on an unlabelled sheet at 240, 48, 32 and 16 px, where it reads as a Γ with '
        'a K under its arm. It needs a fresh cold read at 240 and 48 px before the client sees it.',
        'The Greek is a heavy, wide Γ: its stem is 109 of 200 because it holds the whole K with the brush tip inside, '
        'so it is a block letter, not a slim one. A viewer looking for objects may still see a tab or a hair-dryer '
        'shape in it; the soft corners and the straight inner edge are there to keep it a letter.',
        'The two outlines are a circle and a soft square, not one outline. They share the K, the cap-line rule, the '
        'sharp straight cuts, the berry and the ink weight (Greek 94% of the Latin), so they read as a pair, but the '
        'Greek is not round. A Γ cut from the disc itself was tried and dropped: its round top reads as a dome or a '
        'mushroom cap.',
        'The two scripts treat the K\'s arm differently: in the Latin it opens into the G\'s mouth (so the K is read '
        'from its stem, the arm\'s upper edge and the leg), in the Greek it is closed under the Γ\'s arm.',
        'Latin deviates from the brief\'s wording: the K\'s arm, not its leg, leaves through the G\'s mouth; the brush '
        'leg stays inside the bowl. That keeps the brush tip visible and the G\'s bar whole.',
        'The Latin disc with a mouth was also read as Pac-Man, a pie chart with a slice missing, a power button or a '
        'bitten cookie. It reads first as a G with a K, so it was left as it is.',
        'The fine brush tip shows from about 48 px. The -small files keep a fuller tip so the leg still ends round at '
        '16-32 px; at 16 px the leg is a short diagonal and the mark reads mainly by its G / Γ silhouette.',
        'In the wordmark the brush K is subtle: at header sizes (surname cap 12-16 px) it reads as a plain K with a '
        'slightly rounded foot. The K / Κ is a hybrid of the font\'s stem, arm and junction and a drawn leg.',
        'At wght 400 the surname is light next to the solid berry mark; in the 26 px mobile header its strokes are '
        'about 1 px. The lock-up was rebalanced (a larger surname, a smaller gap), but on a low-contrast screen the '
        'mark will still lead.',
        'The header lock-up drops the first name (the brief allows «small or absent»); GIORGOS / ΓΙΩΡΓΟΣ appears '
        'only in stacked-*.svg.',
        'The header logo is two colours (berry mark and espresso surname); a one-colour header would use the mark in '
        'espresso.',
        'Inter Tight is cooler and more neutral than the Commissioner used in round 1: the beauty warmth rests on the '
        'berry mark and the brush K.',
        'Not coordinated with p1 / p2 (their folders are off-limits to me). p3 uses Inter Tight and a mark-plus-'
        'surname lock-up to stand apart; if a sibling makes the same move, the headers converge again.',
        'A solid berry round shape still belongs to the same family as round-1 «Πινελιά» and p1\'s seal. Here the disc '
        'is broken open into a G (mouth, terminal and bar), and the Greek is a soft-cornered Γ.',
        'Kerning was judged by eye at +0.23 em; the +0.20 em compact cut reuses the same pairs.',
    ],
}

if __name__ == '__main__':
    o = build()
    print('\n'.join(sorted(o)))
