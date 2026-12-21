#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consistentietest voor alle prijzen en prijstools (ronde calculaties december 2026).

Dezelfde klus moet in elke tool en op elke kostenpagina dezelfde richtprijs geven.

Draai na een build:
    python3 build.py && python3 -m unittest tests/test_prijzen.py -v

Wat er getest wordt:
1. De bronnen onderling: PRIJSBANDEN, de kostenpagina's en de diensten in data.py.
2. Het rekenmodel: staat, lagen, minimum en btw doen wat ze beloven.
3. De JS-versie van het model rekent exact hetzelfde als de Python-versie (via node).
4. De gebouwde tools (huiscalculator, klik-je-huis, verfcalculator, offertecheck, prijsindicator)
   gebruiken de banden van het model.
5. De rekenvoorbeelden op de kostenpagina's geven hetzelfde als het model.
6. Elke prijs "€a – €b per ..." in de teksten van de site komt uit een bekende bron.
"""

import html
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, ROOT)
SITE = os.path.join(ROOT, "site")

import prijsmodel as PM  # noqa: E402
from data import DIENSTEN, PRIJSINDEX  # noqa: E402
from kosten_data import KOSTEN, KOSTEN_BY_SLUG as K, PRIJSBANDEN as B  # noqa: E402

BAND_RE = re.compile(r"€\s?([\d.]+)\s*(?:–|-|tot)\u2060?\s*€\s?([\d.]+)")


def _int(s):
    return int(s.replace(".", ""))


def _lees(pad):
    with open(os.path.join(SITE, pad.strip("/"), "index.html"), encoding="utf-8") as f:
        return f.read()


def _tekst(h):
    h = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).replace("\u2060", "")


def _banden_in(tekst):
    return {(_int(a), _int(b)) for a, b in BAND_RE.findall(tekst)}


class Bronnen(unittest.TestCase):
    """1. PRIJSBANDEN, kostenpagina's en diensten spreken elkaar niet tegen."""

    PAREN = [  # (PRIJSBANDEN-sleutel, kostenpagina)
        ("muren_plafonds_m2", "schilderen-per-m2"),
        ("buitenkozijn", "kozijnen-schilderen"),
        ("keukenfront", "keuken-spuiten"),
        ("trap", "trap-schilderen"),
        ("houtrot_plek", "houtrot-herstellen"),
        ("uurloon", "schilder-uurtarief"),
    ]

    def test_prijsbanden_gelijk_aan_kostenpaginas(self):
        for sleutel, slug in self.PAREN:
            with self.subTest(sleutel=sleutel):
                self.assertEqual((B[sleutel]["van"], B[sleutel]["tot"]), (K[slug]["van"], K[slug]["tot"]))

    def test_binnenkozijn_en_steiger_gelijk_aan_extras(self):
        self.assertEqual(PM._extra("kozijnen-schilderen", "Binnenkozijnen"), PM.KLUSSEN["binnenkozijn"]["band"])
        self.assertEqual(PM._extra("kozijnen-schilderen", "Steiger"), PM.KLUSSEN["steiger"]["band"])
        self.assertEqual(PM._extra("schilder-uurtarief", "Steiger"), PM.KLUSSEN["steiger"]["band"])
        self.assertEqual(PM._extra("kozijnen-schilderen", "Houtrot"), PM.KLUSSEN["houtrot"]["band"])

    def test_diensten_gelijk_aan_model(self):
        verwacht = {
            "binnenschilderwerk": "muren_m2", "buitenschilderwerk": "buitenkozijn",
            "houtrot-reparatie": "houtrot", "spuitwerk": "deur_spuiten", "behangen": "behang_m2",
        }
        for d in DIENSTEN:
            if d["slug"] in verwacht:
                with self.subTest(dienst=d["slug"]):
                    self.assertEqual((d["prijs_van"], d["prijs_tot"]), tuple(PM.KLUSSEN[verwacht[d["slug"]]]["band"]))

    def test_elke_klus_heeft_een_bron(self):
        for k, v in PM.KLUSSEN.items():
            with self.subTest(klus=k):
                self.assertTrue(v["pagina"] is None or v["pagina"] in K, f"onbekende kostenpagina {v['pagina']}")
                lo, hi = v["band"]
                self.assertLess(0, lo)
                self.assertLess(lo, hi)


