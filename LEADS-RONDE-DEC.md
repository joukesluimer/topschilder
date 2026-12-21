# Leadsronde december 2026: lekkende aanvragen en formulieren op mobiel

Branch `claude/ts-leads-dec-94b6d3`. Niet gepusht en niets live gezet. Er is niets naar Supabase of Make gestuurd.

## 1. Waarom 4 van de 7 aanvragen geen spoor in Make hadden

**Kort gezegd:** de aanvraag kwam wel in Supabase, maar de melding aan Make hing af van de browser van de
aanvrager. Die melding vertrok pas nadat Supabase had geantwoord, en een fout werd stil ingeslikt. Wie in de
tussentijd de pagina sloot of van app wisselde, of een adblocker had, kwam wel in `leads` terecht maar niet in Make.
Zeker weten kan ik het niet: ik kon Supabase en Make niet inzien (zie 1.3).

### 1.1 Wat de code deed toen de aanvragen lekten (23 nov t/m 3 dec)

Live was toen de code van `d248f87` (formulier in `assets.py`):

```js
postToSupabase(table, payload)
  .then(function () { return postToWebhook(table, payload); })   // pas NA het antwoord van Supabase
...
function postToWebhook(table, data) {
  return fetch(CFG.WEBHOOK_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: ... })
    .catch(function () { /* webhook mag nooit de bezoeker blokkeren */ });   // fout: stil
}
```

Daaruit volgen deze oorzaken, van meest naar minst waarschijnlijk:

1. **Volgorde en timing (waarschijnlijkst).** Supabase krijgt het verzoek binnen en slaat de aanvraag op. Het
   antwoord komt terug bij de browser, en pas dan vertrekt de melding naar Make. Sluit iemand de pagina, wisselt
   die op de telefoon naar een andere app of gaat het scherm op slot in die tussentijd, dan bevriest of stopt
   het script. De aanvraag staat in `leads`, de melding vertrekt nooit. Op een telefoon met wisselend bereik
   is dat venster ruim een seconde. Er was ook geen tijdslimiet: een haperend Supabase-antwoord hield het
   formulier op "Versturen…", en dat nodigt uit om weg te gaan of opnieuw te versturen. De dubbele
   schildersaanmelding van 3 december past daarbij.
2. **Adblockers en filters.** `hook.eu1.make.com` is een ander domein dan de site. Privacyfilters (Brave,
   uBlock met privacylijsten, DNS-filters zoals NextDNS of een bedrijfsnetwerk) kunnen dat tegenhouden, terwijl
   Supabase wel doorkomt. De fout werd stil ingeslikt, en de aanvrager zag gewoon "Aanvraag ontvangen".
3. **CORS-voorcontrole.** Door `Content-Type: application/json` stuurt de browser eerst een OPTIONS-verzoek
   naar Make en pas daarna het bericht. Dat is een extra rondgang waarin het mis kan gaan, en sommige filters
   houden zulke verzoeken tegen.
4. **Aan de kant van Make (niet te controleren vanuit de code).** "Geen run" in de geschiedenis kan ook
   betekenen dat het bericht wel aankwam maar in de wachtrij van de webhook bleef staan. Dat gebeurt als het
   scenario uit stond of door Make was uitgezet na fouten, bijvoorbeeld in de Outlook-module die de
   bevestiging verstuurt. Zie de controlelijst in 1.3.

Alle formulieren (332 aanvraagformulieren, 3 schildersformulieren, offertecheck en contact) gebruiken dezelfde
verzendcode. Een formulier zonder webhook is er niet.

### 1.2 Wat sinds 14 december al beter was, en wat nog lekte

`7d11b05` en `3fa4499` voegden `keepalive`, opnieuw proberen bij 429/503 en de telling `melding_mislukt` toe.
Nog open bleven: de melding wachtte nog steeds op Supabase, bij geen antwoord ging er niets opnieuw, adblockers
bleven een probleem, en de aanvrager kreeg "je krijgt meteen een bevestiging per mail" te zien, ook als die mail
niet kwam.

### 1.3 Wat ik niet kon nakijken, en hoe jij het nakijkt

- **Supabase:** de Supabase-koppeling ziet dit project niet (alleen "Second Brain" en "Koude Calls Tracker").
  Ik heb dus niets gelezen.
- **Make:** niet ingelogd, en ik heb niets naar de webhook gestuurd.

Zo zie je welke oorzaak het was (5 minuten):

1. Supabase → SQL Editor (alleen lezen):
   ```sql
   select 'lead' as soort, created_at, bron_url, utm_source from leads where created_at >= '2026-11-14'
   union all
   select 'schilder', created_at, bron_url, utm_source from schilders where created_at >= '2026-11-14'
   order by created_at;
   ```
   Leg de tijden naast de geschiedenis van het scenario in Make. Kijk bij de aanvragen zonder run naar
   `bron_url`: een actie- of advertentiepagina wijst vaker op een telefoon.
