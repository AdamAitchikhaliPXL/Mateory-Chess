<script setup lang="ts">
import { tr } from './i18n';
import { ref, onMounted } from 'vue';
import { useRoute, useRouter, onBeforeRouteLeave } from 'vue-router';
import { Upload, Search, ScanLine } from '@lucide/vue';
import { settings } from './types';
import { api, games, reload } from './library';
import Profile from './Profile.vue';
const router = useRouter();
const id = useRoute().query.id;
const existing = games.value.find((g) => g.id === Number(id));
const pgn = ref(existing?.pgn || '');
const color = ref(settings.color);
if (existing) color.value = existing.white ? 'white' : 'black';
const ms = ref(existing?.ms || settings.ms);
const name = ref(settings.username);
const tab = ref('PGN');
const link = ref('');
const error = ref('');
type ArchiveGame = { white: string; black: string; url: string; pgn: string };
const found = ref<ArchiveGame[]>([]);
const months = ref<string[]>([]);
const month = ref('');
const batch = ref('');
const summary = ref('');
const remaining = ref<ArchiveGame[]>([]);
function resetSearch() {
  found.value = [];
  remaining.value = [];
  summary.value = '';
}
function selectGame(game: ArchiveGame) {
  pgn.value = game.pgn;
  tab.value = 'PGN';
  color.value = 'auto';
}
let stopped = false;

async function getMonths() {
  error.value = '';
  loading.value = true;
  try {
    if (!/^[a-z0-9_-]{1,32}$/i.test(name.value)) throw Error('Controleer je gebruikersnaam.');
    months.value = await api('chess/' + name.value + '?month=index');
    // De lokale API accepteert één archiefaanvraag per twee seconden.
    await new Promise((resolve) => setTimeout(resolve, 2000));
  } catch (e) {
    error.value = (e as Error).message;
  } finally {
    loading.value = false;
  }
}
onMounted(async () => {
  if (!existing && settings.sync) {
    tab.value = 'Chess.com';
    await search();
    if (found.value.length) await queue(5);
  }
});
const loading = ref(false);
const job = ref('');
const done = ref(0),
  total = ref(1);
