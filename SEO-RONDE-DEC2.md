# SEO-ronde december 2 (21 december 2026)

Branch `claude/ts-seo-dec-22f4d4`, gestart vanaf `ef493ac` (live). Niet gepusht en niet live.
`python3 build.py && python3 verify.py` geeft **✅ ALLES OK**. De 29 pagina's uit `meetproef.txt` zijn
onveranderd: `meetproef.py` schrijft precies hetzelfde bestand terug.

Gebruikt: eigen audit (`meten/seo_audit.py`) en Semrush-posities voor Nederland. Search Console is niet geopend.
De zoekcijfers staan bewust niet in dit verslag, omdat de repository openbaar is. Ze staan lokaal in de
gedeelde notities van deze sessies (`seo-ronde-dec2-cijfers.md`).

## Wat er veranderd is, en waarom

### 1. Datums in het schema en op de pagina klopten niet

- **"Bijgewerkt op" en `dateModified` gaven op alle 72 artikelen de builddatum.** Oorzaak: `write()` in
  `build.py` bepaalde de echte datum vóór `conversie.verrijk` en `visie.verrijk`. De vingerafdruk paste
  dan nooit bij `lastmod.txt`, dus viel hij steeds terug op vandaag. De datum wordt nu als laatste gezet.
  Gevolg: na livegang tonen artikelen hun echte bijwerkdatum, ook de proefpagina's. Dat is een datum
  en geen tekst, dus de meetproef telt het bewust niet mee.
- **`datePublished` van kennisbankartikelen** was overal 22 november, ook voor artikelen van 14 en 15
  december. Nu per artikel de eerste commit waarin het voorkomt (`kennisbank.py`, `GEPUBLICEERD_PER`).
- **Kleuradvies-artikelen** hadden geen `datePublished`. Nu 27 november (eerste commit).
- **Prijzen in het Service-schema** hadden geen eenheid: "lowPrice 12" las als de prijs van de hele klus.
  Nu met `UnitPriceSpecification` en `unitText` ("per m² plafond", "per deur") op kosten-, dienst- en
  plaats-dienstpagina's.

De audit meldt nu 0 schemafouten (was 9).

### 2. Interne links

| Pagina | Was | Nu | Wat |
|---|---|---|---|
| /voor-schilders/plaatsen/ | 1 link uit de inhoud | alle plaatspagina's, /werkgebied/ en de footer | Link in de footer onder "Schilders", een zin op /werkgebied/ en een kleine regel op elke plaatspagina: "Ben je zelf schilder in of rond {plaats}?" |
| /schilder-voor-vve-en-verhuur/ | geen link uit de kennisbank | link vanuit het VvE-artikel | In "Verder lezen" |
| 12 nieuwe artikelen met de minste links | 2 tot 3 | 4 tot 6 | Links in "Verder lezen" vanaf verwante artikelen |

De nieuwe links gaan alleen naar artikelen die in `_BUITEN_VERDELING` staan en komen alleen van artikelen
buiten de meetproef. Zo verschuift "Ook handig" nergens en blijven de proefpagina's gelijk.

### 3. Pagina's die bijna op pagina 1 staan (alleen buiten de meetproef)

Gekozen op zoekvragen waarvoor de pagina volgens Semrush net buiten of laag op pagina 1 tot 4 staat, met
de meeste zoekvolume en een lage moeilijkheid.

| Pagina | Zoekvragen | Wat er veranderd is |
|---|---|---|
| /kosten/plafond-schilderen/ | plafond schilderen, plafond (laten) witten kosten, plafond witten per m² | Titel "Plafond schilderen of witten: kosten per m² in 2026", kort antwoord bovenaan, tabel per kamer, secties "Plafond zelf witten" en "Zelf doen of laten doen?", 3 FAQ's |
| /kennisbank/behang-verwijderen/ | behang verwijderen, afstomen behang | Titel en description met "afstomen", secties over de behangstomer, afstomen of inweken (tabel) en behang van het plafond, 3 FAQ's. De FAQ over de kosten noemt nu €4–€10 per m² (stond al in het rekenvoorbeeld) |
| /kosten/schilder-uurtarief/ | schilder per uur inclusief btw | Titel "…prijs per uur incl. en excl. btw", description met het bedrag inclusief 9% btw, FAQ met 9% en 21% |
| /kennisbank/sikkens-sigma-of-histor/ | flexa of histor | Sectie "Flexa of Histor: wat is beter?" met tabel, FAQ "Is Histor van Flexa?" |
| /kennisbank/metaal-en-stalen-kozijnen-verven/ | balkonrailing verven (nu komt /kennisbank/ zelf naar boven) | Kop "Trap, balkonhek, balustrade of radiator", FAQ over het balkonhek |
| /kennisbank/kit-overschilderen/ | beglazingskit overschilderen | Kop "Beglazingskit: kit langs het glas", FAQ |
| /kennisbank/kast-en-meubels-verven/ | ikea kastje verven | Sectie "IKEA-kast of -kastje verven" per materiaal |
| /kennisbank/betonlook-verf/ | betonlook verf aanbrengen | Titel begint met "Betonlook verf aanbrengen" |

