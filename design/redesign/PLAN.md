# GK redesign — σχέδιο (φάση 0, προς έγκριση)

Στόχος: premium beauty & fashion boutique, με ζεστή και ανάλαφρη αίσθηση. Η λειτουργικότητα (προϊόντα, καλάθι, checkout, routes, δεδομένα) μένει ακριβώς ίδια.

## Πού γίνεται η δουλειά

| Σημείο | Τι είναι |
|---|---|
| Θέμα **Fabric 4.5.0** (`206029488463`) | Μη δημοσιευμένο. Δουλεύουμε εδώ. Το live θέμα δεν αλλάζει μέχρι να το δημοσιεύσει ο ιδιοκτήτης. |
| Stack | Shopify OS 2.0 (Horizon): Liquid sections/blocks, web components, `base.css` |
| Χρώματα | `color_palette` → `snippets/color-palette.liquid` → CSS variables |
| Γραμματοσειρές | `theme-styles-variables.liquid` |
| Cart | Drawer `<theme-drawer>` |
| Dialogs | `<dialog-component>`: native `showModal`, focus trap, Esc, click έξω, scroll lock |
| Cart events | Shopify Standard Events (`shopify:cart:lines-update`) |
| Git | Branch `redesign`, ένα commit ανά φάση. Επιπλέον, κάθε φάση γίνεται και ένα theme version στο Shopify. |

## Παλέτα (tokens σε ένα σημείο: `snippets/gk-tokens.liquid` + settings)

| Token | Hex | Ρόλος |
|---|---|---|
| ivory | #FAF6F1 | φόντο σελίδας (~60%) |
| espresso | #2B2220 | κείμενο, τίτλοι, icons |
| dusty rose | #D9A9A0 | φόντα και διακόσμηση, ποτέ κείμενο |
| rose tint | #F6EAE6 | φόντο στον κόσμο «Πινέλα» |
| taupe | #D8CEC4 | κάρτες, διαχωριστικά |
| greige tint | #F1ECE6 | φόντο στον κόσμο «Ρούχα» |
| line | #E6DED5 | λεπτές γραμμές |
| champagne gold | #C6A76E | γραμμές, badges, icons |
| gold ink | #7D5F28 | χρυσό σε μικρό κείμενο (5.5:1) |
| berry (CTA) | #7A2E44 | ΜΟΝΟ για actions. Hover: #5F2235 |
| terracotta | #A9533A | εκπτώσεις (badge και τιμή) |
| muted | #6B5D57 | δευτερεύον κείμενο |
| control border | #8C7D73 | περίγραμμα πεδίων φόρμας (3.7:1, WCAG 1.4.11) |

Έλεγχος contrast: `contrast.py` σε αυτόν τον φάκελο.
- Κάθε συνδυασμός κειμένου περνά AA.
- Rose, gold και taupe ως κείμενο αποτυγχάνουν (1.4–2.1:1), οπότε μένουν μόνο για διακόσμηση.

Γιατί αυτή η παλέτα (από την έρευνα των 16 sites και των μελετών):
- Οι μικτές boutiques μόδας και ομορφιάς έχουν off-white φόντο: Rouje #FBF7F3, Hermès #FCF7F1, Rare Beauty #FDFBF8.
- Το κείμενό τους είναι ζεστό, σχεδόν μαύρο.
- Έχουν ένα accent, σε μικρή δόση. Η Rare Beauty, για παράδειγμα, χρησιμοποιεί berry #6F0936.
- Τα ανοιχτά φόντα ενισχύουν τις θετικές συνδηλώσεις των χρωμάτων (Celhay & Luffarelli, JCR 2024).
- Οι χαμηλοί κορεσμοί ανεβάζουν την αίσθηση πολυτέλειας (Zhou et al.).
- Οι γυναίκες προτιμούν κοκκινωπές και μωβ αποχρώσεις (Hurlbert & Ling 2007), κάτι που ταιριάζει στο berry.

