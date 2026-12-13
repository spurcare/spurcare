#!/usr/bin/env python3
"""c3-pinelia «Πινελιά»: a berry seal with GK / ΓΚ cut out as negative space; the K's leg is a
brush-tip stroke (swells early, then narrows with convex sides into a domed tip).

Construction of the pair (one system, not two typed letters), with one visible link per script:
  * Latin: the G's crossbar top and the K's arm-to-stem crotch sit on one horizontal line, and the bar runs
    on across the gap into the K's stem, so bar, stem and the K's arm read as one continuous line;
  * Greek: the K's stem sits under the end of the Γ's arm; the arm runs on in front of the stem's top and
    the stem stops one seal-coloured cut below it (never closes into a Π);
  * the G's upper terminal (and the end of the Γ's arm) is cut parallel to the K's arm;
  * one gap width g for G–K, and for the cut under the Γ arm.
(A g-wide channel between the K's arm and leg was tested two ways: `slot` in build_K, and a leg freed
from arm and stem. Both made the leg read as a blade, so REG keeps slot_e=None.)
The same brush leg, scaled to the wordmark weight, replaces the K / Κ leg in KERAMIDAS / ΚΕΡΑΜΙΔΑΣ.

All geometry lives here: `python3 build.py` regenerates every SVG and concept.json."""
import json, math, os, sys
sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk
from fontTools.pens.statisticsPen import StatisticsPen
from fontTools.svgLib.path import parse_path

HERE = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
H = 100.0          # cap height of the monogram letters (construction units)
F = gk._fmt
def P(x, y): return f"{F(x)} {F(y)}"

# ------------------------------------------------------------------ helpers

def cap_glyphs(chars, wght, font='Ysabeau'):
    """Glyphs scaled to cap height H, each shifted so its ink starts at x=0. -> list of (d, ink_width)."""
    fm = gk.font_metrics(font, 1000, {'wght': wght})
    r = gk.text(chars, font, 1000 * H / fm['cap_height'], variations={'wght': wght})
    out = []
    for g in r['glyphs']:
        b = gk.bbox(g['d'])
        out.append((gk.translate(g['d'], -b[0], 0), b[2] - b[0]))
    return out

def _u(dx, dy):
    l = math.hypot(dx, dy); return dx / l, dy / l

def centroid(d):
    p = StatisticsPen(); parse_path(d, p); return p.meanX, p.meanY

def run(d, y, x0=-50, x1=400):
    """ink of d on the horizontal line y (between x0 and x1) -> bbox or None."""
    s = gk.intersect(d, gk.rect(x0, y, x1 - x0, 0.2))
    return gk.bbox(s) if s else None

def line_x(p, q, y): return p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1])
def line_y(p, q, x): return p[1] + (x - p[0]) * (q[1] - p[1]) / (q[0] - p[0])

# ------------------------------------------------------------------ the brush stroke

