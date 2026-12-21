# Kwaliteitsronde december 2026: snelheid, toegankelijkheid, mobiel en technische SEO

Datum: 21 december 2026. Uitgangspunt: live-stand `claude/live-dec21`. Branch: `claude/ts-web-kwaliteit-2bf91b`.
Niets is live gezet, niets gepusht, niets in Supabase gewijzigd.

`python3 build.py` en `python3 verify.py` geven "✅ ALLES OK". De meetproef meldt 29 van 29 pagina's ongewijzigd.

## Wat er veranderd is

Alles sitebreed. De nieuwe CSS staat in een eigen bestand, `kwaliteit.py`, dat achter `style.css` wordt geplakt.
Zo blijven `assets.py` en `stijl_v2.py` ongemoeid.

### Snelheid

| Wijziging | Waar | Effect |
|---|---|---|
| `conversie.css` en `visie.css` zitten nu in `style.css` | `build.py`, `conversie.py`, `visie.py` | Eén blokkerend CSS-bestand per pagina in plaats van 2 (homepage: 3). `conversie.css` wordt nog wel geschreven, voor oude HTML in een cache. |
| `config.js` met `defer` | `components.py` | Geen blokkerend script meer. De volgorde blijft gelijk: config.js, toestemming.js, app.js. |
| Tekeningen op /inspiratie/ en de 6 woningtype-gidsen als los `.svg` met `loading="lazy"` | `inspiratie.py` | /inspiratie/: HTML 322 → 194 kB, 4.059 → 2.338 elementen. /inspiratie/monument/: 96 → 64 kB. |

Gecontroleerd en in orde, dus niet aangepast:
- Alle 284 `preload`-afbeeldingen komen overeen met een `<img>` die niet lazy is en dezelfde `sizes` heeft.
- Geen enkele foto wordt groter geladen dan nodig (gecontroleerd op 375 en 1280 px, DPR 2).
- Alle `<img>` hebben `width`/`height` en `alt`. Er staan geen png- of jpg-foto's in de pagina's, alleen webp.
- Lettertypes zijn systeemfonts, dus er laden geen webfonts.

### Toegankelijkheid

| Wijziging | Norm |
|---|---|
| Skiplink "Naar de inhoud" als eerste focusbare element, en `<main id="inhoud">` op elke pagina. Voorheen hadden de pagina's geen `<main>`. | WCAG 2.4.1 |
| `scroll-padding-top` (84 px) en op mobiel `scroll-padding-bottom` (96 px). Ankers en focus vallen niet meer onder de vaste kop of de vaste knop. | WCAG 2.4.11 |
| Groen `#0f8a5f` → `#0c7a54`. Op wit van 4,36:1 naar 5,35:1, op de zachte achtergrond van 4,07 naar 5,0. | WCAG 1.4.3 |
| Oranje kleine tekst (`#d96f00`, 3,37:1) → `#a35200` (5,6:1): galerijlabels en woningtype-labels op /inspiratie/, de korte regel op /schilderweer/, "Lees meer" onder kaarten (o.a. /kennisbank/) en "wijzigen" bij de gekozen klus in elk formulier (3,11:1). | WCAG 1.4.3 |
| Geen kopsprong h1 → h3 meer op /contact/, /offerte-vergelijken/, /schilderwerk/ en /voor-schilders/plaatsen/. Gebruikt: een `h2` die eruitziet als h3, of een kop alleen voor schermlezers. | WCAG 1.3.1 |

### Mobiel

| Wijziging | Norm |
|---|---|
| Kruimelpad: tikhoogte 22 → 28 px. | WCAG 2.5.8 |
| Footerregel (Privacy, Voorwaarden, Cookies, Cookie-instellingen, Fotoverantwoording): 16 → 28 px. | WCAG 2.5.8 |
| "wijzigen" in formulieren: 19 → 25 px. | WCAG 2.5.8 |
| Schuifregelaar op /prijzen/: 6 → 28 px. Het spoor blijft even dun. | WCAG 2.5.8 |

