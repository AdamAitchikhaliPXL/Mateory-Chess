# Zelf werken met schaakdata

Open Statistieken en kies CSV downloaden. Bewaar de export als data/mateory.csv. Voer vanuit de projectmap `.venv\Scripts\python.exe data_study.py` uit. Het bestand blijft buiten Git. Eén rij vertegenwoordigt één eigen halfzet, geen volledige partij. De data bevatten ook namen en ratings. Deel voor een portfolio liever geaggregeerde resultaten.

## Week 1 · Python

Lees src/insights.py en data_study.py. Druk de eerste vijf rijen af. Controleer het aantal eigen zetten per partij. De twee meegeleverde witte partijen bevatten samen 83 eigen zetten. Bereken per fase het aantal zetten, de gemiddelde nauwkeurigheid en het aantal fouten. Vergelijk met de app. Een leeg cp-veld bij mat betekent onbekend, geen nul.

## Week 2 · Pandas

Gebruik later een aparte oefenomgeving voor pandas, numpy, matplotlib en scikit-learn. Ze zijn geen vereisten voor de app. Lees de CSV met read_csv. Onderzoek dtypes, lege waarden en dubbele combinaties van partij en halfzet. Groepeer op fase en kleur. Bereken winst per opening op een tabel met één rij per partij. Koppel de uitslag eerst aan je kleur. Een gemiddelde van alle zetten weegt lange partijen zwaarder dan een gemiddelde van partijscores.

## Week 3 · NumPy

Bereken mediaan en percentielen van verlies_cp zonder ontbrekende waarden. Zoek uitschieters op in de review. Tel de fouten bij minder dan 30 seconden en deel door alle gemeten zetten met minder dan 30 seconden. Vergelijk binnen hetzelfde tempo. Een klokwaarde is resterende tijd na een zet. Zonder beginwaarde, increment en vorige eigen klokwaarde kun je geen betrouwbare denktijd afleiden.

## Week 4 · Matplotlib

Maak een lijngrafiek van nauwkeurigheid per datum met een zichtbare schaal van 0 tot 100. Teken een tweede grafiek met aantallen per fase. Maak onderscheid tussen een ontbrekende rating en nul. Toon de steekproefgrootte en benoem waarom twee partijen onvoldoende zijn voor een conclusie over vooruitgang.

## Week 5 · Voorbereiding op scikit-learn

Formuleer een onderzoeksvraag, bijvoorbeeld of tijdsdruk samenhangt met een volgende fout. Ontwerp een tabel met uitsluitend informatie die vóór de zet bekend was. Splits chronologisch per partij. Vermijd dat halfzetten uit één partij in zowel train- als testdata zitten. Laat score, klasse en engineverlies van de te voorspellen zet weg. Beschrijf eerst een eenvoudige referentievoorspelling en hoe je precision en recall zou beoordelen. Train nog geen model.
