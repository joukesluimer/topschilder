# -*- coding: utf-8 -*-
"""SEO-ronde december 2 (21 december 2026): verdieping van pagina's die net buiten pagina 1 staan.

Zie SEO-RONDE-DEC2.md. Alleen pagina's buiten de meetproef (meetproef.py). Alle bedragen volgen uit de
richtprijzen die al op de pagina staan; er zijn geen nieuwe prijzen bedacht.

- KOSTEN_DEC2: velden die kosten_data.py overneemt (title, description, direct, prijstabel) en extra
  verdieping en FAQ's.
- KENNIS_DEC2: extra secties en FAQ's voor kennisbankartikelen (kennis_artikelen.py), plus
  koppen die een andere naam krijgen.
"""


def _eur(n):
    return "€" + f"{n:,}".replace(",", ".")


# --- /kosten/plafond-schilderen/: €12 – €22 per m² (kosten_data.py) ---
_PL_VAN, _PL_TOT = 12, 22
# Andere maten dan de rekenvoorbeelden op de pagina (12, 35 en 60 m²), zodat de tabellen elkaar aanvullen.
_PL_RIJEN = [
    ("Hal of toilet", 6), ("Kleine slaapkamer van 3 bij 3 meter", 9), ("Keuken of grote slaapkamer", 20),
    ("Woonkamer van 4 bij 6 meter", 24)]
_PL_TABEL = ('<div class="tablewrap"><table><thead><tr><th>Ruimte</th><th>Plafond</th><th>Indicatie</th></tr></thead><tbody>'
             + "".join(f'<tr><td>{r}</td><td class="num">{m} m²</td><td class="num">{_eur(m * _PL_VAN)} – {_eur(m * _PL_TOT)}</td></tr>'
                       for r, m in _PL_RIJEN)
             + '</tbody></table></div><p><small>Gerekend met €12 tot €22 per m², inclusief verf en 9% btw. '
               'Bij een kleine ruimte valt de prijs per m² vaak hoger uit: opstarten en afdekken kosten dan net zo veel tijd. '
               'Meer maten staan in de rekenvoorbeelden; scheuren repareren en vlekken isoleren komen erbij.</small></p>')

