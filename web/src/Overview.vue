<script setup lang="ts">
import { computed, ref } from 'vue';
import { useRoute } from 'vue-router';
import { ArrowUpRight, Trash2, Download, RefreshCw, Target, ChevronRight, Plus } from '@lucide/vue';
import {
  games,
  api,
  reload,
  opponent,
  outcome,
  accuracy,
  pct,
  mean,
  own,
  count,
  clock,
} from './library';
import { settings, type Game } from './types';
import Trend from './Trend.vue';
import Board from './Board.vue';
import { DEFAULT_POSITION } from 'chess.js';
const route = useRoute();
const history = route.path === '/history',
  stats = route.path === '/stats';
const q = ref(''),
  side = ref(''),
  result = ref(''),
  date = ref(''),
  time = ref(''),
  sort = ref('Recent');
const message = ref('');
const outcomes = ['Gewonnen', 'Remise', 'Verloren'];
const color = (g: Game) => (g.white ? 'Wit' : 'Zwart');
const errors = (g: Game) => count(g, 'Blunder') + count(g, 'Fout') + count(g, 'Gemiste schaakmat');
const list = computed(() => {
  if (!history) return games.value.slice(0, stats ? 20 : 5);
  const rows = games.value.filter(
    (g) =>
      opponent(g).toLowerCase().includes(q.value.toLowerCase()) &&
      (!side.value || color(g) === side.value) &&
      (!result.value || result.value === outcome(g)) &&
      (!date.value || g.headers.Date.replaceAll('.', '-') === date.value) &&
      (!time.value || time.value === g.headers.TimeControl),
  );
  if (sort.value === 'Nauwkeurigheid') rows.sort((a, b) => accuracy(b) - accuracy(a));
  if (sort.value === 'Fouten') rows.sort((a, b) => errors(b) - errors(a));
  return rows;
});
const moves = computed(() => games.value.flatMap(own));
const tasks = computed(() =>
  moves.value.filter((m) => m.puzzle).sort((a, b) => a.accuracy - b.accuracy),
);
const latest = computed(() => games.value[0]);
const keyMove = computed(() =>
  Math.max(1, latest.value.moves.findIndex((m) => m.white === latest.value.white && m.puzzle) + 1),
);
const tally = (s: string) => games.value.filter((g) => outcome(g) === s).length;
const winrate = (arr: Game[]) =>
  pct((100 * arr.filter((g) => outcome(g) === 'Gewonnen').length) / arr.length);
