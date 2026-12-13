#!/usr/bin/env python3
"""a2-gonia «Αγκαλιά · Γωνία»: the first letter is a right-angled corner that holds the K.

The Γ is a shoulder line (a square corner: stem + arm). The K stands in that corner at one even gap; its arm
and leg meet at a right angle at mid-height, and its arm rises like a lapel to the mark's top corner. The Γ's
arm end is cut at 45 degrees, parallel to the K's arm, so a parallel lapel channel runs between them (a cut
only a square-cornered letter can make). The Latin G is the same Γ completed by its counter-corner (bottom bar
+ jaw) with a 2 w square tooth level with the K's vertex; the K's arm tip is also the G's upper terminal. The
top half of GK and ΓΚ is the same drawing.

Wordmark: Inter Tight 380 (OFL), spaced capitals; K, R, Ρ and Σ redrawn on the mark's 45-degree right angle
and mid-line; optically kerned. Header lock-up: surname centred on the mark (its middle line = the K's vertex).

FILE USE: the lock-up mark (w 6.0) and the stacked mark (w 5.8) are light optical cuts; never scale them up for
signage. Signs and large print use monogram-*.svg (master, w 7). Favicons: -small for 16-24 px, -32 for 32-48 px.

All geometry lives here; run `python3 build.py` to regenerate every SVG and concept.json.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
H = 100.0


def f(v):
    return gk._fmt(v)


def line(*p):
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in p)


def S(d, w):
    return gk.stroke(d, w, 'butt', 'miter')


def bisect(fn, lo, hi, n=90):
    flo = fn(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        fm = fn(mid)
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    return (lo + hi) / 2


def ray(x, y, deg, up, L=600):
    a = math.radians(deg)
    return x + L * math.cos(a), (y - L * math.sin(a)) if up else (y + L * math.sin(a))


# ------------------------------------------------------------------ the K

def diag_angle(x0, y0, w, xr, y_target, up):
    """Angle of a diagonal of width w leaving (x0, y0) so that its outer edge meets x = xr at y_target.
    up=True: the arm (rising to the right, outer edge = lower-right edge);
    up=False: the leg (falling to the right, outer edge = upper-right edge)."""
    def g(th):
        t = math.radians(th)
        run = xr - x0 - (w / 2) * math.sin(t)
        if up:
            return y0 + (w / 2) * math.cos(t) - run * math.tan(t) - y_target
        return y0 - (w / 2) * math.cos(t) + run * math.tan(t) - y_target
    return bisect(g, 5, 85)


def k_shape(sx, ktop, kbot, w, vy, arm_xr, arm_top, leg_xr, f_arm, f_leg, wd=None, stem=True, square=False):
    """A K whose stem's left edge is sx. Arm and leg leave the stem's centre line at height vy.
    The arm's tip is cut level at arm_top and plumb at arm_xr, keeping a plumb flat f_arm;
    the leg's foot is cut level at kbot and plumb at leg_xr, keeping a plumb flat f_leg.
    wd: width of the diagonals (default w)."""
    wd = w if wd is None else wd
    cx = sx + w / 2
    if square:   # arm and leg at 45 degrees: they meet at a right angle
        arm_deg = leg_deg = 45.0
    else:
        arm_deg = diag_angle(cx, vy, wd, arm_xr, arm_top + f_arm, True)
        leg_deg = diag_angle(cx, vy, wd, leg_xr, kbot - f_leg, False)
    arm = gk.intersect(S(line((cx, vy), ray(cx, vy, arm_deg, True)), wd),
                       gk.rect(sx, arm_top, arm_xr - sx, kbot - arm_top + 50))
    leg = gk.intersect(S(line((cx, vy), ray(cx, vy, leg_deg, False)), wd),
                       gk.rect(sx, arm_top - 50, leg_xr - sx, kbot - arm_top + 50))
    parts = [arm, leg] + ([gk.rect(sx, ktop, w, kbot - ktop)] if stem else [])
    return gk.union(*parts), dict(arm_deg=arm_deg, leg_deg=leg_deg, cx=cx, vy=vy)


def parallel_x(cx, vy, deg, off, y):
    """x where the line parallel to a rising diagonal's centre line (offset `off`, negative = to the
    upper-left) crosses height y."""
    t = math.radians(deg)
    px, py = cx + math.sin(t) * off, vy + math.cos(t) * off
    return px + (py - y) / math.tan(t)


# ------------------------------------------------------------------ the monogram

def mark(script, W=72.0, w=8.0, g=6.5, hc=0.9, vy=52.0, tip=0.3, leg_tip=0.3, jaw=None, notch_g=None,
         snap=None, stub=0.0, square=False, mitre=False, pixel_mitre=False):
    """GK or ΓΚ, H = 100 tall, W wide.

    - Γ: stem (w) + arm (w * hc, horizontals a touch lighter, as in type). The arm's lower corner keeps the
      gap notch_g (perpendicular) to the K's arm. mitre=False: the arm ends square and a V notch opens upward;
      mitre=True: the arm end is cut parallel to the K's arm, a lapel channel of even width notch_g;
      mitre='rv': cut perpendicular to the K's arm (right-angle V). pixel_mitre: the cut as a pixel staircase.
    - K: stem g inside the Γ's stem and g under its arm; arm and leg leave the stem's centre line at vy.
      The arm rises to the mark's top line and ends in a square corner at (W, 0).
    - Greek: the K's leg runs to the bottom-right corner (W, H).
    - Latin: the same Γ continues into a bottom bar and a jaw (right side) that rises to the vertex line
      (jaw top = vy unless `jaw` is given); the K is held inside at the even gap g from the bottom bar
      and from the jaw, and its arm tip doubles as the G's upper terminal.
    """
    wh = w * hc
    ng = g if notch_g is None else notch_g
    sx = w + g
    ktop = wh + g
    if script == 'latin':
        kbot, leg_xr = H - wh - g, W - w - g
    else:
        kbot, leg_xr = H, W
    if square:   # put the vertex where a 45-degree arm keeps its tip flat (tip * w) on the corner (W, 0)
        t = math.radians(45)
        vy = (W - sx - w / 2 - (w / 2) * math.sin(t)) * math.tan(t) + tip * w - (w / 2) * math.cos(t)
        if script == 'latin':   # the 45-degree leg's foot keeps the even gap g to the jaw
            leg_xr = W - w - g
    k, info = k_shape(sx, ktop, kbot, w, vy, W, 0.0, leg_xr, tip * w, leg_tip * w, square=square)
    a = parallel_x(info['cx'], vy, info['arm_deg'], -(w / 2 + ng), wh)
    if snap:   # pixel grid for the favicon version: the arm ends on a whole pixel
        a = math.floor(a / snap + 1e-6) * snap
    if mitre:
        # the lapel seam: the Γ's arm end is cut on the K's arm angle, so the notch becomes a channel of even
        # width ng running parallel to the K's arm, from the arm's underside out through the top line
        at = parallel_x(info['cx'], vy, info['arm_deg'], -(w / 2 + ng), 0.0)
        if mitre == 'rv':   # right-angle V: the arm end cut perpendicular to the K's arm (parallel to its leg)
            at = a - wh
        if pixel_mitre and snap:   # favicon: the cut as a one-pixel staircase on the grid
            rows = int(round(wh / snap))
            arm = gk.union(*[gk.rect(0, r * snap, math.floor(parallel_x(info['cx'], vy, info['arm_deg'], -(w / 2 + ng),
                                                                           (r + 1) * snap) / snap + 1e-6) * snap, snap)
                             for r in range(rows)])
        else:
            arm = gk.polygon([(0, 0), (at, 0), (a, wh), (0, wh)])
        info['at'] = at
    else:
        arm = gk.rect(0, 0, a, wh)
    parts = [gk.rect(0, 0, w, H), arm, k]
    if script == 'latin':
        jy = vy if jaw is None else jaw
        parts += [gk.rect(0, H - wh, W, wh), gk.rect(W - w, jy, w, H - jy)]
        if stub:   # optional short inward tooth at the jaw top
            parts.append(gk.rect(W - w - stub, jy, stub + w, wh))
    info.update(a=a, W=W, w=w, g=g, ktop=ktop, kbot=kbot)
    return gk.union(*parts), info


def square_w(w, g, tip=0.3):
    """Width at which a 45-degree arm from the vertex at mid-height (y = 50) ends with its tip flat (tip * w)
    exactly on the corner (W, 0); by symmetry the Greek 45-degree leg then ends on (W, H)."""
    h = (w / 2) * math.sqrt(0.5)
    return (w + g + w / 2) + h + H / 2 + h - tip * w


CHANNEL = 1.4   # the lapel channel's width, in gaps: wide enough to stay open at 38 px (3 px in the header)
TOOTH = 2.0     # the G's tooth reaches TOOTH * w inside the jaw (round 2 review: 1 w was 1-2 px in the header)


def sq(w, g, **kw):
    return dict(W=square_w(w, g), w=w, g=g, hc=0.9, vy=H / 2, stub=TOOTH * w, square=True, mitre=True,
                notch_g=CHANNEL * g, **kw)


MASTER = sq(7.0, 6.5)
LOCK = sq(6.0, 5.8)     # header lock-up weight: 1.05 x the wordmark's stem at the lock-up cap (5.75)
STACK = sq(5.8, 5.6)
# favicons, drawn on the pixel grid. 16 px grid (1 px = 6.25 units), for 16-24 px: 2 px strokes, 1 px gaps,
# 45-degree K with its vertex on row 8, 2 px tooth, the channel as a one-pixel staircase, mark 13 px wide
PX = H / 16
SMALL = dict(W=13 * PX, w=2 * PX, g=PX, hc=1.0, tip=0.207, leg_tip=0.207, notch_g=1.5 * PX, snap=PX,
             stub=2 * PX, square=True, mitre=True, pixel_mitre=True)
SMALL_X0 = -2 * PX      # 2 px margin on the left, 1 px on the right (the left side carries the double stem)
# 32 px grid (1 px = 3.125 units), for 32-48 px: 2 px strokes and gaps, close to the master's weight
P32 = H / 32
SMALL32 = dict(W=21 * P32, w=2 * P32, g=2 * P32, hc=1.0, tip=0.708, leg_tip=0.708, notch_g=3 * P32, snap=P32,
               stub=4 * P32, square=True, mitre=True, pixel_mitre=True)
SMALL32_X0 = -6 * P32


# ------------------------------------------------------------------ wordmark

WM_FONT, WM_VAR, WM_TRACK = 'Inter Tight', {'wght': 380}, 0.30
FN_FONT, FN_VAR, FN_TRACK = 'Inter Tight', {'wght': 500}, 0.46
SQ2 = math.sqrt(2)
# optical kerning, units of 1/100 cap, index = glyph before the gap (set after the redraw: first pass from an
# area metric, then judged pair by pair at a 100 px cap and in the blur test)
KERN = {
    'KERAMIDAS': {0: -9.0, 1: -5.0, 2: -3.5, 3: -2.5, 4: -0.5, 5: -0.5, 6: -2.5, 7: -4.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -9.0, 1: -5.0, 2: -8.5, 3: -2.5, 4: -0.5, 5: -2.0, 6: -1.5, 7: -3.0},
}
REDRAWN = ('K', 'Κ', 'R', 'Ρ', 'Σ')
LOCK_GAP = {'latin': 0.72, 'greek': 0.66}   # mark-to-surname gap in mark widths (the Greek's right side is open)
R_BOWL = 61.0      # the R / Ρ bowl's right extreme from the stem's left edge (cap / 100); the font's P: 67.1
SIGMA = dict(top=66.0, bot=69.0, flat=3.0)   # Σ bar lengths and the plumb flat at its vertex (cap / 100)


def _size(cap, font=WM_FONT, var=WM_VAR):
    return cap * 100 / gk.font_metrics(font, 100, var)['cap_height']


def font_glyph(ch, cap, font=WM_FONT, var=WM_VAR):
    return gk.text(ch, font, _size(cap, font, var), variations=var)['d']


def stem_width(font, var, cap):
    """Measured stem of the font's I at this cap height."""
    b = gk.bbox(font_glyph('I', cap, font, var))
    return b[2] - b[0]


