<script setup lang="ts">
import {tr} from './i18n';
const ms = defineModel<number>('ms', { required: true });
const color = defineModel<string>('color', { required: true });
const profiles = [
  [50, 'Snel'],
  [150, 'Standaard'],
  [600, 'Diep'],
] as const;
</script>
<template>
  <label
    > {{ tr('Jouw kleur') }} <select v-model="color">
      <option value="auto"> {{ tr('Automatisch herkennen') }} </option>
      <option value="white"> {{ tr('Wit') }} </option>
      <option value="black"> {{ tr('Zwart') }} </option>
    </select></label
  >
  <label> {{ tr('Analyseprofiel') }} </label>
  <div class="row profiles">
    <button
      type="button"
      v-for="[n, title] in profiles"
      :key="n"
      :class="{ chosen: ms === n }"
      @click="ms = n"
    >
      {{ tr(title) }}
    </button>
  </div>
  <label
    >Stockfish · {{ ms }} ms per stelling<input
      type="range"
      min="20"
      max="2000"
      step="10"
      v-model.number="ms"
  /></label>
</template>
