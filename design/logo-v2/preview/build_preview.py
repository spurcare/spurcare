#!/usr/bin/env python3
"""Build the logo-concept presentation from concepts/<key>/.

  python3 build_preview.py assets            # colour variants -> preview/assets/<key>/
  python3 build_preview.py local             # preview/index.html (self-contained) + one HTML per board
  python3 build_preview.py canvas urls.json  # Design-canvas files under $CANVAS_ROOT/project/

urls.json maps "assets/<key>/<file>.svg" to the uploaded "/_blob/<id>" url.
"""
import base64
import datetime
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CONCEPTS = os.environ.get("GK_CONCEPTS", os.path.join(ROOT, "concepts"))
KEYS = os.environ.get("GK_KEYS", "c1-maison,c2-agkalia,c3-pinelia,c4-koini-grammi").split(",")
CANVAS_ROOT = os.environ.get("CANVAS_ROOT", "/tmp/claude-0/s/756132378163/scratchpad/logo-v2/canvas")
OUT = os.environ.get("GK_PREVIEW_OUT", HERE)  # where assets/, boards/, index.html and heights.json go
ROUND = os.environ.get("GK_ROUND", "1")
if ROUND == "2":
    CONCEPTS = os.environ.get("GK_CONCEPTS", os.path.join(ROOT, "concepts-r2"))
    KEYS = os.environ.get("GK_KEYS", "a1-kyklos,a2-gonia,a3-glypti,p1-sfragida,p2-eleftheri,p3-silouetta").split(",")
    GROUPS = [("Αγκαλιά", [k for k in KEYS if k.startswith("a")]), ("Πινελιά", [k for k in KEYS if k.startswith("p")])]
    TITLE = "Λογότυπο, 2ος γύρος: 3 + 3 εναλλακτικές"
    CANVAS_TITLE = "Keramidas logo, round 2"
else:
    GROUPS = [("", KEYS)]
    TITLE = "Λογότυπο: 4 προτάσεις"
    CANVAS_TITLE = "Keramidas logo concepts"


def label(key):
    """Client-facing label of a board: 'Πρόταση 2' (round 1) or 'Αγκαλιά 2' (round 2)."""
    for g, ks in GROUPS:
        if key in ks:
            return f"{g} {ks.index(key) + 1}" if g else f"Πρόταση {KEYS.index(key) + 1}"
    return key


def short_name(key):
    """The alternative's own name without the direction prefix ('Αγκαλιά · Κύκλος' -> 'Κύκλος')."""
    n = concept_meta(key).get("name", key)
    return n.split("·", 1)[1].strip() if "·" in n else n

ESP, IVORY, GOLD, BERRY, ROSE, TAUPE = "#2B2220", "#FAF6F1", "#C6A76E", "#7A2E44", "#D9A9A0", "#D8CEC4"
MUTED = "#6B5D57"


def swap(svg, mapping):
    for a, b in mapping.items():
        svg = re.sub(re.escape(a), b, svg, flags=re.I)
    return svg


def inverse(svg):  # for espresso backgrounds
    return swap(swap(svg, {ESP: "#__IV__", BERRY: ROSE}), {"#__IV__": IVORY})


def foil(svg):  # gold foil on an espresso box
    return swap(svg, {ESP: GOLD, BERRY: GOLD})


# ------------------------------------------------------------------ assets

VARIANTS = ["primary-latin", "primary-greek", "primary-latin-header", "primary-greek-header",
            "header-compact-latin", "header-compact-greek",
            "primary-latin-header-small", "primary-greek-header-small",
            "monogram-latin", "monogram-greek", "monogram-latin-small", "monogram-greek-small",
            "monogram-latin-small-dark", "monogram-greek-small-dark",
            "monogram-latin-32", "monogram-greek-32",
            "stacked-latin", "stacked-greek"]


def build_assets():
    for key in KEYS:
        src = os.path.join(CONCEPTS, key)
        out = os.path.join(OUT, "assets", key)
        os.makedirs(out, exist_ok=True)
        for v in VARIANTS:
            p = os.path.join(src, v + ".svg")
            if not os.path.exists(p):
                continue
            svg = open(p, encoding="utf-8").read()
            for suffix, fn in (("", lambda s: s), ("-inv", inverse), ("-foil", foil)):
                with open(os.path.join(out, f"{v}{suffix}.svg"), "w", encoding="utf-8") as fh:
                    fh.write(fn(svg))
        print(key, sorted(os.listdir(out)))


