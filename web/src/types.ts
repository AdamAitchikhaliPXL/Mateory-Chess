import { reactive, watch } from 'vue';
export interface Score {
  cp: number | null;
  mate: number | null;
  winner?: string;
}
export interface Candidate {
  san: string;
  pv: string[];
  depth: number;
  score: Score;
  equal: boolean;
}
export interface Move {
  lines?: Candidate[];
  pattern?: string;
  detail?: string;
  marks?: string[];
  verified?: boolean;
  clock?: number | null;
  lost?: number;
  offer?: number;
  san: string;
  uci: string;
  fen: string;
  white: boolean;
  before: Score;
  after: Score;
  best: string;
  pv: string[];
  loss: number | null;
  accuracy: number;
  label: string;
  coach: string;
  phase: string;
  material: number;
  puzzle: string | null;
  puzzlePv?: string[];
  depth: number;
  drop: number;
  delayedMate?: boolean;
  missedMate: boolean;
  allowedMate: boolean;
}
export interface Game {
  id: number;
  headers: Record<string, string>;
  white: boolean;
  initial: string;
  pgn: string;
  ms: number;
  moves: Move[];
}
const defaults = {
  username: import.meta.env.MODE === 'browser' ? '' : 'chikhalii',
  language: 'nl',
  sync: false,
  color: import.meta.env.MODE === 'browser' ? 'white' : 'auto',
  ms: 150,
  board: 'green' as 'green' | 'blue' | 'brown',
  pieces: 'classic' as 'classic' | 'modern',
  animation: true,
  sound: false,
  light: false,
};
function savedSettings() {
  try {
    return JSON.parse(localStorage.getItem('mateory') || '{}');
  } catch {
    return {};
  }
}
export const settings = reactive<typeof defaults>({
  ...defaults,
  ...savedSettings(),
});
watch(
  settings,
  (s) => {
    if (import.meta.env.MODE !== 'browser') localStorage.setItem('mateory', JSON.stringify(s));
    document.documentElement.lang = s.language;
    document.documentElement.classList.toggle('light', s.light);
    document.documentElement.classList.toggle('still', !s.animation);
  },
  { immediate: true },
);
