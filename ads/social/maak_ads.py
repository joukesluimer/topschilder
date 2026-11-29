# -*- coding: utf-8 -*-
"""
Social ads voor Topschilder.nl (Meta: Facebook en Instagram), ronde 6.

    python3 ads/social/maak_ads.py            # alles opnieuw renderen
    python3 ads/social/maak_ads.py prijs      # alleen één concept

Per concept drie formaten: 1080×1080 (feed), 1080×1350 (4:5) en 1080×1920 (stories/reels).
Elke advertentie is een los HTML-bestand in ads/social/<concept>/html/, dat headless Chrome
naar PNG rendert in ads/social/<concept>/. Daarna wordt ads/social/index.html opnieuw gemaakt.

Beeld:
- Alleen eigen materiaal: de 3D-renders van de tools (fotos/renders/tool-*.webp) en de getekende
  gevel van de gevelkleur-tool (gevelkleur.py). Renders staan klein gemarkeerd als
  "Illustratie (3D-render)", de tekening als "Illustratie".
- Geen stockfoto's uit fotos/: die zijn CC BY / CC BY-SA. Naamsvermelding in een advertentie is
  onhandig en bij BY-SA is onduidelijk of een advertentie een bewerking is. Bij twijfel: niet doen.

ads/ staat buiten de build: build.py kopieert alleen fotos/, vendor/ en merk/ naar site/.
Er wordt niets geüpload en niets live gezet.
"""
import html
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HIER))
sys.path.insert(0, ROOT)

from merk_data import LOGO_SVG, LOGO_WIT_SVG, BRUIN, ORANJE  # noqa: E402
from gevelkleur import svg_gevel  # noqa: E402
from kleuren_kiezer import KLEUREN, STENEN  # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
RENDERS = os.path.join(ROOT, "fotos", "renders")

FORMATEN = [
    # sleutel, breedte, hoogte, label
    ("feed", 1080, 1080, "Feed 1:1"),
    ("portret", 1080, 1350, "Feed 4:5"),
    ("story", 1080, 1920, "Stories/Reels 9:16"),
]

# Veilige zones voor stories/reels (Meta): boven ±14% en onder ±20-35% vrij van tekst en logo.
STORY_BOVEN = 270
STORY_ONDER = 480

HEX = {k["id"]: k["hex"] for k in KLEUREN}
STEEN = {s[0]: s for s in STENEN}

# ---------------------------------------------------------------------------
# Concepten. Tekst in beeld bewust kort: kop, één regel, knop. De rest staat in teksten.md.
# ---------------------------------------------------------------------------

CONCEPTEN = [
    {
        "id": "vergelijken",
        "naam": "1. Offertes vergelijken",
        "thema": "licht",
        "beeld": "tool-offerte",
        "focus": "50% 55%",
        "kop": "Tot 3 offertes van schilders <em>uit je regio</em>",
        "sub": "Gratis en vrijblijvend. Jij vergelijkt en kiest.",
        "knop": "Offertes aanvragen",
    },
    {
        "id": "prijs",
        "naam": "2. Prijsinzicht",
        "thema": "licht",
        "beeld": "tool-calculator",
        "focus": "50% 45%",
        "kop": "Wat kost buiten&shy;schilderwerk <em>echt?</em>",
        "sub": None,
        "prijzen": [
            ("Buitenkozijn", "€90 – €190", "per kozijn"),
            ("Tussenwoning, buitenkant", "€1.500 – €3.500", "hele woning"),
        ],
        "voetnoot": "Richtprijzen incl. materiaal en btw, zie topschilder.nl/kosten",
        "knop": "Bekijk de prijzen",
    },
    {
        "id": "onderhoud",
        "naam": "3. Onderhoudsmoment",
        "thema": "donker",
        "beeld": "tool-onderhoud",
        "focus": "45% 50%",
        "kop": "Is jouw kozijn <em>aan&nbsp;de&nbsp;beurt?</em>",
        "sub": "Doe de gratis onderhoudscheck en plan op tijd voor het buitenseizoen.",
        "knop": "Doe de check",
    },
    {
        "id": "visie",
        "naam": "4. De juiste schilder",
        "thema": "donker",
        "beeld": "tool-weer",
        "focus": "60% 50%",
        "kop": "De juiste schilder.<br><em>Een eerlijke prijs.</em>",
        "sub": "Schilders doen hun vak, wij zorgen voor het contact. Jij vergelijkt.",
        "knop": "Offertes vergelijken",
    },
    {
        "id": "gevelkleur",
        "naam": "5. Gevelkleur-tool",
        "thema": "licht",
        "beeld": "gevel-svg",
        "kop": "Zie je huis in <em>een nieuwe kleur</em>",
        "sub": "Probeer kleuren op je gevel, gratis en online.",
        "knop": "Probeer de tool",
    },
]