# ------------------------------------------------------------------ boards

# Short client-facing idea lines (1-2 sentences, as the brief asks). The designers'
# longer explanations stay in each concept.json.
IDEA_SHORT = {
    "c1-maison": "Το ψηλό Κ του επωνύμου περνά μέσα από το αρχικό του ονόματος, μία φορά από πάνω και μία από κάτω, σαν βελονιά. Κλασικά, αραιά κεφαλαία με λεπτές και χοντρές γραμμές, όπως στις ετικέτες των οίκων μόδας.",
    "c2-agkalia": "Το πρώτο γράμμα αγκαλιάζει το Κ: ο κύκλος του G ή η γωνία του Γ το κρατά μέσα του, και το χέρι του Κ βγαίνει από το άνοιγμα. Γραμμή σταθερού πάχους, καθαρή από το favicon μέχρι την ταμπέλα.",
    "c3-pinelia": "Τα αρχικά είναι κομμένα μέσα σε μια μπορντό σφραγίδα και δένουν μεταξύ τους, γιατί η γραμμή του πρώτου γράμματος απλώνεται ως το Κ. Το πόδι του Κ είναι μια πινελιά με στρογγυλή μύτη, σαν την άκρη πινέλου μακιγιάζ.",
    "c4-koini-grammi": "Τα δύο αρχικά μοιράζονται μία κάθετη γραμμή, σαν τη ραφή που ενώνει δύο κομμάτια ενός ρούχου. Στο ελληνικό λογότυπο η ίδια γραμμή ψηλώνει και γίνεται το Γ του ΓΙΩΡΓΟΣ.",
    # round 2
    "a1-kyklos": "Ο κύκλος του G κρατά μέσα του ένα ολόκληρο Κ, και η μπάρα του G μπαίνει ανάμεσα στα ανοιχτά χέρια του Κ. Στο ελληνικό το Γ παίρνει τον στρογγυλό ώμο του ίδιου κύκλου, ώστε GK και ΓΚ να μοιάζουν σαν αδέλφια.",
    "a2-gonia": "Το Γ είναι μια καθαρή ορθή γωνία, σαν τη γραμμή του ώμου σε ένα καλοραμμένο σακάκι, που απλώνεται πάνω από το Κ και το κρατά. Στο λατινικό η ίδια γωνία κλείνει από κάτω και γίνεται G.",
    "a3-glypti": "Ένα βαρύ, γλυπτό G (ή Γ) τυλίγει το Κ σαν παλτό, με το ίδιο κενό παντού ανάμεσά τους. Είναι η πιο συμπαγής εκδοχή και διαβάζεται καθαρά από το εικονίδιο της καρτέλας ως την ταμπέλα.",
    "p1-sfragida": "Μια μπορντό σφραγίδα με τα αρχικά χαραγμένα μέσα της, σαν αποτύπωμα σε βουλοκέρι. Το πόδι του Κ είναι μια πινελιά που λεπταίνει σε στρογγυλή μύτη, σαν πινέλο μακιγιάζ που σηκώνεται από το δέρμα.",
    "p2-eleftheri": "Τα αρχικά στέκονται ελεύθερα, χωρίς κύκλο ή πλαίσιο, και τα δένει μία μπορντό πινελιά που γίνεται το πόδι του Κ. Ξεκινά γεμάτη και κλείνει σε λεπτή στρογγυλή μύτη, σαν πινέλο μακιγιάζ.",
    "p3-silouetta": "Το πρώτο γράμμα είναι ένα γεμάτο μπορντό σχήμα και το Κ είναι κομμένο μέσα του, με το πόδι του να κλείνει σε λεπτή μύτη πινέλου. Στα λατινικά το σχήμα είναι κύκλος και στα ελληνικά τετράγωνο με μαλακές γωνίες.",
}


def concept_meta(key):
    p = os.path.join(CONCEPTS, key, "concept.json")
    m = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {"name": key, "idea_el": ""}
    if key in IDEA_SHORT:
        m["idea_el"] = IDEA_SHORT[key]
    return m


def has(key, name):
    return os.path.exists(os.path.join(OUT, "assets", key, name + ".svg"))