def brush(S, T, w0, wm, tm=0.25, r=3.5, alpha=14.0, back=0.0):
    """The brush-tip stroke as clean cubics (9 nodes, straight axis, mirror-symmetric).
    S: centreline point where the stroke leaves its junction; T: the extreme front point of the tip.
    Width w0 at S (kept over `back` units behind S, hidden in the junction), swells to wm at tm of S->T,
    then narrows with convex sides that meet a domed tip (a circle of radius r) at half-angle alpha."""
    ux, uy = _u(T[0] - S[0], T[1] - S[1]); nx, ny = uy, -ux
    L = math.hypot(T[0] - S[0], T[1] - S[1])
    def g(s, o): return (S[0] + ux * s + nx * o, S[1] + uy * s + ny * o)
    phi = math.radians(90.0 - alpha)
    a0, a1 = (-back, w0 / 2), (0.0, w0 / 2)
    p1 = (tm * L, wm / 2)
    p2 = (L - r + r * math.cos(phi), r * math.sin(phi))
    # P1 -> P2: tangent along the axis at P1, along t=(sin phi, -cos phi) at P2; handles 0.55 of the way to
    # where the two tangents cross, so the side stays convex all the way into the dome
    k = (wm / 2 - p2[1]) / math.cos(phi)
    q = (p2[0] - k * math.sin(phi), wm / 2)
    kap = 0.55
    c3 = (p1[0] + (q[0] - p1[0]) * kap, wm / 2)
    c4 = (p2[0] + (q[0] - p2[0]) * kap, p2[1] + (q[1] - p2[1]) * kap)
    # A1 -> P1: leaves with a slight outward flare, arrives parallel to the axis (convex)
    beta = min(math.atan2(wm / 2 - w0 / 2, tm * L) * 1.6, math.radians(20))
    dd = math.hypot(p1[0] - a1[0], p1[1] - a1[1]) * 0.38
    c1 = (a1[0] + dd * math.cos(beta), a1[1] + dd * math.sin(beta))
    c2 = (p1[0] - dd, p1[1])
    # dome: two arcs of angle phi around C=(L-r, 0)
    kk = 4.0 / 3.0 * math.tan(phi / 4) * r
    c5 = (p2[0] + kk * math.sin(phi), p2[1] - kk * math.cos(phi))
    fr = (L, 0.0)
    c6 = (L, kk)
    m = lambda p: (p[0], -p[1])
    pts = lambda *ps: ' '.join(P(*g(*p)) for p in ps)
    d = (f"M{pts(a0)}L{pts(a1)}C{pts(c1, c2, p1)}C{pts(c3, c4, p2)}C{pts(c5, c6, fr)}"
         f"C{pts(m(c6), m(c5), m(p2))}C{pts(m(c4), m(c3), m(p1))}C{pts(m(c2), m(c1), m(a1))}L{pts(m(a0))}Z")
    return d

def tip_for(S, rx, r, base_y=0.6, it=6):
    """front point T so the dome's rightmost point is at x=rx and its lowest point at y=base_y."""
    T = (rx, base_y)
    for _ in range(it):
        ux, uy = _u(T[0] - S[0], T[1] - S[1])
        T = (rx - r + r * ux, base_y - r + r * uy)
    return T

# ------------------------------------------------------------------ the K

def build_K(wght, leg, dy_arm=0.0, glyph='K', slot=None):
    """Ysabeau K rebuilt: the font's stem, its arm redrawn from measured straight edges (moved down by
    dy_arm), and the brush stroke as its leg. leg: w0, wm (x stem), tm, r, alpha, yc (where the leg's
    lower edge leaves the stem, relative to the font's), tin (tip inside the arm's right extent).
    slot=(y_s, g, e): open the lower crotch into a g-wide channel at the stem whose top edge is at y_s; the
    leg's lower edge then leaves the channel's right wall e units below that top.
    -> dict(K, stem, arm, leg, sw, kw, crotch, angle, arm_right)"""
    (K, kw), = cap_glyphs(glyph, wght)
    sw = gk.bbox(gk.intersect(K, gk.rect(-1, -12, 34, 0.5)))[2]
    top = gk.bbox(K)[1]
    def arm_run(y): return run(K, y, sw + 0.5, 300)
    l1, l2 = (arm_run(-64)[0], -64.0 + dy_arm), (arm_run(-90)[0], -90.0 + dy_arm)    # arm, upper-left edge
    r1, r2 = (arm_run(-75)[2], -75.0 + dy_arm), (arm_run(-92)[2], -92.0 + dy_arm)    # arm, lower-right edge
    # the font's leg: lower-left edge from two runs near the baseline
    f1, f2 = (run(K, -8, sw + 0.5)[0], -8.0), (run(K, -24, sw + 0.5)[0], -24.0)
    yc_font = line_y(f1, f2, sw)
    crotch = line_y(l1, l2, sw)
    arm_right = line_x(r1, r2, top)
    arm = gk.polygon([(sw - 1, line_y(l1, l2, sw - 1)), (line_x(l1, l2, top), top), (arm_right, top),
                      (sw - 1, line_y(r1, r2, sw - 1))])
    stem = gk.rect(0, top, sw, -top)
    upper_crotch = gk.polygon([(sw, line_y(l1, l2, sw)), (line_x(l1, l2, top - 50), top - 50), (sw, top - 50)])
    w0, wm, r = sw * leg['w0'], sw * leg['wm'], leg['r']
    yc = yc_font + leg['yc']
    # S: the leg's lower edge passes exactly through E (on the stem, or on the channel's right wall)
    E = (sw + slot[1], slot[0] + slot[2]) if slot else (sw, yc)
    S = E; T = (arm_right, 0)
    for _ in range(6):
        T = tip_for(S, arm_right - leg['tin'], r)
        ux, uy = _u(T[0] - S[0], T[1] - S[1])
        S = (E[0] + uy * w0 / 2, E[1] - ux * w0 / 2)
    legd = brush(S, T, w0, wm, tm=leg['tm'], r=r, alpha=leg['alpha'], back=sw * 1.2)
    legd = gk.intersect(legd, gk.rect(0.6, top, 400, -top + 20))     # never pokes out left of the stem
    legd = gk.subtract(legd, upper_crotch)                             # nor into the crotch above the arm
    if slot:
        # the channel: g wide, from y_s down, between the stem and the leg; above it the arm holds the stem
        y_s, g, _ = slot
        cut = gk.rect(sw, y_s, g, -y_s + 20)
        armd = gk.subtract(arm, cut)
        legd = gk.subtract(legd, cut)
    else:
        # the arm stops where the leg's lower edge leaves the stem (no sliver under the leg)
        y0 = yc - 0.5
        below = gk.polygon([(sw - 0.6, y0), (sw - 0.6 + ux * 400, y0 + uy * 400), (sw + 400, 400), (sw - 0.6, 400)])
        armd = gk.subtract(arm, below)
    Kd = gk.union(stem, armd, legd)
    v = _u(l2[0] - l1[0], l2[1] - l1[1])
    return dict(K=Kd, stem=stem, arm=armd, leg=legd, sw=sw, kw=gk.bbox(Kd)[2], crotch=crotch,
                dir=v, arm_right=arm_right, yc=E[1])

