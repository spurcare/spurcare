#!/usr/bin/env python3
"""p2-eleftheri «Πινελιά · Ελεύθερη πινελιά»: free letters, one berry stroke.

G / Γ and the K are drawn here (no font glyphs) in a humanist sans that shares the wordmark's DNA (Ysabeau
Office): a wide round G with thinner top and bottom, an angled upper terminal and a bar that drops into a jaw;
a Γ and a K whose arm ends flare slightly; a thin neck where the K's arm leaves the stem. No container.

One brush stroke in berry does two things. It touches down lightly, with a small rounded start, in the open
space of the first letter: inside the G's mouth, below its upper terminal (never touching it), or under the end
of the Γ's arm (well clear of the Γ's stem, so the Γ can never read as F). It swells as it runs down to the K,
passes BEHIND the K's stem at full width and comes out as the K's leg, then lifts off to a rounded tip on the
baseline. Lead-in and leg lie on one gentle curve, so it reads as one stroke and as the K's leg, not as a line
crossing the letters. The espresso letters sit in front: the stroke never touches the first letter, and a
narrow knock-out gap (the halo) cuts it where it passes behind the K, so the K's stem stays whole and the mark
reads the same in one colour (the -mono files). The upper edge of the stroke meets the K's stem at the same
point as the lower edge of the arm: a true K vertex. The leg is the same in both scripts.

16-32 px (-small): the same letters, heavier, cut out of a softly rounded espresso tile, with a heavier stroke.
-small-dark (for dark tabs and avatars): the same drawing as an ivory tile with the letters cut out and the
stroke in berry, used as it is instead of the automatic swap.

`python3 build.py` regenerates every SVG and concept.json."""
import json, math, os, sys
sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk

HERE = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY, IVORY, ROSE = '#2B2220', '#7A2E44', '#FAF6F1', '#D9A9A0'
H = 100.0
F = gk._fmt

# ================================================================ geometry: vectors, cubic centrelines, the brush
def P(p): return f"{F(p[0])} {F(p[1])}"
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def mul(a, k): return (a[0] * k, a[1] * k)
def norm(a):
    l = math.hypot(*a); return (a[0] / l, a[1] / l)
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def dirdeg(deg):
    r = math.radians(deg); return (math.cos(r), math.sin(r))

def bez(seg, t):
    p0, p1, p2, p3 = seg; mt = 1 - t
    return (mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1])

def bezd(seg, t):
    p0, p1, p2, p3 = seg; mt = 1 - t
    return (3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0]),
            3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1]))

class Curve:
    """arc-length parametrised chain of cubic segments."""
    def __init__(self, segs, n=600):
        self.segs = segs
        self.tab = []          # (s, j, t)
        s = 0.0
        for j, sg in enumerate(segs):
            prev = bez(sg, 0)
            for i in range(n + 1):
                t = i / n
                p = bez(sg, t)
                s += dist(p, prev); prev = p
                self.tab.append((s, j, t))
        self.L = s
    def at(self, s):
        s = max(0, min(self.L, s))
        lo, hi = 0, len(self.tab) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.tab[m][0] < s: lo = m
            else: hi = m
        s0, j0, t0 = self.tab[lo]; s1, j1, t1 = self.tab[hi]
        if j0 != j1 or s1 - s0 < 1e-9:
            j, t = j1, t1
        else:
            j, t = j0, t0 + (t1 - t0) * (s - s0) / (s1 - s0)
        sg = self.segs[j]
        d = bezd(sg, t)
        if math.hypot(*d) < 1e-9:
            d = sub(sg[3], sg[0])
        return bez(sg, t), norm(d)
    def s_at_x(self, x):
        """arc length where the curve (monotone in x) reaches x."""
        lo, hi = 0.0, self.L
        for _ in range(50):
            m = (lo + hi) / 2
            if self.at(m)[0][0] < x: lo = m
            else: hi = m
        return lo

def pchip(xs, ys):
    """monotone cubic (Fritsch-Carlson) through the keyframes: no overshoot, so a held width stays flat and
    the taper never bulges. -> f(x) returning (value, derivative)"""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    dl = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0], m[-1] = dl[0], dl[-1]
    for i in range(1, n - 1):
        if dl[i - 1] * dl[i] <= 0:
            m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i])
    def f(x):
        x = max(xs[0], min(xs[-1], x))
        i = max(0, min(n - 2, next((k for k in range(n - 1) if x <= xs[k + 1]), n - 2)))
        hi = h[i]; t = (x - xs[i]) / hi
        v = ((2 * t**3 - 3 * t * t + 1) * ys[i] + (t**3 - 2 * t * t + t) * hi * m[i]
             + (-2 * t**3 + 3 * t * t) * ys[i + 1] + (t**3 - t * t) * hi * m[i + 1])
        dv = ((6 * t * t - 6 * t) * ys[i] + (3 * t * t - 4 * t + 1) * hi * m[i]
              + (-6 * t * t + 6 * t) * ys[i + 1] + (3 * t * t - 2 * t) * hi * m[i + 1]) / hi
        return v, dv
    return f

