<script setup lang="ts">
import { computed, ref, watch, nextTick, onMounted, onUnmounted } from 'vue';
import { useRoute } from 'vue-router';
import { Chess } from 'chess.js';
import {
  ArrowRight,
  StepBack,
  StepForward,
  ChevronLeft,
  ChevronRight,
  Play,
  Pause,
  FlipVertical2,
  Undo2,
  Star,
  Sparkles,
} from '@lucide/vue';
import { type Game, type Score, settings } from './types';
import { pieceImage, notation, playClick } from './boardUtils';
import Board from './Board.vue';

const props = defineProps<{ game: Game }>();
const route = useRoute();
const moves = computed(() => props.game.moves);
const ply = ref(0);
const flipped = ref(!props.game.white);
const summary = ref(false);
const preview = ref(false);
const branch = ref<string[]>([]);
const speed = ref(1);
const playing = ref(false);
const list = ref<HTMLElement>();
const hovered = ref<number>();
const current = computed(() => moves.value[ply.value - 1]);
function at(n: number) {
  return moves.value[n - 1]?.fen ?? props.game.initial;
}
const base = computed(() => at(ply.value - Number(preview.value)));
const position = computed(() => {
  const board = new Chess(base.value);
  branch.value.forEach((move) => board.move(move));
  return board;
});
const turn = computed(() => position.value.turn() === 'w');
const line = computed(() => notation(at(ply.value - 1), current.value?.pv ?? []));
const last = computed(
  () => branch.value.at(-1) ?? (preview.value ? undefined : current.value?.uci),
);
const scores = computed(() => [moves.value[0].before, ...moves.value.map((m) => m.after)]);
const score = computed(() => scores.value[ply.value - Number(preview.value)]);
const first = computed(() => {
  const fields = props.game.initial.split(' ');
  return (Number(fields[5]) - 1) * 2 + Number(fields[1] === 'b');
});
function number(n: number) {
  const index = first.value + n - 1;
  return Math.floor(index / 2) + 1 + (index % 2 ? '…' : '.');
}
function format(s: Score) {
  if (s.mate === 0) return 'Mat';
  if (s.mate != null) return (s.mate > 0 ? '+' : '−') + 'M' + Math.abs(s.mate);
  return ((s.cp ?? 0) > 0 ? '+' : '') + ((s.cp ?? 0) / 100).toFixed(2);
}
function level(s: Score) {
  if (s.mate != null) return s.mate > 0 || s.winner === 'white' ? 100 : 0;
  return 50 + 49 * Math.tanh((s.cp ?? 0) / 550);
}
const plot = computed(() =>
  scores.value.map((s, i) => (i * 600) / moves.value.length + ',' + (100 - level(s))).join(' '),
);
function inspect(e: MouseEvent) {
  const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
  hovered.value = Math.max(
    0,
    Math.min(
      moves.value.length,
      Math.round(((e.clientX - rect.left) / rect.width) * moves.value.length),
    ),
  );
}
const colors: Record<string, string> = {
  Blunder: '#ee644f',
  Fout: '#f49846',
  Onnauwkeurigheid: '#dcb449',
  'Gemiste kans': '#c594f6',
  'Gemiste schaakmat': '#ec688f',
};
function tint(label: string) {
  return colors[label] ?? 'var(--accent)';
}
const mine = computed(() =>
  moves.value.map((m, i) => ({ ...m, n: i + 1 })).filter((m) => m.white === props.game.white),
);
const mistakes = computed(() => mine.value.filter((m) => colors[m.label]));
const worst = computed(() => [...mistakes.value].sort((a, b) => a.accuracy - b.accuracy)[0]);
const groups = computed(() =>
  [...new Set(mine.value.map((m) => m.label))].map((label) => ({
    label,
    entries: mine.value.filter((m) => m.label === label),
  })),
);
const accuracy = computed(() =>
  mine.value.length
    ? Math.round(mine.value.reduce((sum, m) => sum + m.accuracy, 0) / mine.value.length) + '%'
    : '–',
);

