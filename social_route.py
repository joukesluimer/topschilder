# -*- coding: utf-8 -*-
"""Social-route (december 2026): landingspagina's die passen bij de advertenties op Facebook, Instagram en TikTok.

Twee routes:
- huiseigenaren die een schilder zoeken  -> aanvraag in de tabel 'leads';
- schilders die aanvragen willen          -> aanmelding in de tabel 'schilders'.

Elke advertentie heeft een vaste landingspagina (ROUTE). Waar een bestaande /actie/-pagina al past, gebruiken
we die. Waar de kop van de advertentie anders is, maken we hier een variant onder /actie/social/<naam>/, met
dezelfde kop en hetzelfde beeld als de advertentie. Alles noindex en niet in de sitemap.

Meten: utm_campaign is de campagnecode uit TopCRM (bijvoorbeeld k12-keuken-almere). app.js bewaart de UTM's
bij de eerste klik en stuurt utm_source, utm_medium en utm_campaign mee met de aanvraag of aanmelding;
bron_url is het pad van de landingspagina, dus daaraan zie je welke advertentie het was. Uitleg: SOCIAL-ROUTE.md.

De beelden in deze module (svg_*) zijn eigen tekeningen. De advertenties (ads/social-route/) gebruiken dezelfde
tekeningen, zodat advertentie en pagina er hetzelfde uitzien. Geen stockfoto's.
"""

import re

from actie_paginas import ACTIES, _body as actie_body, CSS as ACTIE_CSS  # noqa: F401
from actie_interactief import BUITEN_SVG, BINNEN_SVG, DELEN
from components import page, icon
from kaart_data import PADEN
from plaatsen_geo import PLAATSEN_GEO

_ACTIE = {a["slug"]: a for a in ACTIES}

# ---------------------------------------------------------------------------
# De route: welke advertentie naar welke pagina, en welk onderwerp (hoek) in TopCRM.
# crm_hoek is het onderwerp in campagne.py van TopCRM. De campagnecode die het CRM maakt
# (k<nummer>-<hoek>-<plaats>, s<nummer>-... voor schilders) gaat in utm_campaign.
# ---------------------------------------------------------------------------

ROUTE = [
    # huiseigenaren
    dict(id="tik", route="huis", crm_hoek="klikhuis", pad="/actie/klik-je-huis/", h1="Tik aan wat er geschilderd moet worden"),
    dict(id="keuken", route="huis", crm_hoek="keuken", pad="/actie/social/keuken/", h1="Andere keuken, zonder nieuwe keuken"),
    dict(id="binnen", route="huis", crm_hoek="winter", pad="/actie/social/binnen-in-de-winter/", h1="Binnen laten schilderen? Doe het deze winter"),
    dict(id="kozijnen", route="huis", crm_hoek="kozijnen", pad="/actie/social/kozijnen-voor-de-zomer/", h1="Kozijnen geschilderd vóór de zomer?"),
    dict(id="buren", route="huis", crm_hoek="buren", pad="/actie/met-de-buren/", h1="Samen met de buren laten schilderen?"),
    # schilders
    dict(id="gratis", route="schilder", crm_hoek="eerste3", pad="/actie/schilder-worden/", h1="Schilder? Je eerste 3 aanvragen zijn gratis"),
    dict(id="winteragenda", route="schilder", crm_hoek="winteragenda", pad="/actie/social/schilder-winteragenda/", h1="Gat in je winteragenda?"),
    dict(id="plaatsen", route="schilder", crm_hoek="zelfkiezen", pad="/actie/social/schilder-eigen-plaatsen/", h1="Alleen aanvragen uit je eigen buurt"),
    dict(id="eerlijk", route="schilder", crm_hoek="eerlijk", pad="/actie/social/schilder-nieuw/", h1="We zijn nieuw. Dat zeggen we er eerlijk bij"),
]
ROUTE_BY = {r["id"]: r for r in ROUTE}

# UTM per kanaal. utm_source en utm_medium voor Meta zijn dezelfde als in TopCRM (campagne.KANALEN["meta"]).
# TopCRM telt alleen op utm_campaign, dus bron en medium mogen per kanaal verschillen.
UTM = {
    "meta": {"utm_source": "facebook", "utm_medium": "paid"},
    "tiktok": {"utm_source": "tiktok", "utm_medium": "paid"},
}


