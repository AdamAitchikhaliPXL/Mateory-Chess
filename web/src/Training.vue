<script setup lang="ts">
import { tr } from './i18n';
import { ref, computed, watch } from 'vue';
import { Chess } from 'chess.js';
import { Lightbulb, RotateCcw, ArrowRight } from '@lucide/vue';
import { api, games, opponent } from './library';
import { notation, playClick } from './boardUtils';
import { settings } from './types';
import Board from './Board.vue';
import { useRoute } from 'vue-router';
type Attempt = { game: number; ply: number; correct: boolean };
const history = ref<Attempt[]>([]);
const error = ref('');
const category = ref(String(useRoute().query.category || 'Alle'));
const index = ref(0);
const all = computed(() => {
  const tasks = [];
  for (const g of games.value) {
    for (const [i, m] of g.moves.entries()) {
      if (m.white !== g.white || !m.puzzle || !m.puzzlePv?.length) continue;
      const fen = g.moves[i - 1]?.fen || g.initial;
      tasks.push({ g, ply: i + 1, fen, cat: m.puzzle, pv: m.puzzlePv, lines: m.lines });
    }
  }
  return tasks;
});
const categories = computed(() => ['Alle', ...new Set(all.value.map((p) => p.cat))]);
const puzzles = computed(() =>
  all.value.filter((p) => category.value === 'Alle' || p.cat === category.value),
);
const task = computed(() => puzzles.value[index.value]);
const solved = (p: typeof task.value) =>
  history.value.some((a) => a.game === p.g.id && a.ply === p.ply && a.correct);
const fen = ref(''),
  step = ref(0),
  hint = ref(false),
  shown = ref(false),
  feedback = ref('');
const finished = ref(false);
const alternative = ref<string[]>([]);
const solution = computed(() => (alternative.value.length ? alternative.value : task.value.pv));

// A different penultimate move is equivalent only if every reply allows mate.
function mateInTwo(b: Chess) {
  const replies = b.moves({ verbose: true });
  if (!replies.length || b.isDraw()) return;
  let sample: string[] = [];
  for (const reply of replies) {
    b.move(reply);
    const mate = b.moves({ verbose: true }).find((m) => m.san.endsWith('#'));
    b.undo();
    if (!mate) return;
    sample = [reply.lan, mate.lan];
  }
  return sample;
}
function reset() {
  alternative.value = [];
  fen.value = task.value?.fen || '';
  step.value = 0;
  feedback.value = '';
  hint.value = shown.value = finished.value = false;
}
function resume() {
  index.value = Math.max(
    0,
    puzzles.value.findIndex((p) => !solved(p)),
  );
  reset();
}
watch(category, resume);
watch(task, reset, { immediate: true });
api('attempts')
  .then((a) => {
    history.value = a;
    resume();
  })
  .catch(() => (error.value = 'Trainingshistoriek niet beschikbaar.'));