def ink_runs(d, x, cap, step=None):
    """Vertical ink runs [(y0, y1), ...] of outline d on the line at x (top to bottom)."""
    step = step or cap / 1000
    runs, y = [], -cap * 1.2
    while y < cap * 0.2:
        hit = bool(gk.intersect(d, gk.rect(x, y, step, step)))
        if hit and runs and abs(runs[-1][1] - y) < step * 0.5:
            runs[-1][1] = y + step
        elif hit:
            runs.append([y, y + step])
        y += step
    return runs


def bar_width(var, cap):
    """Measured thickness of the font's horizontal bars (E's top bar)."""
    E = font_glyph('E', cap, var=var)
    b = gk.bbox(E)
    r = ink_runs(E, b[0] + (b[2] - b[0]) * 0.6, cap, cap / 400)
    return r[0][1] - r[0][0]


def word_k(cap, s_v, s_d):
    """The wordmark K, drawn on the monogram's K: arm and leg leave the stem's centre line at mid-height at
    45 degrees (a right angle between them), cut level with the cap line and the baseline.
    y from -cap (top) to 0 (baseline), stem's left edge at x = 0."""
    d, _ = k_shape(0, -cap, 0, s_v, -cap / 2, 10 * cap, -cap, 10 * cap, 0.0, 0.0, wd=s_d, square=True)
    return d


