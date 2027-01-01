# Twee partijen van 31 december 2026

De onderstaande oorspronkelijke cijfers komen uit de via Firefox geïmporteerde partijen, Stockfish 19 Universal, 150 ms per stelling, 2 threads, 128 MB hash. Daarnaast is een zelfstandige tweede zoekronde met 400 ms uitgevoerd met `tests/recheck.py`. Vooral lange matlijnen verschillen. De percentages hieronder zijn Mateory-scores.

## chikhalii – jack-is-him-at

101 halfzetten, ½–½. De eindstelling na 51.Qc8 is voor de derde keer bereikt. De PGN noemt herhaling. Wit scoorde 83,1%. De grootste dalingen voor wit waren 51.Qc8 (50 procentpunten inclusief de remise), 5.Nxe4 (34,32) en 4.Nf3 (13,87). Voor zwart was 21...Kd7 de grootste terugval (75,22).

Bij de standaardrun verdween een berekende witte mat na zet 31, 32, 33, 38 en 51. Een concrete kans was 31.Qxc6+ Kb4 32.Qc3+ Ka4 33.Qa3#. Ook 44.Qc2+ was mat in twee volgens de tweede zoekronde.

**Zet 45 heeft drie oplossingen.** Voor elke legale eerste zet zijn alle antwoorden en alle mogelijke matzetten met python-chess nagelopen.

| Eerste zet | Na 45...Ka3 | Na 45...Ka1 |
|---|---|---|
| 45.Qb8 | 46.Qb3# | 46.Qb1# |
| 45.Qb7 | 46.Qb3# | 46.Qb1# |
| 45.Qc2+ | 46.Qb3# | 46.Nb3# of 46.Qb1# |

45.Nc4 vertraagde de mat tot vier. De laatste kans om de herhaling te voorkomen was onder meer 51.Qb2+ Kxc4 52.Ke3 Kc5 53.Qd4#. Een losse enginezoekactie op het eindbord kan nog mat melden als de remiseclaim buiten beschouwing blijft.

## chikhalii – Ileryy34

63 halfzetten, 1–0 op tijd volgens de PGN. Wits nauwkeurigheid was 70,2%. De grootste dalingen voor wit waren 20.Rg3 (52,87 procentpunten), 19.Qb3 (51,64), 30.Bxc7 en 31.Kf1 (elk 50). Zwart verloor het meeste met 22...Bxc2 (67,48).

Bij 150 ms verdwenen witte matroutes na zet 13, 14, 16, 17, 25 en 30. De tweede zoekronde vond ook mat vóór 15.Rd3 en 19.Qb3. Voorbeelden uit de tweede run zijn 14.Bxe7 Qxe7 15.Bg6+ Kg8 16.Qh7+ Kf8 17.Qh8# en 17.Rh3 Kg8 18.Qxh7+ Kf8 19.Bf6 gxf6 20.Qh6+ Kg8 21.Qh8#.

Na 31.Kf1 miste zwart 31...Rf8+ 32.Qf7 Rxf7+ 33.Rf5 Rxf5+ 34.Bf4 Rxf4#. Na het gespeelde 31...Qxc1+ 32.Kf2 zag de engine opnieuw mat voor zwart in vijf. Wit won toch op tijd. De uitslag volgt de PGN, er zijn geen klokgegevens waarmee het verstrijken van de tijd onafhankelijk bewezen kan worden.

## Tweede ontwikkelronde met MultiPV

Na de upgrade zijn alleen de twee meegeleverde PGN’s lokaal opnieuw berekend met het oorspronkelijke budget van 150 ms en aanvullende matcontrole. De nieuwe score is 83,0% voor de partij tegen jack-is-him-at en 68,1% tegen Ileryy34. Beide uitslagen en alle 164 halfzetten bleven behouden. De drie gevonden eerste zetten op zet 45 waren Qb7, Qb8 en Qc2+. De CSV bevat 83 eigen zetten. Het profiel gaf 84,4% bij 20 openingszetten, 73,3% bij 51 middenspelzetten en 82,4% bij 12 eindspelzetten. Deze twee partijen zijn onvoldoende voor een algemene conclusie over Adams speelniveau. De voorbeeld-PGN’s bevatten zelf geen klokmetingen. Een apart live opgevraagd archief had die wel.
