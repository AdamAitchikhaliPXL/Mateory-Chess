# Overdracht · ontwikkelronde 4A · 1 januari 2027

Werkmap C:/dev/mateory-chess. Werk op feat/analyse-verbeteren vanaf 2c25b6d. Controleer git status -sb en git log -5 --oneline. Alleen Nederlandse commits, geen merge of deployment, geen stageprojecten, €0. Geen betrouwbare vijf-uursmeter zichtbaar. Herstelpunten 7efa04a, d11aab7 en fc69b1b.

## Nu beschikbaar

- De Python-versie op http://127.0.0.1:8765 blijft werken met SQLite en native Stockfish 19. De lokale route /#/browser is het losse oefenbord. De Python-backend en persoonlijke database zijn niet gewijzigd.
- Open de zelfstandige versie op http://127.0.0.1:4174/ voor volledige Game Review. Start na een herstart met npm.cmd --prefix web run preview:browser na de browserbuild. Houd de oorsprong gelijk voor toegang tot dezelfde IndexedDB. De preview draait alleen op loopback zonder API-proxy.
- BrowserAnalysis.vue en FullAnalysis.vue onderscheiden het oefenbord en Analyse starten. Kies wit (standaard), zwart of automatisch via de gebruikersnaam. De analyse gebruikt de PGN in het tekstvak. Zelf gespeelde bordvarianten wijzigen die tekst niet.
- stockfish.ts bestuurt één Stockfish 18 Lite-worker per partij met UCI, maximaal drie kandidaten en hercontrole bij mat. Bij afgebroken MultiPV-uitvoer blijven exacte scores per zet beschikbaar. Een ontbrekende score bij bestmove krijgt één nieuwe zoekactie. gameAnalysis.ts berekent verlies, labels, nauwkeurigheid, materiaal, offers, mat en coach.
- storage.ts gebruikt IndexedDB mateory versie 1. games bevat PGN en evaluaties samen, settings bevat profiel en voorkeuren. Alleen voltooide resultaten vervangen een bestaande partij. Review.vue gebruikt dezelfde interface met WASM voor eigen varianten. Geen gegevensoverdracht tussen Python en IndexedDB.

## Eindcontrole

- .venv/Scripts/python -m pytest -q gaf 40 geslaagd met één bestaande Starlette-waarschuwing over httpx. npm.cmd --prefix web run build en npm.cmd --prefix web run build:browser geslaagd inclusief vue-tsc. .venv/Scripts/python qa.py geslaagd op vijf schermmaten in Firefox zonder onverwachte fouten.
- .venv/Scripts/python compare_browser.py maakt data/browser-reference.json zonder database. node web/qa-browser.mjs gebruikt dat bestand indien aanwezig. Firefox zonder API-verzoeken test invoer, afbreken, vervanging, verwijderen, thema na herladen, review, kandidaten, varianten, dameoffer, mat voor beide kleuren en beide voorbeeldpartijen. Alle berekende kandidaatvarianten legaal nagespeeld.
- Laatste vergelijking met 50 ms per stelling voor beide engines. Repetition gaf 101/101 gelijke FEN, 64 gelijke beste zetten, 73 gelijke labels en 25/26 gelijke matmeldingen. Timeout gaf 63/63, 47, 46 en 8/8. Mat telt na elke halfzet waar minstens één engine mat zag en vereist dezelfde winnaar en afstand. Verschillen per run zijn normaal door tijdgestuurd zoeken en de andere engineversie. Geen garantie op identieke coachteksten of engine-uitkomsten.

## Voor 4B

Vergelijk meer tactische patronen zoals vorken, penningen en ontdekte aanvallen, verfijn coach en PGN-randgevallen. Voeg training, pogingen en statistieken toe als die binnen de volgende opdracht vallen. De browser leest nu alle analyses in. Voor grote bibliotheken zijn apart laden van details en export/herstel wenselijk. Sitegegevens wissen verwijdert IndexedDB. Geen synchronisatie, Chess.com-import of deployment in 4A. Firefox is getest via emulatie, andere browsers en fysieke toestellen nog niet.

---

# Overdracht · derde ontwikkelronde · 1 januari 2027