De vaste knop onderaan verdwijnt al zodra een formulier, prijskaart of de footer in beeld komt. Daar was niets aan nodig.

Horizontaal scrollen: op 24 gecontroleerde paginatypes nergens. Tabellen staan in een eigen scrollvak.

### Technische SEO (sitebreed)

Alles is gecontroleerd. Wat al goed was, is niet aangepast.
- **Canonicals:** precies één per pagina en altijd naar zichzelf, op alle 310 indexeerbare pagina's.
- **Interne links:** geen kapotte links en geen links zonder slotslash. Links naar redirects zijn er niet. De site heeft geen redirect-pagina's, en GitHub Pages leest `_redirects` en `.htaccess` niet.
- **Structured data:**
  - 0 JSON-fouten.
  - Op geen enkele pagina komt een type dubbel voor.
  - Geen relatieve URL's in `url`, `item` of `image`.
  - Geen Review of AggregateRating.
- **404:**
  - Staat op `noindex,follow` en de links zijn absoluut.
  - Er staat een canonical naar `/404/`. Die is onschuldig, want Google negeert canonicals op een 404-antwoord. `verify.py` eist een canonical op elke pagina, daarom heb ik hem laten staan.
- **hreflang:** niet nodig, de site is alleen Nederlands.

## Metingen vóór en na

Lighthouse staat niet op deze Mac. Installeren via npm telt als downloaden, dus ik heb zelf gemeten.
- **Bestanden:** de oude stand (`claude/live-dec21`) en de nieuwe stand zijn allebei gebouwd. Dezelfde scripts tellen bij allebei bestanden en verzoeken.
- **Browser:** de ingebouwde browser van de app (Chromium), 375 × 812 px, DPR 2.
- **Trage verbinding:** een eigen lokale server die elk verzoek 150 ms laat wachten, zonder cache. Zo telt elk extra blokkerend verzoek mee, zoals op een mobiele verbinding.

### Bestanden en verzoeken

| Pagina | CSS-bestanden in de kop | Blokkerende scripts | Verzoeken bij laden* | HTML | Elementen |
|---|---|---|---|---|---|
| `/` | 3 → **1** | 1 → **0** | 10 → **8** | 60,5 kB (gelijk) | 948 → 949 |
| `/schilder/almere/` | 2 → **1** | 1 → **0** | 9 → **8** | 63,3 → 63,4 kB | 1.109 → 1.110 |
| `/kosten/buitenschilderwerk/` | 2 → **1** | 1 → **0** | 8 → **7** | 40,7 kB (gelijk) | 645 → 646 |
| `/kennisbank/badkamer-verven/` | 2 → **1** | 1 → **0** | 9 → **8** | 32,6 kB (gelijk) | 497 → 498 |
| `/offerte-aanvragen/` | 2 → **1** | 1 → **0** | 8 → **7** | 22,6 → 22,7 kB | 418 → 419 |
| `/inspiratie/` (zwaarste pagina) | 4 → **3** | 1 → **0** | 11 → **10** | 322 → **194 kB** (gzip 38 → 27 kB) | 4.059 → **2.338** |

\* Verzoeken bij laden: de HTML, CSS, scripts en afbeeldingen zonder lazy loading.

`style.css` gzip: 17,9 → 17,8 kB. Twee kleine bestanden zitten erin, en twee aparte verzoeken met eigen headers vallen weg.

### Laadtijd met 150 ms per verzoek (mobiel)

| Pagina | FCP = LCP vóór (ms) | na (ms) | Verschil |
|---|---|---|---|
| `/` | 802 (4 ladingen) | 816 (4 ladingen) | gelijk: de LCP is de hero-foto, niet de CSS |
| `/schilder/almere/` | 770 | 648 | **−122** |
| `/kosten/buitenschilderwerk/` | 756 | 602 | **−154** |
| `/kennisbank/badkamer-verven/` | 764 | 746 | −18: de LCP is de artikelfoto |
| `/offerte-aanvragen/` | 774 | 628 | **−146** |
| `/inspiratie/` | 864 | 840 | −24 |

