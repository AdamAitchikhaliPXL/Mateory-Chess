import { tr } from './i18n';
import { ref } from 'vue';
import type { Game } from './types';
export const games = ref<Game[]>([]);

export async function api(path: string, body?: object, method = body ? 'POST' : 'GET') {
  const r = await fetch('/api/' + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  }).catch(() => {
    throw Error('Lokale server niet beschikbaar.');
  });
  if (!r.ok)
    throw Error((await r.json().catch(() => ({}))).detail || 'Lokale server niet beschikbaar.');
  return r.json();
}
export async function reload() {
  games.value = await api('games');
}
export function opponent(g: Game) {
  return g.headers[g.white ? 'Black' : 'White'];
}
export const own = (g: Game) => g.moves.filter((m) => m.white === g.white);
export function mean(values: number[]) {
  const valid = values.filter(Number.isFinite);
  return valid.length ? valid.reduce((a, b) => a + b, 0) / valid.length : NaN;
}
export const accuracy = (g: Game) => mean(own(g).map((m) => m.accuracy));
export const count = (g: Game, label: string) => own(g).filter((m) => m.label === label).length;
export const outcome = (g: Game) =>
  g.headers.Result === '1/2-1/2'
    ? 'Remise'
    : (g.headers.Result === '1-0') === g.white
      ? 'Gewonnen'
      : 'Verloren';
export const pct = (n: number) => (Number.isFinite(n) ? Math.round(n) + '%' : '–');
export function clock(tc: string) {
  const m = /^(\d+)(\+\d+)?$/.exec(tc);
  return m && +m[1] % 60 === 0 ? +m[1] / 60 + ' min' + (m[2] || '') : tc || tr('Onbekend');
}