function groups(key: (g: Game) => string) {
  return [...new Set(games.value.map(key))]
    .map((k) => {
      const arr = games.value.filter((g) => key(g) === k);
      return { k, n: arr.length, win: winrate(arr), acc: pct(mean(arr.map(accuracy))) };
    })
    .sort((a, b) => b.n - a.n);
}
const sections = computed(() => [
  { title: 'Kleur', rows: groups(color) },
  { title: 'Speeltempo', rows: groups((g) => clock(g.headers.TimeControl)) },
  { title: 'Openingen', rows: groups((g) => g.headers.Opening).slice(0, 8) },
]);
async function remove(g: Game) {
  if (!confirm('Partij tegen ' + opponent(g) + ' met analyse en pogingen verwijderen?')) return;
  try {
    await api('games/' + g.id, undefined, 'DELETE');
    await reload();
  } catch (e) {
    message.value = (e as Error).message;
  }
}
function download(g: Game) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([g.pgn], { type: 'application/x-chess-pgn' }));
  a.download = 'mateory-' + g.id + '.pgn';
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
</script>
<template>
  <div class="pagehead">
    <small v-if="!stats && !history" class="eyebrow">Every move tells a story.</small>
    <h1>
      {{
        history
          ? 'Partijen'
          : stats
            ? 'Statistieken'
            : 'Welkom' + (settings.username ? ', ' + settings.username : '')
      }}
    </h1>
  </div>
  <section v-if="!games.length" class="columns panel empty">
    <div class="stack">
      <h2>Ontdek je eerste leerpunten</h2>
      <p>
        Importeer een afgelopen partij. Bekijk de zetten met Stockfish en oefen de kansen die je
        hebt gemist.
      </p>
      <RouterLink class="btn primary" to="/import"><Plus />Partij importeren</RouterLink>
    </div>
    <Board :fen="DEFAULT_POSITION" :flipped="false" locked />
  </section>
  <template v-else>
    <template v-if="!history">
      <section class="metrics panel">
        <div
          v-for="[title, value] in [
            ['Partijen', games.length],
            ['Nauwkeurigheid', pct(mean(games.map(accuracy)))],
            ['Winpercentage', winrate(games)],
            [
              'Blunders / partij',
              mean(games.map((g) => count(g, 'Blunder')))
                .toFixed(1)
                .replace('.', ','),
            ],
            ['Gemiste matroutes', moves.filter((m) => m.missedMate).length],
          ]"
        >
          <small>{{ title }}</small><b>{{ value }}</b>
        </div>
      </section>
      <div class="columns">
        <Trend />
        <section v-if="!stats" class="panel feature">
          <Board
            :fen="latest.moves[keyMove - 1].fen"
            :flipped="!latest.white"
            :last="latest.moves[keyMove - 1].uci"
            locked
          />
          <div class="stack">
            <small class="eyebrow">Laatste analyse</small>
            <h2>{{ opponent(latest) }}</h2>
            <span class="muted"
              >{{ latest.headers.Opening }} · {{ clock(latest.headers.TimeControl) }}</span
            >
            <RouterLink class="btn" :to="'/review/' + latest.id + '?ply=' + keyMove"
              >Bekijk partij <ArrowUpRight
            /></RouterLink>
          </div>
        </section>
        <section v-else class="panel stack">
          <h2>Nauwkeurigheid per fase</h2>
          <div v-for="phase in ['Opening', 'Middenspel', 'Eindspel']" class="row spread">
            {{ phase }}
            <b>{{ pct(mean(moves.filter((m) => m.phase === phase).map((m) => m.accuracy))) }}</b>
          </div>
          <h2>Terugkerende fouten</h2>
          <div
            class="row spread"
            v-for="label in ['Blunder', 'Fout', 'Onnauwkeurigheid', 'Gemiste kans']"
          >
            {{ label }}<b>{{ moves.filter((m) => m.label === label).length }}</b>
          </div>
        </section>
      </div>
      <div class="outcomes row">
        <span v-for="o in outcomes"
          ><b>{{ tally(o) }}</b> {{ o.toLowerCase() }}</span
        >
      </div>
      <div v-if="stats" class="breakdowns">
        <section v-for="s in sections" class="panel stack">
          <h2>{{ s.title }}</h2>
          <small>Partijen · winst · nauwkeurigheid</small>
          <div v-for="r in s.rows" class="row spread">
            {{ r.k }} <b>{{ r.n }} · {{ r.win }} · {{ r.acc }}</b>
          </div>
        </section>
      </div>
    </template>
    <div v-else class="filters">
      <input placeholder="Zoek tegenstander" v-model="q" aria-label="Tegenstander" />
      <select v-model="side" aria-label="Kleur">
        <option value="">Elke kleur</option>
        <option>Wit</option>
        <option>Zwart</option>
      </select>
      <select v-model="result" aria-label="Resultaat">
        <option value="">Elk resultaat</option>
        <option v-for="o in outcomes">{{ o }}</option>
      </select>
      <input type="date" aria-label="Datum" v-model="date" />
      <select v-model="time" aria-label="Tempo">
        <option value="">Elk tempo</option>
        <option
          v-for="t in new Set(games.map((g) => g.headers.TimeControl).filter(Boolean))"
          :value="t"
        >
          {{ clock(t) }}
        </option>
      </select>
      <select v-model="sort" aria-label="Sortering">
        <option>Recent</option>
        <option>Nauwkeurigheid</option>
        <option>Fouten</option>
      </select>
    </div>
    <div :class="{ lower: !history && !stats }">
      <section class="panel stack">
        <div class="row spread">
          <h2>{{ history ? 'Alle analyses' : 'Recente partijen' }}</h2>
          <RouterLink v-if="!history" to="/history">Alles bekijken</RouterLink>
        </div>
        <p v-if="message" role="alert">{{ message }}</p>
        <p v-if="!list.length">Geen partijen met deze filters.</p>
        <div v-for="g in list" :key="g.id" class="game">
          <RouterLink :to="'/review/' + g.id" class="entry">
            <span class="disc" :class="{ white: g.white }" :title="color(g)"></span>
            <span
              ><b>{{ opponent(g) }}</b
              ><small>{{ g.headers.Date }} · {{ clock(g.headers.TimeControl) }}</small></span
            >
            <span :class="outcome(g)">{{ outcome(g) }}</span>
            <b title="Nauwkeurigheid">{{ pct(accuracy(g)) }}</b>
            <small v-if="history || stats"
              >{{ errors(g) }} fouten · {{ count(g, 'Blunder') }} blunders</small
            >
            <ChevronRight
          /></RouterLink>
          <div class="row actions" v-if="history">
            <RouterLink class="btn" title="Opnieuw analyseren" :to="'/import?id=' + g.id"
              ><RefreshCw
            /></RouterLink>
            <button title="PGN exporteren" @click="download(g)"><Download /></button>
            <button title="Verwijderen" @click="remove(g)"><Trash2 /></button>
          </div>
        </div>
      </section>
      <section v-if="!stats && !history" class="panel stack">
        <h2 class="row"><Target />Jouw training</h2>
        <template v-if="tasks.length"
          ><small>Begin bij je grootste nauwkeurigheidsverlies</small>
          <RouterLink
            class="row spread lesson"
            v-for="cat in [...new Set(tasks.map((m) => m.puzzle))].slice(0, 4)"
            :to="'/training?category=' + cat"
            >{{ cat }} <b>{{ tasks.filter((m) => m.puzzle === cat).length }}</b></RouterLink
          >
          <RouterLink class="btn primary" to="/training">Start training <ArrowUpRight /></RouterLink
        ></template>
        <p v-else>Nog geen oefenstellingen gevonden.</p>
      </section>
    </div>
  </template>
</template>
