# -*- coding: utf-8 -*-
"""Kennisbank ronde 8 (seo-uur, 14 december 2026): zeven nieuwe artikelen, zelfde formaat als ARTIKELEN.

Gekozen op zoekvraag zonder eigen pagina. Bewust niet geschreven tot na de proefmeting van januari 2027, omdat ze
tegen een proefpagina aan liggen: RAL 9016 (ral-9010-of-ral-9001), schutting verven (beits-of-verf), trapleuning
(trap-verven). Links naar proefpagina's en naar de op 14 december
aangepaste kostenpagina's zijn hier ook bewust weggelaten.
Eigen prijzen komen uit kosten_data.py.
Cijfers van derden staan er alleen als de bron is nagelezen (14 december 2026). Bij een lege lijst "bronnen" is het
artikel eigen uitleg, zonder cijfers van anderen.
"""

HD_BADPLAFOND = ("Homedeal, Plafond badkamer verven", "https://www.homedeal.nl/schilderwerk/plafond-badkamer-verven/")
SLIMSTER_KIT = ("Slimster, Hoe lang moet kit drogen?", "https://slimster.nl/blog/hoe-lang-moet-kit-drogen/")


def _vak(hexkleur):
    return (f'<span aria-hidden="true" style="display:inline-block;width:1.6em;height:1.6em;border-radius:6px;'
            f'background:{hexkleur};vertical-align:middle;margin-right:8px;border:1px solid rgba(0,0,0,.15)"></span>')


