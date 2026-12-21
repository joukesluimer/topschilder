# -*- coding: utf-8 -*-
"""Kaart waarop een schilder zijn plaatsen kiest, met het aanmeldformulier erbij.

- /voor-schilders/plaatsen/       gewone pagina: waar kun je aanvragen krijgen?
- /actie/schilder-worden/?regio=  noindex, alleen voor wervingsadvertenties en kaartjes.

De kaart vult het veld 'werkgebied' van het aanmeldformulier. Er gaat niets naar een server tot iemand zelf aanmeldt.
Staat er een plekken.json in deze map (te maken in het CRM), dan toont de kaart waar het bijna vol of vol is.
Daar staan geen namen of aantallen in. Zonder dat bestand staat elke plaats op open.
"""

import json
import os
import re

from components import page, icon, crumbs, faq_blok, foto_kader, title
from foto_data import FOTOS
from kaart_data import PADEN
from plaatsen_geo import PLAATSEN_GEO
from plaats_cijfers import CIJFERS

_HIER = os.path.dirname(os.path.abspath(__file__))
STANDEN = {"bijna": "nog één plek", "vol": "nu vol"}


def standen():
    try:
        with open(os.path.join(_HIER, "plekken.json"), encoding="utf-8") as f:
            d = json.load(f)
    except FileNotFoundError:
        return {}
    return {s: w for s, w in d.get("plaatsen", {}).items() if s in PLAATSEN_GEO and w in STANDEN}


def woningen(slug):
    return CIJFERS.get(slug, {}).get("bag", {}).get("woningen", 0)


def nl(n):
    return f"{n:,}".replace(",", ".")


CSS = """<style>
.sk{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:20px;align-items:start}
.sk-kaart svg{width:100%;height:auto;aspect-ratio:1000/900;display:block;border-radius:var(--radius-lg);border:1px solid #e6d9c2;background:#dfe9e8}
.sk-land{fill:#fbf3e4;stroke:#ddcfb6}.sk-straal{fill:rgba(244,130,11,.14);stroke:#f4820b}
.sk-p{cursor:pointer;outline:none}.sk-p .d{fill:#fff;stroke:#6b5024}.sk-p.wg .d{fill:#ffc98a;stroke:#3c290f}
.sk-p.vol .d{fill:#cfc6b6;stroke:#8d8371}.sk-p.aan .d{fill:#f4820b;stroke:#3c290f}
.sk-p:hover .d,.sk-p:focus-visible .d{stroke:#f4820b}.sk-p:focus-visible .h{fill:rgba(244,130,11,.3)}
.sk-p text{fill:#3c290f;font-weight:700;paint-order:stroke;stroke:#fffaf2;stroke-linejoin:round;pointer-events:none}
.sk-zoom{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px}
.sk-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.85rem;margin:10px 0 0}.sk-leg i{display:inline-block;width:12px;height:12px;border-radius:50%;border:2px solid #3c290f;margin-right:6px;vertical-align:-1px}
.sk-bron{font-size:.8rem;margin:6px 0 0}
.sk-paneel{background:#3c290f;color:#f7f1e6;border-radius:var(--radius-lg);padding:22px}
.sk-paneel h3{color:#fff;margin:0 0 12px}.sk-paneel label{display:block;font-weight:700;color:#fff;margin-bottom:6px}
.sk-paneel select{width:100%;font:inherit;font-size:16px;padding:11px;border-radius:10px;border:1px solid #d9c8a8;background:#fff;color:#241906}
.sk-paneel input[type=range]{width:100%;accent-color:#f4820b;min-height:32px}
.sk-stand{border-top:1px solid #6b5024;margin-top:14px;padding-top:14px}.sk-stand b{display:block;font-size:1.5rem;color:#fff;line-height:1.2}
.sk-stand p{margin:6px 0 0;font-size:.93rem}.sk-stand .let{color:#ffc98a}
.sk-chips{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0 0}.sk-chips button{font:inherit;font-size:.85rem;min-height:36px;border:1px solid #8d7443;background:transparent;color:#fff;border-radius:999px;padding:4px 12px;cursor:pointer}
.sk-chips button:hover{border-color:#f4820b}.sk-paneel .btn{margin-top:16px}
.sk-lijst{columns:3;column-gap:28px;padding-left:0;list-style:none}.sk-lijst li{break-inside:avoid;margin:0 0 6px}
@media(max-width:900px){.sk{grid-template-columns:minmax(0,1fr)}.sk-paneel{order:-1}.sk-lijst{columns:2}}
@media(max-width:480px){.sk-lijst{columns:1}}
</style>"""

