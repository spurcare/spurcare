#!/usr/bin/env python3
"""p1-sfragida «Πινελιά · Σφραγίδα»: a solid berry seal with GK / ΓΚ cut out as negative space.

The letters are drawn here (not typed): one stroke system (stem S, horizontals T, arm A at cap 100), one
cut direction (every cut runs parallel to the K's arm), and one brush-tip leg: the exact envelope of a disc
moving along a straight axis (about 45 degrees, mirroring the arm), its radius swelling a little and then
narrowing into a round tip that sits on the axis and dips just under the baseline. Both sides are
mirror-symmetric, so the tip points along the stroke.

The link: the first letter takes over the K's stem.
  * GK: the K's stem is the G's jaw. The G's bar runs into it with its lower edge on the K's crotch line, and
    the leg's lower edge leaves the stem on that same line: through the stem the bar runs on into the brush.
  * ΓΚ: the Γ's arm runs on over the K, and the K's stem gives way under it: the stem's top is sliced off
    on the line of the K's arm, far below the arm (a wedge, never a thin cut), and the arm's end stops one
    channel short of the K's arm, cut parallel to it. If that channel ever fills in, the arm meets the K's
    arm (a "7"), never the stem, so the pair cannot close into a Π. ΓΚ is drawn 6% taller than GK with the
    same stroke widths, so the two marks look the same size in the seal.

Wordmark: KERAMIDAS / ΚΕΡΑΜΙΔΑΣ in Commissioner (FLAR 60: a light flare, halfway between the flared font and
the square-cut seal letters), the K / Κ leg rebuilt as the same brush stroke; optical kerning per pair.
Header: a lock-up with the seal (primary), and a seal + surname cut for the 26 px mobile header
(header-compact).

`python3 build.py` regenerates every SVG and concept.json."""
import copy, json, math, os, sys
sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.svgLib.path import parse_path

HERE = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
H = 100.0
F = gk._fmt


# ------------------------------------------------------------------ geometry helpers

def P(p):
    return f"{F(p[0])} {F(p[1])}"


def unit(v):
    l = math.hypot(*v)
    return (v[0] / l, v[1] / l)


def add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k)


def halfplane(p, v, q, L=3000):
    """a big polygon: the side of the line (through p, along v) that contains q."""
    ux, uy = unit(v)
    nx, ny = -uy, ux
    if (q[0] - p[0]) * nx + (q[1] - p[1]) * ny < 0:
        nx, ny = -nx, -ny
    a, b = (p[0] - ux * L, p[1] - uy * L), (p[0] + ux * L, p[1] + uy * L)
    return gk.polygon([a, b, (b[0] + nx * L, b[1] + ny * L), (a[0] + nx * L, a[1] + ny * L)])


def line_x(p, v, y):
    return p[0] + (y - p[1]) * v[0] / v[1]


def line_y(p, v, x):
    return p[1] + (x - p[0]) * v[1] / v[0]


def centroid(d):
    pen = StatisticsPen()
    parse_path(d, pen)
    return pen.meanX, pen.meanY


def run(d, y, x0=-50, x1=600):
    """ink of d on the horizontal line y -> bbox or None."""
    s = gk.intersect(d, gk.rect(x0, y, x1 - x0, 0.2))
    return gk.bbox(s) if s else None


def bez(c, t):
    p0, p1, p2, p3 = c
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


# ------------------------------------------------------------------ the brush stroke

