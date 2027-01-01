<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import { Settings, ScanLine } from '@lucide/vue';
import { storage } from './storage';
import { settings } from './types';
import { games } from './library';
import { tr } from './i18n';
const route = useRoute();
const game = computed(() => games.value.find((g) => g.id === Number(route.params.id)));
const error = ref('');
const ready = ref(false);

async function restore() {
  try {
    const db = await storage();
    Object.assign(settings, await db.settings());
    games.value = await db.games();
    watch(
      settings,
      () => {
        db.saveSettings({ ...settings }).catch(() => (error.value = 'Opslag niet beschikbaar.'));
      },
      { immediate: true },
    );
  } catch {
    error.value = 'Opslag niet beschikbaar.';
  }
  ready.value = true;
}
restore();
</script>
<template>
  <header class="top">
    <div class="wrap row">
      <RouterLink class="brand row" to="/"
        ><img src="/mark.svg" width="36" alt="" />Mateory<span>Chess</span></RouterLink
      >
      <nav>
        <RouterLink to="/"><ScanLine />{{ tr('Browseranalyse') }}</RouterLink>
        <RouterLink to="/settings"><Settings />{{ tr('Instellingen') }}</RouterLink>
      </nav>
    </div>
  </header>
  <main class="wrap">
    <p v-if="error" role="alert">{{ tr(error) }}</p>
    <p v-if="!ready">{{ tr('Laden…') }}</p>
    <p v-else-if="route.params.id && !game">{{ tr('Partij niet gevonden.') }}</p>
    <RouterView v-else v-slot="{ Component }"
      ><component :is="Component" :key="route.fullPath" v-bind="game ? { game } : {}"
    /></RouterView>
  </main>
</template>