def p_mid(cap, var=WM_VAR, right=None):
    """P drawn on the mark's grid: the font's stem, bar and round weights, but the bowl's lower bar is centred
    on the mid-line (y = -cap / 2: the K's vertex height and the E's middle bar). The rounds are cubic
    quarters with the roundness fitted to the font's own P (outer 0.624, inner 0.65) and the same aspect,
    so the bowl is the font's bowl, only shorter. `right`: the bowl's right extreme from the stem's left
    edge, in units of cap / 100."""
    P = font_glyph('P', cap, var=var)
    x0 = gk.bbox(P)[0]
    sv, th = stem_width(WM_FONT, var, cap), bar_width(var, cap)
    tv = 0.989 * sv                           # the round's thickness at its extreme, as in the font's P
    xr = x0 + (R_BOWL if right is None else right) * cap / 100
    yt, yb = -cap, -cap / 2 + th / 2
    ym, bo = (yt + yb) / 2, (yb - yt) / 2
    bi = bo - th
    ao, ai = 1.066 * bo, 1.062 * bi           # the font's round aspect (outer, inner)
    ko, ki = 0.624, 0.65
    xs = x0 + sv / 2

    def ring(xr_, a, b, k, top, bot):
        xb = xr_ - a
        return (f'M{f(xs)} {f(top)}H{f(xb)}C{f(xb + k * a)} {f(top)} {f(xr_)} {f(ym - k * b)} {f(xr_)} {f(ym)}'
                f'C{f(xr_)} {f(ym + k * b)} {f(xb + k * a)} {f(bot)} {f(xb)} {f(bot)}H{f(xs)}Z')
    bowl = gk.subtract(ring(xr, ao, bo, ko, yt, yb), ring(xr - tv, ai, bi, ki, yt + th, yb - th))
    return gk.union(gk.rect(x0, -cap, sv, cap), bowl), x0, sv


