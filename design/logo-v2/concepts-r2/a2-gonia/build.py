#!/usr/bin/env python3
"""a2-gonia «Αγκαλιά · Γωνία»: the first letter is a right-angled corner that holds the K.

Round 2, final review (cold read): the earlier Γ had a short arm (the K's arm ran up to the top corner), so the
Greek read as "IK", "rK" or "FK" and the Latin as "K in a box". Rebuilt: the Γ is a square corner whose arm runs
over the whole K, like a shoulder line over the body; its end is cut parallel to the K's arm (the shoulder seam),
the underside ending exactly over the K's arm tip. The K stands under the arm, a tall K at 53 degrees, regular
weight (w 9 on H 100). The Latin G is the same corner continued into a bottom bar and a jaw; the upper right stays
open (the G's mouth), and the jaw's tooth reaches into the K's open angle and stops one even gap from it.

Wordmark: Inter Tight 380 (OFL), spaced capitals; K, R, Ρ and Σ redrawn on the mark's 53-degree K and mid-line;
optically kerned. Header lock-up: surname centred on the mark's mid-line.

FILE USE: the lock-up mark (w 7) and the stacked mark (w 7.5) are lighter optical cuts; never scale them up for
signage. Signs and large print use monogram-*.svg (master, w 9). Favicons: -small for 16-24 px, -32 for 32-48 px.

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


def ray(x, y, deg, up, L=600):
    a = math.radians(deg)
    return x + L * math.cos(a), (y - L * math.sin(a)) if up else (y + L * math.sin(a))


# ------------------------------------------------------------------ the K

ANGLE = 53.0   # the K's arm and leg, degrees from the horizontal (mark, wordmark K and R): a tall, tailored K


def k_shape(sx, ktop, kbot, w, vy, xr, wd=None, deg=ANGLE):
    """A K whose stem's left edge is sx, from ktop to kbot. Arm and leg (width wd) leave the stem's centre line
    at height vy at `deg`; the arm's tip is cut level at ktop and the leg's foot level at kbot; both are cut
    plumb at xr (pass a large xr for no plumb cut)."""
    wd = w if wd is None else wd
    cx = sx + w / 2
    box = gk.rect(sx, ktop, xr - sx, kbot - ktop)
    arm = gk.intersect(S(line((cx, vy), ray(cx, vy, deg, True)), wd), box)
    leg = gk.intersect(S(line((cx, vy), ray(cx, vy, deg, False)), wd), box)
    return gk.union(gk.rect(sx, ktop, w, kbot - ktop), arm, leg)


def k_reach(cx, vy, ktop, wd, deg=ANGLE):
    """x of the K's right extreme: where the arm's lower edge meets its level-cut tip (ktop)."""
    t = math.radians(deg)
    return cx + (vy - ktop) / math.tan(t) + (wd / 2) / math.sin(t)


# ------------------------------------------------------------------ the monogram

def mark(script, w=9.0, wh=None, g=7.5, gs=10.0, deg=ANGLE, wdr=0.92, seam=True, px=None):
    """GK or ΓΚ on H = 100. Returns (outline, info).

    - Γ (both scripts): a square corner. Stem w, arm wh (0.85 w: horizontals a touch lighter, as in type).
      The arm runs over the whole K. seam=True: its end is cut parallel to the K's arm (the shoulder seam),
      the underside ending exactly over the K's arm tip.
    - K: its stem stands gs from the Γ's stem and g under the arm; arm and leg leave the stem's centre line at
      the K's mid-height at `deg` (tall, symmetric), tips cut level. Greek: the K stands on the baseline.
    - Latin: the same corner continues into a bottom bar (wh) and a jaw (w) one gap g right of the K's foot;
      the jaw turns inward at the K's vertex height into a tooth (wh) that reaches into the K's open angle and
      stops one even gap g (perpendicular) from its arm and leg. The upper right stays open: the G's mouth.
    - px: pixel size for the favicon cuts; the arm end, the K's right edge, the jaw and the tooth snap to
      whole pixels.
    """
    wh = 0.85 * w if wh is None else wh
    t = math.radians(deg)
    sx = w + gs
    cx = sx + w / 2
    kt = wh + g
    kb = H - wh - g if script == 'latin' else H
    vy = (kt + kb) / 2
    wd = wdr * w
    kr = k_reach(cx, vy, kt, wd, deg)
    if px:
        kr = round(kr / px) * px
    k = k_shape(sx, kt, kb, w, vy, kr, wd, deg)
    if seam:
        top = kr + wh / math.tan(t)
        if px:
            top = round(top / px) * px
        arm = gk.polygon([(0, 0), (top, 0), (kr, wh), (0, wh)])
    else:
        top = kr
        arm = gk.rect(0, 0, kr, wh)
    parts = [gk.rect(0, 0, w, H), arm, k]
    info = dict(w=w, wh=wh, g=g, gs=gs, deg=deg, cx=cx, vy=vy, kt=kt, kb=kb, kr=kr, top=top, W=max(top, kr))
    if script == 'latin':
        xj = kr + g
        W = xj + w
        # the tooth's tip: one gap g (perpendicular) from the K's arm and leg
        tt = cx + (g + wd / 2 + (wh / 2) * math.cos(t)) / math.sin(t)
        if px:
            tt = math.ceil(tt / px - 1e-6) * px
        ty = vy - wh / 2
        parts += [gk.rect(0, H - wh, W, wh), gk.rect(xj, ty, w, H - ty), gk.rect(tt, ty, W - tt, wh)]
        info.update(xj=xj, tt=tt, W=W)
    return gk.union(*parts), info


MASTER = dict(w=9.0, g=7.5, gs=10.0)
LOCK = dict(w=7.0, g=6.0, gs=8.0)     # header lock-up: lighter optical cut, close to the wordmark's weight
STACK = dict(w=7.5, g=6.5, gs=8.5)
# favicons, drawn on the pixel grid. 16 px grid (1 px = 6.25 units), for 16-24 px: 2 px strokes, 1 px gap under
# the arm, 2 px between the stems, the K at 45 degrees (clean pixel steps), square arm end (a 1 px seam is noise)
PX = H / 16
SMALL = dict(w=2 * PX, wh=2 * PX, g=PX, gs=2 * PX, deg=45.0, wdr=1.0, seam=False, px=PX)
# 32 px grid (1 px = 3.125 units), for 32-48 px: 3 px stems, 2 px horizontals and gaps, 3 px between the stems,
# the master's 53-degree K and the seam cut
P32 = H / 32
SMALL32 = dict(w=3 * P32, wh=2 * P32, g=2 * P32, gs=3 * P32, px=P32)


# ------------------------------------------------------------------ wordmark

WM_FONT, WM_VAR, WM_TRACK = 'Inter Tight', {'wght': 380}, 0.30
FN_FONT, FN_VAR, FN_TRACK = 'Inter Tight', {'wght': 500}, 0.46
# optical kerning, units of 1/100 cap, index = glyph before the gap (set after the redraw: first pass from an
# area metric, then judged pair by pair at a 100 px cap and in the blur test)
KERN = {
    'KERAMIDAS': {0: -21.0, 1: -5.0, 2: -14.0, 3: -2.5, 4: -0.5, 5: -0.5, 6: -2.5, 7: -4.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -21.0, 1: -5.0, 2: -8.5, 3: -2.5, 4: -0.5, 5: -2.0, 6: -1.5, 7: -3.0},
}
REDRAWN = ('K', 'Κ', 'R', 'Ρ', 'Σ')
LOCK_GAP = {'latin': 0.50, 'greek': 0.46}   # mark-to-surname gap in units of H (the Greek's right side is open)
R_BOWL = 61.0      # the R / Ρ bowl's right extreme from the stem's left edge (cap / 100); the font's P: 67.1
SIGMA = dict(top=66.0, bot=69.0, flat=3.0, deg=ANGLE)   # Σ bar lengths and vertex flat (cap / 100), angle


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


def word_k(cap, s_v, s_d, deg=ANGLE):
    """The wordmark K, drawn on the monogram's K: arm and leg leave the stem's centre line at mid-height at the
    mark's angle, cut level with the cap line and the baseline.
    y from -cap (top) to 0 (baseline), stem's left edge at x = 0."""
    return k_shape(0, -cap, 0, s_v, -cap / 2, 10 * cap, wd=s_d, deg=deg)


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
    """R = the mid-line P + the K's leg: it leaves the stem/bowl joint at the K's vertex height at the mark's
    angle."""
    d, x0, sv = p_mid(cap, var)
    cx = x0 + sv / 2
    leg = gk.intersect(S(line((cx, -cap / 2), ray(cx, -cap / 2, ANGLE, False)), 0.94 * sv),
                       gk.rect(x0, -cap, 2 * cap, cap))
    return gk.union(d, leg)


