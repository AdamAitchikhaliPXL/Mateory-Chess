# Mateory Chess

*Every move tells a story.*

Een lokale Nederlandstalige schaaktrainer voor **afgelopen partijen**. Importeer je partij, onderzoek de grootste evaluatieverschillen en speel de gemiste kansen zelf uit. Er is geen account, betaalde API of externe AI nodig.

![Game Review](docs/screens/review-1366.png)

## Starten op Windows x64

1. Gebruik Python 3.13 met pip en Node.js 24 met npm. Zorg dat `python` en `npm.cmd` op PATH staan.
2. Dubbelklik op **start.bat**. De eerste keer zijn internet en wat geduld nodig voor de Python-pakketten, npm-pakketten en de officiële Stockfish 19 Universal-download met SHA-256-controle.
3. Open zo nodig [Mateory](http://127.0.0.1:8765). Kies **Nieuwe partij** en importeer bijvoorbeeld [de partij met herhaling](tests/repetition.pgn). De standaardnaam is chikhalii. Bij een onbekende speler kies je zelf wit of zwart.
4. Gebruik links en rechts om door de partij te lopen. **Beste zet** toont de stelling vóór de gespeelde zet met een pijl. Verplaats een stuk om een eigen variant te proberen. Klik **Terug naar de partij** om de variant te verlaten.

De Windows-scripts gebruiken één lokale server voor de frontend en de API. Stoppen, handmatig installeren of starten zonder browser kan vanuit PowerShell in de projectmap.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\start.ps1 -NoBrowser
```

De uitvoeringsoptie geldt alleen voor het gestarte PowerShell-proces. De stopopdracht geeft uitsluitend een signaal aan de Mateory-launcher. Bij problemen kijk je in `data/server.log`. Controleer poort 8765, het pad naar Python en de beschikbaarheid van Stockfish. Na een update voer je setup opnieuw uit.

## Mogelijkheden

- PGN plakken of uploaden, maximaal 256 KiB en 500 halfzetten. Alleen standaardschaak met definitieve uitslag. Chess.com-import gebruikt op verzoek de openbare Published Data API. Links worden alleen herkend binnen de maximaal 50 recente partijen van de gevonden archiefmaand.
- Analyseprofielen, voortgang, annuleren, automatische kleur, opgeslagen analyses en expliciete heranalyse.
- Interactief bord met klik- en sleepbediening, promotie, oriëntatie, evaluatiegrafiek, hoofdvariant, coach, leerpunten en afspeelsnelheid.
- Dashboard, resultaten per kleur en tempo, openingen, rating, nauwkeurigheid, filters, PGN-export en verwijderen met bevestiging.
- Persoonlijke puzzels, hints, matreeksen en lokaal opgeslagen pogingen. Drie bordthema's, twee stuksets, donker en licht thema, animaties en zetgeluid.

![Dashboard](docs/screens/dashboard-1366.png)

[Mobiele review](docs/screens/review-390.png) · [Training](docs/screens/training.png) · [Statistieken](docs/screens/stats-1366.png) · [Alle schermafbeeldingen](docs/screens/)

## Instellingen en gegevens

Optioneel kun je `.env.example` kopiëren naar `.env`. Standaard gebruikt de engine twee threads en 128 MB hash. Grenzen zijn 1–8 threads en 16–512 MB. STOCKFISH_PATH accepteert een absoluut pad of een pad vanaf de projectmap. Gebruik alleen een vertrouwde lokale engine.

De SQLite-database staat in `data/mateory.db`. Stop de app voordat je een reservekopie maakt. De browser bewaart je voorkeuren. Alleen het expliciet opvragen van partijen deelt een gebruikersnaam met Chess.com. Er is geen telemetrie of externe coach. Gebruik de applicatie uitsluitend lokaal.

## Ontwikkeling

Getest op Windows met Python 3.13.17, python-chess 1.999 (chess 1.11.2), FastAPI 0.170.9, SQLAlchemy 2.1.10, Pydantic 2.14.4, Uvicorn 0.58.0 en Stockfish 19. Frontend met Node 24.13.0, npm 11.6.2, Vue 3.5.48, Vue Router 4.6.5, TypeScript 5.9.3, Vite 7.3.8, Lucide Vue, chess.js 1.4.0 en Inter. Exacte versies in requirements.lock en web/package-lock.json.

```powershell
.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix web run build
web\node_modules\.bin\playwright.cmd install firefox
.venv\Scripts\python.exe qa.py
```

De browsercontrole gebruikt een tijdelijke database en vernieuwt de screenshots met de twee voorbeeldpartijen. Zoekresultaten kunnen per run variëren. Voor hot reload start je de lokale app en daarna `npm.cmd --prefix web run dev`. Vite stuurt /api door naar poort 8765. Zie ook [OpenAPI](http://127.0.0.1:8765/docs).

## Verder lezen

- [Architectuur, schema en migraties](docs/ARCHITECTURE.md)
- [Leerroute met oefeningen](docs/LEARNING_GUIDE.md)
- [Rekenregels en beperkingen](docs/ANALYSIS_METHOD.md)
- [Onderzoek van de twee partijen](docs/results.md)
- [Status en hervatten](HANDOVER.md)

## Roadmap

Vergelijk meerdere enginevarianten op kritieke momenten, verifieer meer gelijkwaardige puzzeloplossingen, breid de openingsherkenning uit en voeg paginering toe voor grote bibliotheken. Engelse vertaling en uitgebreidere tactische uitleg zijn vervolgstappen.

## Bronnen en licenties

De engine wordt afzonderlijk gedownload van [official-stockfish/Stockfish, sf_19](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19). De [bijbehorende broncode](https://github.com/official-stockfish/Stockfish/tree/sf_19) is beschikbaar onder GPLv3. De projectrepository bevat geen enginebinary. De stuksets Cburnett en Merida komen uit Lichess en vallen onder GPLv2 of later. Zie [credits](web/public/pieces/NOTICE.txt) en [licentie](web/public/pieces/LICENSE.txt). Inter wordt lokaal geladen onder OFL-1.1. python-chess is GPLv3+, chess.js BSD-2-Clause, Vue en FastAPI gebruiken MIT. Chess.com is een optionele externe databron, zonder aanmelding of betaalde sleutel.
