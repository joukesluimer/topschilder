# Supabase-functie `melding`: reserveroute naar Make

De site stuurt elke aanvraag rechtstreeks naar de Make-webhook. Een adblocker of
bedrijfsfilter kan `make.com` tegenhouden. Dan komt de aanvraag wel in Supabase (`leads`),
maar krijg jij geen mail en de aanvrager geen bevestiging. Deze functie is een tweede
route: de site stuurt dezelfde melding dan naar je eigen Supabase-adres, en de functie
geeft hem door aan Make.

De functie slaat niets op, verandert niets aan de database en stuurt alleen door naar het
vaste webhook-adres dat jij instelt.

**Stand:** geplaatst op 21 december 2026, met het geheim `MAKE_WEBHOOK_URL` en zonder JWT-controle.
`MELDING_URL` staat ingevuld in `assets.py`. Na een wijziging in `index.ts` plak je de nieuwe code in het
dashboard (Edge Functions → melding → Code) en klik je Deploy.

## Plaatsen (eenmalig, ongeveer 5 minuten)

1. Supabase-dashboard → **Edge Functions** → **Deploy a new function** → **Via editor**.
2. Naam: `melding`. Plak de inhoud van `index.ts` en klik **Deploy**.
3. Zet bij de functie **Enforce JWT verification** (of "Verify JWT") **uit**. De site stuurt
   een publieke sleutel mee, geen JWT.
4. **Edge Functions → Secrets** → nieuw geheim:
   - `MAKE_WEBHOOK_URL` = het webhook-adres uit `assets.py` (`WEBHOOK_URL`).
5. Vul in `assets.py` bij `CONFIG_JS` in:

   ```js
   MELDING_URL: "https://dijcpmqlzetxmnzonytw.supabase.co/functions/v1/melding",
   ```

   Daarna `python3 build.py` en de site opnieuw live zetten.

Zolang `MELDING_URL` leeg is, gebruikt de site deze route niet en verandert er niets.

## Testen zonder echte aanvraag

Stuur met een apart scenario of de "Run once"-knop in Make niets naar de echte webhook.
Het veiligst: zet tijdelijk een test-webhook in het geheim `MAKE_WEBHOOK_URL`, en stuur
vanuit de browserconsole op topschilder.nl:

```js
fetch("https://dijcpmqlzetxmnzonytw.supabase.co/functions/v1/melding", {
  method: "POST", headers: { "Content-Type": "application/json", apikey: TS_CONFIG.SUPABASE_ANON_KEY },
  body: JSON.stringify({ tabel: "berichten", onderwerp: "Test reserveroute", samenvatting: "test" })
}).then(r => r.status)
```

Status 200 betekent: doorgegeven. Zet het geheim daarna terug op de echte webhook.
