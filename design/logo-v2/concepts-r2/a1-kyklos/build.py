#!/usr/bin/env python3
"""a1-kyklos «Αγκαλιά · Κύκλος»: the round G (and the round-shouldered Γ) hold a full K.

One stroke, one even gap, one circle, in both scripts:
- Latin GK: a monoline ring G. Inside it a whole K, flat-topped, whose stem corners touch a circle
  exactly one gap inside the ring and whose leg ends on that same circle. The K's arm leaves through
  the G's mouth and stops on the ring's outer circle. The G's bar enters at the K's waist and rests in
  the K's open arms, one gap from both. The G's terminal is cut square (vertical), clear of the arm.
- Greek ΓΚ: the same circle, the same K. The Γ's round shoulder is a quarter of the ring's own outer
  circle (radius 50, same centre); below it the stem drops straight to the baseline and after it the
  arm runs straight right over the whole K, so the letter reads as a Γ, not an r or a hook. The K
  stands under the arm: its top-left corner on the same gap circle as the Latin K's, its arm stopping
  one gap under the Γ's arm, its leg on the baseline. The Γ's arm is cut square, flush with the K's arm.
- Favicons (-small) are drawn on the 16 px grid (viewBox 100: one pixel = 6.25 units).
- Wordmark: Didact Gothic (OFL), spaced capitals; K/Κ redrawn as the mark's K (40-degree arm and leg
  from the stem's centre) and the serifed I/Ι redrawn as a plain stem; optical kerning by pair.

All geometry lives here; `python3 build.py` regenerates every file.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'
f = gk._fmt


# ------------------------------------------------------------------ geometry helpers

def pt(cx, cy, r, a):
    a = math.radians(a)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def arc(cx, cy, r, a0, a1):
    """Centre-line arc in math angles (ccw, y up), split into <= 45 degree pieces."""
    x, y = pt(cx, cy, r, a0)
    d = f'M{f(x)} {f(y)}'
    n = max(1, math.ceil(abs(a1 - a0) / 45))
    for i in range(1, n + 1):
        x, y = pt(cx, cy, r, a0 + (a1 - a0) * i / n)
        d += f'A{f(r)} {f(r)} 0 0 {0 if a1 > a0 else 1} {f(x)} {f(y)}'
    return d


def line(*p):
    return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in p)


def S(d, w, join='miter'):
    return gk.stroke(d, w, 'butt', join)


def ray(x, y, deg, sign=-1, L=400):
    """Point L away from (x, y) at deg above (sign=-1) or below (sign=+1) the horizontal."""
    a = math.radians(deg)
    return x + L * math.cos(a), y + sign * L * math.sin(a)


def disk(r, cx=50.0, cy=50.0):
    return gk.ellipse(cx, cy, r)


def solve(fn, lo, hi, n=80):
    """Root of a monotonic fn on [lo, hi] by bisection."""
    flo = fn(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        if (fn(mid) > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def above_arm(p, V, deg):
    """Signed distance of point p above the arm's centre line (through V, deg up-right)."""
    t = math.radians(deg)
    return -((p[0] - V[0]) * math.sin(t) + (p[1] - V[1]) * math.cos(t))


def below_arm(p, V, deg):
    return -above_arm(p, V, deg)


def above_leg(p, V, deg):
    """Signed distance of point p above the leg's centre line (through V, deg down-right)."""
    t = math.radians(deg)
    return (p[0] - V[0]) * math.sin(t) - (p[1] - V[1]) * math.cos(t)


# ------------------------------------------------------------------ monograms