# ------------------------------------------------------------------ G and Γ

def build_G(wght, y_bar, v):
    """Ysabeau G with its crossbar moved so the bar's top edge is at y_bar, and the upper terminal cut
    parallel to direction v (the K's arm)."""
    (G, gw), = cap_glyphs('G', wght)
    bar_top = gk.bbox(gk.intersect(G, gk.rect(gw - 3, -80, 0.5, 70)))[1]     # the spur's top = the bar's top
    spur_in = run(G, bar_top + 16, gw * 0.6)[0]
    bar_l = run(G, bar_top + 2, gw * 0.5)[0]
    bar_bot = gk.bbox(gk.intersect(G, gk.rect((bar_l + spur_in) / 2, -80, 0.4, 55)))[3]
    m = y_bar - bar_top                    # < 0: bar moves up
    if abs(m) > 0.01:
        if m < 0:
            G = gk.union(G, gk.rect(bar_l, y_bar, gw - bar_l, -m + 0.3))
            G = gk.subtract(G, gk.rect(bar_l - 0.5, bar_bot + m, spur_in - bar_l + 0.5, -m))
        else:
            G = gk.subtract(G, gk.rect(bar_l - 0.5, bar_top - 0.5, gw - bar_l + 1, m + 0.5))
            G = gk.union(G, gk.rect(bar_l, bar_bot - 0.3, spur_in - bar_l + 0.3, m + 0.3))
    # upper terminal: the cut passes through its outer corner, parallel to the K's arm
    xt = gk.bbox(gk.intersect(G, gk.rect(gw * 0.5, -120, gw, 120 + y_bar - 10)))[2]
    yb = gk.bbox(gk.intersect(G, gk.rect(xt - 0.5, -120, 0.5, 120 + y_bar - 10)))
    pt = (xt, (yb[1] + yb[3]) / 2)
    # the cut line runs from 4 units above the bar (so it never touches it) up past the cap height
    s = (y_bar - 4 - pt[1]) / v[1]
    lo = (pt[0] + v[0] * s, pt[1] + v[1] * s)
    hi = (pt[0] + v[0] * 40, pt[1] + v[1] * 40)
    G = gk.subtract(G, gk.polygon([lo, hi, (hi[0] + 200, hi[1]), (lo[0] + 200, lo[1])]))
    return G, gk.bbox(G)[2], dict(bar_top=y_bar, terminal=pt)

