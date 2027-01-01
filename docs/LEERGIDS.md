# Mateory begrijpen als tweedejaarsstudent

Begin met één vraag. Wat gebeurt er vanaf het moment dat je een PGN plakt tot je op het bord de drie voorstellen ziet? Volg die route door de code. Je hoeft daarvoor nog geen schaakengine te kunnen schrijven.

## Wegwijzer

| Onderdeel | Wat je er vindt |
|---|---|
| src/main.py | Je oorspronkelijke losse schaakoefening |
| src/pgn.py, openings.py, chesscom.py | Validatie, identiteit, klok, openingscodes en publieke archieven |
| src/api.py, jobs.py, serve.py | HTTP-routes, achtergrondtaak en lokale levensduur |
| src/analysis.py, candidates.py, variation.py | Engineproces, MultiPV en eigen varianten |
| src/coach.py, tactics.py | Score, Nederlandse uitleg, puzzelkeuze en tactische patronen |
| src/database.py, insights.py | SQLite-tabellen, transacties, statistieken en CSV |
| web/src/main.ts, local.ts, App.vue, library.ts, types.ts | Router, menu, HTTP, gedeelde partijgegevens en instellingen |
| web/src/ImportGame.vue, Profile.vue | Invoer, tempo van de analyse en wachtrij |
| web/src/Review.vue, Board.vue, evaluation.ts, boardUtils.ts | Partijpositie, bediening, visuele score en UCI-notatie |
| web/src/Overview.vue, Trend.vue, PlayerProfile.vue | Dashboard, geschiedenis, statistieken, grafiek en trainingsadvies |
| web/src/Training.vue, Settings.vue, i18n.ts | Puzzels, voorkeuren en taalkeuze |
| web/src/theme.css, review.css, web/public | Algemene stijl, reviewstijl, stukken, logo en licenties |
| resources/openings | Vijf lokale TSV-bestanden met ECO-codes |
| tests, qa.py, web/qa.mjs | Python-tests, twee PGN's en een aparte browseromgeving |
| backup.py, benchmark.py, data_study.py | Datakopie, prestatiemeting en leeroefening met CSV |
| setup.ps1, install-engine.ps1, start.bat, start.ps1, stop.ps1 | Installatie en Windows-bediening |
| data, engines, .venv, web/node_modules, web/dist | Lokale gegevens en uitvoer die buiten Git blijven |

## Les 1 · Van een zet naar een stelling

Start met `.venv\Scripts\python.exe src/main.py`. Een chess.Board is een object met toestand. De methode push_san werkt de stelling bij. Een illegale zet geeft een uitzondering. pop maakt de laatste zet ongedaan. chess.js doet vergelijkbaar werk in de browser.

```python
from pathlib import Path
from src.pgn import parse_game

game = parse_game(Path("tests/repetition.pgn").read_text())
board = game.board()
for move in list(game.mainline_moves())[:88]:
    board.push(move)
print(board.fen())
print(board.parse_san("Qc2+").uci())
```

88 halfzetten zijn 44 zetten van beide spelers. Wit is op zet 45 aan de beurt. SAN Qc2+ betekent dat de dame naar c2 gaat en schaak geeft. De bijbehorende UCI-zet is c8c2. FEN bevat de stukken, de speler aan zet, rokaderechten, en-passantveld en tellers. Eén losse FEN vertelt niet of deze stelling al twee keer eerder voorkwam.

Bij schaakmat staat de koning schaak en heeft de speler geen legale zet. Bij pat ontbreekt het schaak. Voor herhaling doorloop je de geschiedenis. In de tweede voorbeeldpartij zegt het PGN-resultaat dat wit won op tijd. De bordstelling kan dan nog volledig speelbaar zijn.

**Oefening** Voeg in een apart oefenbestand Qc2+, Ka1 en Nb3# toe. Controleer is_checkmate(). Gebruik daarna pop en probeer Qb1#. Lees test_all_mates_in_two_on_move_45 om te begrijpen waarom één succesvolle lijn onvoldoende is voor een geforceerde mat.

## Les 2 · Van tekst naar gevalideerde invoer

In src/pgn.py leest parse_game de kopregels, negeert opmerkingen en zijvarianten voor de hoofdreeks en controleert iedere zet. Het commentaar [%clk 00:01:14.5] wordt bewaard zodat node.clock() 74,5 seconden kan geven. Ontbrekende tijden blijven leeg. De parser weigert open partijen, conflicterende uitslagen, illegale zetten en meer dan 500 halfzetten.

