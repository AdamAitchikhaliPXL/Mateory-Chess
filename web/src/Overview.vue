<script setup lang="ts">
import { tr } from './i18n';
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
import PlayerProfile from './PlayerProfile.vue';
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
  const buckets = new Map<string, Game[]>();
  for (const game of games.value) {
    const name = key(game);
    const group = buckets.get(name) ?? [];
    group.push(game);
    buckets.set(name, group);
  }
  const result = [];
  for (const [k, arr] of buckets) {
    result.push({ k, n: arr.length, win: winrate(arr), acc: pct(mean(arr.map(accuracy))) });
  }
  return result.sort((a, b) => b.n - a.n);
}
const sections = computed(() => [
  { title: 'Kleur', rows: groups(color) },
  { title: 'Speeltempo', rows: groups((g) => clock(g.headers.TimeControl)) },
  {
    title: 'Openingen',
    rows: groups((g) =>
      [g.headers.ECO, tr(g.headers.Opening || 'Onbekend')].filter(Boolean).join(' · '),
    ).slice(0, 8),
  },
]);
async function remove(g: Game) {
  if (
    !confirm(
      tr('Partij tegen {name} met analyse en pogingen verwijderen?').replace('{name}', opponent(g)),
    )
  )
    return;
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
    <small v-if="!stats && !history" class="eyebrow">{{
      tr('Elke zet vertelt een verhaal.')
    }}</small>
    <h1>
      {{
        history
          ? tr('Partijen')
          : stats
            ? tr('Statistieken')
            : tr('Welkom') + (settings.username ? ', ' + settings.username : '')
      }}
    </h1>
  </div>
  <section v-if="!games.length" class="columns panel empty">
    <div class="stack">
      <h2>{{ tr('Ontdek je eerste leerpunten') }}</h2>
      <p>
        {{
          tr(
            'Importeer een afgelopen partij. Bekijk de zetten met Stockfish en oefen de kansen die je hebt gemist.',
          )
        }}
      </p>
      <RouterLink class="btn primary" to="/import"
        ><Plus /> {{ tr('Partij importeren') }}
      </RouterLink>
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
          <small>{{ tr(title) }}</small><b>{{ value }}</b>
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
            <small class="eyebrow"> {{ tr('Laatste analyse') }} </small>
            <h2>{{ opponent(latest) }}</h2>
            <span class="muted"
              >{{ tr(latest.headers.Opening || 'Onbekend') }} ·
              {{ clock(latest.headers.TimeControl) }}</span
            >
            <RouterLink class="btn" :to="'/review/' + latest.id + '?ply=' + keyMove">
              {{ tr('Bekijk partij') }} <ArrowUpRight
            /></RouterLink>
          </div>
        </section>
        <section v-else class="panel stack">
          <h2>{{ tr('Nauwkeurigheid per fase') }}</h2>
          <div v-for="phase in ['Opening', 'Middenspel', 'Eindspel']" class="row spread">
            {{ tr(phase) }}
            <b>{{ pct(mean(moves.filter((m) => m.phase === phase).map((m) => m.accuracy))) }}</b>
          </div>
          <h2>{{ tr('Terugkerende fouten') }}</h2>
          <div
            class="row spread"
            v-for="label in ['Blunder', 'Fout', 'Onnauwkeurigheid', 'Gemiste kans']"
          >
            {{ tr(label) }}<b>{{ moves.filter((m) => m.label === label).length }}</b>
          </div>
        </section>
      </div>
      <div class="outcomes row">
        <span v-for="o in outcomes"
          ><b>{{ tally(o) }}</b> {{ tr(o).toLowerCase() }}</span
        >
      </div>
      <PlayerProfile v-if="stats" />
      <div v-if="stats" class="breakdowns">
        <section v-for="s in sections" class="panel stack">
          <h2>{{ tr(s.title) }}</h2>
          <small> {{ tr('Partijen · winst · nauwkeurigheid') }} </small>
          <div v-for="r in s.rows" class="row spread">
            {{ tr(r.k) }} <b>{{ r.n }} · {{ r.win }} · {{ r.acc }}</b>
          </div>
        </section>
      </div>
    </template>
    <div v-else class="filters">
      <input :placeholder="tr('Zoek tegenstander')" v-model="q" :aria-label="tr('Tegenstander')" />
      <select v-model="side" :aria-label="tr('Kleur')">
        <option value="">{{ tr('Elke kleur') }}</option>
        <option value="Wit">{{ tr('Wit') }}</option>
        <option value="Zwart">{{ tr('Zwart') }}</option>
      </select>
      <select v-model="result" :aria-label="tr('Resultaat')">
        <option value="">{{ tr('Elk resultaat') }}</option>
        <option v-for="o in outcomes" :value="o">{{ tr(o) }}</option>
      </select>
      <input type="date" :aria-label="tr('Datum')" v-model="date" />
      <select v-model="time" :aria-label="tr('Tempo')">
        <option value="">{{ tr('Elk tempo') }}</option>
        <option
          v-for="t in new Set(games.map((g) => g.headers.TimeControl).filter(Boolean))"
          :value="t"
        >
          {{ clock(t) }}
        </option>
      </select>
      <select v-model="sort" :aria-label="tr('Sortering')">
        <option>Recent</option>
        <option value="Nauwkeurigheid">{{ tr('Nauwkeurigheid') }}</option>
        <option value="Fouten">{{ tr('Fouten') }}</option>
      </select>
    </div>
    <div :class="{ lower: !history && !stats }">
      <section class="panel stack">
        <div class="row spread">
          <h2>{{ tr(history ? 'Alle analyses' : 'Recente partijen') }}</h2>
          <RouterLink v-if="!history" to="/history"> {{ tr('Alles bekijken') }} </RouterLink>
        </div>
        <p v-if="message" role="alert">{{ tr(message) }}</p>
        <p v-if="!list.length">{{ tr('Geen partijen met deze filters.') }}</p>
        <div v-for="g in list" :key="g.id" class="game">
          <RouterLink :to="'/review/' + g.id" class="entry">
            <span class="disc" :class="{ white: g.white }" :title="tr(color(g))"></span>
            <span
              ><b>{{ opponent(g) }}</b
              ><small>{{ g.headers.Date }} · {{ clock(g.headers.TimeControl) }}</small></span
            >
            <span :class="outcome(g)">{{ tr(outcome(g)) }}</span>
            <b :title="tr('Nauwkeurigheid')">{{ pct(accuracy(g)) }}</b>
            <small v-if="history || stats"
              >{{ errors(g) }} {{ tr('fouten') }} · {{ count(g, 'Blunder') }} blunders</small
            >
            <ChevronRight
          /></RouterLink>
          <div class="row actions" v-if="history">
            <RouterLink class="btn" :title="tr('Opnieuw analyseren')" :to="'/import?id=' + g.id"
              ><RefreshCw
            /></RouterLink>
            <button :title="tr('PGN exporteren')" @click="download(g)"><Download /></button>
            <button :title="tr('Verwijderen')" @click="remove(g)"><Trash2 /></button>
          </div>
        </div>
      </section>
      <section v-if="!stats && !history" class="panel stack">
        <h2 class="row"><Target /> {{ tr('Jouw training') }}</h2>
        <template v-if="tasks.length"
          ><small> {{ tr('Begin bij je grootste nauwkeurigheidsverlies') }} </small>
          <RouterLink
            class="row spread lesson"
            v-for="cat in [...new Set(tasks.map((m) => m.puzzle))].slice(0, 4)"
            :to="'/training?category=' + cat"
            >{{ tr(cat!) }} <b>{{ tasks.filter((m) => m.puzzle === cat).length }}</b></RouterLink
          >
          <RouterLink class="btn primary" to="/training">
            {{ tr('Start training') }} <ArrowUpRight /></RouterLink
        ></template>
        <p v-else>{{ tr('Nog geen oefenstellingen gevonden.') }}</p>
      </section>
    </div>
  </template>
</template>
