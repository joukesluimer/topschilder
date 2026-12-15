-- ===========================================================================
-- TOPSCHILDER.NL — trechter: anonieme telling van bezoek en formulierstappen
--
-- Uitvoeren in de Supabase SQL Editor: plak het hele bestand en klik Run.
-- Nog een keer uitvoeren kan geen kwaad: er worden geen tellingen verwijderd.
-- Onderaan verschijnt een controlelijst. Staat overal "goed", dan ben je klaar.
--
-- 14-12-2026, versie 2: grens op het aantal tellingen per dag, strengere controle op de
-- pagina, en een telling van meldingen die Make niet bereikten.
--
-- Wat er in komt: één regel per gebeurtenis (pagina geopend, formulier in beeld,
-- gestart, stap bereikt, verstuurd). Alleen de datum, geen tijdstip, geen IP-adres,
-- geen bezoekersnummer en niets van wat iemand invult.
--
-- Let op: de sleutel op de site is openbaar, dus iemand kan nepregels toevoegen.
-- Meer dan 5.000 per dag kan niet: dan telt hij die dag niet verder. Zo loopt de
-- database niet vol, want dan zouden ook echte aanvragen niet meer worden opgeslagen.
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

-- Versie 2: controles opnieuw zetten. "not valid": regels van eerder blijven staan.
alter table public.trechter drop constraint if exists trechter_gebeurtenis_check;
alter table public.trechter add constraint trechter_gebeurtenis_check
  check (gebeurtenis in ('bezoek','formulier_gezien','gestart','stap','verstuurd','melding_mislukt')) not valid;
alter table public.trechter drop constraint if exists trechter_pagina_check;
alter table public.trechter add constraint trechter_pagina_check
  check (length(pagina) <= 120 and pagina ~ '^/[A-Za-z0-9/_.%~-]*$') not valid;

-- Grens per dag. De functie draait met de rechten van de eigenaar, omdat bezoekers zelf niet
-- mogen lezen. Ze geeft niets terug aan de bezoeker.
create or replace function public.trechter_daggrens()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if exists (select 1 from public.trechter where dag = new.dag offset 4999) then
    return null;  -- grens bereikt: deze telling overslaan
  end if;
  return new;
end $$;
revoke all on function public.trechter_daggrens() from public, anon, authenticated;

drop trigger if exists trechter_daggrens on public.trechter;
create trigger trechter_daggrens before insert on public.trechter
  for each row execute function public.trechter_daggrens();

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
-- Het lange formulier heeft 4 stappen, het korte (/actie/, artikelen, prijspagina's) heeft er 2.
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
  count(*) filter (where gebeurtenis = 'verstuurd' and formulier = 'leads') as verstuurd,
  -- Opgeslagen of geprobeerd, maar Make bevestigde de melding niet: kijk dan in de tabel leads.
  count(*) filter (where gebeurtenis = 'melding_mislukt' and formulier = 'leads') as melding_mislukt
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

-- De overzichten gebruiken de rechten van wie kijkt. Krijgt een bezoeker er ooit per ongeluk
-- toegang toe, dan ziet die nog steeds niets.
alter view public.trechter_per_week   set (security_invoker = on);
alter view public.trechter_per_pagina set (security_invoker = on);
alter view public.trechter_per_kanaal set (security_invoker = on);

-- ------------------------------------------------------------------ CONTROLE
-- Alleen lezen. Overal moet "goed" staan; staat er FOUT, geef die regel dan door.
select onderdeel, case when ok then 'goed' else 'FOUT' end as uitkomst
from (values
  (1, 'Beveiliging per regel staat aan',
      (select relrowsecurity from pg_class where oid = 'public.trechter'::regclass)),
  (2, 'Bezoeker mag een telling toevoegen',
      has_column_privilege('anon', 'public.trechter', 'gebeurtenis', 'insert')),
  (3, 'Bezoeker mag de datum niet zelf zetten',
      not has_column_privilege('anon', 'public.trechter', 'dag', 'insert')),
  (4, 'Bezoeker mag tellingen niet lezen',
      not has_any_column_privilege('anon', 'public.trechter', 'select')),
  (5, 'Bezoeker mag tellingen niet wijzigen of wissen',
      not has_any_column_privilege('anon', 'public.trechter', 'update')
      and not has_table_privilege('anon', 'public.trechter', 'delete')
      and not has_table_privilege('anon', 'public.trechter', 'truncate')),
  (6, 'Bezoeker mag de overzichten niet lezen',
      not has_table_privilege('anon', 'public.trechter_per_week', 'select')
      and not has_table_privilege('anon', 'public.trechter_per_pagina', 'select')
      and not has_table_privilege('anon', 'public.trechter_per_kanaal', 'select')),
  (7, 'Er is één regel voor bezoekers: alleen toevoegen',
      (select count(*) = 1 and bool_and(cmd = 'INSERT') from pg_policies
       where schemaname = 'public' and tablename = 'trechter')),
  (8, 'De grens per dag staat aan',
      exists (select 1 from pg_trigger where tgrelid = 'public.trechter'::regclass
              and tgname = 'trechter_daggrens' and tgenabled = 'O')),
  (9, 'Aanvragen: bezoeker mag toevoegen, met aanvraagnummer',
      has_column_privilege('anon', 'public.leads', 'id', 'insert')),
  (10, 'Aanvragen: bezoeker mag niet lezen, wijzigen of wissen',
      not has_any_column_privilege('anon', 'public.leads', 'select')
      and not has_any_column_privilege('anon', 'public.leads', 'update')
      and not has_table_privilege('anon', 'public.leads', 'delete')),
  (11, 'Aanvragen: beveiliging per regel staat aan',
      (select relrowsecurity from pg_class where oid = 'public.leads'::regclass))
) as c(nr, onderdeel, ok)
order by nr;
