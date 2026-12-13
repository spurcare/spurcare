#!/usr/bin/env python3
"""Logo toolkit: text to SVG paths and path geometry.

Text is shaped with HarfBuzz (real kerning and variable-font axes), outlines come
from fontTools, and overlaps are removed with skia-pathops, so every result is a
clean filled path that needs no installed font.

Use it as a library (import gk) or from the command line:

  python3 gk.py text --font Manrope --text KERAMIDAS --size 100 --tracking 0.2 \
      --var wght=500 [--adjust 3:+4,5:-2] [--svg out.svg --fill '#2B2220']
  python3 gk.py fonts            # list available fonts and their axes

Coordinates: y grows downwards, the baseline is y=0, x starts at 0.
Sizes are in px of the em (font size). Tracking is in em.
"""
import argparse
import json
import math
import os
import sys

import pathops
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

FONT_DIR = os.environ.get(
    "GK_FONTS", "/tmp/claude-0/s/756132378163/scratchpad/logo-v2/fonts/var"
)

PALETTE = {
    "espresso": "#2B2220",
    "ivory": "#FAF6F1",
    "gold": "#C6A76E",
    "berry": "#7A2E44",
    "rose": "#D9A9A0",
    "taupe": "#D8CEC4",
}


# ---------------------------------------------------------------- fonts

def list_fonts():
    out = []
    for f in sorted(os.listdir(FONT_DIR)):
        if not f.endswith(".ttf"):
            continue
        tt = TTFont(os.path.join(FONT_DIR, f))
        axes = (
            {a.axisTag: [a.minValue, a.defaultValue, a.maxValue] for a in tt["fvar"].axes}
            if "fvar" in tt
            else {}
        )
        out.append({"file": f, "axes": axes})
    return out


def resolve_font(name):
    if os.path.exists(name):
        return name
    p = os.path.join(FONT_DIR, name)
    if os.path.exists(p):
        return p
    key = name.lower().replace(" ", "")
    files = [f for f in os.listdir(FONT_DIR) if f.endswith(".ttf")]
    exact = [f for f in files if f.lower().split("--")[0].split("-regular")[0].replace(".ttf", "") == key]
    if exact:
        return os.path.join(FONT_DIR, exact[0])
    pref = sorted(f for f in files if f.lower().startswith(key))
    if pref:
        return os.path.join(FONT_DIR, pref[0])
    raise SystemExit(f"font not found: {name} (see: python3 gk.py fonts)")


_cache = {}


def _load(path):
    if path not in _cache:
        tt = TTFont(path)
        face = hb.Face(hb.Blob.from_file_path(path))
        _cache[path] = (tt, face)
    return _cache[path]


def font_metrics(font, size, variations=None):
    """Cap height, x-height, ascender, descender in px at this size."""
    tt, _ = _load(resolve_font(font))
    upem = tt["head"].unitsPerEm
    s = size / upem
    os2 = tt["OS/2"]
    cap = getattr(os2, "sCapHeight", 0) or 0
    xh = getattr(os2, "sxHeight", 0) or 0
    if not cap:  # measure H
        cap = -text("H", font, size, variations=variations)["bbox"][1] / s
    return {
        "upem": upem,
        "cap_height": cap * s,
        "x_height": xh * s,
        "ascender": tt["hhea"].ascent * s,
        "descender": tt["hhea"].descent * s,
    }


# ---------------------------------------------------------------- paths

