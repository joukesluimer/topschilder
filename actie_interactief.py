# -*- coding: utf-8 -*-
"""Twee campagnepagina's waar de bezoeker zelf iets doet (noindex, alleen voor advertenties, kaartjes en berichten).

- /actie/klik-je-huis/   tik aan wat er geschilderd moet worden en zie de richtprijzen opgeteld.
- /actie/met-de-buren/   maak een briefje of appje voor de buren.

Alle bedragen komen uit kosten_data.py. Wat iemand aantikt of intypt blijft in de browser. Alleen de lijst van
het huis gaat mee, en pas als iemand zelf een aanvraag verstuurt.
"""

import json

from actie_paginas import CSS as ACTIE_CSS, BTW_FAQ, CONTACT_FAQ, KOSTEN_FAQ, _regio_js
from components import page, faq_blok, kort_formulier, eur
from data import DIENSTEN
import prijsmodel as PM

_BUITEN, _BINNEN, _SPUIT, _ROT = "Buitenschilderwerk", "Binnenschilderwerk", "Spuitwerk", "Houtrot reparatie"


# sleutel: (kant, naam, dienst, klus in prijsmodel.py, eenheid enkelvoud, meervoud, beginaantal, stap, maximum)
# De bedragen komen uit prijsmodel.py, dus uit dezelfde kostenpagina's als de andere tools.
DELEN = {
    "kozijnen": ("buiten", "Kozijnen", _BUITEN, "buitenkozijn", "kozijn", "kozijnen", 6, 1, 40),
    "voordeur": ("buiten", "Voordeur", _BUITEN, "buitendeur", "deur", "deuren", 1, 1, 6),
    "dakkapel": ("buiten", "Dakkapel", _BUITEN, "dakkapel", "dakkapel", "dakkapellen", 1, 1, 4),
    "boeidelen": ("buiten", "Boeidelen", _BUITEN, "boeidelen_m", "meter", "meter", 12, 1, 80),
    "gevel": ("buiten", "Gevel", _BUITEN, "gevel_m2", "m²", "m²", 40, 5, 300),
    "schutting": ("buiten", "Schutting", _BUITEN, "schutting_m2", "m²", "m²", 20, 2, 120),
    "houtrot": ("buiten", "Houtrot", _ROT, "houtrot", "plek", "plekken", 1, 1, 20),
    "muren": ("binnen", "Muren", _BINNEN, "muren_m2", "m²", "m²", 40, 5, 400),
    "plafond": ("binnen", "Plafond", _BINNEN, "plafond_m2", "m²", "m²", 20, 5, 200),
    "trap": ("binnen", "Trap", _BINNEN, "trap", "trap", "trappen", 1, 1, 4),
    "binnendeuren": ("binnen", "Binnendeuren", _BINNEN, "binnendeur", "deur", "deuren", 4, 1, 20),
    "radiatoren": ("binnen", "Radiatoren", _SPUIT, "radiator", "radiator", "radiatoren", 2, 1, 15),
    "keuken": ("binnen", "Keukenkastjes", _SPUIT, "keukenfront", "front", "fronten", 16, 1, 50),
}

