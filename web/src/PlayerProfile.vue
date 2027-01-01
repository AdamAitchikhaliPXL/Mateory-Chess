<script setup lang="ts">
import { tr } from './i18n';
import { ref } from 'vue';
import { api } from './library';
type Phase = { phase: string; score: number; n: number };
type Report = {
  phases: Phase[];
  plan: { category: string; count: number }[];
  patterns: [string, number][];
  missed: number;
  losses: number | null;
  clocks: number;
  pressure: number;
};
const report = ref<Report>();
const error = ref(false);
api('profile')
  .then((r) => (report.value = r))
  .catch(() => (error.value = true));
</script>
<template>
  <div v-if="report" class="columns profile">
    <section class="panel stack">
      <h2>{{ tr('Jouw schaakprofiel') }}</h2>
      <template v-if="report.phases.length > 1">
        <div class="row spread" v-for="(phase, i) in [report.phases.at(-1)!, report.phases[0]]">
          <span>{{ tr(i ? 'Extra oefenen' : 'Sterkste fase') }} · {{ tr(phase.phase) }}</span>
          <b>{{ phase.score }}% · {{ phase.n }} {{ tr('zetten') }}</b>
        </div>
      </template>
      <p v-else>{{ tr('Speel meer partijen om spelfasen te vergelijken.') }}</p>
      <div class="row spread">
        {{ tr('Gemiste matroutes') }} <b>{{ report.missed }}</b>
      </div>
      <div
        class="row spread"
        v-if="report.losses != null"
        :title="tr('Som van lokale dalingen na maximaal twee vervolgzetten, ook bij offers')"
      >
        {{ tr('Materiaalverlies in varianten') }} <b>{{ report.losses }}</b>
      </div>
      <div class="row spread" v-if="report.clocks">
        {{ tr('Minder dan 30 seconden over') }} <b>{{ report.pressure }} / {{ report.clocks }}</b>
      </div>
      <small v-else> {{ tr('Geen klokgegevens beschikbaar.') }} </small>
      <div v-for="[name, n] in report.patterns" class="row spread">
        {{ tr(name) }} · {{ tr('bij leerpunten') }} <b>{{ n }}×</b>
      </div>
    </section>
    <section class="panel stack">
      <h2>{{ tr('Persoonlijk trainingsschema') }}</h2>
      <p v-if="report.plan.length">
        {{
          tr('Begin met je meest voorkomende oefening. Herhaal gemiste puzzels de volgende dag.')
        }}
      </p>
      <p v-else>{{ tr('Nog geen oefenstellingen gevonden.') }}</p>
      <RouterLink
        v-for="(item, i) in report.plan"
        class="lesson row spread"
        :to="{ path: '/training', query: { category: item.category } }"
      >
        <span>{{ tr('Dag') }} {{ i + 1 }} · {{ tr(item.category) }}</span
        ><b>{{ item.count }}×</b></RouterLink
      >
      <a class="btn" href="/api/export.csv" download> {{ tr('CSV downloaden') }} </a>
    </section>
  </div>
  <p v-else>{{ tr(error ? 'Profiel niet beschikbaar' : 'Laden…') }}</p>
</template>
<style scoped>
.profile {
  margin: 18px 0;
}
.profile b {
  color: var(--accent);
}
</style>