def glyph_R(cap, var=WM_VAR):
    """R = the mid-line P + the K's leg: it leaves the stem/bowl joint at the K's vertex height at 45 degrees."""
    d, x0, sv = p_mid(cap, var)
    cx = x0 + sv / 2
    leg = gk.intersect(S(line((cx, -cap / 2), ray(cx, -cap / 2, 45, False)), 0.94 * sv),
                       gk.rect(x0, -cap, 2 * cap, cap))
    return gk.union(d, leg)


def glyph_sigma(cap, var=WM_VAR, top=None, bot=None, flat=None):
    """Σ rebuilt on the K's right angle: two 45-degree diagonals leave the bars' inner corners and meet at
    mid-height (90 degrees between them, like the K's arm and leg); bar ends cut plumb, vertex cut plumb."""
    top = (SIGMA['top'] if top is None else top) * cap / 100
    bot = (SIGMA['bot'] if bot is None else bot) * cap / 100
    flat = (SIGMA['flat'] if flat is None else flat) * cap / 100
    sv, sh = stem_width(WM_FONT, var, cap), bar_width(var, cap)
    sd = 0.94 * sv
    hd = sd / 2 * SQ2
    xa = hd                       # centre line x where it leaves the bars' inner corners
    xv = xa + (cap / 2 - sh)      # centre line vertex at mid-height
    cl = line((xa - 40, -cap + sh - 40), (xv, -cap / 2), (xa - 40, -sh + 40))
    diag = gk.intersect(gk.stroke(cl, sd, 'butt', 'miter', 10), gk.rect(0, -cap, xv + hd - flat / 2, cap))
    return gk.union(diag, gk.rect(0, -cap, top, sh), gk.rect(0, -sh, bot, sh))


