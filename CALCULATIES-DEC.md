# Ronde calculaties december 2026

Doel: alle prijsberekeningen op topschilder.nl realistischer en onderling gelijk maken.
Stand: 21 december 2026, branch `claude/ts-calc-dec-c8e5ef`, vanaf de live-stand van 21 december.
Niets is live gezet, gepusht of in Supabase gezet.

Het volledige bronnenonderzoek, met per getal de bron, de URL, de datum en incl. of excl. btw,
staat in [CALCULATIES-DEC-BRONNEN.md](CALCULATIES-DEC-BRONNEN.md).

## In het kort

- **Eén rekenmodel.** De vijf prijstools rekenden elk op hun eigen manier. Het gaat om de verfcalculator, de huiscalculator, klik-je-huis, de snelle prijsindicator op /prijzen/ en de offertecheck. Nu halen ze hun banden en rekenregels uit `prijsmodel.py`. Dezelfde rekenregel draait als JavaScript in de browser (`window.TSPrijs`, inline meegebouwd). De klusprijzen zelf komen nog steeds van de kostenpagina's.
- **Realistischer rekenen.** Nieuw zijn: de staat van het werk (goed, normaal, slecht), het aantal lagen, hoogte binnen, voorstrijk op kaal stucwerk, een minimumbedrag per klus en boeidelen per meter. De offertecheck geeft nu ook een oordeel over boeidelen, glaslatten en kitwerk.
- **Consistentie getest.** `tests/test_prijzen.py` telt 22 tests. Ze laten zien dat dezelfde klus in elke tool en op elke kostenpagina dezelfde richtprijs geeft, en dat de JS-versie exact rekent als de Python-versie. De tests zoeken ook naar prijzen in de teksten zonder bekende bron.
- **Uitleg bij elke tool.** Elke tool legt nu kort uit hoe de prijs tot stand komt.
- **De 29 meetproefpagina's zijn ongewijzigd.** `meetproef.controleer()` meldt geen afwijkingen. Waar de bronnen vinden dat een vastgezette kostenpagina scheef zit, staat dat hieronder als advies voor na 20 januari 2027.

## Hoe de prijs nu tot stand komt (alle tools)

1. **Band per eenheid** van de kostenpagina, bijvoorbeeld buitenkozijn €90–€190, inclusief materiaal en 9% btw.
2. **Staat van het werk**, als die gekozen is:
   - goed = onderste helft van de band;
   - normaal = het middelste deel (25–75%);
   - slecht = bovenste helft.

   Zonder keuze zie je de hele band. Zo blijft elke uitkomst binnen de prijs van de kostenpagina. Steiger, houtrot en uurloon veranderen niet mee.
   *Toetsing:* Offerteadviseur noemt voor een radiator €75–125 in goede staat en €125–225 in slechte staat. Dat is precies de onderste en de bovenste helft. Voor een slecht onderhouden gevel noemt Offerteadviseur €40–65 tegen gemiddeld €20–40 per m². Een vast percentage per klasse vonden we bij geen enkele bron. De verdeling in helften is dus onze eigen keuze.
3. **Lagen**, alleen bij muren en plafonds binnen. De band geldt voor 2 lagen. Bij 1 laag rekenen we ×0,8, want afplakken en afdekken blijven nodig. Bij 3 lagen ×1,2.
   *Bron:* Offerteadviseur (04-02-2026) noemt een extra laag of kleurwissel +€3–6/m². Op een band van €10–22 is dat +20–35%. Wij nemen de onderkant: +20%. De korting voor 1 laag is een eigen inschatting.
4. **Hoogte binnen.** In een ruimte hoger dan 3 m rekenen we ×1,2 voor de rolsteiger en het werk op hoogte.
   *Bron:* Boels verhuurt een rolsteiger vanaf €121 per week, excl. btw. De opslag van 20% is een eigen inschatting.