async function search() {
  loading.value = true;
  error.value = '';
  resetSearch();
  try {
    if (!/^[a-z0-9_-]{1,32}$/i.test(name.value)) throw Error('Vul een geldige gebruikersnaam in.');
    const match = link.value.match(
      /^https:\/\/(?:www\.)?chess\.com(\/game\/(?:live|daily)\/\d+)\/?(?:[?#].*)?$/i,
    );
    if (link.value && !match)
      throw Error('Gebruik een Chess.com-link met /game/live/ of /game/daily/.');
    found.value = await api('chess/' + name.value + '?month=' + encodeURIComponent(month.value));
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
onBeforeRouteLeave(() => !loading.value);
async function cancel() {
  stopped = true;
  if (!job.value) return;
  try {
    await api('jobs/' + job.value, undefined, 'DELETE');
  } catch {
    error.value = 'Annuleren mislukt.';
  }
}
async function queue(limit: number, resume = false) {
  stopped = false;
  loading.value = true;
  error.value = '';
  summary.value = '';
  if (!resume) remaining.value = found.value.slice(0, limit);
  const items = [...remaining.value];
  let imported = 0;
  let cached = 0;
  let failed = 0;
  try {
    for (const [index, item] of items.entries()) {
      if (stopped) break;
      batch.value = index + 1 + ' / ' + items.length;
      try {
        const result = await run(item.pgn, true);
        remaining.value = remaining.value.filter((game) => game.url !== item.url);
        if (result.cached) cached++;
        else imported++;
      } catch (e) {
        if (stopped) break;
        failed++;
        error.value = (e as Error).message;
        if (failed >= 3) break;
      }
    }
    await reload();
    summary.value = [
      imported + ' ' + tr('nieuw'),
      cached + ' ' + tr('bestaand'),
      failed + ' ' + tr('mislukt'),
    ].join(' · ');
  } catch (e) {
    error.value = (e as Error).message;
  } finally {
    batch.value = '';
    loading.value = false;
  }
}
async function submit() {
  stopped = false;
  loading.value = true;
  error.value = '';
  try {
    const result = await run(pgn.value, false);
    await reload();
    loading.value = false;
    await router.push('/review/' + result.game + (result.cached ? '?cached=1' : ''));
  } catch (e) {
    error.value = (e as Error).message;
  } finally {
    loading.value = false;
  }
}
async function run(text: string, automatic: boolean) {
  done.value = 0;
  total.value = 1;
  try {
    const result = await api('jobs', {
      pgn: text,
      username: name.value,
      white: automatic || color.value === 'auto' ? null : color.value === 'white',
      ms: ms.value,
      force: !!existing,
    });
    job.value = result.id;
    if (stopped) await cancel();
    return await waitForGame(result.cached);
  } finally {
    job.value = '';
  }
}
async function waitForGame(cached: boolean) {
  while (true) {
    const status = await api('jobs/' + job.value);
    done.value = status.done;
    total.value = status.total;
    if (status.error) throw Error(status.error);
    if (status.game) return { game: status.game, cached };
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
}
</script>
<template>
  <h1>{{ tr(existing ? 'Opnieuw analyseren' : 'Partij importeren') }}</h1>
  <p>{{ tr('Analyseer een afgelopen partij met Stockfish op je eigen computer.') }}</p>
  <p>
    <RouterLink to="/browser">{{ tr('Browseranalyse') }} · Stockfish WebAssembly</RouterLink>
  </p>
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
        <label>
          {{ tr('Partijnotatie') }}
          <textarea
            :readonly="loading || !!existing"
            v-model="pgn"
            maxlength="262144"
            rows="13"
            :placeholder="tr('Plak hier één PGN met uitslag…')"
          ></textarea>
        </label>
        <label v-if="!existing" class="btn upload"
          ><Upload /> {{ tr('PGN-bestand kiezen') }}
          <input type="file" accept=".pgn" :disabled="loading" @change="file"
        /></label>
      </template>
      <template v-else>
        <label>
          {{ tr('Chess.com-gebruikersnaam') }}
          <input
            :disabled="loading"
            @input="
              months = [];
              month = '';
              resetSearch();
            "
            v-model.trim="name"
        /></label>
        <label>
          {{ tr('Partijlink (optioneel)') }}
          <input
            :disabled="loading"
            @input="resetSearch"
            v-model.trim="link"
            placeholder="https://www.chess.com/game/live/…"
        /></label>
        <button :disabled="loading" @click="getMonths">{{ tr('Archief ophalen') }}</button>
        <label v-if="months.length"
          >{{ tr('Maand') }}
          <select v-model="month" :disabled="loading" @change="resetSearch">
            <option value="">{{ tr('Nieuwste partijen') }}</option>
            <option v-for="m in months">{{ m }}</option>
          </select>
        </label>
        <small>{{
          settings.language === 'en'
            ? 'Up to 50 recent games or a full month. Keep this page open while analysing.'
            : 'Maximaal 50 recente partijen of een volledige maand. Laat dit scherm open tijdens de analyse.'
        }}</small>
        <button :disabled="loading" @click="search">
          <Search />{{ tr(loading ? 'Ophalen…' : 'Partijen ophalen') }}
        </button>
        <button v-if="found.length" :disabled="loading" @click="queue(found.length)">
          {{ tr('Partijen in wachtrij') }} · {{ found.length }}
        </button>
        <button v-if="remaining.length && !loading" @click="queue(remaining.length, true)">
          {{ tr('Hervatten') }} · {{ remaining.length }}
        </button>
        <p role="status" v-if="summary">{{ summary }}</p>
        <div class="stack results">
          <button v-for="g in found" :disabled="loading" :key="g.url" @click="selectGame(g)">
            {{ g.white }} – {{ g.black }} · {{ g.url.split('/').pop() }}
          </button>
        </div>
      </template>
    </section>
    <section class="panel stack">
      <h2>{{ tr('Analyse instellen') }}</h2>
      <fieldset class="stack" :disabled="loading">
        <Profile v-model:ms="ms" v-model:color="color" />
      </fieldset>
      <small v-if="color === 'auto'"
        >{{ tr('We zoeken') }} {{ name }} {{ tr('in de PGN-kopregels.') }}</small
      >
      <template v-if="job || batch">
        <strong v-if="batch">{{ tr('Partijen in wachtrij') }} · {{ batch }}</strong>
        <progress :value="done" :max="total"></progress>
        <small>{{ tr('Stockfish analyseert') }} · {{ done }} / {{ total }}</small
        ><button @click="cancel">{{ tr('Annuleren') }}</button>
      </template>
      <button
        v-else
        class="primary"
        :disabled="!pgn.trim() || loading || tab !== 'PGN'"
        @click="submit"
      >
        <ScanLine />{{ tr(existing ? 'Analyse vervangen' : 'Analyse starten') }}
      </button>
      <p v-if="error" role="alert">{{ tr(error) }}</p>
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
