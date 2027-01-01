<script setup lang="ts">
import {tr} from './i18n';
import { ref } from 'vue';
import { useRoute, useRouter, onBeforeRouteLeave } from 'vue-router';
import { Upload, Search, ScanLine } from '@lucide/vue';
import { settings } from './types';
import { api, games, reload } from './library';
import Profile from './Profile.vue';
const router = useRouter();
const id = useRoute().query.id;
const existing = games.value.find((g) => g.id === Number(id));
const pgn = ref(existing?.pgn || '');
const color = ref(existing ? (existing.white ? 'white' : 'black') : settings.color);
const ms = ref(existing?.ms || settings.ms);
const name = ref(settings.username);
const tab = ref('PGN');
const link = ref('');
const error = ref('');
const found = ref<{ white: string; black: string; url: string; pgn: string }[]>([]);
const loading = ref(false);
const job = ref('');
const done = ref(0),
  total = ref(1);
async function search() {
  loading.value = true;
  error.value = '';
  found.value = [];
  try {
    if (!/^[a-z0-9_-]{1,50}$/i.test(name.value)) throw Error('Vul een geldige gebruikersnaam in.');
    const match = link.value.match(
      /^https:\/\/(?:www\.)?chess\.com(\/game\/(?:live|daily)\/\d+)\/?(?:[?#].*)?$/i,
    );
    if (link.value && !match)
      throw Error('Gebruik een Chess.com-link met /game/live/ of /game/daily/.');
    found.value = await api('chess/' + name.value);
    if (match) found.value = found.value.filter((g) => g.url.endsWith(match[1]));
    if (!found.value.length) throw Error('Geen match in de recente partijen. Probeer PGN.');
  } catch (e) {
    error.value = (e as Error).message;
  } finally {
    loading.value = false;
  }
}
async function file(e: Event) {
  const input = e.target as HTMLInputElement;
  const f = input.files?.[0];
  if (!f) return;
  input.value = '';
  if (!/\.pgn$/i.test(f.name) || f.size > 262144) {
    error.value = 'Kies een .pgn-bestand tot 256 KiB.';
    return;
  }
  error.value = '';
  try {
    pgn.value = await f.text();
  } catch {
    error.value = 'Kan dit bestand niet lezen.';
  }
}
onBeforeRouteLeave(() => !job.value);
async function cancel() {
  try {
    await api('jobs/' + job.value, undefined, 'DELETE');
  } catch {
    error.value = 'Annuleren mislukt.';
  }
}
async function submit() {
  loading.value = true;
  error.value = '';
  done.value = 0;
  try {
    const result = await api('jobs', {
      pgn: pgn.value,
      username: name.value,
      white: color.value === 'auto' ? null : color.value === 'white',
      ms: ms.value,
      force: !!existing,
    });
    job.value = result.id;
    while (true) {
      const status = await api('jobs/' + job.value);
      done.value = status.done;
      total.value = status.total;
      if (status.error) throw Error(status.error);
      if (status.game) {
        await reload();
        job.value = '';
        await router.push('/review/' + status.game + (result.cached ? '?cached=1' : ''));
        break;
      }
      await new Promise((resolve) => setTimeout(resolve, 400));
    }
  } catch (e) {
    error.value = (e as Error).message;
  } finally {
    job.value = '';
    loading.value = false;
  }
}
</script>
<template>
  <h1>{{ tr(existing ? 'Opnieuw analyseren' : 'Partij importeren') }}</h1>
  <p> {{ tr('Analyseer een afgelopen partij met Stockfish op je eigen computer.') }} </p>
  <div class="columns">
    <section class="panel stack">
      <div v-if="!existing" class="row">
        <button
          v-for="t in ['PGN', 'Chess.com']"
          :class="{ chosen: t === tab }"
          :disabled="loading"
          @click="
            tab = t;
            error = '';
          "
        >
          {{ t }}
        </button>
      </div>
      <template v-if="tab === 'PGN'">
        <label
          > {{ tr('Partijnotatie') }} <textarea
            :readonly="loading || !!existing"
            v-model="pgn"
            maxlength="262144"
            rows="13"
            :placeholder="tr('Plak hier één PGN met uitslag…')"
          ></textarea>
        </label>
        <label v-if="!existing" class="btn upload"
          ><Upload /> {{ tr('PGN-bestand kiezen') }} <input
            type="file"
            accept=".pgn"
            :disabled="loading"
            @change="file"
        /></label>
      </template>
      <template v-else>
        <label> {{ tr('Chess.com-gebruikersnaam') }} <input v-model.trim="name" /></label>
        <label
          > {{ tr('Partijlink (optioneel)') }} <input
            v-model.trim="link"
            placeholder="https://www.chess.com/game/live/…"
        /></label>
        <small
          >Zoekt in maximaal 50 recente partijen van de laatste actieve maand via de openbare
          Chess.com-API.</small
        >
        <button :disabled="loading" @click="search">
          <Search />{{ tr(loading ? 'Ophalen…' : 'Partijen ophalen') }}
        </button>
        <div class="stack results">
          <button
            v-for="g in found"
            :key="g.url"
            @click="
              pgn = g.pgn;
              tab = 'PGN';
              color = 'auto';
            "
          >
            {{ g.white }} – {{ g.black }} · {{ g.url.split('/').pop() }}
          </button>
        </div>
      </template>
    </section>
    <section class="panel stack">
      <h2> {{ tr('Analyse instellen') }} </h2>
      <fieldset class="stack" :disabled="loading">
        <Profile v-model:ms="ms" v-model:color="color" />
      </fieldset>
      <small v-if="color === 'auto'">We zoeken {{ name }} in de PGN-kopregels.</small>
      <template v-if="job">
        <progress :value="done" :max="total"></progress>
        <small>Stockfish analyseert · {{ done }} / {{ total }}</small
        ><button @click="cancel"> {{ tr('Annuleren') }} </button>
      </template>
      <button
        v-else
        class="primary"
        :disabled="!pgn.trim() || loading || tab !== 'PGN'"
        @click="submit"
      >
        <ScanLine />{{ tr(existing ? 'Analyse vervangen' : 'Analyse starten') }}
      </button>
      <p v-if="error" role="alert">{{ error }}</p>
    </section>
  </div>
</template>
<style scoped>
.results {
  max-height: 300px;
  overflow: auto;
}
.upload {
  position: relative;
  overflow: hidden;
}
.upload input {
  opacity: 0;
  position: absolute;
  inset: 0;
  cursor: pointer;
}
.upload:focus-within {
  outline: 2px solid var(--accent);
}
</style>