def _arc(c, r, a0, a1):
    """cubic pieces of the circle (c, r) from angle a0 to a1 (radians, signed sweep) -> 'C..' string."""
    sweep = a1 - a0
    n = max(1, int(math.ceil(abs(sweep) / (math.pi / 2) - 1e-9)))
    out = ''
    for i in range(n):
        b0 = a0 + sweep * i / n; b1 = a0 + sweep * (i + 1) / n
        k = 4 / 3 * math.tan((b1 - b0) / 4) * r
        p0 = (c[0] + r * math.cos(b0), c[1] + r * math.sin(b0))
        p3 = (c[0] + r * math.cos(b1), c[1] + r * math.sin(b1))
        c1 = (p0[0] - k * math.sin(b0), p0[1] + k * math.cos(b0))
        c2 = (p3[0] + k * math.sin(b1), p3[1] - k * math.cos(b1))
        out += f"C{P(c1)} {P(c2)} {P(p3)}"
    return out

def _sweep_through(a_from, a_to, a_via):
    """signed sweep from a_from to a_to that passes through a_via."""
    def nrm(a): return (a + 2 * math.pi) % (2 * math.pi)
    ccw = nrm(a_to - a_from)
    via = nrm(a_via - a_from)
    return ccw if via <= ccw else ccw - 2 * math.pi

def brush(segs, prof, n=40, start='round', end='round'):
    """Filled outline of a brush stroke: the envelope of disks of diameter w(s) swept along the centerline.
    prof: [(frac, width), ...] keyframes along the arc length (monotone cubic between them)."""
    C = Curve(segs)
    L = C.L
    f = pchip([p[0] for p in prof], [p[1] for p in prof])
    def side(s, sg):
        c, T = C.at(s)
        w, dw = f(s / L)
        r = w / 2; rp = max(-0.95, min(0.95, dw / (2 * L)))
        N = (-T[1], T[0])
        q = math.sqrt(1 - rp * rp)
        return (c[0] + r * (-rp * T[0] + sg * q * N[0]), c[1] + r * (-rp * T[1] + sg * q * N[1]))
    def chain(sg, s0, s1):
        out = ''
        ss = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
        e = (s1 - s0) / n * 0.02
        pts = [side(s, sg) for s in ss]
        ds = [mul(sub(side(min(L, s + e), sg), side(max(0, s - e), sg)), 1 / ((min(L, s + e) - max(0, s - e)))) for s in ss]
        for i in range(n):
            h = ss[i + 1] - ss[i]
            c1 = add(pts[i], mul(ds[i], h / 3)); c2 = sub(pts[i + 1], mul(ds[i + 1], h / 3))
            out += f"C{P(c1)} {P(c2)} {P(pts[i + 1])}"
        return pts[0], pts[-1], out
    a0, a1, up = chain(+1, 0, L)
    b0, b1, dn = chain(-1, L, 0)
    d = f"M{P(a0)}" + up
    ce, Te = C.at(L)
    re = f(1)[0] / 2
    if end == 'round':
        ang = lambda p: math.atan2(p[1] - ce[1], p[0] - ce[0])
        aa, bb, ff = ang(a1), ang(b0), math.atan2(Te[1], Te[0])
        d += _arc(ce, re, aa, aa + _sweep_through(aa, bb, ff))
    else:
        d += f"L{P(b0)}"
    d += dn
    cs, Ts = C.at(0)
    rs = f(0)[0] / 2
    if start == 'round':
        ang = lambda p: math.atan2(p[1] - cs[1], p[0] - cs[0])
        aa, bb, ff = ang(b1), ang(a0), math.atan2(-Ts[1], -Ts[0])
        d += _arc(cs, rs, aa, aa + _sweep_through(aa, bb, ff))
    d += 'Z'
    return gk.simplify(d)

def oval(cx, cy, rx, ry, k=0.5523):
    """an oval as 4 cubics; k > 0.5523 is squarer (a superellipse-like contour)."""
    return (f"M{P((cx + rx, cy))}"
            f"C{P((cx + rx, cy + k * ry))} {P((cx + k * rx, cy + ry))} {P((cx, cy + ry))}"
            f"C{P((cx - k * rx, cy + ry))} {P((cx - rx, cy + k * ry))} {P((cx - rx, cy))}"
            f"C{P((cx - rx, cy - k * ry))} {P((cx - k * rx, cy - ry))} {P((cx, cy - ry))}"
            f"C{P((cx + k * rx, cy - ry))} {P((cx + rx, cy - k * ry))} {P((cx + rx, cy))}Z")

def halfplane(p, dvec, side=1, R=2000):
    """the half-plane to the left (side=1) or right (-1) of the line through p along dvec (y down)."""
    u = norm(dvec); nrm = (u[1] * side, -u[0] * side)
    a = add(p, mul(u, -R)); b = add(p, mul(u, R))
    return gk.polygon([a, b, add(b, mul(nrm, R)), add(a, mul(nrm, R))])

def band(a, b, w):
    """a straight band of width w along a->b (butt ends)."""
    u = norm(sub(b, a)); nn = (-u[1] * w / 2, u[0] * w / 2)
    return gk.polygon([add(a, nn), add(b, nn), sub(b, nn), sub(a, nn)])

def offset(d, r):
    """grow (r>0) a shape by r using a round-join stroke."""
    if r == 0: return d
    s = gk.stroke(d, 2 * abs(r), cap='round', join='round')
    return gk.union(d, s) if r > 0 else gk.subtract(d, s)

def line_x(p, u, x):
    """point on the line p + t u where it reaches x."""
    return add(p, mul(u, (x - p[0]) / u[0]))