JS = r"""<script>
(function(){
  var D=__DATA__,L=__LAND__,vak=document.querySelector("[data-sk]");if(!vak)return;
  var svg=vak.querySelector("svg"),kies=vak.querySelector("select"),schuif=vak.querySelector("input[type=range]"),uit=vak.querySelector("[data-km]");
  var kop=vak.querySelector("[data-kop]"),tekst=vak.querySelector("[data-tekst]"),let_=vak.querySelector("[data-let]"),chips=vak.querySelector(".sk-chips");
  var P={},gekozen=[],midden=null,vb=[-20,40,1000,900];
  D.forEach(function(r){P[r[0]]={s:r[0],n:r[1],la:r[2],lo:r[3],x:r[4],y:r[5],wg:r[6],w:r[7],st:r[8]||""}});
  var A=Object.keys(P).map(function(s){return P[s]});
  function el(t,a,k){var e=document.createElementNS("http://www.w3.org/2000/svg",t);for(var n in a)e.setAttribute(n,a[n]);if(k!=null)e.textContent=k;return e}
  function km(a,b){var r=Math.PI/180,x=(b.lo-a.lo)*r*Math.cos((a.la+b.la)/2*r),y=(b.la-a.la)*r;return 6371*Math.sqrt(x*x+y*y)}
  function binnen(){var r=+schuif.value;return A.filter(function(p){return km(midden,p)<=r}).sort(function(a,b){return km(midden,a)-km(midden,b)}).map(function(p){return p.s})}
  function zoomOp(){if(!midden)return;var h=Math.max(150,+schuif.value*11.63*1.25);vb=[midden.x-h/0.9,midden.y-h,2*h/0.9,2*h]}
  function wissel(s){var i=gekozen.indexOf(s);if(i<0)gekozen.push(s);else gekozen.splice(i,1);klaar(s)}
  function teken(focus){
    svg.setAttribute("viewBox",vb.join(" "));svg.textContent="";var f=vb[2]/1000;
    L.forEach(function(d){svg.appendChild(el("path",{d:d,"class":"sk-land","stroke-width":1.5*f}))});
    if(midden)svg.appendChild(el("circle",{cx:midden.x,cy:midden.y,r:schuif.value*11.63,"class":"sk-straal","stroke-width":2*f}));
    var smal=svg.clientWidth&&svg.clientWidth<480,m=(smal?38:25)*f,bezet=[];
    var zicht=A.filter(function(p){return p.x>vb[0]&&p.x<vb[0]+vb[2]&&p.y>vb[1]&&p.y<vb[1]+vb[3]});
    function gewicht(p){return(p===midden?1e9:0)+(gekozen.indexOf(p.s)>-1?1e7:0)+p.w+(p.wg?100:0)}
    zicht.sort(function(a,b){return gewicht(b)-gewicht(a)});
    zicht.forEach(function(p){bezet.push([p.x-12*f,p.y-12*f,p.x+12*f,p.y+12*f,p.s])});
    zicht.forEach(function(p){
      var aan=gekozen.indexOf(p.s)>-1,b=p.n.length*m*.56,g=el("g",{"class":"sk-p"+(p.wg?" wg":"")+(p.st==="vol"?" vol":"")+(aan?" aan":""),tabindex:0,role:"button","aria-pressed":aan,"aria-label":p.n+(p.st==="vol"?", nu vol":p.st?", nog één plek":""),"data-s":p.s});
      function vakje(l){var x=l?p.x-(smal?25:18)*f:p.x+(smal?25:18)*f;return[l?x-b:x,p.y-m*.6,l?x:x+b,p.y+m*.5]}
      function vrij(k){return k[0]>vb[0]&&k[2]<vb[0]+vb[2]&&!bezet.some(function(q){return q[4]!==p.s&&k[0]<q[2]&&k[2]>q[0]&&k[1]<q[3]&&k[3]>q[1]})}
      var l=!vrij(vakje(false))&&vrij(vakje(true)),k=vakje(l);
      g.appendChild(el("circle",{"class":"h",cx:p.x,cy:p.y,r:(smal?40:24)*f,fill:"transparent"}));
      g.appendChild(el("circle",{"class":"d",cx:p.x,cy:p.y,r:(smal?16:aan?12:9)*f,"stroke-width":3*f}));
      if(vrij(k)){bezet.push(k.concat(p.s+"t"));g.appendChild(el("text",{x:l?k[2]:k[0],y:p.y+m*.33,"font-size":m,"stroke-width":5*f,"text-anchor":l?"end":"start"},p.n))}
      g.addEventListener("click",function(){wissel(p.s)});
      g.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" "){e.preventDefault();wissel(p.s)}});
      svg.appendChild(g);if(focus===p.s)g.focus({preventScroll:true});
    });
  }
  function klaar(focus){
    uit.textContent=schuif.value+" km";schuif.disabled=!midden;
    var R=gekozen.map(function(s){return P[s]}),som=0,zonder=0,vol=[],bijna=[],buiten=[];
    R.forEach(function(p){if(p.w)som+=p.w;else zonder++;if(p.st==="vol")vol.push(p.n);else if(p.st)bijna.push(p.n);if(!p.wg)buiten.push(p.n)});
    kop.textContent=R.length?R.length+(R.length===1?" plaats":" plaatsen")+" gekozen":"Nog geen plaatsen gekozen";
    tekst.textContent=!R.length?"Kies hierboven je plaats of tik op de kaart.":som?"Samen "+som.toLocaleString("nl-NL")+" woningen"+(zonder?" (van "+zonder+(zonder===1?" plaats":" plaatsen")+" hebben we geen cijfer)":"")+". Dat zegt niet hoeveel aanvragen er komen.":(R.length===1?"Van deze plaats":"Van deze plaatsen")+" hebben we geen woningcijfers.";
    function rij(a){return a.length>3?a.slice(0,3).join(", ")+" en "+(a.length-3)+" andere":a.join(" en ")}
    let_.textContent=[vol.length?"Nu vol: "+rij(vol)+". Meld je gerust aan, dan bellen we over de andere plaatsen.":"",bijna.length?"Nog één plek: "+rij(bijna)+".":"",buiten.length?"Hier zijn we nog nieuw: "+rij(buiten)+". Reken daar op weinig aanvragen.":""].filter(Boolean).join(" ");
    chips.textContent="";R.slice(0,24).forEach(function(p){var b=document.createElement("button");b.type="button";b.textContent=p.n+" ✕";b.setAttribute("aria-label",p.n+" weghalen");b.onclick=function(){wissel(p.s)};chips.appendChild(b)});
    var veld=document.getElementById("s-gebied");
    if(veld&&(R.length||veld.dataset.skGevuld)){veld.value=R.map(function(p){return p.n}).join(", ");veld.dataset.skGevuld="1";veld.dispatchEvent(new Event("input",{bubbles:true}))}
    teken(focus);
  }
  function start(s){midden=P[s]||null;kies.value=midden?s:"";gekozen=midden?binnen():[];zoomOp();klaar()}
  kies.addEventListener("change",function(){start(kies.value)});
  schuif.addEventListener("input",function(){if(midden){gekozen=binnen();zoomOp()}klaar()});
  vak.querySelectorAll("[data-vb]").forEach(function(b){b.addEventListener("click",function(){vb=b.dataset.vb.split(",").map(Number);teken()})});
  var q="";try{q=(new URLSearchParams(location.search).get("regio")||"").toLowerCase()}catch(e){}
  if(Object.prototype.hasOwnProperty.call(P,q)){schuif.value=5;start(q)}else klaar();
  // Op de kaartpagina staat het formulier onder de kaart en bestaat het nu nog niet.
  document.addEventListener("DOMContentLoaded",function(){if(gekozen.length)klaar()});
  var t;window.addEventListener("resize",function(){clearTimeout(t);t=setTimeout(function(){teken()},150)});
})();
</script>"""


