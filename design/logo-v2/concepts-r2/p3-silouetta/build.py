#!/usr/bin/env python3
"""p3-silouetta «Πινελιά · Σιλουέτα»: the first letter is the solid shape, the K is cut out of it.

Latin: a heavy solid G (a disc with a mouth and a bar). The K is cut out of it as negative space:
  * its arm runs on and leaves through the G's mouth, so the mouth is the K's arm opened up;
  * the G's bar is the solid wedge between the K's arm and leg (its top is the mouth's flat floor);
  * the G's upper terminal is the solid above the K's arm: its lower edge is the arm's edge (50 deg) and
    its end is cut vertically;
  * the K's leg is a brush-tip stroke (swells early, then narrows straight into a rounded tip) that stays
    inside the bowl, so the tip shows in negative space.
Greek: a heavy solid Γ. The same K (same size, stroke, angles and leg) is tucked under the Γ's arm: its
  top sits inside the arm band, so its arm reaches into the Γ's arm, and its brush leg slips out under the
  arm through the stem's inner edge where the stroke has narrowed to about half its width. The end of the
  Γ's arm is cut parallel to the K's arm and then squared off at the top (the G's terminal has the same 50 deg
  edge and square end).
Wordmark: Commissioner 430 FLAR 100, spaced capitals kerned by eye; the K / Κ leg is the same brush stroke.
So in both scripts the K is cut out of the first letter and leaves it through the letter's own opening.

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

def build_K(x0, base, h, w, yc=0.46, alpha=50.0, arm='cap', leg=None):
    """A K from three strokes of one width w: stem x0..x0+w from base-h to base; the arm's lower edge leaves
    the stem at the crotch C=(x0+w, base-yc*h) at alpha deg; the leg is the brush stroke, its lower edge
    leaving the stem e*h below the crotch and its round tip standing on the baseline, `tip` units right of the
    arm's end on the cap line. arm='cap' ends the arm on the cap line, 'open' runs it on (it leaves the shape).
    Used white (cut out) in the monogram and in ink in the wordmark."""
    lg = dict(e=0.07, tip=2.0, wm=1.18, tm=0.40, r=0.32, alpha=14.0, kap=0.5)
    lg.update(leg or {})
    top = base - h
    stem = gk.rect(x0, top, w, h)
    C = (x0 + w, base - yc * h)
    a = math.radians(alpha)
    u = (math.cos(a), -math.sin(a)); n = (-math.sin(a), -math.cos(a))
    p0 = (C[0] - u[0] * 40, C[1] - u[1] * 40); p1 = (C[0] + u[0] * 600, C[1] + u[1] * 600)
    armd = gk.polygon([p0, p1, (p1[0] + n[0] * w, p1[1] + n[1] * w), (p0[0] + n[0] * w, p0[1] + n[1] * w)])
    armd = gk.intersect(armd, gk.rect(x0 + 0.5, -2000, 4000, 4000))
    if arm == 'cap':
        armd = gk.intersect(armd, gk.rect(-2000, top, 4000, 4000))
    arm_right = C[0] + (C[1] - top) / math.tan(a)          # the arm's lower edge on the cap line
    E = (x0 + w, C[1] + lg['e'] * h)
    legd, S, T = brush_leg(E, arm_right + lg['tip'], base, w, lg)
    legd = gk.intersect(legd, gk.rect(x0 + 0.5, -2000, 4000, 4000))
    return dict(K=gk.union(stem, armd, legd), stem=stem, arm=armd, leg=legd, C=C, u=u, n=n, w=w,
                top=top, base=base, arm_right=arm_right, tip=T, S=S, E=E, alpha=alpha)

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

def halfplane(p, d, side=1, big=2000):
    ux, uy = _u(*d)
    nx, ny = uy * side, -ux * side
    a = (p[0] - ux * big, p[1] - uy * big); b = (p[0] + ux * big, p[1] + uy * big)
    return gk.polygon([a, b, (b[0] + nx * big, b[1] + ny * big), (a[0] + nx * big, a[1] + ny * big)])

# ------------------------------------------------------------------ monogram

# R: disc radius (the G); h, w: the K's cap height and stroke; x0/base: the K's stem; floor: the G's bar top
# (the mouth's floor); tcut: the G's upper terminal cut; Greek: lm = the Γ stem's margin left of the K,
# open_w = the leg's width where it leaves the Γ stem (x w), margin_arm = solid between the K's arm and the
# Γ arm's underside, over = the Γ arm's overhang (at its underside) past the stem.
REG = dict(R=100, h=116, w=19, x0=-50, base=58, yc=0.46, alpha=50, floor=-34, tcut=('vert', 14),
           g_base=62, lm=26, open_w=0.55, margin_arm=10, over=50, top=-100, H=200, end_v=0.35,
           leg=dict(e=0.07, tip=2.0, wm=1.18, tm=0.40, r=0.32, alpha=14.0, kap=0.62, kin=0.55))
SMALL = dict(REG, w=25, h=122, x0=-55, base=61, floor=-30, tcut=('vert', 12), g_base=64, lm=24, open_w=0.6,
             margin_arm=12, over=48, leg=dict(e=0.06, tip=4.0, wm=1.12, tm=0.36, r=0.38, alpha=14.0, kap=0.62, kin=0.55))

def latin(spec):
    s = spec
    k = build_K(s['x0'], s['base'], s['h'], s['w'], s['yc'], s['alpha'], arm='open', leg=s['leg'])
    # the mouth: right of the arm's lower edge, below its upper edge, above the floor; plus everything above
    # the floor right of the terminal cut
    C, u, n, w = k['C'], k['u'], k['n'], k['w']
    t = (s['floor'] - C[1]) / u[1]
    Q = (C[0] + u[0] * t, s['floor'])
    up = (C[0] + n[0] * w, C[1] + n[1] * w)
    mouth = gk.intersect(gk.rect(Q[0], -2000, 4000, 2000 + s['floor']), halfplane(up, u, -1))
    tc = s['tcut']
    if isinstance(tc, tuple) and tc[0] == 'perp':
        # cut the upper terminal square to the arm where it is tc[1] thick (measured square to the arm)
        R = s['R']; dist = -((0 - up[0]) * n[0] + (0 - up[1]) * n[1])      # centre to the arm's upper edge
        sm = math.sqrt(max(R * R - (dist + tc[1]) ** 2, 0))                  # along the chord from its middle
        M = (0 - n[0] * (-dist) * -1, 0)
        foot = (up[0] + u[0] * ((0 - up[0]) * u[0] + (0 - up[1]) * u[1]), up[1] + u[1] * ((0 - up[0]) * u[0] + (0 - up[1]) * u[1]))
        cut_p = (foot[0] + u[0] * sm, foot[1] + u[1] * sm)
        mouth = gk.union(mouth, gk.intersect(halfplane(cut_p, n, -1), gk.rect(-300, -300, 600, 300 + s['floor'])))
    elif isinstance(tc, tuple) and tc[0] == 'vert':
        mouth = gk.union(mouth, gk.rect(tc[1], -300, 400, 300 + s['floor']))
    else:
        mouth = gk.union(mouth, gk.rect(tc, -300, 400, 300 + s['floor']))
    G = gk.subtract(gk.subtract(gk.ellipse(0, 0, s['R']), k['K']), mouth)
    return G, dict(k=k, Q=Q)

def leg_width_at(leg, x):
    sl = gk.intersect(leg, gk.rect(x, -500, 0.3, 1000))
    if not sl: return 0.0
    b = gk.bbox(sl); return b[3] - b[1]

def greek(spec):
    s = spec
    x_l = -100.0
    k = build_K(x_l + s['lm'], s['g_base'], s['h'], s['w'], s['yc'], s['alpha'], arm='cap', leg=s['leg'])
    # the Γ stem's inner edge: where the leg has narrowed to open_w of the stroke (scanning back from the tip)
    x = k['tip'][0]
    while x > k['C'][0] and leg_width_at(k['leg'], x) < s['open_w'] * s['w']:
        x -= 0.1
    xr = x
    # the Γ arm's underside: margin_arm below the K arm's lower edge where it crosses the stem's inner edge
    C = k['C']; a = math.radians(s['alpha'])
    ya = C[1] - (xr - C[0]) * math.tan(a) + s['margin_arm']
    top, da = s['top'], ya - s['top']
    xe = xr + s['over']
    stem = gk.rect(x_l, top, xr - x_l, s['H'])
    # the arm's end: cut parallel to the K's arm from the underside, then square up to the top for the last
    # `end_v` of the arm's depth (the G's upper terminal has the same 50 deg edge and square end)
    v = s.get('end_v', 0.0) * da
    xv = xe + (da - v) / math.tan(a)
    arm = gk.polygon([(x_l, top), (xv, top), (xv, top + v), (xe, ya), (x_l, ya)])
    G = gk.subtract(gk.union(stem, arm), k['K'])
    return G, dict(k=k, xr=xr, ya=ya, da=da, stem=xr - x_l, xe=xe)

def monogram_svg(d):
    return gk.square_svg([(d, BERRY)], pad_ratio=0.04)

# ------------------------------------------------------------------ wordmark

WM = dict(font='Commissioner', wght=430, var={'FLAR': 100}, track=0.22,
          first_wght=600, first_scale=0.36, first_track=0.50, first_gap=0.50)
# the wordmark K / Κ: the monogram's K drawn at the wordmark's stroke (same 50 deg arm, same crotch height and
# brush leg), in ink
WM_LEG = dict(wm=1.18, tm=0.40, r=0.38, alpha=14.0, kap=0.62, kin=0.55, tip=-0.04, w=1.1, anchor='counter')
# optical kerning (units at size 100, added after glyph i), judged by eye at large size
KERN = {
    'KERAMIDAS': {0: -3.0, 1: -1.5, 2: -5.0, 3: -4.0, 4: 0.0, 5: -2.0, 6: -2.5, 7: -4.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -3.0, 1: -1.5, 2: -5.0, 3: -4.0, 4: 0.0, 5: -4.0, 6: -4.0, 7: -3.0},
    'GIORGOS': {0: 0.0, 1: 0.0, 2: 0.0, 3: -3.0, 4: 0.0, 5: 0.0},
    'ΓΙΩΡΓΟΣ': {0: -6.0, 1: 0.0, 2: 0.0, 3: -2.0, 4: -6.0, 5: -2.0},
}

def surname(s, size=100, track=None, kern=None):
    v = dict({'wght': WM['wght']}, **WM['var'])
    track = WM['track'] if track is None else track
    adjust = dict(KERN.get(s, {})); adjust.update((kern or {}).get(s, {}))
    r = gk.text(s, WM['font'], size, tracking=track, variations=v, adjust=adjust)
    cap = gk.font_metrics(WM['font'], size, v)['cap_height']
    parts = []
    for gl in r['glyphs']:
        if gl['char'] in 'KΚ':
            parts.append(wm_K(gl['d'], cap))
        elif gl['d']:
            parts.append(gl['d'])
    return gk.union(*parts), cap

def _runs(d, y, x0, x1):
    """ink runs of d on the line y between x0 and x1, left to right -> list of (a, b)"""
    sl = gk.intersect(d, gk.rect(x0, y, x1 - x0, 0.25))
    if not sl: return []
    out = []
    for part in ('M' + p for p in sl.split('M') if p.strip()):
        b = gk.bbox(part); out.append((b[0], b[2]))
    return sorted(out)

def wm_K(font_d, cap):
    """the font's K / Κ keeps its stem, arm and junction; its leg is replaced by the brush stroke (the monogram's
    leg profile): the stroke's lower edge leaves the font's own counter top (anchor 'counter') or the stem
    (anchor 'stem'), and its round tip stands on the baseline `tip` x cap from the arm's end"""
    b = gk.bbox(font_d)
    lo = lambda y: _runs(font_d, y, b[0] - 1, b[2] + 1)
    sx = lo(-cap * 0.28)[0][1]                               # the stem's right edge (in the lower counter)
    lg = dict(WM_LEG)
    # the font leg's lower-left edge (two runs in the lower counter)
    f1 = (lo(-cap * 0.42)[1][0], -cap * 0.42); f2 = (lo(-cap * 0.14)[1][0], -cap * 0.14)
    ang = math.atan2(f2[1] - f1[1], f2[0] - f1[0])
    q = lo(-cap * 0.28)[1]
    lw = (q[1] - q[0]) * math.sin(ang)                      # the font leg's width, square to it
    if lg.get('anchor') == 'stem':
        # the stroke's lower edge leaves the stem where the font leg's edge would meet it
        yE = f1[1] + (sx - f1[0]) * (f2[1] - f1[1]) / (f2[0] - f1[0])
        E = (sx, yE); ycut = yE - 0.012 * cap
    else:
        # the stroke's lower edge leaves the font's own counter top, so the junction stays the font's
        y = f1[1]
        while True:
            rs = lo(y - 0.1)
            if len(rs) < 2 or rs[1][0] < sx + 0.3: break
            y -= 0.1
        y += 0.3
        E = (lo(y)[1][0], y); ycut = y
    # the arm's upper-left edge (bounds the counter above the junction) and the arm's end on the cap line
    a1 = (lo(-cap * 0.59)[1][0], -cap * 0.59); a2 = (lo(-cap * 0.70)[1][0], -cap * 0.70)
    xr_top = lo(-cap * 0.995)[1][1]
    # remove the font's leg: right of the stem, below the junction
    K0 = gk.subtract(font_d, gk.rect(sx + 0.02, ycut, cap * 3, cap * 2))
    legd, S, T = brush_leg(E, xr_top + lg['tip'] * cap, 0.0, lw * lg['w'], lg)
    # keep the stroke out of the counter above the junction (its edge pulled 0.6% of the cap inside the arm)
    na = _u(a2[1] - a1[1], -(a2[0] - a1[0]))
    a1i = (a1[0] - na[0] * 0.006 * cap, a1[1] - na[1] * 0.006 * cap)
    keep = gk.union(halfplane(a1i, (a2[0] - a1[0], a2[1] - a1[1]), -1), gk.rect(-cap, ycut - 0.5, cap * 4, cap * 2))
    legd = gk.intersect(gk.intersect(legd, keep), gk.rect(sx - 0.5, -cap * 2, cap * 3, cap * 2))
    return gk.union(K0, legd)

