#!/usr/bin/env python3
"""Final logo kit, step 4: the brand sheet (Greek, for the client).

  python3 brand_sheet.py      -> ../brand-sheet/brand-sheet.html   (then: node render_sheet.js -> .pdf, .png)

A4 landscape pages. Logos are inlined from ../svg (the delivered files, unchanged). Fonts: Noto Serif Display
(headings) and Manrope (text) from ../brand-sheet/fonts (copies of the site fonts, OFL), loaded with @font-face.
Contrast figures are computed here (WCAG relative luminance); CMYK is converted with the ISO Coated v2 (ECI)
profile when it is available, otherwise the stored values below (computed the same way) are used.
"""
import base64
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRATCH = os.environ.get('LOGO_SCRATCH', os.path.join(HERE, '.scratch'))
OUT = os.path.join(ROOT, 'brand-sheet')
SVG = os.path.join(ROOT, 'svg')
N = 'giorgos-keramidas'

ESP, BERRY, IVORY, ROSE, WHITE = '#2B2220', '#7A2E44', '#FAF6F1', '#D9A9A0', '#FFFFFF'
MUTED, LINE, TINT = '#6B5D57', '#E6DED5', '#F1ECE6'

# ---------------------------------------------------------------- colour facts

ICC_CANDIDATES = [
    '/usr/share/color/icc/ISOcoated_v2_eci.icc',
    os.path.join(SCRATCH, 'icc/x/usr/share/color/icc/ISOcoated_v2_eci.icc'),
]
CMYK_STORED = {  # sRGB -> ISO Coated v2 (ECI), relative colorimetric + black point compensation, rounded %
    ESP: (69, 69, 64, 74), BERRY: (29, 83, 40, 46), IVORY: (2, 3, 6, 0), ROSE: (13, 38, 31, 4), WHITE: (0, 0, 0, 0),
}


def cmyk(hexv):
    for p in ICC_CANDIDATES:
        if os.path.exists(p):
            from PIL import Image, ImageCms
            t = ImageCms.buildTransform(ImageCms.createProfile('sRGB'), ImageCms.getOpenProfile(p), 'RGB', 'CMYK',
                                        renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
                                        flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
            c = ImageCms.applyTransform(Image.new('RGB', (1, 1), hexv), t).getpixel((0, 0))
            v = tuple(round(x / 2.55) for x in c)
            if hexv == WHITE:
                v = (0, 0, 0, 0)
            assert v == CMYK_STORED[hexv], (hexv, v, CMYK_STORED[hexv])
            return v
    return CMYK_STORED[hexv]


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(h)
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def cr(a, b):
    """Greek decimal comma, one decimal: 14,4:1"""
    return f'{contrast(a, b):.1f}'.replace('.', ',') + ':1'


# ---------------------------------------------------------------- inline logos

def svg_text(name):
    return open(os.path.join(SVG, f'{N}-{name}.svg'), encoding='utf-8').read().strip()


def inline(name, style='', cls='', recolour=None, extra_attr=''):
    s = svg_text(name)
    s = re.sub(r' width="[^"]+" height="[^"]+"', '', s, count=1)
    if recolour:
        for a, b in recolour.items():
            s = s.replace(f'fill="{a}"', f'fill="{b}"')
    attrs = (f' class="{cls}"' if cls else '') + (f' style="{style}"' if style else '') + extra_attr
    return s.replace('<svg ', f'<svg{attrs} ', 1)


def paths(name):
    return re.findall(r'<path fill="(#[0-9A-F]{6})" d="([^"]+)"/>', svg_text(name))


def viewbox(name):
    return [float(v) for v in re.search(r'viewBox="([^"]+)"', svg_text(name)).group(1).split()]


def data_uri(path):
    return 'data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode()


# ---------------------------------------------------------------- diagrams

def f2(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def clear_space_diagram(name, box, unit, label, unit_label, side_top=None):
    """The logo (its ink box `box` = x0, y0, x1, y1) with the clear-space zone `unit` all round and a unit
    square on each side. side_top: top y of the left/right squares (the horizontal puts them beside the
    surname's capitals, so X reads as their height). -> inline SVG."""
    x0, y0, x1, y1 = box
    u = unit
    m = u * 0.55
    vx, vy, vw, vh = x0 - u - m, y0 - u - m, (x1 - x0) + 2 * (u + m), (y1 - y0) + 2 * (u + m)
    fs = u * 0.36
    sw = u * 0.018
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f2(vx)} {f2(vy)} {f2(vw)} {f2(vh)}" class="diagram" '
           f'role="img" aria-label="{label}">']
    out.append(f'<rect x="{f2(x0 - u)}" y="{f2(y0 - u)}" width="{f2(x1 - x0 + 2 * u)}" height="{f2(y1 - y0 + 2 * u)}" '
               f'fill="{TINT}" stroke="{MUTED}" stroke-width="{f2(sw)}" stroke-dasharray="{f2(u * .08)} {f2(u * .06)}"/>')
    out.append(f'<rect x="{f2(x0)}" y="{f2(y0)}" width="{f2(x1 - x0)}" height="{f2(y1 - y0)}" fill="{IVORY}" '
               f'stroke="{MUTED}" stroke-width="{f2(sw * .7)}"/>')
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sy_side = cy - u / 2 if side_top is None else side_top
    for sx, sy in ((cx - u / 2, y0 - u), (cx - u / 2, y1), (x0 - u, sy_side), (x1, sy_side)):
        out.append(f'<rect x="{f2(sx)}" y="{f2(sy)}" width="{f2(u)}" height="{f2(u)}" fill="none" stroke="{BERRY}" '
                   f'stroke-width="{f2(sw * 1.3)}"/>')
        out.append(f'<text x="{f2(sx + u / 2)}" y="{f2(sy + u / 2 + fs * .36)}" text-anchor="middle" font-size="{f2(fs)}" '
                   f'fill="{BERRY}" font-family="GK Sans" font-weight="600">{unit_label}</text>')
    for fill, d in paths(name):
        out.append(f'<path fill="{fill}" d="{d}"/>')
    out.append('</svg>')
    return ''.join(out)