Werkmap C:/dev/mateory-chess. Blijf op feat/analyse-verbeteren. Beginpunt 0f786a0. Controleer git status -sb en git log -3 --oneline. Alleen Nederlandse commits, geen merge, geen deployment, geen Cloudflare-account, geen stageprojecten, €0. Stop bij 10% resterende vijf-uurscapaciteit indien zichtbaar.

## Actuele stand

- Lokale Python-app opnieuw gestart via start.ps1 -NoBrowser op http://127.0.0.1:8765. Geen migratie of heranalyse van de persoonlijke bibliotheek. Kies Opnieuw analyseren voor de nieuwe tactiekregels. Gebruik stop.ps1 vóór backendwerk.
- Review gebruikt gedeelde materiaalberekening, één index voor de basisstelling en aparte pijllogica. Import scheidt zoekresultaten, voortgang en polling. Hervatten werkt zolang de importpagina openblijft. Annuleren en hervatten met twee nieuwe PGN's en hergebruik van twee bestaande partijen zijn getest met gesimuleerde archieven.
- NL/EN uitgebreid voor foutmeldingen, schermlezers, samenvatting en coach. Engels vat de feiten samen. PGN-velden blijven in de brontaal. Matverificatie vereist dezelfde eerste zet en matscore. Briljant controleert alle getoonde alternatieven, legaal offer, matlengte en antwoord. De beperkte zoekduur blijft een bron van variatie.
- Nieuwe partij → Browseranalyse opent /#/browser. Stockfish.js 18.0.0 Lite single draait in een Web Worker. Statische proef met één stelling tegelijk en PGN-navigatie. Windows blijft Stockfish 19 gebruiken. Lees docs/CLOUDFLARE_DEPLOYMENT.md voor de API-inventaris en broncontrole.

## Controles vanuit de projectmap

- .venv/Scripts/python -m pytest -q gaf 40 geslaagd en één bestaande Starlette-waarschuwing over httpx. pip check en compileall geslaagd.
- npm.cmd --prefix web run build en npm.cmd --prefix web run build:browser geslaagd met vue-tsc. node web/qa-browser.mjs controleerde zonder API de openingsstelling, mat voor zwart, terugbladeren en taalwissel.
- .venv/Scripts/python qa.py geslaagd in Firefox met tijdelijke SQLite. Acht pagina's op 1920×1080, 1366×768, 768×1024, 390×844 en 375×812. Geen onverwachte fouten of horizontale overflow. 44 screenshots onder data/qa-screens. Visuele controle van desktop en mobiel via emulatie.

## Volgende ronde

Begin met volledige browseranalyse per halfzet en vergelijk beide voorbeeldpartijen met Python. Voeg daarna IndexedDB, review, training en statistieken toe. Voor lokaal gebruik blijven paginering van /api/games en hervatten na herladen open. Controleer een fysieke telefoon, een schone Windows-installatie, de corresponderende enginebron en afscherming vóór eventuele distributie. Geen publicatie zonder afzonderlijke toestemming.

---

## Historische overdracht

# Overdracht · tweede ontwikkelronde

## Actuele stand

Werkmap C:\dev\mateory-chess. Branch feat/analyse-verbeteren vanaf 48a2fad op feat/mateory-app. Laatste functionele commit 5e70c86, screenshots c68c99d en documentatie cfd1c40. Controleer het actuele overdrachtspunt met git log -1 --oneline. Geen merge of v1.0.0. De historische sectie onderaan beschrijft de eerdere versie.

De app draait lokaal op http://127.0.0.1:8765. De twee meegeleverde partijen kregen een nieuwe analyse na controle van de SQLite-back-up in data. De partij-ID’s en PGN's zijn behouden. De lokale database bevat geen QA-pogingen.

### Afgerond en gecontroleerd