def build_Gamma(wght, v, trim=0.0, end_bottom=None):
    """Ysabeau Γ with the end of its arm cut parallel to the K's arm (through the middle of the original
    end); trim shortens the arm (fraction of its length). end_bottom: run the arm on so its cut end
    leaves the arm's lower edge at this x instead (the arm then reaches over the K's stem).
    -> (d, width of the font-length arm, arm's lower edge y)"""
    (Gm, gmw), = cap_glyphs('Γ', wght)
    st = run(Gm, -40, -1)[2]
    ab = gk.bbox(gk.intersect(Gm, gk.rect(st + 2, -101, 1, 60)))[3]
    xe = st + (gmw - st) * (1 - trim)
    h = (ab + 100) / 2
    cot = abs(v[0] / v[1])
    fw = xe + h * cot                              # the font-length arm's right extent (sets the K's place)
    if end_bottom is not None:
        xe = end_bottom + h * cot
    arm = gk.polygon([(st - 1, -100), (xe + h * cot, -100), (xe - h * cot, ab), (st - 1, ab)])
    d = gk.union(gk.rect(0, -100, st, 100), arm)
    return d, fw, ab

# ------------------------------------------------------------------ monogram

# tuck (Greek link): dx moves the K relative to the font-length Γ arm + gap, e is how far the arm's cut end
# overhangs the K stem's right edge (at the arm's lower edge), cut is the seal-coloured cut under the arm
REG = dict(wght=640, D={'latin': 252, 'greek': 252}, g=9.0, dy=-2.0, centre=0.5, slot_e=None,
           tuck={'greek': dict(dx=-9.0, e=4.0, cut=9.0)},
           leg=dict(w0=1.0, wm=1.14, tm=0.25, r=3.6, alpha=14.0, yc=2.0, tin=1.0))
SMALL = dict(wght=820, D=None, clear=0.07, g={'latin': 17.0, 'greek': 22.0}, dy=-1.0, centre=0.0,
             trim={'greek': 0.10}, kin={'latin': 7.0, 'greek': 0.0},
             tuck={'greek': dict(dx=-10.0, e=4.0, cut=14.0)}, snap=16,
             leg=dict(w0=1.0, wm=1.15, tm=0.25, r=5.5, alpha=16.0, yc=2.0, tin=0.0))

def letters(script, spec):
    w = spec['wght']
    leg = dict(spec['leg'])
    leg['tin'] = leg['tin'] + spec.get('kin', {}).get(script, 0.0)
    # K first at the font's arm height, to learn its crotch; the G's bar and the K's crotch meet halfway
    k0 = build_K(w, leg)
    (G0, gw0), = cap_glyphs('G', w)
    gbar = gk.bbox(gk.intersect(G0, gk.rect(gw0 - 3, -80, 0.5, 70)))[1]
    bar_l = run(G0, gbar + 2, gw0 * 0.5)[0]
    bar_h = gk.bbox(gk.intersect(G0, gk.rect(bar_l + 4, -80, 0.4, 55)))[3] - gbar     # crossbar thickness
    y_link = round((gbar + k0['crotch']) / 2, 2)
    g = spec['g'][script] if isinstance(spec['g'], dict) else spec['g']
    # the K's channel starts where the G's crossbar ends: the arm holds the stem over the bar's own band
    slot = (y_link + bar_h, g, spec['slot_e']) if spec.get('slot_e') is not None else None
    k = build_K(w, leg, dy_arm=y_link - k0['crotch'], slot=slot)
    sw = k['sw']
    if script == 'latin':
        first, fw, info = build_G(w, y_link, k['dir'])
        xk = fw + g
        # the link: the G's crossbar runs on across the gap into the K's stem. Its top edge is the crotch
        # line, so bar, stem and the K's arm read as one continuous line
        bridge = gk.rect(fw - 1.0, y_link, g + 2.0, bar_h)
        pair = gk.union(first, bridge, gk.translate(k['K'], xk, 0))
        info.update(link=dict(bar_h=bar_h))
    else:
        # the link: the Γ's arm runs on and passes in front of the top of the K's stem; the stem stops one
        # seal-coloured cut below the arm, so the pair never closes into a Π
        t = spec['tuck']['greek']
        _, fw0, _ = build_Gamma(w, k['dir'], spec.get('trim', {}).get('greek', 0.0))
        xk = fw0 + g + t['dx']
        first, fw, ab = build_Gamma(w, k['dir'], spec.get('trim', {}).get('greek', 0.0),
                                    end_bottom=xk + sw + t['e'])
        K = gk.translate(k['K'], xk, 0)
        K = gk.subtract(K, gk.rect(xk - 1.0, -120, sw + 1.5, 120 + ab + t['cut']))
        pair = gk.union(first, K)
        info = dict(link=dict(arm_bottom=ab, cut=t['cut'], xk=xk))
    return pair, dict(k=k, y_link=y_link, g=g, fw=fw, slot=slot, **info)

