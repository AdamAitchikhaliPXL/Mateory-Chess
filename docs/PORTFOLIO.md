# Mateory Chess in je portfolio

## Voor je cv

**Mateory Chess · persoonlijk leerproject**  
Lokale schaaktrainer met Vue 3, TypeScript, FastAPI en SQLite. Stockfish analyseert gespeelde partijen en vergelijkt maximaal drie zetten. De app zet fouten om in persoonlijke oefeningen. Ontwikkeld met AI-ondersteuning en gecontroleerd met Pytest en Playwright.

## Uitgebreide projectbeschrijving

Ik wilde weten welke schaakkansen ik miste en hoe ik ze opnieuw kon oefenen. Bij een eigen partij bleek dat ik op zet 45 drie verschillende manieren had om mat in twee te geven. Een trainer die alleen de eerste enginezet goedkeurt, zou twee goede antwoorden afwijzen. Mateory gebruikt daarom zowel enginevarianten als controles op legale antwoorden.

De lokale applicatie leest een PGN of een openbaar maandarchief, bepaalt de kleur van de speler en analyseert de hoofdvariant met één begrensd engineproces. De gebruiker kan op het bord eigen ideeën uitproberen zonder de partij te wijzigen. Een lokale coach legt onder andere penningen, dreigingen en gemiste mat uit. Statistieken, een trainingsschema en CSV-export maken de resultaten bruikbaar buiten één partij.

Ik heb de productdoelen, de testpartijen en de gewenste leerervaring aangeleverd. Codex heeft een belangrijk deel van de implementatie, refactoring, tests en documentatie uitgevoerd. Stockfish doet de schaakberekeningen. De classificaties en uitleg zijn projectregels. Ik gebruik de leergids om de code na te lopen en zelfstandig uit te breiden. Vermeld concrete eigen uitbreidingen pas nadat je die zelf hebt gemaakt.

## Concept voor LinkedIn

Wat als mijn schaakfouten mijn volgende training bepalen?

Als student Graduaat Programmeren aan Hogeschool PXL werk ik aan Mateory Chess. Ik combineer Vue, TypeScript, Python en SQL in een lokale schaaktrainer. Een eigen partij leverde meteen een interessant programmeerprobleem op. Op zet 45 waren er drie wegen naar mat in twee. Hoe zorg je dat een puzzel ook een andere juiste oplossing accepteert?

Met Stockfish, python-chess en tests op echte partijen onderzoek ik dat soort vragen. Ik gebruik Codex als ontwikkelhulp en leer de implementatie stap voor stap verklaren en aanpassen. Mijn volgende doel is om mijn eigen partijgegevens te analyseren met Python.

Every move tells a story.

## Demonstratie in drie minuten

1. Toon het dashboard en licht de kleine steekproef toe. De grafiek is geen voorspelling.
2. Open partij 1 bij halfzet 89. Laat de drie matzetten, de markering en een eigen variant zien.
3. Speel een puzzel. Laat zien dat de partij niet verandert. Toon de CSV en één test.
4. Vertel over de navigatiefout na annuleren en waarom de sleutel route.fullPath die oplost.

## Mogelijke interviewvragen

| Vraag | Wat je moet kunnen uitleggen |
|---|---|
| Waarom Python en Vue? | Python heeft python-chess en UCI-ondersteuning. Vue houdt bord, navigatie en formulieren reactief. TypeScript beschrijft het API-contract. |
| Waarom SQLite? | Eén lokale gebruiker, transacties en geen afzonderlijke databaseserver. Veel gelijktijdige schrijvers zouden een andere keuze vragen. |
| Hoe voorkom je dat zwart verkeerd scoort? | Sla de score op vanuit wit en draai het teken voor het verlies van zwart om. Mat krijgt eigen velden. |
| Hoe begrens je rekenwerk? | Invoerlimiet, één worker, tijd per stelling, thread- en hashlimieten en een annuleringsvlag. |
| Waarom geeft Stockfish soms een andere beste zet? | Beperkte tijd, meerdere threads en gelijkwaardige lijnen. Een engine-uitkomst blijft een schatting. |
| Wat is een echte regressietest? | Herhaal een bekend scenario. Laat bij zet 45 alle drie de correcte eerste zetten toe en controleer alle verdedigingen. |
| Wat kan beter? | Een grote bibliotheek wordt nog volledig geladen. Gebruik paginering, een detailendpoint en geaggregeerde SQL-queries. |
| Welke AI heb je zelf getraind? | Geen. Stockfish is een bestaande engine. De coach werkt met lokale regels. Codex hielp programmeren. |

Gebruik bij een sollicitatie alleen onderdelen die je kunt demonstreren en in eigen woorden kunt uitleggen. Publiceer nooit een spelersnaam of screenshot zonder na te gaan wat je wilt delen.
