import workerUrl from 'stockfish/src/stockfish-18-lite-single.js?url';
import wasmUrl from 'stockfish/src/stockfish-18-lite-single.wasm?url';
import { Chess } from 'chess.js';
import type { Candidate, Score } from './types';

export type Position = { score: Score; lines: Candidate[]; verified: boolean };

function sameScore(a: Score, b: Score) {
  if (a.cp !== null && b.cp !== null) return Math.abs(a.cp - b.cp) <= 20;
  return a.mate === b.mate && a.winner === b.winner;
}

// De engine telt vanuit de speler aan zet. De review telt vanuit wit.
function readLine(board: Chess, text: string) {
  const match = text.match(/depth (\d+).*?multipv (\d+) score (cp|mate) (-?\d+) .*?\bpv (.+)/);
  if (!match || text.includes('bound')) return;
  const [, depth, rank, kind, raw, moves] = match;
  const value = Number(raw) * (board.turn() === 'w' ? 1 : -1);
  const score: Score =
    kind === 'cp'
      ? { cp: value, mate: null }
      : { cp: null, mate: value, winner: value > 0 ? 'white' : 'black' };
  const pv = moves.trim().split(/\s+/).slice(0, 12);
  return { rank: Number(rank), depth: Number(depth), score, pv };
}

export function startEngine() {
  const worker = new Worker(workerUrl + '#' + encodeURIComponent(wasmUrl));
  let ready = false;
  let running = false;
  let fail = () => {};
  function stop() {
    fail();
    worker.terminate();
  }

  // Wacht op bestmove voor de volgende stelling. Eén worker per partij.
  function search(board: Chess, ms: number, position: string): Promise<Position> {
    if (running) throw Error('Stockfish is bezet of niet bereikbaar.');
    running = true;
    return new Promise((resolve, reject) => {
      let timer = setTimeout(() => stop(), 30000);
      fail = () => {
        clearTimeout(timer);
        reject(Error('Browseranalyse mislukt.'));
      };
      // Bij tijdnood kan bestmove afwijken van de laatste volledige MultiPV-ronde.
      // Bewaar de laatste exacte score per zet, ook als de rangorde verandert.
      const lines = new Map<string, NonNullable<ReturnType<typeof readLine>>>();
      const ranks = new Map<number, string>();
      let retried = false;
      function go() {
        worker.postMessage('position ' + position);
        worker.postMessage('go movetime ' + ms);
      }
      worker.onerror = stop;
      worker.onmessage = ({ data }) => {
        if (data === 'uciok') {
          worker.postMessage('setoption name MultiPV value 3');
          worker.postMessage('isready');
        }
        if (data === 'readyok') {
          ready = true;
          go();
        }
        const info = readLine(board, data);
        if (info) {
          lines.set(info.pv[0], info);
          ranks.set(info.rank, info.pv[0]);
        }
        if (!data.startsWith('bestmove')) return;
        clearTimeout(timer);
        running = false;
        try {
          const best = data.split(' ')[1];
          if (!lines.has(best) && !retried) {
            retried = true;
            lines.clear();
            ranks.clear();
            timer = setTimeout(stop, 30000);
            running = true;
            worker.postMessage('go movetime ' + Math.max(ms, 250));
            return;
          }
          const choices: Candidate[] = [];
          const ordered = new Set([best, ranks.get(1), ranks.get(2), ranks.get(3)]);
          for (const move of ordered) {
            if (!move || choices.length === 3) continue;
            const line = lines.get(move);
            if (!line) continue;
            const { score, depth, pv } = line;
            const copy = new Chess(board.fen());
            const san = copy.move(pv[0]).san;

            choices.push({
              score,
              depth,
              pv,
              san,
              equal: !choices.length || sameScore(choices[0].score, score),
            });
          }
          if (!choices.length || choices[0].pv[0] !== best) throw Error();
          resolve({ score: choices[0].score, lines: choices, verified: false });
        } catch {
          fail();
        }
      };
      if (ready) go();
      else worker.postMessage('uci');
    });
  }
  async function evaluate(
    board: Chess,
    ms: number,
    position = 'fen ' + board.fen(),
    again = false,
    final = true,
  ): Promise<Position> {
    if (board.isCheckmate()) {
      return {
        score: { cp: null, mate: 0, winner: board.turn() === 'w' ? 'black' : 'white' },
        lines: [],
        verified: false,
      };
    }
    if (board.isStalemate() || board.isInsufficientMaterial() || (final && board.isDraw())) {
      return { score: { cp: 0, mate: null }, lines: [], verified: false };
    }
    const first = await search(board, ms, position);
    if (first.score.mate === null && !again) return first;
    const checked = await search(board, Math.min(3000, Math.max(120, ms * 2)), position);
    checked.verified =
      first.score.mate !== null &&
      sameScore(first.score, checked.score) &&
      first.lines[0].pv[0] === checked.lines[0].pv[0];
    return checked;
  }
  return { evaluate, stop };
}