# ---------------------------------------------------------------------------
# Stijl
# ---------------------------------------------------------------------------

CSS = """
*{box-sizing:border-box}
html,body{margin:0;width:__W__px;height:__H__px;overflow:hidden}
body{font-family:ui-rounded,"SF Pro Rounded",-apple-system,"Segoe UI",sans-serif;
  -webkit-font-smoothing:antialiased;position:relative}
.licht{background:#fbf6ee;color:#241906}
.donker{background:#21170a;color:#fbf2e4}
.beeld{position:absolute;left:0;top:0;width:100%;height:__BH__px;overflow:hidden;background:#d9cdb9}
.beeld img{width:100%;height:100%;object-fit:cover;object-position:__FOCUS__;display:block}
.beeld::after{content:"";position:absolute;left:0;right:0;bottom:0;height:120px;
  background:linear-gradient(transparent,__BG_FADE__)}
.label{position:absolute;right:22px;bottom:34px;z-index:2;font-size:21px;font-weight:600;letter-spacing:.01em;
  color:#fff;background:rgba(20,14,6,.55);padding:6px 13px;border-radius:8px}
.inhoud{position:absolute;left:0;right:0;top:__BH__px;bottom:__ONDER__px;padding:__PADT__px 72px __PADB__px;
  display:flex;flex-direction:column;justify-content:space-between;gap:24px}
.raster{position:absolute;left:0;right:0;top:__BH__px;bottom:0;
  background-image:linear-gradient(__RASTER__ 1px,transparent 1px),linear-gradient(90deg,__RASTER__ 1px,transparent 1px);
  background-size:40px 40px}
h1{margin:0;font-size:__KOP__px;line-height:1.05;letter-spacing:-.025em;font-weight:800;max-width:19ch}
h1 em{font-style:normal;color:__ACCENT__}
.licht h1 em{background:linear-gradient(transparent 64%,rgba(244,130,11,.30) 64%);color:inherit}
.sub{margin:22px 0 0;font-size:__SUB__px;line-height:1.3;font-weight:600;color:__SUBKLEUR__;max-width:28ch}
.chips{display:flex;gap:12px;margin-top:24px}
.chip{font-size:28px;font-weight:700;padding:9px 20px 9px 16px;border-radius:99px;
  background:#fff;border:2px solid #eadfcd;color:#3c290f}
.chip b{color:#c25e00;margin-right:6px}
.voet{display:flex;align-items:center;justify-content:space-between}
.logo{height:46px;display:block}
.knop{font-size:32px;font-weight:750;color:#fff;padding:20px 34px;border-radius:16px;
  background:linear-gradient(180deg,#f78d1f 0%,#f4820b 55%,#ea7806 100%);box-shadow:0 3px 0 #c96600}
.knop::after{content:" →"}
.prijzen{display:flex;gap:18px;margin-top:26px}
.prijs{flex:1;background:#fff;border:2px solid #eadfcd;border-radius:18px;padding:18px 22px}
.prijs span{display:block;font-size:24px;font-weight:650;color:#6b5a3d}
.prijs strong{display:block;font-size:44px;line-height:1.1;letter-spacing:-.02em;color:#241906;margin:4px 0 2px}
.prijs small{font-size:22px;color:#8a7a5c;font-weight:600}
.voetnoot{margin-top:14px;font-size:21px;color:#8a7a5c;font-weight:600}
.deco{position:absolute;left:-80px;right:-80px;bottom:150px;height:120px;border-radius:60px;
  background:#f4820b;opacity:__DECO__;transform:rotate(-8deg)}
.gevel{position:absolute;inset:0}
.gevel .kant{position:absolute;inset:0}
.gevel .kant svg{width:100%;height:100%;display:block}
.gevel .na{clip-path:polygon(50% 0,100% 0,100% 100%,50% 100%)}
.gevel .lijn{position:absolute;top:0;bottom:0;left:50%;width:6px;margin-left:-3px;background:#fff;
  box-shadow:0 0 0 1px rgba(0,0,0,.12)}
.gevel .greep{position:absolute;left:50%;top:46%;width:74px;height:74px;margin:-37px 0 0 -37px;border-radius:50%;
  background:#fff;box-shadow:0 6px 18px rgba(0,0,0,.25);display:grid;place-items:center;font-size:30px;color:#3c290f;font-weight:800}
.gevel .tag{position:absolute;top:22px;font-size:24px;font-weight:700;color:#3c290f;background:rgba(255,255,255,.88);
  padding:7px 15px;border-radius:99px}
.gevel .tag.l{left:22px}.gevel .tag.r{left:calc(50% + 22px)}
"""


