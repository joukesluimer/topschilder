# -*- coding: utf-8 -*-
"""Pagina's die tot de meting in januari 2027 gelijk moeten blijven (zie SEO-RONDE-DEC.md).

verify.py vergelijkt tekst en links van deze pagina's met meetproef.txt. Verandert er toch iets, dan
stopt de controle, en dus ook de publicatie. Is de wijziging bewust? Leg de nieuwe stand dan vast:

    python3 build.py && python3 meetproef.py

Na TOT is het alleen nog een melding. Dan kan deze module weg.
"""

import hashlib
import html as _html
import os
import re

TOT = "2027-01-20"
_HIER = os.path.dirname(os.path.abspath(__file__))
BESTAND = os.path.join(_HIER, "meetproef.txt")

# De proef met weggevallen pagina's.
PROEF = [f"/kleuradvies/{s}/" for s in ("grachtengroen", "lichtval", "woonkamer", "slaapkamer")] + [
    f"/kosten/{s}/" for s in ("houtrot-herstellen", "binnenschilderwerk")] + [
    f"/kennisbank/{s}/" for s in (
        "keukenkastjes-verven", "glaslatten-vervangen", "ral-9010-of-ral-9001", "gevel-impregneren", "beits-of-verf",
        "muur-plamuren", "trap-verven", "vochtige-muur", "radiator-verven", "kalkverf-of-krijtverf",
        "binnendeuren-verven", "buitenmuur-verven")]
# Op 14 december 2026 aangepaste kostenpagina's.
KOSTEN = [f"/kosten/{s}/" for s in (
    "dakkapel-schilderen", "deuren-spuiten", "gevel-schilderen", "huis-schilderen", "keuken-spuiten",
    "kozijnen-schilderen", "kunststof-kozijnen-schilderen", "latex-spuiten", "radiatoren-schilderen",
    "schilderen-per-m2", "trap-schilderen")]
PAGINAS = PROEF + KOSTEN


def afdruk(html):
    """Vingerafdruk van titel, description, zichtbare tekst en links. Menu, footer en datums tellen niet mee."""
    kop = re.search(r"<title>.*?</title>", html, re.S).group(0)
    kop += re.search(r'<meta name="description" content="(.*?)">', html, re.S).group(1)
    s = re.sub(r"(?s)<(script|style|header|footer)\b.*?</\1>", "", html[html.find("<body"):])
    links = " ".join(re.findall(r'<a [^>]*href="([^"]+)"', s))
    tekst = re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", kop + s)))
    tekst = re.sub(r"\b\d{2}-\d{2}-\d{4}\b|\b\d{4}-\d{2}-\d{2}\b", "", tekst)
    return hashlib.sha1((tekst + "|" + links).encode("utf-8")).hexdigest()[:12]


def controleer(pages):
    """Geeft de pagina's terug die niet meer gelijk zijn aan de vastgelegde stand."""
    with open(BESTAND, encoding="utf-8") as f:
        vast = dict(r.split() for r in f if r.startswith("/"))
    return [p for p in PAGINAS if p not in pages or vast.get(p) != afdruk(pages[p])]


if __name__ == "__main__":
    import sys
    site = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HIER, "site")
    with open(BESTAND, "w", encoding="utf-8") as f:
        f.write("# Vingerafdruk per pagina, zie meetproef.py\n")
        for p in PAGINAS:
            with open(os.path.join(site, p.strip("/"), "index.html"), encoding="utf-8") as h:
                f.write(f"{p} {afdruk(h.read())}\n")
    print(f"{len(PAGINAS)} pagina's vastgelegd in meetproef.txt")