HUIS_CSS = """<style>
.kj{display:grid;grid-template-columns:minmax(0,1fr) 380px;gap:22px;align-items:start}
.kj-tabs{display:flex;gap:8px;margin-bottom:12px}
.kj-beeld svg{width:100%;height:auto;display:block;border-radius:var(--radius-lg);border:1px solid #e6d9c2}
.kj-beeld svg[hidden],.kj-delen[hidden]{display:none}
.kj-d{cursor:pointer}.kj-d .v{transition:fill .25s}.kj-d:hover .v{stroke:#f4820b;stroke-width:3}
.kj-d .b{fill:#fff;stroke:#3c290f;stroke-width:2.5}.kj-d .t{fill:#3c290f;font-size:24px;font-weight:800;text-anchor:middle}
.kj-d.aan .b{fill:#f4820b}.kj-d.aan .t{fill:#fff}
.kj-delen{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}.kj-delen .chip-k{min-height:42px}
.kj-lijst{background:#fff;border:1px solid var(--line);border-radius:var(--radius-lg);padding:20px;box-shadow:var(--shadow)}
.kj-lijst h2{font-size:1.25rem;margin:0 0 10px}.kj-lijst ul{list-style:none;padding:0;margin:0}
.kj-lijst li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 10px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line);margin:0}
.kj-lijst li small{color:var(--muted);display:block}
.kj-tel{display:flex;align-items:center;gap:6px}.kj-tel button{width:40px;height:40px;border-radius:10px;border:1px solid #d9c8a8;background:#fff;font-size:1.2rem;cursor:pointer;color:#3c290f}
.kj-tel button:hover{border-color:#f4820b}.kj-tel span{min-width:3.2em;text-align:center;font-weight:700}
.kj-staat{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:12px 0 0;font-size:.9rem}.kj-staat span{font-weight:700;margin-right:4px}
.kj-totaal{font-size:1.7rem;font-weight:800;color:var(--navy);margin:14px 0 2px;line-height:1.2}
.kj-noot{font-size:.87rem;color:var(--muted);margin:0 0 14px}
@media(max-width:900px){.kj{grid-template-columns:minmax(0,1fr)}}
</style>"""

# Kleuren: "v" krijgt bij aantikken de frisse kleur uit data-n; anders de verweerde kleur uit data-o.
BUITEN_SVG = """<svg viewBox="0 0 800 520" data-kant="buiten" aria-hidden="true">
<rect width="800" height="520" fill="#dcebee"/><circle cx="700" cy="80" r="38" fill="#ffd08a"/><rect y="440" width="800" height="80" fill="#b5c495"/>
<path d="M300 440h110l40 80H250z" fill="#d8cdb9"/>
<g class="kj-d" data-d="schutting"><path class="v" data-o="#a79a86" data-n="#8a5a34" d="M560 320h220v124H560z"/><path d="M587 320v124M615 320v124M642 320v124M670 320v124M697 320v124M725 320v124M752 320v124M560 345h220M560 420h220" stroke="#3c290f" stroke-opacity=".28" stroke-width="3"/><circle class="b" cx="672" cy="382" r="19"/><text class="t" x="672" y="390">+</text></g>
<path d="M60 250L305 70l245 180z" fill="#7a4a38"/>
<g class="kj-d" data-d="gevel"><path class="v" data-o="#c9a78c" data-n="#f6ecd9" d="M90 262h430v180H90z"/><circle class="b" cx="322" cy="300" r="19"/><text class="t" x="322" y="308">+</text></g>
<g class="kj-d" data-d="dakkapel"><path class="v" data-o="#b5aa99" data-n="#ffffff" d="M222 128h166v96H222z"/><path d="M212 116h186v14H212z" fill="#5d5246"/><path d="M236 146h62v62h-62zM312 146h62v62h-62z" fill="#bcdbe6"/><circle class="b" cx="305" cy="176" r="19"/><text class="t" x="305" y="184">+</text></g>
<g class="kj-d" data-d="boeidelen"><path class="v" data-o="#a69a88" data-n="#ffffff" d="M46 244h518v22H46z"/><circle class="b" cx="80" cy="255" r="19"/><text class="t" x="80" y="263">+</text></g>
<g class="kj-d" data-d="kozijnen"><path class="v" data-o="#b0a391" data-n="#2f6f5e" d="M116 296h128v104H116zM420 296h84v104h-84z"/><path d="M128 308h46v80h-46zM186 308h46v80h-46zM432 308h60v80h-60z" fill="#bcdbe6"/><circle class="b" cx="180" cy="348" r="19"/><text class="t" x="180" y="356">+</text></g>
<g class="kj-d" data-d="voordeur"><path class="v" data-o="#8d7f6c" data-n="#f4820b" d="M284 326h76v116h-76z"/><path d="M298 338h48v30h-48z" fill="#bcdbe6"/><circle cx="350" cy="396" r="4" fill="#3c290f"/><circle class="b" cx="318" cy="402" r="19"/><text class="t" x="318" y="410">+</text></g>
<g class="kj-d" data-d="houtrot"><path class="v" data-o="#5b4632" data-n="#2f6f5e" d="M414 396h96v16h-96z"/><path d="M420 400l14 8 10-7 12 9 16-8" stroke="#2c1e10" stroke-width="3" fill="none"/><circle class="b" cx="506" cy="420" r="19"/><text class="t" x="506" y="428">+</text></g>
</svg>"""