def _gevel_html():
    """Twee keer de jaren-30-gevel uit de gevelkleur-tool: links huidig, rechts een nieuwe kleur."""
    def kant(prefix, steen, kozijn, raam, deur, boei, goot):
        s = STEEN[steen]
        stijl = (f"--c-steen:{s[2]};--c-steen2:{s[3]};--c-voeg:{s[4]};--c-kozijn:{HEX[kozijn]};"
                 f"--c-raam:{HEX[raam]};--c-deur:{HEX[deur]};--c-boei:{HEX[boei]};--c-goot:{HEX[goot]}")
        svg = svg_gevel(prefix).replace('viewBox="0 0 640 440"',
                                        'viewBox="40 30 560 410" preserveAspectRatio="xMidYMax slice"')
        return f'<div class="kant {"voor" if prefix == "ga" else "na"}" style="{stijl}">{svg}</div>'
    return ('<div class="gevel">'
            + kant("ga", "rood", "cremewit", "bruinrood", "grachtengroen", "cremewit", "cremewit")
            + kant("gb", "rood", "antraciet", "antraciet", "antraciet", "antraciet", "antraciet")
            + '<div class="lijn"></div><div class="greep">‹›</div>'
            + '<span class="tag l">Nu</span><span class="tag r">Nieuw</span></div>')


def maat(fmt, c):
    """Afmetingen per formaat: beeldhoogte, vrije rand onder (veilige zone), opvulling en lettergroottes."""
    sleutel, w, h, _ = fmt
    prijs = "prijzen" in c
    if sleutel == "feed":
        return dict(bh=500 if prijs else 560, onder=0, padt=26, padb=48, kop=64 if prijs else 70, sub=34)
    if sleutel == "portret":
        return dict(bh=660 if prijs else 760, onder=0, padt=34, padb=56, kop=76, sub=38)
    # story: tekst, logo en knop blijven tussen STORY_BOVEN en h - STORY_ONDER
    return dict(bh=900 if prijs else 960, onder=STORY_ONDER, padt=40, padb=10, kop=86, sub=40)


