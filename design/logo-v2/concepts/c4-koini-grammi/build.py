#!/usr/bin/env python3
"""c4 «Κοινή γραμμή»: one vertical line is a stroke of both letters.

Latin GK: the G's jaw is the K's stem; the G's crossbar and the K's arms meet at
one point on that line. Greek ΓΚ: the Γ's stem is the K's stem; the K hangs lower
on the same line, its arms clear of the Γ's bar, which reaches past them.
Wordmark: Sofia Sans Extra Condensed in open capitals. The surname K's stem is the
lock-up's axis. In Greek it rises past the cap line and its top is the Γ of ΓΙΩΡΓΟΣ,
so the ΓΚ monogram sits inside the name. In Latin the K stays a plain K (a rising stem
read as 'I' or lowercase 'k' there) and GIORGOS starts on the stem's left edge.
Gold only on the label frame.

Run: python3 build.py   (writes every SVG next to this file)
"""
import math
import os
import sys

sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')
import gk  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ESP = '#2B2220'
GOLD = '#C6A76E'
KAPPA = 0.5522847498
f = gk._fmt

# ------------------------------------------------------------------ helpers


def rect(x0, y0, x1, y1):
    return gk.rect(min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0))


def seg(x0, y0, x1, y1, e0=0.0, e1=0.0):
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    return f"M{f(x0 - ux * e0)} {f(y0 - uy * e0)}L{f(x1 + ux * e1)} {f(y1 + uy * e1)}"


def diag(x0, y0, x1, y1, w, box, e0=0.0):
    """Straight stroke of width w from (x0,y0) to (x1,y1), overshot and cut by box."""
    s = gk.stroke(seg(x0, y0, x1, y1, e0, 80), w, cap='butt')
    return gk.intersect(s, rect(*box))


def bowl_centerline(xl, xr, yt, yb, rx, ry):
    """Condensed G bowl: open path from the top-right shoulder, round the left, to the bottom-right."""
    k = KAPPA
    return (
        f"M{f(xr)} {f(yt + ry)}"
        f"C{f(xr)} {f(yt + ry - k * ry)} {f(xr - rx + k * rx)} {f(yt)} {f(xr - rx)} {f(yt)}"
        f"L{f(xl + rx)} {f(yt)}"
        f"C{f(xl + rx - k * rx)} {f(yt)} {f(xl)} {f(yt + ry - k * ry)} {f(xl)} {f(yt + ry)}"
        f"L{f(xl)} {f(yb - ry)}"
        f"C{f(xl)} {f(yb - ry + k * ry)} {f(xl + rx - k * rx)} {f(yb)} {f(xl + rx)} {f(yb)}"
        f"L{f(xr - rx)} {f(yb)}"
        f"C{f(xr - rx + k * rx)} {f(yb)} {f(xr)} {f(yb - ry + k * ry)} {f(xr)} {f(yb - ry)}"
    )


def k_arms(xs, top, bot, jy, reach_top, reach_bot, wd, ws):
    """K arms leaving the stem (centre xs, width ws) from one point (xs, jy).
    reach_*: outer right edge of the arm/leg at the top/bottom line, from the stem centre."""
    # centreline end points so that the outer edge lands on reach_* (approx. half the
    # horizontal thickness of the slanted stroke)
    def end(reach, y):
        ang = math.atan2(abs(y - jy), reach)
        return xs + reach - (wd / 2) / math.sin(ang)

    ax = end(reach_top, top)
    lx = end(reach_bot, bot)
    arm = diag(xs, jy, ax, top, wd, (xs, top, xs + reach_top + 60, bot))
    leg = diag(xs, jy, lx, bot, wd, (xs, top, xs + reach_bot + 60, bot))
    return gk.union(arm, leg)


# ------------------------------------------------------------------ monograms
# Units: cap height 100, y down, top of caps y=0.

