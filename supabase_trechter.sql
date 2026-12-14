-- ===========================================================================
-- TOPSCHILDER.NL — trechter: anonieme telling van bezoek en formulierstappen
--
-- Eén keer uitvoeren in de Supabase SQL Editor, VOORDAT de nieuwe site live gaat.
-- Nog een keer uitvoeren kan geen kwaad: er wordt niets verwijderd.
--
-- Wat er in komt: één regel per gebeurtenis (pagina geopend, formulier in beeld,
-- gestart, stap bereikt, verstuurd). Alleen de datum, geen tijdstip, geen IP-adres,
-- geen bezoekersnummer en niets van wat iemand invult.
--
-- Let op: de sleutel op de site is openbaar, dus iemand kan nepregels toevoegen.
-- Lezen, wijzigen en verwijderen kan niemand van buiten. Zie je een rare piek,
-- vertrouw dan op de tabel leads: die blijft leidend voor het aantal aanvragen.
-- ===========================================================================

create table if not exists public.trechter (
  id           bigint generated always as identity primary key,
  dag          date not null default ((now() at time zone 'Europe/Amsterdam')::date),
  gebeurtenis  text not null check (gebeurtenis in ('bezoek','formulier_gezien','gestart','stap','verstuurd')),
  pagina       text not null check (length(pagina) <= 120 and pagina like '/%'),
  formulier    text check (formulier in ('leads','schilders','offerte_checks','berichten')),
  stap         smallint check (stap between 1 and 9),
  stappen      smallint check (stappen between 1 and 9),
  kanaal       text check (kanaal in ('google-ads','meta','ai','google','zoek-overig','campagne','verwijzing','direct','intern')),
  apparaat     text check (apparaat in ('mobiel','desktop'))
);

create index if not exists trechter_dag_idx on public.trechter (dag);

alter table public.trechter enable row level security;

drop policy if exists anon_insert_trechter on public.trechter;
create policy anon_insert_trechter on public.trechter
  for insert to anon, authenticated with check (true);

-- Alleen toevoegen, en de datum zet de database zelf.
revoke all on public.trechter from anon, authenticated;
grant insert (gebeurtenis, pagina, formulier, stap, stappen, kanaal, apparaat)
  on public.trechter to anon, authenticated;

-- ---------------------------------------------------------------- OVERZICHTEN
-- Waar haken mensen af? Alleen het aanvraagformulier, per week.
-- Het lange formulier heeft 4 stappen, dat op /actie/ heeft er 2.
-- Staat de klus al vast via de link, dan begint iemand bij stap 2.
create or replace view public.trechter_per_week as
select
  date_trunc('week', dag)::date                                  as week,
  count(*) filter (where gebeurtenis = 'bezoek')                 as paginabezoeken,
  count(*) filter (where gebeurtenis = 'bezoek' and kanaal <> 'intern') as binnenkomers,
  count(*) filter (where gebeurtenis = 'formulier_gezien' and formulier = 'leads') as formulier_gezien,
  count(*) filter (where gebeurtenis = 'gestart'   and formulier = 'leads') as gestart,
  count(*) filter (where gebeurtenis = 'stap' and formulier = 'leads' and stappen = 4 and stap = 2) as lang_stap_2,
  count(*) filter (where gebeurtenis = 'stap' and formulier = 'leads' and stappen = 4 and stap = 3) as lang_stap_3,
  count(*) filter (where gebeurtenis = 'stap' and formulier = 'leads' and stappen = 4 and stap = 4) as lang_stap_4,
  count(*) filter (where gebeurtenis = 'stap' and formulier = 'leads' and stappen = 2 and stap = 2) as kort_stap_2,
  count(*) filter (where gebeurtenis = 'verstuurd' and formulier = 'leads') as verstuurd
from public.trechter
group by 1
order by 1 desc;

-- Welke pagina's trekken bezoek, en waar begint iemand aan een aanvraag? (90 dagen)
create or replace view public.trechter_per_pagina as
select
  pagina,
  count(*) filter (where gebeurtenis = 'bezoek')                                   as bezoeken,
  count(*) filter (where gebeurtenis = 'formulier_gezien' and formulier = 'leads') as formulier_gezien,
  count(*) filter (where gebeurtenis = 'gestart'   and formulier = 'leads')        as gestart,
  count(*) filter (where gebeurtenis = 'verstuurd' and formulier = 'leads')        as verstuurd
from public.trechter
where dag > current_date - 90
group by 1
order by bezoeken desc;

-- Via welk kanaal komen mensen binnen? (90 dagen)
-- Aanvragen per kanaal haal je uit leads_dashboard: die onthoudt de campagne 90 dagen.
create or replace view public.trechter_per_kanaal as
select kanaal, apparaat, count(*) as binnenkomers
from public.trechter
where gebeurtenis = 'bezoek' and kanaal <> 'intern' and dag > current_date - 90
group by 1, 2
order by 3 desc;

revoke all on public.trechter_per_week, public.trechter_per_pagina, public.trechter_per_kanaal
  from anon, authenticated;
