# -*- coding: utf-8 -*-
"""Kwaliteitsronde december 2026: sitebrede toegankelijkheid en mobiel (zie KWALITEIT-DEC.md).

Bewust een los bestand: zo blijven assets.py en stijl_v2.py ongemoeid en zijn samenvoegconflicten klein.
build.py plakt CSS achter style.css. De markup (skiplink, <main>) staat in components.py.
"""

CSS = (
    # Skiplink: onzichtbaar tot hij focus krijgt (WCAG 2.4.1).
    ".skiplink{position:absolute;left:12px;top:-60px;z-index:200;background:var(--navy);color:#fff;"
    "padding:10px 16px;border-radius:0 0 10px 10px;font-weight:700;text-decoration:none}"
    ".skiplink:focus{top:0;outline:3px solid #ffb15c;outline-offset:2px}"
    "main:focus{outline:none}"
    # Ankers en focus niet onder de vaste kop of de vaste knop onderaan (WCAG 2.4.11).
    "html{scroll-padding-top:84px}"
    "@media (max-width:760px){html{scroll-padding-bottom:96px}}"
    # Contrast: groen #0f8a5f haalde 4,36:1 op wit en 4,07:1 op de zachte achtergrond. Nu 5,35 en 5,0.
    ":root{--green:#0c7a54}"
    # Oranje #d96f00 als kleine tekst op wit haalt 3,37:1. #a35200 (al in gebruik bij visie) haalt 5,6:1.
    # body ervoor: inspiratie.css en schilderweer.css laden na style.css.
    "body .gl-tag,body .ip-label,body .sw-regel .sw-regel-kort{color:#a35200}"
    # 'wijzigen' bij de gekozen klus in elk formulier: 3,11:1 op lichtoranje en maar 19 px hoog.
    ".cv-klus button{color:#a35200;padding:3px 0}"
    # 'Lees meer' onder kaarten (o.a. /kennisbank/): ook #d96f00 op wit.
    ".card .go{color:#a35200}"
    # Schuifregelaar op /prijzen/ was 6 px hoog: lastig te pakken met een duim. Het spoor blijft even dun.
    ".calc input[type=range]{height:28px}"
    # Tikdoelen van minstens 24 px hoog (WCAG 2.5.8): kruimelpad en de regel onder in de footer.
    ".crumbs a{display:inline-block;padding:3px 0}"
    ".footer-bot a,.footer-bot .cookie-instellingen{display:inline-block;padding:6px 0}"
    # Koppenstructuur zonder sprong van h1 naar h3: een h2 die eruitziet als h3, of een kop alleen voor schermlezers.
    "h2.kop-klein{font-size:1.17rem;font-weight:700}"
    ".sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);"
    "white-space:nowrap;border:0}"
)

SKIPLINK = '<a class="skiplink" href="#inhoud">Naar de inhoud</a>'