fingerprint maakt een herkenningswaarde uit de genormaliseerde gegevens. Dezelfde partij met ander commentaar hoeft niet opnieuw te worden geanalyseerd. Ontbreekt de UTC-starttijd in één versie, dan vergelijkt resolve_key de resterende kenmerken. Twee identieke partijen op dezelfde dag zonder klok kunnen daardoor samenvallen.

In openings.py laadt catalogue eenmaal de lokale Lichess-lijst. headers loopt met één bord door de eerste maximaal zestig halfzetten. Een tuple met zetten is bruikbaar als sleutel in een Python-dictionary. Elke langere overeenkomst verfijnt de openingsnaam. Codes uit de PGN hebben voorrang. Een andere zetvolgorde kan een minder specifieke overeenkomst opleveren.

## Les 3 · Vue en FastAPI

In ASP.NET Core zou je een controller, model binding en een service herkennen. In FastAPI registreert een decorator zoals @app.post("/api/jobs") de route. Het Pydantic-model ImportRequest controleert de in te lezen velden. De functie submit geeft het werk aan Jobs. De sleutel is dat een browser niet tientallen seconden hoeft te wachten op één antwoord.

```mermaid
sequenceDiagram
    participant V as ImportGame.vue
    participant A as FastAPI
    participant J as Jobs
    participant S as Stockfish
    participant D as SQLite
    V->>A: POST /api/jobs met PGN, kleur en ms
    A->>J: Valideer en kijk in de cache
    A-->>V: id en cached
    J->>S: Onderzoek de stellingen
    loop Tot klaar of geannuleerd
      V->>A: GET /api/jobs/{id}
      A-->>V: done, total, game en error
    end
    S-->>J: Evaluaties en varianten
    J->>D: Eén transactie voor alle zetten
    V->>A: GET /api/games
    A-->>V: Partijen en zetten
```

Open de Network-tab van de browser en volg één import. In library.ts gebruikt api de standaardfunctie fetch. In ImportGame.vue vraagt run ongeveer elke 400 ms de voortgang op. queue wacht telkens op de vorige partij. De wachtrij leeft in het tabblad. DELETE zet een stopvlag. De analyse merkt die op tussen stellingen. Stoppen kan dus even duren.

Vue gebruikt ref voor veranderlijke toestand en computed voor een afgeleide waarde. Review.vue bewaart ply als het aantal reeds gespeelde halfzetten. Bij ply 0 gebruik je game.initial. Bij ply 89 is current gelijk aan moves[88]. Board.vue ontvangt een FEN als prop en geeft een gekozen zet via een event terug. Daardoor kan Training.vue hetzelfde bord gebruiken met een andere spelregel.

**Oefening** Volg de kleurkeuze vanaf Profile.vue tot ImportRequest.white. Zoek uit wat null, true en false in deze route betekenen.

## Les 4 · Stockfish en beoordeling

session() in analysis.py start een lokaal programma. python-chess praat met dat programma via Universal Chess Interface. Het onderhandelt over opties, stuurt de stelling en start de zoekactie. De engine meldt onder meer diepte, score en pv, de belangrijkste vervolgvariant. De contextmanager sluit het proces ook bij een fout. De lock voorkomt twee gelijktijdige engines in hetzelfde serverproces.

candidates() vraagt maximaal drie varianten op via multipv. Position bundelt de score, zetten, diepte, kandidaatvarianten en de tweede zoekcontrole. Zo hoef je geen vijf losse velden in dezelfde volgorde door te geven. Een matmelding krijgt een extra zoekactie. De zoekdiepte is het door Stockfish gerapporteerde getal en zegt niets over een garantie dat alle vertakkingen even diep zijn doorgerekend.

De score is steeds vanuit wit. Bij een verandering van +100 naar +250 cp heeft zwart, als zwart de zet deed, 150 cp verloren. Wit zou bij die verandering geen verlies hebben. Voor mat houden we de winnaar en het aantal zetten apart. Bij mat in nul heb je de winnaar nodig om het teken te begrijpen.

classify vertaalt de scores naar een geschatte score tussen 0 en 1. Daling D wordt minstens nul. De nauwkeurigheid is 100 × exp(−4 × straf). Een straf van 0,25 geeft ongeveer 36,8. Beste en gedwongen zetten krijgen 100. Lees [de precieze volgorde en uitzonderingen](ANALYSIS_METHOD.md). De formule is een eigen trainingsmaat en voorspelt geen officiële rating.

