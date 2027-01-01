<script setup lang="ts">
import { tr } from './i18n';
import { settings as s } from './types';
import Board from './Board.vue';
import { DEFAULT_POSITION } from 'chess.js';
import Profile from './Profile.vue';
const browserOnly = import.meta.env.MODE === 'browser';
const toggles = [
  ['light', 'Licht thema'],
  ['animation', 'Animaties'],
  ['sound', 'Zetgeluid'],
  ['sync', 'Bij import de vijf recentste partijen automatisch synchroniseren'],
] as const;
</script>
<template>
  <h1>{{ tr('Instellingen') }}</h1>
  <p>{{ tr('Wijzigingen worden automatisch in deze browser bewaard.') }}</p>
  <div class="columns">
    <section class="panel stack">
      <h2>{{ tr('Profiel en analyse') }}</h2>
      <label>
        {{ tr('Chess.com-gebruikersnaam') }} <input v-model.trim="s.username" maxlength="64"
      /></label>
      <Profile v-model:color="s.color" v-model:ms="s.ms" />
      <h2>{{ tr('Weergave') }}</h2>
      <label>
        {{ tr('Taal') }}
        <select v-model="s.language">
          <option value="nl">Nederlands</option>
          <option value="en">English</option>
        </select></label
      >
      <label>
        {{ tr('Bord') }}
        <select v-model="s.board">
          <option value="green">{{ tr('Smaragd') }}</option>
          <option value="blue">{{ tr('Oceaan') }}</option>
          <option value="brown">{{ tr('Walnoot') }}</option>
        </select></label
      >
      <label>
        {{ tr('Stukken') }}
        <select v-model="s.pieces">
          <option value="classic">{{ tr('Klassiek · Cburnett') }}</option>
          <option value="modern">Modern · Merida</option>
        </select></label
      >
      <label
        v-for="[k, name] in toggles.filter(([key]) => !browserOnly || key !== 'sync')"
        :key="k"
        class="row"
        ><input type="checkbox" v-model="s[k]" />{{ tr(name) }}</label
      >
      <a href="/pieces/NOTICE.txt" target="_blank"> {{ tr('Licenties schaakstukken') }} </a>
    </section>
    <div><Board :fen="DEFAULT_POSITION" :flipped="s.color === 'black'" locked /></div>
  </div>
</template>
