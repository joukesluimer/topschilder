# Tools-controle december (21-12-2026)

Branch `claude/ts-tools-check-9a3c55`, start op `claude/live-dec21` (b23c553). Niets live gezet, niets gepusht, niets in Supabase.

## Hoe getest

- `python3 build.py`, daarna `site/` geserveerd op 127.0.0.1 met een eigen testserver. Die server:
  - herschreef `config.js`, zodat Supabase, Make en de meldingsfunctie naar een lokaal nep-adres wezen;
  - zette een bewaker vóór alle scripts. Die blokkeerde elke POST naar een andere host en ving `sendBeacon` af.
  Alle 22 verzendingen kwamen lokaal aan. Er is niets naar buiten gegaan.
- Getest in de ingebouwde browser, op desktop en op 375 px. Met normale invoer, 0, leeg, heel groot, rare tekens, kapotte deellinks (`%E0`, `"]`, `__proto__`, `constructor`) en toetsenbordbediening. Na elke stap de console gelezen.
- Schilderweer haalt echte weerdata op (GET naar api.met.no); dat is alleen lezen.
- De pdf-test gebruikte twee pdf's die ik lokaal zelf heb gemaakt. Er is niets gedownload.

## Uitkomst per tool

| Tool | Getest | Gevonden | Status |
|---|---|---|---|
| Verfcalculator | ruimtes toevoegen en weghalen, 0, leeg, 100.000 m, deellink, offerteknop, plaatje | Browser liep vast bij grote maten (blikkenzoeker probeerde alle aantallen). Kapotte deellink (`%E0`) liet de tool crashen. | **Hersteld**. Zoeker geeft dezelfde uitkomst als eerst (vergeleken van 0,05 tot 120 l). |
| Huiscalculator | alle stappen, alle onderdelen, min/max, leeg, -5, 999999, regio, delen, opnieuw, naar offerte, deellink | `?woning=constructor` of `klus=__proto__` in de link gaf een crash. Optelling per regel klopt met het totaal. | **Hersteld** |
| Kleurenkiezer | 5 types × 5 delen × alle kleuren, stijlen, verras me, delen, plaatje, 172 kleuradvieslinks | Link met `gevel=__proto__` gaf een crash. | **Hersteld** |
| Kleuradvies | links naar de kleurenkiezer (172 stuks) | Alle kleur-id's bestaan. | In orde |
| Gevelkleur | 4 huizen, alle delen en kleuren, voorbeelden, A/B, zon, materiaal, png, 12 voorbeeldlinks | Kapotte deellink gaf crash bij het laden. `__proto__` werd als huistype geaccepteerd. Een voorbeeldlink liet een oude variant B staan, ook als die van een ander huis was. | **Hersteld** |
| Onderhoudscheck | 4 antwoordroutes, agenda (.ics), reset, naar offerte | Snel op "opnieuw" klikken gaf een fout bij de meternaald. Ingevulde formulierwaarden bestaan in het formulier. | **Hersteld** |
| Onderhoudskalender | 8 scenario's (achterstallig, nieuwbouw, transparant, onbekend, bouwjaar 1599), .ics, plaatje, deellink | Aanhalingsteken of `%E0` in de link gaf een fout. De uitkomsten volgen de termijnen. | **Hersteld** |
| Schilderweer | plaats kiezen, dagdetail, onbekende plaats in de link, locatie geweigerd en gedeeld | Geen fouten | In orde |
| Offertecheck | geplakte tekst, leeg, € 0, `<img onerror>`, 3000 posten, negatieve korting, eigen pdf, kapotte pdf, formulier | Zonder totaal in de tekst stond er "gelijk aan het totaal op de offerte". De parser had de som van de posten als totaal ingevuld. Geen XSS. | **Hersteld**: nu staat er dat er met de som wordt gerekend. |
| Plaatsenkaart schilders | plaats, schuif 5–40 km, plaats via Enter, chip weghalen, kaartdelen, formulierveld | Geen fouten | In orde |
| Klik je huis | alle 13 onderdelen, plus tot het maximum, alles weer uit, dienst en omschrijving in formulier | Geen fouten | In orde |
| Met de buren | invoer met `<b>`, `&` en aanhalingstekens, brief, kopiëren | Geen fouten. De tekst wordt veilig getoond. WhatsApp niet aangeklikt: dat opent een externe site. | In orde |
| Inspiratiegalerij | alle filters, reset, meer tonen, lightbox met pijltjes en Esc, 22 ankerlinks | Geen fouten | In orde |
| Kennisbank-zoeker | – | Bestaat niet | n.v.t. |
| Offerteformulieren | home, offerte-aanvragen, houtrot, actie/schilder, klik-je-huis, VvE-pagina, kort formulier | Alles verstuurt goed naar Supabase en Make (onderschept). Postcode, e-mail, telefoon en lege velden geven de juiste melding. Toetsenbord werkt (pijl, Tab, Enter, focus naar de volgende stap). | In orde |
| Aanmeldformulieren schilders | voor-schilders, plaatsen, schilder-worden | Geen fouten | In orde |
| Contact en offerte-check-formulier | verzenden | Geen fouten | In orde |
| Mobiel 375 px | 17 toolpagina's, ook ingevuld (A/B, uitkomst, kalender, offertecheck, weer) | Nergens horizontaal scrollen | In orde |
| Links in tool-scripts | alle `/pad/` en `#anker` in JS en inline scripts | Geen dode links | In orde |

`python3 build.py` en `python3 verify.py`: ✅ ALLES OK. De meetproef meldt 29 van 29 pagina's ongewijzigd, en `meetproef.txt` is niet aangepast.

## Nog open (niet hersteld)

1. **Oude omschrijving uit een andere tool.** Het formulier bewaart de omschrijving per tabblad (`ts_concept`). Wie eerst de huiscalculator gebruikt en daarna de verfcalculator, houdt "Via de huiscalculator…" in het tekstvak. De verfcalculator overschrijft alleen tekst die met "Verfcalculator" begint. De bezoeker ziet het tekstvak wel. Ik heb dit niet aangepast, omdat de formulierlogica bij de leads-sessie ligt.
2. **Prijs om na te kijken (voor de calculatiesessie), getallen niet aangepast.** In de onderhoudskalender kost een transparant systeem elke twee jaar een volle nieuwe laag tegen de woningprijs. Voor een vrijstaand huis is dat in 15 jaar €24.000 – €56.000. Dat lijkt hoog voor een beitsbeurt.
3. In het .ics-bestand van de onderhoudskalender worden lange regels niet afgebroken (de onderhoudscheck doet dat wel). De norm raadt afbreken aan; gangbare agenda's lezen het ook zo.
4. Een deellink van de kalender met een jaar dat niet in de lijst staat, valt stil terug op 2022, de standaardwaarde.
5. Lukt kopiëren naar het klembord niet, dan toont de kleurenkiezer `window.prompt`. Dat werkt in gewone browsers, maar niet in een ingesloten frame.
6. Het korte formulier (47 pagina's) heeft geen honeypot-veld `website`; de andere formulieren wel. Mogelijk is dat zo bedoeld.

## Gewijzigde bestanden

`verfcalculator.py`, `huiscalculator.py`, `kleuren_kiezer.py`, `gevelkleur.py`, `onderhoudscheck.py`, `onderhoudskalender.py` en `assets.py` (alleen het offertecheck-script). Alle wijzigingen zijn klein en lokaal. Prijzen en het rekenmodel zijn niet aangeraakt.
