import {settings,type Move} from './types';
const english:Record<string,string>={
 Overzicht:'Overview',Partijen:'Games',Training:'Practice',Statistieken:'Statistics',Instellingen:'Settings',Welkom:'Welcome',
 'Nieuwe partij':'New game','Ontdek je eerste leerpunten':'Find your first learning opportunities',
 'Partij importeren':'Import game','Analyseer een afgelopen partij met Stockfish op je eigen computer.':'Review a completed game with Stockfish on your computer.',
 'Partijnotatie':'Game notation','PGN-bestand kiezen':'Choose PGN file','Analyse instellen':'Analysis settings',
 'Jouw kleur':'Your colour','Automatisch herkennen':'Auto-detect',Wit:'White',Zwart:'Black',Analyseprofiel:'Analysis profile',
 Snel:'Quick',Standaard:'Standard',Diep:'Deep','Analyse starten':'Start analysis','Analyse vervangen':'Replace analysis',
 'Opnieuw analyseren':'Reanalyse','Chess.com-gebruikersnaam':'Chess.com username','Partijlink (optioneel)':'Game link (optional)',
 'Partijen ophalen':'Fetch games','Ophalen…':'Fetching…',Annuleren:'Cancel','Laden…':'Loading…',
 'Wijzigingen worden automatisch in deze browser bewaard.':'Changes are saved in this browser.',
 'Profiel en analyse':'Profile and analysis',Taal:'Language',Weergave:'Appearance',Bord:'Board',Stukken:'Pieces',
 Smaragd:'Emerald',Oceaan:'Ocean',Walnoot:'Walnut','Klassiek · Cburnett':'Classic · Cburnett',
 'Licht thema':'Light mode',Animaties:'Animations',Zetgeluid:'Move sound','Licenties schaakstukken':'Piece licences',
 Nauwkeurigheid:'Accuracy',Winpercentage:'Win rate','Blunders / partij':'Blunders / game','Gemiste matroutes':'Missed mating lines',
 Vorm:'Form','Laatste analyse':'Latest review','Bekijk partij':'Review game',Gewonnen:'Won',Verloren:'Lost',Remise:'Draw',
 'Recente partijen':'Recent games','Alle analyses':'All reviews','Alles bekijken':'View all','Jouw training':'Your practice',
 'Start training':'Start practice','Begin bij je grootste nauwkeurigheidsverlies':'Start with your biggest accuracy drops',
 'Zoek tegenstander':'Find opponent','Elke kleur':'Any colour','Elk resultaat':'Any result','Elk tempo':'Any time control',
 'Geen partijen met deze filters.':'No games match these filters.',Fouten:'Mistakes','PGN exporteren':'Export PGN',Verwijderen:'Delete',
 Kleur:'Colour',Speeltempo:'Time control',Openingen:'Openings','Nauwkeurigheid per fase':'Accuracy by phase',
 'Terugkerende fouten':'Recurring mistakes','Partijen · winst · nauwkeurigheid':'Games · wins · accuracy',
 'Jouw schaakprofiel':'Your chess profile','Extra oefenen':'Focus area','Sterkste fase':'Strongest phase',
 'Persoonlijk trainingsschema':'Personal training plan','CSV downloaden':'Download CSV','Geen klokgegevens beschikbaar.':'No clock data available.',
 'Begin met je meest voorkomende oefening. Herhaal gemiste puzzels de volgende dag.':'Start with your most frequent theme. Repeat missed puzzles tomorrow.',
 'Nog geen oefenstellingen gevonden.':'No puzzles yet.',Categorie:'Category',Alle:'All',Puzzel:'Puzzle',Opgelost:'Solved','Te oefenen':'To practise',
 Oplossing:'Solution',Opnieuw:'Retry','Volgende puzzel':'Next puzzle','Bekijk de gespeelde zet':'Review the move',
 'Goed gevonden!':'Well spotted!','De tegenstander heeft geantwoord. Jij bent aan zet.':'Your opponent replied. Your move.',
 'Deze zet wijkt af van de enginevariant. Zoek verder.':'This differs from the engine line. Try again.',
 'Oefening afgerond.':'Exercise complete.', 'Mat in 1':'Mate in 1','Mat in 2':'Mate in 2','Mat in 3':'Mate in 3',
 'Gemiste materiaalwinst':'Missed material gain','Verdedigende zetten':'Defence','Tactische kansen':'Tactical chances',
 'Blunders verbeteren':'Fix blunders',Opening:'Opening',Middenspel:'Middlegame',Eindspel:'Endgame',
 Analyse:'Analysis',Partijanalyse:'Game review','Beste zet':'Best move','Gespeelde zet':'Played move','Eigen variant':'Your variation',
 'Zet terug':'Undo','Terug naar de partij':'Back to game',Evaluatie:'Evaluation',Zetten:'Moves','Volgend leerpunt':'Next mistake',
 'Vorig leerpunt':'Previous mistake','Vorige zet':'Previous move','Volgende zet':'Next move','Bord draaien':'Flip board',
 'Beginstelling':'Starting position','Eindstelling':'Final position',Afspelen:'Play',Pauzeren:'Pause','Opgeslagen analyse':'Saved review',
 'Geforceerde zet':'Forced move',Gelijkwaardig:'Equivalent',Briljant:'Brilliant',Uitstekend:'Excellent','Goede zet':'Good move',
 Fout:'Mistake',Onnauwkeurigheid:'Inaccuracy','Gemiste kans':'Missed chance','Gemiste schaakmat':'Missed mate',
 'Ongedekt doel':'Undefended target','Gedekt doel':'Defended target',Vork:'Fork',Penning:'Pin','Dubbele aanval':'Double attack',
 'Ontdekte aanval':'Discovered attack',Koningsveiligheid:'King safety',Pat:'Stalemate',Schaakmat:'Checkmate',
 'Plak hier één PGN met uitslag…':'Paste one completed PGN…','Stockfish rekent…':'Stockfish is thinking…',
 'Partijen in wachtrij':'Queue games','Maand':'Month','Nieuwste partijen':'Recent games','Archief ophalen':'Fetch archive',
 'Speel meer partijen om spelfasen te vergelijken.':'Play more games to compare phases.',
 'Importeer een afgelopen partij. Bekijk de zetten met Stockfish en oefen de kansen die je hebt gemist.':'Import a completed game, review the moves with Stockfish and practise missed chances.'
};
export function tr(text:string){
 return settings.language==='en' ? english[text] ?? text : text;
}
export function advice(m:Move){
 if(settings.language!=='en')return [m.coach,m.detail].filter(Boolean).join(' ');
 const parts=[];
 if(m.missedMate)parts.push('A mate in '+Math.abs(m.before.mate!)+' was available.');
 if(m.allowedMate)parts.push('Your opponent can now mate in '+Math.abs(m.after.mate!)+'.');
 if(m.before.mate && !m.missedMate)parts.push('Mate in '+Math.abs(m.before.mate)+' for '+m.before.winner+'.');
 if(m.pattern)parts.push(tr(m.pattern)+' '+(m.marks??[]).join(', ')+'.');
 if(m.lost)parts.push('The short reply line costs '+m.lost+' material points.');
 if(m.drop)parts.push('Estimated score dropped by '+m.drop+' percentage points.');
 parts.push('Stockfish prefers '+m.best+'.');
 return parts.join(' ');
}