def mono_latin(w=7.0, g=7.0, sx=37.0, arm=40.0, leg=40.0, term_gap=10.0, bar_len=None, R=50.0):
    """Ring G (outer diameter 2R, centre 50,50) holding a full K. Returns (d, info)."""
    cx = cy = 50.0
    rc, r_in = R - w / 2, R - w
    rg = r_in - g                                   # the gap circle
    hh = math.sqrt(rg * rg - (cx - (sx - w / 2)) ** 2)
    top, bot = cy - hh, cy + hh                     # stem's outer corners sit on the gap circle
    V = (sx, cy)                                    # the K's waist is the ring's centre line
    arm_c = line(V, ray(sx, cy, arm))
    leg_c = line(V, ray(sx, cy, leg, +1))
    # the G's terminal: cut square (vertical) where its inner corner clears the arm by term_gap
    term_x = solve(lambda x: above_arm((x, cy - math.sqrt(max(0.0, r_in ** 2 - (x - cx) ** 2))), V, arm)
                   - (w / 2 + term_gap), cx, cx + r_in - 0.01)
    ring = S(arc(cx, cy, rc, 0, 360), w)
    ring = gk.subtract(ring, gk.rect(term_x, cy - R - 5, R + 10, R + 5))   # the mouth, down to the bar
    ring = gk.subtract(ring, S(arm_c, w + 2 * g))                          # one gap round the arm
    stem = gk.rect(sx - w / 2, top, w, bot - top)
    armd = gk.intersect(S(arm_c, w), disk(R))                # stops on the ring's outer circle
    legd = gk.intersect(S(leg_c, w), disk(rg))               # ends on the gap circle
    # the G's bar: centred on the waist line, its square tip one gap from the arm and the leg
    tip = solve(lambda x: min(below_arm((x, cy - w / 2), V, arm), above_leg((x, cy + w / 2), V, leg))
                - (w / 2 + g), sx, cx + R)
    if bar_len is not None:
        tip = max(tip, cx + R - bar_len)
    bar = gk.intersect(gk.rect(tip, cy - w / 2, R + 10, w), disk(R))
    d = gk.union(ring, stem, armd, legd, bar)
    return d, {'top': top, 'bot': bot, 'term_x': term_x, 'tip': tip, 'k_height': bot - top}


def centroid_x(d, n=120):
    """x of the ink's centre of mass (vertical strips)."""
    b = gk.bbox(d)
    step = (b[2] - b[0]) / n
    m = s = 0.0
    for i in range(n):
        x0 = b[0] + i * step
        a = gk.area(gk.intersect(d, gk.rect(x0, b[1] - 1, step, b[3] - b[1] + 2)))
        m += a
        s += a * (x0 + step / 2)
    return s / m


def mono_greek(w=7.0, g=7.0, Rs=50.0, theta=45.0, arm=40.0, leg=40.0, kx=None, optical=0.3, snap=None,
               side=100.0):
    """Γ holding the same K under its arm, on the ring's own circle. Returns (d, info).

    The mark is 100 tall, as the ring. The Γ's outer shoulder is an arc of radius Rs = 50 whose centre
    is the ring's centre (50, 50): laid over the GK, the Γ's shoulder is exactly the G's upper-left
    quarter. Below it the stem drops straight to the baseline, after it the arm runs straight to the
    right, long enough to cover the whole K, so the letter reads as a Γ (Г), never as an r or a hook.
    The K is the Latin K's twin: a flat-topped stem whose top-left corner sits on the gap arc (one gap
    inside the Γ's inner shoulder, the same circle as the Latin's gap circle) at `theta` (45 = on the
    diagonal: the K is as far from the Γ's stem as from its arm), standing on the baseline; the waist
    is the stem's middle; arm and leg leave it at 40 degrees. The arm runs up under the Γ's arm and
    stops one gap short of it, cut parallel to it (as the Latin leg stops one gap inside the ring); the
    leg stops on the baseline (as the Latin arm stops on the ring's outline). The Γ's arm is cut square
    (vertical, like the G's terminal) flush with the K's arm end, so it covers the K exactly.
    kx (optional) sets the K stem's left edge instead of theta (the favicon snaps it to the pixel grid).
    The ink is centred 30 % of the way from its bounding box's centre to its centre of mass (the two
    stems put the weight on the left); snap rounds that shift to whole pixels (favicon)."""
    xl, yt, yb = 0.0, 0.0, 100.0
    cxs, cys = xl + Rs, yt + Rs                # shoulder centre (= the ring's centre when Rs = 50)
    rgap = Rs - w - g                          # the gap arc (one gap inside the inner shoulder)
    if kx is None:
        t = math.radians(theta)
        kx0 = cxs - rgap * math.cos(t)         # K stem's left edge
        ktop = cys - rgap * math.sin(t)
    else:
        kx0 = kx
        ktop = cys - math.sqrt(max(0.0, rgap ** 2 - (cxs - kx0) ** 2))
    sx = kx0 + w / 2
    vy = (ktop + yb) / 2                       # the waist: the K stem's middle
    V = (sx, vy)
    cut = yt + w + g                           # one gap under the Γ's arm
    band = gk.rect(-50, cut, 400, yb - cut)
    armd = gk.intersect(S(line(V, ray(sx, vy, arm)), w), band)
    legd = gk.intersect(S(line(V, ray(sx, vy, leg, +1)), w), band)
    stem = gk.rect(kx0, ktop, w, yb - ktop)
    arm_x = gk.bbox(armd)[2]                   # the Γ's arm ends flush with the K's arm
    r = Rs - w / 2
    gc = (line((xl + w / 2, yb + 5), (xl + w / 2, cys)) +
          f'A{f(r)} {f(r)} 0 0 1 {f(cxs)} {f(yt + w / 2)}' + f'L300 {f(yt + w / 2)}')
    gam = gk.intersect(S(gc, w), gk.rect(xl - 1, yt, arm_x - xl + 1, yb - yt))
    d = gk.union(gam, stem, armd, legd)
    b = gk.bbox(d)
    mid = (b[0] + b[2]) / 2
    dx = 50 - (mid + optical * (centroid_x(d) - mid))
    if snap:
        dx = round(dx / snap) * snap
        lo, hi = (50 - side / 2) - b[0], (50 + side / 2) - b[2]
        while dx > hi:
            dx -= snap
        while dx < lo:
            dx += snap
    info = {'k_height': yb - ktop, 'width': b[2] - b[0], 'arm_x': arm_x + dx, 'stem_gap': kx0 - xl - w,
            'gap_over_k': ktop - (yt + w), 'straight': (yb - cys) / (yb - yt), 'dx': dx,
            'leg_end': gk.bbox(legd)[2] + dx, 'arm_cut': cut}
    return gk.translate(d, dx, 0), info