BINNEN_SVG = """<svg viewBox="0 0 800 520" data-kant="binnen" aria-hidden="true" hidden>
<rect width="800" height="520" fill="#e9dfcf"/><rect y="440" width="800" height="80" fill="#a9805a"/>
<g class="kj-d" data-d="muren"><path class="v" data-o="#d9cdb8" data-n="#9dbfb1" d="M0 70h800v370H0z"/><circle class="b" cx="60" cy="150" r="19"/><text class="t" x="60" y="158">+</text></g>
<g class="kj-d" data-d="plafond"><path class="v" data-o="#cbc0ad" data-n="#ffffff" d="M0 0h800l-40 70H40z"/><circle class="b" cx="400" cy="34" r="19"/><text class="t" x="400" y="42">+</text></g>
<path d="M110 120h140v150H110z" fill="#fff"/><path d="M122 132h52v126h-52zM186 132h52v126h-52z" fill="#bcdbe6"/>
<g class="kj-d" data-d="radiatoren"><path class="v" data-o="#b9ad99" data-n="#ffffff" d="M100 310h160v96H100z"/><path d="M122 318v80M145 318v80M168 318v80M191 318v80M214 318v80M237 318v80" stroke="#3c290f" stroke-opacity=".25" stroke-width="4"/><circle class="b" cx="180" cy="358" r="19"/><text class="t" x="180" y="366">+</text></g>
<g class="kj-d" data-d="binnendeuren"><path class="v" data-o="#b3a48c" data-n="#ffffff" d="M296 180h96v260h-96z"/><path d="M310 196h68v92h-68zM310 306h68v118h-68z" fill="none" stroke="#3c290f" stroke-opacity=".3" stroke-width="3"/><circle cx="382" cy="300" r="5" fill="#3c290f"/><circle class="b" cx="344" cy="244" r="19"/><text class="t" x="344" y="252">+</text></g>
<g class="kj-d" data-d="trap"><path class="v" data-o="#b09a7c" data-n="#f6efe3" d="M420 440v-40h26v-40h26v-40h26v-40h26v-40h26v-40h26v240z"/><path d="M420 400h26v-40h26v-40h26v-40h26v-40h26v-40h26" fill="none" stroke="#3c290f" stroke-opacity=".5" stroke-width="4"/><circle class="b" cx="540" cy="372" r="19"/><text class="t" x="540" y="380">+</text></g>
<g class="kj-d" data-d="keuken"><path class="v" data-o="#b8a78c" data-n="#2f6f5e" d="M606 130h184v86H606zM606 320h184v120H606z"/><path d="M698 130v86M698 320v120M606 352h184" stroke="#fff" stroke-opacity=".7" stroke-width="3"/><path d="M598 304h202v16H598z" fill="#f3ece0"/><circle class="b" cx="698" cy="392" r="19"/><text class="t" x="698" y="400">+</text></g>
</svg>"""