def redrawn(ch, cap, var=WM_VAR):
    sv = stem_width(WM_FONT, var, cap)
    if ch in ('K', 'Κ'):
        return word_k(cap, sv, 0.94 * sv)
    if ch == 'R':
        return glyph_R(cap, var)
    if ch == 'Ρ':
        return p_mid(cap, var)[0]
    if ch == 'Σ':
        return glyph_sigma(cap, var)
    return None


def word_glyphs(s, cap, font=WM_FONT, var=WM_VAR, tracking=WM_TRACK, kern=None, redraw=True):
    """[(char, outline)] placed with the font's advances + tracking + optical kerning; redrawn glyphs keep
    the font glyph's left edge."""
    adj = {i: v * cap / 100 for i, v in (kern or {}).items()}
    t = gk.text(s, font, _size(cap, font, var), tracking=tracking, variations=var, adjust=adj)
    out = []
    for gl in t['glyphs']:
        d = gl['d']
        nd = redrawn(gl['char'], cap, var) if (redraw and gl['char'] in REDRAWN) else None
        if nd:
            d = gk.translate(nd, gk.bbox(d)[0] - gk.bbox(nd)[0], 0)
        out.append((gl['char'], d))
    return out


def word(s, cap, font=WM_FONT, var=WM_VAR, tracking=WM_TRACK, kern=None, redraw=True):
    """Surname outlines, left edge at x = 0, baseline y = 0. Returns (d, width)."""
    d = gk.union(*[g for _, g in word_glyphs(s, cap, font, var, tracking, kern, redraw)])
    b = gk.bbox(d)
    return gk.translate(d, -b[0], 0), b[2] - b[0]


# ------------------------------------------------------------------ lock-ups

def lockup(script, gap=None):
    """Horizontal header lock-up: the monogram (lock-up weight) and the surname centred on it. The surname's cap
    height is half the mark (cap line y = 25, baseline y = 75), so its middle line is the mark's mid-line
    (y = 50): the K's vertex, the top of the G's tooth, and in the word the E's bar, the R / Ρ bowl joint and
    the K's vertex all sit on it. The theme centres the logo box, so the surname sits on the icons' line."""
    m, info = mark(script, **LOCK)
    cap = H / 2
    sur = 'KERAMIDAS' if script == 'latin' else 'ΚΕΡΑΜΙΔΑΣ'
    d, wd = word(sur, cap, kern=KERN.get(sur))
    gap = LOCK_GAP[script] * LOCK['W'] if gap is None else gap
    d = gk.translate(d, LOCK['W'] + gap, H / 2 + cap / 2)
    return [(m, ESP), (d, ESP)]


def stacked(script, cap=34.0, mono_h=110.0, g1=40.0, g2=22.0, fcap=12.0):
    m, info = mark(script, **STACK)
    sur, first = ('KERAMIDAS', 'GIORGOS') if script == 'latin' else ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')
    d, wd = word(sur, cap, kern=KERN.get(sur))
    fd, fw = word(first, fcap, FN_FONT, FN_VAR, FN_TRACK, redraw=False)
    s = mono_h / H
    m = gk.translate(gk.scale(m, s), wd / 2 - STACK['W'] * s / 2, 0)
    d = gk.translate(d, 0, mono_h + g1 + cap)
    fd = gk.translate(fd, wd / 2 - fw / 2, mono_h + g1 + cap + g2 + fcap)
    return [(m, ESP), (d, ESP), (fd, BERRY)]


def mark_svg(d, W, pad_ratio):
    """Square file centred on the construction box (0, 0, W, H)."""
    side = H * (1 + 2 * pad_ratio)
    return gk.svg([(d, ESP)], (W / 2 - side / 2, H / 2 - side / 2, side, side))