def line_y(p, u, y):
    return add(p, mul(u, (y - p[1]) / u[1]))

def drop_crumbs(d, min_area):
    """remove tiny islands left by the halo cuts."""
    import pathops
    p = gk.d_to_path(d)
    keep = []
    for c in p.contours:
        q = pathops.Path(); pen = q.getPen()
        c.draw(pen)
        keep.append((abs(q.area), gk.path_to_d(q)))
    if all(a >= min_area for a, _ in keep):
        return d
    out = pathops.Path()
    for a, d2 in keep:
        if a >= min_area:
            gk.d_to_path(d2).draw(out.getPen())
    out.simplify(fix_winding=True)
    return gk.path_to_d(out)


# ================================================================ the drawn letters

def G_letter(S):
    """humanist G, ink from x=0: a wide round ring (sides w, top and bottom h, so it has the wordmark's gentle
    contrast), an upper terminal cut on a slant (term_cut deg), a bar that turns down into a jaw.
    -> (d, info)"""
    W, o, w, h = S['W'], S['o'], S['w'], S['h']
    cx, cy = W / 2, -H / 2
    outer = oval(cx, cy, W / 2, H / 2 + o, S['k_out'])
    ring = gk.subtract(outer, oval(cx, cy, W / 2 - w, H / 2 + o - h, S['k_in']))
    bar_top = S['y_bar'] - S['bar_h'] / 2
    a = math.radians(S['term'])
    pt = (cx + W / 2 * math.cos(a), cy - (H / 2 + o) * math.sin(a))
    # the mouth stops a hair below the bar's top edge: coincident edges upset the boolean ops
    mouth = gk.intersect(halfplane(pt, dirdeg(-S['term_cut']), side=-1), gk.rect(cx, -200, 300, 200.37 + bar_top))
    G = gk.subtract(ring, mouth)
    bl = W - W * S['bar_len']
    wj = S['w_jaw']
    jaw = gk.union(gk.rect(W - wj, bar_top, wj, -bar_top - 10), gk.rect(bl, bar_top, W - bl + 5, S['bar_h']))
    G = gk.union(G, gk.intersect(jaw, outer))
    assert gk.area(G) > 0.8 * gk.area(ring), 'G boolean failed'
    # the terminal's lower (inner) corner: where the cut line meets the inner contour
    u = dirdeg(-S['term_cut'])
    lo, hi = 0.0, 40.0
    rin = (W / 2 - w, H / 2 + o - h)
    for _ in range(40):
        m = (lo + hi) / 2
        q = sub(pt, mul(u, m))
        if ((q[0] - cx) / rin[0]) ** 2 + ((q[1] - cy) / rin[1]) ** 2 > 1: lo = m
        else: hi = m
    return G, dict(right=W, cx=cx, bar_top=bar_top, term=pt, term_in=sub(pt, mul(u, lo)))

def Gamma_letter(S):
    """Γ: stem w; arm h thick at the stem, flaring to h * gam_flare at its end; the end cut almost upright,
    leaning back (gam_cut deg from the horizontal) so the cap line is the shortest edge."""
    w, h, e = S['w'], S['h_arm'], S['gam_arm']
    he = h * S['gam_flare']
    dx = he / math.tan(math.radians(S['gam_cut']))
    arm = gk.polygon([(0, -H), (e, -H), (e + dx, -H + he), (w, -H + h), (0, -H + h)])
    d = gk.union(gk.rect(0, -H, w, H), arm)
    return d, dict(right=e, right_low=e + dx, corner=(w, -H + h), arm_end=(e + dx / 2, -H + he / 2))

def K_letter(S, xk):
    """the K's stem and arm (its leg is the brush). The arm's lower edge runs from the vertex V on the stem's
    right edge to the outer corner on the cap line; its width grows from a thin neck at the stem (arm_neck) to
    arm_top at the cap line, where it is cut flat. -> (d, V)"""
    w = S['w']
    V = (xk + w, S['yV'])
    B1 = (xk + S['kw'], -H)
    u = norm(sub(B1, V))
    n = (u[1], -u[0])                       # normal pointing up-left
    if n[0] > 0: n = mul(n, -1)
    p0 = add(V, mul(n, S['arm_neck']))       # upper edge, at the neck
    p1 = add(B1, mul(n, S['arm_top']))       # upper edge, at the top
    v = norm(sub(p1, p0))
    U0 = line_x(p0, v, xk + w - 2)
    B0 = line_y(p0, v, -H)
    arm = gk.polygon([(xk + w - 2, V[1]), V, B1, B0, U0])
    st = gk.rect(xk, -H, w, H)
    return gk.union(st, arm), V

def sp(S, key, script):
    """a per-script stroke parameter (key_latin / key_greek)."""
    return S[f'{key}_{script}']