def glyph_sigma(cap, var=WM_VAR, top=None, bot=None, flat=None, deg=None):
    """Σ rebuilt on the K: two diagonals at the K's angle leave the bars' inner corners and meet at mid-height
    (the K's arm and leg, mirrored); bar ends cut plumb, vertex cut plumb."""
    top = (SIGMA['top'] if top is None else top) * cap / 100
    bot = (SIGMA['bot'] if bot is None else bot) * cap / 100
    flat = (SIGMA['flat'] if flat is None else flat) * cap / 100
    t = math.radians(SIGMA['deg'] if deg is None else deg)
    sv, sh = stem_width(WM_FONT, var, cap), bar_width(var, cap)
    sd = 0.94 * sv
    hd = sd / 2 / math.sin(t)     # half the diagonal's horizontal width
    xa = hd                       # centre line x where it leaves the bars' inner corners
    xv = xa + (cap / 2 - sh) / math.tan(t)   # centre line vertex at mid-height
    L = 2 * cap
    cl = line((xv - L * math.cos(t), -cap / 2 - L * math.sin(t)), (xv, -cap / 2),
              (xv - L * math.cos(t), -cap / 2 + L * math.sin(t)))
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
    (y = 50): in the Latin the K's vertex and the G's tooth sit on it, and in the word the E's bar, the R / Ρ
    bowl joint, the K's vertex and the Σ's vertex. The theme centres the logo box, so the surname sits on the
    icons' line."""
    m, info = mark(script, **LOCK)
    cap = H / 2
    sur = 'KERAMIDAS' if script == 'latin' else 'ΚΕΡΑΜΙΔΑΣ'
    d, wd = word(sur, cap, kern=KERN.get(sur))
    gap = LOCK_GAP[script] * H if gap is None else gap
    d = gk.translate(d, info['W'] + gap, H / 2 + cap / 2)
    return [(m, ESP), (d, ESP)]


