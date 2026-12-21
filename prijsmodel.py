# -*- coding: utf-8 -*-
"""Eén rekenmodel voor alle prijstools van topschilder.nl (ronde calculaties december 2026).

Waarom: de verfcalculator, de huiscalculator, klik-je-huis, de snelle prijsindicator en de
offertecheck rekenden elk op hun eigen manier. Nu halen ze hun bandbreedtes en hun rekenregels
hier vandaan, en draait in de browser precies dezelfde rekenregel (JS hieronder) als in Python.
tests/test_prijzen.py controleert dat.

Bronnen van de getallen:
- Bandbreedtes per klus: de kostenpagina's (kosten_data.py, kosten_ronde4.py, kosten_ronde5.py) en
  PRIJSBANDEN. Die zijn in november en december 2026 naast openbare prijspagina's gelegd; zie
  CALCULATIES-DEC.md voor bron en datum per getal. Hier staan dus geen nieuwe klusprijzen.
- Rekenregels (staat van het werk, lagen, hoogte, minimum per klus, btw): hieronder, met uitleg.

Alle bedragen zijn inclusief materiaal en 9% btw, behalve het uurloon (exclusief btw).
"""

import json
import math

from data import PRIJSINDEX
from kosten_data import KOSTEN_BY_SLUG as _K, PRIJSBANDEN as _B


def _k(slug):
    return (_K[slug]["van"], _K[slug]["tot"])


def _b(sleutel):
    return (_B[sleutel]["van"], _B[sleutel]["tot"])


def _extra(slug, begin):
    import re
    for label, prijs in _K[slug]["extra"]:
        if label.startswith(begin):
            m = re.search(r"€([\d.]+)\s*–\s*€([\d.]+)", prijs)
            return (int(m.group(1).replace(".", "")), int(m.group(2).replace(".", "")))
    raise KeyError(f"{slug}: geen extra die begint met {begin!r}")


# ---------------------------------------------------------------------------
# Klussen: sleutel -> bandbreedte per eenheid. Elke band komt van een kostenpagina
# (pagina) of uit PRIJSBANDEN. Zo geeft dezelfde klus overal dezelfde richtprijs.
# kant: binnen of buiten. m2: rekent met lagen en hoogte.
# ---------------------------------------------------------------------------

