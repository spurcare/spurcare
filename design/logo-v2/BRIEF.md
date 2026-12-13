# Logo v2 brief: Γιώργος Κεραμίδας / Giorgos Keramidas

This round makes **concepts only**: four different directions, shown to the client,
who picks one. Final deliverables (all variants, PNGs, favicons, brand sheet, site
integration) come later, for the chosen concept only.

## The business

An e-shop from Athens with two worlds:
- **Fashion:** architectural, monochrome tailoring in black and grey (an asymmetric wrap
  blazer, a cape coat, a hooded coat, wide trousers, a long vest). Sculptural and quiet.
- **Make-up brushes:** black handles with rose-gold ferrules; single brushes and
  "Signature" sets.

Site palette (the logo must use these hexes exactly):

| name | hex | role in the logo |
|---|---|---|
| espresso | #2B2220 | main colour |
| champagne gold | #C6A76E | accent, sparingly (only 2.1:1 on ivory: never the only carrier of a letter) |
| berry | #7A2E44 | accent or identity colour |
| ivory | #FAF6F1 | background; the white version is made by swapping espresso to ivory |
| dusty rose | #D9A9A0 | berry's replacement on dark backgrounds (done automatically) |

The site uses Noto Serif Display (headings) and Manrope (body). The current logo is
"George Keramidas" typed in a serif with a gold tagline: the client rejects it as
"just the name in a font".

## The client's brief (verbatim, Greek)

