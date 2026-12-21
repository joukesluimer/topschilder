// Topschilder melding — Supabase Edge Function (Deno).
//
// Reserveroute voor de mail van Make. De site stuurt elke aanvraag eerst rechtstreeks naar de
// Make-webhook. Komt daar geen antwoord op (vaak een adblocker of bedrijfsfilter die make.com
// tegenhoudt), dan gaat dezelfde melding hierheen, en deze functie geeft hem door aan Make.
//
// De functie slaat niets op en stuurt alleen door naar het vaste adres in MAKE_WEBHOOK_URL.
// Instellen: zie supabase/functions/melding/LEESMIJ.md

const MAKE = Deno.env.get("MAKE_WEBHOOK_URL") ?? "";
const TOEGESTAAN = ["https://topschilder.nl", "https://www.topschilder.nl"];
const EXTRA_ORIGIN = Deno.env.get("MELDING_EXTRA_ORIGIN"); // bv. http://localhost:8000 om te testen
const TABELLEN = ["leads", "schilders", "offerte_checks", "berichten"];
const MAX_BYTES = 40_000;

function cors(origin: string | null): Record<string, string> {
  const ok = origin && (TOEGESTAAN.includes(origin) || origin === EXTRA_ORIGIN);
  return {
    "Access-Control-Allow-Origin": ok ? origin! : TOEGESTAAN[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type, apikey, authorization, x-client-info",
    "Vary": "Origin",
  };
}

function antwoord(body: unknown, status: number, headers: Record<string, string>) {
  return new Response(JSON.stringify(body), { status, headers: { ...headers, "Content-Type": "application/json" } });
}

Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = cors(origin);
  if (req.method === "OPTIONS") return new Response(null, { headers });
  if (req.method !== "POST") return antwoord({ fout: "Alleen POST" }, 405, headers);
  if (!origin || !(TOEGESTAAN.includes(origin) || origin === EXTRA_ORIGIN)) {
    return antwoord({ fout: "Niet toegestaan" }, 403, headers);
  }
  if (!MAKE.startsWith("https://hook.")) return antwoord({ fout: "Niet ingesteld" }, 500, headers);

  const tekst = await req.text();
  if (tekst.length > MAX_BYTES) return antwoord({ fout: "Te groot" }, 413, headers);
  let melding: Record<string, unknown>;
  try {
    melding = JSON.parse(tekst);
  } catch {
    return antwoord({ fout: "Ongeldige melding" }, 400, headers);
  }
  if (!melding || typeof melding !== "object" || !TABELLEN.includes(String(melding.tabel))) {
    return antwoord({ fout: "Ongeldige melding" }, 400, headers);
  }

  const doorgestuurd = { ...melding, verzonden_via: "supabase-functie" };
  try {
    const r = await fetch(MAKE, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(doorgestuurd),
    });
    // Zelfde status als Make: dan beslist de site of opnieuw proberen zin heeft.
    return antwoord({ ok: r.ok }, r.ok ? 200 : r.status, headers);
  } catch {
    return antwoord({ fout: "Make niet bereikbaar" }, 502, headers);
  }
});
