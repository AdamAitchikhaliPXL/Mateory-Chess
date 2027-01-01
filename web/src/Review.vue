<script setup lang="ts">
import { tr, advice } from './i18n';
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
import { materialAfter, pieceImage, notation, playClick } from './boardUtils';
import { format, level, colors, tint, badges } from './evaluation';
import { startEngine } from './stockfish';
import { api, mean, pct } from './library';
import type { Candidate } from './types';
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
const basePly = computed(() => (preview.value ? ply.value - 1 : ply.value));
const base = computed(() => at(basePly.value));
const position = computed(() => {
  const board = new Chess(base.value);
  branch.value.forEach((move) => board.move(move));
  return board;
});
const turn = computed(() => position.value.turn() === 'w');
const choice = ref(0);
const selectedLine = computed(() => current.value?.lines?.[choice.value]);
const line = computed(() =>
  notation(at(ply.value - 1), selectedLine.value?.pv ?? current.value?.pv ?? []),
);
const analysis = ref<{ score: Score; lines: Candidate[] }>();
const status = ref('');
watch(
  [branch, preview, ply],
  (_, previous, cleanup) => {
    analysis.value = undefined;
    if (!branch.value.length) return;
    status.value = 'Stockfish rekent…';
    let active = true;
    let engine: ReturnType<typeof startEngine> | undefined;
    const timer = setTimeout(async () => {
      try {
        if (import.meta.env.MODE === 'browser') {
          engine = startEngine();
          const result = await engine.evaluate(position.value, props.game.ms);
          if (active) {
            analysis.value = result;
            status.value = '';
          }
          return;
        }
        const result = await api('variation', {
          game: props.game.id,
          ply: basePly.value,
          moves: branch.value,
        });
        if (active) {
          analysis.value = result;
          status.value = '';
        }
      } catch (error) {
        if (active) status.value = (error as Error).message;
      } finally {
        engine?.stop();
      }
    }, 350);
    cleanup(() => {
      active = false;
      engine?.stop();
      clearTimeout(timer);
    });
  },
  { deep: true },
);
function showLine(index: number) {
  choice.value = index;
  playing.value = false;
  preview.value = true;
}

