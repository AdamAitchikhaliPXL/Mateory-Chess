import '@fontsource-variable/inter';
import './theme.css';

async function start() {
  if (import.meta.env.MODE === 'browser') {
    const { createApp } = await import('vue');
    const { default: BrowserAnalysis } = await import('./BrowserAnalysis.vue');
    document.querySelector('#app')!.className = 'wrap';
    createApp(BrowserAnalysis).mount('#app');
  } else {
    await import('./local');
  }
}
void start();