KLUSSEN = {
    "muren_m2":         {"naam": "Muren en plafonds", "een": "m²", "band": _b("muren_plafonds_m2"), "pagina": "schilderen-per-m2", "kant": "binnen", "m2": True},
    "plafond_m2":       {"naam": "Plafond", "een": "m²", "band": _k("plafond-schilderen"), "pagina": "plafond-schilderen", "kant": "binnen", "m2": True},
    "latex_m2":         {"naam": "Latex spuiten", "een": "m²", "band": _k("latex-spuiten"), "pagina": "latex-spuiten", "kant": "binnen", "m2": True},
    "voorstrijk_m2":    {"naam": "Voorstrijken van kaal stucwerk", "een": "m²", "band": _extra("binnenschilderwerk", "Voorstrijken"), "pagina": "binnenschilderwerk", "kant": "binnen", "vast": True},
    "behang_m2":        {"naam": "Behangen", "een": "m²", "band": _b("behang_m2"), "pagina": None, "kant": "binnen"},
    "binnendeur":       {"naam": "Binnendeur, met de kwast", "een": "deur", "band": _extra("deuren-spuiten", "Deur met de kwast"), "pagina": "deuren-spuiten", "kant": "binnen"},
    "deur_spuiten":     {"naam": "Deur, gespoten", "een": "deur", "band": _k("deuren-spuiten"), "pagina": "deuren-spuiten", "kant": "binnen"},
    "binnenkozijn":     {"naam": "Binnenkozijn", "een": "kozijn", "band": _b("binnenkozijn"), "pagina": "kozijnen-schilderen", "kant": "binnen"},
    "trap":             {"naam": "Trap", "een": "trap", "band": _k("trap-schilderen"), "pagina": "trap-schilderen", "kant": "binnen"},
    "radiator":         {"naam": "Radiator", "een": "radiator", "band": _k("radiatoren-schilderen"), "pagina": "radiatoren-schilderen", "kant": "binnen"},
    "keukenfront":      {"naam": "Keukenfront", "een": "front", "band": _k("keuken-spuiten"), "pagina": "keuken-spuiten", "kant": "binnen"},
    "buitenkozijn":     {"naam": "Buitenkozijn (hout)", "een": "kozijn", "band": _k("kozijnen-schilderen"), "pagina": "kozijnen-schilderen", "kant": "buiten"},
    "kunststof_kozijn": {"naam": "Kunststof kozijn", "een": "kozijn", "band": _k("kunststof-kozijnen-schilderen"), "pagina": "kunststof-kozijnen-schilderen", "kant": "buiten"},
    "buitendeur":       {"naam": "Buitendeur", "een": "deur", "band": _b("buitendeur"), "pagina": None, "kant": "buiten"},
    "dakkapel":         {"naam": "Dakkapel", "een": "dakkapel", "band": _k("dakkapel-schilderen"), "pagina": "dakkapel-schilderen", "kant": "buiten"},
    "boeidelen_m":      {"naam": "Boeidelen en windveren", "een": "meter", "band": _k("boeidelen-schilderen"), "pagina": "boeidelen-schilderen", "kant": "buiten"},
    "houtwerk_m2":      {"naam": "Houtwerk buiten", "een": "m²", "band": _k("buitenschilderwerk"), "pagina": "buitenschilderwerk", "kant": "buiten"},
    "gevel_m2":         {"naam": "Gevel schilderen", "een": "m²", "band": _k("gevel-schilderen"), "pagina": "gevel-schilderen", "kant": "buiten"},
    "gevel_impregneren_m2": {"naam": "Gevel reinigen en impregneren", "een": "m²", "band": _k("gevel-reinigen-impregneren"), "pagina": "gevel-reinigen-impregneren", "kant": "buiten"},
    "schutting_m2":     {"naam": "Schutting beitsen", "een": "m²", "band": _k("schutting-beitsen"), "pagina": "schutting-beitsen", "kant": "buiten"},
    "houtrot":          {"naam": "Houtrot herstellen", "een": "plek", "band": _k("houtrot-herstellen"), "pagina": "houtrot-herstellen", "kant": "buiten", "vast": True},
    "glaslatten_m":     {"naam": "Glaslatten vervangen", "een": "meter", "band": _extra("buitenschilderwerk", "Glaslatten"), "pagina": "buitenschilderwerk", "kant": "buiten"},
    "kitwerk_m":        {"naam": "Kitvoegen vervangen", "een": "meter", "band": _extra("buitenschilderwerk", "Oude kitvoegen"), "pagina": "buitenschilderwerk", "kant": "buiten"},
    "steiger":          {"naam": "Steiger of hoogwerker", "een": "gevel", "band": _b("steiger"), "pagina": None, "kant": "buiten", "vast": True},
    "uurloon":          {"naam": "Uurloon", "een": "uur", "band": _k("schilder-uurtarief"), "pagina": "schilder-uurtarief", "kant": None, "excl_btw": True, "vast": True},
}

# Varianten met een eigen band op dezelfde kostenpagina (trap per soort).
def _trap_varianten():
    import re
    uit = {}
    for (label, _, tekst), key in zip(_K["trap-schilderen"]["voorbeelden"], ("dicht", "draai", "open")):
        m = re.search(r"€([\d.]+)\s*–\s*€([\d.]+)", tekst)
        uit[key] = (int(m.group(1).replace(".", "")), int(m.group(2).replace(".", "")))
    return uit


TRAP = _trap_varianten()


# ---------------------------------------------------------------------------
# Rekenregels
# ---------------------------------------------------------------------------