2. Make → scenario "Topschilder - nieuwe lead" → de webhook-module → **wachtrij**. Staan daar berichten, dan
   kwamen ze wel aan en ligt de oorzaak bij Make (oorzaak 4). Verwerk ze dan met "Run once" of zet het scenario aan.
3. Make → scenario → **Incomplete executions** en de geschiedenis: rode runs of een melding dat het scenario is
   uitgezet, wijzen ook op oorzaak 4 (meestal een verlopen Outlook-verbinding).
4. Vanaf livegang: `trechter_per_week.melding_mislukt` telt mislukte meldingen. Mails met "(nagezonden)" of
   "Controleer in Supabase:" zijn gevallen die vroeger stil verloren gingen.

## 2. De oplossing (commit `7f56c8c` en `9fbb91f`)

Alles in de formuliercode in `assets.py`. Het Supabase-schema is niet veranderd en de velden die naar
Supabase gaan zijn precies dezelfde.

| Wat | Hoe het werkt |
|---|---|
| **Postvak** | Bij versturen komt de aanvraag eerst in `localStorage` (`ts_postvak`) van de aanvrager, met een vast aanvraagnummer. Hij gaat eruit zodra Supabase hem heeft opgeslagen én Make de melding heeft aangenomen. Lukt een van beide niet, dan probeert de site het opnieuw bij het volgende paginabezoek, bij terugkeer naar het tabblad of als de verbinding terugkomt. Dat gebeurt hooguit 6 keer en hooguit 3 dagen. Supabase krijgt hetzelfde aanvraagnummer, dus een tweede poging geeft geen dubbele regel (409). |
| **Beacon bij vertrek** | Sluit iemand de pagina of wisselt die van app terwijl het opslaan nog loopt, dan gaat de melding meteen mee met `navigator.sendBeacon`. Dat werkt ook als de pagina al weg is. Onderwerp: "Controleer in Supabase: …" met het aanvraagnummer. Dit bericht gaat als formulierdata (`application/x-www-form-urlencoded`), dus zonder CORS-voorcontrole. Make leest dezelfde veldnamen. |
| **Opnieuw proberen** | Bij 429 en elke 5xx van Make: nog twee keer, na 2 en 4 seconden. Bij geen antwoord niet meteen opnieuw, want het kan toch zijn aangekomen. Dat gaat dan via het postvak, gemarkeerd als "(nagezonden)", zodat je een eventuele dubbele herkent. |
| **Reserveroute bij adblockers** | Nieuwe Supabase-functie `supabase/functions/melding/`. Komt er van make.com geen antwoord, dan gaat dezelfde melding naar je eigen Supabase-adres, en de functie geeft hem door aan Make. Geplaatst op 21 december (geheim `MAKE_WEBHOOK_URL`, JWT-controle uit) en `MELDING_URL` is ingevuld. Werkt zodra deze branch live staat. Uitleg staat in de LEESMIJ. |
| **Eerlijke bedankmelding** | Komt de melding niet door, dan verdwijnt "Je krijgt meteen een bevestiging per mail" uit de bedankmelding. In plaats daarvan staat er dat de gegevens zijn opgeslagen en dat de mail later kan komen of kan ontbreken. In de nieuwe formulieren staat nu "Je krijgt een bevestiging per mail" (zonder "meteen"). |
| **Telling** | `melding_mislukt` krijgt in het veld `stap` een code: 1 = geen antwoord (netwerk of adblocker), 2 = foutcode van Make. |
| **Demo-modus** | Met `DEMO_MODE: true` ging de melding vroeger toch naar Make. Nu niet meer. |
| **Offline** | Wie offline verstuurt, krijgt "Je bent offline …" in plaats van een algemene fout. |

Het postvak staat in de cookieverklaring (`ts_postvak`, lokale opslag, wordt gewist zodra alles is aangekomen, hooguit drie dagen).

## 3. Formulieren op mobiel (commit `52a1012`)

- **Offerteformulier van 4 naar 3 stappen:** de klus; wat en wanneer (omvang, planning, pand, omschrijving);
  je gegevens (postcode, plaats, naam, mail, telefoon). Is de klus al bekend uit de pagina of de link, dan zijn
  het er 2. De vier kleuradviespagina's uit de meetproef houden tot 20 januari 2027 de oude versie
  (`offerte_form(..., stappen=4)` in `kleuradvies.py`). Haal dat na de meting weg.