def link(rid, kanaal, code, regio=None, content=None):
    """Volledige doel-URL voor een advertentie. code = campagnecode uit TopCRM."""
    import urllib.parse
    r = ROUTE_BY[rid]
    q = [("regio", regio)] if regio else []
    q += list(UTM[kanaal].items()) + [("utm_campaign", code)]
    if content:
        q.append(("utm_content", content))
    return "https://topschilder.nl" + r["pad"] + "?" + urllib.parse.urlencode(q, safe="{}.")


# ---------------------------------------------------------------------------
# Beelden (eigen tekeningen). Zelfde bron voor advertentie en landingspagina.
# ---------------------------------------------------------------------------

def _kleur_in(svg, aan, *, alles_nieuw=False):
    """Zet de kleuren uit data-o/data-n vast in de tekening (zonder JavaScript) en markeer de delen in 'aan'."""
    def vervang(m):
        return f'class="v" fill="{m.group(2) if alles_nieuw else m.group(1)}" data-o="{m.group(1)}" data-n="{m.group(2)}"'
    svg = re.sub(r'class="v" data-o="(#[0-9a-f]{6})" data-n="(#[0-9a-f]{6})"', vervang, svg)
    for d in aan:
        blok = re.search(rf'<g class="kj-d" data-d="{d}">.*?</g>', svg, re.S)
        assert blok, d
        nieuw = re.sub(r'fill="(#[0-9a-f]{6})" data-o="(#[0-9a-f]{6})" data-n="(#[0-9a-f]{6})"',
                       lambda m: f'fill="{m.group(3)}"', blok.group(0))
        nieuw = nieuw.replace('class="kj-d"', 'class="kj-d aan"').replace('>+</text>', '>✓</text>')
        svg = svg.replace(blok.group(0), nieuw)
    stijl = ("<style>.kj-d .b{fill:#fff;stroke:#3c290f;stroke-width:2.5}.kj-d .t{fill:#3c290f;font:800 24px sans-serif;text-anchor:middle}"
             ".kj-d.aan .b{fill:#f4820b;stroke:#fff}.kj-d.aan .t{fill:#fff}</style>")
    return svg.replace(' hidden>', '>', 1).replace('aria-hidden="true">', 'aria-hidden="true">' + stijl, 1)


def svg_huis_aangetikt():
    """Het huis van /actie/klik-je-huis/ met kozijnen en voordeur aangetikt."""
    return _kleur_in(BUITEN_SVG, ["kozijnen", "voordeur"])


def huis_richtprijs():
    """Richtprijs voor wat in svg_huis_aangetikt aan staat, met dezelfde getallen als de pagina (kosten_data)."""
    k, d = DELEN["kozijnen"], DELEN["voordeur"]
    van = k[3][0] * k[6] + d[3][0] * d[6]
    tot = k[3][1] * k[6] + d[3][1] * d[6]
    return van, tot, f"{k[6]} {k[5]} en de voordeur"


def svg_kamer():
    """De kamer van /actie/klik-je-huis/ (binnen), muren en deur fris geschilderd."""
    return _kleur_in(BINNEN_SVG, ["muren", "binnendeuren"])


def svg_keuken(front, greep="#e9e2d4", id_="k"):
    """Eenvoudige keuken: bovenkastjes, onderkastjes, werkblad. Alleen de fronten krijgen de kleur."""
    onder = "".join(f'<rect x="{60 + i * 115}" y="330" width="107" height="150" rx="4" fill="{front}"/>'
                    f'<rect x="{60 + i * 115 + 42}" y="342" width="24" height="5" rx="2.5" fill="{greep}"/>' for i in range(6))
    boven = "".join(f'<rect x="{60 + i * 115}" y="60" width="107" height="140" rx="4" fill="{front}"/>'
                    f'<rect x="{60 + i * 115 + 42}" y="186" width="24" height="5" rx="2.5" fill="{greep}"/>' for i in (0, 1, 4, 5))
    return f"""<svg viewBox="0 0 800 520" aria-hidden="true" id="{id_}">
<rect width="800" height="520" fill="#efe6d6"/><rect y="480" width="800" height="40" fill="#b48a62"/>
<rect x="290" y="60" width="220" height="200" fill="#f8f3ea"/><rect x="300" y="70" width="200" height="140" fill="#cfe3ea"/>
<path d="M300 140h200M400 70v140" stroke="#f8f3ea" stroke-width="6"/>
<rect x="50" y="300" width="700" height="24" rx="3" fill="#d9d2c4"/><rect x="50" y="296" width="700" height="8" fill="#c7bfaf"/>
<rect x="330" y="268" width="120" height="30" rx="4" fill="#bfc4c6"/><path d="M372 268v-26h40" stroke="#9aa0a3" stroke-width="6" fill="none"/>
{boven}{onder}
<rect x="610" y="250" width="44" height="48" rx="6" fill="#e9c46a"/><path d="M618 250c4-14 24-14 28 0" fill="#7a9a5a"/>
</svg>"""


