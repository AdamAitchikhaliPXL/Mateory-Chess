<script setup lang="ts">
import { tr } from './i18n';
import { computed, ref } from 'vue';
import { games, accuracy, opponent, count, pct } from './library';
const metric = ref('Nauwkeurigheid');
const selected = ref<number>();
const data = computed(() => {
  const list = games.value
    .map((g) => ({
      g,
      v:
        metric.value === 'Rating'
          ? Number(g.headers[g.white ? 'WhiteElo' : 'BlackElo'])
          : metric.value === 'Blunders'
            ? count(g, 'Blunder')
            : accuracy(g),
    }))
    .filter((d) => Number.isFinite(d.v))
    .sort((a, b) => a.g.headers.Date.localeCompare(b.g.headers.Date) || a.g.id - b.g.id)
    .slice(-20);
  const max = Math.max(1, ...list.map((d) => d.v)),
    min = metric.value === 'Blunders' ? 0 : Math.min(...list.map((d) => d.v));
  return list.map((d, i) => ({
    ...d,
    x: list.length === 1 ? 300 : 15 + (570 * i) / (list.length - 1),
    y: max === min ? 72 : 120 - (98 * (d.v - min)) / (max - min),
  }));
});
const focus = computed(
  () => data.value.find((d) => d.g.id === selected.value) || data.value.at(-1),
);
const format = (v: number) => (metric.value === 'Nauwkeurigheid' ? pct(v) : String(v));
</script>
<template>
  <section class="panel stack">
    <div class="row spread">
      <h2>{{ tr('Vorm') }}</h2>
      <select :aria-label="tr('Grafiek')" v-model="metric" style="width: auto">
        <option value="Nauwkeurigheid">{{ tr('Nauwkeurigheid') }}</option>
        <option>Rating</option>
        <option>Blunders</option>
      </select>
    </div>
    <template v-if="focus">
      <div class="row spread">
        <span class="muted">{{ focus.g.headers.Date }} · {{ opponent(focus.g) }}</span
        ><strong>{{ format(focus.v) }}</strong>
      </div>
      <div class="trend">
        <svg viewBox="0 0 600 145" preserveAspectRatio="none">
          <defs>
            <linearGradient id="fade" x2="0" y2="1">
              <stop stop-color="var(--accent)" stop-opacity=".22" />
              <stop offset="1" stop-color="var(--accent)" stop-opacity="0" />
            </linearGradient>
          </defs>
          <path d="M0 22H600 M0 71H600 M0 120H600" stroke="var(--line)" stroke-dasharray="4 4" />
          <polygon
            :points="'15,145 ' + data.map((d) => d.x + ',' + d.y).join(' ') + ' 585,145'"
            fill="url(#fade)"
          />
          <polyline
            :points="data.map((d) => d.x + ',' + d.y).join(' ')"
            fill="none"
            stroke="var(--accent)"
            stroke-width="3"
          />
        </svg>
        <RouterLink
          v-for="d in data"
          :key="d.g.id"
          :class="{ point: true, current: d === focus }"
          :style="{ left: d.x / 6 + '%', top: d.y / 1.45 + '%' }"
          @mouseenter="selected = d.g.id"
          @focus="selected = d.g.id"
          :aria-label="opponent(d.g) + ' ' + format(d.v)"
          :to="'/review/' + d.g.id"
        />
      </div>
      <small
        >{{ tr('Laatste') }} {{ data.length }}
        {{ tr('partijen · kies een punt voor de analyse') }}</small
      >
    </template>
    <p v-else>{{ tr('Geen gegevens voor deze grafiek.') }}</p>
  </section>
</template>
<style scoped>
.trend {
  height: 150px;
  position: relative;
}
.trend svg {
  width: 100%;
  height: 100%;
}
.point {
  position: absolute;
  transform: translate(-50%, -50%);
  padding: 8px;
}
.point:before {
  content: '';
  display: block;
  width: 9px;
  height: 9px;
  background: var(--accent);
  border-radius: 50%;
}
.current:before {
  box-shadow: 0 0 0 6px color-mix(in srgb, var(--accent) 18%, transparent);
}
</style>