# ------------------------------------------------------------------ wordmark

WM_FONT, WM_VAR = 'DidactGothic', None
WM_TRACK = 0.29
FN_TRACK = 0.52
# optical kerning, units of 1/100 cap height, index = glyph before the gap
KERN = {  # depth-clipped profile-area metric, then judged pair by pair at cap 100 (KE, ER, AS re-tightened)
    'KERAMIDAS': {0: -2.5, 1: -4.5, 2: -2.5, 3: -2.5, 4: 2.0, 5: 2.0, 6: 0.0, 7: -5.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -2.5, 1: -4.5, 2: -9.0, 3: -2.5, 4: 2.0, 5: 1.0, 6: -4.5, 7: -4.5},
    'GIORGOS': {0: 0.0, 1: 1.0, 2: 0.0, 3: -1.0, 4: -1.0, 5: -1.0},
    'ΓΙΩΡΓΟΣ': {0: -4.0, 1: 0.0, 2: 0.0, 3: -4.0, 4: -8.0, 5: -2.0},
}
K_ARM = K_LEG = 40.0


def stem_width(cap, font=WM_FONT, var=WM_VAR):
    """Width of the font's vertical stem (left stem of H) at this cap height."""
    m = gk.font_metrics(font, 100, var)
    size = cap * 100 / m['cap_height']
    t = gk.text('H', font, size, variations=var)
    sl = gk.intersect(t['d'], gk.rect(-50, -cap * 0.25 - 0.05, 400, 0.1))
    b = gk.bbox(sl)
    bb = gk.bbox(gk.intersect(sl, gk.rect(b[0], -cap, (b[2] - b[0]) / 3, 2 * cap)))
    return bb[2] - bb[0]


def draw_k(cap, s):
    """The mark's K at text size: stem s, diagonals 0.94 s springing from the stem's centre at half
    height, at the mark's 40-degree angles; arm cut on the cap line, leg on the baseline."""
    sd = s * 0.94
    vx, vy = s / 2, -cap / 2
    band = gk.rect(-1, -cap, 400, cap)
    a = gk.intersect(S(line((vx, vy), ray(vx, vy, K_ARM)), sd), band)
    lg = gk.intersect(S(line((vx, vy), ray(vx, vy, K_LEG, +1)), sd), band)
    return gk.union(gk.rect(0, -cap, s, cap), a, lg)