// Replay once for captures, including en passant and promoted pieces.
const captures = computed(() => {
  const board = new Chess(props.game.initial);
  const captured: Record<string, string[]> = { w: [], b: [] };
  const played = moves.value.slice(0, ply.value - Number(preview.value)).map((m) => m.uci);
  for (const move of [...played, ...branch.value]) {
    const m = board.move(move);
    if (m.captured)
      captured[m.color].push((m.color === 'w' ? 'b' : 'w') + m.captured.toUpperCase());
  }
  let balance = 0;
  for (const p of board.board().flat()) {
    if (p) balance += (p.color === 'w' ? 1 : -1) * { p: 1, b: 3, n: 3, r: 5, q: 9, k: 0 }[p.type];
  }
  return { captured, balance };
});
const players = computed(() =>
  [flipped.value, !flipped.value].map((white) => {
    const side = white ? 'White' : 'Black';
    return {
      white,
      name: props.game.headers[side],
      rating: props.game.headers[side + 'Elo'],
      pieces: captures.value.captured[white ? 'w' : 'b'],
      gain: (white ? 1 : -1) * captures.value.balance,
    };
  }),
);

function go(n: number, auto = false) {
  if (!auto || n >= moves.value.length) playing.value = false;
  branch.value = [];
  preview.value = summary.value = false;
  const destination = Math.max(0, Math.min(moves.value.length, n));
  if (settings.sound && ply.value !== destination) playClick();
  ply.value = destination;
}
function jump() {
  const next = mistakes.value.find((m) => m.n > ply.value) ?? mistakes.value[0];
  if (next) go(next.n);
}
function variation(move: string) {
  playing.value = summary.value = false;
  branch.value.push(move);
  if (settings.sound) playClick();
}
function autoplay() {
  if (!playing.value) go(ply.value === moves.value.length ? 0 : ply.value);
  playing.value = !playing.value;
}
watch([playing, speed], ([enabled, rate], _, cleanup) => {
  if (!enabled) return;
  const timer = setInterval(() => go(ply.value + 1, true), 1400 / rate);
  cleanup(() => clearInterval(timer));
});
function keys(e: KeyboardEvent) {
  if (
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    (e.target as Element)?.closest('input,select,textarea,[role="slider"]')
  )
    return;
  const map: Record<string, number> = {
    ArrowLeft: ply.value - 1,
    ArrowRight: ply.value + 1,
    Home: 0,
    End: moves.value.length,
  };
  if (e.key in map) {
    e.preventDefault();
    go(map[e.key]);
  }
}
watch(
  () => [props.game.id, route.query.ply],
  () => {
    flipped.value = !props.game.white;
    const start = Number(route.query.ply);
    ply.value = Number.isInteger(start) && start >= 0 && start <= moves.value.length ? start : 1;
    go(ply.value);
  },
  { immediate: true },
);
watch(
  [ply, summary],
  async () => {
    await nextTick();
    const item = list.value?.querySelector<HTMLElement>('.active');
    if (item && list.value)
      list.value.scrollTop = item.offsetTop - list.value.clientHeight / 2 + item.offsetHeight / 2;
    else if (list.value) list.value.scrollTop = 0;
  },
  { immediate: true },
);
onMounted(() => window.addEventListener('keydown', keys));
onUnmounted(() => window.removeEventListener('keydown', keys));
</script>