HUIS_JS = r"""<script>
(function(){
  var D=__DATA__,vak=document.querySelector("[data-kj]");if(!vak)return;
  var keuze={},form=document.querySelector("#offerte form"),oms=form.querySelector("[name=omschrijving]"),raakt=false,staat="";
  function eur(n){return"€ "+Math.round(n).toLocaleString("nl-NL")}
  function kant(k){vak.querySelectorAll("[data-kant]").forEach(function(e){if(e.dataset.kant===k)e.removeAttribute("hidden");else e.setAttribute("hidden","")});
    vak.querySelectorAll("[data-tab]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.tab===k)})}
  function wissel(s){if(keuze[s])delete keuze[s];else keuze[s]=D[s].n;teken()}
  function stel(s,d){var x=D[s],n=keuze[s]+d*x.st;if(n<=0)delete keuze[s];else keuze[s]=Math.min(x.mx,n);teken(s,d)}
  function knop(t,label,fn){var b=document.createElement("button");b.type="button";b.textContent=t;b.setAttribute("aria-label",label);b.onclick=fn;return b}
  function teken(focus,kantje){
    var van=0,tot=0,per={},regels=[],ul=vak.querySelector(".kj-lijst ul"),namen=Object.keys(D).filter(function(s){return keuze[s]});
    ul.textContent="";
    var rs=[];namen.forEach(function(s){var x=D[s],n=keuze[s],r=TSPrijs.regel(x.k,n,{staat:staat}),a=r[0],b=r[1],een=n===1?x.e[0]:x.e[1];rs.push(r);per[x.d]=(per[x.d]||0)+b;regels.push(x.naam+" ("+n+" "+een+")");
      var li=document.createElement("li"),t=document.createElement("div"),st=document.createElement("strong"),sm=document.createElement("small"),c=document.createElement("div"),sp=document.createElement("span");
      st.textContent=x.naam;sm.textContent=eur(a)+" tot "+eur(b);t.appendChild(st);t.appendChild(sm);c.className="kj-tel";sp.textContent=n+" "+een;
      var min=knop("−",x.naam+": minder",function(){stel(s,-1)}),plus=knop("+",x.naam+": meer",function(){stel(s,1)});
      c.appendChild(min);c.appendChild(sp);c.appendChild(plus);li.appendChild(t);li.appendChild(c);ul.appendChild(li);
      if(focus===s)(kantje<0?min:plus).focus({preventScroll:true})});
    vak.querySelector("[data-leeg]").hidden=!!namen.length;vak.querySelector("[data-vol]").hidden=!namen.length;
    var tt=TSPrijs.totaal(rs);van=tt[0];tot=tt[1];
    vak.querySelector(".kj-totaal").textContent=eur(van)+" tot "+eur(tot);
    vak.querySelector("[data-klein]").hidden=!tt[2];
    vak.querySelectorAll("[data-staat]").forEach(function(b){b.setAttribute("aria-pressed",b.dataset.staat===staat)});
    vak.querySelectorAll("[data-d]").forEach(function(g){var aan=!!keuze[g.dataset.d];
      if(g.tagName==="BUTTON")g.setAttribute("aria-pressed",aan);else{g.classList.toggle("aan",aan);g.querySelector(".t").textContent=aan?"✓":"+";g.querySelectorAll(".v").forEach(function(v){v.setAttribute("fill",aan?v.dataset.n:v.dataset.o)})}});
    oms.value=namen.length?"Aangeklikt: "+regels.join(", ")+". Richtprijs "+eur(van)+" tot "+eur(tot)+".":"";
    var hoofd=Object.keys(per).sort(function(a,b){return per[b]-per[a]})[0];
    if(!raakt&&hoofd){form.querySelectorAll("[name=dienst]").forEach(function(r){r.checked=r.value===hoofd});form.dispatchEvent(new Event("cv:ingevuld"))}
  }
  vak.querySelectorAll("[data-d]").forEach(function(g){g.addEventListener("click",function(){wissel(g.dataset.d)})});
  vak.querySelectorAll("[data-tab]").forEach(function(b){b.addEventListener("click",function(){kant(b.dataset.tab)})});
  vak.querySelectorAll("[data-staat]").forEach(function(b){b.addEventListener("click",function(){staat=staat===b.dataset.staat?"":b.dataset.staat;teken()})});
  form.addEventListener("change",function(e){if(e.target.name==="dienst"&&e.isTrusted)raakt=true});
  oms.value="";teken();
})();
</script>"""


