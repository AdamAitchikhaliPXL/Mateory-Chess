import { createApp } from 'vue';
import { createRouter, createWebHashHistory } from 'vue-router';

import App from './App.vue';
import Overview from './Overview.vue';
import ImportGame from './ImportGame.vue';
import Settings from './Settings.vue';
import Training from './Training.vue';
import Review from './Review.vue';

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/browser', component: () => import('./BrowserAnalysis.vue') },
    { path: '/', component: Overview },
    { path: '/history', component: Overview },
    { path: '/stats', component: Overview },
    { path: '/import', component: ImportGame },
    { path: '/settings', component: Settings },
    { path: '/training', component: Training },
    { path: '/review/:id', component: Review },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
});
createApp(App).use(router).mount('#app');