def draw_i(cap, s):
    return gk.rect(0, -cap, s, cap)


def word(s, cap, tracking=WM_TRACK, kern=None, font=WM_FONT, var=WM_VAR, redraw=True):
    """Spaced capitals, left edge at x=0, baseline y=0. Returns (d, width)."""
    m = gk.font_metrics(font, 100, var)
    size = cap * 100 / m['cap_height']
    kern = KERN.get(s, {}) if kern is None else kern
    adj = {i: v * cap / 100 for i, v in kern.items()}
    t = gk.text(s, font, size, tracking=tracking, variations=var, adjust=adj)
    sw = stem_width(cap, font, var)
    rd = {'K': draw_k, 'Κ': draw_k, 'I': draw_i, 'Ι': draw_i} if redraw else {}
    out, shift = [], 0.0
    for gl in t['glyphs']:
        d = gl['d']
        if not d:
            continue
        if gl['char'] in rd:
            b = gk.bbox(d)
            nd = rd[gl['char']](cap, sw)
            nb = gk.bbox(nd)
            out.append(gk.translate(nd, b[0] + shift - nb[0], 0))
            shift += (nb[2] - nb[0]) - (b[2] - b[0])
        else:
            out.append(gk.translate(d, shift, 0))
    d = gk.union(*out)
    b = gk.bbox(d)
    return gk.translate(d, -b[0], 0), b[2] - b[0]


# ------------------------------------------------------------------ files

SIDE = 108.0          # square viewBox side for the monograms (mark 100 + 4 % pad each side)
SMALL_SIDE = 100.0    # favicon: no pad, so at 16 px one pixel is exactly 6.25 units (32 px: 3.125)
PX = SMALL_SIDE / 16  # one favicon pixel at 16 px
# standalone mark: stroke 8, gap 7; the G's terminal clears the K's arm by one gap (the same gap everywhere)
LATIN = dict(w=8.0, g=7.0, term_gap=7.0)
GREEK = dict(w=8.0, g=7.0)
# favicon (-small), on the 16 px grid: stroke 2 px, gap 1 px, the K's stem on whole pixels (x = 5..7 px),
# the same 40-degree K; the Latin bar is 4 px long so the K's notch keeps a pixel of air
LATIN_SMALL = dict(w=2 * PX, g=PX, sx=6 * PX, arm=40.0, leg=40.0, term_gap=PX, bar_len=4 * PX)
GREEK_SMALL = dict(w=2 * PX, g=PX, kx=5 * PX, arm=40.0, leg=40.0, snap=PX, side=SMALL_SIDE)
LOCK_W, LOCK_G = 5.6, 6.4      # the mark with the wordmark (lock-up and stacked): Didact stem 4.8 at cap 44;
                               # stacked sets it at 140 (stroke 7.8 against a Didact stem of 4.4 at cap 40)
CAP = 44.0                      # surname cap height against a mark 100 tall
GAPX = 40.0                     # space between the mark's ink and the surname


def mark_svg(d, side=SIDE):
    return gk.svg([(d, ESP)], (50 - side / 2, 50 - side / 2, side, side))


def lockup(mark, sur, cap=CAP, gapx=GAPX):
    """Horizontal lock-up in a box 100 tall: the mark fills it (the ring and the Γ are both 100 tall),
    the surname's cap centred on y = 50. Both scripts share the box height, so the surname renders at
    the same size in either header."""
    d, wd = word(sur, cap)
    b = gk.bbox(mark)
    m = gk.translate(mark, -b[0], 0)
    d = gk.translate(d, (b[2] - b[0]) + gapx, 50 + cap / 2)
    width = (b[2] - b[0]) + gapx + wd
    return gk.svg([(m, ESP), (d, ESP)], (0, 0, width, 100))


