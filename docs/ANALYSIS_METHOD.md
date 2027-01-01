# Hoe Mateory een zet beoordeelt

De implementatie staat in [analysis.py](../src/analysis.py) en [coach.py](../src/coach.py). Dit zijn eigen trainingsheuristieken. De cijfers zijn niet uitwisselbaar met Chess.com of Lichess.

## Stellingen

Eén Stockfish-proces krijgt de beginstelling en daarna iedere gespeelde halfzet met geschiedenis. De analyse na een zet is ook de analyse vóór de volgende zet. Het zoekbudget is 50, 150 of 600 ms per stelling, handmatig 20 tot 2.000 ms. De bereikte diepte verschilt per zoekactie. We bewaren maximaal twaalf halfzetten van de hoofdvariant. Meerdere threads en de tijdslimiet kunnen verschillende resultaten geven.

Een positieve evaluatie is voordelig voor wit. Honderd centipawns (cp) is ongeveer één pion. Voor de speler aan zet gebruiken we teken s = +1 voor wit en −1 voor zwart.

- Verlies in cp = max(0, s × (cp vóór − cp na)). Bij een matwaarde is dit veld leeg.
- Geschatte score P = 1 / (1 + exp(−clamp(s × cp, −4000, 4000) / 250)). Deze S-curve drukt grote verschillen in al gewonnen stellingen samen. Dit is geen op rating gekalibreerde winstkans.
- Bij mat heeft de winnende partij P = 1 en de verliezende P = 0. Het teken geeft de winnaar aan, met een apart winnaarveld voor mat in nul.
- Daling D = max(0, P vóór − P na). De API toont drop als 100 × D.
- Bij pat, automatisch remise of een als remise geëindigde derde herhaling is de score nul cp. Een tijdsuitslag blijft los van de evaluatie van het bord.

## Classificatie in volgorde van prioriteit

| Label | Voorwaarde |
|---|---|
| Geforceerde zet | Eén legale keuze |
| Beste zet | Eerste zet uit de gevonden hoofdvariant |
| Gemiste schaakmat | Eigen mat verdwijnt uit de zoekresultaten |
| Gemiste kans | Eigen mat blijft, maar het aantal resterende eigen zetten daalt niet |
| Blunder | Mat toegestaan of D ≥ 0,25 |
| Gemiste kans | P vóór ≥ 0,70 en P na < 0,55 |
| Fout | D ≥ 0,12 |
| Onnauwkeurigheid | D ≥ 0,05 |
| Uitstekend | D < 0,015 |
| Goede zet | Overige gevallen |

Beste en geforceerde zetten krijgen 100. Anders is de zetnauwkeurigheid 100 × exp(−4 × straf), afgerond op één decimaal. Straf is de grootste van D en eventuele minima van 0,03 bij vertraagd mat, 0,12 bij verloren mat en 0,25 bij toegestaan mat. De partijscore is het rekenkundig gemiddelde van je eigen zetten. Het dashboard geeft iedere partij evenveel gewicht. De foutenteller in de geschiedenis telt fouten, blunders en gemiste matten.

Een verdwenen matroute kan ook een zoekbeperking zijn. Een nieuwe matmelding verderop in dezelfde aanval kan dus meerdere gemiste routes opleveren. Stockfish geeft per stelling maximaal drie varianten (MultiPV). Bij een gevonden mat of een mat in de vorige stelling volgt een tweede zoekactie met tweemaal het budget, minimaal 120 en maximaal 3000 ms. De laatste zoekactie telt. Dit is geen wiskundig bewijs van de afwezigheid van mat.

Voor beste en gedwongen zetten tellen we zoekruis als nul verlies. Bij andere zetten blijft het verschil tussen de twee stellingen leidend. Een kandidaat binnen 20 cp of met precies dezelfde matwaarde geldt in de puzzel als gelijkwaardig. Voor het label Gelijkwaardig eisen we bovendien hooguit drie procentpunten daling en geen gemiste of toegelaten mat. Bij normale scores is de straf ook minimaal min(0,06, cp-verlies / 5000).

Een aangenomen offer vereist dat het net verplaatste stuk wordt geslagen en dat na de volgende eigen zet nog materiaal ontbreekt. Dit beschrijft de variant, geen intentie. Briljant is voorbehouden aan een opnieuw onderzochte eerste keuze met minstens twee punten offer, een matlijn tot het werkelijk bereikte mat, dezelfde eerste twee vervolgzetten na de zet en geen gevonden eigen mat bij de tweede keuze. Deze conservatieve regel mist ook mooie offers.

## Coach en training

Materiaal telt pion 1, paard en loper 3, toren 5, dame 9. Bij hoogstens 20 punten aan stukken zonder pionnen is het eindspel begonnen. Anders begint het middenspel na zet 10. De openingsnaam komt uit de PGN of de langste overeenkomst in de lokale CC0-lijst van Lichess.

De lokale coach benoemt zichtbare kenmerken, zoals schaak, slaan en een ongedekt doelwit in het berekende antwoord. Dekking is geometrisch en houdt geen rekening met alle penningen. Voor materiaalwinst vergelijkt hij het materiaal na maximaal vier halfzetten van de variant. De categorieën zijn oefensuggesties.

Bij mat in 1–3 moet de berekende variant werkelijk eindigen in schaakmat. De gebruiker speelt de eigen zetten, de app speelt de tegenzetten. De puzzel accepteert ook de gelijkwaardig beoordeelde MultiPV-kandidaten. Een alternatieve matlijn moet daadwerkelijk mat bereiken. Naast direct mat accepteert de app ook een andere route met nog twee eigen zetten als na elk legaal antwoord mat in één mogelijk is. Bij overige opdrachten oefen je de eerste enginezet. Er kan meer dan één goede oplossing zijn. Een afwijking telt als een mislukte poging, een volledig gespeelde oplossing als geslaagd. Hints zijn toegestaan.