# Staat van het werk. De band van een kostenpagina loopt van 'goed onderhouden, makkelijk
# bereikbaar' (onderkant) tot 'veel voorwerk' (bovenkant). Kies je de staat, dan rekenen we
# met het deel van de band dat daarbij hoort. Kies je niets, dan zie je de hele band.
# Dat houdt elke uitkomst binnen de prijs van de kostenpagina: geen schijnprecisie.
STAAT = {
    "goed":    {"naam": "Goed", "uitleg": "De oude laag zit nog vast en is alleen dof of vuil.", "deel": (0.0, 0.5)},
    "normaal": {"naam": "Normaal", "uitleg": "Hier en daar bijwerken, zoals kleine scheurtjes, losse verf of open naden.", "deel": (0.25, 0.75)},
    "slecht":  {"naam": "Slecht", "uitleg": "Bladderende verf, kaal hout of veel gaten en scheuren.", "deel": (0.5, 1.0)},
}

# Aantal lagen, alleen voor muren en plafonds (m²-klussen binnen). De band rekent met twee
# lagen. Afplakken, afdekken en opruimen blijven bij één laag gewoon nodig, dus één laag is
# niet de helft. Een derde laag (kleurwissel, donker naar licht) kost minder dan de eerste.
LAGEN = {1: 0.8, 2: 1.0, 3: 1.2}

# Hoogte binnen: boven 3 meter werkt een schilder vanaf een rolsteiger of steiger.
HOOG_BINNEN_M = 3.0
HOOG_BINNEN_FACTOR = 1.2

# Minimumbedrag per opdracht: een kleine klus kost minstens een halve werkdag (4 uur) plus
# voorrijkosten, inclusief 9% btw. Uurloon en voorrijkosten komen van /kosten/schilder-uurtarief/.
MIN_UREN = 4


def _minimum():
    u = KLUSSEN["uurloon"]["band"]
    vr = _extra("schilder-uurtarief", "Voorrijkosten")
    van = (MIN_UREN * u[0] + vr[0]) * 1.09
    tot = (MIN_UREN * u[1] + vr[1]) * 1.09
    return (int(math.floor(van / 10) * 10), int(math.ceil(tot / 10) * 10)), vr


MINIMUM, VOORRIJ = _minimum()

# Btw. Alle banden zijn inclusief 9% btw (schilderwerk aan een woning ouder dan twee jaar).
# Jonger dan twee jaar: 21%. We rekenen dan het hele bedrag om, ook het materiaal.
BTW_LAAG, BTW_HOOG = 0.09, 0.21
BTW_NIEUWBOUW = round((1 + BTW_HOOG) / (1 + BTW_LAAG), 4)


# ---------------------------------------------------------------------------
# De rekenregel (Python). De JS-versie hieronder doet precies hetzelfde.
# ---------------------------------------------------------------------------

def _rond(x, op):
    """Zelfde afronding als Math.round in JS (half naar boven), op een veelvoud van op."""
    return int(math.floor(x / op + 0.5) * op)


def band(klus, staat=None, variant=None):
    """Bandbreedte per eenheid, eventueel versmald naar de staat van het werk."""
    v, t = TRAP[variant] if klus == "trap" and variant in TRAP else KLUSSEN[klus]["band"]
    if staat in STAAT and not KLUSSEN[klus].get("vast"):
        a, b = STAAT[staat]["deel"]
        v, t = v + (t - v) * a, v + (t - v) * b
    return v, t


def regel(klus, n, staat=None, variant=None, lagen=2, hoog=False, index=1.0, nieuwbouw=False):
    """Eén regel: (van, tot) voor n eenheden, afgerond op €5."""
    v, t = band(klus, staat, variant)
    f = index
    k = KLUSSEN[klus]
    if k.get("m2") and k["kant"] == "binnen":
        f *= LAGEN.get(lagen, 1.0)
        if hoog:
            f *= HOOG_BINNEN_FACTOR
    if nieuwbouw and not k.get("excl_btw"):
        f *= BTW_NIEUWBOUW
    return _rond(v * n * f, 5), _rond(t * n * f, 5)