Er zijn geen nieuwe prijzen bedacht. Alle bedragen volgen uit de richtprijzen die al op de pagina's stonden
(plafond €12–€22 per m², uurtarief €45–€65, verbruik plafondverf 7–9 m² per liter uit /gids/verf-berekenen/).
Bij Flexa en Histor noemen we geen winnaar, net als in de rest van het artikel. Alle nieuwe FAQ's komen vanzelf
in het FAQPage-schema. De inhoud staat in `seo_dec2.py`.

### 4. Kleine techniek

- /schilder/bunschoten-spakenburg/buitenschilderwerk/: titel van 61 naar 51 tekens.
- /schilder/bunschoten-spakenburg/spuitwerk/: description van 113 tekens. Bij een lange plaatsnaam viel
  de laatste zin weg; nu komt er een kortere zin voor in de plaats.

## Gecontroleerd en in orde gelaten

- Dunne pagina's buiten de plaatspagina's: de kleinste inhoudspagina heeft ruim 800 woorden. Alleen
  hubs, juridische pagina's en contact zijn korter, en dat hoort zo.
- Overlap op "prijs per m²": /kosten/, /prijzen/ en de binnenschilderwerkpagina's linken al met duidelijke
  ankers naar /kosten/schilderen-per-m2/.
- HowTo-schema op kennisbankartikelen hoort bij de zichtbare sectie "Stap voor stap". Prima zo.
- Geen dubbele titels of H1's, klikdiepte maximaal 3, geen pagina's met minder dan 3 inkomende links.

## Bewust niet gedaan (wacht op de meting van januari)

- **Descriptions van kalkverf-of-krijtverf (161) en buitenmuur-verven (163)**: proefpagina's.
- **/schilderwerk/binnenschilderwerk/** heeft "kosten €10–€22 per m²" in de titel en concurreert daarmee
  met /kosten/binnenschilderwerk/ (groep C van de proef). Net als eerder bij buitenschilderwerk zou ik
  "kosten" daar weghalen, maar pas na de meting. Anders beïnvloed je de controlegroep.
- **Houtrot-titels** en **`_BUITEN_VERDELING` leegmaken**: staat al op de lijst voor na de meting.
- **Kansen op proefpagina's**: radiator verf (radiator-verven), gevelverf (buitenmuur-verven), schutting
  schilderen (beits-of-verf) en muur vocht (vochtige-muur). Na 20 januari zijn dat de eerste pagina's om op
  te pakken.
- **Plaatspagina's**: op "schilder {plaats}" en "schildersbedrijven {plaats}" staan de plaatspagina's nog
  laag, ook waar de concurrentie klein is. Een andere titel voor alle 35 plaatspagina's is een strategische
  keuze. Niet aangepast.

## Na livegang

1. Sitemap opnieuw indienen in Search Console.
2. Indexering aanvragen voor /kosten/plafond-schilderen/, /kennisbank/behang-verwijderen/,
   /kosten/schilder-uurtarief/ en /kennisbank/sikkens-sigma-of-histor/.
3. Over 3 tot 4 weken de posities van de zoekvragen hierboven opnieuw bekijken.

## Gewijzigde bestanden

`build.py` (datum na conversie en visie, links naar de kaart, Bunschoten, eenheid in het schema),
`components.py` (footerlink), `seo_extra.py` (kleuradvies-datum, eenheid in het schema),
`kennisbank.py` (`datePublished` per artikel), `kennis_artikelen.py` (links en koppeling met
`seo_dec2.py`), `kosten_data.py` (koppeling met `seo_dec2.py`), nieuw: `seo_dec2.py`, `lastmod.txt`.