ARTIKELEN_RONDE8 = [
{
"slug": "badkamer-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Badkamer verven: welke verf en hoe lang niet douchen?",
"seo_titel": "Badkamer verven: welke verf, stappen en droogtijd",
"description": "Badkamer verven? Lees welke verf tegen vocht kan, wat je doet met schimmel, hoe lang je niet mag douchen en waar je beter geen verf gebruikt.",
"kort": "Welke verf tegen vocht kan, wat je eerst doet met schimmel en wanneer je weer kunt douchen.",
"foto": "verfroller-close-up-in-verfbak",
"intro": "In een badkamer krijgt verf het zwaar. Er komt elke dag stoom op, en soms ook spetters. Gewone muurverf gaat daar snel bladderen of krijgt zwarte stipjes. Met de goede verf en genoeg droogtijd blijft het wel mooi.",
"kort_antwoord": "Gebruik op muren en plafond een badkamerverf die tegen vocht kan en schimmel remt. Haal schimmel eerst helemaal weg, want verf eroverheen helpt niet. Douche na het verven minstens 24 tot 48 uur niet, en langer als het blik dat zegt. Verf je tegels in of bij de douche, wacht dan tot de tegelverf helemaal is uitgehard. Hoe lang dat duurt, staat op het blik.",
"secties": [
("Welke verf gebruik je waar?",
"""<div class="tablewrap"><table>
<thead><tr><th>Plek</th><th>Verf</th><th>Let op</th></tr></thead>
<tbody>
<tr><td><strong>Plafond</strong></td><td>Badkamerverf of vochtbestendige plafondverf</td><td>Hier hangt de meeste stoom</td></tr>
<tr><td><strong>Muur boven de tegels</strong></td><td>Badkamerverf</td><td>Kit de naad met de tegels eerst netjes af</td></tr>
<tr><td><strong>Muur bij de wastafel</strong></td><td>Badkamerverf die je kunt schrobben</td><td>Krijgt spetters en zeepresten</td></tr>
<tr><td><strong>Tegels buiten de douche</strong></td><td>Tegelverf met de juiste primer</td><td>Ontvetten is het halve werk</td></tr>
<tr><td><strong>In de douche</strong></td><td>Liever geen gewone verf</td><td>Alleen een systeem dat voor natte wanden is gemaakt</td></tr>
</tbody></table></div>
<p>Gewone muurverf is niet gemaakt voor zoveel vocht en kan sneller gaan bladderen. Kijk op het blik of er ‘badkamer’ of ‘vochtige ruimte’ op staat. Meer over tegels lees je bij <a href="/kennisbank/tegels-verven/">tegels verven</a>.</p>"""),
("Eerst de schimmel, dan de verf",
"""<p>Zie je zwarte stipjes, verf er dan niet overheen. De schimmel groeit door de nieuwe laag heen. Maak de plek schoon, laat hem drogen en zoek uit waar het vocht vandaan komt. Vaak is dat te weinig ventilatie. Hoe je dat aanpakt, staat bij <a href="/kennisbank/schimmel-op-muur/">schimmel op de muur</a>.</p>
<p>Schimmelwerende verf remt nieuwe schimmel, maar lost een vochtprobleem niet op. Blijft de muur nat, ook als je niet doucht? Laat dan eerst kijken of er iets lekt.</p>"""),
("Zo verf je de muren en het plafond",
"""<p>Begin met schoonmaken. Zeepresten en haarlak zie je niet altijd, maar verf hecht er slecht op. Neem muren en plafond af met verfreiniger en spoel na. Schuur glimmende plekken dof. Vul gaatjes en laat alles goed drogen.</p>
<p>Gebruik voorstrijk op kale of poederende plekken. Doe daarna eerst het plafond en dan de muren. Twee dunne lagen zijn beter dan één dikke. Zet tussendoor de deur open en de ventilatie aan.</p>"""),
("Hoe lang niet douchen na het verven?",
"""<p>Verf die droog aanvoelt, is nog niet hard. Stoom maakt zo'n verse laag week. Homedeal noemt 24 tot 48 uur zonder douche na het verven van een badkamerplafond. Houd voor de muren minstens dezelfde tijd aan. Tegelverf moet echt uitharden en heeft vaak langer nodig. Kijk op het blik hoe lang, en houd bij twijfel de langste tijd aan.</p>
<p>Heb je maar één badkamer? Plan het werk dan voor een weekend dat je ergens anders kunt douchen.</p>"""),
("Mat of zijdeglans?",
"""<p>Glans maakt een laag gladder. Vocht en vuil trekken er minder snel in en je veegt hem makkelijker schoon. Maar glans laat ook elk bobbeltje zien. Op een ongelijk plafond is mat rustiger voor het oog. Er bestaat matte badkamerverf die toch tegen vocht kan. Hoe glansgraden verschillen, lees je bij <a href="/kennisbank/hoogglans-zijdeglans-of-mat/">hoogglans, zijdeglans of mat</a>.</p>"""),
("Wat kost een badkamer laten verven?",
"""<p>Een plafond laten schilderen kost €12 tot €22 per m². Voor muren rekenen we €10 tot €22 per m². Heb je 5 m² plafond en 8 m² muur boven de tegels, dan kom je op papier uit op €140 tot €286. In de praktijk betaal je voor zo'n kleine klus vaak een minimumbedrag, omdat de schilder wel moet rijden en twee keer terugkomt voor de lagen.</p>
<p>Laat de badkamer daarom meenemen met ander werk, zoals een <a href="/kosten/plafond-schilderen/">plafond</a> of de slaapkamers. Schimmel weghalen en tegels verven staan apart op de offerte.</p>"""),
],
"stappen": [
("Zoek de oorzaak van vocht", "Haal schimmel weg en zorg dat de ventilatie werkt."),
("Maak schoon en ontvet", "Zeepresten en haarlak moeten eraf. Spoel na met schoon water."),
("Schuur en vul", "Schuur glans dof, vul gaatjes en maak alles stofvrij."),
("Strijk voor", "Gebruik voorstrijk op kale, zuigende of poederende plekken."),
("Verf plafond en dan muren", "Breng twee dunne lagen badkamerverf aan. Houd de droogtijd op het blik aan."),
("Wacht met douchen", "Minstens 24 tot 48 uur, en bij tegelverf tot hij is uitgehard."),
],
"kosten": ["plafond-schilderen"],
"dienst": "binnenschilderwerk",
"faq": [
("Welke verf gebruik je voor een badkamer?", "Badkamerverf of een andere verf die volgens het blik geschikt is voor vochtige ruimtes. Gewone muurverf bladdert er sneller en krijgt eerder schimmel."),
("Hoe lang mag je niet douchen na het verven van de badkamer?", "Reken op minstens 24 tot 48 uur na muurverf of plafondverf. Tegelverf heeft vaak langer nodig om hard te worden; kijk daarvoor op het blik."),
("Kun je over schimmel heen verven?", "Nee. Haal de schimmel eerst weg en pak het vocht aan. Anders komen de plekken door de nieuwe verf heen."),
("Kun je de muur in de douche verven?", "Met gewone badkamerverf niet. In de douche loopt er water langs de muur. Gebruik daar tegels of een systeem dat voor natte wanden is gemaakt."),
("Kun je een badkamerplafond van spaanplaat of schroten verven?", "Ja, als het droog en vast is. Ontvet, schuur en gebruik een grondverf die bij het materiaal past. Is het opgezwollen, vervang het dan eerst."),
],
"bronnen": [HD_BADPLAFOND],
"gerelateerd": ["schimmel-op-muur", "tegels-verven", "latex-of-muurverf"],
"extra_links": [("/verfcalculator/", "Verfcalculator: hoeveel verf heb je nodig?")],
},
# ---------------------------------------------------------------------------
{
"slug": "ral-7016-antraciet-kozijnen",
"groep": "Verf kiezen",
"titel": "RAL 7016 antraciet op je kozijnen: past het bij jouw huis?",
"seo_titel": "RAL 7016 antracietgrijs: kozijnen, verschil met 7021 en 9005",
"description": "RAL 7016 is antracietgrijs met een blauwe ondertoon. Zie het verschil met RAL 7021 en 9005, bij welke steen het past en waar je op let bij kozijnen.",
"kort": "Het verschil met zwartgrijs en gitzwart, en bij welke steen antraciet mooi staat.",
"foto": "villa-creme-gevel-hoge-naarderweg-hilversum",
"intro": "Antraciet is al jaren een geliefde kleur voor kozijnen. Meestal gaat het dan om RAL 7016. Op een kaartje lijkt dat bijna zwart, maar op een gevel zie je er vaak blauw in. Hier zie je hoe het zit, en wanneer een andere donkere tint beter past.",
"kort_antwoord": "RAL 7016 heet antracietgrijs. Het is een donker, koel grijs met een blauwe ondertoon. RAL 7021 (zwartgrijs) is donkerder en neigt naar zwart. RAL 9005 (gitzwart) is echt zwart. Antraciet past goed bij grijze, witte en koele rode steen. Bij gele of warme bruine steen staat een warmere donkere kleur vaak rustiger.",
"secties": [
("RAL 7016 naast andere donkere kleuren",
f"""<div class="tablewrap"><table>
<thead><tr><th>Kleur</th><th>Naam</th><th>Hoe oogt het?</th></tr></thead>
<tbody>
<tr><td>{_vak('#373F43')}<strong>RAL 7016</strong></td><td>Antracietgrijs</td><td>Donkergrijs met blauw erin</td></tr>
<tr><td>{_vak('#2F3234')}<strong>RAL 7021</strong></td><td>Zwartgrijs</td><td>Bijna zwart, zachter dan gitzwart</td></tr>
<tr><td>{_vak('#0A0A0D')}<strong>RAL 9005</strong></td><td>Gitzwart</td><td>Hard en grafisch</td></tr>
</tbody></table></div>
<p>De vakjes zijn een benadering. Elk scherm toont kleuren anders. Vergelijk daarom altijd een echt staal of een blikje proefverf, buiten en op de plek zelf.</p>"""),
("Waarom zie je soms blauw?",
"""<p>In RAL 7016 zit een koele, blauwe ondertoon. Bij bewolkt weer en aan de noordkant valt dat het meest op. Naast warme gele steen lijkt het kozijn dan blauwer dan op het kaartje. In de volle zon oogt dezelfde kleur juist grijzer. Wil je geen blauw zien, kijk dan ook naar RAL 7021.</p>"""),
("Bij welke steen past antraciet?",
"""<div class="tablewrap"><table>
<thead><tr><th>Gevel</th><th>RAL 7016?</th><th>Tip</th></tr></thead>
<tbody>
<tr><td><strong>Grijze of zwarte steen</strong></td><td>Past goed</td><td>Neem een lichte voordeur voor contrast</td></tr>
<tr><td><strong>Witte of lichte gevel</strong></td><td>Past goed</td><td>Geeft strakke lijnen</td></tr>
<tr><td><strong>Rode steen</strong></td><td>Kan mooi zijn</td><td>De gevel wordt wel donkerder</td></tr>
<tr><td><strong>Gele steen</strong></td><td>Eerst proberen</td><td>Het blauw valt meer op</td></tr>
<tr><td><strong>Bruine steen</strong></td><td>Eerst proberen</td><td>Crèmewit maakt de gevel juist lichter</td></tr>
</tbody></table></div>
<p>Wil je het op een huis zien? Kies in de <a href="/kleuren-kiezen/">kleurenkiezer</a> antracietgrijs voor de kozijnen en probeer verschillende gevels. Meer voorbeelden staan bij <a href="/kleuradvies/kozijnen/">kleur kozijnen kiezen</a>.</p>"""),
("Alle kozijnen of alleen de draaiende delen?",
"""<p>Je hoeft niet alles donker te maken. Een lichte lijst met antraciet ramen geeft diepte en houdt de gevel licht. Dat past goed bij huizen uit de jaren 30. Alles in één kleur oogt strakker en past bij nieuwere huizen. Neem de boeidelen mee in je plan, want die zie je van ver.</p>"""),
("Hout, kunststof of aluminium",
"""<ul>
<li><strong>Hout:</strong> elke RAL-kleur kan. Donkere verf wordt warmer in de zon, waardoor het hout meer werkt. Kies een buitenlak die daartegen kan en kijk de zuidkant vaker na.</li>
<li><strong>Kunststof:</strong> kan met een speciaal verfsysteem. Vraag bij de fabrikant na of een donkere kleur mag, want kunststof zet uit door warmte. Zie <a href="/kosten/kunststof-kozijnen-schilderen/">kunststof kozijnen schilderen</a>.</li>
<li><strong>Aluminium:</strong> kan ook, met de juiste primer. Zie <a href="/kennisbank/metaal-en-stalen-kozijnen-verven/">metaal en stalen kozijnen verven</a>.</li>
</ul>
<p>Heb je al kunststof kozijnen in antraciet en wil je de voordeur erbij laten passen? De folie van de fabriek kan net iets afwijken van RAL 7016. Neem dus een staal mee en vergelijk buiten.</p>"""),
("Van wit naar antraciet: wat betekent dat voor het werk?",
"""<p>Een sterke kleurwissel vraagt vaak een extra laag. Een grijze grondverf helpt, want daar dekt donkere lak beter op. Vergeet de randen niet: als je het raam opent, zie je de oude kleur in de sponning. Spreek af of die ook donker wordt.</p>
<p>Woon je in een beschermd stadsgezicht of een monument? Vraag dan eerst bij de gemeente of je de kleur mag veranderen.</p>"""),
],
"stappen": [
("Kijk naar je gevel", "Bepaal of de steen koel of warm van kleur is."),
("Probeer het digitaal", "Zet antraciet op een huis in de kleurenkiezer en vergelijk met zwartgrijs."),
("Verf een proefplank", "Zet twee lagen op een plank en hang die een week naast het kozijn."),
("Kijk op verschillende momenten", "In de zon, bij regen en aan het eind van de dag."),
("Leg het vast", "Zet RAL-nummer, merk en glansgraad op de offerte."),
],
"kosten": [],  # geen kostenpagina: die zou een link terugkrijgen en is bewaakt tot de meting (meetproef.py)
"dienst": "buitenschilderwerk",
"faq": [
("Welke kleur is RAL 7016?", "Antracietgrijs: een donker, koel grijs met een blauwe ondertoon."),
("Wat is het verschil tussen RAL 7016 en RAL 7021?", "RAL 7021 heet zwartgrijs en is donkerder. In RAL 7016 zie je meer blauw. Wil je bijna zwart zonder dat het hard wordt, dan past 7021 beter."),
("Is RAL 7016 zwart?", "Nee. Het is donkergrijs. Naast RAL 9005, gitzwart, zie je het verschil goed."),
("Welke kleur voordeur past bij antraciet kozijnen?", "Dezelfde kleur geeft rust. Een warme kleur zoals maisgeel of een houtkleur geeft juist contrast."),
("Worden donkere kozijnen sneller lelijk?", "Donkere verf wordt warmer in de zon en een verkleuring valt eerder op. Kijk de zuidkant daarom elk jaar na."),
],
"bronnen": [],
"gerelateerd": ["welke-verf-voor-kozijnen", "voordeur-schilderen", "hoe-vaak-buitenschilderwerk"],
"extra_links": [("/kleuren-kiezen/", "Kleurenkiezer voor gevel en kozijnen")],
},
# ---------------------------------------------------------------------------
{
"slug": "hoogglans-zijdeglans-of-mat",
"groep": "Verf kiezen",
"titel": "Hoogglans, zijdeglans of mat: welke glans kies je?",
"seo_titel": "Hoogglans of zijdeglans? Verschil en keuze per plek",
"description": "Hoogglans, zijdeglans of mat? Zie per plek welke glans past: kozijnen, deuren, plinten, muren en plafond. Met het verschil in slijtage en oneffenheden.",
"kort": "Welke glans past bij kozijnen, deuren, plinten, muren en plafond.",
"foto": "potje-met-penselen",
"intro": "Je hebt de kleur gekozen, en dan vraagt de verfwinkel: hoogglans, zijdeglans of mat? Dat maakt meer uit dan je denkt. Dezelfde kleur oogt in hoogglans dieper en in mat zachter. Glans bepaalt ook hoe goed je het kunt schoonmaken en hoeveel deukjes je ziet.",
"kort_antwoord": "Zijdeglans is voor de meeste deuren, kozijnen en plinten een goede keuze: goed schoon te maken en niet te spiegelend. Hoogglans kies je voor een klassieke, strakke voordeur op een glad oppervlak. Mat past op muren en plafonds, en verbergt oneffenheden het best.",
"secties": [
("Het verschil in het kort",
"""<div class="tablewrap"><table>
<thead><tr><th></th><th>Hoogglans</th><th>Zijdeglans</th><th>Mat</th></tr></thead>
<tbody>
<tr><td><strong>Uitstraling</strong></td><td>Spiegelt, diepe kleur</td><td>Zachte glans</td><td>Rustig, geen spiegeling</td></tr>
<tr><td><strong>Oneffenheden</strong></td><td>Je ziet alles</td><td>Je ziet een beetje</td><td>Valt het minst op</td></tr>
<tr><td><strong>Schoonmaken</strong></td><td>Makkelijk</td><td>Makkelijk</td><td>Hangt af van de verf</td></tr>
<tr><td><strong>Voorwerk</strong></td><td>Het meeste</td><td>Normaal</td><td>Het minste</td></tr>
</tbody></table></div>"""),
("Wat kies je per plek?",
"""<div class="tablewrap"><table>
<thead><tr><th>Plek</th><th>Vaak gekozen</th><th>Waarom</th></tr></thead>
<tbody>
<tr><td><strong>Voordeur</strong></td><td>Hoogglans of zijdeglans</td><td>Hoogglans oogt klassiek, zijdeglans moderner</td></tr>
<tr><td><strong>Kozijnen buiten</strong></td><td>Zijdeglans of hoogglans</td><td>Vuil en water blijven minder zitten dan op mat</td></tr>
<tr><td><strong>Binnendeuren en plinten</strong></td><td>Zijdeglans</td><td>Goed af te nemen, minder spiegeling</td></tr>
<tr><td><strong>Keukenfronten</strong></td><td>Zijdeglans of mat</td><td>Vingers zie je het meest op hoogglans en op donker mat</td></tr>
<tr><td><strong>Muren</strong></td><td>Mat</td><td>Verbergt vlekken in het stucwerk</td></tr>
<tr><td><strong>Plafond</strong></td><td>Mat</td><td>Strijklicht valt minder op</td></tr>
</tbody></table></div>"""),
("Waarom heet het overal anders?",
"""<p>Er is geen vaste grens tussen mat en zijdeglans. Glans is te meten: hoe meer licht de verf terugkaatst, hoe hoger de glans. Maar elk merk kiest zelf waar mat ophoudt en zijdeglans begint. Zijdeglans van het ene merk kan daardoor meer glanzen dan die van het andere.</p>
<p>Ga je een deel bijwerken? Gebruik dan hetzelfde merk en dezelfde lijn. Een andere zijdeglans valt naast de oude soms op, ook als de kleur klopt.</p>"""),
("Hoogglans vraagt het meeste voorwerk",
"""<p>Hoogglans spiegelt. Elke deuk, elk haartje en elke schuurkras zie je terug. De ondergrond moet dus vlak zijn en de ruimte stofvrij. Bij oud hout met veel lagen is dat veel werk. Wil je minder risico, neem dan zijdeglans. Wil je toch hoogglans op een deur, dan geeft spuiten de gladste laag. Hoe dat werkt, staat bij <a href="/schilderwerk/spuitwerk/">spuitwerk</a>.</p>"""),
("Kun je van glans wisselen?",
"""<p>Ja. Je kunt mat over hoogglans zetten en andersom. Schuur de oude laag wel eerst helemaal dof en maak hem stofvrij. Op een gladde, glimmende laag hecht nieuwe verf slecht. Voorlak en grondverf doen hier verschillend werk; lees <a href="/kennisbank/grondverf-of-voorlak/">grondverf of voorlak</a>.</p>"""),
("Mat dat je toch kunt schoonmaken",
"""<p>Vroeger was matte muurverf lastig schoon te maken. Er is nu ook matte verf die je kunt schrobben. Kijk op het blik naar de schrobklasse: klasse 1 kan het meeste hebben, klasse 5 het minste. Voor een gang of kinderkamer is klasse 1 of 2 handig. Meer hierover staat bij <a href="/kennisbank/latex-of-muurverf/">latex of muurverf</a>.</p>"""),
],
"stappen": [
("Kijk naar de ondergrond", "Is het hout of de muur niet vlak, kies dan minder glans."),
("Bedenk hoe vaak je schoonmaakt", "Bij deuren, plinten en keuken is zijdeglans handig."),
("Kijk naar het licht", "Bij veel strijklicht is mat rustiger."),
("Maak een proefvlak", "Verf een stukje en bekijk het overdag en met de lamp aan."),
("Zet de glans op de offerte", "Noteer kleur, merk, lijn en glansgraad. Dan kun je later precies bijwerken."),
],
"kosten": [],
"faq": [
("Wat is beter voor kozijnen: hoogglans of zijdeglans?", "Allebei kan. Zijdeglans laat minder oneffenheden zien en is daarom bij oudere kozijnen vaak de rustigste keuze. Hoogglans oogt klassieker."),
("Is hoogglans sterker dan zijdeglans?", "Dat hangt vooral af van de verf zelf. Vergelijk daarom binnen dezelfde lijn van hetzelfde merk en lees wat de fabrikant erover zegt."),
("Welke glans gebruik je voor binnendeuren?", "Meestal zijdeglans. Je kunt het goed schoonmaken en het spiegelt niet te veel."),
("Kun je zijdeglans over hoogglans verven?", "Ja, als je de hoogglans eerst dof schuurt en ontvet. Anders hecht de nieuwe laag slecht."),
("Is zijdemat hetzelfde als zijdeglans?", "Nee. Zijdemat glanst minder en zit tussen mat en zijdeglans in. Vraag in de winkel om een staal, want het verschilt per merk."),
],
"bronnen": [],
"gerelateerd": ["grondverf-of-voorlak", "latex-of-muurverf", "welke-verf-voor-kozijnen"],
"extra_links": [("/kleuradvies/voordeur/", "Kleur voor je voordeur kiezen")],
},
# ---------------------------------------------------------------------------
{
"slug": "metaal-en-stalen-kozijnen-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Metaal verven: stalen en aluminium kozijnen, trappen en hekken",
"seo_titel": "Metaal verven: stalen en aluminium kozijnen schilderen",
"description": "Stalen of aluminium kozijnen verven? Zo behandel je roest, kies je de juiste primer en voorkom je dat de lak loslaat. Met stappen per soort metaal.",
"kort": "Roest, primer en hechting: zo pak je staal, aluminium en zink aan.",
"foto": "hvlp-verfpistool-close-up",
"intro": "Metaal verven lukt goed, als je weet welk metaal het is. Staal roest. Aluminium roest niet, maar is zo glad dat verf er makkelijk af komt. Zink heeft weer een eigen primer nodig. De lak die je erover doet, is het kleinste deel van het werk.",
"kort_antwoord": "Ontvet het metaal en schuur het dof. Op kaal staal zet je een roestwerende primer, op aluminium en zink een hechtprimer die daar volgens het blik voor is gemaakt. Daarna volgen twee dunne lagen lak. Zit er nog een vaste oude verflaag op, dan hoef je alleen de kale plekken te gronden.",
"secties": [
("Welk metaal heb je?",
"""<div class="tablewrap"><table>
<thead><tr><th>Metaal</th><th>Herkennen</th><th>Eerste laag</th></tr></thead>
<tbody>
<tr><td><strong>Staal</strong></td><td>Magneet blijft hangen, kan roesten</td><td>Roestwerende primer op kale plekken</td></tr>
<tr><td><strong>Aluminium</strong></td><td>Magneet valt eraf, licht van gewicht</td><td>Hechtprimer voor aluminium</td></tr>
<tr><td><strong>Verzinkt staal</strong></td><td>Magneet blijft hangen, grijs en vlekkerig</td><td>Primer die geschikt is voor zink</td></tr>
<tr><td><strong>Gelakt in de fabriek</strong></td><td>Glad en egaal, vaak nog vast</td><td>Schuren en een hechtprimer</td></tr>
</tbody></table></div>"""),
("Stalen kozijnen schilderen",
"""<p>Stalen kozijnen vind je buiten bij sommige huizen uit de jaren 20 en 30, en binnen als deurkozijn in veel nieuwere huizen. Buiten is roest het probleem. Die begint vaak onderin en bij de kit langs het glas. Schuur of borstel roest weg tot je schoon metaal ziet. Zet er daarna snel primer op, want kaal staal kan al door vochtige lucht weer gaan roesten.</p>
<p>Binnen gaat het vooral om beschadigde hoeken. Vul diepe butsen met plamuur voor metaal, schuur glad en zet primer op de kale plekken. Is je huis van voor de jaren zestig? Dan kan er lood in de oude lagen zitten. Schuur die niet droog, en lees eerst <a href="/kennisbank/oude-verf-verwijderen/">oude verf verwijderen</a>.</p>"""),
("Aluminium kozijnen schilderen",
"""<p>Aluminium hoeft niet tegen roest beschermd te worden. Je verft het dus voor de kleur, of omdat de oude laag dof is. Het gaat om hechting. Ontvetten, schuren en een hechtprimer horen er daarom altijd bij. Sla je het schuren over, dan laat de verf snel los.</p>
<p>Geanodiseerd aluminium is extra glad. Daar is vaak een primer van twee componenten voor nodig. Dat is werk voor een schilder die dit vaker doet. Haal ook oude siliconenkit weg: daar pakt geen verf op.</p>"""),
("Trap, balustrade, hek of radiator",
"""<p>Een stalen trap of hek verf je op dezelfde manier. Let bij een trap op slijtage: gebruik op de treden een lak die daarvoor is gemaakt. Een hek heeft veel randen, en juist daar wordt de laag dun. Zet de randen eerst met een kwast en doe daarna de vlakken. Voor een radiator gebruik je lak die tegen warmte kan.</p>"""),
("Kwast, roller of spuit?",
"""<p>Op een vlak kozijn geeft een korte lakroller een net resultaat. Wil je het zo glad als uit de fabriek, dan moet je spuiten. Dat vraagt veel afplakken, want nevel komt overal. Daarom is spuiten vooral handig bij losse delen, een hek dat eraf kan of een hele rij kozijnen.</p>"""),
("Wat kost het?",
"""<p>Voor metaal hebben we geen vaste prijs per kozijn. Er zit te veel verschil in roest, glas en bereikbaarheid. Een schilder rekent meestal €45 tot €65 per uur, zonder btw. Vraag een prijs voor het hele kozijn, met roest verwijderen en primer erbij. Laat ook opschrijven hoeveel kale plekken er in de prijs zitten.</p>"""),
],
"stappen": [
("Bepaal het metaal", "Test met een magneet en kijk of er een oude laklaag op zit."),
("Verwijder roest en losse verf", "Schuur of borstel tot het metaal schoon is en de randen glad aflopen."),
("Ontvet", "Neem alles af met een ontvetter, spoel na en laat drogen."),
("Schuur dof", "Ook een vaste oude laag moet dof zijn. Maak daarna stofvrij."),
("Zet primer", "Roestwerend op staal, hechtprimer op aluminium en zink."),
("Lak twee dunne lagen", "Houd de droogtijd op het blik aan en schuur licht tussendoor."),
],
"kosten": ["schilder-uurtarief"],
"dienst": "buitenschilderwerk",
"faq": [
("Kun je aluminium kozijnen schilderen?", "Ja. Ontvet en schuur ze en gebruik een primer voor aluminium. Zonder schuren en primer laat de verf snel los."),
("Welke primer gebruik je op staal?", "Een roestwerende primer voor metaal. Zet hem op alle plekken waar je kaal staal ziet, kort na het schuren."),
("Kun je over roest heen verven?", "Beter van niet. Losse roest moet altijd weg. Er bestaat lak die op vaste roest mag, maar dat moet dan duidelijk op het blik staan."),
("Kun je stalen binnenkozijnen verven met gewone lak?", "Ja, als de oude laag vast zit en je hem dof schuurt. Zet op kale plekken eerst primer voor metaal."),
("Hoe lang gaat verf op metaal mee?", "Dat hangt af van weer, gebruik en voorwerk. Kijk buiten elk jaar naar hoeken en randen en werk roest meteen bij."),
],
"bronnen": [],
"gerelateerd": ["garagedeur-verven", "grondverf-of-voorlak", "oude-verf-verwijderen"],
"extra_links": [("/kosten/kunststof-kozijnen-schilderen/", "Kunststof kozijnen schilderen: kosten")],
},
# ---------------------------------------------------------------------------
{
"slug": "mdf-en-plinten-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "MDF en plinten verven zonder ruwe kanten",
"seo_titel": "MDF verven: kanten, primer en plinten in 6 stappen",
"description": "MDF verven zonder ruwe, zuigende kanten? Lees hoe je zaagkanten dicht zet, welke primer je gebruikt en hoe je plinten strak verft, voor of na plaatsen.",
"kort": "Zo krijg je zaagkanten glad, en zo verf je plinten voor of na het plaatsen.",
"foto": "witte-grondverf-rollen-op-hout",
"intro": "MDF is vlak en goedkoop. Daarom zie je het veel in plinten, kasten en vensterbanken. Het voorvlak verven is makkelijk. De zaagkanten niet: die zuigen verf op en blijven ruw. Met een extra stap krijg je ze net zo glad als de rest.",
"kort_antwoord": "Zet op MDF altijd eerst een primer die ervoor geschikt is. Doe de zaagkanten twee keer, of vul ze eerst met MDF-vuller. Schuur licht, maak stofvrij en lak daarna twee dunne lagen. Verf losse platen aan beide kanten, anders kunnen ze krom trekken.",
"secties": [
("Waarom zuigen de kanten zo?",
"""<p>MDF is gemaakt van geperste houtvezels. Het voorvlak is dicht geperst. Zaag je de plaat door, dan kijk je tegen de losse vezels aan. Die nemen verf op als een spons en gaan rechtop staan. Lak je daar meteen overheen, dan voelt de kant ruw en zie je een doffe streep.</p>"""),
("Zo zet je zaagkanten dicht",
"""<ol>
<li>Schuur de kant glad en rond de scherpe hoek heel licht af. Op een scherpe rand blijft verf slecht zitten.</li>
<li>Smeer een dunne laag MDF-vuller of plamuur op de kant, of zet er twee keer primer op.</li>
<li>Laat het goed drogen en schuur met fijn papier.</li>
<li>Voel met je vinger. Is het nog ruw, herhaal het dan een keer.</li>
</ol>"""),
("Welke primer en welke lak?",
"""<p>Gebruik een grondverf waar ‘MDF’ op staat. Verf op waterbasis kan, maar de eerste natte laag zet de vezels op. Schuur daarna dus altijd. Voor plinten en deurlijsten is zijdeglans een handige keuze, omdat je die goed kunt afnemen. Voor een kast kan mat ook. Het verschil lees je bij <a href="/kennisbank/hoogglans-zijdeglans-of-mat/">hoogglans, zijdeglans of mat</a>.</p>
<p>Koop je plinten die al wit gegrond zijn, dan kun je na licht schuren meteen aflakken. Let op de zaagsneden: die zijn weer kaal.</p>"""),
("Plinten verven: voor of na het plaatsen?",
"""<div class="tablewrap"><table>
<thead><tr><th></th><th>Voor het plaatsen</th><th>Na het plaatsen</th></tr></thead>
<tbody>
<tr><td><strong>Voordeel</strong></td><td>Snel, geen geknoei op de vloer</td><td>Naden en spijkergaten zijn mooi weg</td></tr>
<tr><td><strong>Nadeel</strong></td><td>Gaatjes en naden moet je bijwerken</td><td>Veel afplakken en werken op je knieën</td></tr>
<tr><td><strong>Handig bij</strong></td><td>Een nieuwe vloer</td><td>Plinten die al vastzitten</td></tr>
</tbody></table></div>
<p>Veel mensen doen het half: primer en eerste laag vooraf, en de laatste laag als de plint vastzit en de naden zijn gekit. Gebruik voor die naad een kit die je kunt overschilderen. Hoe lang je moet wachten, staat bij <a href="/kennisbank/kit-overschilderen/">kit overschilderen</a>.</p>"""),
("MDF op een vochtige plek",
"""<p>Gewone MDF zwelt op door water. In een badkamer of bij een buitendeur gebruik je een vochtwerende plaat, en ook die is niet waterdicht. Is een plint of vensterbank al opgezwollen? Dan krijg je hem met verf niet meer vlak. Vervang dat stuk.</p>
<p>Draag een stofmasker als je MDF schuurt en zuig het stof meteen op. Het is heel fijn stof.</p>"""),
("Zelf doen of laten spuiten?",
"""<p>Een paar plinten of een plank doe je prima zelf. Voor een kastenwand of een hele rij deuren geeft spuiten een gladdere laag. MDF is daar heel geschikt voor, omdat er geen nerf in zit. Een deur laten spuiten kost €95 tot €185. Hoe dat werkt, lees je bij <a href="/schilderwerk/spuitwerk/">spuitwerk</a>.</p>"""),
],
"stappen": [
("Maak schoon en stofvrij", "Veeg de plaat af met een droge doek. Gebruik niet te veel water."),
("Zet de kanten dicht", "Vul de zaagkanten of geef ze twee lagen primer."),
("Breng primer aan", "Begin bij hoeken en randen en rol daarna de vlakken."),
("Schuur licht", "Wacht tot de primer droog is. Schuur met fijn papier en maak stofvrij."),
("Lak de eerste laag", "Gebruik een korte lakroller. Doe bij losse platen ook de achterkant."),
("Schuur en lak nog een keer", "Schuur heel licht, haal het stof weg en zet de laatste laag."),
],
"dienst": "binnenschilderwerk",
"kosten": [],
"faq": [
("Moet je MDF eerst gronden?", "Ja. Zonder primer zuigt MDF de lak op en blijft de kant ruw. Neem een grondverf die voor MDF geschikt is."),
("Hoe krijg je de kanten van MDF glad?", "Vul ze met MDF-vuller of zet er twee lagen primer op. Schuur na elke laag met fijn papier."),
("Moet je MDF aan twee kanten verven?", "Bij losse platen wel. Verf je maar één kant, dan kan de plaat krom trekken."),
("Kun je plinten verven zonder ze los te halen?", "Ja. Plak de vloer en de muur af, schuur de plint dof en lak twee dunne lagen."),
("Welke verf gebruik je voor plinten?", "Binnenlak in zijdeglans. Die kun je goed schoonmaken en kan tegen een stofzuiger die ertegenaan komt."),
],
"bronnen": [],
"gerelateerd": ["grondverf-of-voorlak", "verf-op-waterbasis-of-terpentinebasis", "hoogglans-zijdeglans-of-mat"],
"extra_links": [("/schilderwerk/spuitwerk/", "Spuitwerk laten doen")],
},
# ---------------------------------------------------------------------------
{
"slug": "houten-vloer-en-laminaat-verven",
"groep": "Voorbereiden en uitvoeren",
"titel": "Houten vloer of laminaat verven: wat kan wel en wat niet?",
"seo_titel": "Houten vloer of laminaat verven: kan dat? Stappen",
"description": "Een houten vloer verven kan goed, laminaat is lastiger. Lees wanneer het lukt, welke primer je nodig hebt en hoe lang je moet wachten met meubels.",
"kort": "Hout gaat goed, laminaat is een risico. Met stappen en wat je doet tijdens het drogen.",
"foto": "interieur-woonkamer-witte-wanden-visgraatvloer",
"intro": "Een oude houten vloer kan met verf jaren mee. Bij laminaat ligt dat anders. De toplaag is van kunststof, en verf houdt daar minder goed op. Op een vloer loop je elke dag, dus je merkt snel of de verf echt vastzit.",
"kort_antwoord": "Een houten vloer kun je goed verven, als er geen boenwas in zit. Schuur, ontvet, zet primer en breng twee of drie dunne lagen vloerlak aan. Laminaat verven kan alleen met dekkende verf en een primer voor kunststof, en slijt sneller. Vloerlak voelt snel droog, maar is dan nog niet hard. Op het blik staat wanneer je erop mag lopen en meubels mag terugzetten.",
"secties": [
("Welke vloer kun je verven?",
"""<div class="tablewrap"><table>
<thead><tr><th>Vloer</th><th>Verven?</th><th>Waarom</th></tr></thead>
<tbody>
<tr><td><strong>Houten planken</strong></td><td>Ja</td><td>Hout neemt primer goed op</td></tr>
<tr><td><strong>Gelakt parket</strong></td><td>Ja, na goed schuren</td><td>Schuur niet door een dunne toplaag heen</td></tr>
<tr><td><strong>Vloer met boenwas</strong></td><td>Liever niet</td><td>Was zit diep in het hout en stoot verf af</td></tr>
<tr><td><strong>Laminaat</strong></td><td>Kan, met risico</td><td>Kunststof toplaag, naden bewegen</td></tr>
<tr><td><strong>Beton</strong></td><td>Ja, eigen aanpak</td><td>Zie <a href="/kennisbank/betonvloer-verven/">betonvloer verven</a></td></tr>
<tr><td><strong>Tegels</strong></td><td>Kan, met risico</td><td>Zie <a href="/kennisbank/tegels-verven/">tegels verven</a></td></tr>
</tbody></table></div>"""),
("Houten vloer verven",
"""<p>Het voorwerk kost de meeste tijd. Zet losse planken vast en sla spijkers dieper. Schuur de vloer tot hij dof is en zuig alles goed op. Ontvet daarna en laat de vloer drogen. Gebruik een primer voor hout en dan een vloerlak of vloerverf. Gewone deurlak is niet sterk genoeg om op te lopen.</p>
<p>Verf in de lengte van de planken en begin achterin, zodat je bij de deur uitkomt. Naden tussen planken worden in de winter breder. Je ziet dan een streepje kaal hout. Dat hoort bij een houten vloer.</p>"""),
("Laminaat verven: eerlijk advies",
"""<p>Laminaat is een geperste plaat met een print en een laagje kunststof. Olie of beits trekt er niet in. Alleen dekkende verf kan, met een primer voor kunststof eronder. Schuren zoals bij hout kan niet, want dan ga je door de dunne toplaag heen. Meer dan licht opruwen zit er niet in.</p>
<p>Daar komt bij dat de planken bewegen. De verf kan op de naden barsten. Een nieuwe vloer is daarom soms de betere keuze. Verf laminaat daarom alleen in een kamer waar je weinig loopt, en probeer het eerst op een los stuk of achter een kast.</p>"""),
("Hoe lang niet lopen?",
"""<div class="tablewrap"><table>
<thead><tr><th>Moment</th><th>Wat kan?</th></tr></thead>
<tbody>
<tr><td><strong>Tussen de lagen</strong></td><td>Wacht de tijd af die op het blik staat bij ‘overschilderbaar’</td></tr>
<tr><td><strong>Net klaar</strong></td><td>Niet lopen tot de tijd die op het blik staat bij ‘beloopbaar’. Begin op sokken</td></tr>
<tr><td><strong>Tot de lak is uitgehard</strong></td><td>Geen schoenen met harde hak en geen meubels schuiven</td></tr>
<tr><td><strong>Daarna</strong></td><td>Kleed neerleggen en meubels op viltjes</td></tr>
</tbody></table></div>
<p>Droog en hard zijn twee verschillende dingen. Uitharden duurt veel langer dan drogen, en in een koude of vochtige kamer nog langer. Een kleed leg je pas neer als de lak hard is, omdat de lak eronder anders slecht uithardt. Staat er geen tijd op het blik? Vraag dan in de winkel naar het productblad.</p>"""),
("Welke kleur?",
"""<p>Wit maakt een kamer lichter, maar je ziet elk stofje. Heel donker laat krassen en pluisjes zien. Een middentint, zoals zandkleur of zachtgrijs, is het makkelijkst in gebruik. Voorbeelden van kleuren die samen passen, vind je bij <a href="/kleuradvies/kleurcombinaties/">kleurcombinaties</a>.</p>"""),
("Wanneer vraag je een vakman?",
"""<p>Een kleine slaapkamer met planken kun je zelf doen. Vraag hulp als de vloer eerst machinaal geschuurd moet worden, als er boenwas in zit of als het om een grote woonkamer gaat. Schuren en lakken van parket is vaak werk voor een parketteur. Vraag een schilder dus eerst of hij vloeren doet.</p>"""),
],
"stappen": [
("Controleer de vloer", "Zoek uit of er boenwas in zit. Weet je het niet, laat dan een vakman kijken voor je begint."),
("Herstel", "Zet losse planken vast, verdiep spijkers en vul gaten."),
("Schuur en ontvet", "Schuur dof, zuig stof op en neem de vloer af met ontvetter."),
("Zet primer", "Houtprimer op hout, primer voor kunststof op laminaat."),
("Lak dun", "Twee of drie dunne lagen, met licht schuren ertussen."),
("Geef het tijd", "Wacht met schuiven en met een kleed tot de lak volgens het blik is uitgehard."),
],
"dienst": "binnenschilderwerk",
"kosten": [],
"faq": [
("Kun je laminaat verven?", "Ja, maar het slijt sneller dan een houten vloer. Gebruik een primer voor kunststof en dekkende vloerverf, en probeer het eerst op een klein stuk."),
("Welke verf gebruik je voor een houten vloer?", "Vloerverf of vloerlak die tegen lopen kan, op een primer voor hout. Gewone lak voor deuren slijt te snel."),
("Moet je een houten vloer schuren voor het verven?", "Ja. Schuur hem dof, zodat primer en lak goed hechten. Zuig daarna al het stof op."),
("Wanneer mag je weer over een geverfde vloer lopen?", "Dat verschilt per verf en staat op het blik. Begin voorzichtig en op sokken. Met meubels en een kleed wacht je tot de lak helemaal is uitgehard."),
("Kun je een vloer met boenwas verven?", "Liever niet. De was zit diep in het hout en verf laat los. Laat de vloer eerst goed schuren en vraag advies."),
],
"bronnen": [],
"gerelateerd": ["betonvloer-verven", "tegels-verven", "verf-op-waterbasis-of-terpentinebasis"],
"extra_links": [("/schilderwerk/binnenschilderwerk/", "Binnenschilderwerk laten doen")],
},
# ---------------------------------------------------------------------------
{
"slug": "kit-overschilderen",
"groep": "Voorbereiden en uitvoeren",
"titel": "Kit overschilderen: welke kit kan en hoe lang wachten?",
"seo_titel": "Kit overschilderen: welke kit kan en hoe lang wachten?",
"description": "Acrylaatkit kun je overschilderen, siliconenkit niet. Lees hoe lang je wacht, waarom verf op kit barst en wat je doet als de verf niet pakt.",
"kort": "Acrylaat wel, siliconen niet. Plus waarom verf op een kitnaad barst.",
"foto": "muur-afplakken-en-verven-gele-kleur",
"intro": "De naad tussen muur en plint is gekit en je wilt gaan verven. Maar de verf trekt samen in druppels, of een week later zitten er barstjes in. Dat komt bijna altijd door de verkeerde kit of door te weinig geduld.",
"kort_antwoord": "Acrylaatkit kun je overschilderen, gewone siliconenkit niet. Kijk op de koker of er ‘overschilderbaar’ staat. De wachttijd verschilt per kit. Voor de meeste acrylaatkit is dat 24 uur. Wacht liever te lang dan te kort. Wordt de kit onder de verf nog kleiner, dan barst de laag.",
"secties": [
("Welke kit kun je overschilderen?",
"""<div class="tablewrap"><table>
<thead><tr><th>Soort kit</th><th>Overschilderen?</th><th>Waar gebruik je het?</th></tr></thead>
<tbody>
<tr><td><strong>Acrylaatkit</strong></td><td>Ja</td><td>Naden binnen: plinten, deurkozijnen, plafond</td></tr>
<tr><td><strong>Siliconenkit</strong></td><td>Nee</td><td>Badkamer, keuken, glas</td></tr>
<tr><td><strong>Hybride kit (MS-polymeer)</strong></td><td>Vaak wel, kijk op de koker</td><td>Naden die meer bewegen, ook buiten</td></tr>
<tr><td><strong>Beglazingskit</strong></td><td>Alleen als het erop staat</td><td>Langs het glas in kozijnen</td></tr>
</tbody></table></div>"""),
("Hoe lang moet kit drogen voor je verft?",
"""<p>Dat staat op de koker, en het verschilt veel. Volgens Slimster kun je de ene kit meteen overschilderen en de andere pas na 24 uur. Voor de meeste acrylaatkit geldt 24 uur. Een dikke naad droogt langzamer dan een dunne, en in een koude, vochtige kamer duurt het nog langer.</p>
<p>Druk voorzichtig met je vinger op de kit. Voelt hij van binnen nog zacht, wacht dan nog een dag.</p>"""),
("Waarom barst de verf op de kitnaad?",
"""<ul>
<li><strong>Te vroeg geverfd.</strong> Acrylaatkit krimpt als het water eruit gaat. De verf erop kan dat niet volgen.</li>
<li><strong>De verf is te hard.</strong> Kit beweegt, stugge lak niet. Hoe minder de verf kan meerekken, hoe eerder hij barst.</li>
<li><strong>De naad beweegt te veel.</strong> Tussen een trap en de muur of bij een nieuw kozijn werkt het hout. Dan blijft er bijna altijd een haarlijntje.</li>
<li><strong>De naad is te breed of te dun gevuld.</strong> Vul een diepe naad eerst op en kit hem daarna af.</li>
</ul>"""),
("Er zit siliconenkit: wat nu?",
"""<p>Verf op siliconen trekt samen in druppels of laat los als je erlangs veegt. Een primer lost dat meestal niet op. Snijd de kit weg en haal de resten eraf met een kitverwijderaar. Ook een dun laagje dat je niet ziet, stoot verf af. Ontvet de rand daarna goed en kit opnieuw met acrylaatkit.</p>
<p>In de douche en rond het bad laat je siliconenkit zitten. Daar heb je kit nodig die tegen water kan. Verf dan strak langs de kit, niet eroverheen. Meer daarover lees je bij <a href="/kennisbank/badkamer-verven/">badkamer verven</a>.</p>"""),
("Kit langs het glas",
"""<p>Bij houten ramen laat een schilder de verf een heel klein stukje over de kit en het glas lopen, als de kit daarvoor geschikt is. Zo kan er geen water achter. Is de kit hard, gescheurd of los, dan moet hij eerst vervangen worden. Anders schilder je een lek dicht en rot het hout eronder door. De andere stappen staan bij <a href="/kennisbank/kozijnen-schuren-en-voorbereiden/">kozijnen voorbereiden</a>.</p>"""),
("Kitten voor of na het schilderen?",
"""<p>Kit na de grondverf en voor de laatste laag. De kit hecht dan op een schone, dichte ondergrond en krijgt dezelfde kleur als de rest. Gebruik je witte kit naast een gekleurde muur en wil je niet verven? Kit dan als allerlaatste, met tape aan beide kanten voor een strakke lijn.</p>"""),
],
"stappen": [
("Kijk welke kit het is", "Acrylaat kun je overschilderen. Pakt een druppel verf niet, dan is het waarschijnlijk siliconen."),
("Haal oude kit weg", "Snijd losse of verkeerde kit eruit en verwijder de resten."),
("Maak de naad schoon en droog", "Stof en vet zorgen dat nieuwe kit loslaat."),
("Kit dun en strak", "Druk de kit in de naad en strijk hem glad met een natte vinger of kitstrijker."),
("Wacht", "Houd de tijd op de koker aan, en bij een dikke naad langer."),
("Verf twee dunne lagen", "Een dunne laag beweegt makkelijker mee dan een dikke."),
],
"dienst": "binnenschilderwerk",
"kosten": [],
"faq": [
("Kun je siliconenkit overschilderen?", "Nee. Verf hecht niet op gewone siliconenkit. Haal hem weg en gebruik een kit waar ‘overschilderbaar’ op staat."),
("Hoe lang moet acrylaatkit drogen voor je verft?", "Voor de meeste acrylaatkit geldt 24 uur, maar het verschilt per kit. Kijk op de koker en wacht langer bij een dikke naad."),
("Waarom komen er barstjes in de verf op de kit?", "Meestal is er te snel geverfd. De kit krimpt nog, en de verf scheurt mee. Laat alles drogen, werk de naad bij en verf opnieuw."),
("Kun je kit overschilderen met lak?", "Ja, als het acrylaatkit is en de laag dun blijft. Een stugge, dikke laklaag barst eerder."),
("Moet je kitten voor of na het verven?", "Na de grondverf en voor de laatste laag. Dan is de naad dicht en in dezelfde kleur."),
],
"bronnen": [SLIMSTER_KIT],
"gerelateerd": ["kozijnen-schuren-en-voorbereiden", "mdf-en-plinten-verven", "scheuren-in-muur-en-plafond"],
"extra_links": [("/kennisbank/goede-offerte-schilderwerk/", "Wat staat er in een goede offerte?")],
},
]