def _vast(html, doel, tekst="Gratis offertes aanvragen"):
    oud = '<div class="sticky-cta"><a class="btn btn-primary btn-block" href="/offerte-aanvragen/">'
    assert oud in html, "sticky-cta niet gevonden"
    return html.replace(oud, oud.replace("/offerte-aanvragen/", doel))


NIEUW = ('<ul class="hero-tags" hidden></ul><p class="actie-nieuw" data-regio-nieuw hidden>Topschilder is nog nieuw in <b></b>. '
         'We zoeken per aanvraag een schilder die bij je klus past. Vinden we er geen, dan laten we je dat weten.</p>')


def build_klik_je_huis(write):
    data = {s: {"naam": n, "d": d, "k": k, "p": list(PM.KLUSSEN[k]["band"]), "e": [e1, e2], "n": b, "st": st, "mx": mx}
            for s, (_, n, d, k, e1, e2, b, st, mx) in DELEN.items()}
    chips = "".join(
        f'<div class="kj-delen" data-kant="{kant}"{"" if kant == "buiten" else " hidden"} role="group" aria-label="Onderdelen {kant}">'
        + "".join(f'<button type="button" class="chip-k" data-d="{s}" aria-pressed="false">{v[1]}</button>' for s, v in DELEN.items() if v[0] == kant)
        + "</div>" for kant in ("buiten", "binnen"))
    form = kort_formulier("Wat is het grootste deel van de klus?", "dienst", [(d["naam"], d["naam"]) for d in DIENSTEN],
                          '<input type="hidden" name="omschrijving" value="">')
    body = f"""{ACTIE_CSS}{HUIS_CSS}
<section class="section-sm actie"><div class="wrap">
  <span class="badge">Gratis richtprijs</span>
  <h1>Tik aan wat er geschilderd moet worden<span data-regio></span></h1>
  <p class="lead">Je ziet meteen wat het ongeveer kost. Daarna kun je met jouw lijstje offertes aanvragen, maar dat hoeft niet.</p>
  <div class="kj" data-kj>
    <div class="kj-beeld">
      <div class="kj-tabs" role="group" aria-label="Kant van het huis"><button type="button" class="chip-k" data-tab="buiten" aria-pressed="true">Buiten</button><button type="button" class="chip-k" data-tab="binnen" aria-pressed="false">Binnen</button></div>
      {BUITEN_SVG}{BINNEN_SVG}{chips}
    </div>
    <div class="kj-lijst">
      <h2>Jouw lijstje</h2>
      <p data-leeg>Nog leeg. Tik op een onderdeel van het huis of op een knop eronder.</p>
      <ul></ul>
      <div data-vol hidden aria-live="polite">
        <div class="kj-staat" role="group" aria-label="Staat van het schilderwerk"><span>Hoe ziet het er nu uit?</span>{"".join(f'<button type="button" class="chip-k" data-staat="{k}" aria-pressed="false" title="{v["uitleg"]}">{v["naam"]}</button>' for k, v in PM.STAAT.items())}</div>
        <p class="kj-totaal"></p>
        <p class="kj-noot" data-klein hidden>Kleine klus: een schilder rekent minstens een halve dag plus voorrijkosten, ongeveer {eur(PM.MINIMUM[0])} tot {eur(PM.MINIMUM[1])}.</p>
        <p class="kj-noot">Zo komt de prijs tot stand: aantal keer de richtprijs van onze kostenpagina's, inclusief materiaal en 9% btw. Kies je hoe het er nu uitziet, dan rekenen we met dat deel van de bandbreedte (goed: onderkant, slecht: bovenkant). Een steiger of hoogwerker zit er niet bij. De offerte van de schilder is leidend.</p>
        <a class="btn btn-primary btn-block" href="#offerte">Vraag offertes aan met dit lijstje</a>
      </div>
    </div>
  </div>
  <noscript><p>Het huis werkt alleen met JavaScript. Bekijk anders <a href="/prijzen/">alle richtprijzen</a>.</p></noscript>
</div></section>
<section class="hero actie"><div class="wrap hero-in">
  <div>
    <h2 style="color:#fff">Wil je weten wat het echt kost?</h2>
    <p class="lead">Dan moet een schilder je huis zien. Vraag tot 3 offertes aan en vergelijk ze rustig.</p>
    <ul class="hero-usps"><li><span class="check">✓</span><span>Gratis en vrijblijvend</span></li><li><span class="check">✓</span><span>Maximaal 3 schilders nemen contact op</span></li><li><span class="check">✓</span><span>Je lijstje gaat mee, dus je hoeft het niet opnieuw te vertellen</span></li></ul>
    {NIEUW}
  </div>
  <div>{form}</div>
</div></section>
{faq_blok([("Waarom zit er zoveel verschil tussen het laagste en het hoogste bedrag?",
            "Dat komt vooral door de staat van het hout en de muren. Moet er veel geschuurd of gerepareerd worden, dan kost het meer tijd. Ook de hoogte en de bereikbaarheid tellen mee."),
           BTW_FAQ, CONTACT_FAQ, KOSTEN_FAQ])[0]}
{PM.script()}{HUIS_JS.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))}
{_regio_js()}"""
    write("/actie/klik-je-huis/", _vast(page(
        "Wat kost jouw schilderwerk? Tik het aan | Topschilder",
        "Tik op een tekening aan wat er geschilderd moet worden en zie meteen een richtprijs. Daarna kun je gratis tot 3 offertes aanvragen.",
        "/actie/klik-je-huis/", body, noindex=True), "#offerte"), index=False)