def stacked(mark, sur, first, cap=40.0, mono_h=140.0, fcap=12.5, g1=40.0, g2=20.0):
    """Monogram (the lock-up's mark, set at mono_h), first name small in berry, surname.
    The mark is centred on its optical centre (x = 50 in mark units: the ring's centre, or the Greek
    mark's blend of box and centre of mass), not on its bounding box. g1 is measured from the mark's
    ink, so the Latin and Greek files keep the same rhythm."""
    d, wd = word(sur, cap)
    fd, fw = word(first, fcap, tracking=FN_TRACK)
    b = gk.bbox(mark)
    s = mono_h / 100.0
    m = gk.scale(gk.translate(mark, -50.0, -b[3]), s)                  # ink bottom at y = 0
    m = gk.translate(m, wd / 2, 0)
    fd = gk.translate(fd, wd / 2 - fw / 2, g1 + fcap)
    d = gk.translate(d, 0, g1 + fcap + g2 + cap)
    return [(m, ESP), (fd, BERRY), (d, ESP)]


CONCEPT = {
    "key": "a1-kyklos",
    "name": "Αγκαλιά · Κύκλος",
    "idea_el": ("Ο κύκλος του G κρατά μέσα του ένα ολόκληρο Κ, και η μπάρα του G μπαίνει ανάμεσα στα ανοιχτά χέρια "
                "του Κ: μια αγκαλιά και από τις δύο μεριές. Στο ελληνικό ΓΚ το Γ παίρνει τον στρογγυλό ώμο του ίδιου "
                "κύκλου και το Κ τις ίδιες γωνίες, ώστε GK και ΓΚ να μοιάζουν σαν αδέλφια."),
    "fonts": [
        {"family": "Didact Gothic",
         "settings": "Regular (single weight), cap 0.44 of the mark, tracking 0.29 em; K/Κ redrawn as the mark's K, "
                     "serifed I/Ι redrawn as a plain stem; optical kerning per pair (surname)",
         "license": "OFL"},
        {"family": "Didact Gothic",
         "settings": "Regular, tracking 0.52 em, cap 0.31 of the surname cap, berry (first name, stacked version only)",
         "license": "OFL"},
    ],
    "colors": {"main": ESP, "accent": BERRY},
    "construction": (
        "One stroke, one gap, one circle and one K in both scripts (standalone mark: stroke 8 % and gap 7 % of "
        "the mark height; both marks are 100 tall). "
        "Latin GK: a monoline ring G (outer diameter = mark height) holding a whole K. The K's stem is cut flat "
        "top and bottom where its outer corners touch the gap circle (radius 35, one gap inside the ring), so "
        "the K is 61 % of the mark height and fills the bowl; its waist is the stem's middle, on the ring's "
        "centre line; arm and leg leave the stem's centre at 40 degrees. The leg runs toward the ring and stops "
        "one gap short of it, on the gap circle; the arm runs free through the G's mouth and stops on the ring's "
        "outer circle (both cut concentric, close to square). The G's bar enters on the waist line from 3 "
        "o'clock, 41 long, and stops square where both tip corners are exactly one gap from the arm and the leg: "
        "it enters between the K's open arms without touching them. The ring is cut one gap round the K's arm, "
        "and its upper terminal is cut vertical where its inner corner clears the arm by one gap (1.4 gaps "
        "before), which narrows the mouth so the G reads as a G, not a C. "
        "Greek ΓΚ: the Γ's outer shoulder is a quarter of the ring's own outer circle (radius 50, drawn on the "
        "same centre: laid over the GK it is the G's upper-left quarter). Below it the stem drops straight to "
        "the baseline (the lower half of the stem is straight); after it the arm runs straight to the right, "
        "over the whole K, so the letter is a Γ (Г) with a long arm, never an r or a hook. The K is the Latin "
        "K's twin: a flat-topped stem whose top-left corner sits on the same gap circle (radius 35, one gap "
        "inside the Γ's inner shoulder) on the diagonal, so it is 2.5 gaps from the Γ's stem and the same "
        "distance from its arm; it stands on the baseline and is 75 % of the mark height; the waist is the "
        "stem's middle; arm and leg leave it at 40 degrees. The same two terminal rules as in the Latin: the "
        "arm runs toward the Γ and stops one gap under the Γ's arm, cut parallel to it (as the Latin leg stops "
        "one gap inside the ring); the leg runs free and stops on the mark's outline, the baseline (as the Latin "
        "arm stops on the ring's outer circle). The Γ's arm is cut vertical, like the G's terminal, flush with "
        "the K's arm end, so it covers the K exactly; the mark is 92 wide and carries 85 % of the Latin's ink. "
        "The Greek is centred 30 % of the way from its box's centre to its centre of mass (the two stems weigh "
        "on the left), 6 units to the right, in the square monogram and in the stacked version. "
        "Favicon versions (-small): drawn on the 16 px grid, with a viewBox of 100 and no pad, so one pixel at "
        "16 px is exactly 6.25 units (32 px: 3.125). Stroke 12.5 (2 px), gap 6.25 (1 px), the K's stem on x = "
        "31.25-43.75 (pixels 5-7) in both scripts, the K at 40 degrees as in the large marks. Latin: the G's bar "
        "on pixel rows 7-9 and only 25 long (4 px), so the K's notch keeps a pixel of air at 16 px. Greek: the "
        "Γ's stem and arm on pixels 0-2, the K 3 px from the Γ's stem and 2 px under its arm, the optical shift "
        "rounded to whole pixels. "
        "With the wordmark (lock-up and stacked): mark stroke 5.6 / gap 6.4, so the mark has three optical "
        "weights in all (standalone 8/7, with wordmark 5.6/6.4, favicon 12.5/6.25). Lock-up: Didact stem 4.8 at "
        "cap 44. Stacked: the same mark set at 140 (stroke 7.8 against a Didact stem of 4.4 at cap 40), centred "
        "on its optical centre; do not print the stacked version narrower than 40 mm, where the berry first name "
        "has a cap of 1.2 mm (it is 31 % of the surname's cap); below that use the lock-up or the mark alone. "
        "Wordmark: Didact Gothic, cap 0.44 of the mark, tracking 0.29 em; K/Κ redrawn as the mark's K (40-degree "
        "arm and leg from the stem's centre, diagonals 0.94 of the stem; cut on the cap line and baseline, as "
        "type, the same cuts as the Greek mark's K), the serifed I/Ι redrawn as a plain stem; Didact's own A, Δ "
        "and M already have square-cut apexes. Optical kerning by pair, first from a depth-clipped profile-area "
        "metric, then by eye at cap 100 (KE -2.5, ER -4.5, RA -2.5, AM -2.5, MI +2, ID +2, AS -5; ΚΕ -2.5, "
        "ΕΡ -4.5, ΡΑ -9, ΑΜ -2.5, ΜΙ +2, ΙΔ +1, ΔΑ -4.5, ΑΣ -4.5; units of 1/100 cap). Header: horizontal lock-up, "
        "mark + surname, 0.40 of the mark height apart, both scripts in a box of the same height so the surname "
        "renders at the same size. The first name appears only in the stacked version, small, in berry, above "
        "the surname."),
    "weaknesses": [
        "A letter inside a ring is a familiar logo type: an unlabelled cold read of the previous version named "
        "the @ sign and the © symbol, and 'C with a K' as a second reading. This version answers with a heavier "
        "stroke (8 instead of 7) and a mouth only one gap wider than the K's arm, so the ring reads more as the "
        "letter G, but the silhouette is still a ring with a letter in it; the originality is in the "
        "construction, not the outline. The revised marks have not had a new cold read yet.",
        "The same cold read saw the previous Greek as 'rK', 'fK', 'IK' or a cane. The Γ now has a long, "
        "straight arm over the whole K and the K stands clear of the Γ's stem (3 px at 16 px), but its "
        "shoulder is a quarter of the ring (radius half the mark height) on a light stroke, so at large sizes "
        "it can still suggest a bent pipe to someone looking for an object.",
        "The Greek is open where the ring is closed: its bottom-left is the Γ's square foot and it is narrower "
        "(92 against 100), so next to the ring it carries 85 % of the ink and looks a little lighter.",
        "The terminal cuts follow one rule in both scripts (a K stroke that runs toward the first letter stops "
        "one gap short, cut parallel to it; a free one stops on the mark's outline) but not one angle: in GK "
        "the K's ends are cut close to square, in ΓΚ the arm is cut horizontal under the Γ's arm and the leg on "
        "the baseline, so the Greek K's arm ends in a sharp 40-degree point (as the wordmark's K does).",
        "The Greek K is taller than the Latin one (75 % against 61 % of the mark height), because the Γ only "
        "wraps two sides and the K stands on the baseline; the marks match in height and circle, not in K size.",
        "A round-shouldered Γ with a K under its arm is the natural Greek for any of the three Αγκαλιά options. "
        "This one differs by its light stroke, its shoulder taken from the ring, the long thin arm and the "
        "free-standing K with 2.5 gaps round it; it is clearly apart from the square a2 «Γωνία» corner.",
        "The favicons are drawn on the 16 px grid and fill the whole square (no pad), so they are sharp at 16 "
        "and 32 px; where a margin is needed (an app icon, a social avatar) use the large file, which has a "
        "4 % pad. Their K is smaller than the large mark's (50 % against 61 % in the Latin) and the Latin bar is "
        "shorter, so the favicon is not identical to the large mark.",
        "A ring with a mouth at upper right and a bar entering from 3 o'clock is the standard geometric G "
        "(Avant Garde, Century Gothic) and the construction of Google's G. The K inside keeps it apart, but the "
        "favicon has not been checked in a real browser tab next to Google's; the bar must never be lengthened "
        "towards the centre.",
        "Didact Gothic is a free face close to Century Gothic / Avant Garde; the wordmark's own character comes "
        "from the redrawn K/Κ and I/Ι and the kerning, not from the face. Commissioner and Manrope at 250-300 "
        "with the same redrawn K were tried and read thinner and more generic at header size (and Manrope is "
        "the site's body face). Didact has one weight only, so a heavier cut for tiny print would have to be "
        "made by outlining.",
        "The mark has three optical weights (standalone 8/7, with wordmark 5.6/6.4, favicon 12.5/6.25); final "
        "files must keep them apart (never scale the lock-up's mark up for a sign).",
        "In both lock-ups the monogram's K sits next to the surname's K (GK KERAMIDAS, ΓΚ ΚΕΡΑΜΙΔΑΣ); the "
        "0.40 gap separates them, but the repetition is there.",
        "Berry appears only in the stacked version's first name; the header is espresso only. The header "
        "leaves the first name out (it would be under 9 px on mobile), and the stacked version needs at least "
        "40 mm of width.",
    ],
}