def place(pair, spec):
    """centre the pair: vertically on the cap height (+dy), horizontally between the ink box and the ink
    centroid (centre=0.5: halfway; 0: box only). -> pair translated so the seal centre is (0, 0)."""
    x0, _, x1, _ = gk.bbox(pair)
    cx, _ = centroid(pair)
    dx = spec['centre'] * ((x0 + x1) / 2 - cx)
    return gk.translate(pair, -(x0 + x1) / 2 + dx, H / 2 + spec['dy']), dx

def reach(pair):
    """largest distance from (0, 0) to the ink."""
    lo, hi = 0.0, 400.0
    for _ in range(18):
        mid = (lo + hi) / 2
        if gk.subtract(pair, gk.ellipse(0, 0, mid)):
            lo = mid
        else:
            hi = mid
    return hi

def monogram(script, spec):
    """snap (small version, Greek): make the cut under the Γ arm exactly one pixel row at `snap` px (the 16 px
    favicon) and move the pair up or down (less than half a pixel) so that row sits on the pixel grid."""
    spec = dict(spec)
    for _ in range(8):
        pair, info = letters(script, spec)
        pair, dx = place(pair, spec)
        rho = reach(pair)
        D = spec['D'][script] if spec['D'] else math.ceil(2 * rho / (1 - 2 * spec['clear']))
        if not (spec.get('snap') and 'arm_bottom' in info['link']):
            break
        px = D / spec['snap']
        top = info['link']['arm_bottom'] + H / 2 + spec['dy'] + D / 2      # the cut's top edge in the final file
        shift = round(top / px) * px - top
        if abs(shift) < 0.01 and abs(info['link']['cut'] - px) < 0.01:
            break
        t = dict(spec['tuck']['greek'], cut=px)
        spec.update(dy=spec['dy'] + shift, tuck=dict(spec['tuck'], greek=t))
    seal = gk.ellipse(0, 0, D / 2)
    info.update(D=D, dx=dx, dy=spec['dy'], clearance=D / 2 - rho, clear_pct=(D / 2 - rho) / D * 100)
    return gk.translate(gk.subtract(seal, pair), D / 2, D / 2), info

# ------------------------------------------------------------------ wordmark

WM = dict(font='Ysabeau', wght=420, track=0.28,
          first_font='Ysabeau', first_wght=600, first_track=0.50, first_scale=0.40, first_gap=0.52)
# the wordmark K / Κ: the same brush leg at the 420 weight, no heavier than the font's own leg
WM_LEG = dict(w0=1.0, wm=1.08, tm=0.25, r=3.6, alpha=14.0, yc=0.0, tin=-2.0)
# optical kerning (px at size 100, added after glyph i), judged by eye at large size
KERN = {
    # K-E, E-R, R-A, A-M, M-I, I-D, D-A, A-S
    'KERAMIDAS': {0: 0.8, 1: -1.2, 2: -2.2, 3: -0.4, 4: 2.4, 5: 2.7, 6: 0.0, 7: -1.4},
    # Κ-Ε, Ε-Ρ, Ρ-Α, Α-Μ, Μ-Ι, Ι-Δ, Δ-Α, Α-Σ
    'ΚΕΡΑΜΙΔΑΣ': {0: 0.7, 1: -0.7, 2: -0.2, 3: 0.2, 4: 3.0, 5: 0.6, 6: -2.2, 7: -2.8},
    # first names (px at their own size): G-I, I-O, O-R, R-G, G-O, O-S / Γ-Ι, Ι-Ω, Ω-Ρ, Ρ-Γ, Γ-Ο, Ο-Σ
    'GIORGOS': {0: -0.4, 1: 0.1, 2: 0.3, 3: 0.6, 4: -0.3, 5: -0.3},
    'ΓΙΩΡΓΟΣ': {0: -1.1, 1: 0.6, 2: 0.8, 3: -0.4, 4: -0.7, 5: -0.5},
}