def _fmt(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def path_to_d(p):
    pen = SVGPathPen(None, ntos=_fmt)
    p.draw(pen)
    return pen.getCommands()


def d_to_path(d):
    p = pathops.Path()
    parse_path(d, p.getPen())
    return p


def simplify(d):
    p = d_to_path(d)
    p.simplify()
    return path_to_d(p)


def _op(a, b, op):
    pa, pb = d_to_path(a), d_to_path(b)
    return path_to_d(pathops.op(pa, pb, op))


def union(*ds):
    ds = [d for d in ds if d]
    if not ds:
        return ""
    acc = ds[0]
    for d in ds[1:]:
        acc = _op(acc, d, pathops.PathOp.UNION)
    return simplify(acc)


def subtract(a, b):
    return _op(a, b, pathops.PathOp.DIFFERENCE)


def intersect(a, b):
    return _op(a, b, pathops.PathOp.INTERSECTION)


def xor(a, b):
    return _op(a, b, pathops.PathOp.XOR)


def transform(d, a=1, b=0, c=0, dd=1, e=0, f=0):
    """Affine transform (SVG matrix order a b c d e f)."""
    p = pathops.Path()
    parse_path(d, TransformPen(p.getPen(), (a, b, c, dd, e, f)))
    return path_to_d(p)


def translate(d, dx, dy):
    return transform(d, 1, 0, 0, 1, dx, dy)


def scale(d, sx, sy=None, cx=0, cy=0):
    sy = sx if sy is None else sy
    return transform(d, sx, 0, 0, sy, cx - sx * cx, cy - sy * cy)


def rotate(d, deg, cx=0, cy=0):
    r = math.radians(deg)
    co, si = math.cos(r), math.sin(r)
    return transform(d, co, si, -si, co, cx - co * cx + si * cy, cy - si * cx - co * cy)


def bbox(d):
    """(x0, y0, x1, y1)"""
    return tuple(d_to_path(d).bounds)


def area(d):
    return abs(d_to_path(d).area)


def stroke(d, width, cap="butt", join="miter", miter=4.0):
    """Outline a centerline path into a filled shape. cap: butt|round|square, join: miter|round|bevel."""
    p = d_to_path(d)
    caps = {"butt": pathops.LineCap.BUTT_CAP, "round": pathops.LineCap.ROUND_CAP, "square": pathops.LineCap.SQUARE_CAP}
    joins = {"miter": pathops.LineJoin.MITER_JOIN, "round": pathops.LineJoin.ROUND_JOIN, "bevel": pathops.LineJoin.BEVEL_JOIN}
    p.stroke(width, caps[cap], joins[join], miter)
    p.convertConicsToQuads()
    p.simplify()
    return path_to_d(p)


def rect(x, y, w, h):
    return f"M{_fmt(x)} {_fmt(y)}H{_fmt(x + w)}V{_fmt(y + h)}H{_fmt(x)}Z"


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    k = 0.5522847498
    return (
        f"M{_fmt(cx + rx)} {_fmt(cy)}"
        f"C{_fmt(cx + rx)} {_fmt(cy + k * ry)} {_fmt(cx + k * rx)} {_fmt(cy + ry)} {_fmt(cx)} {_fmt(cy + ry)}"
        f"C{_fmt(cx - k * rx)} {_fmt(cy + ry)} {_fmt(cx - rx)} {_fmt(cy + k * ry)} {_fmt(cx - rx)} {_fmt(cy)}"
        f"C{_fmt(cx - rx)} {_fmt(cy - k * ry)} {_fmt(cx - k * rx)} {_fmt(cy - ry)} {_fmt(cx)} {_fmt(cy - ry)}"
        f"C{_fmt(cx + k * rx)} {_fmt(cy - ry)} {_fmt(cx + rx)} {_fmt(cy - k * ry)} {_fmt(cx + rx)} {_fmt(cy)}Z"
    )


def polygon(points):
    return "M" + "L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in points) + "Z"


# ---------------------------------------------------------------- text

def text(s, font, size, tracking=0.0, variations=None, features=None, adjust=None):
    """Shape `s` and return {'d', 'glyphs': [{'char','name','x','d','advance'}], 'width', 'bbox'}.

    tracking: extra space between letters in em. adjust: {index: px} extra space
    after glyph `index` (optical kerning by eye). variations: {'wght': 500, ...}.
    """
    path = resolve_font(font)
    tt, face = _load(path)
    upem = tt["head"].unitsPerEm
    hf = hb.Font(face)
    if variations:
        hf.set_variations(variations)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    feats = {"kern": True, "liga": False}
    feats.update(features or {})
    hb.shape(hf, buf, feats)
    gs = tt.getGlyphSet(location=variations) if variations and "fvar" in tt else tt.getGlyphSet()
    order = tt.getGlyphOrder()
    sc = size / upem
    x = 0.0
    out = []
    n = len(buf.glyph_infos)
    whole = pathops.Path()
    for i, (info, pos) in enumerate(zip(buf.glyph_infos, buf.glyph_positions)):
        name = order[info.codepoint]
        gx = x + pos.x_offset * sc
        gy = -pos.y_offset * sc
        p = pathops.Path()
        gs[name].draw(TransformPen(p.getPen(glyphSet=gs), (sc, 0, 0, -sc, gx, gy)))
        p.simplify()
        whole.addPath(p)
        adv = pos.x_advance * sc
        ch = s[info.cluster] if info.cluster < len(s) else ""
        out.append({"char": ch, "name": name, "x": round(gx, 3), "advance": round(adv, 3), "d": path_to_d(p)})
        x += adv
        if i < n - 1:
            x += tracking * size + (adjust or {}).get(i, 0)
    whole.simplify()
    d = path_to_d(whole)
    b = tuple(whole.bounds) if d else (0, 0, 0, 0)
    return {"d": d, "glyphs": out, "width": round(x, 3), "bbox": [round(v, 3) for v in b]}


# ---------------------------------------------------------------- svg

def svg(layers, viewbox=None, pad=0, title=None):
    """layers: list of (d, fill). viewbox: (x, y, w, h) or None for tight bbox + pad."""
    if viewbox is None:
        boxes = [bbox(d) for d, _ in layers if d]
        x0 = min(b[0] for b in boxes) - pad
        y0 = min(b[1] for b in boxes) - pad
        x1 = max(b[2] for b in boxes) + pad
        y1 = max(b[3] for b in boxes) + pad
        viewbox = (x0, y0, x1 - x0, y1 - y0)
    x, y, w, h = viewbox
    t = f"<title>{title}</title>" if title else ""
    body = "".join(f'<path fill="{fill}" d="{d}"/>' for d, fill in layers if d)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{_fmt(x)} {_fmt(y)} {_fmt(w)} {_fmt(h)}" '
        f'width="{_fmt(w)}" height="{_fmt(h)}" role="img">{t}{body}</svg>\n'
    )