def stroke_segs(S, A, V, xk, script='latin'):
    """the brush's centreline: from its visible start A (in the first letter's open space) through C, the point
    whose upper edge is the K vertex V (direction am there), to the tip T on the baseline (direction a1).
    am, a1 and the leg are shared by both scripts, so the K's leg is the same; only the lead-in differs."""
    pf = S['prof']
    a0, am_, a1 = sp(S, 'a0', script), S['am'], S['a1']
    k0, kc, kc2, k1 = (S[k] for k in ('k0', 'kc', 'kc2', 'k1'))
    hw = pf['wmax'] / 2
    am = math.radians(am_)
    C = add(V, mul((-math.sin(am), math.cos(am)), hw))
    T = (xk + S['leg'], -pf['tip'] / 2)
    L1, L2 = dist(A, C), dist(C, T)
    return [(A, add(A, mul(dirdeg(a0), L1 * k0)), sub(C, mul(dirdeg(am_), L1 * kc)), C),
            (C, add(C, mul(dirdeg(am_), L2 * kc2)), sub(T, mul(dirdeg(a1), L2 * k1)), T)]

def stroke_profile(S, segs):
    """width keyframes (fraction of the run, width): a light rounded touch-down (w0) at the start, swelling to
    the full press (wmax) just before the K's stem, held through the stem into the leg, then the lift to the
    rounded tip. The leg's keyframes are fractions of the leg's own run, so the leg is the same in both scripts."""
    pf = S['prof']
    L, Lc = Curve(segs).L, Curve(segs[:1]).L
    c = Lc / L
    kf = [(0.0, pf['w0']), (c * pf['swell'], pf['wmax'])]
    kf += [(c + (1 - c) * f, w) for f, w in pf['leg']] + [(1.0, pf['tip'])]
    return kf, c

def stroke_start(S, script, fi):
    """the visible start: Latin inside the G's mouth, set from the terminal's inner corner; Greek under the end
    of the Γ's arm, set from the arm's lower end corner."""
    if script == 'latin':
        return add(fi['term_in'], S['A_latin'])
    return add((fi['right'], -H + S['h_arm'] * S['gam_flare']), S['A_greek'])

def pair(script, S):
    """-> (espresso letters, berry stroke, info)."""
    if script == 'latin':
        first, fi = G_letter(S)
        xk = fi['right'] + S['g']['latin']
    else:
        first, fi = Gamma_letter(S)
        xk = fi['right'] + S['g']['greek']
    A = stroke_start(S, script, fi)
    K, V = K_letter(S, xk)
    segs = stroke_segs(S, A, V, xk, script)
    prof, c = stroke_profile(S, segs)
    B = brush(segs, prof)
    # the stroke never touches the first letter (no chipped G, no F / Π): it starts in the open, clear of its halo
    assert gk.area(gk.intersect(B, offset(first, S['halo'] + S['clear']))) < 0.01, f'{script}: stroke touches the first letter'
    E = gk.union(first, K)
    Bv = gk.subtract(B, offset(E, S['halo']))
    Bv = drop_crumbs(Bv, 4.0)
    return E, Bv, dict(xk=xk, V=V, segs=segs, A=A, first=fi, B=B, prof=prof, c=c)


# ================================================================ monogram specs (cap height 100)

# The stroke: A_* places its visible start (Latin: from the G terminal's inner corner, inside the mouth; Greek:
# from the lower end corner of the Γ's arm), a0_* is its direction there; am at the K's stem and a1 at the tip
# are shared, so the leg is the same in both scripts. clear: the start's extra distance beyond the halo.
REG = dict(w=11.8, h=9.4, W=84.0, o=1.5, k_out=0.565, k_in=0.60, term=42.0, term_cut=62.0,
           y_bar=-40.0, bar_h=9.6, bar_len=0.36, w_jaw=11.8,
           h_arm=9.8, gam_arm=44.0, gam_flare=1.10, gam_cut=80.0,
           kw=52.0, arm_neck=7.6, arm_top=12.6, yV=-55.0,
           g={'latin': 9.0, 'greek': 21.0}, halo=3.2, clear=1.0,
           A_latin=(-1.2, 7.2), A_greek=(0.0, 13.0), a0_latin=24.0, a0_greek=41.0,
           am=38.0, a1=48.0, k0=0.35, kc=0.35, kc2=0.36, k1=0.30, leg=52.0,
           prof=dict(w0=6.5, wmax=14.0, swell=0.83, tip=4.6,
                     leg=[(0.375, 14.0), (0.69, 11.4), (0.89, 7.6)]))
SMALL = dict(REG, w=16.0, h=13.0, W=82.0, term=44.0, y_bar=-38.0, bar_h=12.8, w_jaw=16.0,
             h_arm=13.2, gam_arm=40.0, kw=50.0, arm_neck=10.6, arm_top=16.0, yV=-57.0,
             g={'latin': 8.0, 'greek': 24.0}, halo=4.6, clear=0.6, leg=50.0,
             A_latin=(4.0, 8.0), A_greek=(2.0, 11.0), a0_latin=18.0, a0_greek=41.0,
             prof=dict(w0=8.0, wmax=17.5, swell=0.8, tip=6.6,
                       leg=[(0.45, 17.5), (0.74, 14.6), (0.91, 10.0)]))
PAD = 0.05
TILE = dict(fill=0.86, radius=0.22)    # letters' width (or height) share of the tile, corner radius / side
SMALL_STROKE = ROSE                    # the stroke's colour on the espresso tile (berry's dark-background pair)


# ================================================================ wordmark

WM = dict(font='YsabeauOffice', wght=380, track=0.26,
          first_wght=560, first_scale=0.38, first_track=0.55, first_gap=0.44,
          k_yj=0.5, k_leg_from=0.16, k_curve=-0.05)