def kaart_kiezer():
    st = standen()
    rijen = [[s, n, la, lo, x, y, 1 if wg else 0, woningen(s)] + ([st[s]] if s in st else [])
             for s, (n, la, lo, x, y, _, wg) in PLAATSEN_GEO.items()]
    js = JS.replace("__DATA__", json.dumps(rijen, ensure_ascii=False, separators=(",", ":"))).replace(
        "__LAND__", json.dumps(list(PADEN.values()), separators=(",", ":")))
    opties = "".join(f'<option value="{s}">{v[0]}</option>' for s, v in sorted(PLAATSEN_GEO.items(), key=lambda r: r[1][0]))
    vol = ('<span><i style="background:#cfc6b6;border-color:#8d8371"></i>Nu vol</span>' if "vol" in st.values() else "")
    return f"""{CSS}<div class="sk" data-sk>
  <div class="sk-kaart">
    <div class="sk-zoom" role="group" aria-label="Deel van de kaart"><button type="button" class="chip-k" data-vb="-20,40,1000,900">Flevoland en omgeving</button><button type="button" class="chip-k" data-vb="-560,800,720,648">Zuid-Holland</button><button type="button" class="chip-k" data-vb="-900,-260,2300,2070">Alles</button></div>
    <svg viewBox="-20 40 1000 900" role="group" aria-label="Kaart met plaatsen. Tik op een plaats om die te kiezen."></svg>
    <p class="sk-leg"><span><i style="background:#f4820b"></i>Door jou gekozen</span><span><i style="background:#ffc98a"></i>Ons werkgebied</span><span><i style="background:#fff;border-color:#6b5024"></i>Hier zijn we nog nieuw</span>{vol}</p>
    <p class="sk-bron">Grenzen: CBS via <a href="https://www.pdok.nl/" rel="nofollow noopener">PDOK</a>, <a href="https://creativecommons.org/licenses/by/4.0/deed.nl" rel="nofollow noopener license">CC BY 4.0</a>, vereenvoudigd. Niet elke provincie is getekend. Woningen: Kadaster (BAG), november 2026.</p>
  </div>
  <div class="sk-paneel">
    <h2 class="kop-klein">Kies je werkgebied</h2>
    <label for="sk-plaats">Waar zit je bedrijf?</label>
    <select id="sk-plaats"><option value="">Kies een plaats</option>{opties}</select>
    <label for="sk-km" style="margin-top:16px">Hoe ver wil je rijden? <span data-km>15 km</span></label>
    <input type="range" id="sk-km" min="5" max="40" step="1" value="15">
    <div class="sk-stand" aria-live="polite"><b data-kop></b><p data-tekst></p><p class="let" data-let></p></div>
    <div class="sk-chips"></div>
    <a class="btn btn-primary btn-block" href="#aanmelden">Meld je aan met deze plaatsen</a>
  </div>
</div>
<noscript><p>De kaart werkt alleen met JavaScript. Je kunt je plaatsen ook gewoon in het formulier typen.</p></noscript>
{js}"""


