#!/usr/bin/env python3
"""c2-agkalia «Αγκαλιά»: the first letter holds the K.

Latin: a geometric ring G whose bar (at a normal G-bar height, entering from the right)
is also the foot of a shortened K; the K's arm slips out through the G's mouth, under a
terminal cut parallel to it.
Greek: a corner-bracket Γ with a full Κ nested under its arm at an even gap.
Wordmark: Manrope (OFL), spaced capitals, optically kerned.

All geometry lives here; run `python3 build.py` to regenerate every SVG.
"""
import json
import math
import os
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
ESP, BERRY = '#2B2220', '#7A2E44'


def f(v):
    return gk._fmt(v)


def pt(cx, cy, r, a):
    a = math.radians(a)
    return cx + r * math.cos(a), cy - r * math.sin(a)


def arc(cx, cy, r, a0, a1):
    """Centre-line arc, math angles (ccw, y up), split into <=90 degree pieces."""
    x, y = pt(cx, cy, r, a0)
    d = f'M{f(x)} {f(y)}'
    n = max(1, math.ceil(abs(a1 - a0) / 90))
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


def blunt(shape, apex, e1, e2, flat):
    """Truncate the acute corner at apex (edges leaving along unit vectors e1, e2) to a flat of
    width `flat`, cut square to the corner's bisector."""
    bx, by = e1[0] + e2[0], e1[1] + e2[1]
    n = math.hypot(bx, by)
    bx, by = bx / n, by / n
    half = math.acos(max(-1.0, min(1.0, e1[0] * e2[0] + e1[1] * e2[1]))) / 2
    d = flat / (2 * math.tan(half))
    qx, qy = apex[0] + bx * d, apex[1] + by * d
    px, py = -by, bx
    r = 4 * flat + d
    cut = gk.polygon([(qx + px * r, qy + py * r), (qx - px * r, qy - py * r),
                      (qx - px * r - bx * r, qy - py * r - by * r), (qx + px * r - bx * r, qy + py * r - by * r)])
    return gk.subtract(shape, cut)


# ------------------------------------------------------------------ monograms