BUREN_CSS = """<style>
.mb{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:28px;align-items:start}
.mb-v{display:grid;gap:14px}.mb-v label{font-weight:700;color:var(--navy);display:block;margin-bottom:5px}
.mb-v input:not([type=checkbox]),.mb-v select{width:100%;font:inherit;font-size:16px;padding:11px 13px;border:1px solid #d9c8a8;border-radius:10px;background:#fff;color:var(--ink)}
.mb-v .mb-vink{display:flex;gap:10px;align-items:center;font-weight:400;color:var(--body)}.mb-vink input{width:20px;height:20px;accent-color:var(--accent)}
.mb-brief{background:#fffdf7;border:1px solid #e6d9c2;border-top:8px solid var(--accent);border-radius:6px;box-shadow:var(--shadow-lg);padding:26px 28px;white-space:pre-wrap;overflow-wrap:anywhere;color:#241906;font-size:1.05rem;line-height:1.55}
.mb-knop{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}
#mb-druk{display:none}
@media(max-width:860px){.mb{grid-template-columns:minmax(0,1fr)}.mb-knop .btn{flex:1 1 100%}}
@media print{@page{size:A4;margin:0}body.mb-print>*:not(#mb-druk){display:none!important}body.mb-print #mb-druk{display:block}
#mb-druk div{height:148mm;padding:18mm 20mm;box-sizing:border-box;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13pt;line-height:1.5;color:#000;overflow:hidden}#mb-druk div+div{border-top:1px dashed #999}}
</style>"""