# optical kerning (px at size 100, added after glyph i), judged by eye at large size
KERN = {
    # K-E, E-R, R-A, A-M, M-I, I-D, D-A, A-S
    'KERAMIDAS': {0: -1.5, 1: -2.5, 2: -1.5, 3: -0.5, 4: -1.0, 5: -1.0, 6: -2.5, 7: -3.0},
    # Κ-Ε, Ε-Ρ, Ρ-Α, Α-Μ, Μ-Ι, Ι-Δ, Δ-Α, Α-Σ
    'ΚΕΡΑΜΙΔΑΣ': {0: -1.5, 1: -2.5, 2: -3.5, 3: -0.5, 4: -1.0, 5: -1.5, 6: -2.5, 7: -3.0},
    # first names (px at their own size): G-I, I-O, O-R, R-G, G-O, O-S / Γ-Ι, Ι-Ω, Ω-Ρ, Ρ-Γ, Γ-Ο, Ο-Σ
    'GIORGOS': {0: 0.0, 1: -0.5, 2: 0.0, 3: -0.5, 4: 0.0, 5: 0.0},
    'ΓΙΩΡΓΟΣ': {0: -1.5, 1: -0.3, 2: 0.0, 3: -1.5, 4: -1.2, 5: 0.0},
}
NAMES = {'latin': ('KERAMIDAS', 'GIORGOS'), 'greek': ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')}

def font_glyph(ch, wght, size):
    return gk.text(ch, WM['font'], size, variations={'wght': wght})['glyphs'][0]['d']

def stem_width(wght, size):
    b = gk.bbox(font_glyph('I', wght, size)); return b[2] - b[0]

def word_K(cap, sw, width):
    """the wordmark K / Κ, drawn to match the mark: stem sw, arm leaving the stem at k_yj of the cap height,
    and a brush leg that springs from the arm, holds the stem's width for most of its run, bows slightly like
    the mark's stroke and lifts off in a rounded tip on the baseline (0.36 of the stem, as in the mark). -> (stem + arm, leg)"""
    arm_w = sw * 0.9; leg_w = sw * 1.04; arm_top = arm_w * 1.12; tip = max(0.9, sw * 0.36)
    st = gk.rect(0, -cap, sw, cap)
    J = (sw * 0.5, -cap * WM['k_yj'])
    A1 = (width * 0.96 - arm_top / 2, -cap)
    u = norm(sub(A1, J))
    arm = gk.intersect(band(sub(J, mul(u, cap)), add(A1, mul(u, cap)), arm_w), gk.rect(0, -cap, width * 2, cap))
    S0 = add(J, mul(u, cap * WM['k_leg_from']))
    T = (width - tip / 2, -tip / 2)
    v = norm(sub(T, S0)); nn = (v[1], -v[0])
    mid = add(mul(add(S0, T), 0.5), mul(nn, WM['k_curve'] * dist(S0, T)))
    segs = [(S0, add(S0, mul(sub(mid, S0), 0.66)), add(T, mul(sub(mid, T), 0.66)), T)]
    leg = brush(segs, [(0, leg_w), (0.70, leg_w), (0.86, leg_w * 0.66), (1.0, tip)], start='butt')
    leg = gk.subtract(leg, gk.subtract(halfplane(J, u, side=1), gk.rect(-1, -cap, sw + 1, cap)))
    leg = gk.subtract(leg, gk.union(st, arm))          # the leg butts against the arm: no berry over espresso
    return gk.union(st, arm), leg

def surname(s, size=100, track=None, kern=None):
    """-> (espresso letters, the K's leg, cap height)"""
    v = {'wght': WM['wght']}
    track = WM['track'] if track is None else track
    adj = dict(KERN.get(s, {})); adj.update((kern or {}).get(s, {}))
    r = gk.text(s, WM['font'], size, tracking=track, variations=v, adjust=adj)
    cap = gk.font_metrics(WM['font'], size, v)['cap_height']
    sw = stem_width(WM['wght'], size)
    esp, legs = [], []
    for g in r['glyphs']:
        if g['char'] in 'KΚ':
            b = gk.bbox(g['d'])
            e, l = word_K(cap, sw, b[2] - b[0])
            esp.append(gk.translate(e, b[0], 0)); legs.append(gk.translate(l, b[0], 0))
        elif g['d']:
            esp.append(g['d'])
    return gk.union(*esp), gk.union(*legs), cap

def first_name(s, ref_bbox, cap, size=100, scale=None, track=None, gap=None, wght=None):
    """the first name, centred over the surname; gap from the surname's cap line to its baseline, in caps."""
    scale = WM['first_scale'] if scale is None else scale
    r = gk.text(s, WM['font'], size * scale, tracking=WM['first_track'] if track is None else track,
                variations={'wght': WM['first_wght'] if wght is None else wght}, adjust=KERN.get(s, {}))
    bf = gk.bbox(r['d'])
    gap = WM['first_gap'] if gap is None else gap
    return gk.translate(r['d'], (ref_bbox[0] + ref_bbox[2]) / 2 - (bf[0] + bf[2]) / 2, -cap - gap * cap)

COMPACT = dict(track=0.16)
STACK = dict(mark=2.8, gap=0.95)      # the mark's letter height and the mark-to-first-name gap, in surname caps


# ================================================================ files

def square(layers, side):
    """a square viewBox of the given side, centred on the ink."""
    x0, y0, x1, y1 = gk.bbox(gk.union(*[d for d, _ in layers]))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return gk.svg(layers, (cx - side / 2, cy - side / 2, side, side))

def rounded_square(cx, cy, side, r):
    x0, y0 = cx - side / 2, cy - side / 2
    k = 0.5523 * r
    x1, y1 = x0 + side, y0 + side
    return (f"M{P((x0 + r, y0))}L{P((x1 - r, y0))}C{P((x1 - r + k, y0))} {P((x1, y0 + r - k))} {P((x1, y0 + r))}"
            f"L{P((x1, y1 - r))}C{P((x1, y1 - r + k))} {P((x1 - r + k, y1))} {P((x1 - r, y1))}"
            f"L{P((x0 + r, y1))}C{P((x0 + r - k, y1))} {P((x0, y1 - r + k))} {P((x0, y1 - r))}"
            f"L{P((x0, y0 + r))}C{P((x0, y0 + r - k))} {P((x0 + r - k, y0))} {P((x0 + r, y0))}Z")

def tile(E, B, fill=None, radius=None):
    """the -small favicon's tile: a softly rounded square with the letters cut out of it.
    -> (tile with the letters cut out, the plain square, side)"""
    fill = TILE['fill'] if fill is None else fill
    radius = TILE['radius'] if radius is None else radius
    b = gk.bbox(gk.union(E, B))
    side = max(b[2] - b[0], b[3] - b[1]) / fill
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    sq = rounded_square(cx, cy, side, radius * side)
    return gk.subtract(sq, E), sq, side

def monogram_files(script, spec, suffix='', side=None):
    """side: a common square side, so GK and ΓΚ show at the same letter size (regular files)."""
    E, B, info = pair(script, spec)
    if side is None:
        b = gk.bbox(gk.union(E, B)); side = max(b[2] - b[0], b[3] - b[1]) * (1 + 2 * PAD)
    out = {f'monogram-{script}{suffix}.svg': square([(E, ESP), (B, BERRY)], side),
           f'monogram-{script}{suffix}-mono.svg': square([(gk.union(E, B), ESP)], side)}
    return out, (E, B, info)

def small_files(script, spec):
    """-small: espresso tile, letters cut out (they show the page), stroke on the tile in SMALL_STROKE.
    -small-dark: the same drawing for dark tabs and avatars, used as it is instead of the automatic swap (which
    would put a dusty-rose stroke on an ivory tile, about 1.9:1): ivory tile, letters cut out (they show the
    dark page), stroke in berry, 8.4:1 on ivory.
    -small-mono: one colour, the tile with the letters and the stroke cut out; the knock-out gap left between
    the stroke and the K's stem keeps the stroke apart where it passes behind the stem."""
    E, B, info = pair(script, spec)
    T, sq, side = tile(E, B)
    out = {f'monogram-{script}-small.svg': square([(T, ESP), (B, SMALL_STROKE)], side),
           f'monogram-{script}-small-dark.svg': square([(T, IVORY), (B, BERRY)], side),
           f'monogram-{script}-small-mono.svg': square([(gk.subtract(T, B), ESP)], side)}
    return out, (E, B, info, side)

def common_side(spec):
    sides = []
    for script in ('latin', 'greek'):
        E, B, _ = pair(script, spec)
        b = gk.bbox(gk.union(E, B)); sides.append(max(b[2] - b[0], b[3] - b[1]))
    return max(sides) * (1 + 2 * PAD)

def build(verbose=True):
    out, rep = {}, {}
    side = common_side(REG)
    for script in ('latin', 'greek'):
        o, (E, B, info) = monogram_files(script, REG, side=side); out.update(o)
        o, (Es, Bs, infos, sside) = small_files(script, SMALL); out.update(o)
        rep[script] = (info, infos, gk.bbox(gk.union(E, B)), gk.bbox(gk.union(Es, Bs)), sside)
        sur, fst = NAMES[script]
        sd, leg, cap = surname(sur)
        fd = first_name(fst, gk.bbox(gk.union(sd, leg)), cap)
        out[f'primary-{script}.svg'] = gk.svg([(gk.union(sd, fd), ESP), (leg, BERRY)])
        cd, cleg, ccap = surname(sur, track=COMPACT['track'])
        out[f'header-compact-{script}.svg'] = gk.svg([(cd, ESP), (cleg, BERRY)])
        # stacked: the mark, the first name, the surname
        k = cap * STACK['mark'] / H
        Em, Bm = gk.scale(E, k), gk.scale(B, k)
        wb = gk.bbox(gk.union(sd, leg, fd))
        bb = gk.bbox(gk.union(Em, Bm))
        dx = (wb[0] + wb[2]) / 2 - (bb[0] + bb[2]) / 2
        dy = wb[1] - cap * STACK['gap'] - bb[3]
        Em, Bm = gk.translate(Em, dx, dy), gk.translate(Bm, dx, dy)
        # one berry stroke per lock-up: here the mark's, so the wordmark's K leg stays espresso
        out[f'stacked-{script}.svg'] = gk.svg([(gk.union(Em, sd, leg, fd), ESP), (Bm, BERRY)])
        hb = gk.bbox(gk.union(sd, leg, fd)); cb = gk.bbox(gk.union(cd, cleg))
        rep[script + '-ratio'] = ((hb[2] - hb[0]) / (hb[3] - hb[1]), (cb[2] - cb[0]) / (cb[3] - cb[1]))
    for k_, v in out.items():
        gk.write(os.path.join(HERE, k_), v)
    gk.write(os.path.join(HERE, 'concept.json'), json.dumps(CONCEPT, ensure_ascii=False, indent=2) + '\n')
    if verbose:
        for script in ('latin', 'greek'):
            info, infos, bb, bbs, sside = rep[script]
            for nm, i, b, sp_ in (('regular', info, bb, REG), ('small', infos, bbs, SMALL)):
                C = Curve(i['segs'])
                s_in = C.s_at_x(i['xk'] - sp_['halo']); s_out = C.s_at_x(i['xk'] + sp_['w'] + sp_['halo'])
                vis = s_in + C.L - s_out
                print(f"{script:5} {nm:7} K stem x={i['xk']:.1f}, vertex y={i['V'][1]:.1f}, "
                      f"mark {b[2]-b[0]:.1f} x {b[3]-b[1]:.1f} = {(b[2]-b[0])/(b[3]-b[1]):.2f}:1, "
                      f"start {i['A'][0]:.1f},{i['A'][1]:.1f}; visible run {vis:.1f}, lead-in {s_in:.1f} ({s_in / vis:.0%})")
            print(f"{script:5} tile side {sside:.1f}: letters {(bbs[3]-bbs[1]) / sside * 16:.1f} px tall at 16 px")
            r, rc = rep[script + '-ratio']
            print(f"{script:5} primary {r:.2f}:1, compact {rc:.2f}:1")
    return out

CONCEPT = {
    'key': 'p2-eleftheri',
    'name': 'Πινελιά · Ελεύθερη πινελιά',
    'idea_el': ('Τα αρχικά στέκονται ελεύθερα, χωρίς κύκλο ή πλαίσιο, και τα δένει μία μόνο μπορντό πινελιά: '
                'ξεκινά μέσα στο άνοιγμα του G (ή κάτω από την άκρη της πάνω γραμμής του Γ), περνά πίσω από τον '
                'κορμό του Κ και γίνεται το πόδι του. Ακουμπά απαλά, γεμίζει και κλείνει σε στρογγυλή μύτη, όπως ένα '
                'πινέλο μακιγιάζ που πατά και σηκώνεται, και η ίδια πινελιά υπάρχει διακριτικά και στο Κ του επωνύμου.'),
    'fonts': [
        {'family': 'Ysabeau Office',
         'settings': ('wordmark only; the monogram letters are drawn, with its proportions. Surname wght 380, '
                      'capitals, tracking +0.26 em (header-compact +0.16 em), optical kerning set by eye pair by pair in '
                      'both scripts (K-E, E-R, R-A, A-M, M-I, I-D, D-A, A-S; Κ-Ε, Ε-Ρ, Ρ-Α, Α-Μ, Μ-Ι, Ι-Δ, Δ-Α, Α-Σ; '
                      'D-A / Δ-Α and A-S / Α-Σ -2.5 / -3.0, E-R / Ε-Ρ -2.5 at size 100). K / Κ replaced by a drawn K: font '
                      'stem width, arm at 0.9 of the stem, leg drawn as the same brush as the mark (springs from the arm, '
                      'holds the stem width for 70 % of its run, then lifts to a rounded tip 0.36 of the stem wide, as in '
                      'the mark); berry in primary / header-compact, espresso in stacked. First name above, wght 560, 0.38 '
                      'of the surname size, tracking +0.55 em, gap 0.44 cap height.'),
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': (
        'No container. Monogram letters drawn in code (cap height 100), with the wordmark\'s proportions and gentle '
        'contrast. G: wide round humanist G, 84 wide (0.84 of the cap height), near-elliptic outer contour (handle '
        '0.565), sides 11.8, top and bottom 9.4, upper terminal at 42 degrees cut on a 62-degree slant, bar 9.6 at 0.40 '
        'cap height turning down into a jaw (low enough to leave the mouth open for the stroke). Γ: stem 11.8, arm 44 '
        'long, 9.8 thick at the stem flaring to 10.8 at its end, end cut almost upright and leaning back (80 degrees); '
        'cap-line gap to the K 21. K: stem 11.8; arm from a thin neck (7.6) at the stem to 12.6 at the cap line, cut '
        'flat there, reach 52. The K has no espresso leg: its leg is the one berry stroke. '
        'Stroke: a two-piece cubic centreline with a visible, light rounded start, in open space, never touching the '
        'first letter (build.py checks it stays clear of the letter by the knock-out gap plus 1). Latin: it starts '
        'inside the G\'s mouth, 7 below the inner corner of the upper terminal, and leaves at 24 degrees, 30 degrees '
        'flatter than the G\'s arc at the terminal (54 degrees), so it reads as a stroke and never as the arc '
        'continuing or a chip of the G. Greek: it starts 13 below the lower end corner of the Γ\'s arm and leaves at '
        '41 degrees, so the Γ\'s stem below the arm stays clean (no F), the arm stays open (no Π) and the stroke '
        'crosses only the K, not the pair. In both it passes behind the K stem at 38 degrees, its upper edge meeting '
        'the stem\'s right edge at the same point as the arm\'s lower edge (55 % of the cap height: one K vertex), and '
        'lands on the baseline at 48 degrees, 52 right of the stem\'s left edge. The leg is identical in both scripts; '
        'the lead-in before the stem is 32 % (Latin) and 31 % (Greek) of the visible stroke, so in both it reads as '
        'the K\'s leg reaching back to the first letter. Outline: the exact envelope of disks swept along the curve, '
        'width on a monotone cubic: 6.5 at the start (a light touch), swelling to 14 just before the K stem (the '
        'press, a little heavier than the 11.8 stems), held through the stem and the first 37 % of the leg, then '
        'lifted to a 4.6 rounded tip. The curve is gentle: from 24 degrees at the start to 48 at the tip in Latin, '
        'between 38 and 48 degrees all the way in Greek. '
        'One colour (the -mono files, and any foil, blind or one-ink use): letters and stroke in the same ink, nothing '
        'added or removed; the stroke sits behind the letters, cut back by a 3.2 knock-out gap (2.6 % of the mark\'s '
        'width) all round the K, so the K\'s stem stays whole and the gap keeps the lead-in and the leg apart from it: '
        'the stroke still reads as passing behind the stem. Because the stroke never touches the G or Γ, the first '
        'letter is whole in one colour too. GK and ΓΚ share one scale in the regular files. Free mark 1.43:1 (Latin) '
        'and 1.19:1 (Greek), used from 48 px up. '
        '-small (16-32 px): the same construction heavier (stem 16, W 82, terminal at 44 degrees, bar at 0.38, Γ-K '
        'cap gap 24; stroke 8 at the start, 17.5 at the press held through 45 % of the leg, 6.6 tip; knock-out 4.6), '
        'the letters cut out of a softly rounded espresso tile (corner radius 0.22 of the side, letters filling 86 % '
        'of it) with the stroke in dusty rose; letters about 10 px (GK) and 12 px (ΓΚ) tall at 16 px. '
        '-small-dark (dark tabs, dark avatars): the same drawing as an ivory tile with the letters cut out (they show '
        'the dark page) and the stroke in berry, 8.4:1 on ivory, used as it is instead of the automatic swap (which '
        'would put dusty rose on ivory, about 1.9:1). -small-mono (one colour at favicon size): the espresso tile with '
        'the letters and the stroke cut out; the 4.6 knock-out between the stroke and the K\'s stem stays as tile, so '
        'stroke and stem stay apart. favicon-compare.png shows the tile, the dark tile and the free mark at real 16 / '
        '32 / 48 px. '
        'Wordmark: Ysabeau Office capitals with the drawn K, surname dominant, first name small above. primary-* for '
        'the desktop header (6.1:1), header-compact-* surname only for the 26 px mobile header, stacked-* mark (2.8 x '
        'cap height) above first name and surname with an espresso K leg so the lock-up has one berry stroke. Two flat '
        'colours (espresso #2B2220, berry #7A2E44; the -small tile uses dusty rose #D9A9A0, berry\'s dark-background '
        'pair, and the -small-dark tile is ivory #FAF6F1).'),
    'weaknesses': [
        'The Latin free mark is 1.43:1, not the 1.3:1 asked for: the wide humanist G (0.84 of the cap height) and a K '
        'of normal width cannot both fit 1.3 without condensing one of them. In a round avatar the letters fill about '
        '62 % of the square; at 16-32 px the tile solves it.',
        'The stroke now starts in the open with a visible rounded touch, so in one colour the K\'s stem splits it into '
        'two shapes (a short lead-in under the G\'s terminal or the Γ\'s arm, and the leg). They read as one stroke '
        'passing behind the stem, but the one-colour mark has four pieces instead of three.',
        'The K\'s leg comes out from behind the stem, separated from it by the knock-out gap, so the K\'s lower '
        'junction is open by about 6 units at the stem; in colour it reads as a leg coming from behind the stem, in '
        'one colour the K looks slightly stencilled.',
        'To leave room in the G\'s mouth for the stroke, the G\'s bar sits at 0.40 of the cap height (0.38 in -small), '
        'a little lower than a typical humanist G, and the upper terminal ends a little higher (42 degrees).',
        'A tapered diagonal through a stem can still suggest a cut or a blade to some readers. The fuller press, the '
        'light rounded start, the rounded 4.6 tip and the gentler curve make it read as a brush stroke more than in '
        'the last round, but the shape family is the same.',
        'On the espresso tile the dusty-rose leg is quieter than the ivory letters (about 7.5:1 against 15:1 on the '
        'tile), so at 16 px the K\'s leg is a little lighter than its stem and arm; it is held at full width (wider '
        'than the stem) for most of its run so the K still reads. At 16 px the lead-in is only a pixel or two.',
        'The halo gaps (3.2 units, under 1 px below about 48 px) fill in on the free mark at 16-32 px, which is why the '
        'tile must be used there.',
        'The wordmark keeps round 1\'s setup (Ysabeau Office 380, first name above, K leg as a brush); only spacing and '
        'the leg\'s weight and tip changed, so it may sit close to the other Πινελιά wordmarks.',
        'header-compact-* (surname only) is about 9.8-10:1, slightly above the roughly 9:1 guide (about 19 px tall in '
        'the 390 px mobile header). In primary-* the first name is about 8 px tall at 38 px.',
    ],
}

if __name__ == '__main__':
    build()