# gap: slot between the G's top terminal and the shared line; rx: corner size of the
# G (share of its half-width); cb: crossbar length (share of the counter); kt/kb: K arm
# reach. The G's foot runs at full stroke into the line with a square join.
LAT = dict(w=10.0, gw=46.0, gap=7.0, jy=53.0, cb=0.55, rx=0.42, ry=1.25, kt=32.0, kb=35.0)
# Small cut (16-32 px, viewBox 104 u = 16 px, so 6.5 u per pixel): heavier stroke, a
# 13 u slot (2 px at 16 px) so the G stays open, and a wider G so its top arm still
# reaches past the corner. kb 35.21 instead of 35 centres the mark so that both edges
# of the slot fall on whole pixels at 16 and 32 px (a crisp 2 px gap, not 3 grey ones).
LAT_SMALL = dict(LAT, w=15.0, gw=57.0, gap=13.0, kt=32.0, kb=35.21)

# drop: how much lower the K hangs on the shared stem; bar: the Γ's bar length.
GRE = dict(w=10.0, bar=58.0, drop=20.0, jy=55.0, kt=42.0, kb=46.0)
GRE_SMALL = dict(GRE, w=15.0, bar=58.0, drop=25.0, kt=42.0, kb=47.0)


def g_outer(x1, H, Rx, Ry):
    """Outline of the G: rounded on the left, square where it meets the shared line."""
    k = KAPPA
    return (f"M{f(Rx)} 0L{f(x1)} 0L{f(x1)} {f(H)}L{f(Rx)} {f(H)}"
            f"C{f(Rx - k * Rx)} {f(H)} 0 {f(H - Ry + k * Ry)} 0 {f(H - Ry)}"
            f"L0 {f(Ry)}C0 {f(Ry - k * Ry)} {f(Rx - k * Rx)} 0 {f(Rx)} 0Z")


def g_counter(x0, y0, x1, y1, rx, ry):
    """Counter of the G: rounded on the left, square on the right, where the bowl's
    top, crossbar and foot meet the shared line. Its floor is flat all the way to the
    line, so the foot keeps the full stroke and joins the stem in a square corner."""
    k = KAPPA
    return (f"M{f(x0 + rx)} {f(y0)}L{f(x1)} {f(y0)}L{f(x1)} {f(y1)}L{f(x0 + rx)} {f(y1)}"
            f"C{f(x0 + rx - k * rx)} {f(y1)} {f(x0)} {f(y1 - ry + k * ry)} {f(x0)} {f(y1 - ry)}"
            f"L{f(x0)} {f(y0 + ry)}C{f(x0)} {f(y0 + ry - k * ry)} {f(x0 + rx - k * rx)} {f(y0)} {f(x0 + rx)} {f(y0)}Z")


def mono_latin(p):
    w = p['w']
    wh = w * 0.88          # horizontals read heavier: thin them a little
    th = w * 0.90          # top and bottom of the G
    wd = w * 0.93          # diagonals too
    H = 100.0
    s = p['gw'] - w / 2    # centre of the shared line
    sl = s - w / 2         # its left edge
    rx = (s - w / 2) * p['rx']
    ry = rx * p['ry']
    Rx, Ry = rx + w / 2, ry + w / 2
    bowl = gk.subtract(g_outer(s, H, Rx, Ry), g_counter(w, th, s, H - th, Rx - w, Ry - th))
    jy = p['jy']
    # the slot that keeps the G open: its top arm stops short of the shared line
    bowl = gk.subtract(bowl, rect(sl - p['gap'], -20, sl, jy - wh / 2 - 6))
    crossbar = rect(sl - p['cb'] * (sl - w), jy - wh / 2, s, jy + wh / 2)
    stem = rect(sl, 0, sl + w, H)
    arms = k_arms(s, 0, H, jy, p['kt'], p['kb'], wd, w)
    return gk.union(bowl, crossbar, stem, arms)