class Model(unittest.TestCase):
    """2. De rekenregels."""

    def test_staat_blijft_binnen_de_band(self):
        for k, v in PM.KLUSSEN.items():
            lo, hi = v["band"]
            for s in PM.STAAT:
                a, b = PM.band(k, s)
                with self.subTest(klus=k, staat=s):
                    self.assertGreaterEqual(a, lo)
                    self.assertLessEqual(b, hi)

    def test_staat_loopt_op(self):
        g, n, s = (PM.band("buitenkozijn", x) for x in ("goed", "normaal", "slecht"))
        self.assertLess(g[0], n[0])
        self.assertLess(n[0], s[0])
        self.assertLess(g[1], n[1])
        self.assertLess(n[1], s[1])

    def test_vaste_posten_veranderen_niet_met_de_staat(self):
        for k in ("steiger", "houtrot", "uurloon"):
            self.assertEqual(PM.band(k, "slecht"), PM.KLUSSEN[k]["band"])

    def test_zonder_keuze_precies_de_kostenpagina(self):
        self.assertEqual(PM.regel("buitenkozijn", 8), (720, 1520))
        self.assertEqual(PM.regel("keukenfront", 16), (720, 1520))

    def test_lagen_en_hoogte_alleen_voor_muren_binnen(self):
        basis = PM.regel("muren_m2", 50)
        self.assertLess(PM.regel("muren_m2", 50, lagen=1)[1], basis[1])
        self.assertGreater(PM.regel("muren_m2", 50, lagen=3)[1], basis[1])
        self.assertGreater(PM.regel("muren_m2", 50, hoog=True)[1], basis[1])
        self.assertEqual(PM.regel("gevel_m2", 50, lagen=3, hoog=True), PM.regel("gevel_m2", 50))
        self.assertEqual(PM.regel("binnendeur", 3, lagen=3), PM.regel("binnendeur", 3))

    def test_minimum_per_klus(self):
        van, tot, klein = PM.totaal([PM.regel("binnendeur", 1)])
        self.assertTrue(klein)
        self.assertEqual((van, tot), PM.MINIMUM)
        van, tot, klein = PM.totaal([PM.regel("buitenkozijn", 8)])
        self.assertFalse(klein)
        self.assertEqual((van, tot), (720, 1520))
        self.assertEqual(PM.totaal([]), (0, 0, False))

    def test_minimum_volgt_uurtarief_en_voorrijkosten(self):
        u = PM.KLUSSEN["uurloon"]["band"]
        self.assertLessEqual(PM.MINIMUM[0], (PM.MIN_UREN * u[0] + PM.VOORRIJ[0]) * 1.09)
        self.assertGreaterEqual(PM.MINIMUM[1], (PM.MIN_UREN * u[1] + PM.VOORRIJ[1]) * 1.09)

    def test_btw_nieuwbouw(self):
        self.assertAlmostEqual(PM.BTW_NIEUWBOUW, 1.21 / 1.09, places=3)
        v, t = PM.regel("buitenkozijn", 10, nieuwbouw=True)
        self.assertEqual((v, t), (PM._rond(900 * PM.BTW_NIEUWBOUW, 5), PM._rond(1900 * PM.BTW_NIEUWBOUW, 5)))
        self.assertEqual(PM.regel("uurloon", 8, nieuwbouw=True), PM.regel("uurloon", 8))  # uurloon is excl. btw

    def test_regio(self):
        for prov, i in PRIJSINDEX.items():
            with self.subTest(prov=prov):
                self.assertTrue(0.9 <= i <= 1.2)


GEVALLEN = []
for _k in PM.KLUSSEN:
    for _n in (1, 3, 8, 37.5):
        for _s in (None, "goed", "normaal", "slecht"):
            GEVALLEN.append({"klus": _k, "n": _n, "staat": _s})
GEVALLEN += [
    {"klus": "muren_m2", "n": 83.1, "staat": "slecht", "lagen": 3, "hoog": True},
    {"klus": "muren_m2", "n": 41, "lagen": 1},
    {"klus": "plafond_m2", "n": 24, "staat": "goed", "hoog": True, "index": 1.13},
    {"klus": "trap", "n": 1, "variant": "open", "staat": "normaal", "index": 0.95},
    {"klus": "trap", "n": 2, "variant": "dicht", "nieuwbouw": True},
    {"klus": "buitenkozijn", "n": 12, "staat": "slecht", "index": 1.09, "nieuwbouw": True},
    {"klus": "steiger", "n": 2, "staat": "slecht", "index": 0.96},
]


