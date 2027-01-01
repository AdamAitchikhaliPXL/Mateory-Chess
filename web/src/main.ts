import '@fontsource-variable/inter';
import './theme.css';

async function start() {
  if (import.meta.env.MODE === 'browser') {
    await import('./browser');
  } else {
    await import('./local');
  }
}
void start();
