import { tr } from './i18n';
import type { Score } from './types';
export function format(s: Score) {
  if (s.mate === 0) return tr('Mat');
  if (s.mate != null) return (s.mate > 0 ? '+' : '−') + 'M' + Math.abs(s.mate);
  return ((s.cp ?? 0) > 0 ? '+' : '') + ((s.cp ?? 0) / 100).toFixed(2);
}
export function level(s: Score) {
  if (s.mate != null) return s.mate > 0 || s.winner === 'white' ? 100 : 0;
  return 50 + 49 * Math.tanh((s.cp ?? 0) / 550);
}
export const colors: Record<string, string> = {
  Blunder: '#ee644f',
  Fout: '#f49846',
  Onnauwkeurigheid: '#dcb449',
  'Gemiste kans': '#c594f6',
  'Gemiste schaakmat': '#ec688f',
};
export function tint(label: string) {
  return colors[label] ?? 'var(--accent)';
}

export const badges: Record<string, string> = {
  Blunder: '??',
  Fout: '?',
  Onnauwkeurigheid: '?!',
  'Gemiste kans': '?!',
  'Gemiste schaakmat': 'M?',
  Briljant: '!!',
  'Beste zet': '★',
  Gelijkwaardig: '≈',
};