@unittest.skipUnless(shutil.which("node"), "node niet gevonden")
class JsGelijkAanPython(unittest.TestCase):
    """3. window.TSPrijs rekent precies zoals prijsmodel.py."""

    def test_regels_en_totalen(self):
        js = PM.js() + """
var G = JSON.parse(require("fs").readFileSync(0, "utf8")), P = globalThis.TSPrijs, uit = [];
G.forEach(function (g) {
  var o = { staat: g.staat, variant: g.variant, lagen: g.lagen, hoog: g.hoog, index: g.index, nieuwbouw: g.nieuwbouw };
  var r = P.regel(g.klus, g.n, o);
  uit.push({ r: r, t: P.totaal([r, r], { index: g.index, nieuwbouw: g.nieuwbouw }) });
});
process.stdout.write(JSON.stringify(uit));"""
        res = subprocess.run(["node", "-e", js], input=json.dumps(GEVALLEN), capture_output=True, text=True, check=True)
        js_uit = json.loads(res.stdout)
        for g, j in zip(GEVALLEN, js_uit):
            kw = {k: g[k] for k in ("staat", "variant", "lagen", "hoog", "index", "nieuwbouw") if g.get(k) is not None}
            r = PM.regel(g["klus"], g["n"], **kw)
            t = PM.totaal([r, r], index=g.get("index", 1.0), nieuwbouw=g.get("nieuwbouw", False))
            with self.subTest(geval=g):
                self.assertEqual(list(r), j["r"])
                self.assertEqual([t[0], t[1], t[2]], j["t"])


@unittest.skipUnless(os.path.isdir(SITE), "eerst python3 build.py draaien")
class Tools(unittest.TestCase):
    """4. De gebouwde tools rekenen met de banden van het model."""

    def _model_in(self, h):
        m = re.search(r"var D = (\{.*?\});\n  function rond", h, re.S)
        self.assertIsNotNone(m, "TSPrijs-script ontbreekt")
        self.assertEqual(json.loads(m.group(1)), PM.data())

    def test_huiscalculator(self):
        h = _lees("/kosten/calculator/")
        self._model_in(h)
        d = json.loads(re.search(r'<script type="application/json" id="hc-data">(.*?)</script>', h, re.S).group(1).replace("<\\/", "</"))
        for o in d["onderdelen"]:
            if not o["prijs"]:
                continue
            with self.subTest(onderdeel=o["key"]):
                if o.get("varianten"):
                    for v in o["varianten"]:
                        self.assertEqual(tuple(v["prijs"]), PM.band(v["klus"], variant=v.get("tv")))
                else:
                    self.assertEqual(tuple(o["prijs"]), PM.KLUSSEN[o["klus"]]["band"])
        self.assertEqual(d["btwNieuwbouw"], PM.BTW_NIEUWBOUW)
        for p in d["plaatsen"]:
            self.assertEqual(p["index"], PRIJSINDEX.get(p["prov"], 1.0))

    def test_huiscalculator_voorbeelden(self):
        import huiscalculator as HC
        h = _tekst(_lees("/kosten/calculator/"))
        for vb in HC.VOORBEELDEN:
            _, van, tot = HC.bereken_voorbeeld(vb)
            with self.subTest(vb=vb["titel"]):
                self.assertIn(f"Totaal (landelijk) €{van:,}".replace(",", "."), h.replace("\u2060", ""))
                self.assertIn(f"€{tot:,}".replace(",", "."), h)

    def test_klik_je_huis(self):
        h = _lees("/actie/klik-je-huis/")
        self._model_in(h)
        d = json.loads(re.search(r'(\{"kozijnen":\{.*?"mx":\d+\}\})', h).group(1))
        for s, x in d.items():
            with self.subTest(deel=s):
                self.assertEqual(tuple(x["p"]), PM.KLUSSEN[x["k"]]["band"])

    def test_verfcalculator(self):
        h = _lees("/verfcalculator/")
        self._model_in(h)
        t = _tekst(h)
        b = PM.KLUSSEN["binnendeur"]["band"]
        self.assertIn(f"een binnendeur met de kwast kost €{b[0]} tot €{b[1]}", t)

    def test_offertecheck(self):
        h = _lees("/offerte-vergelijken/")
        banden = json.loads(re.search(r"window\.TS_PRIJSBANDEN = (\{.*?\});</script>", h).group(1))
        self.assertEqual(banden, PM.offertecheck_banden())
        # elke soort met een band in de parser heeft die band ook echt
        with open(os.path.join(ROOT, "offerte_parser.js"), encoding="utf-8") as f:
            js = f.read()
        for sleutel in re.findall(r'band: "([a-z0-9_]+)"', js):
            with self.subTest(band=sleutel):
                self.assertIn(sleutel, banden)

    def test_prijsindicator(self):
        h = _lees("/prijzen/")
        self.assertIn(f'data-minimum="{PM.MINIMUM[0]}-{PM.MINIMUM[1]}"', h)
        for d in DIENSTEN:
            self.assertIn(f'value="{d["slug"]}" data-van="{d["prijs_van"]}" data-tot="{d["prijs_tot"]}"', h)