Ατμόσφαιρα ανά κατηγορία: η κλάση `gk-mood--warm` ή `gk-mood--neutral` μπαίνει στο `<body>`, ανάλογα με τη collection ή το tag. Δεν αλλάζει κανένα δεδομένο.

## Τυπογραφία

| Χρήση | Γραμματοσειρά | Λεπτομέρειες |
|---|---|---|
| Τίτλοι | **Noto Serif Display** 400 + italic | Didone, editorial, μόνο από 28px και πάνω |
| Κείμενο / UI | **Manrope** variable | 400 / 500 / 600 |

- Και οι δύο υποστηρίζουν πλήρως τα ελληνικά, με τόνους, διαλυτικά και κεφαλαία χωρίς τόνους.
- **Self-hosted** στο `assets/`, σε 3 αρχεία woff2 (Greek + Latin, ~79 KB), με `font-display: swap` και preload στα 2.
- Τα fonts της βιβλιοθήκης του Shopify καλύπτουν μόνο Latin, οπότε τα ελληνικά τους πέφτουν σε fallback font.

Κλίμακα μεγεθών:

| Στοιχείο | Μέγεθος | Line-height |
|---|---|---|
| Body | 16 | 1.6 |
| h4 | 18 | — |
| h3 | 28 | — |
| h2 | 36–40 | 1.15 |
| h1 | 44 (mobile) → 64 (desktop) | 1.05 |
| Labels | 11–12, κεφαλαία | letter-spacing 0.12–0.16em |

## Animations (ήπια, editorial)

- **Scroll reveals:** fade + 24px slide-up, 650ms, ease-out-expo. Οι κάρτες έχουν stagger 60ms (έως 6).
  - Οι μεγάλοι τίτλοι αποκαλύπτονται λέξη-λέξη, με τη μηχανή του Ατζέντη.
  - Οι μεγάλες εικόνες ανοίγουν με «κουρτίνα».
- **Κάρτες:** zoom 1.04 και crossfade στη 2η εικόνα (400ms).
- **Κουμπιά και links:**
  - press 0.98
  - underline που μεγαλώνει από αριστερά
  - μικρή κίνηση στο βελάκι
  - focus ring πάντα ορατό
- **Add to cart:**
  - το κουμπί γίνεται «✓ Προστέθηκε»
  - bounce στο icon του καλαθιού
  - toast `role="status"` για 4s
- **Drawer, modal, mobile menu:** 300ms slide/fade. Το modal γίνεται bottom sheet στο κινητό.
- **Preloader:** ≤1s, μόνο στην πρώτη επίσκεψη και μόνο σε desktop.
- **Αφαιρούνται:** magnetic buttons και έντονο parallax.
- **`prefers-reduced-motion`:** όλα στιγμιαία και το περιεχόμενο ορατό. Χρησιμοποιούνται durations 0.01ms, όχι `animation:none`, ώστε τα dialogs να κλείνουν σωστά.

## Αλλαγές ανά σελίδα

### Παντού
- **Announcement bar:** 3 πραγματικά μηνύματα που εναλλάσσονται.
  - Δωρεάν αποστολή από 50€ στην Ελλάδα
  - Επιστροφές 14 ημερών
  - Ασφαλής πληρωμή
- **Header:** ivory φόντο, λεπτή χρυσή γραμμή, νέο logo.
- **Footer:** newsletter, menus, πολιτικές.

### Αρχική
1. **Hero:** gk-cover με crop για κινητό, ελληνικό μήνυμα, CTA προς Ρούχα και Πινέλα.
2. **Δύο μεγάλες κάρτες κατηγοριών:** Πινέλα σε rose tint, Ρούχα σε greige.
3. **«Οι επιλογές μας»:** τα προϊόντα με tag `featured`. Δεν γράφουμε «Best sellers», γιατί υπάρχουν 0 παραγγελίες.
4. **«Ολοκλήρωσε το look»:** ένα ρούχο και δύο πινέλα, με τα cut-outs.
5. **Ιστορία.**
6. **Λωρίδα εμπιστοσύνης:** μόνο πραγματικά στοιχεία, χωρίς αστέρια ή κριτικές.
7. **Newsletter.**
8. **Footer.**

