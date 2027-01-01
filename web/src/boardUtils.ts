import { Chess } from 'chess.js';

export function pieceImage(piece: string, modern: boolean) {
  return '/pieces/' + (modern ? 'merida/' : 'cburnett/') + piece + '.svg';
}

export function notation(fen: string, moves: string[]) {
  const board = new Chess(fen);
  return moves.map((move) => board.move(move).san);
}

let audio: AudioContext | undefined;
export function playClick() {
  if (!window.AudioContext) return;
  audio ??= new AudioContext();
  if (audio.state === 'suspended') void audio.resume();
  const t = audio.currentTime;
  const tone = audio.createOscillator();
  const gain = audio.createGain();
  tone.frequency.setValueAtTime(540, t);
  tone.frequency.exponentialRampToValueAtTime(95, t + 0.045);
  gain.gain.setValueAtTime(0.13, t);
  gain.gain.exponentialRampToValueAtTime(0.0001, t + 0.055);
  tone.connect(gain).connect(audio.destination);
  tone.start();
  tone.stop(t + 0.06);
}

export function materialAfter(initial: string, moves: string[]) {
  const board = new Chess(initial);
  const captured: Record<string, string[]> = { w: [], b: [] };
  for (const move of moves) {
    const m = board.move(move);
    if (m.captured)
      captured[m.color].push((m.color === 'w' ? 'b' : 'w') + m.captured.toUpperCase());
  }
  let balance = 0;
  for (const p of board.board().flat()) {
    if (p) balance += (p.color === 'w' ? 1 : -1) * { p: 1, b: 3, n: 3, r: 5, q: 9, k: 0 }[p.type];
  }
  return { captured, balance };
}