const suggestedMove = computed(() => {
  if (branch.value.length) return analysis.value?.lines[0]?.pv[0];
  if (preview.value) return selectedLine.value?.pv[0] ?? current.value?.pv[0];
});
const last = computed(
  () => branch.value.at(-1) ?? (preview.value ? undefined : current.value?.uci),
);
const scores = computed(() => [moves.value[0].before, ...moves.value.map((m) => m.after)]);
const score = computed(() => analysis.value?.score ?? scores.value[basePly.value]);
const first = computed(() => {
  const fields = props.game.initial.split(' ');
  return (Number(fields[5]) - 1) * 2 + Number(fields[1] === 'b');
});
function number(n: number) {
  const index = first.value + n - 1;
  return Math.floor(index / 2) + 1 + (index % 2 ? '…' : '.');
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
const mine = computed(() =>
  moves.value.map((m, i) => ({ ...m, n: i + 1 })).filter((m) => m.white === props.game.white),
);
const mistakes = computed(() => mine.value.filter((m) => colors[m.label]));
const worst = computed(() => [...mistakes.value].sort((a, b) => a.accuracy - b.accuracy)[0]);
const groups = computed(() => {
  const groups = new Map<string, typeof mine.value>();
  for (const move of mine.value) {
    const entries = groups.get(move.label) ?? [];
    entries.push(move);
    groups.set(move.label, entries);
  }
  return Array.from(groups, ([label, entries]) => ({ label, entries }));
});
const accuracy = computed(() => pct(mean(mine.value.map((move) => move.accuracy))));
const captures = computed(() => {
  const played = moves.value.slice(0, basePly.value).map((move) => move.uci);
  return materialAfter(props.game.initial, [...played, ...branch.value]);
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
  choice.value = 0;
  preview.value = false;
  summary.value = false;
  const destination = Math.max(0, Math.min(moves.value.length, n));
  if (settings.sound && ply.value !== destination) playClick();
  ply.value = destination;
}
function previousMistake() {
  const earlier = mistakes.value.filter((m) => m.n < ply.value);
  const target = earlier.at(-1) ?? mistakes.value.at(-1);
  if (target) go(target.n);
}
function jump() {
  const next = mistakes.value.find((m) => m.n > ply.value) ?? mistakes.value[0];
  if (next) go(next.n);
}
function variation(move: string) {
  playing.value = false;
  summary.value = false;
  if (branch.value.length >= 40) {
    status.value = 'Maximaal 40 halfzetten.';
    return;
  }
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
      <h1 class="sr">{{ tr('Partijanalyse') }}</h1>
      <template v-for="(player, i) in players" :key="i">
        <div class="player">
          <span class="avatar" :class="{ white: player.white, turn: turn === player.white }">{{
            player.name?.charAt(0).toUpperCase()
          }}</span>
          <strong>{{ player.name }}</strong>
          <small v-if="player.rating">{{ player.rating }}</small>
          <div class="captured" :title="tr('Geslagen stukken')">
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
            :title="
              branch.length && !analysis
                ? tr('Geen evaluatie')
                : tr('Evaluatie voor wit') + ' ' + format(score)
            "
          >
            <div v-if="!branch.length || analysis" :style="{ height: level(score) + '%' }"></div>
            <b
              :class="{
                top: level(score) < 50 ? !flipped : flipped,
                positive: level(score) >= 50 && (!branch.length || !!analysis),
              }"
            >
              {{ branch.length && !analysis ? '–' : format(score) }}
            </b>
          </div>
          <Board
            :fen="position.fen()"
            :flipped="flipped"
            :last="last"
            :arrow="suggestedMove"
            :marks="!preview && !branch.length ? current?.marks : []"
            :badge="current && !preview && !branch.length ? badges[current.label] : ''"
            :tone="current ? tint(current.label) : ''"
            @move="variation"
          />
        </div>
      </template>
      <div class="controls">
        <button
          :title="tr('Bord draaien')"
          :aria-label="tr('Bord draaien')"
          @click="flipped = !flipped"
        >
          <FlipVertical2 />
        </button>
        <div class="transport">
          <button
            :title="tr('Beginstelling')"
            :aria-label="tr('Beginstelling')"
            :disabled="!ply"
            @click="go(0)"
          >
            <StepBack />
          </button>
          <button
            :title="tr('Vorige zet')"
            :aria-label="tr('Vorige zet')"
            :disabled="!ply"
            @click="go(ply - 1)"
          >
            <ChevronLeft />
          </button>
          <button
            :title="tr(playing ? 'Pauzeren' : 'Afspelen')"
            :aria-label="tr(playing ? 'Pauzeren' : 'Afspelen')"
            @click="autoplay"
          >
            <Pause v-if="playing" /><Play v-else />
          </button>
          <button
            :title="tr('Volgende zet')"
            :aria-label="tr('Volgende zet')"
            :disabled="ply === moves.length"
            @click="go(ply + 1)"
          >
            <ChevronRight />
          </button>
          <button
            :title="tr('Eindstelling')"
            :aria-label="tr('Eindstelling')"
            :disabled="ply === moves.length"
            @click="go(moves.length)"
          >
            <StepForward />
          </button>
        </div>
        <select :aria-label="tr('Afspeelsnelheid')" v-model="speed">
          <option v-for="s in [0.5, 1, 1.5, 2, 3]" :key="s" :value="s">{{ s }}×</option>
        </select>
      </div>
      <button v-if="branch.length || preview" class="return primary" @click="go(ply)">
        <Undo2 /> {{ tr('Terug naar de partij') }}
      </button>
    </section>
    <aside class="analysis">
      <header>
        <div role="group" :aria-label="tr('Weergave')">
          <button :class="{ chosen: !summary }" @click="summary = false">
            {{ tr('Analyse') }}
          </button>
          <button
            :class="{ chosen: summary }"
            @click="
              playing = false;
              summary = true;
            "
          >
            {{ tr('Overzicht') }}
          </button>
        </div>
        <small v-if="route.query.cached"> {{ tr('Opgeslagen analyse') }} </small><strong>{{
          game.headers.Result
        }}</strong>
      </header>
      <section v-if="summary" class="summary">
        <small>{{ game.headers.Date }} · {{ game.headers.TimeControl || '–' }}</small>
        <h2>{{ game.headers.White }} – {{ game.headers.Black }}</h2>
        <p>{{ game.headers.Termination }}</p>
        <p>
          {{ tr(game.headers.Opening || 'Onbekend') }} · {{ mistakes.length }}
          {{ tr('leerpunten') }} · {{ mine.filter((m) => m.missedMate).length }}
          {{ tr('gemiste matroutes') }}
        </p>
        <div class="row">
          <strong>{{ tr('Nauwkeurigheid als') }} {{ tr(game.white ? 'Wit' : 'Zwart') }}</strong
          ><b>{{ accuracy }}</b>
        </div>
        <div v-for="g in groups" :key="g.label" class="group">
          <strong
            ><i :style="{ background: tint(g.label) }"></i>{{ tr(g.label) }} ({{
              g.entries.length
            }})</strong
          >
          <button v-for="m in g.entries" :key="m.n" @click="go(m.n)">
            {{ number(m.n) }}{{ m.san }}
          </button>
        </div>
        <template v-if="worst">
          <h3>{{ tr('Oefenmoment') }} · {{ number(worst.n) }} {{ worst.san }}</h3>
          <p>{{ advice(worst) }}</p>
          <button
            @click="
              go(worst.n);
              preview = true;
            "
          >
            {{ tr('Bekijk') }} {{ worst.best }} {{ tr('op het bord') }}
          </button>
        </template>
      </section>
      <template v-else>
        <section class="insight" aria-live="polite">
          <template v-if="branch.length">
            <div class="row">
              <strong> {{ tr('Eigen variant') }} </strong><button @click="branch.pop()">
                <Undo2 /> {{ tr('Zet terug') }}
              </button>
            </div>
            <p>{{ notation(base, branch).join(' ') }}</p>
            <strong v-if="analysis"
              >Stockfish · {{ format(analysis.score) }} ·
              {{ analysis.lines.map((c) => c.san).join(' / ') }}</strong
            >
            <small>{{
              tr(position.isCheckmate() ? 'Schaakmat' : position.isStalemate() ? 'Pat' : status)
            }}</small>
          </template>
          <template v-else-if="current">
            <div class="row">
              <strong class="played"
                ><small>{{ number(ply) }}</small> {{ current.san }}</strong
              >
              <b class="classification" :style="{ color: tint(current.label) }">{{
                tr(current.label)
              }}</b>
              <small class="values" :title="tr('Evaluatie voor wit, vóór en na de zet')"
                >{{ format(current.before) }} <ArrowRight /> {{ format(current.after) }}</small
              >
            </div>
            <p>{{ advice(current) }}</p>
            <small v-if="current.clock != null">{{ tr('Klok') }} · {{ current.clock }} s</small>
            <div v-if="current.lines?.length" class="choices">
              <button
                v-for="(candidate, i) in current.lines"
                :key="candidate.san"
                :class="{ chosen: preview && i === choice }"
                @click="showLine(i)"
              >
                {{ i + 1 }}. {{ candidate.san }}
                <small>{{ format(candidate.score) }}{{ i && candidate.equal ? ' ≈' : '' }}</small>
              </button>
            </div>
            <div class="engine">
              <button
                :aria-pressed="preview"
                :title="tr('Toon beste zet vanuit de vorige stelling')"
                @click="
                  playing = false;
                  choice = 0;
                  preview = !preview;
                "
              >
                <Star /> {{ tr(preview ? 'Gespeelde zet' : 'Beste zet') }}
                {{ preview ? current.san : current.best }}
              </button>
              <span :title="line.join(' ')">{{ line.join(' ') }}</span>
            </div>
          </template>
          <template v-else
            ><strong> {{ tr('Beginstelling') }} </strong>
            <p>
              {{
                settings.language === 'en'
                  ? 'Play a move to explore a variation. Use the arrow keys to navigate.'
                  : 'Speel een zet op het bord om een eigen variant te verkennen. Met de pijltjestoetsen volg je de partij.'
              }}
            </p></template
          >
        </section>
        <section class="evaluation">
          <div class="row">
            <strong> {{ tr('Evaluatie') }} </strong>
            <small v-if="hovered != null"
              >{{ hovered ? number(hovered) + moves[hovered - 1].san : 'Start' }} ·
              {{ format(scores[hovered]) }}</small
            >
            <small v-else
              >Stockfish · {{ game.ms }} ms
              <template v-if="current">· {{ tr('diepte') }} {{ current.depth }}</template></small
            >
          </div>
          <div
            class="graph"
            role="slider"
            :aria-label="tr('Evaluatie vanuit wit')"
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
          <strong> {{ tr('Zetten') }} </strong><button
            v-if="mistakes.length"
            :aria-label="tr('Vorig leerpunt')"
            @click="previousMistake"
          >
            <ChevronLeft /></button
          ><button v-if="mistakes.length" @click="jump">
            <Sparkles /> {{ tr('Volgend leerpunt') }} <ChevronRight /></button
          ><small v-else>{{ moves.length }} {{ tr('halfzetten') }}</small>
        </div>
        <div class="moves" ref="list">
          <template v-for="(m, i) in moves" :key="i">
            <small v-if="m.white || !i">{{ Math.floor((first + i) / 2) + 1 }}.</small>
            <span v-if="!i && !m.white">…</span>
            <button
              :class="{ active: ply === i + 1 }"
              @click="go(i + 1)"
              :title="tr(m.label) + ' · ' + format(m.after)"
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

<style scoped src="./review.css"></style>
