"""Visie-sessie (ronde 6): waarom Topschilder bestaat.

De visie van de eigenaar staat voorop, het verdienmodel staat achteraan (over-ons,
FAQ en een link in de footer). Twee kanten: voor de schilder en voor jou als klant.

Regels: B1, geen harde garanties, geen aantallen of citaten, geen "onafhankelijk",
nooit "onze schilders". "Echte vakmensen" en "eerlijke prijzen" alleen als streven.
"""
import os

from components import icon

# Gedeelde inhoud, zodat homepage en over-ons hetzelfde verhaal vertellen.
SCHILDER = {
    "kop": "Voor de schilder",
    "titel": "Tijd voor het vak",
    "tekst": ("Een goede schilder wil schilderen. Maar klanten vinden kost veel tijd en energie, "
              "en niet iedere vakman is daar goed in. Zo worden uitstekende schilders soms "
              "overgeslagen. Daarom brengen wij hen in contact met mensen uit de regio die een "
              "schilder zoeken. Dan kan de schilder doen waar hij goed in is: zijn vak."),
    "punten": ["Aanvragen uit het eigen werkgebied",
               "Zelf bepalen hoeveel werk je aanneemt",
               "Minder tijd kwijt aan klanten zoeken"],
}
KLANT = {
    "kop": "Voor jou als klant",
    "titel": "Weten waar je aan toe bent",
    "tekst": ("Wat hoort schilderwerk eigenlijk te kosten? Voor veel mensen is dat een raadsel. "
              "Als je offertes naast elkaar legt, zie je wat normaal is en wat er in een offerte "
              "hoort te staan. Zo kies je niet meer op goed geluk. Ons streven: dat je zaken doet "
              "met echte vakmensen, voor een eerlijke prijs."),
    "punten": ["Tot drie offertes om te vergelijken",
               "Richtprijzen en uitleg per klus",
               "Zelf kiezen, je zit nergens aan vast"],
}


def _kant(k, ic, mod):
    punten = "".join(f"<li>{p}</li>" for p in k["punten"])
    return (f'<div class="vs-kant vs-{mod} reveal">'
            f'<p class="vs-kop"><span class="vs-ic">{icon(ic, 20)}</span>{k["kop"]}</p>'
            f'<h3>{k["titel"]}</h3><p>{k["tekst"]}</p>'
            f'<ul class="checklist">{punten}</ul></div>')


def visie_sectie():
    """Homepage-sectie, direct na 'Zo werkt het'."""
    return f"""<section class="section vs-sectie" id="visie" aria-labelledby="vs-titel">
<div class="wrap">
  <div class="center vs-intro">
    <span class="badge">Waarom Topschilder bestaat</span>
    <h2 id="vs-titel">Vakmensen aan het werk, jij met een helder beeld</h2>
    <p class="lead">Een specialist moet bezig kunnen zijn met waar hij goed in is: zijn vak. En jij moet een schilder kunnen kiezen zonder te gokken wat de klus hoort te kosten. Daarom brengen we die twee bij elkaar.</p>
  </div>
  <div class="vs-kanten">
    {_kant(SCHILDER, "roller", "schilder")}
    {_kant(KLANT, "house", "klant")}
  </div>
  <p class="center vs-meer"><a href="/over-ons/#visie">Lees meer over waar we voor staan →</a></p>
</div>
</section>"""


def visie_over_ons():
    """Blok voor de over-ons-pagina, binnen een .prose-kolom."""
    return f"""<section class="vs-over" id="visie" aria-labelledby="vs-over-titel">
  <h2 id="vs-over-titel">Waar we voor staan</h2>
  <p>Topschilder is gebouwd rond één idee: een vakman moet bezig kunnen zijn met zijn vak, en een klant moet weten waar hij aan toe is. Wij brengen die twee bij elkaar.</p>
  <div class="vs-kanten vs-kanten-smal">
    {_kant(SCHILDER, "roller", "schilder")}
    {_kant(KLANT, "house", "klant")}
  </div>
</section>"""


def verdienmodel_over_ons():
    """Uitleg van het verdienmodel, onderaan de over-ons-pagina."""
    return """<h2 id="verdienmodel">Hoe we geld verdienen</h2>
  <p>Daar doen we niet geheimzinnig over. Schildersbedrijven betalen ons per aanvraag die ze ontvangen. Voor jou als aanvrager is de dienst gratis en er zit geen opslag op de offertes: de schilder rekent zijn normale prijs. Wij hebben er belang bij dat je een goede schilder vindt, want een bedrijf dat structureel slecht werk levert of niet terugbelt, kost ons uiteindelijk klanten.</p>"""


def verrijk(path, html):
    """Laadt visie.css alleen op pagina's met een visieblok."""
    if 'class="vs-kanten' in html:
        html = html.replace("</head>", '<link rel="stylesheet" href="/assets/css/visie.css"></head>', 1)
    return html


def schrijf_css(out):
    d = os.path.join(out, "assets", "css")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "visie.css"), "w", encoding="utf-8") as f:
        f.write(CSS)


CSS = r"""/* Visie-sessie: twee kanten van Topschilder */
.vs-intro{max-width:660px;margin:0 auto 40px}
.vs-kanten{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px;max-width:980px;margin:0 auto}
.vs-kant{background:#fff;border:1px solid var(--line);border-radius:var(--radius-lg);padding:28px 26px 18px;box-shadow:var(--shadow);border-top:4px solid var(--accent)}
.vs-klant{border-top-color:var(--green)}
.vs-kop{display:flex;align-items:center;gap:10px;margin:0 0 12px;font-size:.8rem;font-weight:750;letter-spacing:.04em;text-transform:uppercase;color:#a35200}
.vs-klant .vs-kop{color:var(--green)}
.vs-ic{width:36px;height:36px;flex:0 0 36px;border-radius:10px;display:grid;place-items:center;background:var(--accent-soft);color:var(--accent-dark)}
.vs-klant .vs-ic{background:#e7f5ef;color:var(--green)}
.vs-kant h3{margin:0 0 10px;font-size:1.3rem}
.vs-kant .checklist{margin:16px 0 0}
.vs-meer{margin:28px 0 0;font-weight:650}
.vs-over{margin:8px 0 10px}
.vs-kanten-smal{grid-template-columns:1fr;gap:16px;margin:20px 0 6px}
.vs-kanten-smal .vs-kant{box-shadow:none}
@media(max-width:700px){.vs-kanten{grid-template-columns:1fr}.vs-kant{padding:22px 18px 12px}}
"""
