# Architectuur

Mateory is een lokale applicatie voor één gebruiker. De browser en de JSON-API delen dezelfde oorsprong. Uvicorn luistert op 127.0.0.1:8765 met één worker. De statische Vue-build staat achter de API-routes. Vue Router gebruikt fragmenten zoals `/#/review/1?ply=89`, zodat vernieuwen geen aparte serverroute vereist.

## Datastroom

1. `web/src/ImportGame.vue` leest geplakte tekst, een PGN-bestand of een selectie uit de openbare Chess.com-archieven. `src/chesscom.py` accepteert alleen gebruikersnamen en vaste archiefpaden. Externe redirects staan uit. Een link wordt lokaal vergeleken met recente resultaten.
2. `POST /api/jobs` ontvangt PGN, gebruikersnaam, kleur, milliseconden en een optionele force-vlag. `src/api.py` verzorgt HTTP, lokale toegangscontrole, validatie en levensduur. `src/pgn.py` leest de hoofdvariant, controleert elke zet en de uitslag. De identiteit is gebaseerd op spelers, datum, UTC-tijd, uitslag, tempo, beginstelling en UCI-zetten.
3. `src/jobs.py` laat één analyse tegelijk toe. Een bestaande partij opent vanuit de cache, ook als het gekozen tijdsbudget anders is. Heranalyse vanuit de geschiedenis vervangt de evaluaties. Bij maandimport wacht de Vue-wachtrij per partij tot een resultaat of fout. De gebruiker volgt `GET /api/jobs/{id}` en annuleert via DELETE. De worker kijkt tussen stellingen naar een stopvlag. De laatste honderd taken blijven in het geheugen.
4. `src/analysis.py` start UCI, berekent de hoofdvariant en stopt het proces. `src/coach.py` levert de score, uitleg en puzzelcategorie. De hele analyse wordt in één transactie opgeslagen.
5. `GET /api/games` levert de volledige bibliotheek. `web/src/library.ts` houdt die reactief in het geheugen. Voor duizenden partijen is paginering met aparte detailverzoeken een logische vervolgstap.
6. `Review.vue` speelt opgeslagen FEN-stellingen af. `Board.vue` gebruikt chess.js voor legale invoer. De browser stuurt eigen varianten naar de lokale engine voor een tijdelijke evaluatie. De database bewaart die varianten niet. `Training.vue` bewaart pogingen via `/api/attempts`. `Overview.vue` berekent statistieken en filters, `Trend.vue` tekent SVG. `types.ts` beschrijft het contract en bewaart de voorkeuren in localStorage.

## SQLite

`src/database.py` bevat SQLAlchemy-modellen. Standaardbestand is `data/mateory.db`. De profielrij bevat de laatst gebruikte importnaam en analysekeuze. Bord, geluid en andere browserinstellingen blijven per browser.

- profiles 1 → n games, games 1 → 1 analyses, games 1 → n moves.
- Een move heeft samengestelde sleutel (game, ply). Ply begint bij 1.
- evaluations verwijst naar de move en de analyse. JSON bevat de evaluatie vóór en na, diepte, variant, label en uitleg.
- puzzles verwijst naar dezelfde move. attempts verwijst naar puzzles. Heranalyse behoudt pogingen op dezelfde halfzet. Verwijderen van de partij verwijdert ook de afgeleide gegevens via foreign keys.

Schema v1 gebruikt SQLite PRAGMA user_version. Voor een volgende versie stop je de app, maak je een kopie van het databasebestand en voeg je in connect een migratiestap toe van v1 naar v2 met expliciete SQL. Verhoog pas daarna user_version en SCHEMA_VERSION. Test zowel een nieuw bestand als de kopie. Een hogere onbekende versie wordt geweigerd.

## Grenzen

Geen netwerkdienst voor andere gebruikers. Geen accounts, authenticatie of versleutelde database. Deel de lokale poort niet. Chess.com wordt benaderd bij een archiefopvraag of na inschakelen van synchronisatie bij het openen van import. De analyses en coach werken lokaal. De instellingen en database zijn niet aan elkaar gekoppeld als afzonderlijke gebruikersprofielen.

## Relaties

```mermaid
erDiagram
 PROFILES ||--o{ GAMES : bewaart
 GAMES ||--|| ANALYSES : heeft
 GAMES ||--|{ MOVES : bevat
 ANALYSES ||--|{ EVALUATIONS : bevat
 MOVES ||--|| EVALUATIONS : beoordeeld
 MOVES ||--o| PUZZLES : levert
 PUZZLES ||--o{ ATTEMPTS : registreert
```

De versie blijft 1. De nieuwe velden lines, marks, detail, clock en verified passen in evaluations.details. Een gebruiker kan bestaande partijen heranalyseren om de extra gegevens toe te voegen.

- POST /api/variation reconstrueert de positie uit game, ply en maximaal 40 UCI-zetten. De begrensde cache in variation.py is alleen procesgeheugen.
- GET /api/chess/{username}?month=index levert beschikbare maanden. Een waarde als 2026-12 geeft het gevalideerde archief van die maand. De cache bewaart maximaal vier resultaten gedurende vijf minuten. De server leest hooguit 16 MiB per antwoord. De browser verwerkt de wachtrij op volgorde en stopt na drie fouten of annuleren.
- GET /api/profile berekent de fasescores en een schema van maximaal drie dagen, telkens maximaal vijf oefeningen. GET /api/export.csv levert de eigen zetten en neutraliseert mogelijke spreadsheetformules in tekstvelden.
- De taalkeuze in types.ts stuurt i18n.ts. De oorspronkelijke labels blijven stabiel voor opslag, filters en tellingen. De UI vertaalt ze pas bij weergave.
