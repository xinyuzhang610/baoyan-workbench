// 保研工作台 Service Worker：让手机"添加到主屏幕"后像 App 一样打开，断网也能看缓存
const VERSION = 'baoyan-v1';
const SHELL = [
  './index.html', './schools.html', './school.html', './zhuanye.html', './camps.html',
  './xuandiao.html', './materials.html', './timeline.html', './systems.html', './downloads.html', './resources.html',
  './assets/style.css', './assets/app.js', './assets/page-home.js', './assets/page-schools.js',
  './assets/page-school.js', './assets/page-zhuanye.js', './assets/page-camps.js',
  './assets/page-xuandiao.js', './assets/page-materials.js', './assets/page-timeline.js',
  './assets/page-systems.js', './assets/page-downloads.js', './assets/page-resources.js',
  './data/config.js', './data/schools.js', './data/school-links.js', './data/school-docs.js',
  './data/department-notices.js', './data/department-camps.js', './data/school-materials.js',
  './data/school-requirements.js', './data/materials-spec.js', './data/local-files.js',
  './data/link-status.js', './data/downloads.js', './data/edutech.js', './data/stages.js',
  './data/events.js', './data/updates.js', './data/template-status.js', './data/resources.js', './data/interview-prep.js',
  './data/xuandiao.js', './manifest.json',
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(VERSION).then((c) => c.addAll(SHELL).catch(() => null)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;
  // 数据与页面：先网络（拿最新），失败再用缓存
  if (/\.(html|js)$/.test(url.pathname) || url.pathname.endsWith('/')) {
    e.respondWith(
      fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => null);
        return res;
      }).catch(() => caches.match(req).then((r) => r || caches.match('./index.html')))
    );
    return;
  }
  // 其它静态资源：先缓存，没有再过网络
  e.respondWith(caches.match(req).then((r) => r || fetch(req).then((res) => {
    const copy = res.clone();
    caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => null);
    return res;
  })));
});