def square_svg(layers, pad_ratio=0.0, title=None):
    """Monogram helper: square viewBox centred on the mark, pad_ratio of the side added around."""
    boxes = [bbox(d) for d, _ in layers if d]
    x0 = min(b[0] for b in boxes)
    y0 = min(b[1] for b in boxes)
    x1 = max(b[2] for b in boxes)
    y1 = max(b[3] for b in boxes)
    side = max(x1 - x0, y1 - y0)
    side_p = side * (1 + 2 * pad_ratio)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return svg(layers, (cx - side_p / 2, cy - side_p / 2, side_p, side_p), title=title)


def write(path, content):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)


# ---------------------------------------------------------------- cli

def _parse_kv(s, cast=float):
    out = {}
    for part in (s or "").split(","):
        if part.strip():
            k, v = part.split("=") if "=" in part else part.split(":")
            out[k.strip()] = cast(v)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fonts")
    t = sub.add_parser("text")
    t.add_argument("--font", required=True)
    t.add_argument("--text", required=True)
    t.add_argument("--size", type=float, default=100)
    t.add_argument("--tracking", type=float, default=0)
    t.add_argument("--var", default="")
    t.add_argument("--features", default="")
    t.add_argument("--adjust", default="", help="index:px,... extra space after glyph index")
    t.add_argument("--svg")
    t.add_argument("--fill", default=PALETTE["espresso"])
    t.add_argument("--pad", type=float, default=0)
    a = ap.parse_args()
    if a.cmd == "fonts":
        print(json.dumps(list_fonts(), indent=1))
        return
    adj = {int(k): v for k, v in _parse_kv(a.adjust).items()}
    feats = {k: bool(v) for k, v in _parse_kv(a.features, int).items()}
    r = text(a.text, a.font, a.size, a.tracking, _parse_kv(a.var) or None, feats, adj)
    if a.svg:
        write(a.svg, svg([(r["d"], a.fill)], pad=a.pad, title=a.text))
    r["metrics"] = font_metrics(a.font, a.size, _parse_kv(a.var) or None)
    for g in r["glyphs"]:
        g.pop("d")
    r.pop("d")
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