- De nulmeting gaf 28 tests. Nu 35 geslaagd met één bekende Starlette-waarschuwing over httpx in TestClient. pip check en compileall slaagden. Geen achtergebleven Stockfish-processen bij de eindmeting. Na stop.ps1 en start.ps1 -NoBrowser waren er twee partijen en drie kandidaten op halfzet 89.
- Vite-productiebuild met vue-tsc geslaagd. Firefox via qa.py op 1920×1080, 1366×768, 768×1024, 390×844 en 375×812. Geen onverwachte console- of netwerkfouten. 39 screenshots inclusief Engels. Alleen browseremulatie.
- Variant met Stockfish, drie kandidaten, coach, profiel, puzzel, herstel van instellingen, CSV en wachtrij getest. De wachtrijtest gebruikt twee bestaande PGN's als gesimuleerd archief. De live Chess.com-controle gaf 83 partijen voor 2026-12. Geen volledige maand geanalyseerd. De alternatieve mat 45.Qc2+ Ka1 46.Qb1# werd apart door Firefox geaccepteerd met onderschepte poging om de lokale statistieken intact te houden.
- Back-up en herstel naar een nieuw bestand geautomatiseerd getest. CSV met 83 eigen zetten via data_study.py gelezen. De openingszoekactie daalde van 13,47 naar 1,50 ms mediaan in twee lokale reeksen van 50 metingen. Dit is geen belastingtest van de hele bibliotheek.
- Cloudflare is alleen onderzocht. Geen account, domein, DNS, binding, deployment of betaalde dienst aangepast. Geen GitHub Actions geactiveerd. Alle nieuwe commits in het Nederlands.

### Eerstvolgende taak

Breid de wachtrijtest uit met nieuwe, nog niet opgeslagen partijen en een onderbroken import. Voeg daarna een hervatbaar maandoverzicht toe. Voorkom dat GET /api/games bij grote bibliotheken elke analyse moet laden. Controleer de Engelse detailteksten en bijkomende tactische stellingen. Test op een echte telefoon en een schone Windows-installatie vóór een release.

### Grenzen

Synchronisatie is optioneel bij het openen van de importpagina, met de vijf recentste partijen. Archieven per maand, geen permanente achtergronddienst. De classificatie blijft heuristisch. De Engelse coach vat compacter samen, enkele foutmeldingen en detailteksten blijven Nederlands. De webversie met WASM bestaat nog niet. Geen publicatie zonder toestemming.

### Hervattingsprompt

> Lees eerst de actuele sectie van HANDOVER.md, README.md, docs/LEERGIDS.md en git status -sb. Blijf op feat/analyse-verbeteren. Behoud gebruikerswijzigingen en werk zonder parallelle agents, zonder kosten en alleen binnen Mateory Chess. Test de huidige staat met .venv/Scripts/python -m pytest -q, npm.cmd --prefix web run build en .venv/Scripts/python qa.py. Begin bij de eerstvolgende taak. Werk met Nederlandse commits, geen force push, geen merge of publicatie. Gebruik geen Cloudflare-account. Werk deze overdracht bij.

---

## Historisch overzicht van de eerste versie

### Stand bij de eerste versie

De lokale eerste versie werkt op Windows in C:\dev\mateory-chess. De app draait via start.ps1 op http://127.0.0.1:8765. De twee voorbeeldpartijen staan in data/mateory.db met 101 en 63 halfzetten. Er zijn geen testpogingen in deze bibliotheek. Browserinstellingen zijn lokaal.

De oorspronkelijke repository had geen commits. De bestaande oefening en requirements zijn vastgelegd in a01861f. De lege body van de lus in src/main.py is daarna ingevuld en de mat gecontroleerd. De enige gepushte branch is feat/mateory-app. GitHub wijst HEAD automatisch naar die eerste branch. Er is geen main aangemaakt en geen merge uitgevoerd. De eerste push tot a361948 is gecontroleerd. De remote gebruikt de canonieke hoofdletters Mateory-Chess.

## Geleverd

- Vue-interface met dashboard, geschiedenis, statistieken, import, review, training en instellingen.
- FastAPI, SQLite, strikte PGN-hoofdvariant, Chess.com-archief, cache, annuleren, Stockfish 19 Universal met geverifieerde download, Nederlandse lokale coach.
- Windows-installatie, lokale start en gecontroleerde stop, tests, Nederlandstalige documentatie en 30 screenshots.
- Zie docs/results.md voor de twee partijen, docs/ANALYSIS_METHOD.md voor de eigen score en docs/LEARNING_GUIDE.md voor de leerroute.

## Laatst geslaagde controles