# ---------------------------------------------------------------- page content

PAGES = 8


def page(n, eyebrow, body, cls=''):
    return f'''
<section class="page {cls}">
  <header class="ph"><span class="eyebrow">{n:02d} · {eyebrow}</span><span class="brandname">Giorgos Keramidas · Οδηγός λογοτύπου</span></header>
  {body}
  <footer class="pf"><span>Έκδοση 1.0 · Δεκέμβριος 2026</span><span>{n:02d} / {PAGES:02d}</span></footer>
</section>'''


def build():
    met = json.load(open(os.path.join(SCRATCH, 'metrics.json')))
    cap = met['cap']
    hb = viewbox('horizontal-colour')
    h_box = (hb[0], hb[1], hb[0] + hb[2], hb[1] + hb[3])
    ink = met['monogram_ink']
    fav = os.path.join(ROOT, 'favicon')
    soc = os.path.join(ROOT, 'social')

    idea = ('Τα αρχικά G και K στέκονται ελεύθερα, χωρίς κύκλο ή πλαίσιο, και τα δένει μία μόνο μπορντό πινελιά: '
            'ξεκινά μέσα στο άνοιγμα του G, περνά πίσω από τον κορμό του K και γίνεται το πόδι του. '
            'Ακουμπά απαλά, γεμίζει και κλείνει σε στρογγυλή μύτη, όπως ένα πινέλο μακιγιάζ που πατά και '
            'σηκώνεται· η ίδια πινελιά υπάρχει διακριτικά και στο K του επωνύμου.')

    # ---- 1 cover
    cover = f'''
<section class="page cover">
  <div class="cover-logo">{inline('stacked-colour', cls='logo-cover')}</div>
  <div class="cover-side">
    <span class="eyebrow on-dark">ΟΔΗΓΟΣ ΛΟΓΟΤΥΠΟΥ</span>
    <h1>Giorgos<br>Keramidas</h1>
    <p class="cover-kicker">Μόδα και πινέλα μακιγιάζ · Αθήνα</p>
    <div class="idea">
      <h3>Η ιδέα</h3>
      <p>{idea}</p>
    </div>
    <p class="cover-foot">Έκδοση 1.0 · Δεκέμβριος 2026<span>01 / {PAGES:02d}</span></p>
  </div>
</section>'''

    # ---- 2 lock-ups
    lockups = [
        ('horizontal', 'Οριζόντιο', 'Το βασικό λογότυπο. Κεφαλίδα του site σε υπολογιστή (περίπου 40 px ύψος), '
         'email, τιμολόγια, συσκευασίες.', 'w-h'),
        ('horizontal-compact', 'Οριζόντιο σύντομο', 'Μόνο το επώνυμο, για μικρό ύψος: κεφαλίδα στο κινητό '
         '(περίπου 20 px ύψος), μικρές ετικέτες.', 'w-c'),
        ('stacked', 'Κάθετο', 'Το μονόγραμμα πάνω από το όνομα. Για τετράγωνους ή κάθετους χώρους: κάρτες, '
         'σακούλες, εικόνα κοινοποίησης, βιτρίνα.', 'w-s'),
        ('monogram', 'Μονόγραμμα', 'Τα αρχικά με την πινελιά. Avatar στα social, σφραγίδα, ετικέτες πινέλων. '
         f'Κάτω από 48 px, το πλακίδιο: <span class="file">{N}-monogram-tile</span>.', 'w-m'),
    ]
    cards = ''.join(f'''
    <figure class="card">
      <div class="stage">{inline(k + '-colour', cls='lk ' + w)}</div>
      <figcaption><div class="cap-top"><h3>{t}</h3><span class="file">{N}-{k}-*.svg</span></div><p>{d}</p></figcaption>
    </figure>''' for k, t, d, w in lockups)
    p2 = page(2, 'ΕΚΔΟΧΕΣ', f'''
  <h2>Οι τέσσερις εκδοχές</h2>
  <p class="lead">Ένα σχέδιο σε τέσσερις διατάξεις. Διαλέξτε αυτή που ταιριάζει στον χώρο.</p>
  <div class="grid2">{cards}</div>''')

    # ---- 3 colourways
    ways = [
        ('colour', IVORY, 'Σε ανοιχτό φόντο', 'Εσπρέσο γράμματα, μπορντό πινελιά. Η βασική επιλογή, σε ιβουάρ ή λευκό.', 'line'),
        ('colour-on-dark', ESP, 'Σε σκούρο φόντο', 'Ιβουάρ γράμματα, πινελιά σε απαλό ροζ. Footer, σκούρες σελίδες και συσκευασίες.', 'dark'),
        ('mono-dark', WHITE, 'Ένα χρώμα, σκούρο', 'Όλο σε εσπρέσο. Εκτύπωση με ένα μελάνι, σφραγίδα, ανάγλυφο, χρυσοτυπία.', 'line'),
        ('mono-white', ESP, 'Ένα χρώμα, λευκό', 'Όλο σε λευκό. Σε σκούρο φόντο ή σε ήρεμο, σκούρο σημείο μιας φωτογραφίας.', 'dark'),
    ]
    panels = ''.join(f'''
    <figure class="way">
      <div class="swatchstage {c}" style="background:{bg}">{inline('stacked-' + k, cls='lk w-way')}</div>
      <figcaption><span class="file">-{k}</span><h3>{t}</h3><p>{d}</p></figcaption>
    </figure>''' for k, bg, t, d, c in ways)
    detail_vb = viewbox('monogram-mono-dark')
    # a close-up of the one-colour monogram where the stroke passes behind the K
    mono_d = ''.join(f'<path fill="{f}" d="{d}"/>' for f, d in paths('monogram-mono-dark'))
    zx, zy, zs = 60.0, -80.0, 60.0     # a close-up around the K stem, where the stroke passes behind it
    detail = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f2(v) for v in detail_vb)}" class="detail-full" '
              f'role="img" aria-label="Μονόχρωμο μονόγραμμα">{mono_d}'
              f'<rect x="{zx}" y="{zy}" width="{zs}" height="{zs}" fill="none" stroke="{BERRY}" stroke-width="1.6"/></svg>'
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{zx} {zy} {zs} {zs}" class="detail-zoom" role="img" '
              f'aria-label="Λεπτομέρεια">{mono_d}</svg>')
    p3 = page(3, 'ΧΡΩΜΑΤΙΚΕΣ ΕΚΔΟΧΕΣ', f'''
  <h2>Χρωματικές εκδοχές</h2>
  <p class="lead">Κάθε εκδοχή υπάρχει σε τέσσερις χρωματισμούς. Η κατάληξη στο όνομα του αρχείου λέει ποιος είναι.</p>
  <div class="grid4">{panels}</div>
  <div class="note-row">
    <div class="detail-wrap">{detail}</div>
    <p>Η πινελιά του μονογράμματος σταματά λίγο πριν από τον κορμό του K και συνεχίζει μετά: το λεπτό κενό δείχνει
    ότι περνά από πίσω. <strong>Στις μονόχρωμες εκδοχές</strong> αυτό το κενό κρατά την πινελιά χωριστά από το K·
    είναι μέρος του σχεδίου, μην το γεμίζετε. Στο επώνυμο, το πόδι του K είναι ενωμένο με το γράμμα.</p>
  </div>''')

    # ---- 4 clear space + minimum size
    h_diag = clear_space_diagram('horizontal-colour', h_box, cap, 'Ελεύθερος χώρος, οριζόντιο', 'X', side_top=-cap)
    m_box = tuple(ink)
    m_diag = clear_space_diagram('monogram-colour', m_box, (ink[2] - ink[0]) / 4, 'Ελεύθερος χώρος, μονόγραμμα', '¼')
    mins = [
        ('Οριζόντιο', 'horizontal-colour', '40mm', '160 px', '40 mm'),
        ('Οριζόντιο σύντομο', 'horizontal-compact-colour', '25mm', '100 px', '25 mm'),
        ('Κάθετο', 'stacked-colour', '40mm', '160 px', '40 mm'),
        ('Μονόγραμμα', 'monogram-colour', f'{12 * 162.03 / 147.3:.2f}mm', '48 px', '12 mm'),
    ]
    min_rows = ''.join(f'''
      <tr><th>{t}</th><td class="minimg">{inline(k, style=f'width:{w};height:auto')}</td><td class="num">{px}</td><td class="num">{mm}</td></tr>'''
                       for t, k, w, px, mm in mins)
    tile_row = (f'<tr><th>Πλακίδιο<br><span class="file">-monogram-tile</span></th><td class="minimg">'
                f'{inline("monogram-tile", style="width:32px;height:32px")}'
                f'{inline("monogram-tile", style="width:16px;height:16px;margin-left:10px")}</td>'
                f'<td class="num" colspan="2">16–48 px</td></tr>')
    p4 = page(4, 'ΧΩΡΟΣ ΚΑΙ ΜΕΓΕΘΟΣ', f'''
  <h2>Ελεύθερος χώρος και ελάχιστο μέγεθος</h2>
  <div class="cols-space">
    <div>
      <p class="lead small">Γύρω από το λογότυπο αφήνουμε κενό χώρο: εκεί δεν μπαίνει κείμενο, εικόνα ή η άκρη της σελίδας.</p>
      <figure class="diag">{h_diag}<figcaption><strong>Οριζόντιο, σύντομο, κάθετο:</strong> X = το ύψος των κεφαλαίων
      του KERAMIDAS, σε κάθε πλευρά.</figcaption></figure>
      <figure class="diag diag-m">{m_diag}<figcaption><strong>Μονόγραμμα:</strong> το ¼ του πλάτους του, σε κάθε
      πλευρά.</figcaption></figure>
    </div>
    <div>
      <h3 class="tight">Ελάχιστο πλάτος</h3>
      <table class="mins">
        <thead><tr><th></th><th>σε πραγματικό μέγεθος</th><th class="num">οθόνη</th><th class="num">εκτύπωση</th></tr></thead>
        <tbody>{min_rows}{tile_row}</tbody>
      </table>
      <p class="small muted">Το μονόγραμμα μετριέται στα γράμματα GK. Σε μικρότερο μέγεθος το GIORGOS δεν διαβάζεται
      και το λεπτό κενό της πινελιάς κλείνει. Για χρυσοτυπία ή ανάγλυφο, μονόγραμμα από 20 mm και δοκίμιο από το τυπογραφείο.</p>
    </div>
  </div>''')

    # ---- 5 colours
    cols = [
        ('Εσπρέσο', 'Espresso', ESP, 'Τα γράμματα του λογοτύπου σε ανοιχτό φόντο, τα κείμενα, το σκούρο φόντο.',
         f'{cr(ESP, IVORY)} σε ιβουάρ', 'dark'),
        ('Μπορντό', 'Berry', BERRY, 'Η πινελιά σε ανοιχτό φόντο, ποτέ σε σκούρο. Στο site, μόνο το κύριο κουμπί.',
         f'{cr(BERRY, IVORY)} σε ιβουάρ<br>{cr(BERRY, ESP)} σε εσπρέσο', 'dark'),
        ('Ιβουάρ', 'Ivory', IVORY, 'Το φόντο των σελίδων. Τα γράμματα του λογοτύπου σε σκούρο φόντο.',
         f'{cr(IVORY, ESP)} σε εσπρέσο', 'light'),
        ('Απαλό ροζ', 'Dusty rose', ROSE, 'Η πινελιά σε σκούρο φόντο. Ποτέ για κείμενο ή για την πινελιά σε ιβουάρ.',
         f'{cr(ROSE, ESP)} σε εσπρέσο<br>{cr(ROSE, IVORY)} σε ιβουάρ', 'light'),
        ('Λευκό', 'White', WHITE, 'Μόνο στο μονόχρωμο λευκό.', f'{cr(WHITE, ESP)} σε εσπρέσο', 'light'),
    ]
    sw = ''
    for el, en, hx, role, con, tone in cols:
        c, m, y, k = cmyk(hx)
        r, g, b = rgb(hx)
        sw += f'''
    <figure class="sw">
      <div class="chip {tone}" style="background:{hx}"><span>{el}</span><em>{en}</em></div>
      <dl>
        <dt>HEX</dt><dd>{hx}</dd>
        <dt>RGB</dt><dd>{r} · {g} · {b}</dd>
        <dt>CMYK</dt><dd>{c} · {m} · {y} · {k}<small>{'το λευκό του χαρτιού' if hx == WHITE else 'κατά προσέγγιση'}</small></dd>
        <dt>Αντίθεση</dt><dd>{con}</dd>
      </dl>
      <p>{role}</p>
    </figure>'''
    p5 = page(5, 'ΧΡΩΜΑΤΑ', f'''
  <h2>Χρώματα</h2>
  <p class="lead">Δύο ζευγάρια: εσπρέσο με μπορντό σε ανοιχτό φόντο, ιβουάρ με απαλό ροζ σε σκούρο.</p>
  <div class="swatches">{sw}</div>
  <div class="pairs">
    <div class="pair" style="background:{IVORY}">{inline('horizontal-colour', cls='lk w-pair')}<span>Εσπρέσο + μπορντό</span></div>
    <div class="pair" style="background:{ESP};color:{IVORY}">{inline('horizontal-colour-on-dark', cls='lk w-pair')}<span>Ιβουάρ + απαλό ροζ</span></div>
  </div>
  <p class="small muted foot-note">Τα CMYK είναι κατά προσέγγιση, για χαρτί κουσέ (προφίλ ISO Coated v2). Πριν από
  κάθε εκτύπωση ζητήστε δοκίμιο από το τυπογραφείο. Η αντίθεση δείχνει πόσο καθαρά ξεχωρίζει ένα χρώμα από το φόντο:
  από 4,5:1 και πάνω ένα κείμενο διαβάζεται άνετα.</p>''')

    # ---- 6 typography
    p6 = page(6, 'ΤΥΠΟΓΡΑΦΙΑ', f'''
  <h2>Τυπογραφία</h2>
  <p class="lead">Μία γραμματοσειρά μέσα στο λογότυπο, δύο στο site.</p>
  <div class="grid3 type">
    <figure>
      <span class="eyebrow">ΜΟΝΟ ΣΤΟ ΛΟΓΟΤΥΠΟ</span>
      <h3>Ysabeau Office</h3>
      <div class="spec spec-logo">{inline('horizontal-compact-colour', cls='lk')}</div>
      <p>Τα γράμματα του λογοτύπου είναι ήδη σχήματα, όχι κείμενο: τα αρχεία δεν χρειάζονται τη γραμματοσειρά.
      Το K είναι σχεδιασμένο ξεχωριστά, με την πινελιά. Μην ξαναγράφετε το λογότυπο.</p>
    </figure>
    <figure>
      <span class="eyebrow">ΤΙΤΛΟΙ ΣΤΟ SITE</span>
      <h3>Noto Serif Display</h3>
      <div class="spec serif"><span class="big">Αα Bb</span><span class="line">Η νέα συλλογή</span><span class="line it">Πινέλα μακιγιάζ</span>
      <span class="abc">ΑΒΓΔΕΖΗΘ αβγδεζηθ ABCDEFG abcdefg 0123</span></div>
      <p>Για τίτλους και μεγάλα κείμενα, σε κανονικό βάρος. Κομψή και ήρεμη, ταιριάζει με το λογότυπο.</p>
    </figure>
    <figure>
      <span class="eyebrow">ΚΕΙΜΕΝΑ, ΜΕΝΟΥ, ΚΟΥΜΠΙΑ</span>
      <h3>Manrope</h3>
      <div class="spec sans"><span class="big">Αα Bb</span><span class="line">Δωρεάν αποστολή στην Ελλάδα για αγορές από 50 €.</span>
      <span class="abc">ΑΒΓΔΕΖΗΘ αβγδεζηθ ABCDEFG abcdefg 0123</span>
      <span class="btn">ΠΡΟΣΘΗΚΗ ΣΤΟ ΚΑΛΑΘΙ</span></div>
      <p>Για όλα τα υπόλοιπα: κείμενα, τιμές, μενού, κουμπιά. Καθαρή και ευανάγνωστη σε μικρά μεγέθη.</p>
    </figure>
  </div>
  <p class="small muted foot-note">Και οι τρεις κυκλοφορούν με την άδεια SIL Open Font License (OFL): είναι δωρεάν, ακόμη
  και για εμπορική χρήση.</p>''')

    # ---- 7 icons + social
    f16, f32, f48 = (data_uri(os.path.join(fav, f'favicon-{s}.png')) for s in (16, 32, 48))
    apple = data_uri(os.path.join(fav, 'apple-touch-icon.png'))
    av = data_uri(os.path.join(soc, 'avatar-1080.png'))
    avd = data_uri(os.path.join(soc, 'avatar-dark-1080.png'))
    og = data_uri(os.path.join(soc, 'og-image-1200x630.png'))
    p7 = page(7, 'ΕΙΚΟΝΙΔΙΑ', f'''
  <h2>Εικονίδια και social</h2>
  <div class="icons">
    <figure class="ic-fav">
      <div class="favrow">
        <div class="favreal"><span><img src="{f16}" width="16" height="16" alt="">16 px</span><span><img src="{f32}" width="32" height="32" alt="">32 px</span><span><img src="{f48}" width="48" height="48" alt="">48 px</span></div>
        <div class="favbig"><span><img src="{f16}" style="width:128px;height:128px" alt="">16 px × 8</span><span><img src="{f32}" style="width:128px;height:128px" alt="">32 px × 4</span></div>
        <div class="tab"><span class="tabicon"><img src="{f16}" width="16" height="16" alt=""></span><span>Giorgos Keramidas</span></div>
        <div class="tab tab-dark"><span class="tabicon">{inline('monogram-tile-dark', style='width:16px;height:16px')}</span><span>Giorgos Keramidas</span></div>
      </div>
      <figcaption><h3>Favicon</h3><p>Το πλακίδιο: τα ίδια γράμματα πιο γεμάτα, φτιαγμένα για 16–48 px. Εδώ σε πραγματικό
      μέγεθος 16, 32 και 48 px και σε μεγέθυνση. Με το favicon.svg, σε σκούρο θέμα του browser το πλακίδιο γίνεται ανοιχτό.</p></figcaption>
    </figure>
    <figure class="ic-app">
      <img src="{apple}" class="appicon" alt="">
      <figcaption><h3>Εικονίδιο εφαρμογής</h3><p>Όταν κάποιος προσθέτει το site στην αρχική οθόνη του κινητού.</p></figcaption>
    </figure>
    <figure class="ic-av">
      <div class="avs"><img src="{av}" alt=""><img src="{avd}" alt=""></div>
      <figcaption><h3>Avatar</h3><p>Instagram, Facebook, TikTok. Το μονόγραμμα χωράει άνετα στον κύκλο.</p></figcaption>
    </figure>
    <figure class="ic-og">
      <img src="{og}" class="og" alt="">
      <figcaption><h3>Εικόνα κοινοποίησης</h3><p>Εμφανίζεται όταν στέλνετε τον σύνδεσμο του site. Το λογότυπο
      χωράει και όταν η εικόνα κόβεται τετράγωνη.</p></figcaption>
    </figure>
  </div>''')

    # ---- 8 do / don't
    hz = lambda **kw: inline('horizontal-colour', **kw)
    mg = lambda **kw: inline('monogram-colour', **kw)
    mono_paths = paths('monogram-colour')
    mvb = viewbox('monogram-colour')
    split = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f2(v) for v in mvb)}" class="dz-m">'
             f'<path fill="{mono_paths[0][0]}" d="{mono_paths[0][1]}"/>'
             f'<path fill="{mono_paths[1][0]}" d="{mono_paths[1][1]}" transform="translate(26 4)"/></svg>')
    fx = mg(cls='dz-m', style='filter:drop-shadow(5px 7px 5px rgba(43,34,32,.45))').replace(
        '<path ', '<path stroke="#C6A76E" stroke-width="2.2" ')
    busy = ('<svg class="busybg" viewBox="0 0 300 180" preserveAspectRatio="none" aria-hidden="true">'
            '<filter id="bz"><feTurbulence type="turbulence" baseFrequency="0.02 0.045" numOctaves="5" seed="11"/>'
            '<feColorMatrix values="1.7 0.3 0 0 -0.05  0.9 0.9 0 0 -0.15  0.4 0.5 0.9 0 -0.2  0 0 0 0 1"/></filter>'
            '<rect width="300" height="180" filter="url(#bz)"/></svg>')
    donts = [
        (hz(cls='dz-h', style='width:150px;transform:scale(1.4,0.72)'), 'Μην το τεντώνετε ή το στενεύετε.'),
        (hz(cls='dz-h', style='transform:rotate(-12deg)'), 'Μην το περιστρέφετε.'),
        (hz(cls='dz-h', recolour={BERRY: '#2F8F83'}), 'Μην αλλάζετε το χρώμα της πινελιάς έξω από τις εγκεκριμένες εκδοχές.'),
        ('<div class="fontfake"><small>GIORGOS</small>KERAMIDAS</div>', 'Μην το ξαναγράφετε με γραμματοσειρά.'),
        (split, 'Μη χωρίζετε την πινελιά από το K.'),
        (fx, 'Μην προσθέτετε σκιές, περιγράμματα ή εφέ.'),
        (busy + hz(cls='dz-h onbusy'), 'Μη βάζετε το έγχρωμο λογότυπο σε φωτογραφία με πολλές λεπτομέρειες.'),
        ('<div class="crowd">' + hz(cls='dz-h') + '<span>ΝΕΑ ΣΥΛΛΟΓΗ · −20%</span></div>',
         'Μην το στριμώχνετε· κρατήστε τον ελεύθερο χώρο.'),
    ]
    dz = ''.join(f'''
    <figure class="dont"><div class="dstage">{v}</div><figcaption><span class="no">ΟΧΙ</span>{t}</figcaption></figure>'''
                 for v, t in donts)
    p8 = page(8, 'ΣΩΣΤΑ ΚΑΙ ΛΑΘΗ', f'''
  <h2>Σωστά και λάθη</h2>
  <p class="lead"><span class="yes">ΝΑΙ</span> Πάντα τα έτοιμα αρχεία, όπως είναι, σε ήρεμο φόντο και με τον ελεύθερο
  χώρο τους. SVG για το site, PNG όπου δεν γίνεται SVG.</p>
  <div class="grid-dont">{dz}</div>''')

    html = f'''<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<title>Giorgos Keramidas · Οδηγός λογοτύπου</title>
<style>
@font-face {{ font-family: "GK Serif"; src: url("fonts/NotoSerifDisplay--wdth-wght.ttf") format("truetype");
  font-weight: 100 900; font-stretch: 62.5% 100%; font-style: normal; }}
@font-face {{ font-family: "GK Sans"; src: url("fonts/Manrope--wght.ttf") format("truetype"); font-weight: 200 800; }}
@page {{ size: A4 landscape; margin: 0; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
body {{ font-family: "GK Sans", system-ui, sans-serif; color: {ESP}; font-size: 12.5px; line-height: 1.55;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; font-variant-numeric: lining-nums; }}
@media screen {{ body {{ background: #E9E3DC; padding: 16px; }} .page {{ margin: 0 auto 16px; }} .page:last-child {{ margin-bottom: 0; }} }}
.page {{ width: 297mm; height: 210mm; background: {IVORY}; position: relative; overflow: hidden;
  padding: 40px 56px 0; break-after: page; page-break-after: always; display: flex; flex-direction: column; }}
.page:last-child {{ break-after: auto; page-break-after: auto; }}
.ph {{ display: flex; justify-content: space-between; align-items: baseline; padding-bottom: 12px; border-bottom: 1px solid {LINE}; }}
.pf {{ position: absolute; left: 56px; right: 56px; bottom: 24px; display: flex; justify-content: space-between;
  font-size: 10px; letter-spacing: .08em; color: {MUTED}; border-top: 1px solid {LINE}; padding-top: 10px; }}
.eyebrow {{ font-weight: 600; font-size: 10.5px; letter-spacing: .16em; text-transform: uppercase; color: {BERRY}; }}
.brandname {{ font-size: 10.5px; letter-spacing: .06em; color: {MUTED}; }}
h1, h2, h3 {{ font-family: "GK Serif", Georgia, serif; font-weight: 400; margin: 0; }}
h2 {{ font-size: 36px; line-height: 1.1; letter-spacing: -.005em; margin: 26px 0 8px; }}
h3 {{ font-size: 18px; line-height: 1.2; margin-bottom: 4px; }}
h3.tight {{ margin: 0 0 10px; }}
p {{ margin: 0; }}
.lead {{ font-size: 14px; color: {MUTED}; max-width: 640px; margin-bottom: 22px; }}
.lead.small {{ font-size: 13px; margin-bottom: 10px; }}
.small {{ font-size: 11px; line-height: 1.5; }}
.muted {{ color: {MUTED}; }}
.file {{ font-family: "GK Sans", system-ui, sans-serif; font-size: 10.5px; letter-spacing: .02em; color: {MUTED}; font-weight: 500; }}
figure {{ margin: 0; }}
svg.lk {{ display: block; height: auto; }}

/* cover */
.cover {{ flex-direction: row; padding: 0; }}
.cover-logo {{ flex: 1 1 62%; display: flex; align-items: center; justify-content: center; }}
.logo-cover {{ width: 400px; height: auto; display: block; }}
.cover-side {{ flex: 0 0 38%; background: {ESP}; color: {IVORY}; padding: 56px 48px 28px; display: flex; flex-direction: column; }}
.eyebrow.on-dark {{ color: {ROSE}; }}
.cover h1 {{ font-size: 50px; line-height: 1.04; margin: 22px 0 12px; letter-spacing: -.005em; }}
.cover-kicker {{ color: {ROSE}; font-size: 13px; letter-spacing: .04em; }}
.idea {{ margin-top: auto; padding-top: 22px; border-top: 1px solid rgba(250,246,241,.18); }}
.idea h3 {{ font-size: 18px; margin-bottom: 8px; }}
.idea p {{ font-size: 12.5px; line-height: 1.62; color: #E9E1D9; }}
.cover-foot {{ margin-top: 26px; font-size: 10px; letter-spacing: .08em; color: #BFB3AA; display: flex; justify-content: space-between; }}

/* lock-ups */
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 18px 22px; }}
.card {{ display: flex; flex-direction: column; }}
.stage {{ height: 168px; background: #FFFDFA; border: 1px solid {LINE}; border-radius: 10px; display: flex; align-items: center; justify-content: center; }}
.cap-top {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-top: 12px; }}
.card p {{ margin-top: 4px; max-width: 460px; }}
.w-h {{ width: 300px; }} .w-c {{ width: 280px; }} .w-s {{ width: 230px; }} .w-m {{ width: 150px; }}

/* colourways */
.grid4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }}
.swatchstage {{ height: 196px; border-radius: 10px; display: flex; align-items: center; justify-content: center; }}
.swatchstage.line {{ border: 1px solid {LINE}; }}
.w-way {{ width: 170px; }}
.way figcaption {{ padding-top: 12px; }}
.way h3 {{ font-size: 17px; margin: 2px 0 4px; }}
.note-row {{ display: grid; grid-template-columns: 270px 1fr; gap: 26px; align-items: center; margin-top: 22px;
  padding-top: 16px; border-top: 1px solid {LINE}; max-width: 900px; }}
.detail-wrap {{ background: {WHITE}; border: 1px solid {LINE}; border-radius: 10px; height: 136px; display: flex; align-items: center;
  justify-content: center; gap: 20px; overflow: hidden; }}
svg.detail-full {{ width: 104px; height: auto; display: block; }}
svg.detail-zoom {{ width: 112px; height: 112px; display: block; border: 1px solid {BERRY}; }}

/* clear space */
.cols-space {{ display: grid; grid-template-columns: 1.05fr 1fr; gap: 40px; }}
.diag {{ margin-top: 8px; }}
.diag svg {{ display: block; width: 100%; height: auto; max-height: 160px; }}
.diag-m svg {{ max-height: 190px; width: auto; }}
.diag figcaption {{ margin-top: 6px; font-size: 12px; }}
table.mins {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
table.mins th, table.mins td {{ text-align: left; padding: 9px 8px 9px 0; border-bottom: 1px solid {LINE}; vertical-align: middle; font-weight: 400; }}
table.mins thead th {{ font-size: 10px; letter-spacing: .12em; text-transform: uppercase; color: {MUTED}; font-weight: 600; padding-top: 0; }}
table.mins tbody th {{ font-family: "GK Serif", Georgia, serif; font-size: 15px; width: 150px; }}
table.mins td.num {{ text-align: right; white-space: nowrap; font-weight: 600; }}
table.mins .minimg {{ height: 58px; }}
table.mins .minimg svg {{ display: inline-block; vertical-align: middle; }}
table.mins + p {{ margin-top: 12px; }}

/* colours */
.swatches {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 16px; }}
.chip {{ height: 150px; border-radius: 10px; padding: 14px 14px; display: flex; flex-direction: column; justify-content: flex-end; }}
.chip span {{ font-family: "GK Serif", Georgia, serif; font-size: 20px; line-height: 1.1; }}
.chip em {{ font-style: normal; font-size: 10.5px; letter-spacing: .08em; margin-top: 2px; }}
.chip.dark {{ color: {IVORY}; }} .chip.light {{ color: {ESP}; border: 1px solid {LINE}; }}
.sw dl {{ display: grid; grid-template-columns: 62px 1fr; gap: 4px 6px; margin: 12px 0 10px; font-size: 11.5px; }}
.sw dt {{ color: {MUTED}; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; padding-top: 1px; }}
.sw dd {{ margin: 0; font-weight: 600; }}
.sw dd small {{ display: block; font-weight: 400; color: {MUTED}; font-size: 10px; }}
.sw p {{ font-size: 11.5px; border-top: 1px solid {LINE}; padding-top: 8px; }}
.foot-note {{ margin-top: 18px; max-width: 820px; }}
.pairs {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }}
.pair {{ height: 92px; border-radius: 10px; border: 1px solid {LINE}; display: flex; align-items: center; justify-content: space-between; padding: 0 26px; }}
.pair span {{ font-size: 10.5px; letter-spacing: .12em; text-transform: uppercase; font-weight: 600; }}
.w-pair {{ width: 230px; }}

/* typography */
.grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px; }}
.type figure {{ border-top: 1px solid {LINE}; padding-top: 14px; }}
.type h3 {{ font-size: 24px; margin: 6px 0 12px; }}
.spec {{ height: 250px; background: #FFFDFA; border: 1px solid {LINE}; border-radius: 10px; padding: 18px; margin-bottom: 12px;
  display: flex; flex-direction: column; justify-content: center; gap: 6px; overflow: hidden; }}
.spec-logo {{ align-items: center; }} .spec-logo svg {{ width: 270px; }}
.spec .big {{ font-size: 56px; line-height: 1; }}
.serif {{ font-family: "GK Serif", Georgia, serif; }} .serif .line {{ font-size: 20px; }} .serif .it {{ color: {MUTED}; }}
.sans .big {{ font-weight: 500; }} .sans .line {{ font-size: 13px; }}
.abc {{ font-size: 12px; color: {MUTED}; letter-spacing: .02em; margin-top: 6px; }}
.btn {{ align-self: flex-start; background: {BERRY}; color: #FFFFFF; font-weight: 600; font-size: 10.5px; letter-spacing: .12em;
  text-transform: uppercase; padding: 9px 16px; border-radius: 6px; margin-top: 6px; }}

/* icons */
.icons {{ display: grid; grid-template-columns: 1.35fr 0.8fr 1fr; grid-template-rows: auto auto; gap: 22px 34px; margin-top: 6px; }}
.icons figure {{ border-top: 1px solid {LINE}; padding-top: 14px; }}
.icons figcaption {{ margin-top: 10px; }}
.ic-fav {{ grid-row: 1 / span 2; }}
.favrow {{ display: grid; grid-template-columns: 1fr; gap: 14px; }}
.favreal {{ display: flex; gap: 22px; align-items: flex-end; padding: 14px 16px; background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px; }}
.favreal img {{ display: block; margin-bottom: 6px; }}
.favreal span, .favbig span {{ display: flex; flex-direction: column; align-items: flex-start; font-size: 10px; color: {MUTED}; letter-spacing: .04em; }}
.favbig img {{ margin-bottom: 6px; }}
.favbig {{ display: flex; gap: 16px; }}
.favbig img {{ image-rendering: pixelated; display: block; border-radius: 0; }}
.tab {{ display: inline-flex; align-items: center; gap: 10px; background: #FFFFFF; border: 1px solid {LINE}; border-radius: 10px 10px 0 0;
  padding: 9px 16px; font-size: 12px; width: 260px; }}
.tab-dark {{ background: #35363A; color: #E8EAED; border-color: #35363A; }}
.tabicon {{ display: inline-flex; width: 16px; height: 16px; }} .tabicon svg {{ display: block; }}
.appicon {{ width: 150px; height: 150px; border-radius: 34px; display: block; }}
.avs {{ display: flex; gap: 16px; }} .avs img {{ width: 150px; height: 150px; border-radius: 50%; display: block; border: 1px solid {LINE}; }}
.ic-og {{ grid-column: 2 / span 2; display: grid; grid-template-columns: 380px 1fr; gap: 22px; align-items: center; }}
.ic-og figcaption {{ margin-top: 0; }}
.og {{ width: 380px; display: block; border: 1px solid {LINE}; border-radius: 8px; }}

/* do / don't */
.yes, .no {{ display: inline-block; font-weight: 700; font-size: 10px; letter-spacing: .14em; text-transform: uppercase;
  padding: 3px 8px; border-radius: 4px; margin-right: 8px; vertical-align: 1px; }}
.yes {{ background: {ESP}; color: {IVORY}; }}
.no {{ background: {BERRY}; color: #FFFFFF; }}
.grid-dont {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px 18px; }}
.dstage {{ height: 150px; background: #FFFDFA; border: 1px solid {LINE}; border-radius: 10px; display: flex; align-items: center;
  justify-content: center; position: relative; overflow: hidden; }}
.dont figcaption {{ padding-top: 10px; font-size: 12px; line-height: 1.45; }}
.dz-h {{ width: 190px; }}
.dz-m {{ width: 120px; height: auto; display: block; overflow: visible; }}
.fontfake {{ font-family: "GK Serif", Georgia, serif; font-size: 26px; letter-spacing: .12em; text-align: center; line-height: 1.1; }}
.fontfake small {{ display: block; font-size: 11px; letter-spacing: .4em; }}
.busybg {{ position: absolute; inset: 0; width: 100%; height: 100%; }}
.onbusy {{ position: relative; }}
.crowd {{ position: relative; width: 100%; height: 100%; display: flex; align-items: flex-start; justify-content: flex-start; padding: 6px 0 0 6px; }}
.crowd span {{ position: absolute; left: 10px; top: 40px; font-weight: 700; font-size: 15px; letter-spacing: .06em; color: {BERRY}; }}
</style>
</head>
<body>
{cover}
{p2}
{p3}
{p4}
{p5}
{p6}
{p7}
{p8}
</body>
</html>
'''
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'brand-sheet.html'), 'w', encoding='utf-8') as fh:
        fh.write(html)
    print('brand-sheet.html written; contrast', {k: cr(a, b) for k, (a, b) in {
        'espresso/ivory': (ESP, IVORY), 'berry/ivory': (BERRY, IVORY), 'rose/espresso': (ROSE, ESP),
        'rose/ivory': (ROSE, IVORY), 'white/espresso': (WHITE, ESP)}.items()})


if __name__ == '__main__':
    build()