- **Korter scrollen op de telefoon:** korte keuzes (omvang, planning, pand, diensten, aantal aanvragen) staan in
  twee kolommen. Postcode en plaats staan naast elkaar. Lange woorden breken netjes af. De knoppen Terug,
  Volgende en Versturen blijven onderin in beeld.
- **Duidelijke foutmeldingen:** een keuzevraag zonder antwoord krijgt de melding bij de vraag zelf ("Kies een
  antwoord." of "Kies er minstens één."), niet alleen een rode rand. Lege velden van schilders krijgen een eigen
  tekst ("Noem minstens één plaats waar je werkt."). Een ingevuld KvK-nummer moet 8 cijfers hebben. Er wordt
  niets gecontroleerd bij de KvK; het gaat alleen om de vorm.
- **/actie/klik-je-huis/:** wie het huis aantikt, slaat de vraag "Wat is het grootste deel van de klus?" over.
  Het formulier begint bij de gegevens, met "Je klus: Buitenschilderwerk (wijzigen)".
- **/actie/met-de-buren/:** zelfde korte formulier. Kies je het aantal huizen, dan ga je meteen door.
- **/actie/schilder-worden/ en /voor-schilders/:** juiste toetsenborden (telefoon, e-mail, cijfers),
  voorbeeldteksten en compacte keuzes.

Geen nieuwe claims: geen reviews, aantallen of controles erbij.

**Let op, trechter:** de view `trechter_per_week` telt `lang_stap_2` t/m `lang_stap_4` alleen voor formulieren
met 4 stappen. Het nieuwe formulier telt als `stappen = 3`. `gestart`, `verstuurd` en `melding_mislukt` tellen
gewoon door. Ik heb het schema niet aangepast. Wil je de stappen van het nieuwe formulier zien, dan kun je dit los
lezen (alleen lezen, niets aanpassen):

```sql
select date_trunc('week', dag)::date as week, stap, count(*)
from trechter where gebeurtenis = 'stap' and formulier = 'leads' and stappen = 3
group by 1, 2 order by 1 desc, 2;
```

## 4. Hoe het getest is

Lokaal, met een kopie van `site/` waarin vóór alle andere scripts een stub staat. Die stub vangt elke `fetch`
en `sendBeacon` af en antwoordt zelf. Er ging niets naar Supabase of Make. De teller staat buiten
topschilder.nl ook uit.

| Geval | Uitkomst |
|---|---|
| Alles werkt | 1× Supabase, 1× Make, postvak leeg |
| Make geeft geen antwoord | Bedankmelding zonder "meteen een mail", postvak houdt hem vast. Op de volgende pagina: 1× Make "(nagezonden)", geen tweede Supabase-regel, postvak leeg |
| Supabase hangt, pagina gaat dicht | 1× beacon "Controleer in Supabase" (ook bij twee vertrek-events). Later: Supabase opnieuw met hetzelfde aanvraagnummer, geen tweede melding, postvak leeg |
| Supabase geeft 500 (schildersformulier) | Noodmelding "LET OP, niet opgeslagen" en foutmelding met mailknop. Opnieuw versturen: opgeslagen met hetzelfde nummer, geen tweede mail |
| Postvakregel ouder dan 3 dagen | Gewist zonder te versturen |
| Offerteformulier mobiel (375 px) | 3 stappen, meldingen per vraag en per veld, velden en waarden naar Supabase ongewijzigd |
| klik-je-huis | Na aantikken meteen bij stap 2, met de gekozen klus |
| schilder-worden | Meldingen per veld, KvK "1234" geweigerd, "1234 5678" geaccepteerd |

`python3 build.py` en `python3 verify.py` geven "✅ ALLES OK". De 29 pagina's uit `meetproef.txt` zijn
onveranderd (`meetproef.controleer` geeft een lege lijst). `meetproef.txt` is niet opnieuw vastgelegd.

Niet getest: een echte telefoon, en of Make de beacon (formulierdata) precies zo verwerkt als JSON. Make
leest beide vormen, maar kijk na livegang één keer naar een melding met `verzonden_via = beacon`.

## 5. Voor livegang

1. Samenvoegen en live zetten zoals gewoonlijk (alleen met jouw akkoord).
2. De functie `melding` staat al in Supabase (21 december). Getest zonder door te sturen: OPTIONS geeft de
   juiste CORS-kop, een vreemde of ontbrekende origin geeft 403 en een ongeldige melding 400. Er is nog geen
   echte melding via de functie naar Make gegaan.
3. In Make één keer de wachtrij en de "Incomplete executions" nakijken (zie 1.3).
4. Na 20 januari 2027: `stappen=4` in `kleuradvies.py` en `_offerte_form_4` in `components.py` weghalen.
