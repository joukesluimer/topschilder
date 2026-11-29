# 2. Prijsinzicht: wat kost buitenschilderwerk echt?

Social ad voor Meta (Facebook en Instagram). Klaar om zelf te uploaden; niets staat live.

## Beelden

- Feed 1:1: `topschilder-prijs-feed-1080x1080.png`
- Feed 4:5: `topschilder-prijs-portret-1080x1350.png`
- Stories/Reels 9:16: `topschilder-prijs-story-1080x1920.png`

Render 'jaren-30-woning met maatlijnen' (tool-calculator), gemarkeerd als Illustratie (3D-render). Bedragen in beeld komen uit kosten_data.py (kozijnen-schilderen en huis-schilderen).

## Campagnedoel

Verkeer of leads. Begin met verkeer naar de kostenpagina (die heeft een offerteformulier) en kijk hoeveel bezoekers doorklikken.

## Primaire tekst (3 varianten)

**Variant 1** (187 tekens)

> Wat kost buitenschilderwerk? Een buitenkozijn kost gemiddeld €90 tot €190. Voor de buitenkant van een tussenwoning reken je op €1.500 tot €3.500. Richtprijzen, inclusief materiaal en btw.

**Variant 2** (153 tekens)

> Weten wat een eerlijke prijs is voordat je een schilder belt? Bekijk de richtprijzen per kozijn en per woningtype, met wat de prijs hoger of lager maakt.

**Variant 3** (177 tekens)

> €90 tot €190 per buitenkozijn: dat is de richtprijs. Waar zit het verschil tussen een lage en een hoge offerte? Meestal in de staat van het hout en de steiger. Lees hoe het zit.

## Kop en beschrijving

- Kop: **Wat kost buitenschilderwerk?** (28 tekens)
- Beschrijving: **Richtprijzen per kozijn** (23 tekens)

## CTA-knop

**Meer informatie** (standaardknop in Meta)

## Doel-URL met UTM

Per plaatsing een eigen `utm_content`, zodat je in de leads ziet welk formaat werkt:

```
https://topschilder.nl/kosten/huis-schilderen/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_prijs&utm_content=prijs_feed_v1
https://topschilder.nl/kosten/huis-schilderen/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_prijs&utm_content=prijs_portret_v1
https://topschilder.nl/kosten/huis-schilderen/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_prijs&utm_content=prijs_story_v1
```

Of laat Meta het invullen: zet bij *URL-parameters* in Ads Manager
`utm_source={{site_source_name}}&utm_medium=paid_social&utm_campaign=ts_r6_prijs&utm_content={{ad.name}}`
en gebruik als website-URL alleen `https://topschilder.nl/kosten/huis-schilderen/`. Zonder UTM legt de site `fbclid` vast als bron facebook.

## Doelgroep-suggestie

**Let op, eerst checken in Ads Manager:** advertenties over woningonderhoud vallen bij Meta waarschijnlijk
onder de speciale advertentiecategorie *Huisvesting*. Dan kun je niet op leeftijd, geslacht of postcode richten,
is de kleinste straal rond een plaats ongeveer 25 km en zijn veel interesses uitgeschakeld. De suggestie hieronder
past binnen die grenzen.

Nederland, Advantage+ doelgroep. Dit is een 'bovenin de trechter'-ad: retarget daarna bezoekers van /kosten/ (aangepaste doelgroep via de pixel, 30 dagen) met concept 1 of 4.

## A/B-testidee

**Beeld met of zonder bedragen**: dezelfde ad, één keer met de twee prijskaartjes in beeld en één keer zonder (alleen de kop). Meet klikratio (CTR) en kosten per landingspaginaweergave.

## Bron van de bedragen

- `kosten_data.py`, slug `kozijnen-schilderen`: €90 – €190 per buitenkozijn.
- `kosten_data.py`, slug `huis-schilderen`, voorbeeld tussenwoning buitenkant: €1.500 – €3.500.
- Altijd als richtprijs, inclusief materiaal en btw. Past de site de prijzen aan, render dan opnieuw (`python3 ads/social/maak_ads.py prijs`).

## Gecontroleerd

- Geen sterren, reviews, aantallen of 'beste'.
- 'Tot 3 offertes' en 'gratis en vrijblijvend' komen overeen met de site (maximaal 3 schilders, gratis voor de klant).
- Weinig tekst in beeld: kop, één regel en de knop.
- Renders gemarkeerd als Illustratie (3D-render); de tekening als Illustratie.