def main():
    ml, il = mono_latin(**LATIN)
    mg, ig = mono_greek(**GREEK)
    mls, ils = mono_latin(**LATIN_SMALL)
    mgs, igs = mono_greek(**GREEK_SMALL)
    lml, _ = mono_latin(w=LOCK_W, g=LOCK_G, term_gap=LOCK_G)
    lmg, _ = mono_greek(w=LOCK_W, g=LOCK_G)
    gk.write(f'{OUT}/monogram-latin.svg', mark_svg(ml))
    gk.write(f'{OUT}/monogram-greek.svg', mark_svg(mg))
    gk.write(f'{OUT}/monogram-latin-small.svg', mark_svg(mls, SMALL_SIDE))
    gk.write(f'{OUT}/monogram-greek-small.svg', mark_svg(mgs, SMALL_SIDE))
    gk.write(f'{OUT}/primary-latin.svg', lockup(lml, 'KERAMIDAS'))
    gk.write(f'{OUT}/primary-greek.svg', lockup(lmg, 'ΚΕΡΑΜΙΔΑΣ'))
    gk.write(f'{OUT}/stacked-latin.svg', gk.svg(stacked(lml, 'KERAMIDAS', 'GIORGOS')))
    gk.write(f'{OUT}/stacked-greek.svg', gk.svg(stacked(lmg, 'ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')))
    with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
        json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    for name, info in (('latin', il), ('greek', ig), ('latin-small', ils), ('greek-small', igs)):
        print(name, {k: round(v, 2) for k, v in info.items()})
    for name, d in (('latin', ml), ('greek', mg)):
        print(name, 'ink', round(gk.area(d), 1), 'bbox', [round(v, 1) for v in gk.bbox(d)])


if __name__ == '__main__':
    main()