BUREN_JS = r"""<script>
(function(){
  var vak=document.querySelector("[data-mb]");if(!vak)return;
  var brief=vak.querySelector(".mb-brief"),meld=vak.querySelector("[data-meld]");
  function w(id){return document.getElementById("mb-"+id).value.trim()}
  function tekst(){
    var naam=w("naam"),nr=w("nr"),hoe=w("hoe"),plan=w("plan"),werk=w("werk");
    var r=["Beste buren,","","Wij willen "+werk+" laten schilderen"+(plan?", het liefst "+plan:"")+". Misschien is jullie huis ook aan de beurt. Zullen we samen offertes vragen?","",
      "Iedereen beslist zelf en krijgt een eigen rekening. We vragen de schilder wel of het scheelt als hij meer huizen in één straat doet.","",
      "Doe je mee, of wil je er even over praten? "+(hoe?"Laat het weten via "+hoe+".":"Loop gerust even langs."),"","Groet,",(naam||"[je naam]")+(nr?", nummer "+nr:"")];
    if(document.getElementById("mb-link").checked)r.push("","Meer uitleg: topschilder.nl/actie/met-de-buren");
    return r.join("\n");
  }
  function teken(){brief.textContent=tekst();meld.textContent=""}
  vak.addEventListener("input",teken);vak.addEventListener("change",teken);teken();
  function kopieer(){
    function klaar(){meld.textContent="Gekopieerd. Je kunt de tekst nu plakken."}
    function hand(){var s=getSelection(),r=document.createRange();r.selectNodeContents(brief);s.removeAllRanges();s.addRange(r);meld.textContent="Kopiëren lukt niet vanzelf. De tekst is geselecteerd, dus je kunt hem zelf kopiëren."}
    if(navigator.clipboard)navigator.clipboard.writeText(tekst()).then(klaar,hand);else hand();
  }
  vak.querySelector("[data-app]").addEventListener("click",function(){window.open("https://wa.me/?text="+encodeURIComponent(tekst()),"_blank","noopener")});
  vak.querySelector("[data-kopie]").addEventListener("click",kopieer);
  vak.querySelector("[data-druk]").addEventListener("click",function(){
    var d=document.createElement("div");d.id="mb-druk";for(var i=0;i<2;i++){var e=document.createElement("div");e.textContent=tekst();d.appendChild(e)}
    document.body.appendChild(d);document.body.classList.add("mb-print");
    window.addEventListener("afterprint",function(){d.remove();document.body.classList.remove("mb-print")},{once:true});window.print();
  });
})();
</script>"""