def keuken_voor_na():
    """Voor en na naast elkaar, zelfde opbouw als de gevel in de bestaande advertentie 'gevelkleur'."""
    return ('<div class="gevel"><div class="kant voor">' + svg_keuken("#c9ab7c", "#8a7450", "kv") + '</div>'
            '<div class="kant na">' + svg_keuken("#5f7d6e", "#e9e2d4", "kn") + '</div>'
            '<div class="lijn"></div><div class="greep">‹›</div><span class="tag l">Nu</span><span class="tag r">Gespoten</span></div>')


def svg_kaart(midden="zeewolde", km=25, breed=None, namen_tonen=True):
    """Werkgebiedkaart met een straal rond één plaats: de plaatsen binnen de straal zijn oranje."""
    import math
    m = PLAATSEN_GEO[midden]
    r = km * 11.63  # zelfde schaal als de kaart op /voor-schilders/plaatsen/
    h = r * 1.55
    b = breed or h * 2
    vb = f"{m[3] - b / 2:.0f} {m[4] - h:.0f} {b:.0f} {2 * h:.0f}"

    def afstand(p):
        la, lo = math.radians, math.radians
        x = (lo(p[2]) - lo(m[2])) * math.cos((la(p[1]) + la(m[1])) / 2)
        return 6371 * math.hypot(x, la(p[1]) - la(m[1]))
    land = "".join(f'<path d="{d}" fill="#3a2a14" stroke="#6b5530" stroke-width="2"/>' for d in PADEN.values())
    punten, namen = [], []
    for s, p in PLAATSEN_GEO.items():
        binnen = afstand(p) <= km
        punten.append(f'<circle cx="{p[3]}" cy="{p[4]}" r="{9 if binnen else 5}" fill="{"#f4820b" if binnen else "#8d7443"}"/>')
        if namen_tonen and binnen and p[0] in ("Zeewolde", "Harderwijk", "Almere", "Nijkerk", "Ermelo", "Lelystad", "Putten", "Bunschoten"):
            namen.append(f'<text x="{p[3] + 14}" y="{p[4] + 7}" font-size="22" font-weight="700" fill="#fbf2e4" '
                         f'stroke="#21170a" stroke-width="5" paint-order="stroke">{p[0]}</text>')
    straal = f'<circle cx="{m[3]}" cy="{m[4]}" r="{r:.0f}" fill="rgba(244,130,11,.13)" stroke="#f4820b" stroke-width="3" stroke-dasharray="10 8"/>'
    return (f'<svg viewBox="{vb}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<rect x="-2000" y="-2000" width="6000" height="6000" fill="#2a6f8f"/>{land}{straal}{"".join(punten)}{"".join(namen)}</svg>')


# ---------------------------------------------------------------------------
# Landingspagina's: huiseigenaren (varianten van actie_paginas.ACTIES)
# ---------------------------------------------------------------------------

CSS = """<style>
.sr-beeld{margin:22px 0 0;max-width:520px;border-radius:16px;overflow:hidden;position:relative;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.sr-beeld svg{display:block;width:100%;height:auto}
.sr-beeld .gevel{position:relative;aspect-ratio:800/520}
.gevel .kant{position:absolute;inset:0}.gevel .kant svg{width:100%;height:100%;display:block}
.gevel .na{clip-path:polygon(50% 0,100% 0,100% 100%,50% 100%)}
.gevel .lijn{position:absolute;top:0;bottom:0;left:50%;width:4px;margin-left:-2px;background:#fff}
.gevel .greep{position:absolute;left:50%;top:46%;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;background:#fff;display:grid;place-items:center;font-weight:800;color:#3c290f}
.gevel .tag{position:absolute;top:10px;font-size:.8rem;font-weight:700;color:#3c290f;background:rgba(255,255,255,.9);padding:3px 10px;border-radius:99px}
.gevel .tag.l{left:10px}.gevel .tag.r{left:calc(50% + 10px)}
.sr-label{position:absolute;right:10px;bottom:10px;z-index:1;font-size:.75rem;font-weight:600;color:#fff;background:rgba(20,14,6,.6);padding:3px 9px;border-radius:6px}
.hero .sr-label{bottom:12px;right:12px}
@media(max-width:760px){.sr-beeld{display:none}}
</style>"""