def surname(s, size=100, track=None, kern=None):
    """the surname with its K / Κ rebuilt with the brush leg -> (d, cap). kern: pair corrections that replace
    KERN's for this cut."""
    v = {'wght': WM['wght']}
    track = WM['track'] if track is None else track
    adjust = {**KERN.get(s, {}), **(kern or {}).get(s, {})}
    r = gk.text(s, WM['font'], size, tracking=track, variations=v, adjust=adjust)
    cap = gk.font_metrics(WM['font'], size, v)['cap_height']
    parts = []
    for gl in r['glyphs']:
        if gl['char'] in 'KΚ':
            k = build_K(WM['wght'], WM_LEG, glyph=gl['char'])['K']
            parts.append(gk.translate(gk.scale(k, cap / H), gk.bbox(gl['d'])[0], 0))
        elif gl['d']:
            parts.append(gl['d'])
    return gk.union(*parts), cap

def first_name(s, surname_d, cap, size=100, scale=None, gap=None, track=None, wght=None):
    """the first name, centred over the surname; gap: from the surname's cap line to the first name's baseline,
    in surname caps."""
    fs = size * (WM['first_scale'] if scale is None else scale)
    rf = gk.text(s, WM['first_font'], fs, tracking=WM['first_track'] if track is None else track,
                 variations={'wght': WM['first_wght'] if wght is None else wght}, adjust=KERN.get(s))
    b, bf = gk.bbox(surname_d), gk.bbox(rf['d'])
    gap = WM['first_gap'] if gap is None else gap
    return gk.translate(rf['d'], (b[0] + b[2]) / 2 - (bf[0] + bf[2]) / 2, -cap - gap * cap)

