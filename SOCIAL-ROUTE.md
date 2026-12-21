# Social-route (december 2026)

Een complete route voor advertenties op Facebook, Instagram en TikTok, van advertentie tot telling in TopCRM.
**Er staat niets live.** Er is niets geüpload, er is geen advertentieaccount aangemaakt en er is niets in
Supabase veranderd. De pagina's hieronder bestaan pas op topschilder.nl als deze branch live gaat.

## Twee routes

### Huiseigenaren die een schilder zoeken (tabel `leads`)

| Advertentie | Onderwerp in TopCRM | Landingspagina (noindex) | Beeld |
|---|---|---|---|
| 1. Tik je huis aan | `klikhuis` | `/actie/klik-je-huis/` (bestond al) | Tekening van het huis van die pagina |
| 2. Keuken spuiten | `keuken` | `/actie/social/keuken/` (nieuw) | Tekening keuken, voor en na |
| 3. Binnen in de winter | `winter` | `/actie/social/binnen-in-de-winter/` (nieuw) | Tekening kamer van /actie/klik-je-huis/ |
| 4. Kozijnen vóór de zomer | `kozijnen` | `/actie/social/kozijnen-voor-de-zomer/` (nieuw) | 3D-render `tool-onderhoud` |
| 5. Samen met de buren | `buren` | `/actie/met-de-buren/` (bestond al) | 3D-render `tool-inspiratie` |

Beelden, teksten en doel-URL's: `ads/social-route/` (overzicht: `ads/social-route/index.html`).

### Schilders die aanvragen willen (tabel `schilders`)

| Advertentie | Onderwerp in TopCRM | Landingspagina (noindex) |
|---|---|---|
| 1. Eerste 3 aanvragen gratis | `eerste3` | `/actie/schilder-worden/` (bestond al) |
| 2. Gat in je winteragenda | `winteragenda` | `/actie/social/schilder-winteragenda/` (nieuw) |
| 3. Kies zelf je plaatsen | `zelfkiezen` | `/actie/social/schilder-eigen-plaatsen/` (nieuw) |
| 4. Eerlijk: we zijn nieuw | `eerlijk` | `/actie/social/schilder-nieuw/` (nieuw) |

De advertenties, teksten en doelgroep voor schilders staan **niet** in deze openbare repo, maar in de lokale
wervingsmap (`social-route/`). Alleen de landingspagina's staan hier, want die worden toch openbaar.

## Wat er per advertentie is

- Vier formaten: feed 1:1, feed 4:5, stories/reels 9:16 en een aparte TikTok-versie 9:16. Bij TikTok staan
  knop en logo links, zodat de knoppen van TikTok aan de rechterkant ze niet bedekken.
- Beeld: eigen tekening ("Illustratie") of 3D-render ("Illustratie (3D-render)"). Geen stockfoto's.
- `teksten.md`: drie primaire teksten (maximaal 125 tekens, zodat Meta ze niet afkapt), kop, beschrijving,
  knop, TikTok-tekst, doel-URL, seizoen, campagnedoel, A/B-test en doelgroep.
- Het script controleert elke tekst op de verboden woorden uit TopCRM (geen "beste", "garantie", reviews,
  "onze schilders" en de andere woorden van de verboden lijst) en op lengte. Bedragen komen uit `kosten_data.py`.

## De landingspagina past bij de advertentie

Elke nieuwe pagina heeft dezelfde kop als de advertentie en hetzelfde beeld: de tekening naast de kop
(alleen op desktop, op mobiel staat het formulier zo hoger) of de render als achtergrond. De tekeningen komen uit
`social_route.py`, en zowel de site als de advertenties gebruiken die. Pas je een tekening aan, dan
veranderen beide mee na `python3 build.py` en `python3 ads/social-route/maak_route.py`.

