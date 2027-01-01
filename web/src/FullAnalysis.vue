<script setup lang="ts">
import { ref } from 'vue';
import { useRouter, onBeforeRouteLeave } from 'vue-router';
import { tr } from './i18n';
import { settings, type Game } from './types';
import { games, accuracy, pct } from './library';
import { storage } from './storage';
import { startEngine } from './stockfish';
import { parseGame, analyseGame } from './gameAnalysis';
import Profile from './Profile.vue';

const props = defineProps<{ pgn: string }>();
const busy = defineModel<boolean>('busy', { required: true });
const emit = defineEmits<{ load: [pgn: string] }>();
const router = useRouter();
const done = ref(0);
const total = ref(1);
const message = ref('');
const saving = ref(false);
let engine: ReturnType<typeof startEngine> | undefined;
let cancelled = false;
onBeforeRouteLeave(() => !busy.value);

function cancel() {
  cancelled = true;
  engine?.stop();
}
async function run() {
  message.value = '';
  done.value = 0;
  cancelled = false;
  try {
    const game = parseGame(props.pgn, settings.color, settings.username, settings.ms);
    busy.value = true;
    engine = startEngine();
    await analyseGame(game, engine, (count, length) => {
      done.value = count;
      total.value = length;
    });
    saving.value = true;
    const db = await storage();
    const id = await db.saveGame(game);
    games.value = await db.games();
    busy.value = false;
    await router.push('/review/' + id);
  } catch (e) {
    if (cancelled) message.value = 'Analyse geannuleerd.';
    else if (saving.value) message.value = 'Opslag niet beschikbaar.';
    else if (engine)
      message.value = tr((e as Error).message) + ' · ' + tr('halfzetten') + ' ' + done.value;
    else message.value = (e as Error).message;
  } finally {
    engine?.stop();
    engine = undefined;
    busy.value = false;
    saving.value = false;
  }
}
async function remove(game: Game) {
  if (!confirm(tr('Partij verwijderen?'))) return;
  try {
    const db = await storage();
    await db.remove(game.id);
    games.value = await db.games();
  } catch {
    message.value = 'Opslag niet beschikbaar.';
  }
}
async function file(event: Event) {
  const input = event.target as HTMLInputElement;
  const file = input.files?.[0];
  input.value = '';
  if (!file) return;
  if (file.size > 262144) {
    message.value = 'Kies een .pgn-bestand tot 256 KiB.';
    return;
  }
  try {
    emit('load', await file.text());
    message.value = '';
  } catch {
    message.value = 'Kan dit bestand niet lezen.';
  }
}
</script>
<template>
  <fieldset class="stack" :disabled="busy">
    <label>{{ tr('PGN-bestand kiezen') }}<input type="file" accept=".pgn" @change="file" /></label>
    <h2>{{ tr('Partijanalyse') }}</h2>
    <Profile v-model:ms="settings.ms" v-model:color="settings.color" />
    <small v-if="settings.color === 'auto'"
      >{{ tr('We zoeken') }} {{ settings.username || '…' }} {{ tr('in de PGN-kopregels.') }}</small
    >
    <small>{{
      tr(
        'De analyse wordt in deze browser opgeslagen. Een nieuwe analyse van dezelfde partij vervangt de vorige.',
      )
    }}</small>
    <button v-if="!busy" class="primary" :disabled="!pgn.trim()" @click="run">
      {{ tr('Analyse starten') }}
    </button>
  </fieldset>
  <template v-if="busy">
    <progress :value="done" :max="total" />
    <strong role="status">{{ tr('Stockfish analyseert') }} · {{ done }} / {{ total }}</strong>
    <button :disabled="saving" @click="cancel">{{ tr('Annuleren') }}</button>
  </template>
  <p v-if="message" role="alert">{{ tr(message) }}</p>
  <h2 v-if="games.length">{{ tr('Partijen') }}</h2>
  <div class="saved" v-for="game in [...games].reverse()" :key="game.id">
    <RouterLink :to="'/review/' + game.id"
      >{{ game.headers.White }} – {{ game.headers.Black }} · {{ game.headers.Result }} ·
      {{ pct(accuracy(game)) }}</RouterLink
    >
    <small
      >{{ game.headers.Date }} · {{ game.moves.length }} {{ tr('halfzetten') }} ·
      {{ game.ms }} ms</small
    >
    <div class="row">
      <button
        :disabled="busy"
        @click="
          emit('load', game.pgn);
          settings.color = game.white ? 'white' : 'black';
        "
      >
        {{ tr('PGN laden') }}
      </button>
      <button :disabled="busy" @click="remove(game)">{{ tr('Verwijderen') }}</button>
    </div>
  </div>
</template>
<style scoped>
.saved {
  display: grid;
  gap: 8px;
  overflow-wrap: anywhere;
  border-top: 1px solid var(--line);
  padding-top: 12px;
}
.saved .row {
  flex-wrap: wrap;
}
fieldset,
input {
  min-width: 0;
  max-width: 100%;
}
</style>