@unittest.skipUnless(os.path.isdir(SITE), "eerst python3 build.py draaien")
class Kostenpaginas(unittest.TestCase):
    """5. De rekenvoorbeelden op de kostenpagina's zijn wat het model zonder keuzes geeft."""

    KLUS_VAN_PAGINA = {v["pagina"]: k for k, v in PM.KLUSSEN.items()
                       if v["pagina"] and tuple(v["band"]) == (K[v["pagina"]]["van"], K[v["pagina"]]["tot"])}

    def test_voorbeelden(self):
        for k in KOSTEN:
            klus = self.KLUS_VAN_PAGINA.get(k["slug"])
            if not klus:
                continue
            t = _tekst(_lees(f"/kosten/{k['slug']}/")).replace("\u2060", "")
            for label, n, _ in k["voorbeelden"]:
                if n is None:
                    continue
                v, w = PM.regel(klus, n)
                with self.subTest(pagina=k["slug"], voorbeeld=label):
                    self.assertIn(f"€{v:,} – €{w:,}".replace(",", "."), t)


@unittest.skipUnless(os.path.isdir(SITE), "eerst python3 build.py draaien")
class Teksten(unittest.TestCase):
    """6. Elke 'van – tot'-prijs in een tekst komt uit een bekende bron.

    Bekend: de banden van het model, PRIJSBANDEN, de diensten, alles wat in de kostendata staat
    (ook extra's en verdieping), het minimum en sommen van n keer een band. Plaatspagina's
    (/schilder/...) rekenen met de regio-index en tellen niet mee."""

    @classmethod
    def setUpClass(cls):
        bekend = set()
        for v in PM.KLUSSEN.values():
            bekend.add(tuple(v["band"]))
        bekend |= {tuple(v) for v in PM.TRAP.values()}
        bekend |= {(v["van"], v["tot"]) for v in B.values()}
        bekend |= {(d["prijs_van"], d["prijs_tot"]) for d in DIENSTEN}
        bekend.add(tuple(PM.MINIMUM))
        bekend |= _banden_in(json.dumps(KOSTEN, ensure_ascii=False))
        bekend |= _banden_in(json.dumps(DIENSTEN, ensure_ascii=False))
        import huiscalculator as HC  # de tabel 'onze prijzen naast openbare bronnen' citeert bronnen
        bekend |= _banden_in(json.dumps(HC.VERANTWOORDING, ensure_ascii=False))
        cls.bekend = bekend

    # Kennisbankartikelen over klussen zonder eigen kostenpagina, met een eigen bron in het artikel.
    UITZONDERINGEN = {
        ("/kennisbank/betonlook-verf/", (90, 110)): "betonlook, prijs van Slimster in het artikel",
        ("/kennisbank/betonvloer-verven/", (50, 65)): "epoxyvloer, eigen bron in het artikel",
        ("/kennisbank/dakpannen-coaten/", (15, 30)): "dakcoating, eigen bron in het artikel",
        ("/kennisbank/kalkverf-of-krijtverf/", (16, 22)): "kalkverf aanbrengen, eigen bron in het artikel",
        ("/kennisbank/kozijnen-schuren-en-voorbereiden/", (200, 500)): "kozijn helemaal afbijten en opbouwen",
        ("/kennisbank/oude-verf-verwijderen/", (200, 500)): "kozijn helemaal afbijten en opbouwen",
    }

    def test_per_eenheid_prijzen(self):
        per = re.compile(r"€\s?([\d.]+)\s*(?:–|-|tot)\u2060?\s*€\s?([\d.]+)\s*(?:per|/)\s*(kozijn|deur|front|trap|radiator|plek|reparatieplek|m²|meter|strekkende meter|uur)\b")
        fout = []
        for root, _, files in os.walk(SITE):
            rel = "/" + os.path.relpath(root, SITE).strip(".") + "/"
            if rel.startswith("/schilder/") or "index.html" not in files:
                continue
            with open(os.path.join(root, "index.html"), encoding="utf-8") as f:
                t = _tekst(f.read())
            for a, b, eenheid in per.findall(t):
                band = (_int(a), _int(b))
                if band not in self.bekend and (rel, band) not in self.UITZONDERINGEN:
                    fout.append(f"{rel}: €{a} – €{b} per {eenheid}")
        self.assertEqual(fout, [], "prijzen zonder bron:\n" + "\n".join(sorted(set(fout))))


if __name__ == "__main__":
    unittest.main()
