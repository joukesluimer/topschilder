# Search Console-ronde (30 november 2026)

Branch `claude/ts-gsc`, gestart vanaf `ronde4`. Niet gepusht en niet live.
`python3 build.py && python3 verify.py` geeft **✅ ALLES OK** (291 URL's in de sitemap).

## Bevindingen uit Search Console

**Prestaties.** Er zijn pas gegevens vanaf 8 november 2026, dus 3 en 16 maanden geven hetzelfde beeld:
16 klikken, 16.700 vertoningen, CTR 0,1%, gemiddelde positie 61,6. De site is jong: Google laat
hem vaak zien, maar bijna altijd op pagina 4 tot 9.

Pagina's met de meeste vertoningen, met hun gemiddelde positie:

| Pagina | Vertoningen | Positie |
|---|---|---|
| /kosten/keuken-spuiten/ | 1.700 | 65 |
| /kosten/huis-schilderen/ | 841 | 43 |
| /kosten/ | 813 | 76 |
| /schilderwerk/buitenschilderwerk/ | 789 | 76 |
| /kosten/deuren-spuiten/ | 658 | 44 |
| /kosten/plafond-schilderen/ | 551 | 57 |
| /kosten/schilderen-per-m2/ | 432 | 34 |

**Kansen op plek 8 tot 20** (veel vertoningen, nog geen of weinig klikken):

| Pagina | Vertoningen | Positie | Zoekopdrachten |
|---|---|---|---|
| /kennisbank/sikkens-sigma-of-histor/ | 171 | 8,7 | sikkens of sigma, is flexa van sikkens (5 klikken, de beste pagina) |
| /kosten/boeidelen-schilderen/ | 122 | 8,2 | boeidelen vervangen kosten |
| /kennisbank/verf-bladdert-af/ | 117 | 24 | verf pelt, verf laat los, verf vergeelt |
| /kosten/radiatoren-schilderen/ | 35 | 20 | radiator spuiten (plek 13) |
| /inspiratie/monument/ | 55 | 29 | rijksmonument kleuren (plek 16) |
| /kosten/deuren-spuiten/ | | | deur spuiten kosten (plek 11), binnendeuren laten spuiten kosten (plek 6) |
| /kosten/huis-schilderen/ | | | kosten huis schilderen aftrekbaar (plek 9; de FAQ bestond al) |

Let op: een deel van de vertoningen op boeidelen en verfmerken komt van hele lange, kunstmatige
zoekvragen ("particuliere woningeigenaar in nederland met houten boeidelen ..."). Die komen
waarschijnlijk van AI-promptmeetsoftware en niet van echte bezoekers. De positie van 8,2 voor
boeidelen is daardoor te mooi.

**Indexering.** 279 pagina's geïndexeerd, 28 niet:
- 26 "Gevonden - momenteel niet geïndexeerd". Dat zijn vooral plaats-dienstpagina's, zoals
  houtrot-reparatie en zakelijk schilderwerk in Lelystad, Almere en Kampen, plus
  /fotoverantwoording/. De interne links zijn niet het probleem: deze pagina's hebben 8 tot 24
  interne links, de mediaan is 11. Google stelt het crawlen uit omdat het 210 vergelijkbare
  plaats-dienstpagina's ziet.
- 2 "Pagina met omleiding": http:// en www., dat is precies goed.
- Geen "Gecrawld - niet geïndexeerd", geen 404's, geen duplicaten en geen canonical-problemen.

**Overig.** Sitemap: succesvol, 291 ontdekte pagina's, laatst gelezen op 29 november. Core Web Vitals:
nog te weinig gebruiksgegevens. HTTPS: geen problemen. Broodkruimels: 27 geldig, 0 ongeldig.
Andere rapporten over gestructureerde gegevens toont Search Console niet.

## Wat ik heb aangepast, en waarom

| Pagina | Wijziging | Reden |
|---|---|---|
| /kosten/boeidelen-schilderen/ | Titel: "Boeidelen schilderen of vervangen: kosten per meter" | Er wordt gezocht op "vervangen"; de pagina behandelt dat al |
| /kosten/radiatoren-schilderen/ | Titel: "Radiator spuiten of verven: kosten per radiator 2026" | "radiator spuiten" staat op plek 13 |
| /kennisbank/sikkens-sigma-of-histor/ | Titel: "Sikkens of Sigma? Verschil met Histor en Flexa", plus de FAQ "Is Flexa van Sikkens?" | Precies de zoekvragen waarop de pagina staat |
| /kennisbank/verf-bladdert-af/ | Titel en description noemen nu ook "laat los" en "pelt". Nieuwe sectie over vergelen, blaasjes en luchtbellen, plus 2 FAQ's | Daar wordt op gezocht, maar het stond nog niet op de pagina |
| /kosten/deuren-spuiten/ | Description voor de kostenvragen, nieuwe sectie over garagedeuren en overheaddeuren, FAQ's over de voordeur en de garagedeur | Plek 6 tot 11 op de kostenvragen, en vertoningen op "overhead deuren spuiten" |
| /kosten/keuken-spuiten/ | Description noemt nu ook keukendeurtjes, plus FAQ's over keukendeurtjes en over lakken of spuiten | De pagina met de meeste vertoningen; "keukendeurtjes" en "laten lakken" kwamen er nauwelijks in voor |
| /inspiratie/monument/ | Titel: "Rijksmonument schilderen: kleuren en vergunning" | "rijksmonument kleuren" staat op plek 16 |
| Huisregels | "Onze schilders" (latex spuiten) en "onafhankelijke" (verfmerken) weggehaald | Die woorden mogen niet op de site staan |

Alle FAQ's komen automatisch in het FAQPage-schema. Alle titels zijn hooguit 60 tekens, alle descriptions 142 tot 152.
De prijzen komen uit wat er al op de site stond: per front, per deur, en de voordeur volgens de band van de offertecheck. Er
zijn geen nieuwe bedragen verzonnen. Voor de garagedeur staat bewust geen prijs, alleen "prijs op maat".

Canonicals en de sitemap waren al in orde. Daar is niets aan veranderd.

## Wat nog openstaat

1. **Live zetten**: alleen na jouw toestemming. Daarna in Search Console de sitemap opnieuw indienen
   en indexering aanvragen voor de 7 gewijzigde pagina's. Dat heb ik nu niet gedaan: de live site
   heeft deze wijzigingen nog niet.
2. **Plaats-dienstpagina's die niet geïndexeerd zijn (26).** Dit lost zich deels vanzelf op naarmate de
   site autoriteit krijgt. Wil je het versnellen, kies dan per plaats meer eigen inhoud, of zet
   zwakke combinaties (houtrot of zakelijk in kleine kernen) op noindex en haal ze uit de sitemap.
   Dat is een keuze voor de strategie.
3. **Hoofdpagina's met veel vertoningen op plek 40 tot 90** (keuken spuiten, huis schilderen,
   buitenschilderwerk, /kosten/, /prijzen/): daar helpen geen titels meer, daar zijn backlinks en
   tijd voor nodig. Op "buitenschilderwerk" concurreren /schilderwerk/buitenschilderwerk/ en
   /kosten/ met elkaar. Houd dat in de gaten als er meer data is.
4. Kijk over 4 tot 6 weken opnieuw in Search Console. Na 28 dagen zijn er genoeg gegevens om te zien of de
   CTR van de aangepaste titels beter is geworden.
