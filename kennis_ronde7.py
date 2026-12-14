# -*- coding: utf-8 -*-
"""Kennisbank ronde 7 (seo-ronde december 2026): vier nieuwe artikelen, zelfde formaat als ARTIKELEN.

Gekozen op zoekvolume (Semrush nl, december 2026) en omdat er nog geen pagina voor was:
keuken wrappen (12.100), betonlook verf (4.400), spachtelputz verven (590) en garagedeur verven (140).
Eigen prijzen komen uit kosten_data.py en kosten_ronde5.py. Prijzen van andere sites staan met naam in
de tekst; bronnen geraadpleegd op 14 december 2026.
"""

SLIMSTER_WRAP = ("Slimster, Keuken laten wrappen: kosten (prijs, levensduur en nadelen)",
                 "https://slimster.nl/keukens/keuken-laten-wrappen/")
HOMEDEAL_WRAP = ("Homedeal, Keuken wrappen (minimum, gemiddelde en maximum)", "https://www.homedeal.nl/keukenspecialist/keuken-wrappen/")
SLIMSTER_SPACHTEL = ("Slimster, Spachtelputz verven: hoe doe je dat?", "https://slimster.nl/blog/spachtelputz-verven/")
GAMMA_GARAGE = ("Gamma, klusadvies Garagedeur verven", "https://www.gamma.nl/klusadvies/a/garagedeur-verven")
WERKSPOT_METAAL = ("Werkspot, Metaal schilderen: welke opties zijn er?", "https://www.werkspot.nl/schilderen/artikelen/metaal-schilderen-welke-opties-zijn-er")
SLIMSTER_BETON = ("Slimster, Wat kost betonlook schilderen?", "https://slimster.nl/schilder/schilderwerk-prijzen/kosten-betonlook-schilderen/")
SLIMSTER_CIRE = ("Slimster, Beton ciré prijzen", "https://slimster.nl/stukadoors/beton-cire-prijzen/")
WERKSPOT_BETON = ("Werkspot, Betonlook verven: tips", "https://www.werkspot.nl/schilderen/artikelen/betonlook-verven-ontdek-de-tips")

