import { createApp } from 'vue';
import { createRouter, createWebHashHistory } from 'vue-router';
import BrowserApp from './BrowserApp.vue';
import BrowserAnalysis from './BrowserAnalysis.vue';
import Review from './Review.vue';
import Settings from './Settings.vue';

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/', component: BrowserAnalysis },
    { path: '/review/:id', component: Review },
    { path: '/settings', component: Settings },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
  scrollBehavior: () => ({ top: 0 }),
});
createApp(BrowserApp).use(router).mount('#app');