def mono_latin(w=7.5, g=None, sx=32, arm_deg=32, leg_deg=45, ring_k=1.03, jaw_k=0.94, arm_x=100,
               arm_end="circle", spur=True, tip=0.4, jaw=0.60, waist=0.5):
    """Ring G (outer diameter 100, centre 50,50) holding a K that stands on the G's bar.

    - the G's bar sits at a normal G-bar height (its centre line at `jaw` x height from the top) and
      enters the bowl from the right, where the ring's lower arc ends;
    - the K is as tall as the space above the bar allows: its stem's top corner sits exactly g inside
      the ring (on an inner circle of radius r_in - g) and its baseline is the bar's lower edge;
    - the K's vertex sits at `waist` of the K's height; its leg lands on the bar's inner end, so the
      bar is also the K's foot (shared stroke, one clean miter);
    - the K's arm slips out through the mouth, under a terminal cut parallel to it, also g away;
    - the arm stops on the ring's outer circle, so the silhouette stays a pure circle;
    - the terminal's acute outer tip is cut to a small flat (tip x stroke) so it never goes knife-thin.
    """
    cx = cy = 50.0
    R = 50.0
    g = w if g is None else g
    wr, wj = w * ring_k, w * jaw_k          # round strokes a touch heavier, horizontals lighter
    rc = R - wr / 2
    r_in = R - wr
    dx = cx - (sx - w / 2)
    dy = math.sqrt((r_in - g) ** 2 - dx ** 2)
    jy = jaw * 2 * R                        # bar centre line
    jtop = jy - wj / 2
    ktop, kbot = cy - dy, jy + wj / 2       # the K stands on the bar's lower edge
    vy = ktop + waist * (kbot - ktop)
    t45 = math.tan(math.radians(leg_deg))
    # leg band: centre line from (sx, vy) at leg_deg; edges offset by w/2 perpendicular
    off = (w / 2) / math.cos(math.radians(leg_deg))   # vertical offset of the edges
    def leg_x(y, e):  # x on the leg edge e (+1 upper-right, -1 lower-left) at height y
        return sx + (y - (vy - e * off)) / t45
    # ring
    a = math.radians(arm_deg)
    arm_c = line((sx, vy), ray(sx, vy, arm_deg))
    ux, uy = math.cos(a), -math.sin(a)
    px, py = sx - cx, vy - cy
    b = px * ux + py * uy
    t = -b + math.sqrt(b * b - (px * px + py * py - rc * rc))
    a_x = math.degrees(math.atan2(cy - (vy + t * uy), (sx + t * ux) - cx))
    a_lo = -math.degrees(math.asin((jy - cy) / rc))
    ring = S(arc(cx, cy, rc, a_x, 360 + a_lo), wr)
    ring = gk.subtract(ring, S(arm_c, w + 2 * g))      # terminal cut parallel to the arm, g away
    if tip:   # blunt the terminal's acute corner, where the parallel cut meets the outer circle
        nx, ny = -math.sin(a), -math.cos(a)
        qx, qy = sx + nx * (w / 2 + g) - cx, vy + ny * (w / 2 + g) - cy
        bb = qx * ux + qy * uy
        tt = -bb + math.sqrt(bb * bb - (qx * qx + qy * qy - R * R))
        apex = (cx + qx + tt * ux, cy + qy + tt * uy)
        th = math.atan2(cy - apex[1], apex[0] - cx)
        ring = blunt(ring, apex, (-ux, -uy), (-math.sin(th), -math.cos(th)), tip * w)
    # leg + jaw as one polygon with a clean miter at the foot
    xr = cx + R + 5
    lj = gk.polygon([
        (sx, vy - off), (leg_x(jtop, +1), jtop), (xr, jtop), (xr, kbot),
        (leg_x(kbot, -1), kbot), (sx, vy + off)])
    lj = gk.intersect(lj, gk.ellipse(cx, cy, R - 0.01))
    stem = gk.rect(sx - w / 2, ktop, w, kbot - ktop)
    arm = S(arm_c, w)
    if arm_end == 'circle':   # arm stops on the ring's outer circle
        arm = gk.intersect(arm, gk.ellipse(cx, cy, R))
    else:                     # arm stops on a vertical (the ring's right tangent at arm_x = 100)
        arm = gk.intersect(arm, gk.rect(sx, -60, arm_x - sx, 200))
    out = gk.union(ring, lj, stem, arm)
    if spur:                  # flat vertical face where the jaw meets the bowl
        xs = cx + math.sqrt(R ** 2 - (kbot - cy) ** 2)
        out = gk.subtract(out, gk.rect(xs, jtop - 0.01, 20, kbot - jtop + 0.02))
    return out