def stacked(script, cap=34.0, mono_h=110.0, g1=40.0, g2=22.0, fcap=12.0):
    m, info = mark(script, **STACK)
    sur, first = ('KERAMIDAS', 'GIORGOS') if script == 'latin' else ('ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')
    d, wd = word(sur, cap, kern=KERN.get(sur))
    fd, fw = word(first, fcap, FN_FONT, FN_VAR, FN_TRACK, redraw=False)
    s = mono_h / H
    m = gk.translate(gk.scale(m, s), wd / 2 - info['W'] * s / 2, 0)
    d = gk.translate(d, 0, mono_h + g1 + cap)
    fd = gk.translate(fd, wd / 2 - fw / 2, mono_h + g1 + cap + g2 + fcap)
    return [(m, ESP), (d, ESP), (fd, BERRY)]


def mark_svg(d, W, pad_ratio):
    """Square file centred on the construction box (0, 0, W, H)."""
    side = H * (1 + 2 * pad_ratio)
    return gk.svg([(d, ESP)], (W / 2 - side / 2, H / 2 - side / 2, side, side))


def grid_svg(d, W, px):
    """Favicon file: viewBox 0..H tall (the mark fills the height), centred across on a whole pixel; an odd
    margin goes to the left, where the double stem carries the weight."""
    x0 = -math.floor((H - W) / 2 / px + 0.5) * px
    return gk.svg([(d, ESP)], (x0, 0, H, H))


