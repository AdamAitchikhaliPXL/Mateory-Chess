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

## Browseranalyse

Open **Nieuwe partij → Browseranalyse** of [het analysebord](http://127.0.0.1:8765/#/browser). Speel zetten of plak een PGN. Stap met de pijlen door de partij. Een nieuwe zet vervangt het vervolg in dit scherm. Stockfish 18 Lite rekent in een Web Worker per stelling met 500 ms zoektijd. De score geldt voor wit. De browser bewaart de partij niet. De gewone import blijft de lokale Python-versie met Stockfish 19 en SQLite gebruiken.

### Zelfstandige Game Review zonder Python

Voer deze opdrachten uit vanuit de projectmap na installatie van de webpakketten.

```powershell
npm.cmd --prefix web run build:browser
npm.cmd --prefix web run preview:browser
```

Open [de browsereditie](http://127.0.0.1:4174/). Plak een afgelopen PGN of kies een bestand. Selecteer kleur en profiel en kies **Analyse starten**. **PGN laden** is alleen bedoeld voor het oefenbord. De volledige analyse opent automatisch in Game Review. Met de pijltoetsen volg je de partij. Klik een kandidaat aan of speel zelf een variant. Via Browseranalyse kom je terug bij je opgeslagen partijen.

IndexedDB bewaart partijen met hun analyse en instellingen per browserprofiel en oorsprong. Gebruik hetzelfde adres en dezelfde poort. Het wissen van sitegegevens verwijdert ook je partijen. Bewaar originele PGN's apart. Een nieuwe analyse met dezelfde spelers, datum, uitslag, tijdcontrole, UTC-tijd, beginstelling en zetten vervangt de vorige na voltooiing. Annuleren bewaart het oude resultaat.

Voor de vergelijking voer je vanuit de projectmap `.venv/Scripts/python compare_browser.py` en daarna `node web/qa-browser.mjs` uit. De referentie komt in data/browser-reference.json. Zonder dat bestand draait uitsluitend de browsertest. De test gebruikt een tijdelijk Firefox-profiel en een aparte poort.

[Stockfish.js 18.0.0](https://github.com/nmrugg/stockfish.js/tree/v18.0.0) valt onder [GPLv3](web/public/stockfish-license.txt). Zie de [DEV-controle](docs/CLOUDFLARE_DEPLOYMENT.md) voor de beperkingen van deze build.

## Mogelijkheden

- PGN plakken of uploaden, maximaal 256 KiB en 500 halfzetten. Alleen standaardschaak met definitieve uitslag. Chess.com-import gebruikt op verzoek de openbare Published Data API. Kies de 50 meest recente partijen of haal de archieflijst op en kies een volledige maand. Een link wordt binnen de selectie gezocht. Bij meerdere maanden herhaal je de import per maand. De wachtrij verwerkt de selectie één voor één zolang het scherm open blijft.
- Analyseprofielen, voortgang, annuleren, automatische kleur, opgeslagen analyses en expliciete heranalyse.
- Interactief bord met klik- en sleepbediening, promotie, oriëntatie, evaluatiegrafiek, maximaal drie enginevarianten, eigen zetten met lokale herevaluatie, tactische coach, leerpunten en afspeelsnelheid.
- Dashboard, resultaten per kleur en tempo, openingen, rating, nauwkeurigheid, filters, PGN-export en verwijderen met bevestiging.
- Persoonlijke puzzels, hints, matreeksen en lokaal opgeslagen pogingen. Persoonlijk trainingsschema, klokgegevens indien beschikbaar, ECO-codes en CSV-export. Nederlands is de standaard. Een Engelse weergave is beschikbaar onder Instellingen. Drie bordthema's, twee stuksets, donker en licht thema, animaties en zetgeluid.

![Dashboard](docs/screens/dashboard-1366.png)

[Mobiele review](docs/screens/review-390.png) · [Training](docs/screens/training.png) · [Statistieken](docs/screens/stats-1366.png) · [Alle schermafbeeldingen](docs/screens/)

## Technische keuzes

Vue beheert bord en invoer. FastAPI valideert partijen en geeft direct een taaknummer terug. De lokale Stockfish-worker bewaakt het rekenbudget. SQLite bewaart pas een resultaat als alle zetten verwerkt zijn. De coach leidt zijn teksten af uit legale zetten, geen externe AI-aanroep. De browser kan varianten onderzoeken zonder de gespeelde zetten te veranderen.

```mermaid
flowchart LR
 Vue[Vue en chess.js] <-->|HTTP op localhost| API[FastAPI]
 API --> Taken[Analysewachtrij]
 Taken <-->|UCI| Stockfish
 Taken --> Coach[Python en python-chess]
 Coach --> DB[(SQLite)]
 API <--> DB
 API -->|Optioneel| Archief[Chess.com]
```

[Datamodel](docs/ARCHITECTURE.md) · [Analyse in het Engels](docs/screens/review-en.png) · [Klein mobiel scherm](docs/screens/review-375.png)

## Instellingen en gegevens

Optioneel kun je `.env.example` kopiëren naar `.env`. Standaard gebruikt de engine twee threads en 128 MB hash. Grenzen zijn 1–8 threads en 16–512 MB. STOCKFISH_PATH accepteert een absoluut pad of een pad vanaf de projectmap. Gebruik alleen een vertrouwde lokale engine.

De SQLite-database staat in `data/mateory.db`. Stop de app voordat je een reservekopie maakt. De browser bewaart je voorkeuren. Alleen de archiefopvraag deelt een gebruikersnaam met Chess.com. Optionele synchronisatie staat uit. Als je deze aanzet worden bij het openen van Nieuwe partij de vijf recentste openbare partijen opgehaald en ontbrekende analyses gestart. De lokale server voert geen geplande achtergrondpolling uit. Er is geen telemetrie of externe coach. Gebruik de applicatie uitsluitend lokaal.

### Back-up en herstel

Voer `.venv\Scripts\python.exe backup.py` uit. Het script maakt een gedateerde kopie in data en controleert SQLite. Bewaar ook een kopie op een veilige andere locatie. Stop de server vóór herstel. Gebruik `.venv\Scripts\python.exe backup.py --herstel data/backup-JJJJMMDD-UUMMSS.db` met de echte bestandsnaam. Dit maakt een nieuw bestand en laat de bestaande database staan. Stel DB_URL in je lokale .env tijdelijk in op sqlite:///data/hersteld-JJJJMMDD-UUMMSS.db met de nieuwe naam. Start en controleer de partijen en pogingen. Voor terugkeer stop je opnieuw en herstel je de vorige DB_URL. Gebruik alleen eigen vertrouwde kopieën. Het script bewaart geen browserinstellingen.

## Ontwikkeling

Getest op Windows met Python 3.13.17, python-chess 1.999 (chess 1.11.2), FastAPI 0.170.9, SQLAlchemy 2.1.10, Pydantic 2.14.4, Uvicorn 0.58.0 en Stockfish 19. Frontend met Node 24.13.0, npm 11.6.2, Vue 3.5.48, Vue Router 4.6.5, TypeScript 5.9.3, Vite 7.3.8, Lucide Vue, chess.js 1.4.0 en Inter. Exacte versies in requirements.lock en web/package-lock.json.

```powershell
.venv\Scripts\python.exe -m pytest -q
npm.cmd --prefix web run build
web\node_modules\.bin\playwright.cmd install firefox
.venv\Scripts\python.exe qa.py
```

De browsercontrole gebruikt een tijdelijke database en schrijft de screenshots naar `data/qa-screens`. Zoekresultaten kunnen per run variëren. Voor hot reload start je de lokale app en daarna `npm.cmd --prefix web run dev`. Vite stuurt /api door naar poort 8765. Zie ook [OpenAPI](http://127.0.0.1:8765/docs).

## Verder lezen

- [Architectuur, schema en migraties](docs/ARCHITECTURE.md)
- [Begin hier met de nieuwe leergids](docs/LEERGIDS.md)
- [Data-analyse en oefeningen](docs/DATA_LEERPLAN.md)
- [Portfolio en sollicitatievoorbereiding](docs/PORTFOLIO.md)
- [Cloudflare-onderzoek zonder deployment](docs/CLOUDFLARE_DEPLOYMENT.md)
- [Nederlandse voorstellen voor eerdere commits](docs/COMMITS.md)
- [Rekenregels en beperkingen](docs/ANALYSIS_METHOD.md)
- [Onderzoek van de twee partijen](docs/results.md)
- [Status en hervatten](HANDOVER.md)

## Roadmap

1. Analyse en coach. Meer gecontroleerde offertests en verdedigingen, vooral bij diepere matpuzzels. Een enginebudget is geen bewijs dat een mat niet bestaat.
2. Interface. De Engelse coach vat de gevonden feiten korter samen. Testen op fysieke mobiele apparaten.
3. Data. Paginering, een hervatbare wachtrij voor meerdere maanden en eigen data-oefeningen. De huidige API laadt de volledige bibliotheek. Openingen werken met zetvolgorde en kunnen transposities missen.
4. Kwaliteit. Schone Windows-installatie en optionele CI na controle van de kostengrens. Bijgewerkte analyses ontstaan via Opnieuw analyseren. Oude gecachte analyses bevatten mogelijk nog geen varianten.
5. Hosting. Controleer het volledige bronpakket en de toegangsrechten voor de WASM-proef. Geen livegang of definitieve release zonder toestemming.

## Bronnen en licenties

De engine wordt afzonderlijk gedownload van [official-stockfish/Stockfish, sf_19](https://github.com/official-stockfish/Stockfish/releases/tag/sf_19). De [bijbehorende broncode](https://github.com/official-stockfish/Stockfish/tree/sf_19) is beschikbaar onder GPLv3. De projectrepository bevat geen enginebinary. De stuksets Cburnett en Merida komen uit Lichess en vallen onder GPLv2 of later. Zie [credits](web/public/pieces/NOTICE.txt) en [licentie](web/public/pieces/LICENSE.txt). Inter wordt lokaal geladen onder OFL-1.1. python-chess is GPLv3+, chess.js BSD-2-Clause, Vue en FastAPI gebruiken MIT. Chess.com is een optionele externe databron, zonder aanmelding of betaalde sleutel.

De ECO-gegevens komen uit [Lichess chess-openings onder CC0](resources/openings/README.md). De [Chess.com PubAPI](https://support.chess.com/en/articles/9650547-what-is-the-pubapi-and-how-do-i-use-it) wordt serieel aangesproken met tijdelijke cache. Lucide gebruikt ISC met aanvullende vermeldingen voor oorspronkelijke pictogrammen. Zie ook [Lucide](https://lucide.dev/license), [SQLAlchemy](https://github.com/sqlalchemy/sqlalchemy/blob/main/LICENSE) en [Playwright](https://github.com/microsoft/playwright/blob/main/LICENSE).