def vaste_knop(html):
    """Vaste knop op mobiel: hier meldt een schilder zich aan, dus niet naar het offerteformulier."""
    html, n = re.subn(r'<div class="sticky-cta">.*?</div>',
                      '<div class="sticky-cta"><a class="btn btn-primary btn-block" href="#aanmelden">Meld je bedrijf aan'
                      '<span class="pijl" aria-hidden="true">→</span></a></div>', html, flags=re.S)
    assert n == 1, "sticky-cta niet gevonden"
    return html


def build_schilder_kaart(write, formulier):
    # ---- gewone pagina
    cr, cr_ld = crumbs([("Home", "/"), ("Voor schilders", "/voor-schilders/"), ("Plaatsen", None)])
    st = standen()
    lijst = "".join(
        f'<li><strong>{PLAATSEN_GEO[s][0]}</strong>: {nl(woningen(s))} woningen{" (" + STANDEN[st[s]] + ")" if s in st else ""}</li>'
        for s in sorted((s for s in PLAATSEN_GEO if PLAATSEN_GEO[s][6]), key=lambda s: PLAATSEN_GEO[s][0]))
    nieuw = ", ".join(sorted(v[0] for v in PLAATSEN_GEO.values() if not v[6]))
    faqs = [
        ("Krijg ik uit elke plaats evenveel aanvragen?",
         "Nee. Het aantal aanvragen is nu nog klein en verschilt per plaats. We kunnen vooraf niet zeggen hoeveel je er krijgt. Komt er niets binnen, dan betaal je niets."),
        ("Is een groot werkgebied beter?",
         "Je krijgt dan misschien meer aanvragen, maar je rijdt ook meer. Kies liever plaatsen waar je voor een kleine klus ook naartoe wilt."),
        ("Kan ik mijn plaatsen later veranderen?",
         "Ja. Laat het ons weten en we passen het aan. Een plaats erbij of eraf kost niets."),
        ("Hoeveel schilders krijgen dezelfde aanvraag?",
         "Maximaal drie, inclusief jij. Wil je een aanvraag voor jou alleen, dan kan dat ook. Die kost het dubbele."),
    ]
    faq_html, faq_ld = faq_blok(faqs, "Vragen over je werkgebied")
    body = f"""{cr}
<section class="section-sm"><div class="wrap">
  <span class="badge">Voor schildersbedrijven</span>
  <h1>In welke plaatsen wil jij schilderen?</h1>
  <p class="lead">Kies waar je bedrijf zit en hoe ver je wilt rijden. Haal plaatsen weg of voeg ze toe op de kaart. Je keuze staat daarna vanzelf in het aanmeldformulier.</p>
  {kaart_kiezer()}
</div></section>
<section class="section soft"><div class="wrap">
  <div class="grid g2" style="gap:48px;align-items:start">
    <div>
      <h2>Je eerste 3 aanvragen zijn gratis</h2>
      <ul class="checklist">
        <li>Daarna betaal je per aanvraag: van € 22 voor binnenwerk tot € 55 voor zakelijk werk, excl. btw</li>
        <li>Je betaalt pas als je zelf ja zegt</li>
        <li>Geen abonnement, pauzeren kan altijd</li>
        <li>Maximaal drie schilders per aanvraag</li>
      </ul>
      <p>We zijn net begonnen, dus het aantal aanvragen is nog klein. Dat zeggen we er liever vooraf bij.</p>
      <p><a href="/voor-schilders/">Lees hoe het werkt en wat het kost</a></p>
    </div>
    <div id="aanmelden" style="scroll-margin-top:90px">{formulier}</div>
  </div>
</div></section>
<section class="section"><div class="wrap">
  <h2>Plaatsen in ons werkgebied</h2>
  <p>Achter elke plaats staat hoeveel woningen er zijn. Een groot deel daarvan heeft nu geen schilder nodig, dus lees het niet als een aantal klussen.</p>
  <ul class="sk-lijst">{lijst}</ul>
  <p class="sk-bron">Bron: Basisregistratie Adressen en Gebouwen (Kadaster), via PDOK, november 2026.</p>
  <h3>Hier zijn we nog nieuw</h3>
  <p>{nieuw}.</p>
  <p>Werk je in een van deze plaatsen? Dan kun je je ook aanmelden. Reken in het begin op weinig aanvragen.</p>
</div></section>
{faq_html}"""
    write("/voor-schilders/plaatsen/", vaste_knop(page(
        title("Schilderwerk zoeken in je eigen regio: kies je plaatsen"),
        "Schilder en op zoek naar klussen in de buurt? Kies op de kaart waar je wilt werken en meld je aan. De eerste 3 aanvragen zijn gratis, zonder abonnement.",
        "/voor-schilders/plaatsen/", body, [cr_ld, faq_ld])), prio=0.6)

    # ---- landingspagina voor advertenties en kaartjes
    write("/actie/schilder-worden/", actie_schilder(formulier), index=False)


