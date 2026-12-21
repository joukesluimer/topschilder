# Werkwijze: van aanvraag tot factuur

Je hebt gekozen voor **handmatig doorsturen**: elke aanvraag komt eerst bij jou binnen,
jij controleert hem en stuurt hem door. Dit is de vaste routine. Nieuwe velden en
overzichten komen uit `supabase_leadbeheer.sql` (één keer uitvoeren in de SQL Editor).

## 1. Nieuwe aanvraag (dagelijks, liefst binnen een paar uur)

1. Je krijgt de mail van Make. De aanvrager krijgt automatisch een bevestiging
   (zie `MAKE-BEVESTIGINGSMAIL.md`).
2. Supabase → Table Editor → view **`leads_te_verdelen`**. In de kolom
   `passende_schilders` staat welke actieve schilders in die plaats werken.
3. Snelle echtheidscheck: klopt het telefoonnummer (06 of vast, 10 cijfers)? Past de
   postcode bij de plaats? Geen dubbele aanvraag van dezelfde persoon? Twijfel je, bel
   dan de aanvrager kort: "Ik wil je aanvraag even checken voor ik hem doorzet."
4. Stuur de lead door naar maximaal drie schilders, met de mail hieronder.
5. Leg het vast in SQL (of via Table Editor → `lead_toewijzingen` → Insert row):

   ```sql
   insert into lead_toewijzingen (lead_id, schilder_id)
   values ('<lead-id>', (select id from schilders where bedrijfsnaam = 'Schildersbedrijf X'));
   ```

   Prijs en gratis tegoed vullen zich vanzelf in. De lead krijgt status `doorgestuurd`.
6. Geen passende schilder? Zet de status op `geen_schilder` en bel of mail de aanvrager
   eerlijk dat je in die plaats (nog) niemand hebt. Zo'n plaats is meteen een
   wervingsdoel (view `vraag_per_plaats`).

### Mail: lead doorsturen aan een schilder

**Onderwerp:** `Nieuwe aanvraag: [dienst] in [plaats]`

```
Hoi [voornaam],

Er is een nieuwe aanvraag binnen in jouw werkgebied:

  Klus:        [dienst] — [omvang]
  Plaats:      [plaats] ([postcode])
  Pand:        [pandtype]
  Planning:    [planning]
  Omschrijving:
  [omschrijving]

  Naam:        [naam]
  Telefoon:    [telefoon]
  E-mail:      [email]

Deze aanvraag gaat naar maximaal [1/2/3] schilders. Bel liefst vandaag nog: wie als
eerste belt, heeft een flinke voorsprong.

Klopt er iets niet (verkeerd nummer, dubbel, buiten je gebied)? Laat het binnen vijf
werkdagen weten, dan crediteren we hem.

[Dit is gratis lead [1/2/3] van 3. | Prijs: € [bedrag] excl. btw, op de maandfactuur.]

Groet,
[je naam]
Topschilder.nl
```

## 2. Nieuwe schilder aangemeld

1. Make stuurt jou de aanmelding.
2. Bel binnen één werkdag (dat belooft de site). Neem door:
   - plaatsen waar ze werken (de exacte plaatsnamen zoals klanten ze invullen);
   - welk werk wel en niet;
   - maximum aantal leads per maand; gedeeld of ook exclusief;
   - de prijzen en de drie gratis leads; betalen begint pas na een schriftelijk ja (zie hieronder);
   - het creditbeleid (melden binnen vijf werkdagen);
   - KvK en aansprakelijkheidsverzekering (laat een polis of bewijs mailen);
   - factuuradres.
3. Activeer in Supabase:

   ```sql
   update schilders set actief = true, plaatsen = '{Zeewolde,Harderwijk}',
          max_leads_per_maand = 10, factuur_email = 'administratie@...',
          gestart_op = current_date
    where bedrijfsnaam = 'Schildersbedrijf X';
   ```

