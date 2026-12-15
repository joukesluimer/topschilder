# -*- coding: utf-8 -*-
"""/schilder-voor-vve-en-verhuur/: aanvraagpagina voor VvE's, verhuurders en makelaars.

De uitleg over MJOP en reservefonds staat al in /kennisbank/schilderwerk-vve/; hier gaat het om de
aanvraag zelf. De keuze "namens wie" heeft bewust geen eigen formulierveld: de tabel leads kent die
kolom niet. Hij komt in de omschrijving en zet de soort pand (en bij een VvE de dienst).

Links voor partners: ?voor=vve, ?voor=verhuur of ?voor=makelaar, eventueel met
&utm_source=partner&utm_campaign=<naam>.
"""

import json

from components import page, crumbs, offerte_form, faq_blok, foto, title, icon, eur
from data import DIENST_BY_SLUG
from foto_data import FOTOS

PAD = "/schilder-voor-vve-en-verhuur/"
HUUR = "https://www.rijksoverheid.nl/onderwerpen/woning-huren/vraag-en-antwoord/welke-kosten-zijn-voor-de-huurder-en-welke-voor-de-verhuurder"
RESERVE = "https://www.rijksoverheid.nl/onderwerpen/huis-kopen/vraag-en-antwoord/vve-geld-reserveren-groot-onderhoud"

ROLLEN = {
    "vve": {"knop": "VvE of VvE-beheerder", "dienst": DIENST_BY_SLUG["zakelijk-schilderwerk"]["naam"],
            "pand": "Appartement / VvE",
            "oms": "Aanvraag namens een VvE.\nAantal appartementen: \nWat moet er gebeuren: \nGewenste periode: "},
    "verhuur": {"knop": "Verhuurder", "dienst": "", "pand": "Huurwoning",
                "oms": "Aanvraag van een verhuurder.\nAantal woningen: \nBewoond of leeg: \nWat moet er gebeuren: "},
    "makelaar": {"knop": "Makelaar of verkoper", "dienst": "", "pand": "Koopwoning",
                 "oms": "Woning gaat in de verkoop.\nKlaar voor (datum): \nWat moet er gebeuren: "},
}

CSS = """<style>
.zv-rol{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}
.zv-rol button{border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:11px 16px;min-height:44px;font:inherit;font-weight:650;color:var(--ink);cursor:pointer}
.zv-rol button:hover{border-color:var(--accent)}
.zv-rol button[aria-pressed=true]{border-color:var(--accent);background:var(--accent-soft)}
.zv-melding{min-height:1.5em;margin:10px 0 0;font-size:.9rem;color:var(--muted)}
.zv-kaarten{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.zv-kaarten section{background:#fff;border:1px solid var(--line);border-radius:var(--radius-lg);padding:24px;display:flex;flex-direction:column}
.zv-kaarten h3{margin-top:0}
.zv-kaarten ul{padding-left:20px;margin:0 0 18px}
.zv-kaarten li{margin-bottom:8px}
.zv-kaarten .btn{margin-top:auto}
@media(max-width:900px){.zv-kaarten{grid-template-columns:1fr}}
</style>"""

JS = """<script>(function(){
var R=__ROLLEN__,f=document.querySelector('#offerte form[data-wizard]'),m=document.querySelector('.zv-melding');if(!f)return;
var knoppen=[].slice.call(document.querySelectorAll('[data-rol]')),teksten=Object.keys(R).map(function(k){return R[k].oms});
var eigen='';function zet(n,w){[].forEach.call(f.querySelectorAll('input[name="'+n+'"]'),function(i){if(w)i.checked=i.value===w})}
function kies(k,spring){var r=R[k];if(!r)return;
// Een dienst die wij kozen gaat er weer uit als je van rol wisselt; je eigen keuze blijft staan.
var nu=f.querySelector('input[name=dienst]:checked');
if(nu&&!r.dienst&&nu.value===eigen){nu.checked=false;var st=f.querySelectorAll('.step');if(st[1].classList.contains('active'))st[1].querySelector('[data-prev]').click()}
eigen=r.dienst;zet('dienst',r.dienst);zet('pandtype',r.pand);
var t=f.querySelector('textarea[name=omschrijving]');
// Nooit overschrijven wat iemand zelf al heeft getypt.
if(t&&(!t.value.trim()||teksten.indexOf(t.value)>-1))t.value=r.oms;
knoppen.forEach(function(b){if(b.hasAttribute('aria-pressed'))b.setAttribute('aria-pressed',b.getAttribute('data-rol')===k)});
if(m)m.textContent='Het formulier is voorbereid. Vul de omschrijving bij stap 3 verder aan.';
f.dispatchEvent(new Event('change',{bubbles:true}));
if(spring)document.getElementById('offerte').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'})}
knoppen.forEach(function(b){b.addEventListener('click',function(){kies(b.getAttribute('data-rol'),!b.hasAttribute('aria-pressed')||innerWidth<981)})});
var q='';try{q=new URLSearchParams(location.search).get('voor')||''}catch(e){}
if(Object.prototype.hasOwnProperty.call(R,q))window.addEventListener('load',function(){kies(q,false)});
})();</script>"""


