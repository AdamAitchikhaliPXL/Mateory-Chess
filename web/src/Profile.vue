<script setup lang="ts">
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
    >Jouw kleur<select v-model="color">
      <option value="auto">Automatisch herkennen</option>
      <option value="white">Wit</option>
      <option value="black">Zwart</option>
    </select></label
  >
  <label>Analyseprofiel</label>
  <div class="row profiles">
    <button
      type="button"
      v-for="[n, title] in profiles"
      :key="n"
      :class="{ chosen: ms === n }"
      @click="ms = n"
    >
      {{ title }}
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