5. **Regio:** PRIJSINDEX per provincie, ongewijzigd.
   *Bron:* een schildersspecifieke regiobron bestaat niet. Volgens Knab rekenen zzp'ers in Utrecht het hoogst en zitten Noord- en Zuid-Holland boven het gemiddelde. Dat klopt met de richting van onze index, maar het blijft een eigen inschatting. Zo staat het ook op de site.
6. **Btw:** 9% over alles, ook over de verf. Bij een woning jonger dan 2 jaar ×1,21/1,09.
7. **Afronding:** elke regel op €5, het totaal op €10.
8. **Minimum per klus:** €190–€340 inclusief btw. Dat is een halve werkdag (4 uur × €45–65) plus voorrijkosten van €0–50, keer 1,09.
   *Bron:* Homedeal (13-10-2025) noemt "minimale kosten" €220 en Offerteadviseur (04-02-2026) €150. Een harde minimumregel vonden we niet, dus de halve dag is een eigen inschatting.

## Oud tegen nieuw

| Onderdeel | Oud | Nieuw | Bron en datum |
|---|---|---|---|
| Rekenregel tools | Elke tool een eigen formule (`n × band`) | `prijsmodel.py` en `window.TSPrijs`: één regel voor alle tools | – |
| Staat van het werk | Niet in de berekening, alleen in tips | Keuze goed / normaal / slecht / weet ik niet in de huiscalculator, verfcalculator en klik-je-huis | Offerteadviseur radiator (04-02-2026) en gevel (08-04-2026), Homedeal deuren (17-07-2025) |
| Lagen (verfcalculator, laten doen) | Telde niet mee voor de schildersprijs | 1 laag ×0,8, 3 lagen ×1,2 | Offerteadviseur muur (04-02-2026): extra laag +€3–6/m² |
| Hoge ruimte (> 3 m) | Telde niet mee | ×1,2 voor die ruimte | Boels rolsteiger (geen datum), eigen inschatting |
| Kaal stucwerk (verfcalculator, laten doen) | Alleen voorstrijk in de boodschappenlijst | +€2–4/m² voorstrijken in de schildersprijs | Kostenpagina binnenschilderwerk (eigen inschatting, al op de site) |
| Minimum per klus | Geen: 1 binnendeur gaf €65–140 | €190–€340, met uitleg bij het totaal | Homedeal (13-10-2025), Offerteadviseur (04-02-2026), uurtarief en voorrijkosten hieronder |
| Voorrijkosten (/kosten/schilder-uurtarief/, /prijzen/, plaatspagina's) | €35–75 | €0–50; binnen hun eigen gebied rekenen veel schilders niets | Slimster houtrot (09-12-2026): €0–50; Werkspot (zoeksnippet): €20–50 |
| Uurloon in PRIJSBANDEN (offertecheck, onderhoudskalender) | €45–68 | €45–65, gelijk aan /kosten/schilder-uurtarief/ | Knab 2026: zzp-schilder gemiddeld €47 excl. btw; Slimster (10-12-2026): binnen €30–45, buiten €40–55, incl. btw |
| Boeidelen (huiscalculator) | Geen prijs ("in de offerte") | €25–55 per meter. Standaard 12, 22 of 40 m per woningtype, zoals op /kosten/boeidelen-schilderen/ | Geen openbare schilderprijs per meter gevonden; de band van de kostenpagina is een eigen inschatting |
| Offertecheck: boeidelen, glaslatten, kitwerk | "Geen richtprijs" | €25–55, €8–20 en €6–15 per meter | Kostenpagina's boeidelen en buitenschilderwerk |
| Binnendeur in de verfcalculator | €65–185 (kwast en spuiten door elkaar) | €65–140 met de kwast, gelijk aan de huiscalculator en klik-je-huis | Trustoo (11-12-2026): binnendeur €80–150; Homedeal (17-07-2025): voorbeeld €125 per deur |
| Verf per liter (verfcalculator, zelf doen) | Muur en plafond €8–15, grondverf €24–40, lak €24–40 | Muur en plafond €6–15, grondverf €23–35, lak €30–65 | Praxis (gelezen 21-12-2026): Histor grondverf €22,72–28,40/l, Histor houtlak €64–80/l in 250 ml; Gamma (zoeksnippet): Flexa Powerdek €6,90/l, Strak op de Muur €14,50/l |
| Rendement verf | Muur 9, plafond 8, voorstrijk 10, grond 11, lak 13 m²/l | Ongewijzigd: valt binnen de bronnen | Praxis klustip, Histor-productpagina's (grond 16, lak 12), Sikkens TI-bladen (muur 9–11, lak 10–14) |
| Snelle prijsindicator, spuitwerk | Uitleg ging over keukenfronten, maar rekende met de deurprijs €95–185 | Uitleg: prijs per gespoten deur. Minimum per klus en uitleg toegevoegd | – |
| Rekenvoorbeelden op kostenpagina's | Niet afgerond (plafond 12 m²: €144–264) | Afgerond op €5 zoals de tools (€145–265). De vastgezette pagina's gaven al veelvouden van 5 en zijn niet veranderd | – |
| Behang verwijderen (/schilderwerk/behangen/) | €4–9/m² | €4–10/m², gelijk aan /kosten/binnenschilderwerk/ | Kostenpagina binnenschilderwerk |
| Btw | 9% inclusief verf | Ongewijzigd, nu met bron per tool | Belastingdienst, "Btw-tarief schilderen": de gebruikte materialen vallen ook onder 9%, inclusief verfproducten. Onder 21% vallen nieuwe houtdelen, kozijnen vervangen en glas zetten |

### Let op: btw op materiaal

De opdracht ging uit van "21% op materiaal". Dat klopt niet voor schilderwerk. De Belastingdienst
(pagina "Btw-tarief schilderen", zonder datum, gelezen 21-12-2026) zet de gebruikte materialen,
inclusief verfproducten, uitdrukkelijk onder 9%. 21% geldt voor herstel met nieuwe delen
(houten inzetstukken, onderdorpels), voor kozijnen vervangen, voor glas zetten, voor het deel van een pand
dat geen woning is (sinds 1-7-2025 splitsen) en voor los geleverd materiaal. Homedeal schrijft
"vaak 21%" op materialen. Dat is in strijd met de Belastingdienst. We houden daarom 9% over alles aan.

## Toetsing van de klusprijzen (niet veranderd)

Deze banden staan op kostenpagina's die tot 20 januari 2027 vastliggen, of worden daar direct van afgeleid.
Ze zijn daarom niet aangepast. De tools nemen ze over.

| Klus | Onze band | Wat de bronnen noemen | Oordeel / advies na 20-01-2027 |
|---|---|---|---|
| Muren en plafonds per m² | €10–22 | Trustoo (11-12-2026) €15–30 voor 2 lagen; Offerteadviseur €10–18 eenvoudig, €18–30 gemiddeld; Homedeal sausen €10–16 | Bovenkant wat laag. Advies: €12–25 |
| Plafond per m² | €12–22 | Trustoo (03-11-2026) €18–30; plafond witten €10–20 | Advies: €15–25 |
| Latex spuiten per m² | €6–15 | Slimster €5–20, Homedeal €6–12 | Goed |
| Buitenkozijn | €90–190 | Trustoo/Homedeal €50–100 per kozijn, maar hun complete voorbeelden zijn €150–225 per kozijn; Werkspot €50–150 | Ruim, met reden (voorwerk en kit). Goed |
| Binnenkozijn | €35–75 | Trustoo, Homedeal €35–75 | Goed |
| Binnendeur, kwast | €65–140 | Trustoo €80–150, Werkspot €70–120 | Goed |
| Deur spuiten | €95–185 | Geen bron gevonden | Eigen inschatting, blijft zo |
| Buitendeur | €100–185 | Trustoo €100–185, Homedeal €100–300 | Bovenkant mag naar €250 |
| Keukenfront | €45–95 | Homedeal €20–80 per front, naar maat | Iets hoog voor kleine fronten. Advies: €40–85 |
| Trap | €350–950 | Homedeal €300–800, Trustoo €180–550 | Open trap met spijlen verklaart de bovenkant. Goed |
| Radiator | €90–225 | Offerteadviseur €75–225 | Onderkant mag naar €75 |
| Gevel schilderen per m² | €20–40 | Slimster €25–40, Offerteadviseur €25–45, bij slecht onderhoud €40–65 | Advies: €25–45 |
| Dakkapel | €400–950 | Homedeal €400–930, inclusief steiger | Goed |
| Houtrot per plek | €50–275 | Slimster (09-12-2026) kleine plek €60–180, middelgroot €100–300; Homedeal staffel €50–150 per plek | Bovenkant dekt middelgrote plekken. Goed |
| Steiger of hoogwerker per gevel | €300–900 | Offerteadviseur €150–900 per klus; Boels hoogwerker vanaf €150 per dag excl. btw | Goed |
| Uurtarief | €45–65 excl. btw | Knab: zzp gemiddeld €47; consumentensites €35–60 | Goed. Per 1-1-2027 stijgt de cao met 3,7% (FNV 18-09-2026, CNV 22-09-2026) |
| Boeidelen, schutting beitsen | €25–55/m, €8–20/m² | Geen openbare bron | Eigen inschatting |

## Bestanden

- `prijsmodel.py`: nieuw. Banden, rekenregels, JS-versie en de banden voor de offertecheck.
- `huiscalculator.py`: keuze voor de staat, boeidelen met prijs, minimum, rekenen via TSPrijs, uitleg en FAQ.
- `verfcalculator.py`: keuze voor de staat, lagen, hoogte, voorstrijk en minimum in de schildersprijs, nieuwe literprijzen en uitleg.
- `actie_interactief.py`: klik-je-huis rekent via TSPrijs, met knoppen voor de staat, een melding bij een kleine klus en uitleg.
- `offerte_parser.js`: banden voor boeidelen, glaslatten en kitwerk.
- `build.py`: banden voor de offertecheck uit het model, met uitleg en tabel op /offerte-vergelijken/; rekenvoorbeelden afgerond op €5; voorrijkosten.
- `components.py` en `assets.py`: prijsindicator met minimum en de juiste uitleg bij spuitwerk.
- `kosten_data.py`: voorrijkosten op de uurtariefpagina; uurloon in PRIJSBANDEN €45–65.
- `data.py`: behang verwijderen €4–10.
- `tests/test_prijzen.py`: nieuw.

## Controle

```
python3 build.py && python3 verify.py      # ✅ ALLES OK
python3 -m unittest tests/test_prijzen.py  # 22 tests, OK
node tests/test_offerteparser.js           # 154 van 154 goed
```

`meetproef.controleer()` geeft een lege lijst: de 29 pagina's zijn onveranderd.
Wat er verder verandert: de 5 tools, /prijzen/, /schilderwerk/behangen/, /kosten/schilder-uurtarief/,
/kosten/plafond-schilderen/, /kosten/schutting-beitsen/ en andere niet-vastgezette kostenpagina's waar
voorbeelden afronden. Daarnaast verandert op de plaatspagina's de zin over voorrijkosten.

## Open punten

- De Supabase-functie `offertecheck` heeft eigen categorieën. Die gebruiken dezelfde sleutels als PRIJSBANDEN; de waarden staan niet in de functie. Er is daar niets aangepast.
- Na 20 januari 2027: de adviezen hierboven doorvoeren op de kostenpagina's. De tools volgen dan vanzelf.
- Werkspot- en Gamma-cijfers komen alleen uit zoeksnippets, omdat de sites de fetch weigerden. Ze tellen alleen als tweede bron.