def build_zakelijk_pagina(write):
    z = DIENST_BY_SLUG["zakelijk-schilderwerk"]
    cr, cr_ld = crumbs([("Home", "/"), ("Schilderwerk", "/schilderwerk/"), ("VvE, verhuur en verkoop", None)])
    knoppen = "".join(f'<button type="button" data-rol="{k}" aria-pressed="false">{r["knop"]}</button>'
                      for k, r in ROLLEN.items())
    faq_html, faq_ld = faq_blok([
        ("Wat kost een aanvraag voor een VvE of verhuurder?",
         "Niets. Aanvragen en vergelijken is gratis en je zit nergens aan vast. De schilders betalen ons een "
         "vergoeding voor elke aanvraag die ze ontvangen."),
        ("Geldt 9% of 21% btw?",
         "Voor schilderwerk aan een woning die ouder is dan twee jaar geldt 9%, ook als die verhuurd wordt of bij "
         "een VvE hoort. Voor een kantoor, winkel of andere bedrijfsruimte is het 21%. Laat het tarief per post op "
         "de offerte zetten, zeker bij een pand met woningen én bedrijfsruimte."),
        ("Kan ik meerdere panden in één aanvraag zetten?",
         "Ja. Vul de postcode van het eerste pand in en noem de andere adressen of plaatsen in de omschrijving. "
         "Vraag de schilder om een prijs per pand, zodat je ze los van elkaar kunt vergelijken."),
        ("Wie mag er bij een VvE een schilder aanvragen?",
         "Offertes opvragen kan iedereen namens het bestuur. Wie de opdracht mag geven, staat in de splitsingsakte "
         "en het reglement. Vaak beslist de ledenvergadering. Zet in je aanvraag wanneer die is."),
        ("Is er altijd een schilder beschikbaar?",
         "Nee, dat kunnen we niet beloven. We zoeken per aanvraag schilders die in jouw plaats werken en dit soort "
         "werk aannemen. Vinden we er geen, dan laten we je dat weten."),
    ], "Veelgestelde vragen")

    body = f"""{CSS}{cr}
<section class="section-sm"><div class="wrap">
  <div class="grid g2" style="gap:48px;align-items:start">
    <div>
      <span class="badge">VvE, verhuur en verkoop</span>
      <h1>Schilder voor je VvE, huurwoning of verkoopwoning</h1>
      <p class="lead">Beschrijf het werk één keer en ontvang tot drie offertes van schildersbedrijven. Handig als je een prijs nodig hebt voor de vergadering, tussen twee huurders in wilt schilderen of een woning verkoopklaar maakt.</p>
      <ul class="checklist">
        <li><strong>Eén omschrijving voor alle schilders.</strong> Dan kun je de offertes naast elkaar leggen.</li>
        <li><strong>Gratis en vrijblijvend.</strong> De schilders betalen ons, jij niet.</li>
        <li><strong>Hooguit drie bedrijven bellen je.</strong> Je gegevens gaan naar niemand anders.</li>
      </ul>
      <p style="margin:22px 0 0"><strong>Voor wie vraag je aan?</strong> Kies, dan zetten wij het formulier klaar.</p>
      <div class="zv-rol" role="group" aria-label="Voor wie vraag je aan?">{knoppen}</div>
      <p class="zv-melding" aria-live="polite"></p>
    </div>
    <div>{offerte_form("Vraag tot 3 offertes aan", "Vier korte vragen · gratis en vrijblijvend")}</div>
  </div>
</div></section>
<section class="section soft"><div class="wrap">
  <h2>Waar loop jij tegenaan?</h2>
  <div class="zv-kaarten">
    <section>
      <h3>VvE-bestuur of beheerder</h3>
      <ul>
        <li>Je hebt vergelijkbare offertes nodig voordat de ledenvergadering beslist.</li>
        <li>Het werk moet passen bij het onderhoudsplan en het reservefonds. Een VvE moet <a href="{RESERVE}" rel="noopener">volgens de Rijksoverheid</a> sparen op basis van zo'n plan, of minstens 0,5% van de herbouwwaarde per jaar.</li>
        <li>Buitenwerk voor het voorjaar vraag je het best in de winter aan.</li>
      </ul>
      <button type="button" class="btn btn-primary" data-rol="vve">Aanvraag voor een VvE</button>
    </section>
    <section>
      <h3>Verhuurder</h3>
      <ul>
        <li>Buitenschilderwerk is <a href="{HUUR}" rel="noopener">volgens de Rijksoverheid</a> voor rekening van de verhuurder. Muren, plafonds en houtwerk binnen schildert de huurder zelf.</li>
        <li>Tussen twee huurders in is er vaak weinig tijd. Noem de datum waarop de woning leeg komt.</li>
        <li>Heb je meer woningen? Vraag dan een prijs per woning en een planning voor het geheel.</li>
      </ul>
      <button type="button" class="btn btn-primary" data-rol="verhuur">Aanvraag voor een huurwoning</button>
    </section>
    <section>
      <h3>Makelaar of verkoper</h3>
      <ul>
        <li>Kleine klussen vallen op foto's snel op: een kale voordeur, vergeelde plafonds, een felle muur.</li>
        <li>Geef de datum van de fotograaf door, dan weet de schilder of het haalbaar is.</li>
        <li>Ben je makelaar? Laat de eigenaar zelf aanvragen, of vraag eerst of je de gegevens mag doorgeven.</li>
      </ul>
      <button type="button" class="btn btn-primary" data-rol="makelaar">Aanvraag voor een verkoopwoning</button>
    </section>
  </div>
</div></section>
<section class="section"><div class="wrap narrow prose">
  <h2>Dit wil een schilder vooraf weten</h2>
  <p>Hoe completer je aanvraag, hoe minder de offertes uit elkaar lopen. Je hoeft niet alles te weten, maar dit helpt:</p>
  <div class="tablewrap"><table>
    <thead><tr><th>Wat</th><th>Waarom het de prijs bepaalt</th></tr></thead>
    <tbody>
      <tr><td>Aantal woningen en verdiepingen</td><td>Bepaalt of er een steiger of hoogwerker nodig is</td></tr>
      <tr><td>Welke onderdelen: kozijnen, deuren, boeidelen, balkonhekken, trappenhuis</td><td>Schilders rekenen per onderdeel</td></tr>
      <tr><td>Laatste schilderbeurt en plekken met houtrot</td><td>Herstel is de grootste onzekere post</td></tr>
      <tr><td>Bewoond of leeg</td><td>In een bewoond pand kost afdekken en plannen meer tijd</td></tr>
      <tr><td>Wanneer er beslist wordt</td><td>De schilder weet dan hoelang de prijs moet gelden</td></tr>
    </tbody>
  </table></div>
  {foto(FOTOS["zakelijk-schilderwerk"]["hero"], "(max-width:760px) calc(100vw - 40px), 720px")}
  <h2>Wat kost het?</h2>
  <p>Een schilder rekent voor zakelijk werk ongeveer {eur(z['prijs_van'])} tot {eur(z['prijs_tot'])} per uur, exclusief btw. Grotere klussen krijgen meestal één vaste prijs voor het hele werk. Een uitgewerkt voorbeeld voor een gebouw met twaalf appartementen staat in <a href="/kennisbank/schilderwerk-vve/">schilderwerk bij een VvE</a>. Prijzen per kozijn, deur en meter vind je bij <a href="/kosten/buitenschilderwerk/">kosten van buitenschilderwerk</a>.</p>
  <h2>Zo vergelijk je drie offertes eerlijk</h2>
  <ol>
    <li><strong>Stuur alle schilders dezelfde omschrijving.</strong> Verandert er iets na een bezoek, geef dat dan aan alle drie door.</li>
    <li><strong>Vraag een prijs per onderdeel.</strong> Een totaalbedrag zegt weinig als de een de achtergevel meerekent en de ander niet.</li>
    <li><strong>Spreek af hoe houtrot wordt betaald.</strong> Bijvoorbeeld per plek, met een maximum.</li>
    <li><strong>Vraag zelf om bewijs.</strong> Denk aan het KvK-nummer, de aansprakelijkheidsverzekering en eerder werk aan een vergelijkbaar pand. Wij controleren dat niet voor je.</li>
  </ol>
  <p>Heb je al een offerte liggen? Leg de bedragen naast onze richtprijzen met de <a href="/offerte-vergelijken/">offertechecker</a>. Voor kantoren, winkels en scholen is er de pagina <a href="/schilderwerk/zakelijk-schilderwerk/">zakelijk schilderwerk</a>.</p>
</div></section>
{faq_html}
<section class="section-sm"><div class="wrap center"><a class="btn btn-primary" href="#offerte">Vraag tot 3 offertes aan</a></div></section>
{JS.replace("__ROLLEN__", json.dumps(ROLLEN, ensure_ascii=False))}"""
    write(PAD, page(title("Schilder voor VvE, verhuurder of makelaar"),
                    "Schilderwerk regelen voor een VvE, huurwoning of verkoopwoning? Beschrijf het werk één keer en "
                    "ontvang gratis tot 3 offertes die je naast elkaar kunt leggen.",
                    PAD, body, [cr_ld, faq_ld]), prio=0.7)
