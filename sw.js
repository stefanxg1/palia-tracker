// Offline support. Pages and data load fresh from the network when online (so updates show up
// right away) and fall back to the last copy when offline. Pictures are served from the cache first.
// Bump CACHE when a picture changes but keeps its file name, so browsers fetch the new one.
const CACHE = "palia-tracker-v3";
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(
  caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim())
));
self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET" || new URL(req.url).origin !== location.origin) return;
  const isPicture = /\.(png|webp|jpg|svg)$/i.test(new URL(req.url).pathname);
  e.respondWith(caches.open(CACHE).then(async (cache) => {
    if (isPicture) {
      const hit = await cache.match(req);
      if (hit) return hit;
      const res = await fetch(req);
      if (res.ok) cache.put(req, res.clone());
      return res;
    }
    try {
      const res = await fetch(req);
      if (res.ok) cache.put(req, res.clone());
      return res;
    } catch (err) {
      const hit = await cache.match(req, { ignoreSearch: true });
      if (hit) return hit;
      throw err;
    }
  }));
});
