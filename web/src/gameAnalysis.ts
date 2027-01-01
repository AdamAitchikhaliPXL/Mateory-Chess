import { Chess, type Move as Played } from 'chess.js';
import type { Game, Move, Score } from './types';
import { startEngine, type Position } from './stockfish';

function chance(score: Score, white: boolean) {
  if (score.mate !== null) return Number(score.winner === (white ? 'white' : 'black'));
  const points = Math.min(4000, Math.max(-4000, score.cp ?? 0));
  return 1 / (1 + Math.exp((points * (white ? -1 : 1)) / 250));
}

// Dezelfde grenzen als in src/coach.py. Verlies telt vanuit de speler aan zet.
function classify(move: Played, previous: Position, next: Position, forced: boolean) {
  const before = previous.score,
    after = next.score;
  const white = move.color === 'w';
  const start = chance(before, white),
    end = chance(after, white);
  const best = previous.lines[0].pv[0] === move.lan;
  const equal = previous.lines.some((c) => c.equal && c.pv[0] === move.lan);
  const drop = best || forced ? 0 : Math.max(0, start - end);
  let loss = null;
  if (before.cp !== null && after.cp !== null) {
    loss = best || forced ? 0 : Math.max(0, (before.cp - after.cp) * (white ? 1 : -1));
  }
  const missedMate = start === 1 && end !== 1 && !best;
  const allowedMate = end === 0 && start !== 0 && !best;
  const delayedMate =
    start === 1 && end === 1 && !best && Math.abs(after.mate!) >= Math.abs(before.mate!);
  let label = 'Goede zet';
  if (forced) label = 'Geforceerde zet';
  else if (best) label = 'Beste zet';
  else if (missedMate) label = 'Gemiste schaakmat';
  else if (delayedMate) label = 'Gemiste kans';
  else if (equal && !allowedMate && drop <= 0.03) label = 'Gelijkwaardig';
  else if (allowedMate || drop >= 0.25) label = 'Blunder';
  else if (start >= 0.7 && end < 0.55) label = 'Gemiste kans';
  else if (drop >= 0.12) label = 'Fout';
  else if (drop >= 0.05) label = 'Onnauwkeurigheid';
  else if (drop < 0.015) label = 'Uitstekend';
  let penalty = Math.max(drop, Math.min(0.06, (loss ?? 0) / 5000));
  if (delayedMate) penalty = Math.max(penalty, 0.03);
  if (missedMate) penalty = Math.max(penalty, 0.12);
  if (allowedMate) penalty = Math.max(penalty, 0.25);
  const accuracy = best || forced ? 100 : Math.round(1000 * Math.exp(-4 * penalty)) / 10;
  return {
    white,
    before,
    after,
    loss,
    label,
    missedMate,
    allowedMate,
    delayedMate,
    accuracy,
    drop: Math.round(drop * 10000) / 100,
  };
}

function material(board: Chess) {
  let balance = 0,
    heavy = 0;
  for (const piece of board.board().flat()) {
    if (!piece) continue;
    const value = { p: 1, b: 3, n: 3, r: 5, q: 9, k: 0 }[piece.type];
    balance += piece.color === 'w' ? value : -value;
    if (piece.type !== 'p') heavy += value;
  }
  return { balance, heavy };
}

// Controleer een eventueel offer op een kopie. De gespeelde partij blijft intact.
function checkCapture(row: Move, move: Played, next: Position, initial: number) {
  const replies = next.lines[0]?.pv;
  if (!replies?.length) return;
  const test = new Chess(row.fen);
  const reply = test.move(replies[0]);
  if (!reply.captured || reply.isEnPassant()) return;
  const defended = test.moves({ verbose: true }).some((m) => m.to === reply.to);
  row.pattern = defended ? 'Gedekt doel' : 'Ongedekt doel';
  row.marks = [reply.to, reply.from];
  row.detail =
    'Het stuk op ' +
    reply.from +
    ' kan slaan op ' +
    reply.to +
    '. ' +
    (defended ? 'Terugslaan is mogelijk.' : 'Je kunt niet terugslaan.');
  const sign = row.white ? 1 : -1;
  const cost = sign * (initial - material(test).balance);
  if (replies[1]) test.move(replies[1]);
  row.lost = Math.max(0, sign * (initial - material(test).balance));
  if (row.lost)
    row.detail += ' In dit korte vervolg verlies je netto ' + row.lost + ' materiaalpunten.';
  if (reply.to !== move.to || !replies[1]) return;
  row.offer = Math.max(0, Math.min(cost, row.lost));
  if (row.offer < 2 || !row.verified || row.san !== row.best || !row.lines || row.lines.length < 2)
    return;
  const winner = row.white ? 'white' : 'black';
  if (row.before.winner !== winner || row.after.winner !== winner) return;
  if (row.lines.slice(1).some((line) => line.score.winner === winner)) return;
  const distance = Math.abs(row.before.mate!);
  if (row.pv.length !== 2 * distance - 1 || Math.abs(row.after.mate!) !== distance - 1) return;
  if (row.pv[1] !== replies[0] || row.pv[2] !== replies[1]) return;
  for (const step of row.pv.slice(3)) test.move(step);
  if (test.isCheckmate()) {
    row.label = 'Briljant';
    row.detail =
      'Het materiaaloffer leidt tot mat. De andere berekende zetten tonen geen mat voor jou.';
  }
}

