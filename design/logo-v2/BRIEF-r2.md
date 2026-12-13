# Logo v2, round 2: three alternatives each for «Αγκαλιά» and «Πινελιά»

Read `BRIEF.md` first. Its rules, palette, tools, file list, SVG rules and quality bar
all still apply. This file only adds what changed.

## What happened in round 1

The client saw four concepts (`concepts/c1-maison` … `c4-koini-grammi`). They liked two:

- **Αγκαλιά** (`concepts/c2-agkalia`): the first letter holds the K. Monoline, geometric.
- **Πινελιά** (`concepts/c3-pinelia`): letters cut out of a berry circle seal; the K's leg is a
  brush-tip stroke.

Their words: «Μ' αρέσει η αγκαλιά και η πινελιά. Εμβάθυνε λίγο πάνω σε αυτά και φτιάξε 3
εναλλακτικές από το καθένα.» So this round makes **six alternatives**: three that go
deeper into Αγκαλιά and three into Πινελιά. The client will again pick one.

Each alternative must be **clearly different from its two siblings** (a client must see
three real options, not three tweaks) and still be recognisably the direction they liked.

What the round-1 reviews said (avoid repeating these weaknesses):

- Αγκαλιά, round 1: the Latin mark risks reading **C + K** (a Calvin Klein association in
  fashion); the K inside the G became small and the lower bowl empty; the Latin ring and the
  Greek bracket look like **two different marks**; the wordmark is plain Manrope 600, the
  site's body face, so it has little character of its own; "initials in a ring" is a
  familiar logo type. Strengths: clean monoline that holds from favicon to sign.
- Πινελιά, round 1: the Greek link (Γ arm over the K) depends on one thin cut and can
  **close into a Π**; "two initials in a circle" is a familiar format; the brush tip only
  shows from about 48 px; the letters are mostly stock Ysabeau glyphs, so the mark looks
  typed rather than drawn; in the mobile header the first name became about 6 px tall.
  Strengths: the warmest beauty feel and the best favicons of the four.

## The six alternatives

Work only in `concepts-r2/<key>/`. You may read the round-1 folders (read-only) and reuse
code from their `build.py` where your alternative builds on them.

### Αγκαλιά: the first letter holds the K

Geometric, constant or low-contrast weight that survives 16 px. Colour espresso, berry only
as a small accent. Wordmark in a geometric sans with Greek (Manrope, Didact Gothic, Syne,
Commissioner, Inter Tight), spaced capitals, surname dominant, first name small or absent.

**`a1-kyklos`, «Κύκλος»: the original, matured.** Keep the round G that holds the K, light to
regular monoline. Fix what round 1 left: the K must be a full, well-proportioned letter that
fills the G's bowl (no empty lower bowl); the G must read unmistakably as G (no C + K); and
the Greek ΓΚ must look like **the same family** as the Latin GK (same stroke, same even gap,
same angles and terminal cuts, the same visual size, so the pair reads as one system). Give
the wordmark its own quiet character (for example a tuned weight, a K whose angles match the
mark's K, or another face from the list), not just the body font typed out.

**`a2-gonia`, «Γωνία»: architectural.** The first letter is built from straight lines and
right angles: a squared G, and a Γ that is the same corner, so Latin and Greek are one family
by construction. The K sits in the corner or bowl, held. Think of the precise line of a
tailored shoulder or lapel and the architectural black-and-grey clothes. It must feel
couture and calm, not technical: no app-icon, circuit or tech-startup look (watch the
proportions, stroke weight, corner and terminal cuts). Wordmark with a crisper, more
architectural character than round 1.

**`a3-glypti`, «Γλυπτή»: bold and sculptural.** A heavy geometric weight (strokes roughly 14–20 %
of the mark's height): the first letter wraps around the K like a wrap coat around the body,
with one even channel between them (no over-under weave: that was the rejected round-1
«Maison»). Compact and confident; it should be the strongest of all six at 16 px and on a
sign. Wordmark heavier and wider than round 1 to match (for example Syne, Manrope 700–800 or
Commissioner), still premium.

### Πινελιά: negative space and the brush tip

The quiet reference to the brushes: a stroke that swells and narrows to a fine, rounded
tip. Abstract, never a drawn brush. Colours berry and espresso (berry may carry a whole
stroke: it is dark enough on ivory). Wordmark in a refined humanist sans with Greek
(Ysabeau, Ysabeau SC, Ysabeau Office, Commissioner with its FLAR axis, Inter Tight), spaced
capitals, surname dominant, first name small.

**`p1-sfragida`, «Σφραγίδα»: the original, matured.** The solid circle seal with the letters cut
out. Draw the letters yourself (consistent stroke, terminals and proportions; not stock
glyphs), make the brush-tip leg visible from about 32 px, and give the Greek a link that can
**never** close into Π, even when the cut fills in (find a different link if needed). Solve
the header: a lock-up with the seal, or a surname-only cut, so nothing is under about 9 px
tall in the 26 px mobile header.

**`p2-eleftheri`, «Ελεύθερη πινελιά»: free letters, one berry stroke.** No container. The
letters stand free in espresso, drawn by you in a humanist style, and one single stroke in
berry is the brush-tip stroke: it is the K's leg and it also ties the two letters together
(for example it starts inside or under the first letter and sweeps out as the K's leg). Two
flat colours, and it must also work in one colour (the mono versions). For 16–32 px a
`-small` version may place the mark on a solid seal if the free mark is too light there.

**`p3-silouetta`, «Σιλουέτα»: the shape is the first letter.** Figure and ground: the solid shape
is itself the first letter, and the K is cut out of it as negative space. Latin: a heavy,
solid G silhouette (a disc with a mouth and a bar), with the K cut out of it and its leg, a
brush-tip stroke, leaving through the G's mouth. Greek: a heavy, solid Γ with the Κ cut out
of it or held under its arm. G and Γ read by silhouette, K by the cut. This joins the two
ideas the client liked (the first letter holds the K, and the brush tip in negative space),
but it must look like neither round-1 concept. Careful: no arch, dome or point in the
silhouette, and the solid Γ must not look like a column, a lintel, a building or a roof.

## Files

As in `BRIEF.md`, plus two optional header files that the presentation uses when present:

- `primary-latin.svg`, `primary-greek.svg`: the desktop header logo (shown about 38 px tall).
- `header-compact-latin.svg`, `header-compact-greek.svg` (optional): a cut for the 26 px
  mobile header, when the primary logo gets too small there (for example surname only).
- `monogram-latin-small-dark.svg`, `monogram-greek-small-dark.svg` (optional): the small mark
  for dark backgrounds, used as it is instead of the automatic colour swap (espresso to
  ivory, berry to dusty rose). Supply it only when the automatic swap does not work, for
  example for a mark that carries its own tile.

`concept.json` as in `BRIEF.md`; its `name` is the client-facing name, for example
`"Αγκαλιά · Κύκλος"`, and `idea_el` is 1–2 plain Greek sentences on what is special about
this alternative.

Scratch work goes under `/tmp/claude-0/s/756132378163/scratchpad/logo-v2/review-r2/<key>/`.
