# Overdracht · 1 januari 2027

## Stand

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

## Openstaande verbeteringen

1. Voeg begrensde MultiPV-verificatie toe voor twijfelachtige matmeldingen en offers. Een verdwenen matmelding bij kort zoeken is geen bewijs dat alle winst verdwijnt. Geen automatische briljant-labels. De lokale uitleg gebruikt regels, geen LLM.
2. Training gebruikt de PV met extra controle op direct mat en mat in twee. Andere gelijkwaardige zetten zijn nog niet volledig herkenbaar. Eigen reviewvarianten krijgen geen live evaluatie.
3. Linkimport werkt alleen binnen de recente openbare archiefselectie. De openingslijst is beperkt. Paginerings- en meertaligheidsondersteuning ontbreken. Profiel en statistieken zijn bedoeld voor één gebruiker.
4. Houd frontend en backend synchroon via web/src/types.ts. Laat bij wijzigingen vooral de kleurtests, beide echte partijen en het opslaan na annulering opnieuw lopen.

## Vervolg op feat/analyse-verbeteren
Startpunt 48a2fad, SQLite-kopie data/voor-analyse-48a2fad.db gecontroleerd. De nulmeting gaf 28 geslaagde tests. Nu zijn MultiPV, tweede matzoekactie, tactische patronen en het endpoint voor gespeelde varianten toegevoegd. 31 tests geslaagd. Volgende stap is de Vue-koppeling. Zie docs/COMMITS.md voor vertalingen.

Na 9b46e9f zijn de drie voorstellen, variantevaluatie, tactische velden, gelijkwaardige puzzelzetten, trainingsschema, klokgegevens, CSV en taalkeuze toegevoegd. Playwright Firefox controleerde vijf schermmaten inclusief 375×812, taalkeuze en variantevaluatie zonder fouten. Nog uit te voeren: archiefimport, datatests en documentatie.

Na 19f8a27 zijn maandarchieven, sequentiële wachtrij, optionele synchronisatie, ECO, CSV-studie en back-up toegevoegd. De decembermaand gaf 83 partijen bij de live controle. 35 backendtests geslaagd. Browsercontrole na het oplossen van de importnavigatie geslaagd, inclusief CSV en wachtrij met twee testpartijen. Volgende stap: eindcontrole en leergids.