CONCEPT = {
    "key": "a2-gonia",
    "name": "Αγκαλιά · Γωνία",
    "idea_el": "Το Γ είναι μια καθαρή ορθή γωνία, σαν τον ώμο ενός καλοραμμένου σακακιού, και κρατά το Κ μέσα της· η άκρη του Γ κόβεται λοξά, παράλληλα με το χέρι του Κ, όπως η εγκοπή στο πέτο. Το λατινικό G είναι η ίδια γωνία που κλείνει από κάτω, με ένα μικρό δόντι στο ύψος της μέσης του Κ, οπότε το ελληνικό και το λατινικό σήμα είναι ένα και το ίδιο σχέδιο.",
    "fonts": [
        {
            "family": "Inter Tight",
            "settings": "wght 380, tracking 0.30 em; K, R, Ρ and Σ redrawn on the mark's 45-degree right angle and mid-line; optical kerning per pair (surname)",
            "license": "OFL"
        },
        {
            "family": "Inter Tight",
            "settings": "wght 500, tracking 0.46 em, cap 0.35 of the surname cap (first name, stacked version only, berry)",
            "license": "OFL"
        }
    ],
    "colors": {
        "main": "#2B2220",
        "accent": "#7A2E44"
    },
    "construction": "Drawn on H = 100. Γ: stem w = 7 and arm 0.9 w (horizontals a touch lighter, as in type); square corner. K: its stem stands one even gap g = 6.5 inside the Γ's stem and under its arm; arm and leg leave the stem's centre line at mid-height (y = 50) at 45 degrees, so they meet at a right angle. W = 69.85 is solved so that the 45-degree arm ends exactly on the mark's top-right corner (W, 0) with a 0.3 w plumb flat; in the Greek the leg mirrors it into the bottom-right corner. Lapel channel (the a2 signature, in both scripts): the Γ's arm end is cut at 45 degrees, parallel to the K's arm, so between them runs one parallel-sided channel 1.4 g wide (9.1 in the master, 8.1 in the lock-up = 3.1 px in the 38 px header) from the arm's underside out through the top line; the Γ's arm ends at x = 49.2 on top and 42.9 underneath. A rounded corner cannot make this cut. Latin GK: the same Γ continues into a bottom bar and a jaw that rises to mid-height, where a square tooth turns inward 2 w (to x = 48.85, 0.9 w tall), level with the K's vertex; it stops 14.6 units (perpendicular) short of the K's leg, so it never becomes a full crossbar. The K stands inside at g from the bottom bar, its 45-degree leg is cut plumb at g from the jaw, and its arm tip is the G's upper terminal. So the top half of GK and ΓΚ is the same drawing; the Latin only adds the counter-corner. Optical cuts: master w 7 / g 6.5; lock-up w 6.0 / g 5.8 (the wordmark stem at the lock-up cap is 5.75); stacked w 5.8 / g 5.6. Favicons are drawn on the pixel grid: monogram-*-small.svg on the 16 px grid, for 16-24 px (2 px strokes, 1 px gaps, 45-degree K with its vertex on row 8, 2 px tooth, the channel as a one-pixel staircase, mark 13 px wide); monogram-*-32.svg on the 32 px grid, for 32-48 px (2 px strokes and gaps, 3 px channel, 4 px tooth, mark 21 px wide); above 48 px use the master. FILE USE: the lock-up mark (w 6.0, inside primary-*.svg) and the stacked mark (w 5.8) are light optical cuts for their sizes and must never be scaled up for signage or large print; signs, shop windows and anything larger than the header use monogram-*.svg (the master, w 7) and a sign lock-up rebuilt from it. Header: monogram + surname centred on it. The surname's cap height is H / 2 (cap line y = 25, baseline y = 75), so its middle line is the mark's mid-line: the K's vertex and the top of the G's tooth; in the word the E's middle bar, the R / Ρ bowl joint and the K's vertex sit on the same line. The theme centres the logo box, so the surname sits on the icons' line. Gap 0.72 W (Latin) and 0.66 W (Greek, whose right side is open); aspect 6.25:1 and 6.1:1 (surname cap 19 px in the 38 px desktop header, 13 px in the 26 px mobile header). Wordmark: Inter Tight 380, tracking 0.30 em, with four letters redrawn on the mark's rules. K: font stem, diagonals 0.94 of it, vertex at mid-height, 45 degrees. R: a P whose bowl's lower bar is centred on the mid-line (cubic rounds with the roundness fitted to the font's own P, 0.624 outer and 0.65 inner, same aspect and weights), plus the K's 45-degree leg leaving the stem/bowl joint, so R and K share one leg. Ρ: the same mid-line bowl. Σ: rebuilt on the K's right angle, two 45-degree diagonals leave the bars' inner corners and meet at mid-height, bar ends and vertex cut plumb. A and Δ keep the font's flat apex (already 1.05 stem wide) and S its level-cut terminals (already square to the stroke). Optical kerning in 1/100 cap (redrawn letters keep the font glyph's left edge; first pass from an area metric anchored on the straight pairs, then judged in a blur test): K-E -9, E-R -5, R-A -3.5, A-M -2.5, M-I -0.5, I-D -0.5, D-A -2.5, A-S -4; Κ-Ε -9, Ε-Ρ -5, Ρ-Α -8.5, Α-Μ -2.5, Μ-Ι -0.5, Ι-Δ -2, Δ-Α -1.5, Α-Σ -3. Stacked: monogram, surname (cap 34), first name in berry (Inter Tight 500, cap 12, tracking 0.46 em).",
    "weaknesses": [
        "The cold read has still not been done with people. The tooth now reaches 2 w (2 px in the favicon), and in the proofs the Latin reads as G + K at 240, 38 and 26 px, but that is the designer's own eye. Unlabelled cards (mark alone at 240, 38 and 16 px) are ready; do not show the Latin to the client until most readers answer 'G and K' rather than 'K in a box'.",
        "Square G letterforms belong to a technical family (Eurostile, Microgramma). The calm depends on the light weight, the tall 0.70 proportion and the bevelled lapel cut; drawn heavy, in metal or on a dark sign, it can tip toward an engineering look.",
        "Sibling a1 «Κύκλος» still shares the basic gestalt of the Greek (a Γ that holds a K whose arm reaches the top corner). a2 differs by the square corner, the 45-degree right-angle K and the bevelled lapel channel. These show clearly at 240 and 38 px; at 16 px only the crisp corner and a one-pixel step at the arm end remain.",
        "The lapel channel is 1.4 g, wider than the mark's other gaps. This is a deliberate exception so that it stays open at 38 px. If it fills in (foil, embroidery, tiny print), the Γ's arm and the K's arm form one top line and ΓΚ can drift toward an R-like form.",
        "Greek double vertical: the Γ's stem and the K's stem stand one gap apart. At sign size the bevelled arm makes it read as collar and post rather than as a door frame, so the gap is kept even. If a real sign mock-up says otherwise, widen the stem gap to about 1.3 g in both scripts.",
        "The Latin K is asymmetric (its arm runs to the outer corner, its leg stops inside the G at the even gap), while the Greek K and the wordmark K are symmetric right-angle Ks. Side by side the Latin (a closed rectangle) also looks heavier than the open Greek.",
        "The 16 px favicon (-small) has strokes at 12.5 % of its height against 7 % in the master, so it suits 16-24 px only. The proof sheet also renders it at 32 px, where it looks bolder than the brand; at 32-48 px the -32 file (2 px strokes, close to the master) must be used.",
        "The wordmark is still Inter Tight at its core: E, A, M, I, D, S and Δ are the font's own. Only K, R, Ρ and Σ carry the mark's 45-degree angle, and M keeps the font's deep, steeper V. The mid-line Ρ has a smaller bowl than the font's P, which is right for the system but makes it a little narrower than the Inter Ρ a reader might expect.",
        "In GK KERAMIDAS / ΓΚ ΚΕΡΑΜΙΔΑΣ the K appears twice near the join.",
        "Berry appears only in the stacked version's first name; the header logo and the monograms are espresso only."
    ]
}


def main():
    for s in ('latin', 'greek'):
        m, _ = mark(s, **MASTER)
        gk.write(f'{OUT}/monogram-{s}.svg', mark_svg(m, MASTER['W'], 0.06))
        ms, _ = mark(s, **SMALL)
        gk.write(f'{OUT}/monogram-{s}-small.svg', gk.svg([(ms, ESP)], (SMALL_X0, 0, H, H)))
        m32, _ = mark(s, **SMALL32)
        gk.write(f'{OUT}/monogram-{s}-32.svg', gk.svg([(m32, ESP)], (SMALL32_X0, 0, H, H)))
        gk.write(f'{OUT}/primary-{s}.svg', gk.svg(lockup(s)))
        gk.write(f'{OUT}/stacked-{s}.svg', gk.svg(stacked(s)))
    if CONCEPT:
        with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
            json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
            fh.write('\n')


if __name__ == '__main__':
    main()