> Θέλω κανονικό εταιρικό λογότυπο, σαν beauty/fashion brand. ΟΧΙ υπογραφή, ΟΧΙ
> handwritten/script γραμματοσειρά, ΟΧΙ απλώς το ονοματεπώνυμο γραμμένο με μια γραμματοσειρά.
>
> - Ύφος: premium, minimal, διαχρονικό. Να θυμίζει οίκο μόδας/καλλυντικών, όχι προσωπική κάρτα.
> - Wordmark: κυρίαρχο το επώνυμο (ΚΕΡΑΜΙΔΑΣ / KERAMIDAS) σε κεφαλαία με ανοιχτό
>   letter-spacing. Το μικρό όνομα μπαίνει μικρότερο ή καθόλου.
> - Monogram «ΓΚ» / «GK» ως σύμβολο για favicon, avatar στα social, ετικέτες και συσκευασίες.
>   Τα δύο γράμματα να δένουν μεταξύ τους με έξυπνο τρόπο (κοινή γραμμή, επικάλυψη ή negative space).
> - Προαιρετικά, μια πολύ διακριτική αναφορά στα προϊόντα, π.χ. μια καμπύλη σαν πινελιά ή σαν
>   άκρη πινέλου μέσα στο monogram. Αφηρημένη, όχι clipart.
> - Χρώματα: κυρίως espresso (#2B2220), με accent champagne gold (#C6A76E) ή berry (#7A2E44).
>   Χωρίς gradients, σκιές ή 3D.
> - Αποφυγή: υπογραφές, καλλιγραφικά, script fonts. Clipart με πινέλο, κρεμάστρα, φόρεμα ή
>   κραγιόν. Οτιδήποτε θυμίζει κεραμίδια, στέγες ή οικοδομή (το επώνυμο σημαίνει «roof tile»).
>   Λεπτομέρειες που χάνονται σε μικρό μέγεθος. Generic «AI/Canva» εμφάνιση.
> - Μόνο γραμματοσειρές με ελεύθερη εμπορική άδεια (Google Fonts / OFL), με ελληνικούς χαρακτήρες.
> - Να διαβάζεται καθαρά και στα 16px και πάνω σε ταμπέλα.

Script: the client did not choose, so **every concept is shown in both scripts**:
Latin `KERAMIDAS` / `GIORGOS` / `GK` and Greek `ΚΕΡΑΜΙΔΑΣ` / `ΓΙΩΡΓΟΣ` / `ΓΚ`
(Greek capitals take no accents; the final sigma in capitals is `Σ`).

## Tools (in `tools/`)

- `gk.py`: import it (`sys.path.insert(0, '/home/user/spurcare/design/logo-v2/tools')`).
  - `gk.text(s, font, size, tracking=em, variations={'wght':..}, adjust={i: px})` returns
    clean outlines with real kerning: `{'d', 'glyphs':[{'char','x','advance','d'}], 'width', 'bbox'}`.
    Use per-glyph `d` to move, cut or rebuild single letters.
  - Geometry: `union`, `subtract`, `intersect`, `xor`, `translate`, `scale`, `rotate`,
    `transform`, `stroke(centerline_d, width, cap, join)`, `rect`, `ellipse`, `polygon`,
    `bbox`, `area`, `simplify`.
  - Output: `gk.svg([(d, '#2B2220'), ...], pad=0)` (tight viewBox) and
    `gk.square_svg(layers, pad_ratio=0.04)` for monograms; `gk.write(path, text)`.
  - `python3 gk.py fonts` lists the fonts and their axes. Coordinates: y down, baseline y=0.
- `proof.js`: `node tools/proof.js concepts/<key>` writes `proof.png`: the logos large and
  small, desktop and mobile header mock-ups, on espresso, monogram at 240 px, avatars, and
  the monogram rendered at real 16 and 32 px (then magnified). Look at it with the Read tool.
  `node tools/proof.js --html sheet.html --out sheet.png` renders any page (sketch sheets).

Fonts (all OFL, all with Greek), in `$GK_FONTS`
(`/tmp/claude-0/s/756132378163/scratchpad/logo-v2/fonts/var`):
GFS Didot, Noto Serif Display (wght 100–900, wdth 62.5–100), Bona Nova (Regular, Bold),
EB Garamond, Brygada 1918, Literata, Source Serif 4, GFS Neohellenic, Manrope, Commissioner
(wght, slnt, FLAR flare, VOLM), Inter Tight, Sofia Sans, Sofia Sans Condensed, Sofia Sans
Extra Condensed (wght 1–1000), Ysabeau, Ysabeau Office, Ysabeau SC, Syne, Didact Gothic,
Geologica, Noto Sans Display (wdth 62.5–100), Advent Pro.
Fonts with **no Greek** (Cormorant, Playfair, Bodoni Moda, Cinzel, Montserrat, Jost,
Marcellus, Tenor Sans, Italiana and so on) are not allowed.

## What each concept folder holds (`concepts/<key>/`)

- `build.py`: generates every SVG below. All geometry lives in code, so a fix is a re-run.
- `primary-latin.svg`, `primary-greek.svg`: the header logo. Surname dominant in capitals
  with open tracking; first name small or absent. It may include the monogram (horizontal
  lock-up) if the concept wants that in the header. The site header centres the logo;
  it shows at about 38 px tall on desktop and 26 px on mobile (390 px wide screen, with two
  icons on each side), so keep the aspect ratio usable (roughly ≤ 9:1).
- `monogram-latin.svg` (GK) and `monogram-greek.svg` (ΓΚ), square viewBox via `gk.square_svg`.
- `monogram-latin-small.svg`, `monogram-greek-small.svg` (optional, recommended when the
  mark has hairlines or fine gaps): an optical version for 16–32 px. The proof uses it
  for the favicon test when present.
- `stacked-latin.svg`, `stacked-greek.svg` (optional): monogram above the wordmark, for
  packaging mock-ups.
- `concept.json`:
  `{"key","name","idea_el","fonts":[{"family","settings","license":"OFL"}],"colors":{"main","accent"},"construction":"…","weaknesses":["…"]}`.
  `idea_el` is 1–2 plain Greek sentences on the idea, for the client (no jargon, no hype).
- `proof.png` (from `proof.js`), and `sketches.png` from your exploration.

SVG rules: only `<path fill="#hex" d="…"/>` elements, palette hexes exactly as written
above (upper case), no stroke, no `<text>`, no `<style>`, no `transform`, no gradients,
filters or masks. Text is always outlines. Let `gk.py` write the files.

## Quality bar (check `proof.png` yourself and fix before you finish)

1. **Reads right.** `KERAMIDAS` / `ΚΕΡΑΜΙΔΑΣ` read at a glance. The monogram reads as G+K / Γ+Κ,
   not as R, P, F, Π, B, a logo of something else, or an abstract squiggle.
2. **16 px.** The real 16 px render is still a recognisable mark (not mush); 32 px is clean.
3. **Header.** Legible in the 38 px desktop and 26 px mobile mock-ups without crowding the icons.
4. **No roof, tile or building.** No chevrons or peaks over letters, no A-frames, no arches or
   overlapping scallops that look like roof tiles, no columns, pediments, bricks or houses.
5. **No signature, script, handwriting or calligraphy. No clipart** (no literal brush, hanger,
   dress, lipstick). No generic "initials in a thin circle with a laurel" or Canva-template look.
6. **Designed, not typed.** A real construction in the monogram, optical kerning by eye at the
   wide tracking (check pairs such as K-E, R-A, A-M, I-D, A-S, Ρ-Α, Δ-Α, Α-Σ and adjust),
   balanced weights. With restraint: premium, minimal, timeless.
7. **Accent used sparingly**, never carrying a letter's identity.
8. **Original.** Do not echo famous monograms (YSL, Chanel CC, Fendi FF, Gucci GG, Givenchy 4G,
   Celine, Loewe, Kenzo, Karl Lagerfeld, MAC, Kiko, Sephora).
9. **Stay in your direction** (below), so the four concepts are clearly different.

## The four directions

**c1-maison, «Maison» (overlap / weave, couture didone)**
Wordmark in a high-contrast didone: GFS Didot (beautiful Greek forms) or Noto Serif Display,
regular or light, wide tracking (about 0.16–0.24 em). The first name small, for example in a
spaced sans or small didone, above or below; a hairline rule is allowed. The monogram: the two
letters in the same didone, overlapped with an over-under weave (small gaps cut where one letter
passes over the other), like a couture house's seal but your own construction. The thick-thin
contrast is the quiet nod to a brush stroke. A `-small` version with heavier hairlines is
required. Colour: espresso; gold for one small detail at most.

**c2-agkalia, «Αγκαλιά» (nesting, geometric)**
The first letter holds the K. Greek: a strong Γ as a corner bracket with the Κ tucked under its
arm, sharing a line where it reads best. Latin: a G that opens to the right, with the K's stem
inside the G's bowl and the K's arms leaving through the G's mouth (both point the same way:
use that). Monoline or low-contrast geometric weight that survives 16 px. Wordmark in a
geometric sans (Manrope, Didact Gothic, Syne, Commissioner or Inter Tight) in spaced capitals,
first name tiny or absent. Header: horizontal lock-up or wordmark alone, whichever is better.
Colour: espresso, berry as a small accent.

