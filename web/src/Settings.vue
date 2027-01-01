<script setup lang="ts">
import { settings as s } from './types';
import Board from './Board.vue';
import { DEFAULT_POSITION } from 'chess.js';
import Profile from './Profile.vue';
const toggles = [
  ['light', 'Licht thema'],
  ['animation', 'Animaties'],
  ['sound', 'Zetgeluid'],
] as const;
</script>
<template>
  <h1>Instellingen</h1>
  <p>Wijzigingen worden automatisch in deze browser bewaard.</p>
  <div class="columns">
    <section class="panel stack">
      <h2>Profiel en analyse</h2>
      <label>Chess.com-gebruikersnaam<input v-model.trim="s.username" maxlength="64" /></label>
      <Profile v-model:color="s.color" v-model:ms="s.ms" />
      <h2>Weergave</h2>
      <label
        >Bord<select v-model="s.board">
          <option value="green">Smaragd</option>
          <option value="blue">Oceaan</option>
          <option value="brown">Walnoot</option>
        </select></label
      >
      <label
        >Stukken<select v-model="s.pieces">
          <option value="classic">Klassiek · Cburnett</option>
          <option value="modern">Modern · Merida</option>
        </select></label
      >
      <label v-for="[k, name] in toggles" :key="k" class="row"
        ><input type="checkbox" v-model="s[k]" />{{ name }}</label
      >
      <a href="/pieces/NOTICE.txt" target="_blank">Licenties schaakstukken</a>
    </section>
    <div><Board :fen="DEFAULT_POSITION" :flipped="s.color === 'black'" locked /></div>
  </div>
</template>
