<script setup lang="ts">
import { tr } from './i18n';
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';
import {
  LayoutDashboard,
  History,
  Dumbbell,
  ChartNoAxesCombined,
  Settings,
  Plus,
} from '@lucide/vue';
import { games, reload } from './library';
const nav = [
  ['/', 'Overzicht', LayoutDashboard],
  ['/history', 'Partijen', History],
  ['/training', 'Training', Dumbbell],
  ['/stats', 'Statistieken', ChartNoAxesCombined],
  ['/settings', 'Instellingen', Settings],
] as const;
const route = useRoute();
const game = computed(() => games.value.find((g) => g.id === Number(route.params.id)));
const state = ref('Laden…');
async function load() {
  try {
    await reload();
    state.value = '';
  } catch {
    state.value = 'Kan je partijen niet laden. Controleer de lokale server.';
  }
}
load();
</script>
<template>
  <header class="top">
    <div class="wrap row">
      <RouterLink class="brand row" to="/"
        ><img src="/mark.svg" width="36" alt="" />Mateory<span>Chess</span></RouterLink
      >
      <nav>
        <RouterLink v-for="[url, label, icon] in nav" :key="url" :to="url"
          ><component :is="icon" />{{ tr(label) }}</RouterLink
        >
      </nav>
      <RouterLink to="/import" class="btn primary"><Plus /> {{ tr('Nieuwe partij') }} </RouterLink>
    </div>
  </header>
  <main class="wrap">
    <p v-if="state">
      {{ tr(state) }} <button v-if="state !== 'Laden…'" @click="load">{{ tr('Opnieuw') }}</button>
    </p>
    <div v-else-if="route.params.id && !game" class="panel">
      {{ tr('Partij niet gevonden.') }} <RouterLink to="/history">{{ tr('Naar partijen') }}</RouterLink>
    </div>
    <RouterView v-else v-slot="{ Component }"
      ><component :is="Component" :key="route.fullPath" v-bind="game ? { game } : {}"
    /></RouterView>
  </main>
</template>
