# -*- coding: utf-8 -*-
"""Kennisbank ronde 9 (seo-uur, 14 december 2026, tweede set): zes nieuwe artikelen, zelfde formaat als ARTIKELEN.

Geen links naar proefpagina's of naar de op 14 december aangepaste kostenpagina's (meting januari 2027).
Cijfers van derden staan er alleen als de bron is nagelezen (14 december 2026). Bij een lege lijst "bronnen" is het
artikel eigen uitleg, zonder cijfers van anderen.
Prijzen van derden staan er altijd met naam bij; eigen prijzen komen uit kosten_data.py.
"""

TRUSTOO_DAK = ("Trustoo, Dakpannen coaten kosten", "https://trustoo.nl/kosten/dakdekker-kosten/dakpannen-coaten-kosten/")
HD_DAK = ("Homedeal, Dakpannen coaten", "https://www.homedeal.nl/dakbedekking/dakpannen-coaten/")


ARTIKELEN_RONDE9 = [
{
"slug": "muur-voorstrijken",
"groep": "Voorbereiden en uitvoeren",
"titel": "Muur voorstrijken: wanneer moet het en wanneer niet?",
"seo_titel": "Muur voorstrijken: wanneer nodig? Test en stappen",
"description": "Moet je een muur voorstrijken voor het verven? Doe de watertest, zie per ondergrond of het nodig is en lees het verschil tussen voorstrijk en primer.",
"kort": "Met een simpele watertest weet je of voorstrijk nodig is.",
"foto": "verfbak-kwasten-en-roller-zwartwit",
"intro": "Voorstrijk is de laag die je later niet meer ziet. Daarom wordt hij vaak overgeslagen. Soms kan dat best. Maar op een muur die sterk zuigt, krijg je zonder voorstrijk vlekken, of verf die later loslaat. Met een natte spons weet je het binnen een minuut.",
"kort_antwoord": "Strijk een muur voor als hij water snel opzuigt, poedert of kaal is, zoals nieuw stucwerk en gipsplaat. Op een muur met oude muurverf die vastzit en niet afgeeft, is het meestal niet nodig. Maak een plek nat met een spons: wordt die meteen donker en is het water snel weg, dan zuigt de muur en heb je voorstrijk nodig.",
"secties": [
("Wanneer is voorstrijken nodig?",
"""<div class="tablewrap"><table>
<thead><tr><th>Ondergrond</th><th>Voorstrijken?</th><th>Waarom</th></tr></thead>
<tbody>
<tr><td><strong>Nieuw stucwerk</strong></td><td>Ja, als het droog is</td><td>Zuigt sterk</td></tr>
<tr><td><strong>Gipsplaat</strong></td><td>Ja</td><td>Karton en naden zuigen verschillend</td></tr>
<tr><td><strong>Kaal beton of steen</strong></td><td>Meestal wel</td><td>Zuigt ongelijk en kan stoffen</td></tr>
<tr><td><strong>Muur met vaste muurverf</strong></td><td>Meestal niet</td><td>De oude laag is al dicht</td></tr>
<tr><td><strong>Gevulde gaten</strong></td><td>Alleen die plekken</td><td>Vulmiddel zuigt meer dan de rest</td></tr>
<tr><td><strong>Muur die afgeeft</strong></td><td>Eerst schoonmaken</td><td>Witkalk of losse verf moet eraf</td></tr>
<tr><td><strong>Gladde laklaag of tegels</strong></td><td>Geen voorstrijk</td><td>Hier heb je een hechtprimer nodig</td></tr>
</tbody></table></div>"""),
("Doe de watertest",
"""<p>Maak een plek van een hand groot nat met een spons. Kijk wat er gebeurt.</p>
<ul>
<li><strong>De plek wordt snel donker en het water is zo weg:</strong> de muur zuigt. Strijk hem voor.</li>
<li><strong>Het water blijft staan of loopt eraf:</strong> de muur is dicht. Voorstrijk heeft dan weinig zin.</li>
<li><strong>Je spons wordt wit:</strong> er zit waarschijnlijk oude saus of witkalk op. Die moet er eerst af.</li>
</ul>
<p>Test op een paar plekken. Een muur met reparaties zuigt niet overal hetzelfde. Wrijf ook met een droge hand over de muur. Heb je stof aan je vingers, dan poedert hij.</p>"""),
("Voorstrijk, diepgrond of primer?",
"""<p>De namen lopen door elkaar. Kijk daarom op het blik waar het voor is.</p>
<ul>
<li><strong>Voorstrijk</strong> maakt dat een muur overal evenveel zuigt. Het is dun en vaak doorzichtig of wit.</li>
<li><strong>Diepgrond</strong> trekt dieper in de muur en maakt losse korrels vast. Het is vooral voor kale muren die zuigen of poederen.</li>
<li><strong>Hechtprimer</strong> is juist voor gladde ondergronden waar verf slecht op pakt, zoals tegels of lak.</li>
<li><strong>Isolerende verf</strong> houdt vlekken tegen, bijvoorbeeld van nicotine of vocht. Zie <a href="/kennisbank/vlekken-overschilderen/">vlekken overschilderen</a>.</li>
</ul>"""),
("Wat gebeurt er als je het overslaat?",
"""<p>De muur trekt het water uit de verf voordat die goed kan hechten. Je ziet dan doffe plekken en banen, en je hebt meer verf nodig. In het ergste geval komt de verf mee als je later schilderstape lostrekt. Dat is lastig te herstellen, want alles wat los zit moet eraf.</p>"""),
("Hoe breng je voorstrijk aan?",
"""<p>Gebruik een blokkwast of een roller met een vacht. Werk van onder naar boven, dan heb je minder druipers. Breng niet te veel aan. Blijft er een glimmende laag op de muur staan, dan pakt de verf daar juist slecht op. Veeg plassen en druipers meteen weg.</p>
<p>Voorstrijk spettert flink, want het is zo dun als water. Dek de vloer en het glas goed af. Hoe lang het moet drogen, verschilt per product. Dat staat op het blik.</p>"""),
("Nieuw stucwerk: eerst laten drogen",
"""<p>Op nat stucwerk helpt voorstrijk niet. Het vocht moet er eerst uit. Hoe je ziet of het droog is, lees je bij <a href="/kennisbank/nieuw-stucwerk-schilderen/">nieuw stucwerk schilderen</a>. Vraag bij een offerte of voorstrijken in de prijs zit. Anders komt het er later als meerwerk bij.</p>"""),
],
"stappen": [
("Maak de muur schoon en droog", "Haal stof, vet en losse verf weg. Vul gaten en schuur ze glad."),
("Doe de watertest", "Maak op een paar plekken de muur nat en kijk hoe snel het water weg is."),
("Dek af", "Voorstrijk spettert. Dek vloer, plinten en glas af."),
("Breng dun aan", "Werk van onder naar boven met een blokkwast of vachtroller."),
("Veeg druipers weg", "Er mag geen glimmende laag blijven staan."),
("Laat drogen en verf", "Wacht de tijd op het blik af en breng dan de eerste laag muurverf aan."),
],
"kosten": [],
"dienst": "binnenschilderwerk",
"faq": [
("Moet je een muur altijd voorstrijken?", "Nee. Zit er muurverf op die vast is en niet afgeeft, dan kun je na schoonmaken meestal direct verven."),
("Kun je verdunde muurverf gebruiken als voorstrijk?", "Beter van niet. Verdunde verf bindt stof en zuiging minder goed dan een voorstrijk die ervoor is gemaakt."),
("Hoe lang moet voorstrijk drogen?", "Dat verschilt per product en hangt af van de temperatuur. Houd de tijd op het blik aan en verf niet op een muur die nog klam voelt."),
("Kun je te veel voorstrijk gebruiken?", "Ja. Blijft er een glanzende laag op de muur staan, dan hecht de verf slechter. Breng het dun aan."),
("Moet je gipsplaat voorstrijken?", "Ja. Het karton en de gevulde naden zuigen verschillend. Zonder voorstrijk zie je de naden vaak door de verf heen."),
],
"bronnen": [],
"gerelateerd": ["nieuw-stucwerk-schilderen", "muur-verven", "vlekken-overschilderen"],
"extra_links": [("/verfcalculator/", "Verfcalculator: hoeveel verf heb je nodig?")],
},
# ---------------------------------------------------------------------------
{
"slug": "muur-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Muur verven: zo krijg je een egale muur met strakke randen",
"seo_titel": "Muur verven zonder strepen: stappen en volgorde",
"description": "Zelf een muur verven? Lees in welke volgorde je werkt, hoe je strepen voorkomt, hoe je strakke randen krijgt en wat je doet bij een donkere kleur.",
"kort": "De juiste volgorde, strakke randen en geen strepen.",
"foto": "muur-verven-met-roller-zwartwit",
"intro": "Een muur verven kan bijna iedereen. Een muur verven zonder strepen, vlekken en rafelige randen is lastiger. Het verschil zit in de volgorde en in het tempo. Hier lees je hoe je een kamer aanpakt, van eerste stopcontact tot laatste strook tape.",
"kort_antwoord": "Maak de muur schoon, vul gaten en strijk zuigende plekken voor. Verf eerst de randen van een stuk muur met een kwast en rol het vlak daarna meteen, terwijl de rand nog nat is. Werk in vakken van ongeveer een vierkante meter, van het raam af, en stop pas in een hoek. Twee dunne lagen geven het mooiste resultaat.",
"secties": [
("In welke volgorde verf je een kamer?",
"""<ol>
<li>Eerst het plafond. Spetters op de muur maken dan niet uit.</li>
<li>Dan de muren, één voor één.</li>
<li>Als laatste het houtwerk, zoals plinten en deuren.</li>
</ol>
<p>Sommige schilders doen het houtwerk voor de muren. Dat kan ook, als de lak goed hard is voordat je er tape op plakt. Voor het plafond is een eigen aanpak nodig; die staat bij <a href="/kennisbank/plafond-schilderen-zonder-strepen/">plafond schilderen zonder strepen</a>.</p>"""),
("Zo voorkom je strepen",
"""<p>Strepen ontstaan als natte verf op een rand komt die al droogt. Daarom werk je door en maak je een muur in één keer af. Doe steeds een vak van ongeveer een vierkante meter.</p>
<ul>
<li>Neem genoeg verf op de roller. Een droge roller trekt strepen.</li>
<li>Duw niet hard. Laat de roller het werk doen.</li>
<li>Rol eerst op en neer, dan heen en weer, en strijk tot slot rustig van boven naar beneden uit.</li>
<li>Zet de verwarming laag en houd zon en tocht van de muur.</li>
<li>Ga niet terug naar een plek die al droogt. Wacht tot de hele laag droog is.</li>
</ul>"""),
("Strakke randen zonder doorlopen",
"""<p>Plak tape op de muur die al klaar en goed droog is. Druk de rand stevig aan met je nagel of een plamuurmes. Verf daarna eerst een dunne streep over de rand van de tape in de kleur die al op de muur zit. Die vult de kiertjes. Daarna zet je de nieuwe kleur erover. Trek de tape schuin weg als de verf nog een beetje nat is.</p>
<p>In een hoek met twee kleuren laat je de lichtste kleur een stukje doorlopen. De donkere kleur dekt die makkelijker af.</p>"""),
("Een donkere of felle kleur",
"""<p>Donkere en felle kleuren dekken vaak minder goed dan je denkt, vooral rood, geel en diepblauw. Reken op een extra laag. Een grondlaag in een grijze of bijpassende tint helpt. Ga je van donker naar wit, gebruik dan eerst een goed dekkende witte verf.</p>
<p>Koop alle verf in één keer. Heb je meer blikken van dezelfde mengkleur, giet ze dan bij elkaar in een emmer en roer goed. Zo zie je geen verschil halverwege. Hoeveel je nodig hebt, reken je uit met de <a href="/verfcalculator/">verfcalculator</a>.</p>"""),
("Eerst kijken wat er op de muur zit",
"""<p>Op behang, spachtelputz of structuur werkt het anders. Kijk dan bij <a href="/kennisbank/behang-verven/">behang verven</a> of <a href="/kennisbank/spachtelputz-verven/">spachtelputz verven</a>. Kale muren en nieuwe reparaties moet je meestal eerst <a href="/kennisbank/muur-voorstrijken/">voorstrijken</a>. Zie je vochtplekken of schimmel, zoek dan eerst de oorzaak.</p>"""),
("Zelf doen of uitbesteden?",
"""<p>Eén rechte muur doe je goed zelf in een dag, met droogtijd ertussen. Een schilder is handig bij een hoog trapgat, veel reparaties of een heel huis. Voor muren rekenen we €10 tot €22 per m², met materiaal. Let in de offerte op wie de meubels verplaatst, hoeveel lagen erin zitten en of gaten vullen is inbegrepen.</p>"""),
],
"stappen": [
("Maak ruimte", "Haal alles van de muur, zet meubels in het midden en dek de vloer af. Zet de stroom uit als je afdekplaatjes losmaakt."),
("Bereid de muur voor", "Maak schoon, vul gaten, schuur glad en strijk zuigende plekken voor."),
("Plak af", "Plak plinten, kozijnen en de rand van het plafond af."),
("Verf de randen", "Doe met een kwast de rand van het stuk dat je daarna rolt."),
("Rol nat in nat", "Werk in vakken van een vierkante meter en stop pas in een hoek."),
("Zet de tweede laag", "Wacht de droogtijd op het blik af. Trek de tape los als de laatste laag nog iets nat is."),
],
"kosten": [],
"dienst": "binnenschilderwerk",
"faq": [
("Hoe verf je een muur zonder strepen?", "Werk door met genoeg verf op de roller en sluit steeds aan op een natte rand. Stop niet midden op de muur."),
("Hoeveel lagen verf heb je nodig op een muur?", "Meestal twee. Bij een grote kleurwissel of een felle kleur vaak drie. Bij dezelfde kleur kan één laag genoeg zijn."),
("Moet je eerst de randen verven of eerst het vlak?", "Eerst de randen, maar alleen van het stuk dat je daarna meteen rolt. Anders is de rand al droog en zie je een lijst om de muur."),
("Hoe lang moet je wachten tussen twee lagen?", "Zo lang als het blik aangeeft. In een koude of vochtige kamer duurt het langer."),
("Wanneer haal je schilderstape weg?", "Als de laatste laag nog een beetje nat is. Trek hem rustig en schuin los, dan scheurt de rand niet."),
],
"bronnen": [],
"gerelateerd": ["latex-of-muurverf", "muur-voorstrijken", "plafond-schilderen-zonder-strepen"],
"extra_links": [("/verfcalculator/", "Verfcalculator: hoeveel verf heb je nodig?")],
},
# ---------------------------------------------------------------------------
{
"slug": "kast-en-meubels-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Kast of meubels verven: per materiaal het juiste voorwerk",
"seo_titel": "Kast verven: hout, fineer of IKEA-kast, met stappen",
"description": "Een kast of meubel verven? Zie per materiaal wat je moet doen: massief hout, fineer, folie of gladde melamine. Met primer, stappen en droogtijd.",
"kort": "Eerst weten of het hout, fineer of folie is. Dan de juiste primer.",
"foto": "hout-spuiten-met-verfpistool-werkplaats",
"intro": "Een oude kast in een nieuwe kleur is een leuke klus voor een weekend. Of het lang mooi blijft, hangt af van wat er onder de oude laag zit. Op massief hout pakt verf goed. Op een gladde kast van folie of melamine krab je het er zo weer af, als je het voorwerk overslaat.",
"kort_antwoord": "Maak de kast vetvrij, schuur hem licht op en gebruik een primer die bij het materiaal past. Op fineer en folie schuur je heel voorzichtig, want de laag is dun. Lak daarna twee dunne lagen. Zonder schuren kan met een goede hechtprimer, maar met licht schuren blijft de verf beter zitten.",
"secties": [
("Van welk materiaal is je kast?",
"""<div class="tablewrap"><table>
<thead><tr><th>Materiaal</th><th>Herkennen</th><th>Voorwerk</th></tr></thead>
<tbody>
<tr><td><strong>Massief hout</strong></td><td>Nerf loopt door over de kopse kant</td><td>Schuren, grondverf voor hout</td></tr>
<tr><td><strong>Fineer (echt hout)</strong></td><td>Dunne houtlaag op plaat, naad bij de rand</td><td>Licht schuren, niet op de randen</td></tr>
<tr><td><strong>Folie</strong></td><td>Patroon herhaalt zich, randen kunnen krullen</td><td>Alleen opruwen met een schuurpad, hechtprimer</td></tr>
<tr><td><strong>Melamine (veel zelfbouwkasten)</strong></td><td>Hard, glad en koel</td><td>Opruwen, hechtprimer voor kunststof</td></tr>
<tr><td><strong>MDF</strong></td><td>Geen nerf, ruwe zaagkant</td><td>Zie <a href="/kennisbank/mdf-en-plinten-verven/">MDF verven</a></td></tr>
</tbody></table></div>
<p>Laat folie los of zit er een bobbel in? Haal het loszittende deel dan eerst weg. Verf plakt het niet vast.</p>"""),
("Kan het zonder schuren?",
"""<p>Het kan, met een goede hechtprimer. Toch raden we schuren aan, omdat de verf dan beter blijft zitten. Licht schuren is geen zwaar werk. Je hoeft de oude laag er niet af te halen, alleen dof te maken.</p>
<p>Schoonmaken kun je nooit overslaan. Meubelwas en vet van handen zie je niet, maar verf pakt er niet op.</p>"""),
("Oude kast van grenen of eiken",
"""<p>Bij grenen kunnen knoesten later geel door de verf komen. Zet daar eerst een isolerende primer op. Eiken en andere donkere houtsoorten kunnen ook verkleuren, vooral onder witte verf op waterbasis. Verf eerst een stukje aan de binnenkant en kijk een paar dagen of er iets doorkomt.</p>
<p>Zit er boenwas op, dan moet die er helemaal af. Is het een oud of waardevol stuk, vraag dan eerst een meubelmaker om raad. Na verven is het origineel niet makkelijk terug te halen.</p>"""),
("Welke verf voor meubels?",
"""<p>Een kast krijgt stoten en vingers. Kies daarom een binnenlak die tegen gebruik kan, geen muurverf. Zijdeglans is makkelijk schoon te houden, mat oogt rustiger; zie <a href="/kennisbank/hoogglans-zijdeglans-of-mat/">hoogglans, zijdeglans of mat</a>. Op een tafelblad of stoel is een extra blanke laklaag slim. Meubels voor een baby of klein kind? Zoek dan verf waarop staat dat die geschikt is voor speelgoed.</p>"""),
("Deurtjes, laden en scharnieren",
"""<p>Haal deuren, laden en grepen eraf en nummer ze. Leg de deuren plat, dan krijg je minder druipers. Verf de randen dun. Een dikke laag op de rand zorgt dat een la gaat klemmen of dat deuren aan elkaar plakken. Wacht met terugzetten tot de lak echt hard is, ook al voelt hij al droog.</p>"""),
("Zelf rollen of laten spuiten?",
"""<p>Met een korte lakroller krijg je een heel fijn korreltje in de verf. Wil je het zo glad als uit de winkel, dan is spuiten beter. Dat loont vooral bij een grote kastenwand of een inbouwkast. Hoe dat gaat, lees je bij <a href="/schilderwerk/spuitwerk/">spuitwerk</a>. Voor één klein kastje is laten spuiten vaak duurder dan het kastje waard is.</p>"""),
],
"stappen": [
("Haal alles los", "Verwijder deuren, laden en grepen. Nummer wat bij elkaar hoort."),
("Ontvet", "Maak alles schoon met verfreiniger en spoel na."),
("Maak dof", "Schuur licht. Gebruik op folie een schuurpad in plaats van schuurpapier."),
("Zet primer", "Kies een primer voor hout, of een hechtprimer voor gladde platen."),
("Lak twee dunne lagen", "Doe eerst de randen en dan het vlak. Schuur heel licht tussendoor."),
("Laat uitharden", "Zet deuren pas terug als de lak hard is. Zet de eerste dagen niets zwaars op de planken."),
],
"kosten": [],
"faq": [
("Kun je een kast verven zonder te schuren?", "Ja, met een goede hechtprimer en een vetvrije kast. Met licht schuren houdt de verf wel beter."),
("Kun je een IKEA-kast verven?", "Vaak wel. Veel van die kasten hebben folie of melamine. Ruw het op, gebruik een hechtprimer en probeer het eerst op een plek die je niet ziet."),
("Welke verf gebruik je voor een houten kast?", "Een binnenlak op een grondverf voor hout. Muurverf is te zacht en krijgt snel krassen."),
("Hoe voorkom je gele vlekken op een grenen kast?", "Zet een isolerende primer op de knoesten voordat je de kast verft."),
("Hoe lang moet een geverfde kast drogen?", "Dat verschilt per verf. Droog aanvoelen is nog niet hard. Kijk op het blik wanneer de lak is uitgehard en zet dan pas spullen terug."),
],
"bronnen": [],
"gerelateerd": ["mdf-en-plinten-verven", "hoogglans-zijdeglans-of-mat", "grondverf-of-voorlak"],
"extra_links": [("/kleuradvies/kleurcombinaties/", "Kleuren die goed samengaan")],
},
# ---------------------------------------------------------------------------
{
"slug": "dakpannen-coaten",
"groep": "Schade en onderhoud",
"titel": "Dakpannen coaten of verven: wanneer heeft het zin?",
"seo_titel": "Dakpannen coaten of verven: zinvol? Kosten en nadelen",
"description": "Dakpannen coaten: wat kost het per m², wanneer heeft het zin en wanneer niet? Met prijzen van twee bronnen, nadelen en vragen om vooraf te stellen.",
"kort": "Een nieuwe kleur, maar geen reparatie. Met prijzen van twee bronnen.",
"foto": "jaren30-rij-woningen-oranje-daken-hilversum",
"intro": "Oude dakpannen worden dof en groen. Dan belt er soms iemand aan die het dak wil coaten. Je dak ziet er daarna weer nieuw uit. Maar een coating maakt een slecht dak niet goed. Kijk dus eerst of je het nodig hebt.",
"kort_antwoord": "Dakpannen coaten is vooral iets voor de kleur. Het kan zinvol zijn als de pannen nog heel zijn en alleen verkleurd. Een coating herstelt geen kapotte pannen en geen lek. Reinigen en coaten samen kost volgens twee vergelijkingssites tussen €20 en €45 per m². Dit is werk voor een dakbedrijf, niet voor een gewone schilder.",
"secties": [
("Wanneer heeft coaten zin?",
"""<div class="tablewrap"><table>
<thead><tr><th>Situatie</th><th>Coaten?</th><th>Wat dan?</th></tr></thead>
<tbody>
<tr><td><strong>Pannen zijn heel, maar dof</strong></td><td>Kan</td><td>Alleen als je de kleur belangrijk vindt</td></tr>
<tr><td><strong>Mos en groene aanslag</strong></td><td>Niet nodig</td><td>Vraag eerst wat reinigen kost</td></tr>
<tr><td><strong>Kleur is nog mooi</strong></td><td>Niet nodig</td><td>Impregneren of niets doen</td></tr>
<tr><td><strong>Pannen zijn gebarsten of brokkelen</strong></td><td>Nee</td><td>Pannen vervangen</td></tr>
<tr><td><strong>Het lekt</strong></td><td>Nee</td><td>Eerst de oorzaak laten zoeken</td></tr>
<tr><td><strong>Dak wordt binnenkort vervangen of geïsoleerd</strong></td><td>Nee</td><td>Bewaar het geld voor het nieuwe dak</td></tr>
</tbody></table></div>"""),
("Wat kost het per m²?",
"""<p>Dit zijn geen prijzen van ons. Zo staan ze in december 2026 bij twee vergelijkingssites:</p>
<div class="tablewrap"><table>
<thead><tr><th>Bron</th><th>Reinigen en coaten samen</th></tr></thead>
<tbody>
<tr><td>Trustoo</td><td>€20 tot €40 per m²</td></tr>
<tr><td>Homedeal</td><td>€30 tot €45 per m²</td></tr>
</tbody></table></div>
<p>Impregneren zonder kleur is goedkoper: Homedeal noemt €15 tot €30 per m². Vraag bij elke offerte of de steiger of hoogwerker erin zit.</p>"""),
("Beton of keramiek: dat maakt uit",
"""<p><strong>Betonpannen</strong> verliezen met de jaren hun kleur en worden ruwer. Daar wordt coaten het meest voor gebruikt. <strong>Keramische pannen</strong> zijn van gebakken klei. De kleur zit in de klei of in een gladde glazuurlaag. Op geglazuurde pannen hecht een coating slecht, en nodig is het zelden.</p>
<p>Weet je niet wat je hebt? Kijk of er een reservepan in de schuur ligt. Op de onderkant staat vaak een merk of soort.</p>"""),
("Nadelen om te kennen",
"""<ul>
<li>Je zit aan onderhoud vast. Trustoo noemt 10 tot 15 jaar voor een coating.</li>
<li>Laat de coating los, dan ziet het dak er slechter uit dan ervoor.</li>
<li>Niet elke dakpan is geschikt.</li>
<li>Bij het reinigen met hoge druk kan water onder de pannen komen.</li>
<li>Heb je een rijtjeshuis, dan valt jouw dak op naast dat van de buren.</li>
</ul>
<p>Een nieuwe kleur kan onder regels van de gemeente vallen, zeker bij een monument of beschermd gezicht. Vraag dat na voor je tekent.</p>"""),
("Iemand belt aan over je dak",
"""<p>Dakbedrijven gaan soms langs de deuren. Dat hoeft niet verkeerd te zijn, maar teken nooit meteen. Laat je niet opjagen met een korting die alleen vandaag geldt. Vraag foto's van de schade en laat een tweede bedrijf kijken. Waar je verder op let, staat bij <a href="/kennisbank/goede-offerte-schilderwerk/">een goede offerte</a>; dat geldt ook voor dakwerk.</p>"""),
("Wat doet een schilder wel aan je dak?",
"""<p>Een schilder doet het houtwerk: <a href="/kosten/boeidelen-schilderen/">boeidelen</a>, dakgoten van hout, windveren en dakkapellen. Komt er toch een steiger voor het dak, vraag dan of de schilder die ook mag gebruiken. Dan betaal je de steiger maar één keer.</p>"""),
],
"stappen": [
("Kijk of de pannen heel zijn", "Bekijk het dak vanaf de grond met een verrekijker. Ga er niet zelf op."),
("Zoek uit welke pan het is", "Kijk naar de onderkant van een reservepan."),
("Vraag eerst een prijs voor reinigen", "Soms is dat al genoeg."),
("Vergelijk drie offertes", "Let op steiger, reinigen, aantal lagen en garantie."),
("Vraag naar oud werk", "Laat je een dak zien dat minstens vijf jaar geleden is gecoat."),
],
"howto_naam": "Beslissen of je dakpannen laat coaten",
"kosten": [],
"faq": [
("Is dakpannen coaten zinvol?", "Alleen als de pannen nog goed zijn en je de kleur wilt opfrissen. Voor een lek of kapotte pannen helpt het niet."),
("Wat kost dakpannen coaten?", "Trustoo noemt €20 tot €40 en Homedeal €30 tot €45 per m² voor reinigen en coaten. Kijk of de steiger erin zit."),
("Hoe lang gaat een dakcoating mee?", "Trustoo noemt 10 tot 15 jaar. Dat hangt af van de pan, het voorwerk en de kant van het dak."),
("Kun je dakpannen zelf verven?", "Dat raden we af. Werken op een dak is gevaarlijk, en gewone verf laat op dakpannen snel los."),
("Doen schilders ook dakpannen?", "Meestal niet. Dit is werk voor een dakbedrijf. Een schilder doet wel de boeidelen, dakkapel en houten goot."),
],
"bronnen": [TRUSTOO_DAK, HD_DAK],
"gerelateerd": ["hoe-vaak-buitenschilderwerk", "goede-offerte-schilderwerk", "schilderwerk-vve"],
"extra_links": [("/kosten/boeidelen-schilderen/", "Boeidelen laten schilderen: kosten")],
},
# ---------------------------------------------------------------------------
{
"slug": "lambrisering-en-schroten-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Lambrisering en schroten verven: van donker hout naar licht",
"seo_titel": "Lambrisering of schroten verven: zo lukt het",
"description": "Bruine schroten of een houten lambrisering wit verven? Lees hoe je gele vlekken voorkomt, de naden strak krijgt en of een geverfde lambrisering ook kan.",
"kort": "Zo voorkom je gele vlekken en lelijke naden. En zo verf je een nep-lambrisering.",
"foto": "interieur-kamer-en-suite-witte-deuren-leiden",
"intro": "Veel huizen uit de jaren 70 en 80 hebben schroten aan het plafond of hout tegen de muur. Slopen geeft troep, en je weet niet wat erachter zit. Verven is dan een goede keuze. Wit of een zachte kleur maakt de kamer meteen lichter.",
"kort_antwoord": "Ontvet het hout, schuur het dof en gebruik een isolerende primer, zodat harsvlekken en oude lak niet doorkomen. Verf eerst de groeven met een kwast en rol dan de vlakken. Lak twee dunne lagen. Zit er kunststof op de schroten, gebruik dan een hechtprimer.",
"secties": [
("Hout, kunststof of MDF?",
"""<div class="tablewrap"><table>
<thead><tr><th>Soort</th><th>Voorwerk</th><th>Let op</th></tr></thead>
<tbody>
<tr><td><strong>Blank of gelakt hout</strong></td><td>Ontvetten, schuren, isolerende primer</td><td>Knoesten worden later geel</td></tr>
<tr><td><strong>Schroten met folie of kunststof</strong></td><td>Ontvetten, opruwen, hechtprimer</td><td>Niet door de laag schuren</td></tr>
<tr><td><strong>MDF-panelen</strong></td><td>Primer voor MDF</td><td>Zaagkanten zuigen, zie <a href="/kennisbank/mdf-en-plinten-verven/">MDF verven</a></td></tr>
<tr><td><strong>Al geverfd</strong></td><td>Schoonmaken, dof schuren</td><td>Losse verf eerst weghalen</td></tr>
</tbody></table></div>"""),
("Waarom wordt wit zo vaak geel?",
"""<p>In naaldhout zit hars, vooral in de knoesten. Daar komt bij dat oude schroten vaak jaren sigarettenrook en keukenvet hebben opgenomen. Water in de verf maakt dat los en trekt het naar boven. Gewone witte verf houdt dat niet tegen. Een isolerende primer wel. Twijfel je? Verf een klein stuk en wacht een week.</p>"""),
("De groeven: kitten of laten zitten?",
"""<p>Wil je de lijnen van de schroten houden, verf de groeven dan met een smalle kwast voordat je gaat rollen. Veeg dikke klodders meteen uit.</p>
<p>Alles dichtkitten voor een glad vlak lijkt slim, maar werkt meestal niet. Het hout beweegt, en dan scheuren de naden. Wil je echt glad, dan is een dunne gipsplaat eroverheen beter. Kieren langs de muur en het plafond kit je wel; lees eerst <a href="/kennisbank/kit-overschilderen/">kit overschilderen</a>.</p>"""),
("Een lambrisering die je alleen verft",
"""<p>Je hebt geen hout nodig voor het effect. Verf de onderkant van de muur in een andere kleur. Kies een hoogte die past bij je vensterbank en stopcontacten, zodat de lijn daar niet net langs loopt. Teken de lijn met een waterpas, want een vloer is zelden helemaal recht.</p>
<p>Plak tape boven de lijn. Verf eerst een dun streepje over de taperand in de kleur van de bovenste muur. Dan kan de nieuwe kleur er niet onder lopen. In een gang is dit ook praktisch: onderaan kun je een verf nemen die je goed kunt schoonmaken.</p>"""),
("Welke kleur en glans?",
"""<p>Wit geeft de meeste rust bij een schrotenplafond. Voor een lambrisering staat een donkere of warme tint onderaan vaak mooi. Kies zijdeglans als er veel tegenaan wordt geleund, en mat voor een plafond. Voorbeelden vind je bij <a href="/kleuradvies/keuken-en-hal/">kleuren voor keuken en hal</a>.</p>"""),
("Wat rekent een schilder?",
"""<p>Schroten kosten meer tijd dan een gladde muur, omdat elke groef apart moet. Een prijs per m² voor gewoon muurwerk klopt hier dus niet. Vraag een prijs voor het hele vlak, met ontvetten en isolerende primer erbij. Een schilder rekent vaak €45 tot €65 per uur, zonder btw.</p>"""),
],
"stappen": [
("Ontvet", "Maak alles schoon, ook de groeven. Spoel na en laat drogen."),
("Schuur dof", "Schuur met de nerf mee en zuig het stof uit de groeven."),
("Isoleer", "Zet een isolerende primer op, met extra aandacht voor knoesten."),
("Kit de randen", "Alleen langs muur en plafond, met overschilderbare kit."),
("Verf groeven en vlakken", "Eerst de groeven met een kwast, dan het vlak met een korte roller."),
("Zet de tweede laag", "Schuur heel licht, maak stofvrij en lak nog een keer."),
],
"kosten": ["schilder-uurtarief"],
"dienst": "binnenschilderwerk",
"faq": [
("Kun je schroten verven zonder schuren?", "Liever niet. Oude lak is glad. Schuur licht, of gebruik op kunststof een hechtprimer en ruw het eerst wat op."),
("Welke verf gebruik je voor schroten?", "Een isolerende primer met daarover binnenlak. Voor een plafond neem je mat, voor een wand zijdeglans."),
("Hoe hoog maak je een geverfde lambrisering?", "Daar is geen vaste maat voor. Plak eerst een strook tape op de muur en kijk of de hoogte klopt met stopcontacten, vensterbanken en de rugleuning van stoelen."),
("Waarom komen er gele vlekken door de witte verf?", "Dat is hars, nicotine of oude lak die door water in de verf loskomt. Een isolerende primer houdt dat tegen."),
("Kun je schroten gladmaken en dan verven?", "Met kit of vulmiddel scheurt het vaak weer open, omdat hout beweegt. Een gipsplaat eroverheen is dan een betere oplossing."),
],
"bronnen": [],
"gerelateerd": ["vlekken-overschilderen", "kit-overschilderen", "grondverf-of-voorlak"],
"extra_links": [("/kleuradvies/keuken-en-hal/", "Kleuren voor keuken en hal")],
},
# ---------------------------------------------------------------------------
{
"slug": "verfvlekken-verwijderen",
"groep": "Schade en onderhoud",
"titel": "Verfvlekken verwijderen uit kleding, van glas en van de vloer",
"seo_titel": "Verf uit kleding, van glas of vloer halen: zo doe je dat",
"description": "Verf op je kleding, het raam of de vloer? Lees wat je doet bij natte en droge verf, het verschil tussen waterbasis en terpentine, en wat je beter laat.",
"kort": "Wat je doet bij natte en droge verf, per soort verf en per plek.",
"foto": "kwasten-van-natuurhaar",
"intro": "Eén keer niet opletten en er zit verf op je trui, het raam of de vloer. Hoe sneller je bent, hoe makkelijker het gaat. Kijk eerst welke verf het is. Dat bepaalt of je water nodig hebt of terpentine.",
"kort_antwoord": "Is de verf nog nat en op waterbasis, zoals muurverf? Spoel en dep dan meteen met water en was het daarna. Bij verf op terpentinebasis dep je met terpentine en was je pas als de vlek los is. Is de verf al droog, krab dan eerst zo veel mogelijk weg. Test elk middel op een plek die je niet ziet.",
"secties": [
("Eerst kijken: welke verf is het?",
"""<div class="tablewrap"><table>
<thead><tr><th>Op het blik staat</th><th>Natte vlek</th><th>Droge vlek</th></tr></thead>
<tbody>
<tr><td><strong>Waterbasis, acryl, latex</strong></td><td>Water, deppen, wassen</td><td>Krabben, weken in warm water met wasmiddel</td></tr>
<tr><td><strong>Terpentinebasis, alkyd</strong></td><td>Deppen met terpentine</td><td>Krabben, dan terpentine; lukt niet altijd</td></tr>
<tr><td><strong>Twee componenten</strong></td><td>Wat de fabrikant aangeeft</td><td>Meestal niet meer te verwijderen</td></tr>
</tbody></table></div>
<p>Is het blik weg? Kwasten die je met water kon uitspoelen, betekenen verf op waterbasis. Meer over het verschil staat bij <a href="/kennisbank/verf-op-waterbasis-of-terpentinebasis/">waterbasis of terpentinebasis</a>.</p>"""),
("Verf uit kleding halen",
"""<ol>
<li>Schep dikke verf eraf met een lepel. Wrijf niet, want dan duw je het in de stof.</li>
<li>Spoel verf op waterbasis van de achterkant uit met lauw water en dep met een oude doek.</li>
<li>Gebruik bij terpentinebasis een doek met wat terpentine. Leg een oude doek onder de stof.</li>
<li>Was het kledingstuk daarna volgens het label, apart van de rest.</li>
<li>Kijk of de vlek weg is voordat je het in de droger doet. Door warmte gaat hij er vaak niet meer uit.</li>
</ol>
<p>Laat stof waar terpentine op heeft gezeten eerst buiten uitdampen. Niet elke stof kan tegen zo'n middel. Wol, zijde en een dure jas breng je beter naar de stomerij.</p>"""),
("Verf van glas halen",
"""<p>Maak droge spetters nat met water en een drupje afwasmiddel. Schuif ze daarna los met een glaskrabber, die je plat houdt. Krab nooit op droog glas. Let op bij glas met een laagje of folie erop, want dat krast. Laat de rand verf op de kit zitten: die houdt water buiten. Is de kit zelf slecht, lees dan <a href="/kennisbank/kozijnen-schuren-en-voorbereiden/">kozijnen voorbereiden</a>.</p>"""),
("Verf van de vloer halen",
"""<ul>
<li><strong>Tegels:</strong> week met warm water en schuif los met een kunststof krabber. In de voeg blijft vaak wat zitten.</li>
<li><strong>Laminaat en pvc:</strong> gebruik water en een zachte krabber. Terpentine en aceton kunnen de toplaag aantasten.</li>
<li><strong>Hout met olie of was:</strong> probeer alleen water. Schuren geeft een lichte plek.</li>
<li><strong>Tapijt:</strong> dep, nooit wrijven. Een droge klodder knip je soms voorzichtig uit de punten van de haren.</li>
</ul>"""),
("Verf van je handen",
"""<p>Muurverf gaat eraf met warm water en zeep. Verf op terpentinebasis haal je weg met slaolie of een handreiniger; was daarna met zeep. Gebruik geen terpentine op je huid, die droogt sterk uit.</p>"""),
("Heeft de schilder gemorst?",
"""<p>Meld het meteen en maak een foto. Laat de schilder het zelf oplossen, want die weet welke verf het is. Ga niet eerst zelf poetsen. Dan is later niet meer duidelijk waar de schade van komt. Wat je kunt afspreken, lees je bij <a href="/kennisbank/verfschade-en-garantie/">verfschade en garantie</a>.</p>"""),
],
"stappen": [
("Handel snel", "Schep natte verf eraf en houd de plek vochtig."),
("Zoek de verfsoort op", "Kijk op het blik: waterbasis of terpentinebasis."),
("Test het middel", "Probeer het op een plek die je niet ziet."),
("Dep, wrijf niet", "Werk van buiten naar binnen, dan wordt de vlek niet groter."),
("Spoel en controleer", "Doe kleding pas in de droger als de vlek echt weg is."),
],
"howto_naam": "Verfvlekken verwijderen",
"kosten": [],
"faq": [
("Hoe krijg je droge muurverf uit kleding?", "Krab de droge laag weg, week de plek in warm water met wasmiddel en borstel zacht. Herhaal dat en was het daarna. Het lukt niet altijd helemaal."),
("Gaat acrylverf uit kleding?", "Als de verf nog nat is meestal wel, met water. Opgedroogde acrylverf is veel lastiger."),
("Kun je terpentine op kleding gebruiken?", "Op sommige stoffen wel. Test het eerst aan de binnenkant, laat het uitdampen en houd het weg van vuur en de droger."),
("Hoe haal je verf van het raam zonder krassen?", "Maak het glas nat met water en afwasmiddel en schuif de verf los met een glaskrabber die je plat houdt."),
("Hoe haal je verf van laminaat?", "Met warm water en een kunststof krabber. Gebruik geen terpentine of aceton zonder eerst te testen."),
],
"bronnen": [],
"gerelateerd": ["verf-op-waterbasis-of-terpentinebasis", "verfschade-en-garantie", "oude-verf-verwijderen"],
"extra_links": [("/kennisbank/vlekken-overschilderen/", "Vlekken op de muur overschilderen")],
},
]