4. Stuur de welkomstmail.

### Mail: welkom

**Onderwerp:** `Welkom bij Topschilder.nl`

```
Hoi [voornaam],

Leuk dat je meedoet. Zoals besproken:

  Werkgebied:     [plaatsen]
  Soort werk:     [diensten]
  Maximum:        [aantal] aanvragen per maand
  Prijs per lead: binnen € 22 | spuitwerk € 26 | houtrot € 28 | buiten € 38 |
                  zakelijk/VvE € 55 (excl. btw; exclusief = dubbel)
  Gratis:         je eerste 3 aanvragen. Daarna betaal je pas als je zelf
                  mailt dat je door wilt

Hoe het werkt:
- Aanvragen komen per mail van dit adres. Bel de klant liefst dezelfde dag.
- Klopt een aanvraag niet? Meld het binnen vijf werkdagen, dan crediteren we hem.
- Agenda vol? Laat het weten, dan pauzeren we tot je weer ruimte hebt.
- Je krijgt aan het begin van de maand één factuur over de vorige maand.

Vragen? Beantwoord gewoon deze mail of bel [je nummer].

Groet,
[je naam]
Topschilder.nl
```

### Na de derde gratis lead: eerst een ja

De site en de voorwaarden beloven dat een schilder niet vanzelf gaat betalen. De database
weet dat niet en rekent vanaf de vierde lead gewoon een prijs. Zet de schilder daarom direct
na zijn derde gratis lead op pauze:

```sql
update schilders set actief = false where bedrijfsnaam = 'Schildersbedrijf X';
```

Mail hem: "Je drie gratis aanvragen zijn op. Wil je door, voor de prijzen op
topschilder.nl/voor-schilders? Antwoord dan met ja." Bewaar zijn antwoord en zet `actief`
daarna weer op `true`. Geen antwoord betekent: niets meer sturen.

## 3. Maandelijks factureren (eerste werkdag van de maand)

1. Supabase → view **`facturatie_per_maand`**: per schilder het aantal leads, de gratis
   en gecrediteerde leads en het bedrag excl./incl. btw.
2. Maak de facturen in je boekhoudpakket. Zet op de factuur de leads (datum, plaats,
   dienst); die haal je met:

   ```sql
   select t.created_at::date, l.dienst, l.plaats, t.soort, t.prijs
     from lead_toewijzingen t join leads l on l.id = t.lead_id
     join schilders s on s.id = t.schilder_id
    where s.bedrijfsnaam = 'Schildersbedrijf X' and not t.gecrediteerd and not t.gratis
      and t.created_at >= date_trunc('month', now() - interval '1 month')
      and t.created_at <  date_trunc('month', now());
   ```

3. Markeer als gefactureerd:

   ```sql
   update lead_toewijzingen set gefactureerd = current_date
    where gefactureerd is null and not gratis and not gecrediteerd
      and created_at < date_trunc('month', now());
   ```

## Statussen van een lead

| Status | Betekenis |
|---|---|
| `nieuw` | Binnen, nog niet bekeken |
| `doorgestuurd` | Naar een of meer schilders (gaat vanzelf) |
| `geen_schilder` | Geen schilder in die plaats; aanvrager geïnformeerd |
| `ongeldig` | Nep, spam of dubbel; niet doorgestuurd |

## Trechter: waar haken bezoekers af?

De site telt anoniem mee: pagina geopend, formulier in beeld, gestart, stap bereikt en
verstuurd. Zonder cookies, en zonder naam, IP-adres of bezoekersnummer in de tabel.

**Aanzetten (volgorde is belangrijk):**

1. Voer `supabase_trechter.sql` uit in de SQL Editor. Versie 2 (14 december 2026) vraagt dat nog een keer; je tellingen blijven staan.
   Daarna verschijnt een lijst met 11 controles: overal moet "goed" staan.
2. Zet daarna pas de nieuwe site live. Andersom werkt de site gewoon door, maar mis je
   de tellingen tot het script is uitgevoerd.
