import { settings, type Move } from './types';
const english: Record<string, string> = {
  'Opslag niet beschikbaar.': 'Browser storage unavailable.',
  'Partij verwijderen?': 'Delete game?',
  'De analyse wordt in deze browser opgeslagen. Een nieuwe analyse van dezelfde partij vervangt de vorige.':
    'Analysis is saved in this browser. Reanalysing the same game replaces the previous analysis.',
  'Naar partijen': 'Go to games',
  'Partij niet gevonden.': 'Game not found.',
  Klok: 'Clock',
  diepte: 'depth',
  leerpunten: 'learning points',
  Oefenmoment: 'Practice position',
  Bekijk: 'Show',
  'op het bord': 'on the board',
  fouten: 'mistakes',
  'gemiste matroutes': 'missed mating lines',
  'Nauwkeurigheid als': 'Accuracy as',
  zetten: 'moves',
  Dag: 'Day',
  'bij leerpunten': 'at mistakes',
  'Materiaalverlies in varianten': 'Material lost in lines',
  'Minder dan 30 seconden over': 'Under 30 seconds remaining',
  'per stelling': 'per position',
  Laatste: 'Last',
  'partijen · kies een punt voor de analyse': 'games · select a point to review',
  'Geen gegevens voor deze grafiek.': 'No data for this chart.',
  halfzetten: 'plies',
  Schaakbord: 'Chessboard',
  Promotie: 'Promotion',
  pion: 'pawn',
  paard: 'knight',
  loper: 'bishop',
  toren: 'rook',
  dame: 'queen',
  koning: 'king',
  'Stockfish analyseert': 'Stockfish is analysing',
  'We zoeken': 'Looking for',
  'in de PGN-kopregels.': 'in the PGN headers.',
  'Je krijgt oefeningen zodra Stockfish een leerpunt vindt in jouw zetten.':
    'Puzzles appear when Stockfish finds a learning opportunity.',
  Afspeelsnelheid: 'Playback speed',
  'Analyse geannuleerd.': 'Analysis cancelled.',
  'Kan dit bestand niet lezen.': 'Unable to read the file.',
  'Kies een .pgn-bestand tot 256 KiB.': 'Select a .pgn file up to 256 KiB.',
  'Controleer je gebruikersnaam.': 'Check your username.',
  'Vul een geldige gebruikersnaam in.': 'Enter a valid username.',
  'Geen match in de recente partijen. Probeer PGN.': 'No matching game. Try a PGN.',
  'Kleur niet herkend. Kies zelf wit of zwart.': 'Colour not detected. Select white or black.',
  'Profiel niet beschikbaar': 'Profile unavailable',
  'Maximaal 40 halfzetten.': 'Limit of 40 plies.',
  'Stockfish is bezet of niet bereikbaar.': 'Stockfish is busy or unavailable.',
  'Gebruik een Chess.com-link met /game/live/ of /game/daily/.':
    'Use a Chess.com link with /game/live/ or /game/daily/.',
  'Ongeldige PGN-kopregel.': 'Invalid PGN header.',
  'Bij import de vijf recentste partijen automatisch synchroniseren':
    'Automatically sync the five most recent games on opening Import',
  Overzicht: 'Overview',
  Partijen: 'Games',
  Training: 'Practice',
  Statistieken: 'Statistics',
  Instellingen: 'Settings',
  Welkom: 'Welcome',
  'Nieuwe partij': 'New game',
  'Ontdek je eerste leerpunten': 'Find your first learning opportunities',
  'Partij importeren': 'Import game',
  'Analyseer een afgelopen partij met Stockfish op je eigen computer.':
    'Review a completed game with Stockfish on your computer.',
  Partijnotatie: 'Game notation',
  'PGN-bestand kiezen': 'Choose PGN file',
  'Analyse instellen': 'Analysis settings',
  'Jouw kleur': 'Your colour',
  'Automatisch herkennen': 'Auto-detect',
  Wit: 'White',
  Zwart: 'Black',
  Analyseprofiel: 'Analysis profile',
  Snel: 'Quick',
  Standaard: 'Standard',
  Diep: 'Deep',
  'Analyse starten': 'Start analysis',
  'Analyse vervangen': 'Replace analysis',
  'Opnieuw analyseren': 'Reanalyse',
  'Chess.com-gebruikersnaam': 'Chess.com username',
  'Partijlink (optioneel)': 'Game link (optional)',
  'Partijen ophalen': 'Fetch games',
  'Ophalen…': 'Fetching…',
  Annuleren: 'Cancel',
  'Laden…': 'Loading…',
  'Wijzigingen worden automatisch in deze browser bewaard.': 'Changes are saved in this browser.',
  'Profiel en analyse': 'Profile and analysis',
  Taal: 'Language',
  Weergave: 'Appearance',
  Bord: 'Board',
  Stukken: 'Pieces',
  Smaragd: 'Emerald',
  Oceaan: 'Ocean',
  Walnoot: 'Walnut',
  'Klassiek · Cburnett': 'Classic · Cburnett',
  'Licht thema': 'Light mode',
  Animaties: 'Animations',
  Zetgeluid: 'Move sound',
  'Licenties schaakstukken': 'Piece licences',
  Nauwkeurigheid: 'Accuracy',
  Winpercentage: 'Win rate',
  'Blunders / partij': 'Blunders / game',
  'Gemiste matroutes': 'Missed mating lines',
  Vorm: 'Form',
  'Laatste analyse': 'Latest review',
  'Bekijk partij': 'Review game',
  Gewonnen: 'Won',
  Verloren: 'Lost',
  Remise: 'Draw',
  'Recente partijen': 'Recent games',
  'Alle analyses': 'All reviews',
  'Alles bekijken': 'View all',
  'Jouw training': 'Your practice',
  'Start training': 'Start practice',
  'Begin bij je grootste nauwkeurigheidsverlies': 'Start with your biggest accuracy drops',
  'Zoek tegenstander': 'Find opponent',
  'Elke kleur': 'Any colour',
  'Elk resultaat': 'Any result',
  'Elk tempo': 'Any time control',
  'Geen partijen met deze filters.': 'No games match these filters.',
  Fouten: 'Mistakes',
  'PGN exporteren': 'Export PGN',
  Verwijderen: 'Delete',
  Kleur: 'Colour',
  Speeltempo: 'Time control',
  Openingen: 'Openings',
  'Nauwkeurigheid per fase': 'Accuracy by phase',
  'Terugkerende fouten': 'Recurring mistakes',
  'Partijen · winst · nauwkeurigheid': 'Games · wins · accuracy',
  'Jouw schaakprofiel': 'Your chess profile',
  'Extra oefenen': 'Focus area',
  'Sterkste fase': 'Strongest phase',
  'Persoonlijk trainingsschema': 'Personal training plan',
  'CSV downloaden': 'Download CSV',
  'Geen klokgegevens beschikbaar.': 'No clock data available.',
  'Begin met je meest voorkomende oefening. Herhaal gemiste puzzels de volgende dag.':
    'Start with your most frequent theme. Repeat missed puzzles tomorrow.',
  'Nog geen oefenstellingen gevonden.': 'No puzzles yet.',
  Categorie: 'Category',
  Alle: 'All',
  Puzzel: 'Puzzle',
  Opgelost: 'Solved',
  'Te oefenen': 'To practise',
  Oplossing: 'Solution',
  Opnieuw: 'Retry',
  'Volgende puzzel': 'Next puzzle',
  'Bekijk de gespeelde zet': 'Review the move',
  'Goed gevonden!': 'Well spotted!',
  'De tegenstander heeft geantwoord. Jij bent aan zet.': 'Your opponent replied. Your move.',
  'Deze zet wijkt af van de enginevariant. Zoek verder.':
    'This differs from the engine line. Try again.',
  'Oefening afgerond.': 'Exercise complete.',
  'Mat in 1': 'Mate in 1',
  'Mat in 2': 'Mate in 2',
  'Mat in 3': 'Mate in 3',
  'Gemiste materiaalwinst': 'Missed material gain',
  'Verdedigende zetten': 'Defence',
  'Tactische kansen': 'Tactical chances',
  'Blunders verbeteren': 'Fix blunders',
  Opening: 'Opening',
  Middenspel: 'Middlegame',
  Eindspel: 'Endgame',
  Analyse: 'Analysis',
  Partijanalyse: 'Game review',
  'Beste zet': 'Best move',
  'Gespeelde zet': 'Played move',
  'Eigen variant': 'Your variation',
  'Zet terug': 'Undo',
  'Terug naar de partij': 'Back to game',
  Evaluatie: 'Evaluation',
  Zetten: 'Moves',
  'Volgend leerpunt': 'Next mistake',
  'Vorig leerpunt': 'Previous mistake',
  'Vorige zet': 'Previous move',
  'Volgende zet': 'Next move',
  'Bord draaien': 'Flip board',
  Beginstelling: 'Starting position',
  Eindstelling: 'Final position',
  Afspelen: 'Play',
  Pauzeren: 'Pause',
  'Opgeslagen analyse': 'Saved review',
  'Geforceerde zet': 'Forced move',
  Gelijkwaardig: 'Equivalent',
  Briljant: 'Brilliant',
  Uitstekend: 'Excellent',
  'Goede zet': 'Good move',
  Fout: 'Mistake',
  Onnauwkeurigheid: 'Inaccuracy',
  'Gemiste kans': 'Missed chance',
  'Gemiste schaakmat': 'Missed mate',
  'Ongedekt doel': 'Undefended target',
  'Gedekt doel': 'Defended target',
  Vork: 'Fork',
  Penning: 'Pin',
  'Dubbele aanval': 'Double attack',
  'Ontdekte aanval': 'Discovered attack',
  Koningsveiligheid: 'King safety',
  Pat: 'Stalemate',
  Schaakmat: 'Checkmate',
  'Plak hier één PGN met uitslag…': 'Paste one completed PGN…',
  'Stockfish rekent…': 'Stockfish is thinking…',
  'Partijen in wachtrij': 'Queue games',
  Maand: 'Month',
  'Nieuwste partijen': 'Recent games',
  'Archief ophalen': 'Fetch archive',
  'Speel meer partijen om spelfasen te vergelijken.': 'Play more games to compare phases.',
  'Importeer een afgelopen partij. Bekijk de zetten met Stockfish en oefen de kansen die je hebt gemist.':
    'Import a completed game, review the moves with Stockfish and practise missed chances.',
  Browseranalyse: 'Browser analysis',
  'Browseranalyse mislukt.': 'Browser analysis failed.',
  'Evaluatie voor wit': 'Evaluation for White',
  'Speel op het bord of laad een PGN. Een eigen zet vervangt het vervolg op het oefenbord.':
    'Play on the board or load a PGN. Playing a move replaces the continuation on the practice board.',
  'PGN laden': 'Load PGN',
  'Elke zet vertelt een verhaal.': 'Every move tells a story.',
  Hervatten: 'Resume',
  'Annuleren mislukt.': 'Cancellation failed.',
  'Trainingshistoriek niet beschikbaar.': 'Practice history unavailable.',
  'Poging niet opgeslagen.': 'Attempt not saved.',
  'Geen evaluatie': 'No evaluation',
  Grafiek: 'Chart',
  Tegenstander: 'Opponent',
  Resultaat: 'Result',
  Datum: 'Date',
  Tempo: 'Time control',
  Sortering: 'Sort by',
  'Geslagen stukken': 'Captured pieces',
  'Evaluatie voor wit, vóór en na de zet': 'Evaluation for White before and after the move',
  'Toon beste zet vanuit de vorige stelling': 'Show the best move from the previous position',
  'Evaluatie vanuit wit': "Evaluation from White's perspective",
  'Som van lokale dalingen na maximaal twee vervolgzetten, ook bij offers':
    'Total material lost over up to two subsequent plies, including sacrifices',
  'Partij tegen {name} met analyse en pogingen verwijderen?':
    'Delete the game against {name}, including analysis and attempts?',
  'Kan je partijen niet laden. Controleer de lokale server.':
    'Unable to load games. Check the local server.',
  'Lokale server niet beschikbaar.': 'Local server unavailable.',
  'Ongeldige variant.': 'Invalid variation.',
  'Wacht tot de analyse klaar is.': 'Wait for the analysis to finish.',
  'Geen partij gevonden.': 'No game found.',
  'Deze puzzel is niet beschikbaar.': 'This puzzle is unavailable.',
  'Deze analyse is niet meer beschikbaar.': 'This analysis is no longer available.',
  'Er loopt al een analyse. Wacht tot die klaar is.':
    'An analysis is running. Please wait until it finishes.',
  'Partij bestaat al met de andere kleur.': 'This game is already saved with the opposite colour.',
  'Stockfish ontbreekt. Voer setup.ps1 uit.': 'Stockfish is missing. Run setup.ps1.',
  'Stockfish reageert niet op tijd. Probeer een sneller profiel.':
    'Stockfish timed out. Try a faster profile.',
  'Analyse mislukt. Controleer Stockfish en de lokale database.':
    'Analysis failed. Check Stockfish and the local database.',
  'Deze speler of dit archief is niet gevonden.': 'Player or archive not found.',
  'Chess.com is tijdelijk overbelast. Probeer later opnieuw.':
    'Chess.com is busy. Try again later.',
  'Dit maandarchief is te groot. Importeer een PGN.':
    'This monthly archive is too large. Import a PGN.',
  'Ongeldige Chess.com-gebruikersnaam.': 'Invalid Chess.com username.',
  'Kies een geldige maand.': 'Choose a valid month.',
  'Wacht even voor je opnieuw zoekt.': 'Wait before searching again.',
  'Chess.com is niet bereikbaar of gaf een ongeldig antwoord.':
    'Chess.com is unavailable or returned an invalid response.',
  'Gebruik één PGN-tekstbestand van maximaal 256 KiB.': 'Use one PGN text file up to 256 KiB.',
  'Dubbele PGN-kopregel.': 'Duplicate PGN header.',
  'Alleen standaardschaak wordt ondersteund.': 'Only standard chess is supported.',
  'Ongeldige beginstelling.': 'Invalid starting position.',
  'Controleer de accolades in het commentaar.': 'Check the braces around comments.',
  'Importeer precies één partij per keer.': 'Import one game at a time.',
  'Controleer de haakjes rond de varianten.': 'Check parentheses around variations.',
  'Maximaal 500 halve zetten per partij.': 'Maximum 500 plies per game.',
  'Er staan zetten na het einde van de partij.': 'There are moves after the game ends.',
  'Geen geldige zettenreeks. Controleer de PGN.': 'Invalid move sequence. Check the PGN.',
  'Uitslag in de kop en zettenlijst verschilt.': 'The header and move list results differ.',
  'Alleen afgelopen partijen met uitslag zijn toegestaan.':
    'Only completed games with a result are allowed.',
  'De uitslag klopt niet met de eindstelling.': 'The result conflicts with the final position.',
  'Alleen lokale toegang.': 'Local access only.',
  'Gebruik JSON.': 'Use JSON.',
  'Te groot verzoek. Maximaal 256 KiB PGN.': 'Request too large. PGN limit is 256 KiB.',
  'Controleer je invoer, de PGN en de analysetijd (20–2000 ms).':
    'Check your input, PGN and analysis time (20\u20132000 ms).',
  Onbekend: 'Unknown',
  Mat: 'Mate',
  nieuw: 'new',
  bestaand: 'saved',
  mislukt: 'failed',
};
export function tr(text: string) {
  if (settings.language === 'en' && text.startsWith('Ongeldige zet bij halve zet '))
    return 'Illegal move at ply ' + text.split(' ').at(-1);
  return settings.language === 'en' ? (english[text] ?? text) : text;
}
export function advice(m: Move) {
  if (settings.language !== 'en') return [m.coach, m.detail].filter(Boolean).join(' ');
  if (m.pattern === 'Pat') return 'Stalemate. The opponent has no legal move and is not in check.';
  if (m.pattern === 'Schaakmat') {
    if (m.detail?.includes('Stikmat'))
      return 'Smothered mate. A knight checks the king trapped by its own pieces.';
    if (m.detail?.includes('Dubbel')) return 'Double check delivers mate.';
    return 'Checkmate. There is no legal defence.';
  }
  const parts = [];
  if (m.coach.includes('derde keer')) parts.push('Threefold repetition ended the game in a draw.');
  if (m.coach.includes('te weinig materiaal')) return 'Draw by insufficient material.';
  if (m.label === 'Briljant')
    parts.push('A material sacrifice leads to mate. The other candidates show no mate for you.');
  if (m.label === 'Geforceerde zet') parts.push('This was the only legal move.');
  if (m.label === 'Gelijkwaardig') parts.push('This move is nearly as strong as the top choice.');
  if (m.delayedMate) parts.push('The move delays mate to ' + Math.abs(m.after.mate!) + ' moves.');
  if (m.detail?.includes('remiseclaim')) parts.push('A draw can be claimed.');
  if (m.puzzle === 'Gemiste materiaalwinst') parts.push('The best line wins material.');
  if (m.san.endsWith('+')) parts.push('Check.');
  if (m.san.startsWith('O-O')) parts.push('Castling also moves the rook.');
  if (m.san.includes('=')) parts.push('The pawn promotes to ' + m.san.split('=')[1][0] + '.');
  if (m.missedMate) parts.push('A mate in ' + Math.abs(m.before.mate!) + ' was available.');
  if (m.allowedMate) parts.push('Your opponent can now mate in ' + Math.abs(m.after.mate!) + '.');
  if (m.before.mate && !m.missedMate)
    parts.push('Mate in ' + Math.abs(m.before.mate) + ' for ' + m.before.winner + '.');
  const [target, attacker] = m.marks ?? [];
  if (m.pattern === 'Gedekt doel' || m.pattern === 'Ongedekt doel') {
    parts.push(
      'The piece on ' + attacker + ' can capture on ' + target + '. ' + tr(m.pattern) + '.',
    );
  } else if (m.pattern === 'Penning')
    parts.push('The piece on ' + target + ' is pinned to the king.');
  else if (m.pattern === 'Ontdekte aanval')
    parts.push('Discovered attack from ' + target + ' on ' + attacker + '.');
  else if (m.pattern === 'Koningsveiligheid')
    parts.push('The king on ' + target + ' is vulnerable to check.');
  else if (m.pattern) parts.push(tr(m.pattern) + ' ' + (m.marks ?? []).join(', ') + '.');
  if (m.lost) parts.push('The short reply line costs ' + m.lost + ' material points.');
  if (m.drop) parts.push('Estimated score dropped by ' + m.drop + ' percentage points.');
  parts.push(
    m.san === m.best ? 'This is the top choice of Stockfish.' : 'Stockfish prefers ' + m.best + '.',
  );
  return parts.join(' ');
}