KOSTEN_DEC2 = {
    "plafond-schilderen": {
        "title": "Plafond schilderen of witten: kosten per m² in 2026",
        "description": "Een plafond laten witten of schilderen kost €12 tot €22 per m². Prijs per kamer, wat spuiten kost en hoe je het zelf doet zonder strepen.",
        "direct": ("Een plafond laten witten of schilderen kost €12 tot €22 per m², inclusief verf en 9% btw. "
                   "Een slaapkamerplafond van 12 m² komt daarmee op €144 tot €264, een woonkamer van 35 m² op €420 tot €770. "
                   "Witten, sauzen en schilderen is hetzelfde werk; spuiten is een andere techniek."),
        "prijstabel": ("Plafond witten: prijs per m² en per kamer", _PL_TABEL),
        "verdieping": [
            ("Plafond zelf witten: zo pak je het aan",
             "<p>Een plafond zelf witten kan prima, als je rustig werkt en het plafond in één keer afmaakt. Zo ga je te werk:</p>"
             "<ol>"
             "<li><strong>Ruim leeg en dek af.</strong> Zet meubels in het midden onder folie en plak de bovenrand van de muren af.</li>"
             "<li><strong>Herstel eerst.</strong> Vul scheuren en gaatjes, schuur ze glad en zet een isolerende grondlaag op vlekken van water of roet.</li>"
             "<li><strong>Strijk voor waar het nodig is.</strong> Kaal stucwerk, gipsplaat en gerepareerde plekken zuigen. Een voorstrijklaag voorkomt vlekken en strepen.</li>"
             "<li><strong>Zet de randen met een kwast</strong> en rol daarna meteen het vlak, zodat de rand nog nat is.</li>"
             "<li><strong>Rol nat-in-nat in banen</strong> en rol de laatste keer in de richting van het raam. Stop niet halverwege.</li>"
             "<li><strong>Laat drogen en zet een tweede laag.</strong> De droogtijd staat op het blik.</li>"
             "</ol>"
             "<p><strong>Hoeveel verf?</strong> Plafondverf dekt ongeveer 7 tot 9 m² per liter per laag; het precieze rendement staat op het blik. "
             "Voor een plafond van 12 m² in twee lagen heb je dus zo'n 3 liter nodig. Reken het voor jouw kamer uit met "
             "<a href=\"/gids/verf-berekenen/\">hoeveel verf heb je nodig</a>. Krijg je toch strepen? Lees "
             "<a href=\"/kennisbank/plafond-schilderen-zonder-strepen/\">plafond schilderen zonder strepen</a>.</p>"),
            ("Zelf doen of laten doen?",
             "<p>Zelf betaal je vooral de verf, een goede vachtroller, een kwast en afdekmateriaal. Een schilder rekent voor hetzelfde "
             "slaapkamerplafond €144 tot €264, maar werkt sneller en ziet strepen eerder. Laten doen loont vooral als:</p>"
             "<ul><li>het plafond hoger is dan 2,60 meter en er een rolsteiger nodig is;</li>"
             "<li>er spachtelputz of spuitpleister op zit, wat meer verf opneemt en lastiger egaal wordt;</li>"
             "<li>er vochtvlekken of veel scheuren zijn;</li>"
             "<li>je het plafond samen met de muren laat doen, zodat opstarten en afdekken één keer betaald worden.</li></ul>"),
        ],
        "faq_extra": [
            ("Wat kost plafond witten per m²?",
             "€12 tot €22 per m², inclusief verf en 9% btw. In een kleine ruimte zoals een hal ligt de prijs per m² eerder aan de bovenkant, "
             "omdat opstarten en afdekken dan zwaarder meetellen."),
            ("Hoeveel verf heb je nodig voor een plafond?",
             "Plafondverf dekt ongeveer 7 tot 9 m² per liter per laag. Een plafond van 12 m² in twee lagen vraagt zo'n 3 liter. Kijk voor het precieze rendement op het blik."),
            ("Kan ik een plafond zelf witten?",
             "Ja. Herstel eerst scheuren en vlekken, strijk zuigende plekken voor en rol nat-in-nat in banen. Twee lagen geeft het egaalste resultaat."),
        ],
    },
    # --- /kosten/schilder-uurtarief/: €45 – €65 per uur exclusief btw (kosten_data.py) ---
    "schilder-uurtarief": {
        "title": "Schilder uurtarief 2026: prijs per uur incl. en excl. btw",
        "description": "Een schilder rekent in 2026 €45 tot €65 per uur exclusief btw, of €49 tot €71 inclusief 9% btw. Per dag €360 tot €520. Plus: wanneer is 21% btw?",
        "faq_extra": [
            ("Wat kost een schilder per uur inclusief btw?",
             "Bij 9% btw, voor schilderwerk aan een woning die ouder is dan twee jaar, betaal je €49 tot €71 per uur. "
             "Geldt 21% btw, bijvoorbeeld bij een woning die nog geen twee jaar oud is, dan is het €54 tot €79 per uur. "
             "Lees meer in <a href=\"/gids/btw-schilderwerk/\">btw op schilderwerk</a>."),
        ],
    },
}


