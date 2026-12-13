#!/usr/bin/env python3
"""a1-kyklos «Αγκαλιά · Κύκλος»: the round G (and the round-shouldered Γ) hold a full K.

One stroke, one even gap, one circle, in both scripts:
- Latin GK: a monoline ring G. Inside it a whole K, flat-topped, whose stem corners touch a circle
  exactly one gap inside the ring and whose leg ends on that same circle. The K's arm leaves through
  the G's mouth and stops on the ring's outer circle. The G's bar enters at the K's waist and rests in
  the K's open arms, one gap from both. The G's terminal is cut square (vertical), clear of the arm.
- Greek ΓΚ: the same rules on the ring's footprint. An implied circle C plays the ring: the Γ's big
  round shoulder touches it at 135 degrees (the stem below is straight); the K's top-left corner sits
  one gap inside the shoulder; the K's waist is on C's centre line and its arm and leg end on C, cut
  concentric, as the Latin arm ends on the ring. The Γ's arm is cut square where it clears the K's
  arm, exactly like the G's terminal.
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


def mono_greek(w=7.0, g=7.0, R=55.0, Rc=36.0, theta=45.0, arm=40.0, leg=40.0, term_gap=10.0, optical=0.3):
    """Γ holding the same K, on the ring's round footprint. Returns (d, info).

    C is the implied circle (radius R, centre on the mark's centre line y = 50), the Greek twin of the
    ring. The Γ's outer shoulder (radius Rc) touches C at 135 degrees, so it follows the ring's curve;
    below the shoulder the stem is straight. The K is the Latin K's twin: flat-topped stem whose
    top-left corner sits on the gap arc (one gap inside the Γ's inner shoulder) at `theta` (45 = on
    the diagonal, so the stem and the arm are the same distance from the K), waist on C's centre
    line, arm and leg at 40 degrees from the stem's centre ending on C, cut concentric to it (as the
    Latin arm ends on the ring's outer circle). The Γ's arm is cut square (vertical) where it clears
    the K's arm by term_gap, exactly as the G's terminal. Both stems stand on the baseline mirrored
    from the Γ's top, so the mark is as tall at the top as at the bottom of C's centre line.
    The ink is centred 30 % of the way from its bounding box's centre to its centre of mass (the two
    stems put the weight on the left; the centre of mass sits 12 % of the width left of the box's, so
    the box moves about 3.5 % of the width to the right)."""
    cx = cy = 50.0
    inset = (R - Rc) / math.sqrt(2) + Rc
    xl, yt = cx - inset, cy - inset            # the Γ's outer left edge and top line
    yb = 2 * cy - yt                           # baseline
    cxs, cys = xl + Rc, yt + Rc                # shoulder centre
    rgap = Rc - w - g                          # the gap arc (one gap inside the inner shoulder)
    t = math.radians(theta)
    kx0 = cxs - rgap * math.cos(t)             # K stem's left edge
    ktop = cys - rgap * math.sin(t)
    sx = kx0 + w / 2
    V = (sx, cy)
    C = disk(R, cx, cy)
    armd = gk.intersect(S(line(V, ray(sx, cy, arm)), w), C)
    legd = gk.intersect(S(line(V, ray(sx, cy, leg, +1)), w), C)
    stem = gk.rect(kx0, ktop, w, yb - ktop)
    r = Rc - w / 2
    gc = (line((xl + w / 2, yb + 5), (xl + w / 2, cys)) +
          f'A{f(r)} {f(r)} 0 0 1 {f(cxs)} {f(yt + w / 2)}' + f'L300 {f(yt + w / 2)}')
    arm_x = solve(lambda x: above_arm((x, yt + w), V, arm) - (w / 2 + term_gap), sx, 300)
    gam = gk.intersect(S(gc, w), gk.rect(xl - 1, yt, arm_x - xl + 1, yb - yt))
    d = gk.union(gam, stem, armd, legd)
    b = gk.bbox(d)
    mid = (b[0] + b[2]) / 2
    dx = 50 - (mid + optical * (centroid_x(d) - mid))
    info = {'k_height': yb - ktop, 'height': yb - yt, 'width': b[2] - b[0], 'arm_x': arm_x + dx,
            'stem_gap': kx0 - xl - w, 'straight': (yb - cys) / (yb - yt), 'dx': dx,
            'leg_low': gk.bbox(legd)[3], 'arm_high': gk.bbox(armd)[1], 'yt': yt}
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
LATIN = dict(w=7.0, g=7.0)
GREEK = dict(w=7.0, g=7.0, R=55.0, Rc=36.0)
LATIN_SMALL = dict(w=11.0, g=8.5, sx=40.0, arm=42.0, leg=42.0, term_gap=10.0, bar_len=26.0)
GREEK_SMALL = dict(w=11.0, g=8.5, R=55.0, Rc=36.0, arm=42.0, leg=42.0, term_gap=10.0)
LOCK_W, LOCK_G = 5.6, 6.4      # the mark with the wordmark (lock-up and stacked): Didact stem 4.8 at cap 44;
                               # stacked sets it at 140 (stroke 7.8 against a Didact stem of 4.4 at cap 40)
CAP = 44.0                      # surname cap height against a mark 100 tall
GAPX = 40.0                     # space between the mark's ink and the surname


def mark_svg(d, side=SIDE):
    return gk.svg([(d, ESP)], (50 - side / 2, 50 - side / 2, side, side))


def lockup(mark, sur, cap=CAP, gapx=GAPX):
    """Horizontal lock-up in a box 100 tall: the mark centred on y = 50 (the Γ mark is 86 tall, the
    ring 100, the same visual size), the surname's cap centred on the same line. Both scripts share the
    box height, so the surname renders at the same size in either header."""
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
    "idea_el": ("Ο κύκλος του G κρατά μέσα του ένα ολόκληρο Κ, και η μπάρα του G ακουμπά ανάμεσα στα χέρια του Κ: "
                "μια αγκαλιά και από τις δύο μεριές. Στο ελληνικό ΓΚ ο ίδιος κύκλος δίνει στο Γ τον στρογγυλό του ώμο "
                "και κόβει τις άκρες του Κ, ώστε GK και ΓΚ να είναι το ίδιο σήμα σε δύο αλφάβητα."),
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
        "One stroke, one gap and one circle in every part (standalone mark: stroke 7 % and gap 7 % of the mark "
        "height). "
        "Latin GK: a monoline ring G (outer diameter = mark height) holding a whole K. The K's stem is cut flat "
        "top and bottom where its outer corners touch the gap circle (one gap inside the ring), so the K is 64 % "
        "of the mark height and fills the bowl; its waist is the ring's horizontal centre line; arm and leg "
        "leave the stem's centre at 40 degrees. The leg ends on the gap circle and the arm, leaving through the "
        "G's mouth, on the ring's outer circle (both cut concentric, 8 and 13 degrees off square). The G's bar "
        "enters on the waist line from 3 o'clock and stops square where both tip corners are exactly one gap "
        "from the arm and the leg: it rests in the K's open arms, which makes the G a G (no C + K). The G's "
        "upper terminal is cut vertical where its inner corner clears the arm by 10 (1.4 gaps). "
        "Greek ΓΚ, on the ring's footprint: an implied circle C stands in for the ring. The Γ's outer shoulder "
        "has a radius of 36 % of the mark height and touches C at 135 degrees, so it follows the ring's curve; "
        "below it the lower 64 % of the stem is straight, so the letter stays a Γ. The K is the Latin K's twin: "
        "a flat-topped stem whose top-left corner sits on the gap arc one gap inside the Γ's inner shoulder, on "
        "the diagonal (so the K is 1.9 gaps from the Γ's stem and from its arm, not a parallel double line); "
        "the waist is on C's centre line; arm and leg leave the stem's centre at 40 degrees and end on C, cut "
        "concentric to it (17 degrees off square, against 8 and 13 in the Latin), as the Latin arm ends on the "
        "ring. The Γ's arm is cut vertical where it clears the K's arm by 10, exactly the G's terminal rule (it "
        "cannot end on C: the K's arm reaches C at that spot). Both stems stand on the baseline mirrored from "
        "the Γ's top line, so the mark is 99 tall against the ring's 100 and 82 wide; because its terminals sit "
        "near the corners of that box, C is 1.1 times the ring (radius 55 against 50). The Greek ink is 80 % of "
        "the Latin's (the ring is closed, the Γ open). The Greek is centred 30 % of the way from its box's centre "
        "to its centre of mass (the two stems weigh on the left), about 3.5 % of its width to the right, in the "
        "square monogram and in the stacked version. "
        "Favicon versions (-small): stroke 11, gap 8.5, arm and leg at 42 degrees in both scripts. Latin: the K's "
        "stem centre moved from x = 37 to 40 and the G's bar limited to 0.26 of the mark, so the K's notch keeps a pixel of "
        "air at 16 px. Greek: the same C (radius 55) and shoulder (36), the Γ's arm clearing the K's arm by 10, "
        "K cuts 14 degrees off square. "
        "With the wordmark (lock-up and stacked): mark stroke 5.6 / gap 6.4, so the mark has three optical "
        "weights in all (standalone 7/7, with wordmark 5.6/6.4, favicon 11/8.5). Lock-up: Didact stem 4.8 at cap "
        "44. Stacked: the same mark set at 140 (stroke 7.8 against a Didact stem of 4.4 at cap 40), centred on "
        "its optical centre; do not print the stacked version narrower than 40 mm, where the berry first name "
        "has a cap of 1.2 mm (it is 31 % of the surname's cap); below that use the lock-up or the mark alone. "
        "Wordmark: Didact Gothic, cap 0.44 of the mark, tracking 0.29 em; K/Κ redrawn as the mark's K (40-degree "
        "arm and leg from the stem's centre, diagonals 0.94 of the stem; cut on the cap line and baseline, as "
        "type), the serifed I/Ι redrawn as a plain stem; Didact's own A, Δ and M already have square-cut apexes. "
        "Optical kerning by pair, first from a depth-clipped profile-area metric, then by eye at cap 100 (KE "
        "-2.5, ER -4.5, RA -2.5, AM -2.5, MI +2, ID +2, AS -5; ΚΕ -2.5, ΕΡ -4.5, ΡΑ -9, ΑΜ -2.5, ΜΙ +2, ΙΔ +1, "
        "ΔΑ -4.5, ΑΣ -4.5; units of 1/100 cap). Header: horizontal lock-up, mark + surname, 0.40 of the mark "
        "height apart, both scripts in a box of the same height so the surname renders at the same size. The "
        "first name appears only in the stacked version, small, in berry, above the surname."),
    "weaknesses": [
        "The Latin mark is still, at a glance, 'letters in a circle', a familiar logo type. The G is the ring "
        "itself and the construction (full K, even gap, bar resting in the K's arms) is its own, but the "
        "originality is in the detail, not in the silhouette.",
        "Latin and Greek now share the circle (the Γ's shoulder and the K's arm and leg sit on one implied "
        "circle), the stroke, the gap, the K and the terminal rules, and at 38 px they read as one mark in two "
        "scripts. But the Greek is open: its bottom-left is the Γ's square foot, it is narrower (82 against 100) "
        "and it carries 80 % of the Latin's ink, so next to the ring it still looks a little lighter.",
        "The Greek's implied circle is 1.1 times the ring (110 against 100). With a circle of exactly 100 the "
        "Greek mark was only 88 tall and looked smaller than the ring; matching the visual size won over "
        "matching the circle, which is never drawn.",
        "The Greek K is taller than the Latin one (78 % against 64 % of the mark height), because the Γ only "
        "wraps two sides and the K stands on the baseline; the marks match in visual size, not in K size.",
        "A round-shouldered Γ with a K under its arm is the natural Greek for any of the three Αγκαλιά options. "
        "In the reviewer's sibling sheet the a3 «Γλυπτή» Greek also has a big round shoulder; this one differs "
        "by its light stroke, the K's long arm and leg ending on the circle and the wider space between the "
        "stems, but at 40 px the difference is mostly weight. It is clearly apart from the square a2 «Γωνία» "
        "corner.",
        "The Γ's arm ends by the G-terminal rule (clear of the K's arm), not on the implied circle: the K's arm "
        "reaches the circle at that spot, so both cannot end there.",
        "At a real 16 px the G's bar and the K's waist merge into one dark node; the K is read from its tall "
        "stem and arm. The -small file moves the K's stem in and shortens the bar to keep a pixel of air, so the "
        "favicon K is not identical to the large mark's K.",
        "Someone may read the bar pointing into the K's open arms as an arrow ('<-' with the stem) at 32-64 px. "
        "A five-person cold read of the mark alone ('which letters do you see?') has not been done and should "
        "be, together with the C + K check; if an arrow shows up, the large mark should take the -small file's "
        "shorter bar.",
        "A ring with a mouth at upper right and a bar entering from 3 o'clock is the standard geometric G "
        "(Avant Garde, Century Gothic) and the construction of Google's G. The K inside keeps it apart, but the "
        "-small favicon has not been checked in a real browser tab next to Google's; the bar must never be "
        "lengthened towards the centre.",
        "Didact Gothic is a free face close to Century Gothic / Avant Garde; the wordmark's own character comes "
        "from the redrawn K/Κ and I/Ι and the kerning, not from the face. Commissioner and Manrope at 250-300 "
        "with the same redrawn K were tried and read thinner and more generic at header size (and Manrope is "
        "the site's body face). Didact has one weight only, so a heavier cut for tiny print would have to be "
        "made by outlining.",
        "The mark has three optical weights (standalone 7/7, with wordmark 5.6/6.4, favicon 11/8.5); final "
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
    mls, _ = mono_latin(**LATIN_SMALL)
    mgs, _ = mono_greek(**GREEK_SMALL)
    lml, _ = mono_latin(w=LOCK_W, g=LOCK_G)
    lmg, _ = mono_greek(w=LOCK_W, g=LOCK_G, R=GREEK['R'], Rc=GREEK['Rc'])
    gk.write(f'{OUT}/monogram-latin.svg', mark_svg(ml))
    gk.write(f'{OUT}/monogram-greek.svg', mark_svg(mg))
    gk.write(f'{OUT}/monogram-latin-small.svg', mark_svg(mls, 104))
    gk.write(f'{OUT}/monogram-greek-small.svg', mark_svg(mgs, 104))
    gk.write(f'{OUT}/primary-latin.svg', lockup(lml, 'KERAMIDAS'))
    gk.write(f'{OUT}/primary-greek.svg', lockup(lmg, 'ΚΕΡΑΜΙΔΑΣ'))
    gk.write(f'{OUT}/stacked-latin.svg', gk.svg(stacked(lml, 'KERAMIDAS', 'GIORGOS')))
    gk.write(f'{OUT}/stacked-greek.svg', gk.svg(stacked(lmg, 'ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')))
    with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
        json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
        fh.write('\n')
    print('latin', {k: round(v, 2) for k, v in il.items()})
    print('greek', {k: round(v, 2) for k, v in ig.items()})


if __name__ == '__main__':
    main()