CONCEPT = {
    "key": "a2-gonia",
    "name": "Αγκαλιά · Γωνία",
    "idea_el": "Το Γ είναι μια καθαρή ορθή γωνία, σαν τη γραμμή του ώμου σε ένα καλοραμμένο σακάκι: το χέρι του απλώνεται πάνω από όλο το Κ και το κρατά, και η άκρη του κόβεται λοξά, στην κλίση του Κ, σαν ραφή. Το λατινικό G είναι η ίδια γωνία που κλείνει από κάτω και μένει ανοιχτή πάνω δεξιά, και το δόντι του μπαίνει ανάμεσα στα δύο σκέλη του Κ, έτσι ώστε τα δύο γράμματα να αγκαλιάζονται.",
    "fonts": [
        {
            "family": "Inter Tight",
            "settings": "wght 380, tracking 0.30 em; K, R, Ρ and Σ redrawn on the mark's 53-degree K and mid-line; optical kerning per pair (surname)",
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
    "construction": "Rebuilt after the final review's unlabelled cold read, which read the earlier short-armed Γ as «IK», «rK» or «FK» and the Latin as «K in a box». Drawn on H = 100. Γ (both scripts): a square corner, stem w = 9 and arm 0.85 w (horizontals a touch lighter, as in type). The arm runs over the whole K, like a shoulder line over the body, so the Γ reads by its long arm at every size. Shoulder seam: the arm's end is cut parallel to the K's arm, the underside ending exactly over the K's arm tip (x = 60.7 underneath, 66.4 on top in the Greek). K: its stem stands 10 (1.1 w) right of the Γ's stem and one gap g = 7.5 under the arm; arm and leg (0.92 w) leave the stem's centre line at the K's mid-height at 53 degrees, a tall, tailored K, tips cut level. Greek ΓΚ: the K stands on the baseline (vertex y = 57.6); mark 66.4 wide. Latin GK: the same corner continues into a bottom bar (0.85 w) and a jaw (w) one gap g right of the K's foot, so the G holds the K at g on every side; the upper right stays open, which is the G's mouth (10.7 wide at the top line, 16.5 under the bar). At the K's vertex height (y = 50) the jaw turns inward into a tooth that reaches into the K's open angle and stops one even gap g (perpendicular) from its arm and leg (tooth tip x = 41.0): the G holds the K and the K's arms hold the G's tooth. Mark 71.5 wide. The corner, the arm, the seam, the K and every gap are the same in both scripts; the Latin only adds the lower half of the G. Optical cuts: master w 9 / g 7.5 / stem gap 10; header lock-up w 7 / g 6 / 8; stacked w 7.5 / g 6.5 / 8.5. Favicons drawn on the pixel grid: monogram-*-small.svg on the 16 px grid, for 16-24 px (2 px strokes, 1 px gap under the arm, 2 px between the stems, the K at 45 degrees for clean pixel steps, square arm end, 1 px gaps around the tooth; Latin 14 px wide, Greek 13 px); monogram-*-32.svg on the 32 px grid, for 32-48 px (3 px stems, 2 px horizontals and gaps, 3 px between the stems, the master's 53-degree K and the seam cut; Latin 23 px wide, Greek 22 px); above 48 px use the master. FILE USE: the lock-up mark (inside primary-*.svg) and the stacked mark are lighter optical cuts and must never be scaled up for signage or large print; signs and anything larger than the header use monogram-*.svg (the master) and a sign lock-up rebuilt from it. Header: monogram + surname centred on the mark's mid-line (surname cap H / 2, cap line y = 25, baseline y = 75): in the Latin the K's vertex and the G's tooth sit on it, and in the word the E's middle bar, the R / Ρ bowl joint and the K's and Σ's vertices. Gap 0.50 H (Latin) and 0.46 H (Greek, whose right side is open); aspect 6.1:1 and 6.0:1 (surname cap 19 px in the 38 px desktop header, 13 px in the 26 px mobile header). Wordmark: Inter Tight 380, tracking 0.30 em, with four letters redrawn on the mark's rules. K: the mark's K (font stem, diagonals 0.94 of it, vertex at mid-height, 53 degrees). R: a P whose bowl's lower bar is centred on the mid-line (cubic rounds fitted to the font's own P, 0.624 outer and 0.65 inner), plus the K's 53-degree leg from the stem/bowl joint, so R and K share one leg. Ρ: the same mid-line bowl. Σ: two diagonals at the K's 53 degrees leave the bars' inner corners and meet at mid-height (the K's arm and leg, mirrored); bar ends and vertex cut plumb. A and Δ keep the font's flat apex and S its level-cut terminals. Optical kerning in 1/100 cap (redrawn letters keep the font glyph's left edge; K-E and R-A re-matched to the previous judged spacing with an area metric after the K and R legs became steeper): K-E -21, E-R -5, R-A -14, A-M -2.5, M-I -0.5, I-D -0.5, D-A -2.5, A-S -4; Κ-Ε -21, Ε-Ρ -5, Ρ-Α -8.5, Α-Μ -2.5, Μ-Ι -0.5, Ι-Δ -2, Δ-Α -1.5, Α-Σ -3. Stacked: monogram, surname (cap 34), first name in berry (Inter Tight 500, cap 12, tracking 0.46 em).",
    "weaknesses": [
        "The rebuilt marks have not yet had their own unlabelled cold read. The changes target exactly what the last one found (a Γ arm that now spans the whole K instead of reading as a serif or the bar of an r or F; a G whose upper right is open and whose tooth reaches into the K, instead of a closed box), and in the proofs ΓΚ and GK read right at 240, 32 and 16 px, but that is the designer's eye. Run the same unlabelled read on the new files before the client sees them.",
        "Nested monograms keep some ambiguity of order: because the K is the clearest shape, a few readers may still say «KG». The open mouth and the long tooth make the G read first, but they cannot rule it out.",
        "A square G belongs to a technical letter family (Eurostile, Microgramma). The regular weight, the tall 53-degree K and the seam cut keep it calm; drawn in thin metal on a dark sign, or with the gaps opened up, it can still tip toward an engineering look.",
        "Greek double vertical: the Γ's stem and the K's stem stand 1.1 w apart (2 px in the 16 px favicon). The long arm makes the Γ unmistakable, but at 16 px on a busy background the two stems can still merge into one thick stem.",
        "The Latin K stands between the bars (70 tall), the Greek K on the baseline (85 tall), so the Greek K is larger and its vertex lower (y 57.6 against 50); in the header only the Latin vertex sits exactly on the surname's middle line.",
        "The tooth stops one even gap from the K's arm and leg. It is the same gap as everywhere else in the mark, but it is the most enclosed one: in foil, embroidery or very small print it is the first to fill in.",
        "The favicons are optical cuts: the 16 px file uses a 45-degree K and a square arm end (the seam is one pixel and only adds noise there), with strokes at 12.5 % of the height, so it suits 16-24 px only; 32-48 px must use the -32 file. The proof sheet also renders the 16 px file at 32 px, where it looks bolder than the brand.",
        "The wordmark is still Inter Tight at its core: E, A, M, I, D, S and Δ are the font's own, and M keeps the font's deep V. The 53-degree K is narrower than Inter's K, and the R's leg now ends inside the width of its bowl.",
        "In GK KERAMIDAS / ΓΚ ΚΕΡΑΜΙΔΑΣ the K appears twice near the join.",
        "Berry appears only in the stacked version's first name; the header logo and the monograms are espresso only."
    ]
}


def main():
    for s in ('latin', 'greek'):
        m, i = mark(s, **MASTER)
        gk.write(f'{OUT}/monogram-{s}.svg', mark_svg(m, i['W'], 0.06))
        ms, i = mark(s, **SMALL)
        gk.write(f'{OUT}/monogram-{s}-small.svg', grid_svg(ms, i['W'], PX))
        m32, i = mark(s, **SMALL32)
        gk.write(f'{OUT}/monogram-{s}-32.svg', grid_svg(m32, i['W'], P32))
        gk.write(f'{OUT}/primary-{s}.svg', gk.svg(lockup(s)))
        gk.write(f'{OUT}/stacked-{s}.svg', gk.svg(stacked(s)))
    if CONCEPT:
        with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
            json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
            fh.write('\n')


if __name__ == '__main__':
    main()