def build_met_de_buren(write):
    form = kort_formulier("Hoeveel huizen doen er mee?", "omvang", [
        ("Samen met de buren: 2 huizen", "2 huizen"), ("Samen met de buren: 3 of 4 huizen", "3 of 4 huizen"),
        ("Samen met de buren: 5 of meer huizen", "5 of meer"), ("Samen met de buren: nog niet bekend", "Weet ik nog niet")],
        f'<input type="hidden" name="dienst" value="{_BUITEN}">')
    werk = "".join(f'<option value="{w}">{l}</option>' for w, l in [
        ("de kozijnen", "De kozijnen"), ("de hele buitenkant", "De hele buitenkant"), ("de dakkapel", "De dakkapel"),
        ("de boeidelen", "De boeidelen"), ("de schuttingen", "De schuttingen")])
    plan = "".join(f'<option value="{w}">{l}</option>' for w, l in [
        ("", "Weet ik nog niet"), ("dit voorjaar", "Dit voorjaar"), ("deze zomer", "Deze zomer"), ("dit najaar", "Dit najaar"), ("volgend jaar", "Volgend jaar")])
    body = f"""{ACTIE_CSS}{BUREN_CSS}
<section class="section-sm actie"><div class="wrap">
  <span class="badge">Samen met de straat</span>
  <h1>Samen met de buren laten schilderen<span data-regio></span>?</h1>
  <p class="lead">Huizen uit hetzelfde jaar zijn vaak tegelijk aan de beurt. Maak hier een briefje of appje voor je buren. Het kost niets en je hoeft je gegevens niet achter te laten.</p>
  <div class="mb" data-mb>
    <div class="mb-v">
      <div><label for="mb-werk">Wat wil je laten schilderen?</label><select id="mb-werk">{werk}</select></div>
      <div><label for="mb-plan">Wanneer ongeveer?</label><select id="mb-plan">{plan}</select></div>
      <div><label for="mb-naam">Je voornaam</label><input id="mb-naam" maxlength="40" autocomplete="given-name"></div>
      <div><label for="mb-nr">Je huisnummer</label><input id="mb-nr" maxlength="10"></div>
      <div><label for="mb-hoe">Hoe kunnen buren reageren?</label><input id="mb-hoe" maxlength="80" placeholder="Bijvoorbeeld de buurtapp"></div>
      <label class="mb-vink"><input type="checkbox" id="mb-link" checked> Zet de link naar deze pagina eronder</label>
      <p style="font-size:.9rem;margin:0">Wat je hier invult, blijft in je browser. Wij slaan het niet op.</p>
    </div>
    <div>
      <div class="mb-brief" aria-label="Voorbeeld van je briefje"></div>
      <div class="mb-knop"><button type="button" class="btn btn-primary" data-app>Deel via WhatsApp</button><button type="button" class="btn btn-ghost" data-kopie>Kopieer de tekst</button><button type="button" class="btn btn-ghost" data-druk>Print 2 briefjes</button></div>
      <p data-meld aria-live="polite"></p>
    </div>
  </div>
</div></section>
<section class="section soft"><div class="wrap">
  <h2>Zo pak je het aan</h2>
  <ol class="actie-stappen">
    <li><h3>Vraag wie er mee wil doen</h3><p>Twee of drie huizen is al genoeg om het samen te vragen.</p></li>
    <li><h3>Maak per huis een lijstje</h3><p>Schrijf op hoeveel kozijnen en deuren er zijn en waar het hout zacht is.</p></li>
    <li><h3>Vraag een prijs per huis</h3><p>Dan kan iedereen zelf ja of nee zeggen. Vraag ook of het scheelt als hij meer huizen achter elkaar doet.</p></li>
  </ol>
</div></section>
<section class="hero actie"><div class="wrap hero-in">
  <div>
    <h2 style="color:#fff">Al buren gevonden?</h2>
    <p class="lead">Vraag samen tot 3 offertes aan. Eén van jullie vult het formulier in. De schilder hoort daarna zelf hoe het bij de andere huizen zit.</p>
    <ul class="hero-usps"><li><span class="check">✓</span><span>Gratis en vrijblijvend</span></li><li><span class="check">✓</span><span>Maximaal 3 schilders nemen contact op</span></li></ul>
    {NIEUW}
  </div>
  <div>{form}</div>
</div></section>
{faq_blok([("Krijgen we korting als we het samen doen?",
            "Dat beslist de schilder. Die hoeft maar één keer naar de straat te komen, dus je kunt er gerust naar vragen. Beloven kunnen wij het niet."),
           ("Moeten alle huizen hetzelfde laten doen?", "Nee. Vraag een prijs per huis. Dan kan de één alleen de kozijnen doen en de ander de hele buitenkant."),
           ("Wie betaalt de schilder?", "Ieder huis betaalt zijn eigen rekening. Spreek dat vooraf af en laat het op de offerte zetten."),
           BTW_FAQ, CONTACT_FAQ])[0]}
{BUREN_JS}
{_regio_js()}"""
    write("/actie/met-de-buren/", _vast(page(
        "Samen met de buren laten schilderen | Topschilder",
        "Maak een briefje of appje om samen met je buren een schilder te zoeken. Gratis, en je hoeft niets achter te laten.",
        "/actie/met-de-buren/", body, noindex=True), "#offerte"), index=False)
