import workerUrl from 'stockfish/src/stockfish-18-lite-single.js?url';
import wasmUrl from 'stockfish/src/stockfish-18-lite-single.wasm?url';
import { notation } from './boardUtils';

// Eén korte zoekactie per stelling. De aanroeper stopt de worker bij navigatie.
export function analyse(fen: string, finish: (line: string) => void) {
  const worker = new Worker(workerUrl + '#' + encodeURIComponent(wasmUrl));
  const timeout = window.setTimeout(() => complete(''), 30000);
  let line = '';
  function stop() {
    clearTimeout(timeout);
    worker.terminate();
  }
  function complete(result: string) {
    stop();
    finish(result);
  }
  worker.onerror = () => complete('');
  worker.onmessage = ({ data }) => {
    if (data === 'uciok') worker.postMessage('isready');
    if (data === 'readyok') {
      worker.postMessage('position fen ' + fen);
      worker.postMessage('go movetime 500');
    }
    const match = data.match(/score (cp|mate) (-?\d+) .*?\bpv (.+)/);
    if (match) {
      // UCI rapporteert voor de speler aan zet. Toon altijd het witte perspectief.
      const value = Number(match[2]) * (fen.split(' ')[1] === 'w' ? 1 : -1);
      const score = match[1] === 'mate' ? '#' + value : (value / 100).toFixed(2);
      const moves = match[3].trim().split(' ').slice(0, 6);
      line = score + ' · ' + notation(fen, moves).join(' ');
    }
    if (data.startsWith('bestmove')) complete(line);
  };
  worker.postMessage('uci');
  return stop;
}
