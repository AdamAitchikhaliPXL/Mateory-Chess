<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { Chess } from 'chess.js';
import Board from './Board.vue';
import { analyse } from './engine';
import { settings } from './types';
import { tr } from './i18n';

import FullAnalysis from './FullAnalysis.vue';
const browserOnly = import.meta.env.MODE === 'browser';
const busy = ref(false);
const pgn = ref('');
function loadText(text: string) {
  pgn.value = text;
  load();
}
const initial = ref(new Chess().fen());
const moves = ref<string[]>([]);
const ply = ref(0);
const flipped = ref(false);
const error = ref('');
const result = ref('');
const position = computed(() => {
  const board = new Chess(initial.value);
  for (const move of moves.value.slice(0, ply.value)) board.move(move);
  return board;
});

function load() {
  error.value = '';
  try {
    const board = new Chess();
    if (pgn.value.trim()) board.loadPgn(pgn.value);
    const history = board.history({ verbose: true });
    if (history.length > 500) throw Error();
    initial.value = history[0]?.before ?? board.fen();
    moves.value = history.map((move) => move.lan);
    ply.value = moves.value.length;
  } catch {
    error.value = 'Geen geldige zettenreeks. Controleer de PGN.';
  }
}
function play(move: string) {
  moves.value = moves.value.slice(0, ply.value);
  moves.value.push(move);
  ply.value++;
}
watch(
  [position, busy],
  ([board, running], _, cleanup) => {
    if (running) {
      result.value = 'Stockfish rekent…';
      return;
    }
    if (board.isGameOver()) {
      result.value = board.isCheckmate() ? 'Schaakmat' : board.isStalemate() ? 'Pat' : 'Remise';
      return;
    }
    result.value = 'Stockfish rekent…';
    let stop: (() => void) | undefined;
    const timer = setTimeout(() => {
      try {
        stop = analyse(board.fen(), (line) => (result.value = line || 'Browseranalyse mislukt.'));
      } catch {
        result.value = 'Browseranalyse mislukt.';
      }
    }, 200);
    cleanup(() => {
      clearTimeout(timer);
      stop?.();
    });
  },
  { immediate: true },
);
</script>
<template>
  <div class="row heading">
    <h1>{{ tr('Browseranalyse') }}</h1>
    <button @click="settings.language = settings.language === 'en' ? 'nl' : 'en'">
      {{ settings.language === 'en' ? 'Nederlands' : 'English' }}
    </button>
  </div>
  <div class="columns">
    <div>
      <Board
        :fen="position.fen()"
        :flipped="flipped"
        :last="moves[ply - 1]"
        :locked="busy || position.isGameOver()"
        @move="play"
      />
      <div class="row controls">
        <button :disabled="!ply" :aria-label="tr('Vorige zet')" @click="ply--">←</button>
        {{ ply }} / {{ moves.length }}
        <button :disabled="ply === moves.length" :aria-label="tr('Volgende zet')" @click="ply++">
          →
        </button>
        <button @click="flipped = !flipped">{{ tr('Bord draaien') }}</button>
      </div>
    </div>
    <section class="panel stack">
      <strong>Stockfish 18 Lite · {{ tr('Evaluatie voor wit') }}</strong>
      <output aria-live="polite">{{ tr(result) }}</output>
      <p>
        {{
          tr(
            'Speel op het bord of laad een PGN. Een eigen zet vervangt het vervolg op het oefenbord.',
          )
        }}
      </p>
      <label
        >{{ tr('Partijnotatie')
        }}<textarea :readonly="busy" v-model="pgn" maxlength="262144" rows="6" />
      </label>
      <button :disabled="busy" class="primary" @click="load">
        {{ tr(pgn.trim() ? 'PGN laden' : 'Beginstelling') }}
      </button>
      <p v-if="error" role="alert">{{ tr(error) }}</p>
      <FullAnalysis v-if="browserOnly" :pgn="pgn" v-model:busy="busy" @load="loadText" />
      <small
        ><a href="https://github.com/nmrugg/stockfish.js/tree/v18.0.0">Stockfish.js 18.0.0</a> ·
        <a href="/stockfish-license.txt">GPLv3</a></small
      >
    </section>
  </div>
</template>
<style scoped>
.heading {
  margin: 16px 0;
  justify-content: space-between;
  flex-wrap: wrap;
}
.controls {
  margin-top: 12px;
  flex-wrap: wrap;
}
output {
  font-size: 1.15rem;
  overflow-wrap: anywhere;
}
h1 {
  font-size: clamp(1.25rem, 4vw, 2rem);
}
</style>