def _solve(fn, lo, hi):
    for _ in range(80):
        mid = (lo + hi) / 2
        if fn(lo) * fn(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def mono_greek(w=7.5, g=None, H=100, Wd=96, vy_k=0.5, arm_frac=0.62, tip=0.3):
    """Corner-bracket Γ holding a whole Κ in its corner at one even gap g.

    - the Κ's stem and top sit g inside the Γ's stem and arm;
    - the Γ's arm is a real Γ arm: square (vertical) terminal at arm_frac of the width, so the
      Κ's arm visibly rises out from under it instead of running parallel to it;
    - the Κ's arm tip and foot are cut level and both stop on one vertical x = Wd, where each
      acute tip keeps a small vertical flat (tip x stroke).
    """
    g = 2 * w if g is None else g
    kx = w + g + w / 2
    ktop = w + g
    vy = ktop + (H - ktop) * vy_k

    def reach(deg, y_end, up, target):
        th = math.radians(deg)
        run = (vy - y_end) if up else (y_end - vy)
        return kx + run / math.tan(th) + (w / 2) / math.sin(th) - target

    # solve so the acute corners overshoot Wd by just enough to leave a flat of tip*w on x = Wd
    arm_deg = leg_deg = 40.0
    for _ in range(6):
        arm_deg = _solve(lambda d: reach(d, ktop, True, Wd + tip * w / math.tan(math.radians(arm_deg))), 15, 70)
        leg_deg = _solve(lambda d: reach(d, H, False, Wd + tip * w / math.tan(math.radians(leg_deg))), 15, 70)
    gam = S(line((w / 2, H + 10), (w / 2, w / 2), (Wd + 10, w / 2)), w)
    gam = gk.intersect(gam, gk.rect(0, 0, arm_frac * Wd, H))
    box = gk.rect(kx, ktop, Wd - kx, H - ktop)
    arm = gk.intersect(S(line((kx, vy), ray(kx, vy, arm_deg)), w), box)
    leg = gk.intersect(S(line((kx, vy), ray(kx, vy, leg_deg, +1)), w), box)
    stem = gk.rect(kx - w / 2, ktop, w, H - ktop)
    return gk.union(gam, stem, arm, leg)


# ------------------------------------------------------------------ wordmark

WM_FONT, WM_VAR = 'Manrope', {'wght': 600}
WM_TRACK = 0.30
# optical kerning (px at cap height 100), index = glyph before the gap
KERN = {  # first pass from a profile-area metric (kern.py), then judged pair by pair at wght 600
    'KERAMIDAS': {0: -2.8, 1: -6.0, 2: -2.8, 3: -2.0, 4: 2.2, 5: 2.2, 6: -3.4, 7: -4.2},
    'ΚΕΡΑΜΙΔΑΣ': {0: -2.8, 1: -6.0, 2: -15.0, 3: -2.0, 4: 2.2, 5: -3.6, 6: -3.9, 7: -8.5},
}
FN_FONT, FN_VAR, FN_TRACK = 'Manrope', {'wght': 600}, 0.48
LOCK_W = 6.6   # mark stroke in the lock-ups: within ~10 % of the Manrope 600 stem (6.1 at cap 42)
RING = (0.0, 0.0, 100.0, 100.0)   # the Latin mark is centred on its ring, not on its (open-mouthed) bbox
# Latin GK: the G's bar at a normal G-bar height (centre line 0.60 of the height from the top, entering
# the bowl from the right), the K shortened to stand on it. The -small version (heavier stroke, a slightly
# smaller gap) moves the stem in a little and lifts the arm 2 degrees so the K's notch stays open at 16 px.
LATIN = dict(jaw=0.60, sx=32, arm_deg=30, leg_deg=40, waist=0.5)
LATIN_SMALL = dict(w=10, g=7, jaw=0.60, sx=34, arm_deg=32, leg_deg=40, waist=0.5)


def word(s, cap, font=WM_FONT, var=WM_VAR, tracking=WM_TRACK, kern=None):
    m = gk.font_metrics(font, 100, var)
    size = cap * 100 / m['cap_height']
    adj = {i: v * cap / 100 for i, v in (kern or {}).items()}
    t = gk.text(s, font, size, tracking=tracking, variations=var, adjust=adj)
    d = gk.translate(t['d'], -t['bbox'][0], 0)  # left edge at x=0, baseline y=0
    return d, t['bbox'][2] - t['bbox'][0]


def mark_svg(d, pad_ratio, box=None):
    """Square monogram file. box (x0, y0, x1, y1) centres the mark on its construction (the
    Latin ring) instead of its ink bbox; default is gk.square_svg's bbox centring."""
    if box is None:
        return gk.square_svg([(d, ESP)], pad_ratio=pad_ratio)
    side = max(box[2] - box[0], box[3] - box[1]) * (1 + 2 * pad_ratio)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    return gk.svg([(d, ESP)], (cx - side / 2, cy - side / 2, side, side))


def lockup(mono, sur, mono_h=100, cap=42, gapx=34, box=None):
    """Horizontal header lock-up: monogram, then the surname centred on it."""
    d, wd = word(sur, cap, kern=KERN.get(sur))
    b = gk.bbox(mono)
    x0, y0, y1 = (box[0], box[1], box[3]) if box else (b[0], b[1], b[3])
    s = mono_h / (y1 - y0)
    m = gk.scale(gk.translate(mono, -x0, -y0), s)
    mw = (b[2] - x0) * s          # ink right edge: the gap is optical, from the last ink
    d = gk.translate(d, mw + gapx, mono_h / 2 + cap / 2)
    return [(m, ESP), (d, ESP)]


def stacked(mono, sur, first, cap=40, mono_h=150, g1=40, g2=22, fcap=16.5, box=None):
    d, wd = word(sur, cap, kern=KERN.get(sur))
    fd, fw = word(first, fcap, FN_FONT, FN_VAR, FN_TRACK)
    b = box or gk.bbox(mono)
    s = mono_h / (b[3] - b[1])
    m = gk.translate(gk.scale(gk.translate(mono, -b[0], -b[1]), s), wd / 2 - (b[2] - b[0]) * s / 2, 0)
    fd = gk.translate(fd, wd / 2 - fw / 2, mono_h + g1 + fcap)
    d = gk.translate(d, 0, mono_h + g1 + fcap + g2 + cap)
    return [(m, ESP), (fd, BERRY), (d, ESP)]


CONCEPT = {
    "key": "c2-agkalia",
    "name": "Αγκαλιά",
    "idea_el": ("Το πρώτο γράμμα αγκαλιάζει το Κ: ο κύκλος του G (ή η γωνία του Γ) το κρατά μέσα του, και το χέρι "
                "του Κ βγαίνει από το άνοιγμα προς τα έξω. Το σήμα σχεδιάζεται με γραμμή σταθερού πάχους, ώστε να "
                "διαβάζεται από το μικρό εικονίδιο της καρτέλας μέχρι την ταμπέλα."),
    "fonts": [
        {"family": "Manrope", "settings": "wght 600, tracking 0.30 em, optical kerning per pair (surname)",
         "license": "OFL"},
        {"family": "Manrope", "settings": "wght 600, tracking 0.48 em, cap 0.41 of the surname cap "
                                          "(first name, stacked version only)",
         "license": "OFL"},
    ],
    "colors": {"main": ESP, "accent": BERRY},
    "construction": (
        "Monoline, one stroke weight per size: 7.5 % of the mark for the standalone monogram, 6.6 % in the lock-ups "
        "(to sit within about 10 % of the Manrope 600 stem), 10 % (Latin) and 11.5 % (Greek) in the -small favicon "
        "versions. "
        "Latin GK: a geometric ring G (outer diameter = mark height) with a horizontal bar at a normal G-bar height: "
        "its centre line sits at 0.60 of the height from the top (the bar spans 0.565-0.635) and it enters the bowl "
        "from the right, where the lower arc ends in a short vertical spur. A shortened K stands on that bar: its "
        "stem's top corner sits one even gap g = stroke inside the ring, its baseline is the bar's lower edge (K height "
        "0.41 of the mark), and its 40-degree leg lands on the bar's inner end with one clean miter, so the G's bar is "
        "also the K's foot. The K's 30-degree arm (vertex at half the K's height) slips out through the G's mouth and "
        "stops exactly on the ring's outer circle, so the silhouette is a pure circle and the file is centred on the "
        "ring. The G's upper terminal is cut parallel to that arm, again g away, and its acute outer tip is trimmed to "
        "a 0.4-stroke flat. The Latin -small keeps the bar at 0.60, moves the K's stem 2 units in and lifts the arm to "
        "32 degrees so the K's notch stays open at 16 px. "
        "Greek ΓΚ: a corner-bracket Γ with a square-cut arm that stops at 0.62 of the width holds a whole Κ in its "
        "corner at one even gap (2 x stroke) from both the stem and the arm; the Κ's arm rises out from under the Γ's "
        "arm. The Κ's arm tip and foot are cut level and both stop on one vertical, each with a 0.3-stroke flat, so the "
        "pair closes into a square. Header: horizontal lock-up, monogram + surname in Manrope 600 at cap height 0.42 "
        "of the mark, tracking 0.30 em, kerned pair by pair (first pass from a profile-area metric, then by eye: "
        "E-R -6, R-A -2.8, Ρ-Α -15, Α-Σ -8.5, M-I/I-D +2.2, units of 1/100 cap). Stacked: monogram, first name small "
        "in berry (cap 16.5 against a surname cap of 40), surname."),
    "weaknesses": [
        "The Latin and Greek monograms are different shapes (a ring and a square bracket); they share the K's reaching "
        "arm, the even gap and the monoline weight, but they read as two marks, so the client should pick one script.",
        "At a real 16 px the Latin -small reads first as a G; the shortened K inside is only a small arrow-like "
        "shape there (32 px shows both letters cleanly). The Greek -small is clearly the stronger favicon: worth "
        "saying if the client is torn between scripts.",
        "Main reading risk, Latin: C + K (a Calvin Klein association in fashion). The earlier jaw sat at 0.70-0.77 of "
        "the height and, with the K's leg, read as an underline under the K. The bar now sits at a normal G-bar "
        "height and enters the bowl from the right, which should fix this, but the five-person cold read (the mark "
        "alone, no wordmark: 'which letters do you see?'; unlabelled card in coldread-latin.png) has NOT been done "
        "yet: it needs five real people and must happen before the client meeting. If anyone still says CK, or sees the bar as the K's foot, lead this "
        "concept with the Greek mark.",
        "Raising the bar cost the K size: it is now 0.41 of the mark height (it was 0.54) and stands in the upper "
        "part of the bowl, so the lower bowl is empty and the even gap to the ring holds only at the K's top corner. "
        "The nest is less tight than before, and the K, with its long arm, is wider than it is tall.",
        "The Latin K is drawn asymmetric (arm 30 degrees, leg 40 degrees) because its leg must land on the bar, so in "
        "the lock-up its angles differ from the wordmark's K.",
        "With the arm stopping on the circle the Latin mark is calm and round, but the arm's exit through the mouth is "
        "short; the 'leaving' gesture is quieter than in a free arm.",
        "Greek: the shorter, square-cut Γ arm and the wider gap make Γ + Κ read clearly, but the hug is looser than in "
        "the Latin: the Κ stands in the Γ's corner rather than inside a closed form.",
        "In the Greek lock-up the monogram's Κ sits next to the surname's Κ (ΓΚ ΚΕΡΑΜΙΔΑΣ), so the K appears twice "
        "at the join.",
        "The mark exists in three weights (7.5 standalone, 6.6 in lock-ups, 10-11.5 small). This is normal optical "
        "sizing, but final files must keep them apart (never scale the lock-up's mark up for a sign).",
        "The header lock-up leaves the first name out (it would be illegible at 26 px), so berry and the first name "
        "appear only in the stacked version.",
        "The wordmark is Manrope, the site's body face: coherent, but the distinctiveness rests on the monogram and "
        "the kerning, not on the letters.",
        "'Initials in a ring' is a familiar logo type; the originality rests on the construction (the shared bar/foot, "
        "the even gap, the arm leaving through the mouth), so it is a middle-of-the-range option on originality.",
    ],
}


def main():
    ml, mg = mono_latin(**LATIN), mono_greek()
    mls, mgs = mono_latin(**LATIN_SMALL), mono_greek(w=11.5, g=17)
    lml, lmg = mono_latin(**{**LATIN, 'w': LOCK_W}), mono_greek(w=LOCK_W)
    gk.write(f'{OUT}/monogram-latin.svg', mark_svg(ml, 0.04, RING))
    gk.write(f'{OUT}/monogram-greek.svg', mark_svg(mg, 0.04))
    gk.write(f'{OUT}/monogram-latin-small.svg', mark_svg(mls, 0.02, RING))
    gk.write(f'{OUT}/monogram-greek-small.svg', mark_svg(mgs, 0.02))
    gk.write(f'{OUT}/primary-latin.svg', gk.svg(lockup(lml, 'KERAMIDAS', box=RING)))
    gk.write(f'{OUT}/primary-greek.svg', gk.svg(lockup(lmg, 'ΚΕΡΑΜΙΔΑΣ')))
    gk.write(f'{OUT}/stacked-latin.svg', gk.svg(stacked(lml, 'KERAMIDAS', 'GIORGOS', box=RING)))
    gk.write(f'{OUT}/stacked-greek.svg', gk.svg(stacked(lmg, 'ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ')))
    with open(f'{OUT}/concept.json', 'w', encoding='utf-8') as fh:
        json.dump(CONCEPT, fh, ensure_ascii=False, indent=2)
        fh.write('\n')


if __name__ == '__main__':
    main()
