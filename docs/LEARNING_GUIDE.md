# Leerroute voor Adam

## 1. Begin bij je eigen programma

Voer `.venv\Scripts\python.exe src\main.py` uit. De oorspronkelijke for-lus had een lege body. Met `board.push_san(move)` verwerk je nu iedere zet. Na Qxf7# staat zwart mat. Probeer vóór elke zet `print(board.fen())`. FEN beschrijft een stelling, inclusief wie aan zet is, rokaderechten, en passant en tellers.

Een zet heeft verschillende schrijfwijzen. SAN is leesbaar voor schakers, bijvoorbeeld Qc2+. UCI gebruikt de velden, zoals c8c2. Na een promotie komt nog een letter, zoals a7a8q.

## 2. Lees een partij

Open `src/pgn.py` naast `tests/repetition.pgn`. Een PGN heeft kopregels tussen vierkante haken en daarna de zetten. De parser negeert opmerkingen en zijvarianten en laat python-chess de hoofdvariant controleren. Probeer dit vanuit een Python-shell in de projectmap.

```python
from pathlib import Path
from src.pgn import parse_game

game = parse_game(Path("tests/repetition.pgn").read_text())
board = game.board()
for move in list(game.mainline_moves())[:88]:
    board.push(move)
print(board)
print([board.san(m) for m in board.legal_moves])
```

Na 88 halfzetten begint wits 45e zet. Bestudeer nu de test `test_all_mates_in_two_on_move_45`. Met push en pop bezoek je elke mogelijke verdediging en keer je terug. Waarom moet je pat uitsluiten als je controleert of alle antwoorden mat toelaten?

## 3. Vraag Stockfish om advies

Lees `session`, `search` en `analyze` in `src/analysis.py`. Stockfish is een afzonderlijk programma. Via Universal Chess Interface wisselen beide programma’s tekstregels uit. python-chess regelt de handshake, zet opties, stuurt de positie en een zoekopdracht en leest score, diepte en de beste reeks zetten (PV).

De score van de engine heeft een perspectief. Met `.white()` normaliseer je dit. Daalt wit van +100 naar −100 cp, dan verliest wit bij een witte zet 200 cp. Bij een zwarte zet is diezelfde verandering gunstig voor zwart. Volg dat via `classify` in `src/coach.py` en de [rekenregels](ANALYSIS_METHOD.md).

## 4. Volg één HTTP-verzoek

Open de lokale [API-documentatie](http://127.0.0.1:8765/docs). Probeer GET /api/health en GET /api/games. Zoek in `ImportGame.vue` naar submit. Het eerste antwoord bevat een taaknummer. Vue vraagt vervolgens de voortgang op. De achtergrondtaak in jobs.py laat de HTTP-server vrij om op andere verzoeken te reageren.

In database.py betekent een SQLAlchemy Session een werkeenheid voor databasebewerkingen. De transactie in save zorgt dat de partij, zetten en evaluaties samen worden opgeslagen. Bij een fout wordt de transactie teruggedraaid. Bekijk de tabellen met de ingebouwde Python-module sqlite3 en open het bestand desgewenst alleen-lezen.

## 5. Van data naar scherm

Begin bij `web/src/main.ts`, daarna App.vue, library.ts en Review.vue. Een ref bewaart veranderlijke toestand zoals ply. Een computed berekent er een waarde uit, zoals de actieve zet. Board.vue ontvangt de huidige FEN als prop en stuurt een legale zet als event terug. Hierdoor kan hetzelfde bord ook voor puzzels dienen.

## Oefeningen

1. Voeg de Pirc-verdediging toe aan OPENINGS vóór de algemene e4-regel. Test een partij die begint met 1.e4 d6 2.d4 Nf6 3.Nc3 g6.
2. Maak in Trend.vue een vierde metriek voor het aantal gemiste matroutes. Controleer het resultaat tegen de lijst in Review.vue.
3. Schrijf een regressietest waarin zwart een betere stelling weggeeft. Voorspel eerst het teken van de score en het verlies in cp.
4. Verplaats de Nederlandse teksten per component naar een woordenboek met een taalcode. Begin bij Profile.vue.
