<script setup lang="ts">
import { tr } from './i18n';
import { computed, ref, watch } from 'vue';
import { Chess, SQUARES, type Square } from 'chess.js';
import { settings } from './types';
import { pieceImage } from './boardUtils';

const props = defineProps<{
  fen: string;
  flipped: boolean;
  last?: string;
  arrow?: string;
  hint?: string;
  locked?: boolean;
  marks?: string[];
  badge?: string;
  tone?: string;
}>();
const emit = defineEmits<{ move: [uci: string] }>();
const position = computed(() => new Chess(props.fen));
const squares = computed(() => (props.flipped ? [...SQUARES].reverse() : SQUARES));
const selected = ref<Square>();
const promotion = ref('');
const drag = ref<{ from: Square; x: number; y: number; size: number; moved: boolean }>();
const legal = computed(() =>
  selected.value ? position.value.moves({ square: selected.value, verbose: true }) : [],
);
const names = { p: 'pion', n: 'paard', b: 'loper', r: 'toren', q: 'dame', k: 'koning' };

function reset() {
  selected.value = undefined;
  promotion.value = '';
  drag.value = undefined;
}
watch(() => [props.fen, props.flipped, props.locked], reset);

const cells = computed(() => {
  const board = position.value;
  const check = board.isCheck();
  return squares.value.map((square, i) => {
    const piece = board.get(square);
    const playable = !props.locked && piece?.color === board.turn();
    const title = piece
      ? tr(piece.color === 'w' ? 'Wit' : 'Zwart') + ' ' + tr(names[piece.type])
      : '';
    return {
      square,
      playable,
      title,
      image:
        piece && pieceImage(piece.color + piece.type.toUpperCase(), settings.pieces === 'modern'),
      classes: {
        dark: !!((Math.floor(i / 8) + i) % 2),
        last: props.last?.includes(square),
        selected: selected.value === square || props.hint === square,
        danger: check && piece?.type === 'k' && piece.color === board.turn(),
        target: legal.value.some((move) => move.to === square),
        marked: props.marks?.includes(square),
        occupied: !!piece,
        playable,
      },
    };
  });
});

function choose(square: Square) {
  if (props.locked || promotion.value) return;
  const move = legal.value.find((m) => m.to === square);
  if (move) {
    if (move.promotion) promotion.value = move.from + square;
    else submit(move.lan);
    return;
  }
  selected.value =
    position.value.get(square)?.color === position.value.turn() && square !== selected.value
      ? square
      : undefined;
}

function submit(uci: string) {
  reset();
  emit('move', uci);
}

function start(e: PointerEvent, square: Square) {
  dragged = false;
  if (props.locked || promotion.value || e.button !== 0 || !e.isPrimary) return;
  if (position.value.get(square)?.color !== position.value.turn()) return;
  const el = e.currentTarget as HTMLElement;
  el.setPointerCapture(e.pointerId);
  drag.value = { from: square, x: e.clientX, y: e.clientY, size: el.offsetWidth, moved: false };
}
function movePointer(e: PointerEvent) {
  const d = drag.value;
  if (!d || !e.isPrimary) return;
  if (!d.moved && Math.hypot(d.x - e.clientX, d.y - e.clientY) < 5) return;
  selected.value = d.from;
  Object.assign(d, { moved: true, x: e.clientX, y: e.clientY });
}
let dragged = false;
function release(e: PointerEvent) {
  if (!e.isPrimary) return;
  const d = drag.value;
  dragged = !!d?.moved;
  drag.value = undefined;
  if (!d?.moved) return;
  const square = document
    .elementFromPoint(e.clientX, e.clientY)
    ?.closest('button[data-square]')
    ?.getAttribute('data-square');
  if (square && square !== d.from) choose(square as Square);
}

function center(square: string) {
  const i = squares.value.indexOf(square as Square);
  return [100 * (i % 8) + 50, Math.floor(i / 8) * 100 + 50];
}
const arrow = computed(() => {
  if (!props.arrow || selected.value) return;
  const [x, y] = center(props.arrow.slice(0, 2));
  const [tx, ty] = center(props.arrow.slice(2, 4));
  const angle = (Math.atan2(ty - y, tx - x) * 180) / Math.PI;
  return {
    transform: 'translate(' + x + ' ' + y + ') rotate(' + angle + ')',
    length: Math.hypot(tx - x, ty - y),
  };
});
const travel = computed(() => {
  if (!props.last || !settings.animation) return;
  const [x, y] = center(props.last.slice(0, 2));
  const [tx, ty] = center(props.last.slice(2, 4));
  return { '--x': x - tx + '%', '--y': y - ty + '%' };
});
</script>