def ad_html(c, fmt):
    sleutel, w, h, _ = fmt
    m = maat(fmt, c)
    donker = c["thema"] == "donker"
    vervang = {
        "__W__": w, "__H__": h, "__BH__": m["bh"], "__ONDER__": m["onder"], "__PADT__": m["padt"], "__PADB__": m["padb"],
        "__KOP__": m["kop"], "__SUB__": m["sub"], "__FOCUS__": c.get("focus", "50% 50%"),
        "__BG_FADE__": "#21170a" if donker else "#fbf6ee",
        "__ACCENT__": "#ffb766" if donker else ORANJE,
        "__SUBKLEUR__": "#e7dac4" if donker else "#57492f",
        "__DECO__": ".9" if sleutel == "story" else "0",
        "__RASTER__": "rgba(255,255,255,.035)" if donker else "rgba(60,41,15,.045)",
    }
    css = CSS
    for k, v in vervang.items():
        css = css.replace(k, str(v))

    if c["beeld"] == "gevel-svg":
        beeld = _gevel_html()
        label = "Illustratie"
    else:
        src = "file://" + os.path.join(RENDERS, c["beeld"] + "-1600.webp")
        beeld = f'<img src="{html.escape(src)}" alt="">'
        label = "Illustratie (3D-render)"

    paneel = f'<h1>{c["kop"]}</h1>'
    if c.get("sub"):
        paneel += f'<p class="sub">{c["sub"]}</p>'
    if c.get("chips"):
        paneel += '<div class="chips">' + "".join(f'<span class="chip"><b>✓</b>{x}</span>' for x in c["chips"]) + "</div>"
    if c.get("prijzen"):
        paneel += '<div class="prijzen">' + "".join(
            f'<div class="prijs"><span>{a}</span><strong>{b}</strong><small>{s}</small></div>' for a, b, s in c["prijzen"]
        ) + "</div>"
        paneel += f'<p class="voetnoot">{c["voetnoot"]}</p>'

    logo = LOGO_WIT_SVG if donker else LOGO_SVG
    logo_src = "data:image/svg+xml;utf8," + logo.replace("#", "%23").replace('"', "'")

    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8">
<title>{c["id"]} · {sleutel}</title><style>{css}</style></head>
<body class="{c["thema"]}">
<div class="beeld">{beeld}<span class="label">{label}</span></div>
<div class="raster"></div><div class="deco"></div>
<div class="inhoud"><div class="paneel">{paneel}</div>
<div class="voet"><img class="logo" src="{logo_src}" alt="Topschilder.nl"><span class="knop">{c["knop"]}</span></div></div>
</body></html>"""


def render(html_pad, png_pad, w, h):
    subprocess.run([
        CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
        "--allow-file-access-from-files", "--default-background-color=00000000",
        f"--window-size={w},{h}", f"--screenshot={png_pad}", "--virtual-time-budget=3000",
        "file://" + html_pad,
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def maak(concepten):
    from concurrent.futures import ThreadPoolExecutor
    taken = []
    for c in concepten:
        map_ = os.path.join(HIER, c["id"])
        os.makedirs(os.path.join(map_, "html"), exist_ok=True)
        for fmt in FORMATEN:
            sleutel, w, h, _ = fmt
            naam = f"topschilder-{c['id']}-{sleutel}-{w}x{h}"
            hp = os.path.join(map_, "html", naam + ".html")
            with open(hp, "w", encoding="utf-8") as f:
                f.write(ad_html(c, fmt))
            taken.append((hp, os.path.join(map_, naam + ".png"), w, h))
    with ThreadPoolExecutor(max_workers=5) as pool:
        for t, _ in zip(taken, pool.map(lambda t: render(*t), taken)):
            print("✓", os.path.basename(t[1]))


def index():
    kaarten = []
    for c in CONCEPTEN:
        items = []
        for sleutel, w, h, label in FORMATEN:
            naam = f"topschilder-{c['id']}-{sleutel}-{w}x{h}.png"
            veilig = ""
            if sleutel == "story":
                veilig = (f'<i class="zone boven" style="height:{STORY_BOVEN / h * 100:.2f}%"></i>'
                          f'<i class="zone onder" style="height:{STORY_ONDER / h * 100:.2f}%"></i>')
            items.append(f'<figure class="f-{sleutel}"><a href="{c["id"]}/{naam}" class="plaat">'
                         f'<img src="{c["id"]}/{naam}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(c["naam"])}, {label}">'
                         f'{veilig}</a><figcaption>{label} · {w}×{h}</figcaption></figure>')
        kaarten.append(f'<section><header><h2>{c["naam"]}</h2>'
                       f'<a href="{c["id"]}/teksten.md">teksten.md</a></header>'
                       f'<div class="rij">{"".join(items)}</div></section>')
    pagina = f"""<!doctype html><html lang="nl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>Social ads Topschilder</title>
