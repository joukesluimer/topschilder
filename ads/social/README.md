# Social ads Topschilder.nl (Meta, ronde 6)

Vijf concepten voor Facebook en Instagram, elk in drie formaten. Alles staat klaar om zelf te
uploaden in Meta Ads Manager. Er staat niets live en er is geen account aangemaakt.

| Map | Invalshoek | Landingspagina |
|---|---|---|
| `vergelijken/` | Tot 3 offertes, gratis en vrijblijvend | `/offerte-aanvragen/` |
| `prijs/` | Wat kost buitenschilderwerk echt? (richtprijzen uit `kosten_data.py`) | `/kosten/huis-schilderen/` |
| `onderhoud/` | Is jouw kozijn aan de beurt? Plan voor het buitenseizoen | `/onderhoudscheck/` |
| `visie/` | De juiste schilder, een eerlijke prijs | `/actie/buitenschilderwerk/` |
| `gevelkleur/` | Zie je huis in een nieuwe kleur | `/tools/gevelkleur/` |

Per map: drie PNG's (1080×1080, 1080×1350, 1080×1920), de HTML-bronnen in `html/` en
`teksten.md` met primaire teksten, kop, beschrijving, CTA, doel-URL's met UTM, doelgroep en A/B-test.
Het overzicht van alles naast elkaar: `index.html` (open het lokaal in de browser). Daar kun je
ook de veilige zones van stories/reels aanzetten.

## Opnieuw maken

```bash
python3 ads/social/maak_ads.py
```

Of één concept: `python3 ads/social/maak_ads.py prijs`. Het script gebruikt headless Chrome.
Verandert een prijs in `kosten_data.py`, pas dan het concept `prijs` in `maak_ads.py` aan en render opnieuw.

## Keuzes

- **Beeld**: alleen eigen materiaal. De 3D-renders van de tools (`fotos/renders/tool-*.webp`) en de
  getekende gevel uit `gevelkleur.py`. De stockfoto's in `fotos/` zijn CC BY of CC BY-SA. Daarvoor
  moet de maker genoemd worden, en bij BY-SA is onduidelijk of een advertentie een bewerking is.
  Bij twijfel geen foto, dus die zitten er niet in.
- **Markering**: renders klein gemarkeerd als "Illustratie (3D-render)", de tekening als "Illustratie".
  Het label staat onderaan het beeld, zodat het in stories niet onder de profielbalk valt.
- **Weinig tekst in beeld**: kop, één regel en de knop. De rest staat in de advertentietekst.
- **Stories/reels**: kop, logo en knop staan tussen 270 px vanaf boven en 480 px vanaf onder.
  Onderin staat alleen een oranje band als decoratie.
- **Claims**: geen sterren, reviews, aantallen of "beste". "Tot 3 offertes" en "gratis en vrijblijvend"
  zoals op de site. Prijzen alleen als richtprijs, inclusief materiaal en btw.
- **Geen persoonlijke aannames**: we vragen of een kozijn aan de beurt is. We zeggen niet dat de lezer
  een huis heeft of wat de staat ervan is.

## Voor je live gaat (zelf doen)

1. Controleer in Ads Manager of de speciale advertentiecategorie **Huisvesting** geldt
   (woningonderhoud valt er waarschijnlijk onder). Dan geen richten op leeftijd, geslacht of postcode,
   en een straal van minimaal ongeveer 25 km.
2. Controleer dat de Meta-pixel en de cookiebanner op de site werken, en dat de landingspagina's live zijn.
3. Upload per concept de drie formaten als één advertentie met *plaatsingsspecifieke* beelden.

`ads/` komt niet in `site/`: `build.py` kopieert alleen `fotos/`, `vendor/` en `merk/`.