def first_name(s, surname_d, cap, size=100, scale=None, gap=None, track=None, wght=None):
    v = dict({'wght': WM['first_wght'] if wght is None else wght}, **WM['var'])
    fs = size * (WM['first_scale'] if scale is None else scale)
    rf = gk.text(s, WM['font'], fs, tracking=WM['first_track'] if track is None else track, variations=v,
                 adjust={i: a * fs / 100 for i, a in KERN.get(s, {}).items()})
    b, bf = gk.bbox(surname_d), gk.bbox(rf['d'])
    gap = WM['first_gap'] if gap is None else gap
    return gk.translate(rf['d'], (b[0] + b[2]) / 2 - (bf[0] + bf[2]) / 2, -cap - gap * cap)

NAMES = {'latin': ('KERAMIDAS', 'GIORGOS'), 'greek': ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')}
HEADER = dict(track=0.22, first_scale=0.42, first_gap=0.40)
COMPACT = dict(track=0.17)
STACK = dict(mark=3.4, gap=0.75)        # monogram height and monogram-to-first-name gap, in surname caps

def optical_cx(d, step=1.0):
    """halfway between the ink box's centre and the ink's centroid (the Γ is heavy on its stem side)"""
    b = gk.bbox(d); A = X = 0.0
    y = b[1] + step / 2
    while y < b[3]:
        for a, c in _runs(d, y, b[0] - 1, b[2] + 1):
            A += c - a; X += (a + c) / 2 * (c - a)
        y += step
    return ((b[0] + b[2]) / 2 + X / A) / 2

def build(verbose=True):
    out, report = {}, {}
    marks = {}
    for script in ('latin', 'greek'):
        fn = latin if script == 'latin' else greek
        m, mi = fn(REG)
        ms, si = fn(SMALL)
        marks[script] = m
        report[script] = (mi, si)
        out[f'monogram-{script}.svg'] = monogram_svg(m)
        out[f'monogram-{script}-small.svg'] = monogram_svg(ms)
        sur, fst = NAMES[script]
        sd, cap = surname(sur, track=HEADER['track'])
        fd = first_name(fst, sd, cap, scale=HEADER['first_scale'], gap=HEADER['first_gap'])
        out[f'primary-{script}.svg'] = gk.svg([(gk.union(sd, fd), ESP)])
        cd, _ = surname(sur, track=COMPACT['track'])
        out[f'header-compact-{script}.svg'] = gk.svg([(cd, ESP)])
        # stacked: monogram, first name, surname
        sd2, cap2 = surname(sur)
        fd2 = first_name(fst, sd2, cap2)
        b = gk.bbox(gk.union(sd2, fd2))
        mb = gk.bbox(m)
        sc = cap2 * STACK['mark'] / (mb[3] - mb[1])
        mk = gk.scale(m, sc)
        mb = gk.bbox(mk)
        mk = gk.translate(mk, (b[0] + b[2]) / 2 - optical_cx(mk), b[1] - cap2 * STACK['gap'] - mb[3])
        out[f'stacked-{script}.svg'] = gk.svg([(mk, BERRY), (gk.union(sd2, fd2), ESP)])
        hb = gk.bbox(gk.union(sd, fd)); cb = gk.bbox(cd)
        report[script + '-ratios'] = ((hb[2] - hb[0]) / (hb[3] - hb[1]), (cb[2] - cb[0]) / (cb[3] - cb[1]))
    for k, v in out.items():
        gk.write(os.path.join(HERE, k), v)
    gk.write(os.path.join(HERE, 'concept.json'), json.dumps(CONCEPT, ensure_ascii=False, indent=2) + '\n')
    if verbose:
        mi, si = report['latin']
        print('latin  K tip', [round(v, 1) for v in mi['k']['tip']], 'mouth floor from x', round(mi['Q'][0], 1))
        mi, si = report['greek']
        for nm, i in (('reg', mi), ('small', si)):
            print(f"greek {nm}: stem {i['stem']:.1f} arm depth {i['da']:.1f} underside y {i['ya']:.1f} "
                  f"inner edge x {i['xr']:.1f} arm end (underside) x {i['xe']:.1f}")
        for script in ('latin', 'greek'):
            r1, r2 = report[script + '-ratios']
            print(f"{script} header {r1:.2f}:1, compact {r2:.2f}:1")
    return out

CONCEPT = {
    'key': 'p3-silouetta',
    'name': 'Πινελιά · Σιλουέτα',
    'idea_el': ('Το πρώτο γράμμα γίνεται ένα γεμάτο σχήμα, G ή Γ, και το Κ είναι κομμένο μέσα του σαν κενό. '
                'Το Κ ξεφεύγει από το άνοιγμα του γράμματος και το πόδι του λεπταίνει σε στρογγυλή μύτη πινέλου, '
                'την ίδια που έχει και το Κ στο επώνυμο.'),
    'fonts': [
        {'family': 'Commissioner',
         'settings': ('wordmark: wght 430, FLAR 100; surname tracking +0.22 em in primary-*.svg and stacked-*.svg, '
                      '+0.17 em in header-compact-*.svg; optical kerning per pair (KERAMIDAS K-E -3, E-R -1.5, R-A -5, '
                      'A-M -4, I-D -2, D-A -2.5, A-S -4; ΚΕΡΑΜΙΔΑΣ Κ-Ε -3, Ε-Ρ -1.5, Ρ-Α -5, Α-Μ -4, Ι-Δ -4, Δ-Α -4, '
                      'Α-Σ -3; units at cap 71.3); K / Κ leg redrawn as the brush stroke. First name wght 600, FLAR 100, '
                      '0.42 of the surname size, tracking +0.50 em, 0.40 cap above the surname (R-G -3, Γ-Ι -6, Ρ-Γ -2, '
                      'Γ-Ο -6, Ο-Σ -2). The monogram letters are drawn geometry, not font glyphs.'),
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': (
        'Figure and ground: the berry shape is the first letter and the K is cut out of it, the same drawn K in both '
        'scripts (cap 116, one stroke width 19, arm at 50 deg leaving the stem at 0.46 of the cap, leg a brush-tip '
        'stroke). Brush stroke: clean cubics, root width = the stroke, swelling to 1.18x at 40% of its length, then '
        'narrowing with convex sides into a domed tip (radius 0.32 of the stroke) that stands on the baseline 2 units '
        'past the arm\'s end. Latin: a disc (R 100) is the G. The K\'s arm runs on through the rim and opens the G\'s '
        'mouth: the mouth is everything right of the arm\'s lower edge and above a flat floor at y -34 (the top of the '
        'G\'s bar), so the bar is the solid wedge between the K\'s arm and leg, and the G\'s upper terminal is the solid '
        'above the arm, its lower edge the arm\'s 50 deg line and its end cut square (vertical, 20 units tall). The leg '
        'and its brush tip stay inside the bowl, so the tip shows as negative space. Greek: a solid Γ (200 tall). The '
        'same K is tucked under the Γ\'s arm: its top sits inside the arm band (its arm reaches into the Γ\'s arm), the '
        'stem\'s inner edge is placed where the brush leg has narrowed to 0.55 of the stroke, so the leg slips out '
        'under the arm there; the arm\'s underside is 10 units below the K\'s arm at that edge (arm 56 deep, 50 units '
        'of overhang), and the arm\'s end is cut at 50 deg, parallel to the K\'s arm, for its lower 65% and square for '
        'the top 35% (the same edge-and-square end as the G\'s terminal, and no acute point). -small versions for '
        '16-32 px: stroke 25 (Latin cap 122, floor -30), a shorter, fuller brush (1.12x at 36%, tip radius 0.38) and in '
        'Greek a wider exit (0.60 of the stroke). Wordmark in espresso: Commissioner 430 FLAR 100, kerned by eye pair by '
        'pair at large size; the K / Κ keeps the font\'s stem, arm and junction and its leg is replaced by the same '
        'brush stroke (1.1x the font\'s leg width, its lower edge leaving the font\'s own counter top, tip on the '
        'baseline just inside the arm\'s end). primary-*.svg: first name above the surname, 5.55:1 (at 38 px: surname '
        'cap 21 px, first name cap 8.8 px, 211 px wide). header-compact-*.svg: surname only at +0.17 em (9.35:1 Latin, '
        '9.54:1 Greek) for the 26 px mobile header, where it fills the 190 px slot at about 20 px tall, so nothing is '
        'under 9 px. stacked-*.svg: monogram (3.4 caps tall, optically centred) above first name and surname.'),
    'weaknesses': [
        'Latin deviates from the brief\'s wording: it is the K\'s arm, not its leg, that leaves through the G\'s mouth; '
        'the brush leg stays inside the bowl. A leg that leaves the G (sketch 3 and earlier tests) read as a glitch '
        'and lost the G\'s bar.',
        'The G is read from a disc with a wedge-shaped mouth and a flat bar, not from a drawn bowl. At a glance some '
        'viewers may see a pie chart or a Pac-Man disc with a K in it rather than a G; at 16 px it reads as "round '
        'berry mark with a K and a notch".',
        'Greek: the brush tip leaves the Γ under its arm, so in ΓΚ only the narrowing of the leg at the exit is '
        'visible, not the round tip itself. The brush idea is weaker in Greek than in Latin.',
        'Greek: the Γ stem is very wide (about half the mark\'s height) because it holds the whole K, so the mark is '
        'closer to "a K in a block with an overhanging arm" than to a slim Γ; the chamfered arm end may read as a tag '
        'or flag to some viewers.',
        'The two scripts have two different outlines (a disc and a rectilinear Γ). They share the K, the 50 deg line '
        'and the brush leg, but side by side they are less of one family than a seal in both scripts would be.',
        'The brush tip disappears at 16 px and is only a few pixels at 32 px (small version); it reads clearly from '
        'about 48 px up.',
        'In the wordmark the brush K is subtle: at header sizes (surname cap about 20-21 px) it reads as a plain K '
        'with a slightly rounded foot. The K / Κ is a hybrid of the font\'s stem, arm and junction and a drawn leg.',
        'The first name in primary-*.svg is about 8.8 px tall at the 38 px desktop height. On mobile the presentation '
        'must use header-compact-*.svg (surname only); proof.js\'s mobile mock uses primary-*.svg, where the first '
        'name would be about 6 px.',
        'header-compact-*.svg is wider than 9:1 (9.35:1 Latin, 9.54:1 Greek) to keep the spaced capitals, and in the '
        '390 px mobile mock it fills the 190 px logo slot, about 22 px clear of the icons.',
        'A solid berry round shape may at first glance recall round-1 «Πινελιά» or p1\'s seal; here the disc is broken '
        'open by the mouth and the K\'s arm, but the colour and size are the same family.',
        'Kerning was judged by eye at large size for the +0.22 em setting; the +0.17 em compact cut reuses the same '
        'pairs.',
    ],
}

if __name__ == '__main__':
    o = build()
    print('\n'.join(sorted(o)))