def totaal(regels, index=1.0, nieuwbouw=False, minimum=True):
    """Som van regels, afgerond op €10, met het minimumbedrag per opdracht."""
    van = sum(r[0] for r in regels)
    tot = sum(r[1] for r in regels)
    klein = False
    if minimum and regels:
        f = index * (BTW_NIEUWBOUW if nieuwbouw else 1)
        mv, mt = _rond(MINIMUM[0] * f, 10), _rond(MINIMUM[1] * f, 10)
        if van < mv or tot < mt:
            klein = True
        van, tot = max(van, mv), max(tot, mt)
    return _rond(van, 10), _rond(tot, 10), klein


def offertecheck_banden():
    """Banden voor de offertecheck (window.TS_PRIJSBANDEN): PRIJSBANDEN plus de klussen die de
    offerteparser herkent en waar een kostenpagina een prijs voor noemt."""
    banden = {k: dict(v) for k, v in _B.items()}
    for sleutel, klus, naam, eenheid in (
            ("plafond", "plafond_m2", "Plafonds", "per m²"),
            ("dakkapel", "dakkapel", "Dakkapel", "per dakkapel"),
            ("boeidelen_m", "boeidelen_m", "Boeidelen en windveren", "per meter"),
            ("glaslatten_m", "glaslatten_m", "Glaslatten", "per meter"),
            ("kitwerk_m", "kitwerk_m", "Kitwerk", "per meter")):
        v, t = KLUSSEN[klus]["band"]
        banden[sleutel] = {"naam": naam, "van": v, "tot": t, "eenheid": eenheid}
    return banden


def data():
    """Wat de browser nodig heeft om precies zo te rekenen."""
    return {
        "klussen": {k: {"band": list(v["band"]), "m2": bool(v.get("m2")), "kant": v["kant"],
                        "vast": bool(v.get("vast")), "excl": bool(v.get("excl_btw"))} for k, v in KLUSSEN.items()},
        "trap": {k: list(v) for k, v in TRAP.items()},
        "staat": {k: list(v["deel"]) for k, v in STAAT.items()},
        "lagen": {str(k): v for k, v in LAGEN.items()},
        "hoog": HOOG_BINNEN_FACTOR,
        "minimum": list(MINIMUM),
        "btwNieuwbouw": BTW_NIEUWBOUW,
    }


def data_json():
    return json.dumps(data(), ensure_ascii=False, separators=(",", ":"))


# Klein JS-blok dat elke tool inline meekrijgt: window.TSPrijs.
JS = r"""(function (w) {
  var D = %s;
  function rond(x, op) { return Math.round(x / op) * op; }
  function band(klus, staat, variant) {
    var k = D.klussen[klus], b = klus === "trap" && D.trap[variant] ? D.trap[variant] : k.band;
    var v = b[0], t = b[1];
    if (staat && D.staat[staat] && !k.vast) { var d = D.staat[staat]; var bv = v; v = bv + (t - bv) * d[0]; t = bv + (t - bv) * d[1]; }
    return [v, t];
  }
  function regel(klus, n, o) {
    o = o || {};
    var k = D.klussen[klus], b = band(klus, o.staat, o.variant), f = o.index || 1;
    if (k.m2 && k.kant === "binnen") { f *= D.lagen[String(o.lagen || 2)] || 1; if (o.hoog) f *= D.hoog; }
    if (o.nieuwbouw && !k.excl) f *= D.btwNieuwbouw;
    return [rond(b[0] * n * f, 5), rond(b[1] * n * f, 5)];
  }
  function totaal(rs, o) {
    o = o || {};
    var v = 0, t = 0, klein = false;
    rs.forEach(function (r) { v += r[0]; t += r[1]; });
    if (o.minimum !== false && rs.length) {
      var f = (o.index || 1) * (o.nieuwbouw ? D.btwNieuwbouw : 1);
      var mv = rond(D.minimum[0] * f, 10), mt = rond(D.minimum[1] * f, 10);
      if (v < mv || t < mt) klein = true;
      v = Math.max(v, mv); t = Math.max(t, mt);
    }
    return [rond(v, 10), rond(t, 10), klein];
  }
  w.TSPrijs = { D: D, band: band, regel: regel, totaal: totaal };
})(typeof window !== "undefined" ? window : globalThis);"""


def js():
    return JS % data_json()


def script():
    return "<script>" + js() + "</script>"