**Oefening** Schrijf een test waarin zwart van −120 naar +50 cp gaat. Reken eerst het verlies zelf uit. Vergelijk met de bestaande test voor wit.

## Les 5 · Coach en puzzels

explain gebruikt de gespeelde zet, het bord en de eerste enginezet. annotate in tactics.py bekijkt daarna het veranderde bord. Bij een vork onderzoekt de code bijvoorbeeld welke vijandelijke stukken het verplaatste stuk aanvalt. Een penning wordt gecontroleerd ten opzichte van de eigen koning. Dekking door een gepend stuk is een goed voorbeeld van het verschil tussen geometrische dekking en legaal kunnen terugslaan.

Voor een korte matpuzzel wordt de hoofdvariant werkelijk op een kopie gespeeld. De laatste stelling moet mat zijn. In Training.vue wordt eerst naar een gelijkwaardig berekend alternatief gekeken. Bij nog twee eigen zetten probeert mateInTwo ook elk legaal antwoord van de tegenstander. Alleen als op elk antwoord een matzet bestaat, is de alternatieve route geldig. Bij een gewone tactiek blijft vrijwel gelijkwaardig een tolerantie van 20 cp, geen bewijs van exact dezelfde uitkomst.

Een eigen variant in Review.vue gaat na een korte wachttijd naar /api/variation. De server herbouwt de stelling uit een bestaande partij en maximaal 40 legale vervolgzetten. De resultaten blijven in een cache van maximaal 128 regels. De code schrijft de variant niet in games of moves.

## Les 6 · SQL en relaties

Bekijk [het datamodel](ARCHITECTURE.md). Een foreign key is een verwijzing naar een bestaande rij. De combinatie van game en ply identificeert precies één zet binnen een partij. Daardoor kunnen twee partijen beide een eerste zet hebben. ON DELETE CASCADE ruimt bij verwijdering ook bijbehorende gegevens op. De transactie rond save voorkomt een halve review bij een fout.

Oefen op een back-up en gebruik alleen SELECT.

```sql
SELECT g.id, COUNT(*) AS halfzetten
FROM games AS g
JOIN moves AS m ON m.game = g.id
GROUP BY g.id
ORDER BY g.id;
```

**Oefening** Voeg een voorwaarde toe die alleen de eigen kleur behoudt. Vergelijk de resultaten met de CSV. Lees daarna src/insights.py en volg [het dataleerplan](DATA_LEERPLAN.md). Een sterke fase betekent hier de hoogste waargenomen gemiddelde nauwkeurigheid. Een fase met drie zetten geeft weinig bewijs.

## Les 7 · Kwaliteit en toekomstige hosting

Houd bij een wijziging drie vragen bij. Welke invoer is geldig? Wat moet er gebeuren als de engine stopt? Hoe bewijs ik dat eerder opgeslagen gegevens intact zijn? Draai eerst een gerichte pytest-test, daarna de hele suite, de frontendbuild en qa.py. De browsercontrole gebruikt een aparte database. Nieuwe schermafbeeldingen kunnen verschillen door het tijdsbudget.

In BrowserAnalysis.vue volgt een watcher de stelling. engine.ts start na 200 ms een Web Worker en stuurt UCI-opdrachten. Bij een andere stelling wordt het oude werk afgebroken. De gewone partijreview gebruikt nog steeds Python. IndexedDB kan lokale partijen bewaren. Een optionele Cloudflare Worker kan later kleine samenvattingen synchroniseren. Een native .exe kan daar niet rechtstreeks de rol van de lokale Python-subprocessen overnemen. Zie [de architectuurvergelijking](CLOUDFLARE_DEPLOYMENT.md).

## Leerplanning

| Week | Lees en probeer | Laat zien |
|---|---|---|
| 1 | Les 1 en 2, PGN en legale zetten | Twee verschillende matzetten op hetzelfde bord |
| 2 | Les 3 en 6, API en SQL | Een import van netwerkverzoek tot database |
| 3 | Les 4, UCI en score | Een zelfgeschreven test voor zwart |
| 4 | Les 5, bord en coach | Een tactisch patroon met een positieve en negatieve test |
| 5 | Statistieken en CSV | Eigen grafiek met steekproefgrootte en beperking |
| 6 | Les 7, tests en hosting | Demo van drie minuten en uitleg van één ontwerpkeuze |

De beste eerste eigen wijziging is een kleine test met een bekende stelling. Voorspel het resultaat, voer de test uit en verklaar ieder verschil voordat je de implementatie verandert.