<template>
  <div class="review">
    <section class="arena">
      <h1 class="sr">Partijanalyse</h1>
      <template v-for="(player, i) in players" :key="i">
        <div class="player">
          <span class="avatar" :class="{ white: player.white, turn: turn === player.white }">{{
            player.name?.charAt(0).toUpperCase()
          }}</span>
          <strong>{{ player.name }}</strong>
          <small v-if="player.rating">{{ player.rating }}</small>
          <div class="captured" title="Geslagen stukken">
            <img
              v-for="(piece, j) in player.pieces"
              :key="j"
              :src="pieceImage(piece, settings.pieces === 'modern')"
              alt=""
            />
          </div>
          <b v-if="player.gain > 0">+{{ player.gain }}</b>
        </div>
        <div v-if="i === 0" class="field">
          <div
            class="meter"
            :class="{ reverse: flipped }"
            :title="branch.length ? 'Geen evaluatie' : 'Evaluatie voor wit ' + format(score)"
          >
            <div v-if="!branch.length" :style="{ height: level(score) + '%' }"></div>
            <b
              :class="{
                top: level(score) < 50 ? !flipped : flipped,
                positive: level(score) >= 50 && !branch.length,
              }"
            >
              {{ branch.length ? '–' : format(score) }}
            </b>
          </div>
          <Board
            :fen="position.fen()"
            :flipped="flipped"
            :last="last"
            :arrow="preview && !branch.length ? current?.pv[0] : undefined"
            @move="variation"
          />
        </div>
      </template>
      <div class="controls">
        <button title="Bord draaien" aria-label="Bord draaien" @click="flipped = !flipped">
          <FlipVertical2 />
        </button>
        <div class="transport">
          <button title="Beginstelling" aria-label="Beginstelling" :disabled="!ply" @click="go(0)">
            <StepBack />
          </button>
          <button title="Vorige zet" aria-label="Vorige zet" :disabled="!ply" @click="go(ply - 1)">
            <ChevronLeft />
          </button>
          <button
            :title="playing ? 'Pauzeren' : 'Afspelen'"
            :aria-label="playing ? 'Pauzeren' : 'Afspelen'"
            @click="autoplay"
          >
            <Pause v-if="playing" /><Play v-else />
          </button>
          <button
            title="Volgende zet"
            aria-label="Volgende zet"
            :disabled="ply === moves.length"
            @click="go(ply + 1)"
          >
            <ChevronRight />
          </button>
          <button
            title="Eindstelling"
            aria-label="Eindstelling"
            :disabled="ply === moves.length"
            @click="go(moves.length)"
          >
            <StepForward />
          </button>
        </div>
        <select aria-label="Afspeelsnelheid" v-model="speed">
          <option v-for="s in [0.5, 1, 1.5, 2, 3]" :key="s" :value="s">{{ s }}×</option>
        </select>
      </div>
      <button v-if="branch.length || preview" class="return primary" @click="go(ply)">
        <Undo2 /> Terug naar de partij
      </button>
    </section>
    <aside class="analysis">
      <header>
        <div role="group" aria-label="Weergave">
          <button :class="{ chosen: !summary }" @click="summary = false">Analyse</button>
          <button
            :class="{ chosen: summary }"
            @click="
              playing = false;
              summary = true;
            "
          >
            Overzicht
          </button>
        </div>
        <small v-if="route.query.cached">Opgeslagen analyse</small
        ><strong>{{ game.headers.Result }}</strong>
      </header>
      <section v-if="summary" class="summary">
        <small>{{ game.headers.Date }} · {{ game.headers.TimeControl || '–' }}</small>
        <h2>{{ game.headers.White }} – {{ game.headers.Black }}</h2>
        <p>{{ game.headers.Termination }}</p>
        <div class="row">
          <strong>Nauwkeurigheid als {{ game.white ? 'wit' : 'zwart' }}</strong
          ><b>{{ accuracy }}</b>
        </div>
        <div v-for="g in groups" :key="g.label" class="group">
          <strong
            ><i :style="{ background: tint(g.label) }"></i>{{ g.label }} ({{
              g.entries.length
            }})</strong
          >
          <button v-for="m in g.entries" :key="m.n" @click="go(m.n)">
            {{ number(m.n) }}{{ m.san }}
          </button>
        </div>
        <template v-if="worst">
          <h3>Oefenmoment · {{ number(worst.n) }} {{ worst.san }}</h3>
          <p>{{ worst.coach }}</p>
          <button
            @click="
              go(worst.n);
              preview = true;
            "
          >
            Bekijk {{ worst.best }} op het bord
          </button>
        </template>
      </section>
      <template v-else>
        <section class="insight" aria-live="polite">
          <template v-if="branch.length">
            <div class="row">
              <strong>Eigen variant</strong
              ><button @click="branch.pop()"><Undo2 /> Zet terug</button>
            </div>
            <p>{{ notation(base, branch).join(' ') }}</p>
            <small>{{
              position.isCheckmate()
                ? 'Schaakmat'
                : position.isStalemate()
                  ? 'Pat'
                  : 'Vrij spelen · zonder engine-evaluatie'
            }}</small>
          </template>
          <template v-else-if="current">
            <div class="row">
              <strong class="played"
                ><small>{{ number(ply) }}</small> {{ current.san }}</strong
              >
              <b class="classification" :style="{ color: tint(current.label) }">{{
                current.label
              }}</b>
              <small class="values" title="Evaluatie voor wit, vóór en na de zet"
                >{{ format(current.before) }} <ArrowRight /> {{ format(current.after) }}</small
              >
            </div>
            <p>{{ current.coach }}</p>
            <div class="engine">
              <button
                :aria-pressed="preview"
                title="Toon beste zet vanuit de vorige stelling"
                @click="
                  playing = false;
                  preview = !preview;
                "
              >
                <Star /> {{ preview ? 'Gespeelde zet' : 'Beste zet' }}
                {{ preview ? current.san : current.best }}
              </button>
              <span :title="line.join(' ')">{{ line.join(' ') }}</span>
            </div>
          </template>
          <template v-else
            ><strong>Beginstelling</strong>
            <p>
              Speel een zet op het bord om een eigen variant te verkennen. Met de pijltjestoetsen
              volg je de partij.
            </p></template
          >
        </section>
        <section class="evaluation">
          <div class="row">
            <strong>Evaluatie</strong>
            <small v-if="hovered != null"
              >{{ hovered ? number(hovered) + moves[hovered - 1].san : 'Start' }} ·
              {{ format(scores[hovered]) }}</small
            >
            <small v-else
              >Stockfish · {{ game.ms }} ms
              <template v-if="current">· diepte {{ current.depth }}</template></small
            >
          </div>
          <div
            class="graph"
            role="slider"
            aria-label="Evaluatie vanuit wit"
            :aria-valuenow="ply"
            aria-valuemin="0"
            :aria-valuemax="moves.length"
            tabindex="0"
            @mousemove="inspect"
            @mouseleave="hovered = undefined"
            @click="
              inspect($event);
              go(hovered ?? 0);
            "
            @keydown.left.prevent="go(ply - 1)"
            @keydown.right.prevent="go(ply + 1)"
          >
            <svg viewBox="0 0 600 100" preserveAspectRatio="none" aria-hidden="true">
              <polygon :points="'0,100 ' + plot + ' 600,100'" fill="#e1e6e2" />
              <path d="M0 50H600" stroke="#848d8b" stroke-dasharray="4 4" />
              <polyline :points="plot" stroke="#76c7a6" stroke-width="2" fill="none" />
            </svg>
            <i
              v-for="m in mistakes"
              :key="m.n"
              :style="{ left: (100 * m.n) / moves.length + '%', background: tint(m.label) }"
            ></i>
            <span
              v-if="hovered != null"
              :style="{ left: (100 * hovered) / moves.length + '%' }"
            ></span>
            <span class="cursor" :style="{ left: (100 * ply) / moves.length + '%' }"></span>
          </div>
        </section>
        <div class="row caption">
          <strong>Zetten</strong
          ><button v-if="mistakes.length" @click="jump">
            <Sparkles /> Volgend leerpunt <ChevronRight /></button
          ><small v-else>{{ moves.length }} halfzetten</small>
        </div>
        <div class="moves" ref="list">
          <template v-for="(m, i) in moves" :key="i">
            <small v-if="m.white || !i">{{ Math.floor((first + i) / 2) + 1 }}.</small>
            <span v-if="!i && !m.white">…</span>
            <button
              :class="{ active: ply === i + 1 }"
              @click="go(i + 1)"
              :title="m.label + ' · ' + format(m.after)"
              :aria-current="ply === i + 1 ? 'step' : undefined"
            >
              {{ m.san }} <i v-if="colors[m.label]" :style="{ background: tint(m.label) }"></i>
            </button>
          </template>
        </div>
      </template>
    </aside>
  </div>
