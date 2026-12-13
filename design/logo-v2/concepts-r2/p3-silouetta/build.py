#!/usr/bin/env python3
"""p3-silouetta «Πινελιά · Σιλουέτα»: the first letter is the solid shape, the K is cut out of it.

One rulebook for both scripts (round 3):
  * the same drawn K is cut out of the first letter: cap 107, one stroke 17.5, the arm at 50 deg leaving the stem at
    0.46 of the cap, the leg a brush-tip stroke (swells, then narrows into a round tip);
  * the K's cap line is the letter's opening line: the G's upper terminal and the Γ's arm sit on it, so the K hangs
    from it;
  * the opening is the K's arm opened up: from the cap line down two strokes (35 units), everything right of the K's
    arm, out to the open. So the K's arm leaves the letter through the letter's own opening (the G's mouth, the space
    under the Γ's arm), and the opening's flat floor is the G's bar or the Γ stem's shoulder;
  * the brush leg never leaves: its round tip stays at least 14 units (0.8 stroke) clear of every edge;
  * the end cuts are vertical (the G's terminal, the Γ's arm). Every other edge is the disc, a horizontal, a vertical
    or the K's own.
Latin: a disc (R 100) is the G; its terminal ends at x=55 (about 1 o'clock), its bar top is 18 units above centre.
Greek: a Γ 200 tall: stem 107 wide, arm 63 deep (= down to the K's cap line), squared 84 past the stem.
Wordmark: Inter Tight 500, spaced capitals kerned by eye; the K / Κ leg is the same brush stroke, laid on the font's
own leg angle. Header: a horizontal lock-up of the mark and the surname.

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

def brush(S, T, w0, wm, tm=0.14, r=5.7, alpha=14.0, back=0.0, kap=0.2, kin=0.38):
    """Brush-tip stroke from S (centreline start) to T (front of the tip), as clean cubics, mirror-symmetric.
    Width w0 at S (kept `back` units behind S, hidden in the junction), swells to wm at tm of the length, then
    narrows with nearly straight sides (kap: 0.55 convex, 0 straight) into a round tip of radius r, met at
    half-angle alpha."""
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

# The K: cap h, stroke w, crotch at yc of the cap, arm at alpha deg, the brush leg. slot: the opening's height under
# the K's cap line (two strokes). Latin: disc radius R, the K's stem at x0 and baseline base, the terminal's
# vertical end at x_t. Greek: Γ height H; the K's stem lm right of the Γ's left edge; arm depth D (its underside is
# the K's cap line); the brush tip tip_m clear of the stem's inner edge; the arm's overhang past the stem.
LEG = dict(e=0.07, tip=2.0, wm=1.18, tm=0.40, r=0.32, alpha=14.0, kap=0.62, kin=0.55)
REG = dict(h=107, w=17.5, yc=0.46, alpha=50, slot=35, leg=LEG,
           R=100, x0=-46, base=53.5, x_t=55,
           H=200, lm=27, D=63, tip_m=14, over=84)
# -small (16-32 px): a heavier stroke (23), a fuller brush, a wider clearance around the tip
SMALL = dict(REG, h=110, w=23, x0=-48, base=55, x_t=52, slot=35, lm=26, D=61, tip_m=17, over=74,
             leg=dict(LEG, e=0.06, tip=4.0, wm=1.12, tm=0.36, r=0.38))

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

def greek(s):
    x_l = top = -s['H'] / 2
    k = K_of(s, x_l + s['lm'], top + s['D'] + s['h'])
    xr = gk.bbox(k['leg'])[2] + s['tip_m']                               # the stem's inner edge
    xe = xr + s['over']                                                  # the arm's (vertical) end
    body = gk.union(gk.rect(x_l, top, xr - x_l, s['H']), gk.rect(x_l, top, xe - x_l, s['D']))
    shape = gk.subtract(body, opening(k, s['slot']))
    return gk.subtract(shape, k['K']), dict(k=k, shape=shape, xr=xr, xe=xe, stem=xr - x_l,
                                            shoulder=k['top'] + s['slot'])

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

WM = dict(font='Inter Tight', wght=500, track=0.18,
          first_wght=560, first_scale=0.40, first_track=0.46, first_gap=0.62)
# the wordmark K / Κ: the font's stem, arm and junction; the leg is the monogram's brush stroke at the font's leg
# width and on the font's own leg angle, its domed tip 1.2% of the cap below the baseline (overshoot)
WM_LEG = dict(wm=1.10, tm=0.40, r=0.36, alpha=14.0, kap=0.55, kin=0.55, w=1.06, over=0.012)
# optical kerning (units at size 100, added after glyph i), judged by eye at large size
KERN = {
    'KERAMIDAS': {0: -3.0, 1: -4.0, 2: -3.5, 3: -2.5, 4: 0.0, 5: 0.0, 6: -1.5, 7: -4.5},
    'ΚΕΡΑΜΙΔΑΣ': {0: -3.0, 1: -4.0, 2: -1.0, 3: -2.5, 4: 0.0, 5: -2.0, 6: -5.5, 7: -6.0},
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
LOCK = dict(cap=0.40, gap=0.36, track=0.18)
# the 26 px mobile cut: the -small mark, a larger surname, tighter tracking
COMPACT = dict(cap=0.44, gap=0.32, track=0.15)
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
                line += (f" stem {i['stem']:.1f} arm {REG['D'] if nm == 'reg' else SMALL['D']} deep, "
                         f"overhang {i['xe'] - i['xr']:.0f}, shoulder {i['shoulder']:.1f}")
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
    'idea_el': ('Το πρώτο γράμμα, G ή Γ, είναι ένα γεμάτο σχήμα και το Κ είναι κομμένο μέσα του σαν κενό: το μπράτσο '
                'του Κ βγαίνει από το άνοιγμα του γράμματος και το πόδι του λεπταίνει σε στρογγυλή μύτη πινέλου. '
                'Ο ίδιος κανόνας ισχύει στα λατινικά και στα ελληνικά, έτσι GK και ΓΚ είναι ένα σήμα.'),
    'fonts': [
        {'family': 'Inter Tight',
         'settings': ('wordmark: wght 500; surname tracking +0.18 em in primary-*.svg and stacked-*.svg, +0.15 em in '
                      'header-compact-*.svg; on top of the font\'s own kerning, optical kerning per pair judged by eye '
                      '(units at size 100, cap 72.8): ' + _kern_text() + '. K / Κ leg redrawn as the brush stroke. '
                      'First name (stacked only) wght 560, 0.40 of the surname size, tracking +0.46 em. The monogram '
                      'letters are drawn geometry, not font glyphs.'),
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': (
        'Figure and ground, one rulebook for both scripts. The berry shape is the first letter and the same drawn K is '
        'cut out of it: cap 107, one stroke 17.5, the arm at 50 deg leaving the stem at 0.46 of the cap, the leg a '
        'brush-tip stroke (clean cubics: root = the stroke, swelling to 1.18x at 40% of its length, then narrowing into '
        'a domed tip, radius 0.32 of the stroke, standing on the baseline 2 units past the arm\'s end). Rule 1: the K\'s '
        'cap line is the letter\'s opening line; the G\'s upper terminal and the Γ\'s arm sit on it, so the K hangs '
        'from it. Rule 2: the opening is the K\'s arm opened up: from the cap line down two strokes (35 units), '
        'everything right of the K\'s arm, out to the open. Its flat floor is the G\'s bar (top 18.5 above the centre) '
        'or the Γ stem\'s shoulder, so the K\'s arm leaves through the letter\'s own opening and its lower edge still '
        'shows for 30 units. Rule 3: the brush leg never leaves; its round tip is at least 14 units clear of every '
        'edge (40 in the G, 14 in the Γ), so the tip shows in both scripts. Rule 4: end cuts are vertical (the G\'s '
        'terminal at x 55, about 1 o\'clock, 30 units tall; the Γ\'s arm end); every other edge is the disc, a '
        'horizontal, a vertical or the K\'s own. There are no near-misses: apart from the K\'s own acute junctions, '
        'every join is either open by two strokes (the opening) or closed by at least 14 units of solid (checked with a '
        'morphological opening of radius 7: only corners and the K\'s junctions fall away). Latin: a disc, R 100. Greek: a Γ 200 tall, stem 109 '
        'wide (the K\'s stem 27 from its left edge, the brush tip 14 from its inner edge), arm 63 deep (down to the '
        'K\'s cap line) and squared off 84 units past the stem. The Greek carries 92% of the Latin\'s ink in the same '
        'square (the square Γ fills more of its box, so the two look the same weight side by side). '
        'monogram-greek.svg is centred optically across (halfway between the box centre and the ink centroid, '
        'keeping at least half the pad). -small versions for 16-32 px: stroke 23 (cap 110), a fuller brush (1.12x at '
        '36%, tip radius 0.38), the same 35-unit opening, tip clearance 17 in the Γ. Wordmark in espresso: Inter Tight '
        '500, +0.18 em, kerned by eye pair by pair (measured white per pair within about 1.5 units of the '
        'straight-to-straight pairs M-I and I-D); the K / Κ keeps the font\'s stem, arm and junction and its leg is the '
        'brush stroke at 1.06x the font\'s leg width, laid on the font\'s own leg angle (about 54 deg), swelling '
        '1.10x, its domed tip 1.2% of the cap below the baseline. primary-*.svg (header): a horizontal lock-up, berry '
        'mark and espresso surname, surname cap 0.40 of the mark\'s height, gap 0.36 of the mark, 4.98:1 Latin and '
        '4.87:1 Greek; surname cap 15 px in the 38 px desktop header and 10.4 px at 26 px. header-compact-*.svg for the '
        '26 px mobile header: the -small mark, surname cap 0.44 (11.4 px), +0.15 em, 5.16:1 and 5.05:1. stacked-*.svg '
        '(packaging): the mark 3.3 surname caps tall, optically centred, above the first name and the surname.'),
    'weaknesses': [
        'Not yet cold-read by people who do not know the name: I could only check it myself, on an unlabelled sheet '
        '(the coldread tool) at 240, 48, 32 and 16 px. There the Latin reads as G with a K and the Greek as a Γ with '
        'a K under its arm, but a real cold read at 48 and 240 px is still needed before the client sees it.',
        'Latin deviates from the brief\'s wording: the K\'s arm, not its leg, leaves through the G\'s mouth; the brush '
        'leg stays inside the bowl. That keeps the brush tip visible and the G\'s bar whole.',
        'In both scripts the K\'s arm has no end of its own: it opens into the letter\'s opening, so the K is read from '
        'its stem, the arm\'s upper edge and the leg. A few viewers may first see the arm as part of the mouth. At 16 '
        'px the K is a few pixels and the mark reads mainly by its G / Γ silhouette.',
        'The Γ\'s stem is wide (109 of 200) because it holds the whole K with the brush tip inside. With the K filled '
        'in, the silhouette is a heavy Γ with a stepped inner corner (the opening\'s floor); it is a chunky, blocky Γ, '
        'not a slim letter.',
        'The two outlines are still different (a disc and a rectilinear Γ). They share the K, the opening rule, the '
        'vertical end cuts and the ink weight, so side by side they read as one system, but not as one outline. I '
        'tested rounding the Γ\'s outer corner to the disc\'s radius (the critic\'s option) and did not keep it: at '
        '100 units the Γ turns into a pipe elbow or an «r»-like hook and its ink drops to 83% of the Latin; at 40 '
        'units it only softens the corner and breaks the straight-cut rule.',
        'The brush tip is only clearly visible from about 32-48 px; at 16 px the leg is a short diagonal.',
        'In the wordmark the brush K is subtle: at header sizes (surname cap 10-15 px) it reads as a plain K with a '
        'slightly rounded foot. The K / Κ is a hybrid of the font\'s stem, arm and junction and a drawn leg.',
        'The header lock-up drops the first name (the brief allows «small or absent»); GIORGOS / ΓΙΩΡΓΟΣ appears '
        'only in stacked-*.svg. If the client wants it in the header, it would sit above the surname at about 8-9 '
        'px on desktop and would need to be left out on mobile.',
        'The header logo is two colours (berry mark and espresso surname); a one-colour header would use the mark in '
        'espresso.',
        'Inter Tight 500 is cooler and more neutral than the Commissioner used in round 1 and by p1: it suits the '
        'heavy geometric mark, but the beauty warmth now rests on the berry mark and the brush K.',
        'Not coordinated with p1 / p2 (their folders are off-limits to me). p3 moved to Inter Tight 500 and a '
        'mark-plus-surname lock-up to stand apart; if a sibling makes the same move, the headers converge again.',
        'A solid berry round shape still belongs to the same family as round-1 «Πινελιά» and p1\'s seal. Here the disc '
        'is broken open into a G (mouth, terminal and bar) and the Greek is not round at all.',
        'Kerning was judged by eye at +0.18 em; the +0.15 em compact cut reuses the same pairs.',
    ],
}

if __name__ == '__main__':
    o = build()
    print('\n'.join(sorted(o)))