### Λίστα προϊόντων
- Κάρτες 4:5, τίτλος σε 2 γραμμές.
- Hover: zoom και 2η εικόνα. Η 2η εικόνα είναι το cut-out από τα Files, μέσω του Liquid object `images[...]`, χωρίς αλλαγή στα δεδομένα.
- «Γρήγορη ματιά» και γρήγορη προσθήκη, και στο κινητό.
- Header συλλογής στο χρώμα του κόσμου της.

### Σελίδα προϊόντος
- **Gallery:** grid σε desktop, swipe σε κινητό, zoom.
- **Ιεραρχία:** τίτλος → τιμή → επιλογές → berry CTA, με sticky CTA στο κινητό.
- **Badges εμπιστοσύνης.**
- **Accordions:** Περιγραφή, Φροντίδα, Αποστολή & επιστροφές.
- **Προτάσεις.**
- Φεύγουν τα άδεια αστέρια και η placeholder λίστα συλλογών.

### Καλάθι (drawer)
- Slide-in.
- Progress bar «Σου λείπουν Χ€ για δωρεάν μεταφορικά». Το όριο είναι το πραγματικό 50€, από τα shipping rates.
- Berry κουμπί checkout.
- Empty state με links.

### Pop-ups
Ένας pop-up manager εξασφαλίζει ότι δεν ανοίγουν ποτέ δύο μαζί. Όλα έχουν focus trap, Esc και κλείσιμο με click έξω.

1. **Welcome:**
   - Εμφανίζεται μετά από 8s ή στο exit intent, μία φορά ανά επισκέπτη (localStorage).
   - Στο κινητό ανοίγει ως bottom sheet, στο desktop ως modal με εικόνα αριστερά.
   - Δεν εμφανίζεται στο καλάθι, ούτε μέσα στον theme editor.
2. **Quick view:** επαναχρησιμοποιεί το quick-add dialog του Fabric.
3. **«Ολοκλήρωσε το look»:** εμφανίζεται μετά την προσθήκη, με 2–3 προϊόντα από την άλλη κατηγορία, μία φορά ανά session.

## Φάσεις (commit ανά φάση· τα custom features έχουν toggle)

| Φάση | Περιεχόμενο |
|---|---|
| P1 | Tokens και παλέτα στα settings |
| P2 | Γραμματοσειρές (self-host) |
| P3 | Chrome: announcement bar, header, footer, κάρτες, micro-interactions, focus, moods |
| P4 | Αρχική |
| P5 | Λίστα προϊόντων και σελίδα προϊόντος |
| P6 | Καλάθι: free-shipping bar, toast, bounce |
| P7 | Pop-ups |
| P8 | QA σε 375 / 768 / 1440, πληκτρολόγιο, reduced motion, add to cart → checkout, screenshots, λίστα αλλαγών |

## Αποφάσεις ιδιοκτήτη (εκκρεμούν)

1. **Τιμές.** Τώρα είναι κρυφές στο demo. Το brief χρειάζεται τιμές.
2. **Γλώσσα.** Το κατάστημα είναι μόνο αγγλικό και όλο το περιεχόμενο είναι στα αγγλικά.
3. **Welcome έκπτωση.** Δεν υπάρχει κανένας κωδικός έκπτωσης.
4. **2η εικόνα στο hover.** Χρησιμοποιούμε τα cut-outs μέσω theme, ή νέες φωτογραφίες.
5. **«Οι επιλογές μας»** αντί για «Best sellers».
6. **Μετά το add to cart:** toast + bounce + modal «Ολοκλήρωσε το look». Το drawer ανοίγει όταν πατηθεί το καλάθι.

Εκτός θέματος (admin):
- Η τιμή 5€ στην «Τυπική» δεν έχει ανώτατο όριο, άρα πάνω από 50€ εμφανίζεται και αυτή μαζί με το 0€.
- Λείπουν οι πολιτικές επιστροφών, αποστολής και όρων.
- Η ζώνη ώρας είναι America/New_York.