**c3-pinelia, «Πινελιά» (negative space, brush tip)**
A solid, simple shape (a circle, or a square with softly rounded corners; no arch, dome or point)
with the letters cut out as negative space. One stroke (for example the K's leg or the end of the
G) becomes a tapered brush-tip stroke: it swells, then narrows to a fine rounded point. Abstract,
never a drawn brush. It must still read at 16 px (make a `-small` version). Wordmark in a
refined humanist sans with Greek: Ysabeau, Ysabeau SC, Commissioner (the FLAR axis adds a subtle
flare) or Inter Tight, light to regular, spaced capitals; the first name small. Colour: berry seal
with espresso wordmark, or the reverse.

**c4-koini-grammi, «Κοινή γραμμή» (shared line, editorial condensed)**
A tall, narrow editorial sans with Greek: Sofia Sans Extra Condensed or Condensed, or Noto Sans
Display at wdth 62.5–75, light to regular, generous tracking. The monogram: the two letters share
one vertical line (for example the G's jaw or the Γ's stem is also the K's stem); tall, narrow
proportions that echo the wordmark and suit a clothing label. A thin frame is optional. Colour:
espresso, one fine gold detail at most.

## Ground rules for agents

Work only inside your own `concepts/<key>/` folder. Do not touch other folders, do not commit,
push or publish anything, and do not call Shopify or other external services.