Gemiddelde van 2 ladingen per pagina, behalve waar het anders staat. Bij een kleine meting als deze schommelt de uitkomst
zo'n 50 tot 100 ms. Alleen de verschillen van meer dan 100 ms zijn dus echt.

### Core Web Vitals in de browser (zonder vertraging)

| | Vóór | Na |
|---|---|---|
| CLS | 0,000 op alle 5 pagina's | 0,000 op alle 5 pagina's |
| LCP | 292–384 ms | 276–384 ms |
| Lange frames (> 50 ms) bij laden | niet gemeten | 0 op alle 5 pagina's en op /inspiratie/ |

Het LCP-element is op de homepage de hero-foto en op het kennisbankartikel de artikelfoto. Op de andere pagina's is het de intro-tekst (`p.lead`).

INP is lokaal niet te meten zonder echte bezoekers. Bij het laden zijn er geen lange frames, en /inspiratie/ heeft 42% minder elementen.
Dat zijn de twee lokale signalen die er wel zijn.

### Toegankelijkheid en mobiel per pagina (375 px)

| Pagina | Contrastfouten | Te kleine tikdoelen** | Skiplink / `<main>` | Kopsprong |
|---|---|---|---|---|
| `/` | 1 → **0** | 5 → **0** | nee → **ja** | 0 |
| `/schilder/almere/` | 0 | 7 → **0** | nee → **ja** | 0 |
| `/kosten/buitenschilderwerk/` | 0 | 7 → **1**  | nee → **ja** | 0 |
| `/kennisbank/badkamer-verven/` | 0 | 7 → **0** | nee → **ja** | 0 |
| `/offerte-aanvragen/` | 0 | 6 → **0** | nee → **ja** | 0 |
| Sitebreed (24 paginatypes) | 6 soorten → 1 soort (rekentool) | | | 4 pagina's → **0** |

\** Kleiner dan 24 px. Rondjes binnen een klikbare kaart tellen niet mee, want daar is de hele kaart het tikdoel.
Wat over is op de kostenpagina: een label van precies 24 px hoog. Dat haalt de norm.

Op alle gemeten pagina's waren al in orde, en zijn dat nog:
- elk invoerveld heeft een label;
- geen afbeelding zonder `alt`;
- geen knop of link zonder naam;
- één `h1` per pagina;
- foutmeldingen in formulieren via `aria-invalid` en `aria-describedby`.

## Bijwerkingen

Elf pagina's krijgen in de sitemap een nieuwe lastmod (21-12-2026), omdat hun markup echt veranderde:
- /contact/, /offerte-vergelijken/, /schilderwerk/ en /voor-schilders/plaatsen/: een kop is aangepast;
- /inspiratie/ en de 6 gidsen: de tekeningen staan nu als `<img>` in de pagina.

`lastmod.py` negeert de nieuwe `<main>`-tag. Daardoor kregen niet alle 310 pagina's een nieuwe datum.

## Niet gedaan (vervolg)

- **Rekentools:** dit hoort bij de sessie die aan de tools werkt, en die liep tegelijk.
  - /kosten/calculator/: stapnummer `.hc-nr` heeft 2,61:1 contrast.
  - /offerte-vergelijken/ (offertecheck): labels van 21–22 px hoog.
- **Foto's van 1600 px:** zijn tot 440 kB groot en worden op een retina-desktop geladen. Een tussenmaat van 1200w zou schelen.
  Dat vraagt nieuwe bestanden in `fotos/` en dus een grotere repo. Eerst overleggen.
- **`style.css` (79 kB, gzip 18 kB):** laadt op elke pagina. Per pagina wordt maar een deel gebruikt. Opsplitsen betekent `assets.py`
  herschrijven en dat valt buiten deze ronde.
- **Lighthouse:** draai het een keer op de live site na de livegang, bijvoorbeeld via PageSpeed Insights. Dan zijn er echte
  veldcijfers (CrUX) voor LCP en INP.