- setup.ps1 inclusief npm ci, vue-tsc en vite build. pip check zonder conflicten. Bestaande Python 3.13-omgeving hergebruikt. Geen test op een geheel schone Windows-installatie.
- start.ps1 -NoBrowser, stop.ps1, herstart, beide PGN’s nog aanwezig, start.bat bij draaiende server, /docs en /api/health. Live archiefopvraag voor chikhalii gaf 50 parseerbare partijen.
- pytest 28 geslaagd met één Starlette-waarschuwing over de toekomstige vervanging van httpx in TestClient. Ook 400 ms aanvullende scan via tests/recheck.py. Drie mat-in-twee-oplossingen op zet 45 volledig nagelopen.
- qa.py met Playwright Firefox in aparte tijdelijke SQLite-database. Ongeldige PGN, bestand en plakken, beide analyses, cache, annulering, zoeken, licht thema na herladen, toetsen, draaien, eigen variant, hint, oplossing, opgeslagen poging en verwijderen. Alle zeven pagina’s op 1920×1080, 1366×768, 768×1024 en 390×844. Geen horizontale pagina-overflow of onverwachte console- en netwerkfouten. Geen fysieke mobiele toestellen getest.

## Hervatten

Werk kosteloos, zonder parallelle agents, betaalde API’s of extra credits. Controleer de gebruiksmeter indien beschikbaar en stop bij 10% resterend. Werk uitsluitend in de projectmap.

```powershell
Set-Location C:\dev\mateory-chess
git status -sb
git log -5 --oneline
git remote -v
.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix web run build
.venv\Scripts\python.exe qa.py
```

qa.py vernieuwt de screenshots met de nieuwe zoekresultaten. Controleer het verschil voor je die commit. Dubbelklik start.bat voor normaal gebruik. Gebruik stop.ps1 vóór backendwijzigingen en maak eerst een kopie van data/mateory.db bij schemawijzigingen. Bij ontbrekende dependencies voer je setup.ps1 uit zoals in README.md.

## Oorspronkelijke wensen vóór de tweede ronde

1. Voeg begrensde MultiPV-verificatie toe voor twijfelachtige matmeldingen en offers. Een verdwenen matmelding bij kort zoeken is geen bewijs dat alle winst verdwijnt. Geen automatische briljant-labels. De lokale uitleg gebruikt regels, geen LLM.
2. Training gebruikt de PV met extra controle op direct mat en mat in twee. Andere gelijkwaardige zetten zijn nog niet volledig herkenbaar. Eigen reviewvarianten krijgen geen live evaluatie.
3. Linkimport werkt alleen binnen de recente openbare archiefselectie. De openingslijst is beperkt. Paginerings- en meertaligheidsondersteuning ontbreken. Profiel en statistieken zijn bedoeld voor één gebruiker.
4. Houd frontend en backend synchroon via web/src/types.ts. Laat bij wijzigingen vooral de kleurtests, beide echte partijen en het opslaan na annulering opnieuw lopen.

## Vervolg op feat/analyse-verbeteren
Startpunt 48a2fad, SQLite-kopie data/voor-analyse-48a2fad.db gecontroleerd. De nulmeting gaf 28 geslaagde tests. Nu zijn MultiPV, tweede matzoekactie, tactische patronen en het endpoint voor gespeelde varianten toegevoegd. 31 tests geslaagd. Volgende stap is de Vue-koppeling. Zie docs/COMMITS.md voor vertalingen.

Na 9b46e9f zijn de drie voorstellen, variantevaluatie, tactische velden, gelijkwaardige puzzelzetten, trainingsschema, klokgegevens, CSV en taalkeuze toegevoegd. Playwright Firefox controleerde vijf schermmaten inclusief 375×812, taalkeuze en variantevaluatie zonder fouten. Nog uit te voeren: archiefimport, datatests en documentatie.

Na 19f8a27 zijn maandarchieven, sequentiële wachtrij, optionele synchronisatie, ECO, CSV-studie en back-up toegevoegd. De decembermaand gaf 83 partijen bij de live controle. 35 backendtests geslaagd. Browsercontrole na het oplossen van de importnavigatie geslaagd, inclusief CSV en wachtrij met twee testpartijen. Volgende stap: eindcontrole en leergids.
