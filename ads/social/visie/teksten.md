# 4. De visie: de juiste schilder voor een eerlijke prijs

Social ad voor Meta (Facebook en Instagram). Klaar om zelf te uploaden; niets staat live.

## Beelden

- Feed 1:1: `topschilder-visie-feed-1080x1080.png`
- Feed 4:5: `topschilder-visie-portret-1080x1350.png`
- Stories/Reels 9:16: `topschilder-visie-story-1080x1920.png`

Render 'ladder tegen gevel met verfblik' (tool-weer), gemarkeerd als Illustratie (3D-render). Donkere huisstijl.

## Campagnedoel

Leads (aanvragen) naar de actiepagina voor buitenschilderwerk.

## Primaire tekst (3 varianten)

**Variant 1** (182 tekens)

> Een goede schilder wil schilderen, niet de hele dag offertes rondbrengen. Wij brengen je in contact met schilders uit je regio. Jij vergelijkt hun offertes en kiest. Gratis voor jou.

**Variant 2** (142 tekens)

> Eerlijke prijzen ontstaan als je kunt vergelijken. Vraag tot 3 offertes aan bij echte vakmensen uit je regio en zie zelf wat je klus waard is.

**Variant 3** (164 tekens)

> Schilders doen hun vak, wij zorgen voor het contact. Jij krijgt tot 3 offertes, vergelijkt ze rustig en kiest wie bij je past. Zonder kosten en zonder verplichting.

## Kop en beschrijving

- Kop: **De juiste schilder, eerlijke prijs** (34 tekens)
- Beschrijving: **Vergelijk tot 3 offertes** (24 tekens)

## CTA-knop

**Offerte aanvragen** (standaardknop in Meta)

## Doel-URL met UTM

Per plaatsing een eigen `utm_content`, zodat je in de leads ziet welk formaat werkt:

```
https://topschilder.nl/actie/buitenschilderwerk/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_visie&utm_content=visie_feed_v1
https://topschilder.nl/actie/buitenschilderwerk/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_visie&utm_content=visie_portret_v1
https://topschilder.nl/actie/buitenschilderwerk/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_visie&utm_content=visie_story_v1
```

Met regio in de kop (alleen deze vaste waarden werken):

```
https://topschilder.nl/actie/buitenschilderwerk/?utm_source=facebook&utm_medium=paid_social&utm_campaign=ts_r6_visie&utm_content=visie_feed_v1&regio=flevoland
```

Of laat Meta het invullen: zet bij *URL-parameters* in Ads Manager
`utm_source={{site_source_name}}&utm_medium=paid_social&utm_campaign=ts_r6_visie&utm_content={{ad.name}}`
en gebruik als website-URL alleen `https://topschilder.nl/actie/buitenschilderwerk/`. Zonder UTM legt de site `fbclid` vast als bron facebook.

## Doelgroep-suggestie

**Let op, eerst checken in Ads Manager:** advertenties over woningonderhoud vallen bij Meta waarschijnlijk
onder de speciale advertentiecategorie *Huisvesting*. Dan kun je niet op leeftijd, geslacht of postcode richten,
is de kleinste straal rond een plaats ongeveer 25 km en zijn veel interesses uitgeschakeld. De suggestie hieronder
past binnen die grenzen.

Nederland of per regio (straal ≥ 25 km). Met ?regio=flevoland, gooi, veluwe of noordoostpolder in de URL zet de actiepagina de regio in de kop; maak dan per regio een aparte advertentieset.

## A/B-testidee

**Verhaal**: tekst 1 (vakman-kant: 'een goede schilder wil schilderen') tegen tekst 2 (klant-kant: 'eerlijke prijzen ontstaan als je kunt vergelijken'). Zelfde beeld en kop. Meet kosten per aanvraag.

## Gecontroleerd

- Geen sterren, reviews, aantallen of 'beste'.
- 'Tot 3 offertes' en 'gratis en vrijblijvend' komen overeen met de site (maximaal 3 schilders, gratis voor de klant).
- Weinig tekst in beeld: kop, één regel en de knop.
- Renders gemarkeerd als Illustratie (3D-render); de tekening als Illustratie.
