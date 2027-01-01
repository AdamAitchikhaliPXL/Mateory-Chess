# Architectuur

Mateory is een lokale applicatie voor één gebruiker. De browser en de JSON-API delen dezelfde oorsprong. Uvicorn luistert op 127.0.0.1:8765 met één worker. De statische Vue-build staat achter de API-routes. Vue Router gebruikt fragmenten zoals `/#/review/1?ply=89`, zodat vernieuwen geen aparte serverroute vereist.

## Datastroom

1. `web/src/ImportGame.vue` leest geplakte tekst, een PGN-bestand of een selectie uit de openbare Chess.com-archieven. `src/chesscom.py` accepteert alleen gebruikersnamen en vaste archiefpaden. Externe redirects staan uit. Een link wordt lokaal vergeleken met recente resultaten.
2. `POST /api/jobs` ontvangt PGN, gebruikersnaam, kleur, milliseconden en een optionele force-vlag. `src/api.py` verzorgt HTTP, lokale toegangscontrole, validatie en levensduur. `src/pgn.py` leest de hoofdvariant, controleert elke zet en de uitslag. De identiteit is gebaseerd op spelers, datum, UTC-tijd, uitslag, tempo, beginstelling en UCI-zetten.
3. `src/jobs.py` laat één analyse tegelijk toe. Een bestaande partij opent vanuit de cache, ook als het gekozen tijdsbudget anders is. Heranalyse vanuit de geschiedenis vervangt de evaluaties. De gebruiker volgt `GET /api/jobs/{id}` en annuleert via DELETE. De worker kijkt tussen stellingen naar een stopvlag. De laatste honderd taken blijven in het geheugen.
4. `src/analysis.py` start UCI, berekent de hoofdvariant en stopt het proces. `src/coach.py` levert de score, uitleg en puzzelcategorie. De hele analyse wordt in één transactie opgeslagen.
5. `GET /api/games` levert de volledige bibliotheek. `web/src/library.ts` houdt die reactief in het geheugen. Voor duizenden partijen is paginering met aparte detailverzoeken een logische vervolgstap.
6. `Review.vue` speelt opgeslagen FEN-stellingen af. `Board.vue` gebruikt chess.js voor legale invoer. Eigen varianten blijven in het browsergeheugen. `Training.vue` bewaart pogingen via `/api/attempts`. `Overview.vue` berekent statistieken en filters, `Trend.vue` tekent SVG. `types.ts` beschrijft het contract en bewaart de voorkeuren in localStorage.

## SQLite

`src/database.py` bevat SQLAlchemy-modellen. Standaardbestand is `data/mateory.db`. De profielrij bevat de laatst gebruikte importnaam en analysekeuze. Bord, geluid en andere browserinstellingen blijven per browser.

- profiles 1 → n games, games 1 → 1 analyses, games 1 → n moves.
- Een move heeft samengestelde sleutel (game, ply). Ply begint bij 1.
- evaluations verwijst naar de move en de analyse. JSON bevat de evaluatie vóór en na, diepte, variant, label en uitleg.
- puzzles verwijst naar dezelfde move. attempts verwijst naar puzzles. Heranalyse behoudt pogingen op dezelfde halfzet. Verwijderen van de partij verwijdert ook de afgeleide gegevens via foreign keys.

Schema v1 gebruikt SQLite PRAGMA user_version. Voor een volgende versie stop je de app, maak je een kopie van het databasebestand en voeg je in connect een migratiestap toe van v1 naar v2 met expliciete SQL. Verhoog pas daarna user_version en SCHEMA_VERSION. Test zowel een nieuw bestand als de kopie. Een hogere onbekende versie wordt geweigerd.

## Grenzen

Geen netwerkdienst voor andere gebruikers. Geen accounts, authenticatie of versleutelde database. Deel de lokale poort niet. Alleen expliciet ophalen bij Chess.com gebruikt tijdens normaal gebruik internet. De analyses en coach werken lokaal. De instellingen en database zijn niet aan elkaar gekoppeld als afzonderlijke gebruikersprofielen.