async function record(correct: boolean) {
  const a = { game: task.value.g.id, ply: task.value.ply, correct };
  try {
    await api('attempts', a);
    history.value.push(a);
  } catch {
    error.value = 'Poging niet opgeslagen.';
  }
}
function move(uci: string) {
  const b = new Chess(fen.value);
  let pv = solution.value;
  b.move(uci);
  if (step.value === 0 && uci !== pv[0]) {
    const match = task.value.lines?.find((c) => c.equal && c.pv[0] === uci);
    if (match) {
      const candidate = match.pv.slice(0, pv.length);
      const test = new Chess(task.value.fen);
      for (const m of candidate) test.move(m);
      if (!task.value.cat.startsWith('Mat in') || test.isCheckmate()) {
        pv = alternative.value = candidate;
      }
    }
  }
  if (
    uci !== pv[step.value] &&
    task.value.cat.startsWith('Mat in') &&
    pv.length - step.value === 3
  ) {
    const suffix = mateInTwo(b);
    if (suffix) pv = alternative.value = [...pv.slice(0, step.value), uci, ...suffix];
  }
  if (uci !== pv[step.value] && !b.isCheckmate()) {
    feedback.value = 'Deze zet wijkt af van de enginevariant. Zoek verder.';
    void record(false);
    return;
  }
  step.value++;
  hint.value = false;
  if (settings.sound) playClick();
  if (!b.isCheckmate() && pv[step.value]) b.move(pv[step.value++]);
  fen.value = b.fen();
  finished.value = b.isCheckmate() || step.value >= pv.length;
  feedback.value = finished.value
    ? 'Goed gevonden!'
    : 'De tegenstander heeft geantwoord. Jij bent aan zet.';
  if (finished.value) void record(true);
}
</script>
<template>
  <h1>{{ tr('Training') }}</h1>
  <p v-if="settings.language === 'en'">
    {{ all.filter(solved).length }} of {{ all.length }} solved · {{ history.length }} attempts
  </p>
  <p v-else>
    {{ all.filter(solved).length }} van {{ all.length }} opgelost ·
    {{ history.filter((a) => a.correct).length }} geslaagd in {{ history.length }}
    {{ history.length === 1 ? 'poging' : 'pogingen' }}
  </p>
  <p role="alert" v-if="error">{{ tr(error) }}</p>
  <div v-if="all.length" class="columns">
    <Board
      v-if="task"
      :fen="fen"
      :flipped="!task.g.white"
      :locked="finished || shown"
      :hint="hint ? solution[step]?.slice(0, 2) : undefined"
      :arrow="shown ? solution[step] : undefined"
      @move="move"
    />
    <section class="panel stack">
      <label>
        {{ tr('Categorie') }}
        <select v-model="category">
          <option v-for="c in categories" :value="c">{{ tr(c) }}</option>
        </select></label
      >
      <template v-if="task">
        <small
          >{{ tr('Puzzel') }} {{ index + 1 }} / {{ puzzles.length }} ·
          {{ tr(solved(task) ? 'Opgelost' : 'Te oefenen') }}</small
        >
        <h2>{{ tr(task.cat) }}</h2>
        <p>
          <template v-if="finished"> {{ tr('Oefening afgerond.') }} </template><template
            v-else-if="settings.language === 'en'"
            >{{ task.g.white ? 'White' : 'Black' }} to move against {{ opponent(task.g) }}. Find the
            best continuation.</template
          ><template v-else
            >{{ task.g.white ? 'Wit' : 'Zwart' }} aan zet tegen {{ opponent(task.g) }}. Vind
            {{ task.cat.startsWith('Mat in') ? 'de matroute' : 'de beste zet' }}.</template
          >
        </p>
        <strong aria-live="polite">{{ tr(feedback) }}</strong>
        <p v-if="shown || finished">
          {{ alternative.length ? 'Alternatief' : 'Stockfish' }} ·
          {{ notation(task.fen, solution).join(' ') }}
        </p>
        <div v-else class="row">
          <button @click="hint = true"><Lightbulb />Hint</button
          ><button @click="shown = true">{{ tr('Oplossing') }}</button>
        </div>
        <button @click="reset"><RotateCcw /> {{ tr('Opnieuw') }}</button>
        <button
          class="primary"
          @click="
            index = (index + 1) % puzzles.length;
            reset();
          "
        >
          {{ tr('Volgende puzzel') }} <ArrowRight />
        </button>
        <RouterLink :to="'/review/' + task.g.id + '?ply=' + task.ply">
          {{ tr('Bekijk de gespeelde zet') }}
        </RouterLink>
      </template>
    </section>
  </div>
  <div class="panel" v-else>
    Je krijgt oefeningen zodra Stockfish een leerpunt vindt in jouw zetten.
    <RouterLink to="/import"> {{ tr('Partij importeren') }} </RouterLink>
  </div>
</template>