def mono_greek(p):
    w = p['w']
    wh = w * 0.88
    wd = w * 0.93
    H = 100.0
    d = p['drop']          # the K hangs this much lower on the same stem
    s = w / 2
    stem = rect(0, 0, w, H + d)
    bar = rect(0, 0, s + p['bar'], wh)
    arms = k_arms(s, d, H + d, d + p['jy'], p['kt'], p['kb'], wd, w)
    return gk.union(stem, bar, arms)


# ------------------------------------------------------------------ wordmark

FONT = 'SofiaSansExtraCondensed'
FONT_FIRST = 'SofiaSansCondensed'
WGHT = 330
TRACK = 0.34
COMPACT = dict(wght=390, track=0.30)          # surname-only header below ~30 px
# ovs: the round G of GIORGOS overshoots the K stem's straight left edge by this much
# (units at surname size 100) so it looks aligned rather than indented.
FIRST = dict(size=33.0, track=0.26, wght=430, gap=11.0, ovs=0.5)
# optical kerning by eye, px at size 100 (extra space after glyph i)
KERN = {
    'KERAMIDAS': {0: -3.0, 1: -6.0, 2: -1.0, 3: -2.5, 4: -2.0, 5: -2.0, 6: -1.0, 7: -2.0},
    'ΚΕΡΑΜΙΔΑΣ': {0: -3.5, 1: -8.5, 2: -3.5, 3: -2.5, 4: -3.0, 5: -3.5, 6: -1.0, 7: -2.0},
    'GIORGOS': {},
    'ΓΙΩΡΓΟΣ': {0: -0.5, 3: -0.5},
}


def stem_w(font, size, wght):
    b = gk.bbox(gk.text('I', font, size, variations={'wght': wght})['d'])
    return b[2] - b[0]


def surname(sur, wght=WGHT, track=TRACK, ext=None):
    """Set the surname and redraw its K so both arms leave the stem from one point,
    the same K as in the monogram (Sofia's own K branches the leg off the arm).
    ext=(top, width): the K's stem continues up to y=top as the common line."""
    a = gk.text(sur, FONT, 100, tracking=track, variations={'wght': wght}, adjust=KERN.get(sur))
    cap = gk.font_metrics(FONT, 100, {'wght': wght})['cap_height']
    gl = a['glyphs']
    kb = gk.bbox(gl[0]['d'])
    sw = stem_w(FONT, 100, wght)
    xs = kb[0] + sw / 2
    parts = [rect(kb[0], -cap, kb[0] + sw, 0),
             k_arms(xs, -cap, 0, -cap * 0.49, kb[2] - xs - 0.3, kb[2] - xs + 0.6, sw * 0.95, sw)]
    if ext:
        parts.append(rect(kb[0], ext[0], kb[0] + ext[1], -cap + 0.5))
    d = gk.union(*parts, *[g['d'] for g in gl[1:]])
    return d, cap, kb[0]


def wordmark(sur, first, greek):
    """The K's stem is the common line. Greek: it rises past the surname and its top
    is the Γ of ΓΙΩΡΓΟΣ (above the cap line it takes the first name's stroke weight,
    being the Γ's stem), so the ΓΚ monogram sits inside the name. Latin: the stem stops
    at the cap line (a rising stem read as 'IGIORGOS' or 'kERAMIDAS') and GIORGOS is
    left-aligned to its left edge, so the same line is the lock-up's axis."""
    cap = gk.font_metrics(FONT, 100, {'wght': WGHT})['cap_height']
    fcap = gk.font_metrics(FONT_FIRST, FIRST['size'], {'wght': FIRST['wght']})['cap_height']
    fy = -cap - FIRST['gap']                 # first-name baseline
    top = fy - fcap
    fn = gk.text(first, FONT_FIRST, FIRST['size'], tracking=FIRST['track'],
                 variations={'wght': FIRST['wght']}, adjust=KERN.get(first))
    g0 = gk.bbox(fn['glyphs'][0]['d'])
    if greek:
        fsw = stem_w(FONT_FIRST, FIRST['size'], FIRST['wght'])
        d, cap, k0 = surname(sur, ext=(top, fsw))
        # the font's own Γ, its stem laid exactly on the line
        first_d = gk.translate(fn['d'], k0 - g0[0], fy)
    else:
        d, cap, k0 = surname(sur)
        first_d = gk.translate(fn['d'], k0 - FIRST['ovs'] - g0[0], fy)
    return [(gk.union(d, first_d), ESP)], cap