<style>
:root{{--bruin:{BRUIN};--oranje:{ORANJE};--zand:#fbf6ee;--lijn:#eadfcd}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:ui-rounded,"SF Pro Rounded",-apple-system,"Segoe UI",sans-serif;background:var(--zand);color:#241906}}
main{{max-width:1240px;margin:0 auto;padding:32px 16px 64px}}
h1{{margin:0 0 6px;font-size:1.9rem;letter-spacing:-.02em}}
.intro{{color:#57492f;margin:0 0 10px;max-width:70ch;line-height:1.5}}
label{{display:inline-flex;gap:8px;align-items:center;font-weight:650;margin:6px 0 22px;cursor:pointer}}
section{{background:#fff;border:1px solid var(--lijn);border-radius:16px;padding:18px;margin-bottom:22px}}
section header{{display:flex;justify-content:space-between;align-items:baseline;gap:12px;margin-bottom:14px}}
h2{{margin:0;font-size:1.25rem}}
section header a{{color:#c25e00;font-weight:650}}
.rij{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,.62fr);gap:16px;align-items:start}}
figure{{margin:0}}
.plaat{{display:block;position:relative;border-radius:10px;overflow:hidden;box-shadow:0 0 0 1px var(--lijn)}}
.plaat img{{display:block;width:100%;max-width:100%;height:auto}}
code{{overflow-wrap:anywhere}}
figcaption{{font-size:.85rem;color:#6b5a3d;margin-top:6px}}
.zone{{position:absolute;left:0;right:0;background:rgba(220,40,40,.28);display:none}}
.zone.boven{{top:0;border-bottom:2px dashed rgba(220,40,40,.8)}}
.zone.onder{{bottom:0;border-top:2px dashed rgba(220,40,40,.8)}}
body.zones .zone{{display:block}}
@media (max-width:760px){{.rij{{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}.f-story{{grid-column:1/-1;max-width:260px}}}}
@media (max-width:420px){{.rij{{grid-template-columns:minmax(0,1fr)}}}}
</style></head><body><main>
<h1>Social ads Topschilder.nl</h1>
<p class="intro">Vijf concepten voor Meta (Facebook en Instagram), elk in drie formaten. Klaar om zelf te uploaden; er staat niets live.
De teksten, doel-URL's met UTM, doelgroep en A/B-test staan per concept in <code>teksten.md</code>. Klik op een beeld voor de PNG op ware grootte.</p>
<label><input type="checkbox" id="zones"> Toon veilige zones voor stories/reels (rood: hier geen tekst of logo)</label>
{"".join(kaarten)}
</main>
<script>document.getElementById('zones').addEventListener('change',e=>document.body.classList.toggle('zones',e.target.checked))</script>
</body></html>"""
    with open(os.path.join(HIER, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina)
    print("✓ index.html")


if __name__ == "__main__":
    keuze = sys.argv[1:]
    maak([c for c in CONCEPTEN if not keuze or c["id"] in keuze])
    index()