function explain(row: Move, board: Chess) {
  if (board.isCheckmate()) {
    row.pattern = 'Schaakmat';
    return 'Schaakmat. De koning heeft geen legale verdediging.';
  }
  if (board.isStalemate()) {
    row.pattern = 'Pat';
    return 'Pat. De partij eindigt in remise.';
  }
  if (board.isThreefoldRepetition() && row.after.cp === 0)
    return 'De stelling komt voor de derde keer voor. Remise.';
  if (board.isInsufficientMaterial()) return 'Remise door te weinig materiaal.';
  if (row.label === 'Geforceerde zet') return 'Dit was de enige legale zet.';
  if (row.missedMate)
    return (
      'Stockfish zag mat in ' +
      Math.abs(row.before.mate!) +
      ' met ' +
      row.best +
      '. Na deze zet is die mat niet meer gevonden.'
    );
  if (row.allowedMate)
    return (
      'De tegenstander kan mat geven in ' +
      Math.abs(row.after.mate!) +
      '. Stockfish kiest ' +
      row.best +
      '.'
    );
  if (row.delayedMate) return 'Met ' + row.best + ' kon je sneller mat geven.';
  if (row.san === row.best) return 'Dit is de eerste keuze van Stockfish.';
  if (row.label === 'Gelijkwaardig') return 'Deze zet is vrijwel even goed als ' + row.best + '.';
  return (
    'Stockfish kiest ' + row.best + '. De geschatte score daalt met ' + row.drop + ' procentpunten.'
  );
}

export function parseGame(pgn: string, color: string, username: string, ms: number): Game {
  const board = new Chess();
  if (new Blob([pgn]).size > 262144)
    throw Error('Gebruik één PGN-tekstbestand van maximaal 256 KiB.');
  try {
    board.loadPgn(pgn.trim());
  } catch {
    throw Error('Geen geldige zettenreeks. Controleer de PGN.');
  }
  const history = board.history({ verbose: true });
  if (!history.length) throw Error('Geen geldige zettenreeks. Controleer de PGN.');
  if (history.length > 500) throw Error('Maximaal 500 halve zetten per partij.');
  const headers = board.getHeaders();
  if (headers.Variant && !['standard', 'chess'].includes(headers.Variant.toLowerCase()))
    throw Error('Alleen standaardschaak wordt ondersteund.');
  const tag = pgn.match(/^\[Result\s+"([^"]+)"\]/m)?.[1];
  if (tag && tag !== headers.Result) throw Error('Uitslag in de kop en zettenlijst verschilt.');
  let result = '';
  if (board.isCheckmate()) result = board.turn() === 'w' ? '0-1' : '1-0';
  else if (board.isStalemate() || board.isInsufficientMaterial()) result = '1/2-1/2';
  if (result && headers.Result !== '*' && headers.Result !== result)
    throw Error('De uitslag klopt niet met de eindstelling.');
  if (result) headers.Result = result;
  if (!['1-0', '0-1', '1/2-1/2'].includes(headers.Result))
    throw Error('Alleen afgelopen partijen met uitslag zijn toegestaan.');
  let white = color === 'white';
  if (color === 'auto') {
    const name = username.trim().toLowerCase();
    white = headers.White?.toLowerCase() === name;
    if (!name || white === (headers.Black?.toLowerCase() === name))
      throw Error('Kleur niet herkend. Kies zelf wit of zwart.');
  }
  return { id: 0, initial: history[0].before, headers, pgn, white, ms, moves: [] };
}

export async function analyseGame(
  game: Game,
  engine: ReturnType<typeof startEngine>,
  progress: (done: number, total: number) => void,
) {
  const source = new Chess();
  source.loadPgn(game.pgn.trim());
  const moves = source.history({ verbose: true });
  const comments = new Map(source.getComments().map((c) => [c.fen, c.comment]));
  const board = new Chess(game.initial);
  const played: string[] = [];
  progress(0, moves.length);
  let previous = await engine.evaluate(board, game.ms);
  for (const step of moves) {
    if (!previous.lines.length) throw Error('Er staan zetten na het einde van de partij.');
    const forced = board.moves().length === 1;
    const initial = material(board);
    const phase =
      initial.heavy <= 20 ? 'Eindspel' : board.moveNumber() <= 10 ? 'Opening' : 'Middenspel';
    const move = board.move(step.lan);
    played.push(move.lan);
    const position = 'fen ' + game.initial + ' moves ' + played.join(' ');
    const final = played.length === moves.length;
    const next = await engine.evaluate(
      board,
      game.ms,
      position,
      previous.score.mate !== null,
      final,
    );
    const best = previous.lines[0];
    const row: Move = {
      ...classify(move, previous, next, forced),
      phase,
      fen: board.fen(),
      san: move.san,
      uci: move.lan,
      best: best.san,
      pv: best.pv,
      lines: previous.lines,
      verified: previous.verified,
      depth: best.depth,
      material: material(board).balance,
      coach: '',
      puzzle: null,
    };
    const clock = comments.get(row.fen)?.match(/%clk (\d+):(\d+):([\d.]+)/);
    if (clock) row.clock = Number(clock[1]) * 3600 + Number(clock[2]) * 60 + Number(clock[3]);
    row.coach = explain(row, board);
    checkCapture(row, move, next, initial.balance);
    game.moves.push(row);
    progress(played.length, moves.length);
    previous = next;
  }
  return game;
}