def compact(sur):
    d, _, _ = surname(sur, wght=COMPACT['wght'], track=COMPACT['track'])
    return [(d, ESP)]


def stacked(sur, first, mono, mono_h):
    """Monogram centred above the surname, first name small and centred below (packaging)."""
    d, cap, _ = surname(sur)
    ab = gk.bbox(d)
    cx = (ab[0] + ab[2]) / 2
    mb = gk.bbox(mono)
    sc = mono_h / (mb[3] - mb[1])
    m = gk.scale(mono, sc)
    mb = gk.bbox(m)
    m = gk.translate(m, cx - (mb[0] + mb[2]) / 2, -cap - 0.62 * cap - mb[3])
    fn = gk.text(first, FONT_FIRST, FIRST['size'] * 0.82, tracking=0.42, variations={'wght': FIRST['wght']},
                 adjust=KERN.get(first))
    fb = gk.bbox(fn['d'])
    fd = gk.translate(fn['d'], cx - (fb[0] + fb[2]) / 2, 0.42 * cap - fb[1])
    return [(m, ESP), (d, ESP), (fd, ESP)]


def label(layers, fw=2.4, mx=70.0, my=64.0):
    """The stacked mark inside a thin woven-label frame: the one gold detail."""
    b = [gk.bbox(d) for d, _ in layers]
    x0, y0 = min(v[0] for v in b) - mx, min(v[1] for v in b) - my
    x1, y1 = max(v[2] for v in b) + mx, max(v[3] for v in b) + my
    frame = gk.subtract(rect(x0, y0, x1, y1), rect(x0 + fw, y0 + fw, x1 - fw, y1 - fw))
    return [(frame, GOLD)] + layers


# ------------------------------------------------------------------ output


def main():
    out = lambda n: os.path.join(HERE, n)  # noqa: E731
    ml, mg = mono_latin(LAT), mono_greek(GRE)
    gk.write(out('monogram-latin.svg'), gk.square_svg([(ml, ESP)], pad_ratio=0.04))
    gk.write(out('monogram-greek.svg'), gk.square_svg([(mg, ESP)], pad_ratio=0.04))
    gk.write(out('monogram-latin-small.svg'), gk.square_svg([(mono_latin(LAT_SMALL), ESP)], pad_ratio=0.02))
    gk.write(out('monogram-greek-small.svg'), gk.square_svg([(mono_greek(GRE_SMALL), ESP)], pad_ratio=0.02))
    # lighter drawing of the same mark next to the light wordmark (packaging)
    pl, pg = mono_latin(dict(LAT, w=8.0)), mono_greek(dict(GRE, w=8.0))
    for key, sur, first, mono, mh in [('latin', 'KERAMIDAS', 'GIORGOS', pl, 150.0), ('greek', 'ΚΕΡΑΜΙΔΑΣ', 'ΓΙΩΡΓΟΣ', pg, 165.0)]:
        lay, _ = wordmark(sur, first, key == 'greek')
        gk.write(out(f'primary-{key}.svg'), gk.svg(lay, pad=2))
        gk.write(out(f'header-compact-{key}.svg'), gk.svg(compact(sur), pad=2))
        st = stacked(sur, first, mono, mh)
        gk.write(out(f'stacked-{key}.svg'), gk.svg(st, pad=2))
        gk.write(out(f'label-{key}.svg'), gk.svg(label(st), pad=0))
    print('ok')


if __name__ == '__main__':
    main()