De varianten zijn gemaakt van de bestaande pagina's. Het formulier, de prijzen, de FAQ en `?regio=` werken dus
hetzelfde. `/actie/schilder-worden/` is niet veranderd. `schilder_kaart.py` heeft er alleen een functie
`actie_schilder()` bij, zodat er varianten van kunnen bestaan.

## UTM-schema

| Parameter | Meta (Facebook en Instagram) | TikTok |
|---|---|---|
| `utm_source` | `facebook` | `tiktok` |
| `utm_medium` | `paid` | `paid` |
| `utm_campaign` | **de campagnecode uit TopCRM**, bijvoorbeeld `k12-keuken-almere` | idem |
| `utm_content` | `{{ad.name}}` (Meta vult de naam van de advertentie in) | `<concept>_tiktok` |
| `regio` | optioneel: plaats-slug als de advertentie op één plaats richt | idem |

- `utm_source` en `utm_medium` voor Meta zijn dezelfde als in TopCRM (`campagne.KANALEN["meta"]`).
  Ronde 6 gebruikte `paid_social`. TopCRM telt alleen op `utm_campaign`, dus oude links blijven tellen, maar gebruik vanaf nu `paid`.
- Een campagnecode ziet er zo uit: `k` (klussen) of `s` (schilders), het nummer, het onderwerp en de plaats(en):
  `k12-keuken-almere`, `s7-winteragenda-sliedrecht`, `k13-kozijnen-3-plaatsen`. Het nummer krijg je pas als je de campagne opslaat in TopCRM.
- **Let op:** TopCRM maakt zelf ook een link, maar die wijst naar de standaardpagina van het onderwerp
  (bijvoorbeeld `/actie/keuken-spuiten/`). Gebruik voor deze route de pagina uit de tabellen hierboven. Het tellen
  gaat goed met beide, want het CRM kijkt alleen naar `utm_campaign`.
- Een URL maken: open `ads/social-route/index.html`, vul de code in en kopieer de URL. Of kijk in `teksten.md` en vervang `CODE`.

## Zo wordt er gemeten: van klik tot telling

1. **Klik.** Iemand klikt op de advertentie en komt op bijvoorbeeld
   `/actie/social/keuken/?utm_source=facebook&utm_medium=paid&utm_campaign=k12-keuken-almere&utm_content=…`.
2. **Bewaren.** `app.js` (`captureAttribution`) slaat de UTM's op in de browser (localStorage, 90 dagen).
   Komt iemand later via een andere weg terug en vraagt dan pas aan, dan telt de advertentie dus nog mee.
   Een nieuwe klik met UTM's overschrijft de oude.
3. **Aanvraag.** Bij het versturen gaan `utm_source`, `utm_medium` en `utm_campaign` mee naar Supabase
   (`leads` voor huiseigenaren, `schilders` voor schilders), en ook `bron_url`: het pad van de landingspagina.
   Daaraan zie je welke advertentie het was. Make krijgt dezelfde gegevens voor de bevestigingsmail.
4. **Telling in TopCRM.** Onder *Campagnes → Mijn campagnes* telt het CRM alle aanvragen (of aanmeldingen) waarvan
   `utm_campaign` gelijk is aan de code van de campagne. Je ziet reacties, geldige reacties, omzet uit toewijzingen
   en, als je na afloop de echte kosten invult, de kosten per reactie. Het CRM herinnert je eraan te stoppen, de kosten
   in te vullen en te beslissen of je de campagne herhaalt.
5. **In Meta of TikTok.** Klikken, kosten en welk formaat het best werkt zie je daar. De pixel stuurt `Lead` alleen als
   de bezoeker cookies heeft geaccepteerd, dus Meta telt minder aanvragen dan TopCRM. **TopCRM is leidend.**

Wat er niet wordt opgeslagen:
- `utm_content` gaat niet naar Supabase (daar is geen kolom voor en die is bewust niet aangemaakt). Formaten vergelijk
  je dus in Meta of TikTok, en concepten in TopCRM via de code of `bron_url`.