<template>
  <div
    class="chess"
    :class="settings.board"
    role="group"
    :aria-label="tr('Schaakbord')"
    @keydown.esc="reset"
    @pointermove="movePointer"
    @pointercancel="reset"
    @contextmenu.prevent
  >
    <button
      v-for="(c, i) in cells"
      :key="c.square"
      type="button"
      class="cell"
      :aria-label="(c.square + ' ' + c.title).trim()"
      :aria-pressed="selected === c.square"
      :data-square="c.square"
      :class="c.classes"
      :disabled="locked || !!promotion"
      @pointerdown="start($event, c.square)"
      @pointerup="release"
      @click="(!$event.detail || !dragged) && choose(c.square)"
    >
      <b
        v-if="badge && last?.slice(2, 4) === c.square"
        class="badge"
        :style="{ background: tone }"
        >{{ badge }}</b
      >
      <span v-if="i % 8 === 0" class="rank">{{ c.square[1] }}</span>
      <span v-if="i >= 56" class="file">{{ c.square[0] }}</span>
      <img
        v-if="c.image"
        :key="(last ?? '') + c.square"
        :src="c.image"
        draggable="false"
        alt=""
        :class="{
          slide: travel && last?.slice(2, 4) === c.square,
          ghost: drag?.moved && drag.from === c.square,
        }"
        :style="travel"
      />
    </button>
    <svg v-if="arrow" class="arrow" viewBox="0 0 800 800" aria-hidden="true">
      <g :transform="arrow.transform">
        <line
          x1="0"
          y1="0"
          :x2="arrow.length - 36"
          y2="0"
          stroke="currentColor"
          stroke-width="17"
          stroke-linecap="round"
        />
        <path
          :transform="'translate(' + arrow.length + ' 0)'"
          d="M 4 0 L -44 30 L -44 -30 Z"
          fill="currentColor"
        />
      </g>
    </svg>
    <div v-if="promotion" class="promotion" role="dialog" :aria-label="tr('Promotie')">
      <button
        v-for="type in ['q', 'r', 'b', 'n'] as const"
        :key="type"
        :aria-label="tr(names[type])"
        @click="submit(promotion + type)"
      >
        <img
          :src="pieceImage(position.turn() + type.toUpperCase(), settings.pieces === 'modern')"
          alt=""
        />
      </button>
      <button @click="reset">{{ tr('Annuleren') }}</button>
    </div>
    <Teleport to="body">
      <img
        v-if="drag?.moved"
        class="held"
        :src="cells.find((c) => c.square === drag?.from)?.image"
        :style="{ left: drag.x + 'px', top: drag.y + 'px', width: drag.size + 'px' }"
        alt=""
      />
    </Teleport>
  </div>
</template>

<style scoped>
.badge {
  position: absolute;
  top: 1%;
  right: 1%;
  z-index: 2;
  border-radius: 50%;
  width: 40%;
  height: 40%;
  display: grid;
  place-items: center;
  font-size: clamp(10px, 2.4cqw, 18px);
  font-weight: 800;
  color: #101619;
  pointer-events: none;
}
.chess .cell.marked {
  outline: 3px solid #e78c43;
  outline-offset: -3px;
}
.chess {
  --pale: #e5e9d8;
  --deep: #669383;
  position: relative;
  isolation: isolate;
  display: grid;
  grid-template: repeat(8, 1fr) / repeat(8, 1fr);
  width: 100%;
  min-width: 0;
  aspect-ratio: 1;
  container-type: inline-size;
  border-radius: 7px;
  overflow: hidden;
  user-select: none;
  -webkit-user-select: none;
}
.blue {
  --pale: #dce5ec;
  --deep: #6a8aa8;
}
.brown {
  --pale: #f1ddbd;
  --deep: #ad7956;
}
.chess .cell {
  display: block;
  min-height: 0;
  min-width: 0;
  width: 100%;
  height: 100%;
  position: relative;
  margin: 0;
  border: 0;
  border-radius: 0;
  padding: 0;
  background: var(--pale);
  color: var(--deep);
  opacity: 1;
  transition: none;
  transform: none;
  box-shadow: none;
  filter: none;
  cursor: default;
}
.chess .dark {
  background: var(--deep);
  color: var(--pale);
}
.chess .playable {
  touch-action: none;
  cursor: grab;
}
.chess .target {
  cursor: pointer;
}
.cell img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  padding: 5%;
  box-sizing: border-box;
  pointer-events: none;
}
.cell span {
  position: absolute;
  font: bold clamp(8px, 2.1cqw, 14px)/1 sans-serif;
  pointer-events: none;
}
.rank {
  top: 4%;
  left: 4%;
}
.file {
  bottom: 4%;
  right: 4%;
}
.cell.last {
  box-shadow: inset 0 0 0 80px #ffed5475;
}
.cell.selected {
  box-shadow: inset 0 0 0 80px #ffc632a8;
}
.cell.danger {
  background: radial-gradient(#fb4e43 20%, #ffa880 70%, var(--pale));
}
.cell.target::after {
  content: '';
  position: absolute;
  inset: 34%;
  border-radius: 50%;
  background: #17262348;
  pointer-events: none;
}
.cell.target.occupied::after {
  inset: 2%;
  background: none;
  border: 0.9cqw solid #17262359;
}
.cell.target:hover {
  background: #a7c965;
}
.cell:focus-visible {
  outline: 3px solid #1342cc;
  outline-offset: -3px;
}
.chess .arrow {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  color: #00975e;
  opacity: 0.87;
  pointer-events: none;
  filter: drop-shadow(0 1px 2px #12292366);
}
.promotion {
  position: absolute;
  inset: 0;
  display: flex;
  flex-wrap: wrap;
  align-content: center;
  justify-content: center;
  gap: 4px;
  background: #101a2080;
  z-index: 4;
}
.promotion img {
  width: 10cqw;
}
.held {
  position: fixed;
  z-index: 9999;
  transform: translate(-50%, -50%);
  pointer-events: none;
}
.ghost {
  opacity: 0.32;
}
.slide {
  animation: slide 0.16s ease-out;
  z-index: 1;
}
@keyframes slide {
  from {
    transform: translate(var(--x), var(--y));
  }
}
@media (prefers-reduced-motion: reduce) {
  .slide {
    animation: none;
  }
}
</style>