</template>

<style scoped>
.review {
  --size: clamp(470px, calc(100dvh - 260px), 750px);
  display: grid;
  grid-template-columns: minmax(0, calc(var(--size) + 35px)) minmax(390px, 490px);
  justify-content: center;
  gap: 30px;
}
.sr {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip-path: inset(50%);
}
.arena {
  position: relative;
  min-width: 0;
}
.player,
.controls,
.transport,
.row,
.analysis header,
.engine,
.values,
.captured,
.group,
.group strong {
  display: flex;
  align-items: center;
  gap: 9px;
}
.player {
  height: 47px;
  font-size: 14px;
  padding-left: 35px;
}
.player strong {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  min-width: 72px;
}
.avatar {
  display: grid;
  place-items: center;
  background: #282f34;
  color: #f1f3eb;
  border-radius: 6px;
  width: 29px;
  height: 29px;
  font-weight: 700;
  flex: none;
  border: 1px solid #838c933f;
}
.avatar.white {
  background: #ebece6;
  color: #24292c;
}
.avatar.turn {
  box-shadow:
    0 0 0 2px var(--bg),
    0 0 0 4px var(--accent);
}
.captured {
  margin-left: auto;
  gap: 0;
  justify-content: flex-end;
  padding-left: 9px;
}
.captured:not(:empty) { background: #85928d; border-radius: 4px; padding-right: 2px; }
.captured img {
  width: 20px;

  margin-left: -9px;
  filter: drop-shadow(0 0 1px #fff8);
}
.field {
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr);
  gap: 11px;
}
.meter {
  display: flex;
  position: relative;
  flex-direction: column-reverse;
  border-radius: 5px;
  background: #313839;
  overflow: hidden;
  box-shadow: 0 0 0 1px var(--line);
}
.meter.reverse {
  flex-direction: column;
}
.meter div {
  background: #edeee5;
  transition: height 0.25s;
}
.meter b {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  bottom: 8px;
  color: white;
  writing-mode: vertical-rl;
  font-size: 12px;
}
.meter .positive {
  color: #1e2426;
}
.meter .top {
  top: 8px;
  bottom: auto;
}
.controls {
  justify-content: space-between;
  padding-left: 35px;
  margin-top: 5px;
}
.controls button,
.controls select {
  min-width: 42px;
  height: 39px;
  padding: 0 8px;
  justify-content: center;
}
.controls select {
  width: auto;
  font-size: 13px;
}
.transport {
  gap: 3px;
}
.transport button {
  width: clamp(45px, 5vw, 69px);
}
.return {
  display: flex;
  margin: 9px auto 0;
}
.analysis {
  display: flex;
  flex-direction: column;
  min-height: 0;
  min-width: 0;
  position: relative;
  margin: 5px 0 0;
  border: 1px solid var(--line);
  background: var(--panel);
  border-radius: 13px;
  overflow: hidden;
}
.analysis header [role='group'] {
  display: flex;
}
.analysis header {
  justify-content: space-between;
  padding: 0 20px;
  border-bottom: 1px solid var(--line);
  min-height: 53px;
  font-size: 14px;
}
.analysis header button {
  background: none;
  border: none;
  padding: 0 5px;
  height: 52px;
  border-radius: 0;
  color: var(--muted);
  margin-right: 12px;
  font-weight: 650;
}
.analysis header .chosen {
  color: var(--accent);
  box-shadow: inset 0 -2px var(--accent);
}
.insight,
.evaluation,
.summary {
  padding: 18px 21px;
  border-bottom: 1px solid var(--line);
}
.insight {
  min-height: 165px;
  max-height: 265px;
  overflow: auto;
}
.row {
  justify-content: space-between;
  font-size: 14px;
  flex-wrap: wrap;
}
.played {
  font-size: 21px;
}
.played small {
  font-size: 16px;
}
.classification {
  margin-right: auto;
  font-size: 14px;
}
.review small {
  color: var(--muted);
  font-size: 12px;
  font-variant-numeric: tabular-nums;
}
.values {
  gap: 4px;
  white-space: nowrap;
}
.values svg {
  width: 13px;
}
.review p {
  font-size: 14px;
  line-height: 1.55;
  margin: 12px 0 16px;
  overflow-wrap: anywhere;
}
.engine button,
.caption button {
  color: var(--accent);
  background: color-mix(in srgb, var(--accent) 10%, transparent);
  border: 0;
  min-height: 32px;
  font-size: 13px;
  white-space: nowrap;
  padding: 6px 9px;
}
.engine span {
  font-size: 13px;
  white-space: nowrap;
  overflow: auto;
  scrollbar-width: thin;
  color: var(--muted);
}
.engine button svg,
.caption button svg {
  width: 15px;
  height: 15px;
}
.engine button:hover,
.caption button:hover {
  background: color-mix(in srgb, var(--accent) 20%, transparent);
}
.graph {
  background: #384345;
  margin-top: 11px;
  height: clamp(64px, 9vh, 104px);
  position: relative;
  border-radius: 5px;
  cursor: crosshair;
  overflow: hidden;
}
.graph svg {
  width: 100%;
  height: 100%;
}
.graph span,
.graph i {
  position: absolute;
  transform: translateX(-50%);
}
.graph span {
  top: 0;
  height: 100%;
  border-left: 1px solid #82908d;
}
.graph .cursor {
  border-left: 3px solid #05bb82;
}
.review i {
  border-radius: 50%;
  width: 8px;
  height: 8px;
  display: inline-block;
  flex: none;
}
.graph i {
  bottom: 4px;
  box-shadow: 0 0 0 1px #2934326e;
}
.caption {
  padding: 11px 21px 8px;
}
.caption button {
  background: none;
  padding: 4px;
}
.moves {
  display: grid;
  position: relative;
  grid-template-columns: 44px 1fr 1fr;
  padding: 0 16px 14px;
  gap: 2px;
  overflow: auto;
  align-content: start;
  height: 0;
  flex: 1 1 0;
  min-height: 150px;
  scrollbar-width: thin;
}
.moves button {
  justify-content: space-between;
  font-size: 14px;
  padding: 7px 12px;
  min-height: 33px;
  border-radius: 5px;
  border: none;
  background: none;
}
.moves button:hover,
.group button:hover {
  background: var(--line);
}
.moves .active,
.moves .active:hover {
  background: color-mix(in srgb, var(--accent) 16%, transparent);
  color: var(--accent);
}
.moves small {
  align-self: center;
  padding-left: 7px;
}
.summary {
  height: 0;
  flex: 1;
  min-height: 410px;
  overflow: auto;
  overflow-wrap: anywhere;
}
.summary h2 {
  margin: 7px 0;
}
.summary .row {
  padding: 14px 0;
  border-block: 1px solid var(--line);
  margin-bottom: 15px;
}
.summary .row b {
  color: var(--accent);
  font-size: 22px;
}
.group {
  flex-wrap: wrap;
  gap: 5px;
  margin-bottom: 14px;
}
.group strong {
  width: 100%;
  font-size: 14px;
  margin-bottom: 3px;
}
.group button {
  padding: 4px 7px;
  font-size: 12px;
  min-height: 28px;
}
@media (max-width: 1000px) {
  .review {
    gap: 15px;
    grid-template-columns: minmax(0, 1fr) 370px;
  }
  .insight,
  .evaluation {
    padding: 13px 15px;
  }
  .caption {
    padding: 8px 15px;
  }
  .transport button {
    width: 38px;
    min-width: 34px;
  }
}
@media (max-width: 870px) {
  .review {
    display: block;
    max-width: 620px;
    margin: auto;
  }
  .analysis {
    margin-top: 15px;
  }
  .summary {
    flex: auto;
    height: auto;
  }
  .moves {
    flex: auto;
    height: 250px;
  }
  .player {
    padding-left: 25px;
    height: 40px;
    font-size: 13px;
  }
  .captured img {
    width: 17px;
  }
  .field {
    grid-template-columns: 19px minmax(0, 1fr);
    gap: 6px;
  }
  .controls {
    padding-left: 0;
    gap: 2px;
  }
  .controls button,
  .controls select {
    min-width: 29px;
    padding: 0 5px;
  }
  .transport button {
    width: clamp(32px, 10vw, 50px);
  }
  .avatar {
    width: 23px;
    height: 23px;
    border-radius: 4px;
  }
  .analysis header {
    min-height: 43px;
    padding: 0 10px;
    flex-wrap: wrap;
  }
  .insight {
    padding: 10px 12px;
  }
  .review p {
    margin: 8px 0 10px;
  }
  .analysis header button {
    height: 42px;
  }
  .insight {
    min-height: 0;
    max-height: none;
  }
  .meter b {
    font-size: 11px;
  }
}
</style>
