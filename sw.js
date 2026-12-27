/* TamaTracker Service Worker — app shell + ícones locais funcionam offline */
const CACHE_SHELL = 'tama-shell-v4';
const CACHE_ICONS = 'tama-icons-v4';

const SHELL = [
  './',
  './index.html',
  './styles.css',
  './app.js',
  './data/tamas.js',
  './manifest.json',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_SHELL)
      .then((cache) => cache.addAll(SHELL.map((url) => new Request(url, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys
          .filter((k) => k !== CACHE_SHELL && k !== CACHE_ICONS)
          .map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const request = event.request;
  if (request.method !== 'GET') return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  // Verificação de versão sempre pela rede (sem cache)
  if (url.pathname.endsWith('/version.json')) return;

  // Navegação: tenta rede, cai no index.html em cache quando offline
  if (request.mode === 'navigate') {
    event.respondWith(
      fetch(request)
        .then((resp) => {
          const copy = resp.clone();
          caches.open(CACHE_SHELL).then((c) => c.put('./index.html', copy));
          return resp;
        })
        .catch(() => caches.match('./index.html'))
    );
    return;
  }

  // Sprites locais: cache-first (instantâneo e disponível offline)
  if (request.destination === 'image') {
    event.respondWith(
      caches.match(request).then((cached) => cached || fetch(request).then((resp) => {
        if (resp.ok) {
          const copy = resp.clone();
          caches.open(CACHE_ICONS).then((c) => c.put(request, copy));
        }
        return resp;
      }))
    );
    return;
  }

  // Demais arquivos do app: cache-first com atualização silenciosa (stale-while-revalidate)
  event.respondWith(
    caches.match(request).then((cached) => {
      const rede = fetch(request, { cache: 'no-cache' }).then((resp) => {
        if (resp.ok) {
          const copy = resp.clone();
          caches.open(CACHE_SHELL).then((c) => c.put(request, copy));
        }
        return resp;
      }).catch(() => cached);
      return cached || rede;
    })
  );
});