def brush(S, C, w0, wm, r, tm=0.42, bow=0.0, q=1.0, back=20.0, n=24):
    """The brush-tip stroke: the exact envelope of a disc moving along a gently bowed axis from S to C, its
    radius swelling from w0/2 to wm/2 (at fraction tm of the axis) and then narrowing (convex, cos^q) to r.
    The last disc, centred on C, is the round tip. Sides are Hermite cubics with exact tangents; the start
    runs `back` units straight back (hidden in the junction). bow: sideways bow of the axis, fraction of its
    length, + = to the left of S->C on screen."""
    L = math.hypot(C[0] - S[0], C[1] - S[1])
    ux, uy = unit((C[0] - S[0], C[1] - S[1]))
    lx, ly = uy, -ux
    ctrl = (S, (S[0] + (C[0] - S[0]) / 3 + lx * bow * L, S[1] + (C[1] - S[1]) / 3 + ly * bow * L),
            (S[0] + 2 * (C[0] - S[0]) / 3 + lx * bow * L, S[1] + 2 * (C[1] - S[1]) / 3 + ly * bow * L), C)
    N = 800
    pts = [bez(ctrl, i / N) for i in range(N + 1)]
    acc = [0.0]
    for i in range(1, N + 1):
        acc.append(acc[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    Ls = acc[-1]

    def at(s):
        s = max(0.0, min(Ls, s))
        lo, hi = 0, N
        while hi - lo > 1:
            m = (lo + hi) // 2
            lo, hi = (m, hi) if acc[m] < s else (lo, m)
        f = 0 if acc[hi] == acc[lo] else (s - acc[lo]) / (acc[hi] - acc[lo])
        return (pts[lo][0] + f * (pts[hi][0] - pts[lo][0]), pts[lo][1] + f * (pts[hi][1] - pts[lo][1]))

    sm, r0, rm = tm * Ls, w0 / 2, wm / 2

    def rho(s):
        if s <= sm:
            return r0 + (rm - r0) * math.sin(math.pi / 2 * s / sm)
        u = (s - sm) / (Ls - sm)
        return r + (rm - r) * math.cos(math.pi / 2 * min(1.0, u)) ** q

    def env(s, side):
        h = 0.05
        a, b = at(s - h), at(s + h)
        t = unit((b[0] - a[0], b[1] - a[1]))
        nl = (t[1], -t[0])
        s0, s1 = max(0.0, s - h), min(Ls, s + h)
        rp = max(-0.95, min(0.95, (rho(s1) - rho(s0)) / (s1 - s0)))
        c, ro, k = at(s), rho(s), math.sqrt(1 - rp * rp) * side
        return (c[0] + ro * (-rp * t[0] + k * nl[0]), c[1] + ro * (-rp * t[1] + k * nl[1]))

    ss = [Ls * (1 - (1 - i / n) ** 1.6) for i in range(n + 1)]

    def side(sg):
        out = []
        for s in ss:
            a, b = env(max(0.0, s - 0.3), sg), env(min(Ls, s + 0.3), sg)
            out.append((env(s, sg), unit((b[0] - a[0], b[1] - a[1]))))
        return out

    Lp, Rp = side(+1), side(-1)
    # the start runs straight back along each side's own tangent (not the axis), so the visible edge leaves
    # the junction without a kink
    (pl, tl), (pr, tr) = Lp[0], Rp[0]
    bl = (pl[0] - tl[0] * back, pl[1] - tl[1] * back)
    br = (pr[0] - tr[0] * back, pr[1] - tr[1] * back)

    def herm(seq):
        o = ""
        for (p, tp), (q2, tq) in zip(seq[:-1], seq[1:]):
            l = math.hypot(q2[0] - p[0], q2[1] - p[1]) / 3
            o += f"C{P((p[0] + tp[0] * l, p[1] + tp[1] * l))} {P((q2[0] - tq[0] * l, q2[1] - tq[1] * l))} {P(q2)}"
        return o

    d = f"M{P(br)}L{P(bl)}L{P(Lp[0][0])}" + herm(Lp)
    # the tip: an arc of the last disc from the left side, round the front, to the right side
    a0 = math.atan2(Lp[-1][0][1] - C[1], Lp[-1][0][0] - C[0])
    a1 = math.atan2(Rp[-1][0][1] - C[1], Rp[-1][0][0] - C[0])
    e = unit((C[0] - at(Ls - 1)[0], C[1] - at(Ls - 1)[1]))
    fr = math.atan2(e[1], e[0])
    nrm = lambda a: (a + math.pi) % (2 * math.pi) - math.pi
    sweep = nrm(a1 - a0)
    if not (min(0, sweep) <= nrm(fr - a0) <= max(0, sweep)):
        sweep -= math.copysign(2 * math.pi, sweep)
    segs = max(2, int(abs(sweep) / (math.pi / 2)) + 1)
    da = sweep / segs
    kk = 4 / 3 * math.tan(da / 4) * r
    for i in range(segs):
        aa, ab = a0 + i * da, a0 + (i + 1) * da
        p0 = (C[0] + r * math.cos(aa), C[1] + r * math.sin(aa))
        p1 = (C[0] + r * math.cos(ab), C[1] + r * math.sin(ab))
        d += (f"C{P((p0[0] - kk * math.sin(aa), p0[1] + kk * math.cos(aa)))} "
              f"{P((p1[0] + kk * math.sin(ab), p1[1] - kk * math.cos(ab)))} {P(p1)}")
    d += herm([(p, (-t[0], -t[1])) for p, t in Rp[::-1]]) + f"L{P(br)}Z"
    return gk.simplify(d)


def leg_stroke(E, ang, ov, w0, wm, r, tm, q, back):
    """the brush leg: a straight axis running down-right at `ang` degrees below the horizontal, both sides
    mirror-symmetric about it. Its lower edge leaves the junction at E (w0 wide there); the round tip sits
    on the axis, its lowest point `ov` below the baseline (y = +ov), so the tip points along the stroke."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    S = (E[0] + d[1] * w0 / 2, E[1] - d[0] * w0 / 2)              # up-right normal: from the lower edge to the axis
    L = (ov - r - S[1]) / d[1]
    C = (S[0] + d[0] * L, S[1] + d[1] * L)
    return brush(S, C, w0, wm, r, tm=tm, bow=0.0, q=q, back=back), C


# ------------------------------------------------------------------ the letters

def K(x0, sp, sliced=False):
    """The K. Stem at x0 (S wide). Arm A wide; its lower-right edge runs from the stem's right edge at the
    crotch line y=sp['cr'] to the cap line at arm_w right of the stem. Leg: the brush stroke, its lower edge
    leaving the stem `drop` arm-widths below the crotch, its tip leg_x right of the stem, on the baseline.
    sliced: the stem's top is cut off on the line of the arm's upper-left edge (the Greek tuck)."""
    S, A = sp['S'], sp['A']
    xs = x0 + S
    p1 = (xs + sp['arm_w'], -H)                         # the arm's outer corner on the cap line
    v = unit((xs - p1[0], sp['cr'] + H))                # down-left along the arm
    nrm = (v[1], -v[0]) if v[1] * 1 < 0 else (-v[1], v[0])
    if nrm[1] > 0:
        nrm = (-nrm[0], -nrm[1])
    p2 = add(p1, nrm, A)                                # a point on the arm's upper-left edge
    arm = gk.polygon([(line_x(p2, v, -H), -H), p1, (xs - 0.5, line_y(p1, v, xs - 0.5)),
                      (xs - 0.5, line_y(p2, v, xs - 0.5))])
    stem = gk.rect(x0, -H, S, H)
    if sliced:
        # the slice: the line of the arm's upper-left edge, dropped by `slice_drop` (a small shoulder then
        # shows where the arm meets the stem; used only in the 16-32 px cut, to keep the gap 1.5 px open)
        stem = gk.intersect(stem, halfplane(add(p2, (0, sp.get('slice_drop', 0.0))), v, (x0 + 1, -1)))
    lg = sp['leg']
    # the leg's lower edge leaves the stem on the crotch line (where the arm's lower edge leaves it), so the
    # leg springs from the arm: the notch between them sits right of the stem, near half height
    E = (xs, sp['cr'] + lg.get('e', 0.0))
    leg, C = leg_stroke(E, lg['ang'], lg['ov'], S * lg['w0'], S * lg['wm'], lg['r'], lg['tm'], lg['q'], S * 1.6)
    leg = gk.intersect(leg, gk.rect(x0 + 0.5, -H - 50, 400, H + 60))
    leg = gk.subtract(leg, halfplane(p2, v, (x0 - 100, -H - 100)))
    return dict(d=gk.union(stem, arm, leg), stem=stem, arm=arm, leg=leg, xs=xs, p1=p1, p2=p2, v=v,
                up=(-v[0], -v[1]), x_right=max(p1[0], C[0] + lg['r']), tip=C)


def pair_latin(sp):
    """GK: the K's stem is the G's jaw; the G's bar runs into it, its lower edge on the crotch line, so through
    the stem the bar turns into the K's arm."""
    S, T, cr = sp['S'], sp['T'], sp['cr']
    g = sp['G']
    W = g['W']
    xs = W - S                                          # the K's stem = the G's right side
    k = K(xs, sp)
    cx, rx, ry = W / 2, W / 2, H / 2 + g['ov']
    Sg = S * g['round']                                 # round strokes a touch heavier than straight ones
    ring = gk.subtract(gk.ellipse(cx, -H / 2, rx, ry), gk.ellipse(cx, -H / 2, rx - Sg, ry - T))
    # the mouth: above the bar, right of the upper terminal's cut (parallel to the K's arm). The cut line
    # passes `gap` left of the stem at the top of the ring, so the terminal never comes nearer the stem.
    pt = (xs - g['gap'], -H - g['ov'] - 1)
    cut = {'vertical': (0.0, -1.0), 'arm': k['up']}.get(g['cut'], g['cut'])
    Tb = g.get('bar_T', T)
    yb = cr - Tb                                        # the bar's top: its lower edge is the crotch line
    mouth = gk.intersect(halfplane(pt, cut, (W + 200, yb - 1)), gk.rect(cx, -H - 20, 300, H + 20 + yb))
    G = gk.subtract(ring, mouth)
    bar = gk.rect(cx - g['bar_in'], yb, xs - cx + g['bar_in'] + 1, Tb)
    if g.get('foot'):
        # from the bowl's outer edge (at angle `foot` below the horizontal) a cubic tangent to it runs down
        # to the stem's foot on the baseline
        a = math.radians(g['foot'])
        q0 = (cx + rx * math.cos(a), -H / 2 + ry * math.sin(a))
        tq = unit((-rx * math.sin(a), ry * math.cos(a)))          # tangent, going down-left
        tq = (-tq[0], -tq[1]) if tq[1] < 0 else tq
        tq = (abs(tq[0]), tq[1])                                    # heading down-right towards the foot
        l = math.hypot(xs - q0[0], -q0[1]) * 0.5
        fil = (f"M{P(q0)}C{P((q0[0] + tq[0] * l, q0[1] + tq[1] * l))} {P((xs - l * 0.6, 0))} {P((xs, 0))}"
               f"L{P((xs + 1, 0))}L{P((xs + 1, q0[1] - 5))}L{P((q0[0], q0[1] - 5))}Z")
        G = gk.union(G, gk.subtract(fil, gk.ellipse(cx, -H / 2, rx - Sg, ry - T)))
    d = gk.union(G, bar, k['d'])
    # distance from the terminal's cut to the stem, along the cap-height band (for the report)
    term = gk.intersect(G, gk.rect(cx, -H - 5, 300, H + 5 + yb - 1))
    gap = xs - gk.bbox(term)[2] if term else None
    return d, dict(k=k, gap=gap, pt=pt)


def pair_greek(sp):
    """ΓΚ: the Γ's arm runs on over the K, whose stem is sliced off on the line of its arm; the arm stops one
    channel short of the K's arm, cut parallel to it."""
    S, T = sp['S'], sp['T']
    gm = sp['Gamma']
    xk = S + gm['counter']
    k = K(xk, sp, sliced=True)
    # the channel: parallel to the K's arm, ch wide (measured square to it), left of the arm's upper edge
    nrm = unit((k['p1'][0] - k['p2'][0], k['p1'][1] - k['p2'][1]))     # from the upper edge into the arm
    edge = add(k['p2'], nrm, -gm['ch'])
    arm = gk.intersect(gk.rect(0, -H, 400, T), halfplane(edge, k['up'], (-50, -H + T / 2)))
    d = gk.union(gk.rect(0, -H, S, H), arm, k['d'])
    # the gap under the arm: from the arm's lower edge to the sliced stem top (at its right and left edges)
    top_r = line_y(k['p2'], k['v'], xk + S) + sp.get('slice_drop', 0.0)
    top_l = line_y(k['p2'], k['v'], xk) + sp.get('slice_drop', 0.0)
    return d, dict(k=k, gap_r=top_r - (-H + T), gap_l=top_l - (-H + T), ch=gm['ch'])


# ------------------------------------------------------------------ the seal

def place(pair, sp):
    x0, _, x1, _ = gk.bbox(pair)
    cx, _ = centroid(pair)
    dx = sp['centre'] * ((x0 + x1) / 2 - cx)
    return gk.translate(pair, -(x0 + x1) / 2 + dx, H / 2 + sp['dy'])


def reach(pair):
    lo, hi = 0.0, 400.0
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gk.subtract(pair, gk.ellipse(0, 0, mid)) else (lo, mid)
    return hi


def pair_greek_sized(sp):
    """ΓΚ drawn `greek_k` times taller than GK (a flat-topped, narrower pair looks smaller than the round, wider
    GK at one cap height), with every stroke, the channel and the tip kept at GK's absolute widths."""
    k = sp.get('greek_k', 1.0)
    g = copy.deepcopy(sp)
    for key in ('S', 'T', 'A'):
        g[key] = sp[key] / k
    g['Gamma']['ch'] = sp['Gamma']['ch'] / k
    g['leg']['r'] = sp['leg']['r'] / k
    g['leg']['ov'] = sp['leg']['ov'] / k
    d, info = pair_greek(g)
    for key in ('gap_r', 'gap_l', 'ch'):
        info[key] *= k
    return gk.scale(d, k), info


def seal(sp):
    """both seals at one diameter D (the larger need)."""
    pairs, infos = {}, {}
    for sc, f in (('latin', pair_latin), ('greek', pair_greek_sized)):
        d, info = f(sp)
        pairs[sc] = place(d, sp)
        infos[sc] = info
    rho = max(reach(p) for p in pairs.values())
    D = sp.get('D') or math.ceil(2 * rho / (1 - 2 * sp['clear']))
    out = {}
    for sc, p in pairs.items():
        infos[sc].update(D=D, clear=(D / 2 - reach(p)) / D)
        out[sc] = gk.translate(gk.subtract(gk.ellipse(0, 0, D / 2), p), D / 2, D / 2)
    return out, infos


# ------------------------------------------------------------------ the wordmark

def cap_size(font, var):
    """font size that makes the cap height exactly H."""
    return 1000 * H / gk.font_metrics(font, 1000, var)['cap_height']


def wm_K(d, leg):
    """Commissioner's K / Κ (cap H) with its leg redrawn as the brush stroke. The font's stem (with its flared
    foot), arm and the short link to the stem stay untouched. The new leg leaves the link on the font's leg axis
    (at y=-48) and runs on a straight axis to a round tip that sits on that axis: the tip's lowest point `ov`
    under the baseline, its rightmost point `inset` short of the font's leg foot; both sides mirror-symmetric."""
    xr = run(d, -30, -50, 30)[2]                                   # the stem's right edge (mid-height)
    def legrun(y):
        b = gk.bbox(gk.intersect(d, gk.rect(xr + 2, y, 200, 0.2)))
        return b[0], b[2]
    (a0, a1), (b0, b1) = legrun(-35), legrun(-10)
    m1, m2 = ((a0 + a1) / 2, -35.0), ((b0 + b1) / 2, -10.0)
    ax = unit((m2[0] - m1[0], m2[1] - m1[1]))
    wh = ((a1 - a0) + (b1 - b0)) / 2
    w = wh * abs(ax[1])                                            # the font's leg width, square to its axis
    foot = run(d, -0.6, xr + 2, 300)[2]
    S = (m1[0] + ax[0] * (-48 - m1[1]) / ax[1], -48.0)
    r = leg['r'] * w
    C = (foot - leg['inset'] - r, leg['ov'] - r)
    stroke = brush(S, C, w * leg['w0'], w * leg['wm'], r, tm=leg['tm'], bow=0.0, q=leg['q'], back=w)
    stroke = gk.intersect(stroke, gk.rect(xr - 0.5, -52, 300, 60))
    # remove the font's leg only: right of the stem's own edge from the link down to y=-30, then along a steep
    # line through the counter, so the stem's flared foot stays whole and no sliver of the link is left
    cut = gk.polygon([(xr - 0.02, -48), (400, -48), (400, 20), (xr + 22, 20), (xr - 0.02, -30)])
    return gk.union(gk.subtract(d, cut), stroke)


def wordmark(s, spec, kern=None):
    """the surname at cap H (K / Κ rebuilt) -> (d, glyph boxes)."""
    f, var = spec['font'], spec['var']
    r = gk.text(s, f, cap_size(f, var), tracking=spec['track'], variations=var, adjust=kern or {})
    parts = []
    for g in r['glyphs']:
        if not g['d']:
            continue
        if g['char'] in 'KΚ' and spec.get('leg'):
            b = gk.bbox(g['d'])
            parts.append(gk.translate(wm_K(gk.translate(g['d'], -b[0], 0), spec['leg']), b[0], 0))
        else:
            parts.append(g['d'])
    return gk.union(*parts)


def first_name(s, spec, kern=None):
    """the first name at cap spec['scale'] * H, left at x=0, baseline 0."""
    f, var = spec['font'], spec['var']
    size = cap_size(f, var) * spec['scale']
    r = gk.text(s, f, size, tracking=spec['track'], variations=var, adjust=kern or {})
    b = gk.bbox(r['d'])
    return gk.translate(r['d'], -b[0], 0)


# ------------------------------------------------------------------ specs

LEG = dict(ang=46.0, ov=1.25, w0=0.92, wm=1.04, tm=0.30, r=3.3, q=1.2)
REG = dict(S=18.5, T=15.5, A=16.5, cr=-40.0, arm_w=51.0, leg=LEG,
           G=dict(W=94.0, ov=1.5, round=1.04, gap=14.0, cut='vertical', bar_in=2.0, foot=None),
           Gamma=dict(counter=34.0, ch=11.0), greek_k=1.06,
           clear=0.09, centre=0.45, dy=0.0, D=None)
# the optical cut for 16-32 px: heavier strokes, a wider G mouth and a thinner G bar, a wider channel, a blunter
# tip, bigger letters (ΓΚ: the channel, 13, is the first opening to fill in; the gap under the arm is 20-46, so
# a filled channel gives a "7", and only far heavier fill-in reaches the stem)
SMALL = dict(S=23.0, T=17.5, A=19.0, cr=-34.0, arm_w=56.0,
             leg=dict(ang=42.0, ov=1.25, w0=0.95, wm=1.08, tm=0.30, r=5.0, q=1.1),
             G=dict(W=100.0, ov=1.0, round=1.03, gap=24.0, cut='vertical', bar_in=2.0, foot=None, bar_T=15.5),
             Gamma=dict(counter=30.0, ch=13.0), greek_k=1.06,
             clear=0.07, centre=0.45, dy=0.0, D=None)


# the wordmark: Commissioner with a light flare (FLAR 60: halfway between the flared font and the square-cut seal
# letters), light, spaced; the first name small, bolder, wider spaced
LEG_WM = dict(w0=0.96, wm=1.06, tm=0.30, r=0.2, q=1.2, ov=1.0, inset=2.5)    # r: fraction of the font's leg width
WM = dict(font='Commissioner', var={'wght': 360, 'FLAR': 60}, track=0.20, leg=LEG_WM)
FIRST = dict(font='Commissioner', var={'wght': 520, 'FLAR': 60}, track=0.50, scale=0.45)
# the 26 px mobile cut (surname caps 13 px): a touch heavier so the hairline-light strokes hold next to the seal
WM_COMPACT = dict(WM, var={'wght': 400, 'FLAR': 60})
NAMES = {'latin': ('GIORGOS', 'KERAMIDAS'), 'greek': ('ΓΙΩΡΓΟΣ', 'ΚΕΡΑΜΙΔΑΣ')}
# optical kerning, units at cap 100 (space added after glyph i); judged by eye at 900 px
KERN = {
    'KERAMIDAS': {0: -3.5, 1: -8.0, 2: -2.0, 3: -2.0, 4: 0.0, 5: -1.0, 6: -1.0, 7: -4.5},
    'ΚΕΡΑΜΙΔΑΣ': {0: -3.5, 1: -8.0, 2: -6.5, 3: -2.0, 4: 0.0, 5: -3.0, 6: -2.5, 7: -2.5},
    'GIORGOS': {0: -0.6, 3: -0.8, 4: -1.0, 5: -1.2},
    'ΓΙΩΡΓΟΣ': {0: -5.5, 3: -2.5, 4: -5.5, 5: -2.0},
}
LOCK = dict(first_gap=0.40, seal_k=1.04, seal_gap=0.80,          # primary: seal beside first-over-surname
            compact_seal=2.0, compact_gap=0.62,                      # header-compact: small seal + surname
            stack_seal=4.0, stack_gap=0.70)                          # stacked: seal over the text block


def text_block(sc):
    """first name centred over the surname; surname baseline 0, cap -H..0."""
    fst, sur = NAMES[sc]
    sd = wordmark(sur, WM, KERN.get(sur))
    fd = first_name(fst, FIRST, KERN.get(fst))
    sb, fb = gk.bbox(sd), gk.bbox(fd)
    fd = gk.translate(fd, (sb[0] + sb[2]) / 2 - (fb[0] + fb[2]) / 2, -H - LOCK['first_gap'] * H)
    return sd, fd


def place_seal(d, D_src, D, x, y):
    """the seal (drawn D_src wide with its top-left at 0,0) scaled to D, top-left at (x, y)."""
    return gk.translate(gk.scale(d, D / D_src), x, y)


def lockups(seals, small):
    D0 = gk.bbox(seals['latin'])[2]
    Ds = gk.bbox(small['latin'])[2]
    out = {}
    for sc in ('latin', 'greek'):
        sd, fd = text_block(sc)
        tb = gk.bbox(gk.union(sd, fd))
        # primary: the seal as tall as the text block (a hair more, round shapes look smaller)
        Dp = (tb[3] - tb[1]) * LOCK['seal_k']
        s = place_seal(seals[sc], D0, Dp, tb[0] - Dp - LOCK['seal_gap'] * H, (tb[1] + tb[3]) / 2 - Dp / 2)
        out[f'primary-{sc}.svg'] = gk.svg([(s, BERRY), (gk.union(sd, fd), ESP)])
        # header-compact: the 16-32 px seal and the surname alone (26 px tall: surname caps 13 px)
        Dc = LOCK['compact_seal'] * H
        sc_d = wordmark(NAMES[sc][1], WM_COMPACT, KERN.get(NAMES[sc][1]))
        s = place_seal(small[sc], Ds, Dc, gk.bbox(sc_d)[0] - Dc - LOCK['compact_gap'] * H, -H / 2 - Dc / 2)
        out[f'header-compact-{sc}.svg'] = gk.svg([(s, BERRY), (sc_d, ESP)])
        # stacked: the seal centred over first name and surname
        Dt = LOCK['stack_seal'] * H
        cx = (tb[0] + tb[2]) / 2
        s = place_seal(seals[sc], D0, Dt, cx - Dt / 2, tb[1] - LOCK['stack_gap'] * H - Dt)
        out[f'stacked-{sc}.svg'] = gk.svg([(s, BERRY), (gk.union(sd, fd), ESP)])
    return out


IDEA_EL = ("Μια βυσσινί σφραγίδα με τα αρχικά σκαμμένα μέσα της, σαν αποτύπωμα σε βουλοκέρι· το πόδι του Κ "
           "είναι μια πινελιά που ξεκινά γεμάτη και λεπταίνει σε στρογγυλή μύτη, σαν πινέλο που σηκώνεται από το "
           "χαρτί. Το G μοιράζεται τον κορμό του Κ και η μπάρα του συνεχίζει στην πινελιά, ενώ το Γ απλώνει το "
           "μπράτσο του πάνω από το Κ, ώστε τα δύο γράμματα να γίνονται ένα σημάδι.")
CONSTRUCTION = (
    "A solid berry seal with GK / ΓΚ cut out of it as negative space (on dark grounds the seal turns dusty rose "
    "and the letters show the ground). The letters are drawn in build.py, not typed: one stroke system at cap 100 "
    "(stems 18.5, horizontals 15.5, the K's arm 16.5, round strokes 4% heavier than straight ones), square cut "
    "ends, and one brush leg for the K: the exact envelope of a disc moving along a straight axis at 46 degrees "
    "(the arm runs at 50), mirror-symmetric about it: 0.92 of the stem wide where it leaves the stem, swelling to "
    "1.04 of the stem at 30% of its length, then narrowing (cos^1.2, sides very slightly concave near the end) "
    "into a round tip (radius 3.3) centred on the axis, its lowest point 1.25 under the baseline. Its edges are "
    "smooth cubics. The leg's lower edge leaves the stem on the crotch line (40% of the cap height up), where the "
    "arm's lower edge leaves it too, so the leg springs from the arm: the notch between arm and leg sits 11 right "
    "of the stem at 53% of the cap height. The arm reaches 51 right of the stem, the leg's tip 52. "
    "Link, Latin: the K's stem is the G's jaw. The G (a near-circular bowl, 94 wide) closes on the K's stem; its "
    "bar's lower edge is the K's crotch line, so through the stem the bar runs on into the brush leg. The G's "
    "upper terminal is cut vertically, parallel to the stem and 14 away from it (24 in the small cut), so the "
    "mouth never closes on the stem. "
    "Link, Greek: the Γ's arm runs on over the K. The K's stem is sliced off on the line of its own arm's "
    "upper-left edge, so under the Γ arm there is a wedge, 23 high at the stem's right edge and 44 at its left, "
    "never a thin cut; the Γ arm stops one channel (11, square to the arm) short of the K's arm, cut parallel to "
    "it. The channel is the narrowest opening: if it fills in, the arm meets the K's arm and the top reads as a "
    "\"7\", while the stem is still clear. ΓΚ is drawn 1.06x taller than GK with the same absolute stroke widths, "
    "channel and tip (a flat-topped, narrower pair looks smaller than the round, wider GK at one cap height). "
    "Seal: both pairs at one diameter, D 217 at cap 100 (GK letters 0.46 of the seal, ΓΚ 0.49), centred between "
    "their ink box and ink centroid, at least 9% of D from the rim. "
    "Small cut (monogram-*-small.svg, 16-32 px): stems 23, horizontals 17.5, the G's bar 15.5 (keeps the lower "
    "counter open), arm 19, crotch 34% up, G 100 wide with its mouth 24 from the stem, the leg at 42 degrees "
    "(1.08 of the stem, cos^1.1) with a blunter tip (radius 5), channel 13 and stem wedge 23-50, D 218. At 16 px "
    "the G's mouth is 1.8 px, the channel about 1 px and the wedge 1.7-3.7 px; at 32 px 3.5, 1.9 and 3.4-7.4 px. "
    "Wordmark: KERAMIDAS / ΚΕΡΑΜΙΔΑΣ in Commissioner wght 360 with FLAR 60 (a light flare at the terminals, "
    "halfway between the font's full flare and the square-cut seal letters), tracking +0.20 em, the K / Κ leg "
    "rebuilt as the same brush stroke: a straight axis from the font's arm-leg link to a round tip (0.2 of the "
    "leg width) on that axis, its lowest point 1.0 under the baseline, 0.96 to 1.06 of the font's leg width; the "
    "font's stem, with its flared foot, is kept whole. First name GIORGOS / ΓΙΩΡΓΟΣ in Commissioner wght 520, "
    "FLAR 60, 0.45 of the surname's cap height, +0.50 em, centred 0.40 cap above it. Optical kerning by eye at "
    "900 px (units at cap 100): K-E -3.5, E-R -8, R-A -2, A-M -2, I-D -1, D-A -1, A-S -4.5; Κ-Ε -3.5, Ε-Ρ -8, "
    "Ρ-Α -6.5, Α-Μ -2, Ι-Δ -3, Δ-Α -2.5, Α-Σ -2.5; first names Γ-Ι -5.5, Ρ-Γ -2.5, Γ-Ο -5.5, Ο-Σ -2, G-I -0.6, "
    "R-G -0.8, G-O -1, O-S -1.2. Espresso. "
    "Lock-ups: primary-*.svg = seal (1.04 x the text block's height) + first name over surname, 6.5:1; at the "
    "38 px desktop header it is 250 px wide, surname caps 19.5 px, first name caps 9 px. header-compact-*.svg "
    "(the 26 px mobile header: use this, not the primary) = the small-cut seal + surname alone in wght 400, "
    "6.3:1: 165 px wide, surname caps 13 px, seal 26 px. stacked-*.svg = seal (4 caps across) over first name "
    "and surname, for labels and packaging.")
WEAKNESSES = [
    "Two initials in a solid circle is still a familiar seal format. What makes it ours is the shared stem in GK "
    "(with the G's bar running on into the brush leg), the arm over the sliced stem in ΓΚ, and the brush leg; at "
    "a glance it is still 'a monogram in a circle'.",
    "The leg is now a straight, mirror-symmetric stroke at 46 degrees that tapers to a round tip (no flat edge on "
    "the baseline, no knife profile). Seen very large and out of context, a long tapered stroke with a round end "
    "can still suggest a thorn or a quill rather than a brush: the reference stays abstract.",
    "GK at 16 px: the mouth is now 1.8 px and the bar thinner, so the G and the lower counter stay open on ivory, "
    "but on espresso the bar, stem, arm and leg still meet in one dense knot; the favicon reads as a compact GK "
    "block more than two clean letters.",
    "ΓΚ at 16 px: the channel between the Γ arm and the K's arm is about 1 px, so in the favicon the two arms often "
    "merge into one top line with a diagonal (a '7', by design). The stem stays clear (wedge 1.7-3.7 px), but "
    "under heavy, even spread (every stroke about 1.8x wider, e.g. bleeding embroidery or thick foil) the wedge "
    "closes too and the pair turns Π-like. Use the small file at 16-32 px and keep the cuts open in production.",
    "GK and ΓΚ are siblings, not twins: GK is round with a full-height K, while ΓΚ is angular with a long flat "
    "top and a K whose stem is sliced under the Γ arm. ΓΚ is drawn 6% taller (same stroke widths) so both marks "
    "look the same size in the seal; the shared seal, strokes and brush leg carry the system. Show the two side "
    "by side at the same size.",
    "The seal letters have square cut ends, while the wordmark keeps a light flare (FLAR 60, toned down from 100 "
    "so the two meet halfway). The flare is not carried into the monogram, to keep it clean at 16 px.",
    "Desktop header: the first name is about 9 px tall at 38 px. On phones use header-compact (surname only, caps "
    "13 px, seal 26 px): the generic proof's mobile rows show the primary lock-up, whose first name is too small "
    "there. The compact surname is a touch heavier (wght 400 vs 360) to hold at 13 px caps, so there are two "
    "weights of the surname.",
    "The brush K in the wordmark is subtle: its round tip shows from about a 30 px cap height up; in the header "
    "(caps 13-20 px) it reads as a plain K with a slightly tapered leg.",
]


def concept_json():
    return json.dumps(dict(
        key='p1-sfragida', name='Πινελιά · Σφραγίδα', idea_el=IDEA_EL,
        fonts=[dict(family='Commissioner',
                    settings=('wordmark: surname wght 360, FLAR 60 (light flare), tracking +0.20 em, optical '
                              'kerning per pair, K / Κ leg redrawn as the brush stroke; first name wght 520, FLAR 60, '
                              '0.45 of the surname cap height, tracking +0.50 em, centred above; 26 px mobile cut: surname wght 400. Monogram letters are '
                              'drawn in build.py, not taken from a font'),
                    license='OFL')],
        colors=dict(main=ESP, accent=BERRY),
        construction=CONSTRUCTION, weaknesses=WEAKNESSES), ensure_ascii=False, indent=2) + "\n"


def build(verbose=True):
    out = {}
    seals, info = seal(REG)
    small, sinfo = seal(SMALL)
    for sc in ('latin', 'greek'):
        out[f'monogram-{sc}.svg'] = gk.square_svg([(seals[sc], BERRY)])
        out[f'monogram-{sc}-small.svg'] = gk.square_svg([(small[sc], BERRY)])
    out.update(lockups(seals, small))
    for k, v in out.items():
        gk.write(os.path.join(HERE, k), v)
    with open(os.path.join(HERE, 'concept.json'), 'w', encoding='utf-8') as fh:
        fh.write(concept_json())
    if verbose:
        for name, inf in (('regular', info), ('small', sinfo)):
            for sc in ('latin', 'greek'):
                i = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in inf[sc].items() if k not in ('k', 'pt')}
                print(name, sc, i)
        for k in sorted(out):
            if k.startswith(('primary', 'header', 'stacked')):
                vb = [float(x) for x in out[k].split('viewBox="')[1].split('"')[0].split()]
                print(f"{k:28s} {vb[2]:7.1f} x {vb[3]:6.1f}  aspect {vb[2] / vb[3]:.2f}")
    return out


if __name__ == '__main__':
    build()