# Varianten: basis-pagina uit actie_paginas + wat anders is. beeld: "svg:<functie>" of "render:<naam>".
HUIS_VARIANTEN = {
    "keuken": dict(basis="keuken-spuiten", badge="Keuken spuiten",
                   h1="Andere keuken, zonder nieuwe keuken",
                   lead="Zijn je kastjes nog goed, maar is de kleur op? Laat alleen de fronten spuiten. Vraag in een minuut tot 3 offertes aan bij schilders<span data-regio></span>.",
                   title="Andere keuken, zonder nieuwe keuken | Topschilder",
                   description="Laat je keukenfronten spuiten in een nieuwe kleur. Vraag gratis en vrijblijvend tot 3 offertes aan.",
                   beeld="svg:keuken"),
    "binnen-in-de-winter": dict(basis="binnenschilderwerk", badge="Binnenklus voor de winter",
                                h1="Binnen laten schilderen? Doe het deze winter",
                                lead="Muren, plafonds, deuren of de trap. Binnen maakt het weer niet uit. Vraag in een minuut tot 3 offertes aan bij schilders<span data-regio></span>.",
                                title="Binnen laten schilderen deze winter | Topschilder",
                                description="Muren, plafonds of deuren laten schilderen in de winter? Vraag gratis en vrijblijvend tot 3 offertes aan.",
                                beeld="svg:kamer"),
    "kozijnen-voor-de-zomer": dict(basis="buitenschilderwerk", badge="Plan nu voor het voorjaar",
                                   h1="Kozijnen geschilderd vóór de zomer?",
                                   lead="Vraag nu offertes aan voor het voorjaar. Schilders plannen het buitenwerk vaak al in de winter in. Tot 3 offertes van schilders<span data-regio></span>.",
                                   title="Kozijnen schilderen vóór de zomer | Topschilder",
                                   description="Laat je kozijnen in het voorjaar schilderen. Vraag nu gratis en vrijblijvend tot 3 offertes aan.",
                                   beeld="render:tool-onderhoud"),
}

_HERO_FOTO = re.compile(r'<section class="hero hero-foto actie">\n<img class="hero-bg"[^>]*>')
_USPS_EIND = '</ul>\n    <ul class="hero-tags">'


def _render_bg(naam):
    return (f'<img class="hero-bg" src="/assets/fotos/renders/{naam}-800.webp" srcset="/assets/fotos/renders/{naam}-800.webp 800w, '
            f'/assets/fotos/renders/{naam}-1600.webp 1600w" sizes="100vw" width="1600" height="900" alt="" loading="eager" '
            f'fetchpriority="high" decoding="async"><span class="sr-label">Illustratie (3D-render)</span>')


def _beeld_svg(naam):
    if naam == "keuken":
        return f'<div class="sr-beeld">{keuken_voor_na()}<span class="sr-label">Illustratie</span></div>'
    if naam == "kamer":
        return f'<div class="sr-beeld">{svg_kamer()}<span class="sr-label">Illustratie</span></div>'
    raise KeyError(naam)


def huis_variant(slug):
    v = HUIS_VARIANTEN[slug]
    a = dict(_ACTIE[v["basis"]], badge=v["badge"], h1=v["h1"], lead=v["lead"])
    body = actie_body(a)
    soort, naam = v["beeld"].split(":")
    assert len(_HERO_FOTO.findall(body)) == 1, slug
    if soort == "render":
        body = _HERO_FOTO.sub(lambda m: '<section class="hero hero-foto actie">\n' + _render_bg(naam), body)
    else:
        body = _HERO_FOTO.sub('<section class="hero actie">', body)
        assert body.count(_USPS_EIND) == 1, slug
        body = body.replace(_USPS_EIND, '</ul>\n    ' + _beeld_svg(naam) + '\n    <ul class="hero-tags">')
    pad = f"/actie/social/{slug}/"
    html = page(v["title"], v["description"], pad, CSS + body, noindex=True)
    oud = '<div class="sticky-cta"><a class="btn btn-primary btn-block" href="/offerte-aanvragen/">'
    assert html.count(oud) == 1
    return pad, html.replace(oud, '<div class="sticky-cta"><a class="btn btn-primary btn-block" href="#offerte">')


