/* 루틴 다마고치 서비스 워커 (wjoehasa-eng/pokemon-routine)
   - 범위: /pokemon-routine/ (저장소마다 독립)
   - 전략: network-first (v12.0 캐시 갱신) — 온라인일 때는 항상 새 파일을 받고, 오프라인일 때만 캐시로 대체합니다.
   - 아이 성장 기록은 저장소가 아니라 기기(localStorage)와 구글 시트/Firebase에 있어
     여기서 미리 캐시할 데이터 파일은 없습니다. 다른 출처(시트·Firebase·폰트)는 건드리지 않습니다. */
const CACHE = 'pokemon-routine-v12-0';
const SCOPE_PATH = new URL('./', self.location).pathname;
const ASSETS = [
  './',
  './index.html',
  './manifest.json',
  './icon-192.png',
  './icon-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE)
      .then(cache => cache.addAll(ASSETS).catch(() => {}))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  let url;
  try { url = new URL(req.url); } catch (e) { return; }
  if (url.origin !== self.location.origin) return;      // 시트·Firebase·외부 CDN 은 그대로 통과
  if (!url.pathname.startsWith(SCOPE_PATH)) return;

  event.respondWith(
    fetch(req)
      .then(res => {
        if (res && res.status === 200 && res.type === 'basic') {
          const copy = res.clone();
          caches.open(CACHE).then(cache => cache.put(req, copy)).catch(() => {});
        }
        return res;
      })
      .catch(() =>
        caches.match(req, { ignoreSearch: true }).then(hit => {
          if (hit) return hit;
          if (req.mode === 'navigate') {
            return caches.match('./index.html').then(page => page || Response.error());
          }
          return Response.error();
        })
      )
  );
});
