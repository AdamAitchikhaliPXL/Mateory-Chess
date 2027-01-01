# Later online met Mateory Chess

Onderzoek van de officiële documentatie tijdens de sessie van 1 januari 2027. Er is niets aangemaakt, gekoppeld of gepubliceerd. Controleer plannen, rechten en quota opnieuw vóór een toekomstige publicatie. Gebruik uitsluitend Adams persoonlijke Free-account met PXL-mailadres. Stop bij twijfel over de eigenaar. Gebruik geen bestaande zakelijke configuratie, login, API-token of DNS-zone.

## Stand van de lokale DEV-proef

De zelfstandige build gebruikt alleen statische bestanden. Selecteer later als projectmap `web`, Node 24, installatie met `npm ci`, build met `npm run build:browser` en uitvoermap `dist-browser`. Laat de normale Windows-build in `dist` staan. De browserbuild kan lokaal getest worden met `node web/qa-browser.mjs` vanuit de projectmap. De test start en sluit een tijdelijke Vite-server zonder API-proxy.

De browserbuild bevat alleen statische bestanden. De grootste is stockfish-18-lite-single.wasm van 7.295.411 bytes, onder de [Pages-grens van 25 MiB](https://developers.cloudflare.com/pages/platform/limits/). SHA-256 van WASM is `A8FBC05EC6920B56D7485826DCB02C5FFD2826BCBF751CF973046F237A9096F1`. De npm-lockfile bepaalt de versie. De interface verwijst naar de [bron van 18.0.0](https://github.com/nmrugg/stockfish.js/tree/v18.0.0) en de meegeleverde GPLv3-tekst. Controleer het volledige bronpakket en netwerkbestand vóór verspreiding. Geen backend, API-sleutel of betaalde dienst vereist voor deze proef. Het is geen offline-installatie.

| Lokale functie | Benodigd voor de volledige browsereditie |
|---|---|
| /api/health en /api/variation | Controleer de UCI-handshake op het toestel. Review en eigen varianten gebruiken nu maximaal drie kandidaten en diepte via WASM. |
| /api/jobs met polling en annuleren | De browser analyseert alle halfzetten, controleert mat opnieuw en bewaart alleen volledige partijen. Vergelijk resterende tactische patronen en coachdetails. |
| /api/games en verwijderen | IndexedDB bevat partijen, analyses en instellingen. Volgende stap is details pas bij openen laden en pogingen mee verwijderen. |
| /api/attempts, /api/profile en /api/export.csv | Bewaar pogingen per partij en halfzet. Bereken leerplan, statistieken en veilige CSV lokaal. |
| /api/chess/{username} | Test CORS en limieten vanaf de uiteindelijke oorsprong. Houd PGN als alternatief. Eventueel een begrensde proxy binnen Free na toestemming. |

De lokaal beschikbare Python-API blijft beperkt tot localhost. Geen SQLite-bestanden, PGN-testpartijen of .env uploaden. Accountrechten, DEV-toegangsbeveiliging, MIME-type op Pages en een fysieke telefoon zijn nog niet gecontroleerd. De persoonlijke PXL-omgeving is niet geopend.

## Advies

Behoud de Windows-versie als referentie. Breid de zelfstandige proef uit tot een offline bruikbare browsereditie met de Lite single-threaded WASM-engine, zonder account of serverdatabase. Zet die later na goedkeuring op Pages. Voeg pas bij behoefte aan synchronisatie een lichte Worker en D1 toe. Hosting op Cloudflare gebruikt een externe dienst. Persoonlijk gebruik kan binnen Free blijven, maar de dienst en quota vallen buiten dit project.

```mermaid
flowchart LR
  P[Pages met Vue en WASM] --> B[Browser]
  B <-->|postMessage| W[Web Worker met Stockfish]
  B <--> I[IndexedDB op apparaat]
  B -. optioneel en na login .-> A[Cloudflare Worker]
  A -. alleen profielsamenvatting .-> D[(D1)]
  L[Lokale Vue] <--> F[FastAPI en python-chess]
  F <--> S[Native Stockfish via UCI]
  F <--> Q[(SQLite)]
```

[Python Workers](https://developers.cloudflare.com/workers/languages/python/how-python-workers-work/) draaien met Pyodide in een V8-isolaat. Dat is geen Windows-host voor onze UCI-subprocessen, lokale paden en SQLite-bestanden. Alleen web/dist uploaden zou de verzoeken naar /api laten mislukken. Een Web Worker in de browser is een achtergrondthread op het apparaat van de schaker. Een Cloudflare Worker draait op servers van Cloudflare.

| Optie | Kosten en prestaties | Privacy en schaal | Onderhoud en leercurve |
|---|---|---|---|
| Huidige lokale app | €0 extra, native engine met twee threads | Partijen blijven lokaal, één apparaat | Laag, bestaande code |
| Pages met WASM en IndexedDB | €0 binnen Free, afhankelijk van toestel en batterij | Lokale partijen, statische bestanden goed schaalbaar | Middel tot hoog, analyse en coach naar TypeScript overbrengen |
| Pages, browserengine, Worker en D1 | €0 mogelijk binnen quota, API-verzoeken kosten budget | Minimale synchronisatie, gebruikersisolatie nodig | Hoog, ook authenticatie, rechten en migraties |
| Gehoste FastAPI met native engine | Geen gegarandeerde gratis CPU, RAM of permanente opslag | Partijen verlaten het apparaat, wachtrij per gebruiker nodig | Hoog, serverbeheer en isolatie |
| Engine in een Cloudflare Worker | Onrealistisch bij 10 ms CPU per Free-verzoek | Centrale rekentijd schaalt met aantal partijen | Hoog, afgeraden |

## Limieten om vóór publicatie te controleren

- [Pages Free](https://developers.cloudflare.com/pages/platform/limits/) vermeldt 500 builds per maand, maximaal 20.000 bestanden per site en 25 MiB per bestand. [Gratis statische verzoeken](https://developers.cloudflare.com/workers/platform/pricing/) houden de vaste interface buiten het API-budget. Laat statische paden geen Worker uitvoeren.
- [Workers Free](https://developers.cloudflare.com/workers/platform/limits/) vermeldt 100.000 verzoeken per dag en 10 ms CPU per HTTP-verzoek. Gebruik alleen korte, begrensde verzoeken. Geen UCI, grote PGN-verwerking of analysepolling op de server.
- [D1-prijzen](https://developers.cloudflare.com/d1/platform/pricing/) en [D1-limieten](https://developers.cloudflare.com/d1/platform/limits/) noemen 5 miljoen gelezen rijen en 100.000 geschreven rijen per dag, 10 databases, 500 MB per database en 5 GB totaal op Free. Scans en bijgewerkte indexen tellen mee. DEV en PROD delen de accountquota. Gebruik een index op gebruiker en partij en sla geen analyse per halfzet op.
- Bij overschrijding kunnen aanvragen op Free mislukken. Laat de app dan lokaal werken, begrens retries en geef een duidelijke melding. Controleer het verbruik vooraf en tijdens de proef. Geen betaalde upgrade, externe monitoring, R2 of domeinaankoop activeren. Een gratis subdomein volstaat. Zie [pages.dev](https://developers.cloudflare.com/pages/configuration/custom-domains/) en [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/).

## Bouwplan

1. Splits alleen de toegang tot games, analyse en pogingen in lokale HTTP-functies en browserfuncties. Behoud de contracten uit web/src/types.ts. Laat beide op dezelfde fixtures draaien. De browser heeft eigen classificaties en PGN-invoer. Trainingsregels en overige tactische controles blijven open.
2. Gebruik de [Stockfish.js-browserport](https://github.com/nmrugg/stockfish.js/blob/master/README.md). De proef gebruikt 18.0.0 lite-single. De volledige single-threaded versie van circa 94 MB past als één bestand niet op Pages. Lite is minder sterk. Leg de exacte release, checksum, netwerken en versie bij iedere analyse vast.
3. Laad de bij elkaar horende JS en WASM vanaf dezelfde oorsprong. Gebruik application/wasm. Start via [Web Workers](https://developer.mozilla.org/en-US/docs/Web/API/Web_Workers_API/Using_web_workers) en stuur UCI, isready, position en go met een beperkt budget. Eén analyse tegelijk, annuleren via stop en bij vastlopen terminate. Gebruik lage hash, test op zuinige toestellen. Voor multithreading zijn [SharedArrayBuffer en cross-origin isolation](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/SharedArrayBuffer) aandachtspunten. Begin zonder threads.
4. Gebruik [IndexedDB](https://developer.mozilla.org/en-US/docs/Web/API/IndexedDB_API) voor PGN en evaluaties. Cache enginebestanden per versie, wis oude cache pas na een succesvolle update. De browser kan data opruimen. Bied export en herstel aan vóór een domeinwissel, want iedere oorsprong heeft eigen opslag.
5. Voeg alleen indien nodig een kleine API toe voor bijvoorbeeld het laatste oefenmoment. Gebruik serverzijde gevalideerde identiteit, controleer uitgever, doelgroep en vervaldatum van tokens, filter elke query op de geverifieerde gebruiker. Sta alleen de bedoelde oorsprong toe. Bewaar geen sleutels in Vite. Zonder authenticatie geen persoonlijke D1-gegevens. Controleer Chess.com CORS en het toegestane gebruik opnieuw vóór publieke import.

## Licentie

Stockfish en de browserport gebruiken GPLv3. Een WASM-download via de browser distribueert een kopie. Lever de licentietekst, auteursvermeldingen en de volledige corresponderende bron voor de precieze geleverde binary, inclusief aanpassingen, bouwscripts en benodigde bronbestanden van de port. Maak die bron kosteloos en duidelijk naast de download bereikbaar. Bewaar een reproduceerbaar archief en controleer netwerklicenties en de licentie van het gecombineerde werk vóór distributie. Een Web Worker is op zichzelf geen licentie-uitzondering. Zie [Stockfish-licentie](https://github.com/official-stockfish/Stockfish#terms-of-use), [browserport](https://github.com/nmrugg/stockfish.js) en [GPLv3 §6](https://www.gnu.org/licenses/gpl-3.0.html#section6).

## Pas na afzonderlijke toestemming

1. Controleer persoonlijk PXL-account, Free-plan, account-ID en eigendom. Start met alleen Pages-bewerkrechten op dit account. Alleen bij gebruik van Workers of D1 afzonderlijke bewerkrechten voor die diensten toevoegen. Bij Git-integratie alleen toegang tot Mateory-Chess. Geen DNS-rechten nodig voor pages.dev. Zie [API-rechten](https://developers.cloudflare.com/fundamentals/api/reference/permissions/).
2. Maak een afzonderlijk DEV-project met eigen bindingen en testdata. Bescherm de toegang. [Previews zijn standaard openbaar](https://developers.cloudflare.com/pages/configuration/preview-deployments/). Bescherm ook het primaire DEV-adres. Controleer of toegangsbeheer gratis beschikbaar is voor het beoogde gebruik.
3. Bouw vanuit web met npm ci en npm run build:browser, uitvoer dist-browser. Zie [Pages-buildinstellingen](https://developers.cloudflare.com/pages/configuration/build-configuration/). Gebruik eerst een afgeschermde DEV-build. Controleer MIME-types, quota, cache, opslag, bronarchief, meldingen, annuleren en mobiele prestaties. Test dat er geen localhost- of privégegevens meekomen.
4. Pas na nieuwe PROD-goedkeuring een apart PROD-project met eigen secrets en D1-bindingen maken. Geen automatische productiepush. Noteer commit, engineversie en vorige werkende deployment. Een eigen subdomein later eerst via [Custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/) toevoegen en pas daarna de goedgekeurde CNAME. Een hoofddomein vraagt extra zonebeheer.
5. Bij fouten [Pages terugzetten](https://developers.cloudflare.com/pages/configuration/rollbacks/) naar een beschikbare geslaagde productieversie. [Worker apart terugzetten](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/). Houd migraties achterwaarts compatibel. Een code-rollback herstelt D1 niet. Exporteer vóór migratie, test herstel in DEV en gebruik [D1 Time Travel](https://developers.cloudflare.com/d1/reference/time-travel/) op Free binnen zeven dagen alleen met toestemming en na controle op verlies van latere data. Bewaar ook offline releasebestanden.
