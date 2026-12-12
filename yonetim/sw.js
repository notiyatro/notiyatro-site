// NO Panel: uygulama olarak yüklenebilmesi için. Hiçbir veri önbelleğe alınmaz; her şey canlı olarak sunucudan gelir.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.mode === 'navigate') {
    e.respondWith(fetch(e.request).catch(() => new Response('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NO Panel</title><body style="font-family:system-ui;background:#F3EFD8;display:grid;place-items:center;height:100vh;margin:0;text-align:center"><div><h1 style="font-size:22px">İnternet bağlantısı yok</h1><p>Bağlantı gelince paneli yeniden aç.</p></div>', { headers: { 'Content-Type': 'text/html; charset=utf-8' } })));
  }
});