3. Open op je eigen telefoon en computer één keer `https://topschilder.nl/?tellen=uit`.
   Dan telt jouw eigen bezoek in die browser niet mee. Met `?tellen=aan` draai je dat terug.

**Bekijken:** `trechter_per_week`, `trechter_per_pagina` en `trechter_per_kanaal`.

Goed om te weten:

- Er wordt per geopende pagina geteld, niet per persoon. Wie drie pagina's bekijkt, telt
  drie keer als paginabezoek. `binnenkomers` telt alleen bezoek dat van buiten de site komt.
- Staat de klus al vast via de link, dan begint iemand bij stap 2.
- Op de actiepagina's, onder de artikelen en op de prijspagina's heeft het formulier twee stappen. Die staan apart (`kort_stap_2`).
- Sinds de leadsronde van december heeft het lange formulier drie stappen in plaats van vier (alleen de vier
  kleuradviespagina's uit de meetproef houden tot 20 januari 2027 de oude versie). De kolommen `lang_stap_2` t/m
  `lang_stap_4` tellen alleen de oude versie. `gestart` en `verstuurd` tellen gewoon alles. Zie `LEADS-RONDE-DEC.md`.
  Welke pagina het was, zie je in `trechter_per_pagina`.
- Wie een adblocker gebruikt of heeft ingesteld dat hij niet gevolgd wil worden, kan ontbreken.
- De tabel `leads` blijft leidend voor het aantal aanvragen.

## Als versturen of mailen misgaat

| Wat er gebeurt | Wat de aanvrager ziet | Wat jij merkt |
|---|---|---|
| Opslaan lukt, Make bevestigt de melding niet | "Aanvraag ontvangen", met de zin dat de bevestigingsmail later kan komen of kan ontbreken | Misschien geen mail. De aanvraag staat in `leads`. Het aantal staat in `trechter_per_week` onder `melding_mislukt`. Komt de aanvrager binnen drie dagen terug op de site, dan gaat de melding alsnog: onderwerp eindigt op "(nagezonden)" |
| Aanvrager sluit de pagina of wisselt van app terwijl het opslaan nog loopt | Niets meer | Een mail die begint met "Controleer in Supabase:". Staat de aanvraag niet in `leads`, zet hem dan over uit de mail |
| Opslaan mislukt | Een melding, met een knop om de gegevens te mailen | Een mail met "LET OP, niet opgeslagen". Kijk eerst in `leads` of de aanvraag er toch staat |
| Aanvrager verstuurt dezelfde aanvraag opnieuw | "Aanvraag ontvangen" | Eén regel in `leads` en geen tweede mail als de eerste is aangekomen |
| Aanvrager past iets aan en verstuurt opnieuw | "Aanvraag ontvangen" | Soms twee mails: de laatste telt |

De mail van Make is dus handig, maar `leads` blijft leidend. Kijk daar elke werkdag even in.

Vult iemand bij de offertecheck in dat die ook offertes wil? Dat staat dan in je mail. De site stuurt diegene daarna door naar
het aanvraagformulier, want bij de check vragen we geen telefoonnummer.

## Aanvragen via partners en advertenties

- VvE-beheerders, verhuurders en makelaars: script, mails en regels staan buiten deze openbare map, in `topschilder-werving/leads/`. Elke partner krijgt een eigen
  link; in Supabase staat de code in `utm_campaign` en `partner` in `utm_source`.
- Google Ads: ook in `topschilder-werving/leads/`. De campagnenaam staat ook in `utm_campaign`, bijvoorbeeld `test-den-haag`.
- **Plaatsen buiten het werkgebied:** de actiepagina's en de VvE-pagina beloven dat iemand bericht krijgt als er geen schilder is.
  Dat gaat niet vanzelf. Mail of bel die aanvrager dus zelf, en zet de aanvraag daarna op een eindstatus.