ARTIKELEN_RONDE7 = [
{
"slug": "keuken-wrappen-of-spuiten",
"groep": "Offerte, kosten en btw",
"titel": "Keuken wrappen of spuiten: wat past bij jouw keuken?",
"howto_naam": "Kiezen tussen keuken wrappen en spuiten",
"seo_titel": "Keuken wrappen of spuiten? Verschil, prijs en advies",
"description": "Keuken wrappen kost volgens prijssites €500 tot €2.500, spuiten €720 tot €1.520 bij 16 fronten. Vergelijk levensduur, uitstraling en wanneer het niet kan.",
"kort": "Folie of lak op je keukenkastjes: prijs, levensduur en wanneer het niet kan.",
"foto": "hout-spuiten-met-verfpistool-werkplaats",
"intro": "Je keuken staat nog stevig, maar de kleur ben je zat. Dan kun je de fronten laten wrappen met folie of laten spuiten met lak. Allebei is goedkoper dan een nieuwe keuken. Toch zijn er verschillen die je na een paar jaar pas merkt. Hier zetten we ze naast elkaar.",
"kort_antwoord": "Kies spuiten als je een effen kleur wilt die je later kunt bijwerken. Kies wrappen als je snel klaar wilt zijn of een houtlook of steenlook zoekt. In prijs ontlopen ze elkaar weinig: spuiten kost bij 16 fronten €720 tot €1.520, wrappen volgens prijssites €500 tot €2.500 voor een hele keuken. Laat de oude toplaag los, dan is geen van beide een goed idee zonder die eerst te verwijderen.",
"secties": [
("Wrappen en spuiten naast elkaar",
"""<div class="tablewrap"><table>
<thead><tr><th></th><th>Wrappen</th><th>Spuiten</th></tr></thead>
<tbody>
<tr><td><strong>Wat is het?</strong></td><td>Folie over de fronten</td><td>Primer en lak op de fronten</td></tr>
<tr><td><strong>Prijs</strong></td><td>€500 – €2.500 per keuken (Slimster)</td><td>€720 – €1.520 bij 16 fronten</td></tr>
<tr><td><strong>Tijd</strong></td><td>Vaak 1 tot 2 dagen</td><td>Meestal 3 tot 5 werkdagen</td></tr>
<tr><td><strong>Uitstraling</strong></td><td>Effen, hout- of steenlook</td><td>Elke effen kleur, mat tot hoogglans</td></tr>
<tr><td><strong>Beschadiging</strong></td><td>Vaak een nieuw stuk folie nodig</td><td>Bij te werken met lak</td></tr>
<tr><td><strong>Weer weghalen</strong></td><td>Kan meestal</td><td>Nee, wel opnieuw spuiten</td></tr>
</tbody></table></div>
<p>De wrapprijzen zijn van andere sites en lopen uiteen. Homedeal noemt €400 tot €2.000, met een gemiddelde van €1.000. De spuitprijs is onze eigen richtprijs van €45 tot €95 per front. Zie <a href="/kosten/keuken-spuiten/">keuken laten spuiten</a> voor de prijs bij meer of minder fronten.</p>"""),
("Wanneer kies je voor wrappen?",
"""<ul>
<li>Je wilt een houtlook of steenlook. Dat kan met lak niet.</li>
<li>Je kunt je keuken maar kort missen.</li>
<li>Je huurt en wilt de oude kleur later terug. Vraag je verhuurder wel eerst om toestemming.</li>
<li>Je fronten zijn vlak, zonder diepe randen of sierlijsten. Folie plooit lastig om een profiel.</li>
</ul>
<p>Let op warmte en zon. Folie kan verkleuren of loslaten door zonlicht en scherpe schoonmaakmiddelen. Vraag daarom welke folie er naast de oven en boven de vaatwasser komt.</p>"""),
("Wanneer kies je voor spuiten?",
"""<ul>
<li>Je wilt één effen kleur, en die moet precies kloppen met je muur of kozijnen.</li>
<li>Je fronten hebben een kader of profiel. Lak volgt elke vorm.</li>
<li>Je fronten zijn van massief hout of MDF. Daar hecht lak goed op na schuren en gronden.</li>
<li>Je wilt krassen later kunnen bijwerken.</li>
</ul>
<p>Spuiten vraagt wel meer voorwerk. De fronten gaan meestal een paar dagen naar de werkplaats. Je kasten staan dan open, maar je kunt gewoon koken.</p>"""),
("Hoe lang gaat het mee?",
"""<p>Voor wrapfolie noemt Slimster gemiddeld vijf tot tien jaar. Dikkere folie gaat langer mee. Voor gespoten lak vonden we geen betrouwbaar gemiddelde. Het hangt vooral af van het voorwerk: ontvetten, schuren en de juiste hechtprimer. Vraag bij allebei hoeveel jaar garantie je krijgt op de hechting, en laat dat op de offerte zetten.</p>"""),
("Wanneer kan het allebei niet?",
"""<ul>
<li><strong>De folie laat los of er zitten bobbels in.</strong> Dan moet de oude laag er eerst af. Dat kost extra tijd.</li>
<li><strong>De fronten zijn opgezwollen door vocht.</strong> Folie en lak verbergen dat niet. Vervang die fronten.</li>
<li><strong>De keuken is al eens gewrapt.</strong> Lijmresten verstoren de hechting van een nieuwe laag.</li>
<li><strong>De kasten zelf zijn op.</strong> Dan is een nieuwe keuken op termijn vaak verstandiger.</li>
</ul>
<p>Twijfel je? Trek voorzichtig aan een hoek van de toplaag bij de vaatwasser en de oven. Daar laat folie het eerst los.</p>"""),
("En zelf doen?",
"""<p>Zelf verven is goedkoper dan beide, maar kost je een paar weekenden. Met een roller blijft er een lichte structuur zichtbaar. Het stappenplan staat bij <a href="/kennisbank/keukenkastjes-verven/">keukenkastjes verven</a>. Zelf wrappen kan ook, maar luchtbellen en nette hoeken vragen oefening. Begin met één deurtje aan een onopvallende kant.</p>"""),
("Wat vraag je op de offerte?",
"""<ul>
<li>Hoeveel fronten, zijpanelen en plinten zitten in de prijs?</li>
<li>Wordt de binnenkant van de deurtjes meegenomen?</li>
<li>Welke folie of welke primer en lak wordt gebruikt?</li>
<li>Wie haalt de grepen eraf en zet ze terug?</li>
<li>Hoeveel jaar garantie zit er op de hechting?</li>
</ul>"""),
],
"stappen": [
("Bekijk de toplaag", "Controleer of folie of lak overal vastzit, vooral bij de oven en de vaatwasser."),
("Kies de uitstraling", "Houtlook of steenlook kan alleen met folie. Voor een effen kleur kan allebei."),
("Tel de fronten", "Tel deurtjes, laden, zijpanelen en plinten. Dan kun je offertes eerlijk vergelijken."),
("Vraag een proefstuk", "Laat één deurtje doen en kijk er een week naar, ook bij avondlicht."),
("Vergelijk de offertes", "Let op garantie, materiaal en wat er wel en niet in zit."),
],
"kosten": ["keuken-spuiten"],
"faq": [
("Is keuken wrappen goedkoper dan spuiten?", "Niet altijd. Slimster noemt €500 tot €2.500 voor wrappen. Spuiten kost bij 16 fronten €720 tot €1.520. De prijs hangt vooral af van het aantal fronten."),
("Wat is beter: keuken wrappen of spuiten?", "Voor een effen kleur en fronten met een profiel past spuiten beter. Voor een houtlook of een snelle klus past wrappen beter."),
("Kun je een gewrapte keuken laten spuiten?", "Alleen als de folie er eerst af gaat en de lijmresten weg zijn. Op folie die kan loslaten, houdt ook de lak niet."),
("Hoe lang duurt keuken wrappen?", "Vaak één tot twee dagen. Spuiten duurt meestal drie tot vijf werkdagen, omdat de lak moet drogen en uitharden."),
("Kun je een aanrechtblad wrappen of spuiten?", "Een werkblad krijgt veel hitte, water en krassen. Folie slijt daar snel en gewone lak ook. Een nieuw blad is meestal de betere keuze."),
],
"bronnen": [SLIMSTER_WRAP, HOMEDEAL_WRAP],
"gerelateerd": ["keukenkastjes-verven", "verf-op-waterbasis-of-terpentinebasis", "goede-offerte-schilderwerk"],
"extra_links": [("/kleuradvies/keuken-en-hal/", "Kleuren voor keuken en hal")],
},
# ---------------------------------------------------------------------------
{
"slug": "spachtelputz-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Spachtelputz verven: zo krijg je een dekkende muur",
"seo_titel": "Spachtelputz verven: roller, verf en kosten",
"description": "Spachtelputz verven? Gebruik voorstrijk, een roller met lange haren en meer verf dan op een gladde muur. Met stappenplan, verfverbruik en kosten per m².",
"kort": "Welke roller en verf je nodig hebt, en wanneer spuiten of glad stucen slimmer is.",
"foto": "verfroller-close-up-in-verfbak",
"intro": "Spachtelputz is stucwerk met een korrel. Je ziet het veel in huizen uit de jaren tachtig en negentig. Verven kan prima, maar het gaat anders dan op een gladde muur. In de putjes blijft snel een witte stip over en de muur drinkt meer verf. Met de juiste roller en genoeg verf voorkom je dat.",
"kort_antwoord": "Ja, je kunt spachtelputz gewoon verven. Maak de muur schoon, zet een voorstrijk als de muur zuigt of poedert en rol twee lagen muurverf met een langharige roller van ongeveer 18 tot 25 mm. Reken op meer verf dan op een gladde muur. Laat je het doen, dan kost een muur €10 tot €16 per m². Door de structuur zit je eerder aan de bovenkant.",
"secties": [
("Welke roller gebruik je op spachtelputz?",
"""<p>Een roller met lange haren komt in de putjes, een korte niet. Dat scheelt een hele laag.</p>
<div class="tablewrap"><table>
<thead><tr><th>Soort structuur</th><th>Lengte van de haren</th></tr></thead>
<tbody>
<tr><td>Fijne korrel</td><td>Ongeveer 18 mm</td></tr>
<tr><td>Grove korrel</td><td>Ongeveer 20 tot 25 mm</td></tr>
<tr><td>Hoeken en randen</td><td>Kwast of blokkwast</td></tr>
</tbody></table></div>
<p>Rol eerst van boven naar beneden en daarna schuin. Zo komt de verf van twee kanten in de putjes. Druk niet te hard, want dan gaat het spatten.</p>"""),
("Welke verf en hoeveel heb je nodig?",
"""<p>Gewone muurverf voor binnen is goed. Matte verf laat de structuur minder opvallen dan zijdeglans. Wil je de muur kunnen afnemen, kies dan schrobklasse 1 of 2. Meer daarover staat bij <a href="/kennisbank/latex-of-muurverf/">latex of muurverf</a>.</p>
<p>Een muur met korrel heeft meer oppervlak dan een gladde muur. Hoeveel extra verf je nodig hebt, hangt af van de korrel. Verf daarom eerst één vierkante meter en kijk hoeveel er uit de emmer gaat. Met de <a href="/verfcalculator/">verfcalculator</a> bereken je daarna het totaal.</p>"""),
("Moet je spachtelputz voorstrijken?",
"""<p>Doe eerst twee snelle testjes:</p>
<ul>
<li><strong>Wrijf met je hand over de muur.</strong> Wordt je hand wit, dan poedert de muur. Zet een voorstrijk.</li>
<li><strong>Spuit wat water op de muur.</strong> Trekt het meteen in, dan zuigt de muur. Zet ook dan een voorstrijk.</li>
</ul>
<p>Spachtelputz die nooit is geverfd, heeft bijna altijd een voorstrijk nodig. Zit er al een goede laag muurverf op, dan kun je meestal meteen beginnen. Vlekken van water of nicotine moet je eerst isoleren; zie <a href="/kennisbank/vlekken-overschilderen/">vlekken overschilderen</a>.</p>"""),
("Rollen of spuiten?",
"""<p>Spuiten gaat sneller en de verf komt makkelijk in de putjes. De structuur blijft ook beter zichtbaar. Alles wat niet geverfd wordt, moet wel onder folie. In een lege woning is spuiten daarom vaak slim, in een bewoonde kamer meestal niet. Prijssites noemen €6 tot €15 per m²; zie <a href="/kosten/latex-spuiten/">latex spuiten</a>.</p>"""),
("Verven of glad laten maken?",
"""<p>Vind je de korrel zelf niet mooi, dan helpt verf niet. Je ziet de structuur ook na twee lagen. Een stukadoor kan de muur glad maken. Dat is duurder, en daarna moet de nieuwe laag drogen en voorgestreken worden. Hoe je dat aanpakt, lees je bij <a href="/kennisbank/nieuw-stucwerk-schilderen/">nieuw stucwerk schilderen</a>.</p>
<p>Wil je de laag wegschuren of afsteken en is je huis van vóór 1994? Laat dan eerst nagaan of er asbest in zit. Verven over een laag die goed vastzit, kan zonder schuren.</p>"""),
("Rekenvoorbeeld: woonkamer met spachtelputz",
"""<p>Een woonkamer heeft 55 m² muur. Een schilder rekent €10 tot €16 per m², inclusief verf en btw. Dat is €550 tot €880. Door de structuur kun je rekenen op de bovenkant. Is de muur nog kaal, dan komt er €2 tot €4 per m² bij voor de voorstrijk: €110 tot €220.</p>"""),
],
"stappen": [
("Maak de muur schoon", "Haal stof uit de putjes met een zachte borstel of de stofzuiger. Ontvet plekken bij schakelaars en in de keuken."),
("Dek af", "Plak plinten en kozijnen af en leg folie op de vloer. Verf op een korrel spat meer."),
("Repareer gaten", "Vul gaten met een reparatiemiddel met structuur, zodat de plek niet opvalt."),
("Zet voorstrijk als dat nodig is", "Gebruik een blokkwast, dan komt de voorstrijk ook in de putjes. Laat goed drogen."),
("Verf de randen", "Doe hoeken en randen eerst met de kwast, steeds een stukje tegelijk."),
("Rol twee lagen", "Werk nat in nat met een langharige roller. Wacht met de tweede laag tot de eerste droog is."),
],
"kosten": ["schilderen-per-m2", "latex-spuiten"],
"dienst": "binnenschilderwerk",
"faq": [
("Kun je spachtelputz overschilderen?", "Ja. Als de laag goed vastzit en schoon is, kun je er muurverf overheen zetten. Zuigt of poedert de muur, zet dan eerst een voorstrijk."),
("Welke roller is het best voor spachtelputz?", "Een langharige roller. Neem ongeveer 18 mm voor een fijne korrel en tot 25 mm voor een grove korrel."),
("Hoeveel lagen verf heeft spachtelputz nodig?", "Meestal twee. Bij een grote kleurverandering of een grove korrel kan een derde laag nodig zijn."),
("Verdwijnt de structuur door verf?", "Bij een heel fijne korrel wordt de muur wat vlakker. Een grove korrel blijft zichtbaar. Wil je een gladde muur, dan heb je een stukadoor nodig."),
("Wat kost spachtelputz laten verven?", "€10 tot €16 per m² muur, inclusief verf en btw. Door de structuur zit je vaak aan de bovenkant."),
],
"bronnen": [SLIMSTER_SPACHTEL],
"gerelateerd": ["nieuw-stucwerk-schilderen", "latex-of-muurverf", "plafond-schilderen-zonder-strepen"],
"extra_links": [("/verfcalculator/", "Verfcalculator: hoeveel verf heb je nodig?")],
},
# ---------------------------------------------------------------------------
{
"slug": "garagedeur-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Garagedeur verven: staal, aluminium en hout",
"seo_titel": "Garagedeur verven: stappen, primer en kosten",
"description": "Garagedeur verven? Zo pak je een stalen kanteldeur, sectionaaldeur of houten garagedeur aan. Welke primer, hoe je plakken voorkomt en wat het kost.",
"kort": "Welke primer bij staal, aluminium of hout hoort, en hoe je voorkomt dat de panelen vastplakken.",
"foto": "nieuwbouw-baksteen-grijze-garagedeuren-homeruskwartier-almere",
"intro": "Een garagedeur is vaak het grootste vlak aan de voorkant van je huis. Is hij dof of verkleurd, dan ziet de hele gevel er moe uit. Verven is meestal veel goedkoper dan een nieuwe deur. Het werk hangt af van het materiaal: staal, aluminium of hout.",
"kort_antwoord": "Ja, je kunt een garagedeur verven. Maak hem schoon, ontvet en schuur hem dof. Op kaal staal of aluminium zet je een primer voor metaal, op kaal hout een grondverf voor buiten. Daarna volgen twee dunne lagen buitenlak. Werk bij een sectionaaldeur paneel voor paneel en laat de verf goed drogen voor je hem sluit. Een houten garagedeur laten schilderen kost €250 tot €600.",
"secties": [
("Welke garagedeur heb je?",
"""<div class="tablewrap"><table>
<thead><tr><th>Soort deur</th><th>Eerste laag</th><th>Let op</th></tr></thead>
<tbody>
<tr><td><strong>Stalen kanteldeur</strong></td><td>Primer voor metaal op kale plekken</td><td>Roest eerst wegschuren</td></tr>
<tr><td><strong>Sectionaaldeur</strong></td><td>Hechtprimer voor gelakt metaal</td><td>Panelen kunnen aan elkaar plakken</td></tr>
<tr><td><strong>Aluminium deur</strong></td><td>Primer voor aluminium</td><td>Glad oppervlak, goed opschuren</td></tr>
<tr><td><strong>Houten deur</strong></td><td>Grondverf voor buiten</td><td>Onderkant is het kwetsbaarst</td></tr>
</tbody></table></div>
<p>Weet je niet welk metaal het is? Houd er een magneet tegen. Blijft hij hangen, dan is het staal.</p>"""),
("Stalen kanteldeur verven",
"""<p>Een stalen deur gaat lang mee, tot de lak beschadigt. Op kale plekken komt roest. Schuur die weg tot je blank metaal ziet en zet er meteen primer op. Een kanteldeur heeft vaak staande ribbels. Verf die van boven naar beneden, een paar banen tegelijk. Zo zie je geen aanzet.</p>"""),
("Sectionaaldeur verven",
"""<p>Een sectionaaldeur bestaat uit liggende panelen. Verf ze één voor één met een korte lakroller van vilt. Zet de deur half open om bij de randen tussen de panelen te komen.</p>
<p>Verf die nog niet droog is, plakt. Sluit je de deur te vroeg, dan trek je de lak los. Gamma raadt aan om zo nodig tape tussen de panelen te plakken. Verf de rubbers, de rails en de scharnieren niet mee. Haal bij een elektrische deur eerst de stekker eruit.</p>
<p><strong>Let op bij donkere kleuren.</strong> Een geïsoleerde stalen deur kan in de zon flink heet worden en dan krom trekken. Vraag de fabrikant welke kleuren kunnen, en of je garantie blijft gelden na verven.</p>"""),
("Houten garagedeur verven",
"""<p>Hout werkt en neemt vocht op. Prik met een schroevendraaier in de onderkant en de hoeken. Is het hout zacht, dan moet je dat eerst herstellen; zie <a href="/kennisbank/houtrot-herkennen-en-herstellen/">houtrot herkennen</a>. Schuur losse verf weg, zet grondverf op kaal hout en lak twee keer. Vergeet de onderkant niet: daar trekt het meeste water in.</p>"""),
("Welke kleur past bij je garagedeur?",
"""<p>Wil je dat de deur niet opvalt, kies dan een kleur die op de gevel lijkt. Wil je rust, neem dan dezelfde kleur als de voordeur of de kozijnen. In de <a href="/tools/gevelkleur/">gevelkleur-tool</a> zie je hoe dat staat. Woon je in een rij met gelijke garagedeuren, vraag dan na of er afspraken over de kleur zijn.</p>"""),
("Wat kost een garagedeur laten verven?",
"""<p>Voor een houten garagedeur rekenen we €250 tot €600. Dat is onze eigen inschatting, als onderdeel van het buitenschilderwerk. Voor een stalen of aluminium deur verschilt het per deur. Vraag daar een prijs op maat voor. Meer over spuiten staat bij <a href="/kosten/deuren-spuiten/">deuren laten spuiten</a>.</p>
<p>Laat je de voordeur of kozijnen ook doen? Vraag dan één offerte voor alles. De schilder hoeft dan maar één keer te komen.</p>"""),
],
"stappen": [
("Kies een droge dag", "Verf niet in de volle zon of bij regen. Houd de minimumtemperatuur op het blik aan."),
("Maak schoon en ontvet", "Gebruik water met verfreiniger en spoel na. Laat de deur goed drogen."),
("Schuur de deur dof", "Schuur roest en losse verf helemaal weg. Maak alles stofvrij."),
("Plak af", "Dek rubbers, sloten, rails en de grond af."),
("Zet de juiste primer", "Primer voor metaal op kaal staal of aluminium, grondverf op kaal hout."),
("Lak twee dunne lagen", "Werk per paneel of per baan. Schuur licht tussen de lagen."),
("Laat drogen voor je sluit", "Houd de deur open zolang het blik aangeeft, zodat de randen niet vastplakken."),
],
"kosten": ["deuren-spuiten"],
"dienst": "buitenschilderwerk",
"faq": [
("Kun je een stalen garagedeur verven?", "Ja. Schuur roest weg, ontvet de deur en zet een primer voor metaal op kale plekken. Daarna twee dunne lagen buitenlak."),
("Welke verf gebruik je voor een garagedeur?", "Buitenlak die geschikt is voor het materiaal. Op metaal een lak met primer voor metaal, op hout een buitenlak die kan meewerken met het hout."),
("Hoe voorkom je dat een sectionaaldeur vastplakt?", "Laat de verf goed drogen voor je de deur sluit. Plak zo nodig tape tussen de panelen en gebruik geen dikke lagen."),
("Kun je een garagedeur beter rollen of spuiten?", "Spuiten geeft de gladste laag, maar je moet veel afdekken. Met een korte lakroller krijg je op panelen en ribbels ook een net resultaat."),
("Wat kost een garagedeur laten schilderen?", "Een houten garagedeur kost €250 tot €600. Voor staal of aluminium vraag je een prijs op maat."),
],
"bronnen": [GAMMA_GARAGE, WERKSPOT_METAAL],
"gerelateerd": ["voordeur-schilderen", "grondverf-of-voorlak", "welke-verf-voor-kozijnen"],
"extra_links": [("/gids/wanneer-buiten-schilderen/", "Wanneer kun je buiten schilderen?")],
},
# ---------------------------------------------------------------------------
{
"slug": "betonlook-verf",
"groep": "Verf kiezen",
"titel": "Betonlook verf: zo geef je een muur de look van beton",
"seo_titel": "Betonlook verf: stappenplan, badkamer en kosten",
"description": "Betonlook verf op de muur? Lees hoe je het aanbrengt, of het in de badkamer kan en wat het verschil is met beton ciré. Met stappenplan en kosten per m².",
"kort": "Zo breng je het aan, waar het kan en wat het verschil is met beton ciré.",
"foto": "kwast-tegen-lichte-muur",
"intro": "Een betonnen muur geeft een kamer een stoere, rustige uitstraling. Echt beton is zwaar en duur. Met betonlook verf krijg je een muur die erop lijkt, zonder grote verbouwing. Hoe echt het oogt, hangt vooral af van hoe je het aanbrengt. Hier lees je hoe dat werkt en wanneer je beter iets anders kiest.",
"kort_antwoord": "Betonlook verf is een decoratieve muurverf die je met een kwast of spaan onregelmatig aanbrengt, meestal in twee lagen over een primer. Het is geschikt voor droge muren, bijvoorbeeld in de woonkamer of slaapkamer. Gewone betonlook verf is niet waterdicht en niet krasvast. Voor een badkamer heb je een speciale coating nodig, of beton ciré.",
"secties": [
("Betonlook verf of beton ciré: wat is het verschil?",
"""<div class="tablewrap"><table>
<thead><tr><th></th><th>Betonlook verf</th><th>Beton ciré</th></tr></thead>
<tbody>
<tr><td><strong>Wat is het?</strong></td><td>Verf met een betoneffect</td><td>Dunne stuclaag van cement en kunsthars</td></tr>
<tr><td><strong>Wie doet het?</strong></td><td>Schilder of zelf</td><td>Meestal een stukadoor</td></tr>
<tr><td><strong>Hoe echt oogt het?</strong></td><td>Goed, vooral van een afstand</td><td>Het meest als beton</td></tr>
<tr><td><strong>Badkamer</strong></td><td>Alleen met speciale coating</td><td>Ja, met waterdichte afwerking</td></tr>
<tr><td><strong>Prijs</strong></td><td>Een stuk lager</td><td>€90 – €110 per m² muur (Slimster)</td></tr>
</tbody></table></div>"""),
("Betonlook verf of kalkverf?",
"""<p>Beide geven een muur met lichte en donkere plekken. Kalkverf is zachter en matter, met een wolkig effect. Betonlook verf is grover en lijkt meer op steen. Kies kalkverf voor een warme, rustige kamer en betonlook voor een stoere muur. Alles over kalkverf lees je bij <a href="/kennisbank/kalkverf-of-krijtverf/">kalkverf of krijtverf</a>.</p>"""),
("Waar kun je het gebruiken?",
"""<ul>
<li><strong>Woonkamer of slaapkamer.</strong> Eén muur is vaak genoeg, bijvoorbeeld achter de bank of het bed.</li>
<li><strong>Hal en trapgat.</strong> Dat kan, maar daar stoot je vaker tegen de muur. Werk af met een matte beschermlaag.</li>
<li><strong>Keuken.</strong> Achter de kookplaat heb je een laag nodig die je goed kunt schoonmaken.</li>
<li><strong>Badkamer.</strong> Niet met gewone betonlook verf. Je hebt een coating van twee componenten nodig. Die is lastiger aan te brengen.</li>
</ul>
<p>Wil je tegels een andere look geven? Lees dan eerst <a href="/kennisbank/tegels-verven/">tegels verven</a>.</p>"""),
("De muur voorbereiden",
"""<p>De muur hoeft niet perfect te zijn, want het effect is onregelmatig. Maar gaten, naden en korrels blijven wel zichtbaar. Vul ze en schuur de muur vlak. Hoe dat moet, staat bij <a href="/kennisbank/muur-plamuren/">muur plamuren</a>. Zet daarna de primer die bij de verf hoort. Gebruik primer en verf van hetzelfde merk, dan weet je dat ze bij elkaar passen.</p>"""),
("Zo krijg je het echte betoneffect",
"""<p>Het geheim zit in de beweging. Werk met korte, gekruiste streken in alle richtingen. Verdeel de verf niet netjes, maar laat dikke en dunne plekken staan. Doe een stap terug en kijk na elke vierkante meter. Werk de hele muur in één keer af, want een pauze zie je later als een rand.</p>
<p>Oefen eerst op een stuk gipsplaat of karton. Na twee proefjes heb je het gevoel te pakken.</p>"""),
("Welke kleur betonlook kies je?",
"""<p>Grijs is de bekendste kleur. Een warm grijs past goed bij hout en een houten vloer. Een koel grijs past bij wit en zwart, maar kan kil zijn in een kamer op het noorden. Kijk bij <a href="/kleuradvies/lichtval/">kleur en lichtval</a> wat bij jouw kamer past. Laat de andere muren licht, anders wordt de kamer snel donker.</p>"""),
("Wat kost betonlook laten schilderen?",
"""<p>Het kost meer dan een gewone muur, omdat het handwerk is. Voor gewoon muren schilderen rekenen we €10 tot €16 per m². Voor betonlook hebben we geen eigen richtprijs. Slimster noemt een prijs vanaf €50, inclusief materiaal, arbeid en btw. Vraag om een prijs voor de hele muur en om een proefvlak. Schilders werken dit ieder op hun eigen manier uit.</p>"""),
("Er weer vanaf?",
"""<p>Je kunt betonlook verf later overschilderen. Schuur eerst de hoge plekken vlak, anders zie je de streken door de nieuwe verf. Zit er een beschermlaag op, schuur die dan mat en zet een hechtprimer. Daarna kan er gewone muurverf op.</p>"""),
],
"stappen": [
("Maak de muur vlak", "Vul gaten, schuur en maak de muur stofvrij."),
("Plak af", "Plak plinten, kozijnen en de hoeken van andere muren af."),
("Zet de primer", "Gebruik de primer die bij de verf hoort en laat hem drogen zoals op het blik staat."),
("Breng de eerste laag aan", "Werk met korte, gekruiste streken met een brede kwast of spaan."),
("Breng de tweede laag aan", "Maak hiermee het kleurverschil. Laat op sommige plekken de eerste laag zien."),
("Bescherm de muur", "Zet een matte vernis of lak als de muur vaak wordt aangeraakt of schoongemaakt."),
],
"kosten": ["schilderen-per-m2"],
"dienst": "binnenschilderwerk",
"faq": [
("Kun je betonlook verf in de badkamer gebruiken?", "Gewone betonlook verf niet, want die is niet waterdicht. Er zijn speciale coatings van twee componenten voor badkamers. Beton ciré met een waterdichte laag kan ook."),
("Wat is het verschil tussen betonlook verf en kalkverf?", "Kalkverf geeft een zacht, wolkig effect. Betonlook verf is grover en lijkt op een betonnen muur. Allebei breng je onregelmatig aan."),
("Is betonlook verf krasvast?", "Van zichzelf niet. Een matte vernis of lak beschermt de muur beter tegen stoten en schoonmaken."),
("Kun je betonlook verf zelf aanbrengen?", "Ja. Het is goed zelf te doen op een vlakke, droge muur. Oefen eerst op een plaat, want het effect zit in de manier van strijken."),
("Kun je betonlook verf over behang aanbrengen?", "Dat raden we af. Naden worden zichtbaar en het behang kan loslaten door het vocht in de verf. Haal het behang eerst weg."),
("Wat is het verschil tussen betonlook verf en beton ciré?", "Betonlook verf is verf. Beton ciré is een dunne stuclaag van cement en kunsthars. Beton ciré lijkt meer op echt beton, maar is een stuk duurder."),
],
"bronnen": [SLIMSTER_BETON, SLIMSTER_CIRE, WERKSPOT_BETON],
"gerelateerd": ["kalkverf-of-krijtverf", "muur-plamuren", "latex-of-muurverf"],
"extra_links": [("/kleuradvies/lichtval/", "Welke kleur past bij het licht in je kamer?")],
},
]