class Img:
    """Resolves asset names to urls (data URIs locally, blob urls on the canvas)."""

    def __init__(self, mode, urls=None):
        self.mode, self.urls = mode, urls or {}

    def __call__(self, key, name, alt, style):
        rel = f"assets/{key}/{name}.svg"
        if self.mode == "local":
            data = open(os.path.join(OUT, rel), "rb").read()
            src = "data:image/svg+xml;base64," + base64.b64encode(data).decode()
        else:
            src = self.urls[rel]
        return f'<img src="{src}" alt="{html.escape(alt)}" style="display: block; {style}">'


def icon(d, color=ESP, size=20):
    return (f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
            f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{d}</svg>')


I_MENU = '<path d="M4 7h16M4 12h16M4 17h16"></path>'
I_SEARCH = '<circle cx="11" cy="11" r="6"></circle><path d="M20 20l-4.5-4.5"></path>'
I_USER = '<circle cx="12" cy="8" r="4"></circle><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"></path>'
I_BAG = '<path d="M5 8h14l-1.2 12H6.2z"></path><path d="M9 8V6a3 3 0 0 1 6 0v2"></path>'

CAP = f"margin: 0 0 10px; font: 600 11px/1.2 Manrope, system-ui, sans-serif; letter-spacing: 0.12em; text-transform: uppercase; color: {MUTED}"
SANS = "Manrope, system-ui, sans-serif"
SERIF = "'Noto Serif Display', Georgia, serif"

TXT = {
    "latin": {"ship": "Free shipping in Greece from €50", "nav": ["Fashion", "Brushes", "The Story"], "label": "Λατινικά"},
    "greek": {"ship": "Δωρεάν αποστολή στην Ελλάδα από €50", "nav": ["Μόδα", "Πινέλα", "Η ιστορία"], "label": "Ελληνικά"},
}


def cap(text):
    return f'<p style="{CAP}">{text}</p>'


def header_desktop(img, key, sc, width=1312):
    t = TXT[sc]
    nav = "".join(f'<span>{n}</span>' for n in t["nav"])
    return f'''<div style="width: {width}px; border: 1px solid #E6DED6">
<div style="background: {ESP}; color: {IVORY}; font: 500 11px/32px {SANS}; letter-spacing: 0.14em; text-align: center; text-transform: uppercase">{t["ship"]}</div>
<div style="height: 88px; background: {IVORY}; display: grid; grid-template-columns: 1fr auto 1fr; align-items: center; padding: 0 32px; gap: 24px">
<div style="display: flex; gap: 28px; font: 500 14px/1 {SANS}; color: {ESP}">{nav}</div>
{img(key, header_name(key, sc), "Λογότυπο, " + t["label"], "height: 38px; width: auto; max-width: 560px")}
<div style="display: flex; gap: 20px; justify-content: flex-end">{icon(I_SEARCH)}{icon(I_USER)}{icon(I_BAG)}</div>
</div></div>'''


def header_mobile(img, key, sc):
    t = TXT[sc]
    return f'''<div style="width: 390px; border: 1px solid #E6DED6">
<div style="background: {ESP}; color: {IVORY}; font: 500 10px/28px {SANS}; letter-spacing: 0.1em; text-align: center; text-transform: uppercase">{t["ship"]}</div>
<div style="height: 64px; background: {IVORY}; display: grid; grid-template-columns: 76px 1fr 76px; align-items: center; padding: 0 14px">
<div style="display: flex; gap: 14px">{icon(I_MENU)}{icon(I_SEARCH)}</div>
<div style="display: flex; justify-content: center">{img(key, mobile_name(key, sc), "Λογότυπο στο κινητό, " + t["label"], "height: 26px; width: auto; max-width: 210px")}</div>
<div style="display: flex; gap: 14px; justify-content: flex-end">{icon(I_USER)}{icon(I_BAG)}</div>
</div></div>'''


def dark_panel(img, key):
    return f'''<div style="width: 484px; height: 252px; box-sizing: border-box; background: {ESP}; padding: 28px 32px; display: flex; flex-direction: column; justify-content: space-between">
{img(key, "primary-latin-inv", "Λογότυπο σε σκούρο φόντο, λατινικά", "height: 34px; width: auto; max-width: 420px")}
{img(key, "primary-greek-inv", "Λογότυπο σε σκούρο φόντο, ελληνικά", "height: 34px; width: auto; max-width: 420px")}
<div style="display: flex; gap: 20px">{img(key, "monogram-latin-inv", "Monogram GK σε σκούρο φόντο", "width: 72px; height: 72px")}{img(key, "monogram-greek-inv", "Monogram ΓΚ σε σκούρο φόντο", "width: 72px; height: 72px")}</div>
</div>'''


def header_name(key, sc):  # optional optical cut for 26-38 px headers
    n = f"primary-{sc}-header"
    return n if has(key, n) else f"primary-{sc}"


def mobile_name(key, sc):  # optional surname-only cut for headers under about 30 px
    for n in (f"header-compact-{sc}", f"primary-{sc}-header-small"):
        if has(key, n):
            return n
    return header_name(key, sc)


def small_name(key, sc):
    n = f"monogram-{sc}-small"
    return n if has(key, n) else f"monogram-{sc}"


def mid_name(key, sc):
    """The mark for 22-48 px renders: a designer's own 32 px cut when there is one, else the small mark."""
    n = f"monogram-{sc}-32"
    return n if has(key, n) else small_name(key, sc)


def mid_dark(key, sc):
    """The 22-48 px mark for dark backgrounds: the designer's own -small-dark file when there is
    one (for marks that carry their own tile), else the automatic colour swap."""
    n = f"monogram-{sc}-small-dark"
    return n if has(key, n) else mid_name(key, sc) + "-inv"


def favicons(img, key):
    tabs = ""
    for sc in ("latin", "greek"):
        tabs += f'''<div style="display: flex; align-items: center; gap: 8px; width: 200px; height: 34px; padding: 0 12px; background: #FFFFFF; border-radius: 8px 8px 0 0; font: 400 12px/1 {SANS}; color: #3C3C3C">
{img(key, small_name(key, sc), "Favicon 16px, " + TXT[sc]["label"], "width: 16px; height: 16px")}<span style="flex: 1">Keramidas</span><span aria-hidden="true" style="color: #8A8A8A">×</span></div>'''
    sizes = ""
    for sc in ("latin", "greek"):
        sizes += f'''<div style="display: flex; gap: 12px; align-items: center">
{img(key, mid_name(key, sc), "32px, " + TXT[sc]["label"], "width: 32px; height: 32px")}
<div style="width: 32px; height: 32px; background: {ESP}; border-radius: 6px; display: grid; place-items: center">{img(key, mid_dark(key, sc), "32px σε σκούρο, " + TXT[sc]["label"], "width: 24px; height: 24px")}</div>
{img(key, small_name(key, sc), "16px, " + TXT[sc]["label"], "width: 16px; height: 16px")}
</div>'''
    return f'''<div style="display: flex; flex-direction: column; gap: 20px">
<div style="background: #DEDAD5; padding: 8px 8px 0; display: flex; gap: 4px; width: 432px">{tabs}</div>
<div style="display: flex; gap: 40px">{sizes}</div>
</div>'''


def avatars(img, key):
    out = ""
    for sc in ("latin", "greek"):
        out += f'''<div style="display: flex; flex-direction: column; align-items: center; gap: 10px; width: 150px">
<div style="width: 120px; height: 120px; border-radius: 50%; background: {IVORY}; border: 1px solid #E2D9D0; display: grid; place-items: center">{img(key, "monogram-" + sc, "Avatar, " + TXT[sc]["label"], "width: 60px; height: 60px")}</div>
<p style="margin: 0; font: 600 13px/1.2 {SANS}; color: {ESP}">keramidas</p>
<div style="display: flex; gap: 10px; align-items: center">
<div style="width: 40px; height: 40px; border-radius: 50%; background: {ESP}; display: grid; place-items: center">{img(key, mid_dark(key, sc), "Μικρό avatar, " + TXT[sc]["label"], "width: 22px; height: 22px")}</div>
<div style="width: 40px; height: 40px; border-radius: 50%; background: {IVORY}; border: 1px solid #E2D9D0; display: grid; place-items: center">{img(key, mid_name(key, sc), "Μικρό avatar ανοιχτό, " + TXT[sc]["label"], "width: 22px; height: 22px")}</div>
</div></div>'''
    return f'<div style="display: flex; gap: 24px">{out}</div>'


def neck_label(img, key, sc):
    return f'''<div style="width: 250px; height: 104px; box-sizing: border-box; background: {ESP}; border-radius: 2px; padding: 8px">
<div style="height: 100%; box-sizing: border-box; border: 1px dashed #6E5F58; display: grid; place-items: center; padding: 0 18px">
{img(key, "primary-" + sc + "-inv", "Ετικέτα ρούχου, " + TXT[sc]["label"], "height: 20px; width: auto; max-width: 196px")}
</div></div>'''


def hang_tag(img, key, sc):
    return f'''<div style="width: 112px; height: 180px; box-sizing: border-box; background: {IVORY}; border: 1px solid #E2D9D0; border-radius: 4px; display: flex; flex-direction: column; align-items: center; padding-top: 14px; gap: 40px">
<div style="width: 12px; height: 12px; border-radius: 50%; background: #EFE9E2; border: 1px solid #D8CEC4"></div>
{img(key, "monogram-" + sc, "Καρτελάκι, " + TXT[sc]["label"], "width: 56px; height: 56px")}
</div>'''


def one_colour(key, name):
    """True when an asset exists and uses a single fill, as a one-colour foil must."""
    if not has(key, name):
        return False
    svg = open(os.path.join(OUT, "assets", key, name + ".svg"), encoding="utf-8").read()
    return len({c.upper() for c in re.findall(r'fill="(#[0-9A-Fa-f]{6})"', svg)}) == 1


def brush_box(img, key, sc):
    mono = small_name(key, sc) if one_colour(key, small_name(key, sc) + "-foil") else "monogram-" + sc
    return f'''<div style="width: 600px; height: 132px; box-sizing: border-box; background: {ESP}; border-radius: 3px; position: relative; display: grid; grid-template-columns: 1fr 96px; align-items: center">
<div style="position: absolute; left: 0; right: 0; top: 30px; border-top: 1px solid #3D3230"></div>
<div style="display: flex; justify-content: center; padding-top: 20px">{img(key, "primary-" + sc + "-foil", "Κουτί πινέλων, " + TXT[sc]["label"], "height: 26px; width: auto; max-width: 400px")}</div>
<div style="height: 100%; box-sizing: border-box; border-left: 1px solid #3D3230; display: grid; place-items: center; padding-top: 20px">{img(key, mono + "-foil", "Monogram στο πλάι του κουτιού", "width: 40px; height: 40px")}</div>
</div>'''


def concept_board(img, key, idx, mode):
    m = concept_meta(key)
    fonts = " · ".join(dict.fromkeys(f["family"] for f in m.get("fonts", []) if isinstance(f, dict) and f.get("family")))
    # same link in both modes so local heights match the canvas boards
    back_href = "Main.dc.html" if mode == "canvas" else "#overview"
    back = f'<a href="{back_href}" style="font: 500 13px/1 {SANS}; color: {BERRY}">← Όλες οι {"εναλλακτικές" if ROUND == "2" else "προτάσεις"}</a>'
    return f'''<div id="{key}" style="width: 1440px; box-sizing: border-box; padding: 56px 64px 64px; background: #F4EFE9; display: flex; flex-direction: column; gap: 40px; font-family: {SANS}; color: {ESP}">
<div style="display: flex; flex-direction: column; gap: 12px">
{back}
<p style="{CAP}; margin: 0">{html.escape(label(key))}</p>
<h1 style="margin: 0; font: 400 48px/1.1 {SERIF}">{html.escape(short_name(key) if ROUND == "2" else m.get("name", key))}</h1>
<p style="margin: 0; max-width: 900px; font: 400 19px/1.5 {SANS}">{html.escape(m.get("idea_el", ""))}</p>
<p style="margin: 0; font: 400 13px/1.4 {SANS}; color: {MUTED}">Γραμματοσειρές: {html.escape(fonts)} (άδεια OFL, ελληνικά και λατινικά)</p>
</div>
<div style="display: flex; flex-direction: column; gap: 14px">{cap("Header του site, desktop")}{header_desktop(img, key, "latin")}{header_desktop(img, key, "greek")}</div>
<div style="display: flex; gap: 24px; align-items: flex-start">
<div>{cap("Header, κινητό")}<div style="display: flex; flex-direction: column; gap: 14px">{header_mobile(img, key, "latin")}{header_mobile(img, key, "greek")}</div></div>
<div>{cap("Σε σκούρο φόντο")}{dark_panel(img, key)}</div>
</div>
<div style="display: flex; gap: 64px; align-items: flex-start">
<div>{cap("Favicon: καρτέλα browser (16px) και 32px")}{favicons(img, key)}</div>
<div>{cap("Στρογγυλό avatar (π.χ. Instagram)")}{avatars(img, key)}</div>
</div>
<div style="display: flex; gap: 48px; align-items: flex-start">
<div>{cap("Ετικέτα ρούχου")}<div style="display: flex; flex-direction: column; gap: 14px">{neck_label(img, key, "latin")}{neck_label(img, key, "greek")}</div></div>
<div>{cap("Καρτελάκι")}<div style="display: flex; gap: 14px">{hang_tag(img, key, "latin")}{hang_tag(img, key, "greek")}</div></div>
<div>{cap("Κουτί πινέλων")}<div style="display: flex; flex-direction: column; gap: 14px">{brush_box(img, key, "latin")}{brush_box(img, key, "greek")}</div></div>
</div>
</div>'''


def overview_card(img, key, i, mode):
    m = concept_meta(key)
    href = f"C{i}.dc.html" if mode == "canvas" else f"#{key}"
    lab = label(key)
    link = f'<a href="{href}" style="font: 600 13px/1 {SANS}; color: {BERRY}">Δες την {html.escape(lab)} σε χρήση →</a>'
    title = short_name(key) if ROUND == "2" else m.get("name", key)
    return f'''<div style="display: flex; flex-direction: column; gap: 20px; background: {IVORY}; border: 1px solid #E2D9D0; padding: 28px 24px">
<p style="{CAP}; margin: 0">{html.escape(lab)}</p>
<h2 style="margin: 0; font: 400 30px/1.1 {SERIF}">{html.escape(title)}</h2>
<div style="height: 150px; display: flex; gap: 16px; align-items: center; justify-content: center">{img(key, "monogram-latin", "Monogram GK", "width: 120px; height: 120px")}{img(key, "monogram-greek", "Monogram ΓΚ", "width: 120px; height: 120px")}</div>
<div style="height: 76px; display: flex; flex-direction: column; justify-content: space-between; align-items: center">{img(key, "primary-latin", "Λογότυπο, λατινικά", "height: 30px; width: auto; max-width: 280px")}{img(key, "primary-greek", "Λογότυπο, ελληνικά", "height: 30px; width: auto; max-width: 280px")}</div>
<p style="margin: 0; font: 400 15px/1.5 {SANS}">{html.escape(m.get("idea_el", ""))}</p>
{link}
</div>'''


def overview_board(img, mode):
    if ROUND == "2":
        intro = ("Σου άρεσαν η «Αγκαλιά» και η «Πινελιά», οπότε για την καθεμία έφτιαξα τρεις εναλλακτικές. "
                 "Όλες φαίνονται σε λατινικά και σε ελληνικά. Διάλεξε μία, και μετά την τελειοποιώ και βγάζω όλα τα αρχεία.")
        rows = ""
        for g, ks in GROUPS:
            cards = "".join(overview_card(img, k, KEYS.index(k) + 1, mode) for k in ks)
            rows += f'''<div style="display: flex; flex-direction: column; gap: 16px">
<h2 style="margin: 0; font: 400 34px/1.1 {SERIF}">{html.escape(g)}</h2>
<div style="display: grid; grid-template-columns: repeat({len(ks)}, minmax(0, 1fr)); gap: 20px">{cards}</div>
</div>'''
        body = rows
    else:
        intro = ("Κάθε πρόταση έχει wordmark με κυρίαρχο το επώνυμο και monogram για favicon, avatar, ετικέτες και συσκευασίες. "
                 "Όλες φαίνονται σε λατινικά και σε ελληνικά. Διάλεξε μία, και μετά την τελειοποιώ και βγάζω όλα τα αρχεία.")
        cards = "".join(overview_card(img, k, i, mode) for i, k in enumerate(KEYS, 1))
        body = f'<div style="display: grid; grid-template-columns: repeat({len(KEYS)}, minmax(0, 1fr)); gap: 20px">{cards}</div>'
    return f'''<div id="overview" style="width: 1440px; box-sizing: border-box; padding: 56px 64px 64px; background: #F4EFE9; display: flex; flex-direction: column; gap: 40px; font-family: {SANS}; color: {ESP}">
<div style="display: flex; flex-direction: column; gap: 12px">
<p style="{CAP}; margin: 0">Γιώργος Κεραμίδας</p>
<h1 style="margin: 0; font: 400 52px/1.1 {SERIF}">{html.escape(TITLE)}</h1>
<p style="margin: 0; max-width: 920px; font: 400 18px/1.5 {SANS}">{intro}</p>
</div>
{body}
</div>'''


# ------------------------------------------------------------------ writers

FONT_LINK = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600&amp;family=Noto+Serif+Display:wght@400&amp;display=swap">'


def dc_page(title, body, w, h):
    props = json.dumps({"$preview": {"width": w, "height": h}})
    return f'''<!doctype html>
<html lang="el">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
{FONT_LINK}
<style>
body{{margin:0}}
a{{color:{BERRY}}}a:hover{{color:{ESP}}}
</style>
</helmet>
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{props}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''


def local_page(title, body):
    return f'''<!doctype html>
<html lang="el"><head><meta charset="utf-8"><meta name="viewport" content="width=1440">
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">{FONT_LINK.replace("&amp;", "&")}
<style>body{{margin:0;background:#F4EFE9}}a{{color:{BERRY}}}</style></head>
<body>{body}</body></html>
'''


def build_local():
    img = Img("local")
    os.makedirs(os.path.join(OUT, "boards"), exist_ok=True)
    parts = [overview_board(img, "local")]
    with open(os.path.join(OUT, "boards", "overview.html"), "w", encoding="utf-8") as fh:
        fh.write(local_page(TITLE, parts[0]))
    for i, key in enumerate(KEYS, 1):
        b = concept_board(img, key, i, "local")
        parts.append(b)
        with open(os.path.join(OUT, "boards", f"{key}.html"), "w", encoding="utf-8") as fh:
            fh.write(local_page(label(key), b))
    with open(os.path.join(OUT, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(local_page(TITLE, "\n".join(parts)))
    print("local ok")


def build_canvas(urls_path, heights):
    urls = json.load(open(urls_path))
    img = Img("canvas", urls)
    proj = os.path.join(CANVAS_ROOT, "project")
    os.makedirs(proj, exist_ok=True)
    boards, order = {}, []
    ov_h = heights.get("overview", 900)
    with open(os.path.join(proj, "Main.dc.html"), "w", encoding="utf-8") as fh:
        fh.write(dc_page(TITLE, overview_board(img, "canvas"), 1440, ov_h))
    boards["Main.dc.html"] = {"x": 0, "y": 0, "w": 1440, "h": ov_h, "title": "Επισκόπηση"}
    order.append("Main.dc.html")
    y = ov_h + 120
    for i, key in enumerate(KEYS, 1):
        h = heights.get(key, 1700)
        name = f"C{i}.dc.html"
        m = concept_meta(key)
        with open(os.path.join(proj, name), "w", encoding="utf-8") as fh:
            fh.write(dc_page(f"{label(key)}: {short_name(key)}", concept_board(img, key, i, "canvas"), 1440, h))
        if ROUND == "2":  # one row per direction, three boards across
            row = next(r for r, (g, ks) in enumerate(GROUPS) if key in ks)
            col = GROUPS[row][1].index(key)
        else:
            col, row = (i - 1) % 2, (i - 1) // 2
        boards[name] = {"x": col * (1440 + 80), "y": y + row * (max(heights.get(k, 1700) for k in KEYS) + 120),
                        "w": 1440, "h": h, "title": f"{label(key)}: {short_name(key)}"}
        order.append(name)
    index = {
        "v": 3,
        "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
        "title": CANVAS_TITLE,
        "launch": {"view": "canvas"},
        "pages": [],
        "boards": boards,
        "order": order,
        "notes": {},
        "designSystems": [],
    }
    with open(os.path.join(proj, "canvas.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1)
    print("canvas ok", proj)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "assets":
        build_assets()
    elif cmd == "local":
        build_local()
    elif cmd == "canvas":
        hp = os.path.join(OUT, "heights.json")
        build_canvas(sys.argv[2], json.load(open(hp)) if os.path.exists(hp) else {})