KENNIS_DEC2 = {
    "sikkens-sigma-of-histor": {
        "secties_na": ("Flexa of Sikkens: wat is het verschil?", [
            ("Flexa of Histor: wat is beter?",
             "<p><strong>Kort antwoord:</strong> Flexa en Histor zijn allebei merken voor mensen die zelf schilderen, en allebei liggen ze vooral in de bouwmarkt. "
             "Flexa is van AkzoNobel, Histor van PPG. Een test van een andere partij dan de fabrikanten hebben wij niet gevonden, dus een winnaar noemen we niet.</p>"
             "<div class=\"tablewrap\"><table><thead><tr><th></th><th>Flexa</th><th>Histor</th></tr></thead><tbody>"
             "<tr><td>Van wie</td><td>AkzoNobel (ook Sikkens)</td><td>PPG (ook Sigma)</td></tr>"
             "<tr><td>Gemaakt voor</td><td>Mensen die zelf schilderen</td><td>Mensen die zelf schilderen</td></tr>"
             "<tr><td>Waar te koop</td><td>Vooral de bouwmarkt</td><td>Vooral de bouwmarkt, alleen in Nederland en België</td></tr>"
             "</tbody></table></div>"
             "<p>Vergelijk daarom twee potten met dezelfde glans en kijk op het blik naar drie dingen: de schrobklasse volgens EN 13300 (klasse 1 is het sterkst), "
             "het aantal m² per liter en of er een of twee lagen nodig zijn. Voor lak op hout telt vooral of het een compleet systeem is, met de grondverf die erbij hoort. "
             "Meer daarover in <a href=\"/kennisbank/hoogglans-zijdeglans-of-mat/\">hoogglans, zijdeglans of mat</a>.</p>"),
        ]),
        "faq_extra": [
            ("Is Histor van Flexa?",
             "Nee. Histor is een merk van PPG, net als Sigma. Flexa is van AkzoNobel, net als Sikkens."),
        ],
    },
    "metaal-en-stalen-kozijnen-verven": {
        "kop_hernoemen": {"Trap, balustrade, hek of radiator": "Trap, balkonhek, balustrade of radiator"},
        "faq_extra": [
            ("Hoe verf je een balkonhek of balkonrailing?",
             "Kijk eerst welk metaal het is: een magneet blijft hangen aan staal en verzinkt staal, niet aan aluminium. "
             "Borstel losse roest weg, maak het hek vetvrij en zet een primer die bij het metaal past. Zet de randen en hoeken eerst met een kwast, "
             "want daar wordt de laag het dunst, en lak daarna twee lagen. Zit het hek aan een gevel van een appartementencomplex, "
             "vraag dan eerst na bij de VvE of er een kleur is afgesproken."),
        ],
    },
    "behang-verwijderen": {
        "seo_titel": "Behang verwijderen of afstomen: per soort, zonder schade",
        "description": "Behang verwijderen of afstomen? Per soort behang (papier, vinyl, vlies, glasvezel) de beste aanpak, met stappenplan en wat je daarna met de muur doet.",
        "secties_na": ("Gereedschap", [
            ("Behang afstomen: zo werk je met een behangstomer",
             "<p>Een behangstomer maakt water heet en blaast stoom door een plaat die je tegen de muur houdt. De stoom weekt de lijm los, ook onder lagen die water tegenhouden. "
             "Een stomer is vooral handig bij overgeschilderd behang, structuurbehang, meerdere lagen over elkaar en papierbehang dat in snippers afscheurt.</p>"
             "<ol>"
             "<li><strong>Perforeer eerst</strong> vinyl en overgeschilderd behang met een perforatieroller, zodat de stoom erin kan.</li>"
             "<li><strong>Vul het reservoir</strong> en wacht tot er stoom uit de plaat komt.</li>"
             "<li><strong>Houd de plaat stil tegen de muur</strong> tot het behang zacht wordt. Schuif dan een plaatbreedte op en schraap het eerste stuk los terwijl het volgende stuk weekt.</li>"
             "<li><strong>Begin onderaan.</strong> Stoom stijgt op en weekt het behang erboven alvast voor.</li>"
             "<li><strong>Schraap met een breed plamuurmes</strong> dat je vlak houdt, en stoom een hardnekkige plek nog een keer in plaats van harder te krabben.</li>"
             "</ol>"
             "<p><strong>Let op:</strong> stoom en heet water kunnen je verbranden. Draag handschoenen, en een veiligheidsbril als je boven je hoofd werkt. "
             "Zet ramen open, want de kamer wordt vochtig. Op gipsplaat stoom je kort: de kartonlaag laat anders los.</p>"),
            ("Afstomen of inweken: wat kies je?",
             "<div class=\"tablewrap\"><table><thead><tr><th>Situatie</th><th>Aanpak</th></tr></thead><tbody>"
             "<tr><td>Vliesbehang</td><td>Droog aftrekken; inweken of stomen is meestal niet nodig</td></tr>"
             "<tr><td>Eén laag papierbehang</td><td>Inweken met warm water en afwasmiddel of behangafweker</td></tr>"
             "<tr><td>Vinyl</td><td>Toplaag aftrekken, het papier eronder inweken</td></tr>"
             "<tr><td>Overgeschilderd of structuurbehang</td><td>Perforeren en stomen</td></tr>"
             "<tr><td>Meerdere lagen over elkaar</td><td>Stomen</td></tr>"
             "<tr><td>Gipsplaat</td><td>Zo droog mogelijk: weinig water of kort stomen</td></tr>"
             "</tbody></table></div>"),
            ("Behang van het plafond verwijderen",
             "<p>Op een plafond werkt het hetzelfde, maar zwaarder: alles gebeurt boven je hoofd en natte stukken vallen naar beneden. "
             "Werk vanaf een stevige trap of rolsteiger, dek de vloer goed af en draag een bril. Een plafond is vaak gipsplaat of oud stucwerk met scheuren; "
             "gebruik dan weinig water. Gaat het plafond daarna geschilderd worden, lees dan <a href=\"/kosten/plafond-schilderen/\">wat een plafond schilderen kost</a>.</p>"),
        ]),
        "faq_vervangen": {
            "Wat kost behang laten verwijderen?":
                "Reken op ongeveer €4 tot €10 per m², afhankelijk van het soort behang en hoeveel lagen erop zitten. Dat is onze eigen inschatting. "
                "Vullen en plamuren komt daar meestal bij. In het rekenvoorbeeld hierboven zie je wat een hele woonkamer kost.",
        },
        "faq_extra": [
            ("Is afstomen beter dan inweken?",
             "Bij vlies en een enkele laag papierbehang is inweken genoeg. Bij overgeschilderd behang, structuurbehang of meerdere lagen werkt een stomer veel sneller, omdat de stoom ook onder een laag komt die water tegenhoudt."),
            ("Waar kun je een behangstomer huren?",
             "Bij veel bouwmarkten en verhuurbedrijven voor gereedschap. Vraag naar de borg en of er een plaat bij zit die bij jouw klus past."),
            ("Hoe krijg je behang van het plafond?",
             "Op dezelfde manier als van de muur, maar met minder water, vanaf een stevige trap of rolsteiger en met een bril op. Dek de vloer goed af."),
        ],
    },
    "kit-overschilderen": {
        "kop_hernoemen": {"Kit langs het glas": "Beglazingskit: kit langs het glas"},
        "faq_extra": [
            ("Kun je beglazingskit overschilderen?",
             "Alleen als er op de koker staat dat hij overschilderbaar is. Bij houten ramen laat een schilder de verf dan een klein stukje over de kit en het glas lopen, "
             "zodat er geen water achter komt. Is de beglazingskit hard, gescheurd of los, vervang hem dan eerst."),
        ],
    },
    "kast-en-meubels-verven": {
        "secties_na": ("Van welk materiaal is je kast?", [
            ("IKEA-kast of -kastje verven",
             "<p>IKEA-kasten zijn er van verschillende materialen. Veel kasten hebben een folie- of melaminelaag op spaanplaat, andere zijn van fineer of massief grenen. "
             "Het materiaal staat bij het product op de verpakking of de website. Dat bepaalt de aanpak:</p>"
             "<ul>"
             "<li><strong>Folie of melamine:</strong> ontvet, schuur licht op en zet een hechtprimer. Laat de folie los of bolt hij op, verf er dan niet overheen.</li>"
             "<li><strong>Fineer:</strong> licht schuren, niet door de dunne houtlaag heen, en een grondverf voor hout.</li>"
             "<li><strong>Massief grenen:</strong> knoesten isoleren, dan grondverf en lak, net als bij een oude grenen kast hieronder.</li>"
             "</ul>"
             "<p>Haal deurtjes, laden en knoppen eraf en verf ze plat op een tafel. Zet twee dunne lagen in plaats van één dikke. "
             "Kanten van spaanplaat die kaal zijn, zuigen water op: zet daar eerst primer op. Probeer de verf altijd eerst op een plek die je niet ziet.</p>"),
        ]),
    },
    # Er wordt gezocht op "betonlook verf aanbrengen"; de pagina legt het aanbrengen al uit
    "betonlook-verf": {"seo_titel": "Betonlook verf aanbrengen: stappenplan, badkamer en kosten"},
}