- Zonder UTM's maar met `fbclid` wordt het `utm_source=facebook`, `utm_medium=fbclid`, zonder campagne. Die
  aanvraag telt dan niet mee bij een campagne. **Zet daarom altijd de UTM's in de advertentie.**
- De trechtertelling op de site (`trechter`) zet `utm_source=tiktok` onder "campagne", niet onder een eigen kanaal.

## Getest (21 december 2026)

- `python3 build.py` en `python3 verify.py`: ✅ ALLES OK. 310 indexeerbare pagina's. De zes nieuwe pagina's hebben
  noindex en staan niet in de sitemap.
- De meetproef: alle 29 pagina's zijn onveranderd, `meetproef.txt` is niet gewijzigd. De bestaande /actie/-pagina's zijn byte voor byte gelijk aan
  de pagina's van vóór deze ronde.
- Formulieren getest met een onderschepte `fetch` en `sendBeacon`. Er is niets naar Supabase of Make gegaan en de browseropslag
  is daarna leeggemaakt.
  - `/actie/social/keuken/?regio=almere&utm_source=facebook&utm_medium=paid&utm_campaign=k12-keuken-almere`:
    het verzoek naar `rest/v1/leads` en het verzoek naar Make bevatten `utm_campaign=k12-keuken-almere`,
    `bron_url=/actie/social/keuken/`, de plaats Almere (al ingevuld via `regio`) en dienst Spuitwerk. De bevestiging "Aanvraag ontvangen" verscheen.
  - `/actie/social/schilder-winteragenda/?utm_source=tiktok&…&utm_campaign=s7-winteragenda-sliedrecht`: het verzoek
    naar `rest/v1/schilders` en Make met de juiste UTM's en `bron_url`. De bevestiging "Aanmelding ontvangen" verscheen.
- Bekeken op desktop en mobiel (375 px).
- Niet getest: echte verzending, de import in Ads Manager of TikTok, en of Meta de categorie Huisvesting oplegt.

## Voor je live gaat (zelf doen)

1. Zet deze branch live (samen met de andere rondes). Zonder dat bestaan de `/actie/social/`-pagina's niet.
2. Maak per advertentie een campagne in TopCRM: onderwerp zoals in de tabel, kanaal *Facebook en Instagram* en de plaatsen.
   Sla hem op en neem de code over.
3. Kijk in Ads Manager of de speciale categorie **Huisvesting** geldt voor de route voor huiseigenaren. Dan kun je niet richten op leeftijd of postcode en
   is de straal minimaal ongeveer 25 km. De doelgroep in `teksten.md` houdt daar rekening mee.
4. Upload per advertentie de formaten als één advertentie met beelden per plaatsing. Gebruik op TikTok de TikTok-versie.
5. Zet de campagne in TopCRM op *Loopt* als hij start en vul na afloop de echte kosten in.

## Opnieuw maken

```bash
python3 build.py
```

```bash
python3 ads/social-route/maak_route.py
```

```bash
python3 ads/social-route/maak_route.py --check
```

Waarschuwing voor wie na mij komt: `python3 meetproef.py` legt de stand **altijd** opnieuw vast, ook als je er een argument
achter zet. Met een verkeerd argument wordt `meetproef.txt` leeggemaakt. Controleer daarna `git diff meetproef.txt`.

## Bestanden

- `social_route.py`: de route (`ROUTE`), het UTM-schema (`UTM`, `link()`), de tekeningen en de zes varianten.
- `schilder_kaart.py`: nieuw is `actie_schilder()`. De uitvoer van `/actie/schilder-worden/` is gelijk gebleven.
- `build.py`: één import en één aanroep (`build_social_route`).
- `ads/social-route/`: `maak_route.py`, per advertentie de PNG's, de HTML-bronnen en `teksten.md`, plus `index.html`.
- `ads/social/maak_ads.py`: `ad_html` gebruikt nu ook `beeld_html` als die er is. Ronde 6 blijft verder hetzelfde.