NAMES = {'latin': ('KERAMIDAS', 'GIORGOS'), 'greek': ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')}
# header cut: the surname tracked tighter (+0.16 em, about 10:1 alone) with the small first name above it, so
# the whole logo is 6.4:1. In the 390 px header mock (two icons each side) the logo then sits at its full
# 26 px height (167 px wide) and keeps 33 px clear of the icons; the surname alone, even at 10:1, would be
# width-limited to the 190 px slot and come within 22 px of them.
# At the tighter tracking the open Ρ (no leg) leaves a hole before the Α: one correction for this cut only.
HEADER = dict(track=0.16, first_scale=0.36, first_gap=0.22, first_track=0.50, first_wght=600,
              kern={'ΚΕΡΑΜΙΔΑΣ': {2: -3.0}})
STACK = dict(seal=4.0, gap=0.7)    # seal diameter and seal-to-first-name gap, in surname caps

def build(verbose=True):
    out, report = {}, {}
    for script in ('latin', 'greek'):
        m, mi = monogram(script, REG)
        ms, si = monogram(script, SMALL)
        report[script] = (mi, si)
        out[f'monogram-{script}.svg'] = gk.square_svg([(m, BERRY)])
        out[f'monogram-{script}-small.svg'] = gk.square_svg([(ms, BERRY)])
        sur, fst = NAMES[script]
        # header logo: the header cut (see HEADER)
        hd, hcap = surname(sur, track=HEADER['track'], kern=HEADER['kern'])
        hf = first_name(fst, hd, hcap, scale=HEADER['first_scale'], gap=HEADER['first_gap'],
                        track=HEADER['first_track'], wght=HEADER['first_wght'])
        out[f'primary-{script}.svg'] = gk.svg([(gk.union(hd, hf), ESP)])
        hb = gk.bbox(gk.union(hd, hf)); sb0 = gk.bbox(hd)
        report[script + '-header'] = ((hb[2] - hb[0]) / (hb[3] - hb[1]), (sb0[2] - sb0[0]) / (sb0[3] - sb0[1]))
        sd, cap = surname(sur)
        # stacked (labels, packaging): seal, first name, surname
        fd = first_name(fst, sd, cap)
        b = gk.bbox(gk.union(sd, fd))
        D = mi['D']; s = cap * STACK['seal'] / D
        seal = gk.scale(m, s)
        sb = gk.bbox(seal)
        seal = gk.translate(seal, (b[0] + b[2]) / 2 - (sb[0] + sb[2]) / 2, b[1] - cap * STACK['gap'] - sb[3])
        out[f'stacked-{script}.svg'] = gk.svg([(seal, BERRY), (gk.union(sd, fd), ESP)])
    for k, v in out.items():
        gk.write(os.path.join(HERE, k), v)
    gk.write(os.path.join(HERE, 'concept.json'), json.dumps(CONCEPT, ensure_ascii=False, indent=2) + '\n')
    if verbose:
        for script in ('latin', 'greek'):
            for name, i in zip(('regular', 'small'), report[script]):
                print(f"{script:5} {name:7} D={i['D']:.0f} gap={i['g']} y_link={i['y_link']} dx={i['dx']:+.1f} "
                      f"dy={i['dy']:+.2f} rim clearance={i['clearance']:.1f} ({i['clear_pct']:.1f}% of D) "
                      f"link={ {k: round(v, 2) for k, v in i['link'].items()} }")
            r, r0 = report[script + '-header']
            print(f"{script:5} header  {r:.2f}:1 (surname alone {r0:.2f}:1)")
    return out

CONCEPT = {
    'key': 'c3-pinelia',
    'name': 'Πινελιά',
    'idea_el': ('Τα αρχικά ΓΚ είναι κομμένα μέσα σε έναν μπορντό κύκλο, σαν σφραγίδα σε ετικέτα, και δένουν '
                'μεταξύ τους: η πάνω γραμμή του Γ απλώνεται και περνά μπροστά από την κορυφή του Κ, με μια λεπτή '
                'χαραμάδα ανάμεσα (στο GK, η μεσαία γραμμή του G συνεχίζει και ενώνεται με το K). Το πόδι του Κ '
                'είναι μια πινελιά που φουσκώνει λίγο και κλείνει σε στρογγυλή μύτη, σαν την άκρη ενός πινέλου '
                'μακιγιάζ· η ίδια πινελιά υπάρχει και στο Κ του επωνύμου.'),
    'fonts': [
        {'family': 'Ysabeau', 'settings': 'wordmark: surname wght 420, optical kerning per pair, K / Κ leg redrawn as '
                                          'the brush stroke. Header cut (primary-*.svg): surname tracking +0.16 em, '
                                          'first name above at 0.36 of the surname size, wght 600, tracking +0.50 em. '
                                          'Stacked version: surname tracking +0.28 em, first name above at 0.40, '
                                          'wght 600, tracking +0.50 em',
         'license': 'OFL'},
        {'family': 'Ysabeau', 'settings': 'monogram letters G, Γ, K stem and arm from wght 640 (small version wght 820); '
                                          'G bar moved and run on into the K stem, Γ arm run on over the K stem, '
                                          'G terminal and Γ arm end recut, K leg redrawn as a brush-tip stroke',
         'license': 'OFL'},
    ],
    'colors': {'main': ESP, 'accent': BERRY},
    'construction': '',      # filled in below
    'weaknesses': [
        'The Greek link depends on one cut: only the seal-coloured cut under the Γ arm keeps the arm and the K\'s '
        'stem apart. If it fills in (heavy ink, foil, embroidery, or the regular file scaled below about 32 px) '
        'the pair closes into a Π-like shape, so the small file must be used at 16-32 px and the cut kept open in '
        'production. ΓΚ now has one long flat bar across its top (about 95% of the cap height wide), a stiffer '
        'top line than GK\'s round G.',
        'The Latin link makes G and K one shape. At 16 px the joint and the G counter partly fill in, so GK reads '
        'as one compact block (still G then K).',
        'Two initials in a solid circle is still a familiar format; the character rests on the brush leg, the '
        'shared bar or arm, the recut terminals and the berry colour.',
        'The brush tip shows from about 48 px up. At 16-32 px the small version keeps a joined, blunter leg, so '
        'the brush idea is mostly gone in the favicon.',
        'The leg is symmetric with a domed tip (radius 3.6% of the cap); at very large sizes a few viewers may '
        'still see a tapered blade rather than a brush.',
        'Header: the surname alone, even at +0.16 em (10.0:1), would still fill the 190 px logo slot of the '
        '390 px mobile mock and sit 22 px from the icons, so the header cut adds the first name above (6.4:1 '
        'overall). In the mobile mock the logo then shows at its full 26 px height, 167 px wide, 33 px clear of '
        'the icons; the first name there is about 6 px tall: legible on a phone screen, only texture in a 1x '
        'render. On desktop the logo is smaller than before (244 px wide at 38 px, was 430 px). The header cut '
        '(+0.16 em) and the stacked version (+0.28 em) are two trackings of the same surname.',
        'Small versions: the circle is sized per script to keep every part of the letters at least 7% of the '
        'diameter from the rim (Latin D 257, Greek D 225 at cap 100), so at 16 px GK is about 12% smaller than ΓΚ '
        'and the G counter partly fills in. The small ΓΚ sits about 2% of the diameter low, so that its cut '
        'lands on one whole pixel row at 16 px.',
        'The brush K in the wordmark is subtle: its rounded tip shows from about a 30 px cap height up; below that '
        '(including the header, surname cap 16-24 px) the wordmark reads as plain Ysabeau.',
    ],
}

CONCEPT['construction'] = (
    'A solid berry circle with G+K / Γ+Κ cut out as negative space (on dark backgrounds the seal turns dusty '
    'rose and the letters show the background). Letters are Ysabeau 640, cap height 0.40 of the circle, centred '
    'halfway between their ink box and their ink centroid (dx +1.3 Latin, +3.5 Greek) and set 2 units high. Each '
    'script has one visible link. Latin: the G\'s crossbar is moved (and the K\'s arm lowered) so the bar\'s top '
    'edge and the K\'s arm-to-stem crotch are on one horizontal line (y -51.9 at cap 100), and the bar runs on '
    'across the 9-unit G-K gap into the K\'s stem, so bar top, stem and the K\'s arm read as one continuous line; '
    'above and below the bar G and K stay 9 units apart. Greek: the K\'s stem starts where the font\'s Γ arm ends; '
    'the arm runs on over the stem, overhangs its right edge by 4 units, and the stem stops one seal-coloured cut '
    'below the arm (9 units at cap 100, the gap width: 1.1 px at 32 px), so the arm passes in front of the K and '
    'the pair never closes into a Π. The G\'s upper terminal and the Γ arm\'s end are cut parallel to the K\'s '
    'arm, so the Γ arm\'s end and the K\'s arm frame a parallel slanted channel. The K leg is one brush-tip '
    'stroke drawn as clean cubics (9 nodes): it swells early to 1.14x the stem at a quarter of its length, then '
    'narrows with convex sides into a domed tip (radius 3.6% of the cap height) that sits on the baseline just '
    'inside the arm\'s right extent. A -small version for 16-32 px uses wght 820, keeps the leg joined (no '
    'channel), a blunter dome, a 17-unit G-K gap bridged by the bar in the same way, the Γ arm 10% shorter with '
    'the K\'s stem 12 units past its end, and a circle sized per script so every part of the letters stays at '
    'least 7% of the diameter from the rim (Latin D 257, Greek D 225). In the small ΓΚ the cut under the arm is '
    'exactly one pixel row at 16 px (D/16 = 14.1 units, 2 px at 32 px) and the pair is moved 3.9 units down so '
    'that row falls on the 16 px pixel grid. Wordmark: KERAMIDAS / ΚΕΡΑΜΙΔΑΣ in Ysabeau 420 with optical '
    'kerning, the K / Κ leg rebuilt as the same brush stroke (no heavier than the font\'s leg); espresso. Header '
    'logo (primary-*.svg) is the header cut: the surname tracked +0.16 em (10.0:1 Latin, 10.1:1 Greek on its own) '
    'with the first name above at 0.36 of its size, 6.4:1 overall, plus one kerning pair for this cut (Ρ-Α -3 '
    'units). Stacked version: seal (4 caps across), first name, surname at +0.28 em, for labels and packaging.')

if __name__ == '__main__':
    o = build()
    print('\n'.join(sorted(o)))