# ---------------------------------------------------------------------------
# Landingspagina's: schilders (varianten van /actie/schilder-worden/)
# ---------------------------------------------------------------------------

_SNIEUW = "We zijn net begonnen, dus het aantal aanvragen is nog klein."
SCHILDER_VARIANTEN = {
    "schilder-winteragenda": dict(
        badge="Voor schildersbedrijven", h1="Gat in je winteragenda?",
        lead="Krijg aanvragen voor binnenwerk uit plaatsen die jij kiest. Je eerste 3 aanvragen zijn gratis. " + _SNIEUW,
        title="Gat in je winteragenda? Aanvragen voor schilders | Topschilder",
        description="Schilder met ruimte deze winter? Krijg aanvragen uit je eigen plaatsen. De eerste 3 zijn gratis, geen abonnement.",
        usps=["Binnenwerk, buitenwerk of allebei: jij kiest het soort werk",
              "Je eerste 3 aanvragen zijn gratis, daarna € 22 tot € 55 excl. btw per aanvraag",
              "Geen abonnement. Komt er niets binnen, dan betaal je niets"],
        beeld=None),
    "schilder-eigen-plaatsen": dict(
        badge="Voor schildersbedrijven", h1="Alleen aanvragen uit je eigen buurt",
        lead="Jij kiest op de kaart in welke plaatsen je wilt werken. Verder rijden hoeft niet. " + _SNIEUW,
        title="Alleen aanvragen uit je eigen buurt | Topschilder",
        description="Kies zelf de plaatsen waar je aanvragen wilt krijgen. De eerste 3 zijn gratis, geen abonnement.",
        usps=["Jij kiest de plaatsen, het soort werk en je maximum per maand",
              "Je eerste 3 aanvragen zijn gratis, daarna € 22 tot € 55 excl. btw per aanvraag",
              "Geen abonnement. Komt er niets binnen, dan betaal je niets"],
        beeld="kaart"),
    "schilder-nieuw": dict(
        badge="Eerlijk vooraf", h1="We zijn nieuw. Dat zeggen we er eerlijk bij",
        lead="Het aantal aanvragen is nog klein. Daarom betaal je niets vooraf: geen abonnement, je eerste 3 aanvragen zijn gratis en daarna betaal je alleen als je zelf ja zegt.",
        title="Nieuw, en eerlijk over aanvragen voor schilders | Topschilder",
        description="Topschilder is nieuw. Geen abonnement, de eerste 3 aanvragen gratis, daarna betaal je alleen als je ja zegt.",
        usps=["Geen abonnement en geen inschrijfkosten",
              "Je eerste 3 aanvragen zijn gratis, daarna € 22 tot € 55 excl. btw per aanvraag",
              "Maximaal 3 schilders per aanvraag"],
        beeld="render:tool-weer"),
}


def schilder_variant(slug, formulier):
    from schilder_kaart import actie_schilder
    v = dict(SCHILDER_VARIANTEN[slug])
    beeld = v.pop("beeld")
    pad = f"/actie/social/{slug}/"
    if beeld and beeld.startswith("render:"):
        v["hero_bg"] = _render_bg(beeld.split(":")[1])
    elif beeld == "kaart":
        v["hero_bg"] = ('<div class="hero-bg" style="opacity:.4">' + svg_kaart(breed=2600, namen_tonen=False) + '</div>')
    html = actie_schilder(formulier, pad=pad, **v)
    return pad, html.replace("</head>", CSS.replace("<style>", "<style>.hero-bg svg{width:100%;height:100%;display:block}") + "</head>", 1)


def build_social_route(write, aanmeld_formulier):
    for slug in HUIS_VARIANTEN:
        pad, html = huis_variant(slug)
        write(pad, html, index=False)
    for slug in SCHILDER_VARIANTEN:
        pad, html = schilder_variant(slug, aanmeld_formulier)
        write(pad, html, index=False)
    # Elke route moet naar een pagina wijzen die de build ook echt maakt.
    eigen = {f"/actie/social/{s}/" for s in list(HUIS_VARIANTEN) + list(SCHILDER_VARIANTEN)}
    bestaand = {f"/actie/{a['slug']}/" for a in ACTIES} | {"/actie/klik-je-huis/", "/actie/met-de-buren/", "/actie/schilder-worden/"}
    for r in ROUTE:
        assert r["pad"] in eigen | bestaand, r["pad"]