# Standaardtekst van /actie/schilder-worden/. De social-route (social_route.py) maakt varianten met een
# eigen kop, zodat de pagina past bij de advertentie waar iemand op klikte.
ACTIE_SCHILDER = dict(
    pad="/actie/schilder-worden/", badge="Voor schildersbedrijven",
    h1="Schilder<span data-regio></span>? Je eerste 3 aanvragen zijn gratis",
    lead="Mensen vragen bij ons offertes aan. Jij krijgt hun gegevens en maakt je eigen offerte. We zijn net begonnen, dus het aantal aanvragen is nog klein.",
    title="Schilder? Je eerste 3 aanvragen gratis | Topschilder",
    description="Krijg als schilder aanvragen uit je eigen plaatsen. De eerste 3 zijn gratis, daarna betaal je per aanvraag. Geen abonnement.",
    usps=["Jij kiest de plaatsen, het soort werk en je maximum per maand",
          "Daarna per aanvraag: € 22 tot € 55 excl. btw, pas als je ja zegt",
          "Geen abonnement. Komt er niets binnen, dan betaal je niets"],
    hero_bg=None)


def actie_schilder(formulier, **anders):
    """Volledige HTML van de wervingspagina. Zonder argumenten precies /actie/schilder-worden/."""
    from actie_paginas import CSS as ACTIE_CSS, _regio_js
    a = dict(ACTIE_SCHILDER, **anders)
    f = FOTOS["buitenschilderwerk"]["hero"]["naam"]
    bg = a["hero_bg"] or (f'<img class="hero-bg" src="/assets/fotos/{f}-800.webp" srcset="/assets/fotos/{f}-800.webp 800w, '
                          f'/assets/fotos/{f}-1600.webp 1600w" sizes="100vw" width="1600" height="1067" alt="" loading="eager" '
                          'fetchpriority="high" decoding="async">')
    usps = "".join(f'<li><span class="check">{icon("check", 12)}</span><span>{t}</span></li>' for t in a["usps"])
    faqs = [
        ("Hoeveel aanvragen krijg ik?", "Dat kunnen we niet beloven. We zijn net begonnen en het verschilt per plaats. Je betaalt alleen voor wat je krijgt."),
        ("Ga ik na de drie gratis aanvragen vanzelf betalen?", "Nee. Je krijgt eerst bericht van ons. Zeg je niets, dan stopt het."),
        ("Wat als een aanvraag niet klopt?", "Werkt het nummer niet of is de aanvraag dubbel? Meld het binnen vijf werkdagen, dan betaal je er niet voor."),
        ("Wat heb ik nodig?", "Een geldige KvK-inschrijving en een aansprakelijkheidsverzekering voor je bedrijf."),
    ]
    body = f"""{ACTIE_CSS}
<section class="hero hero-foto actie">
{bg}
<div class="wrap hero-in">
  <div>
    <span class="badge badge-dark">{a["badge"]}</span>
    <h1>{a["h1"]}</h1>
    <p class="lead">{a["lead"]}</p>
    <ul class="hero-usps">{usps}</ul>
    <p><a href="#kaart" style="color:#fff">Kies je plaatsen op de kaart</a></p>
  </div>
  <div id="aanmelden" style="scroll-margin-top:90px">{formulier}</div>
</div>
</section>
<section class="section" id="kaart" style="scroll-margin-top:70px"><div class="wrap">
  <h2>Waar wil je werken?</h2>
  <p>Kies je plaats en hoe ver je wilt rijden. De plaatsen komen vanzelf in het formulier.</p>
  {kaart_kiezer()}
</div></section>
<section class="section soft"><div class="wrap">
  <h2>Zo werkt het</h2>
  <ol class="actie-stappen">
    <li><h3>Je meldt je aan</h3><p>Daarna bellen we je binnen één werkdag om je plaatsen door te nemen.</p></li>
    <li><h3>Je krijgt aanvragen</h3><p>Per e-mail, met de omschrijving, het telefoonnummer en de postcode van de klant.</p></li>
    <li><h3>Jij maakt de offerte</h3><p>Je spreekt de prijs zelf af met de klant. Wij zitten daar niet tussen.</p></li>
  </ol>
  <p style="margin-top:20px"><a href="/voor-schilders/">Bekijk een voorbeeldaanvraag en alle prijzen</a></p>
</div></section>
{faq_blok(faqs, "Vragen van schilders")[0]}
{_regio_js()}"""
    return vaste_knop(page(a["title"], a["description"], a["pad"], body, noindex=True))
