// Offline support: the app shell is cached on first visit; pages are fetched fresh
// when online, and cached assets are refreshed in the background.
//
// WHEN YOU UPDATE THE APP you do not have to touch this file. index.html is served
// network-first, so a re-upload reaches readers as soon as the GitHub Pages CDN
// refreshes. Icons and manifests are served from cache and replaced in the
// background on the next visit. Change CACHE below only if you want every cached
// asset discarded at once.
const CACHE = "cll-combination-therapy-c033c725f0";
const ASSETS = ["./", "./index.html", "./manifest.webmanifest", "./manifest-cell-dark.webmanifest", "./manifest-cell-light.webmanifest", "./manifest-lymph-dark.webmanifest", "./manifest-lymph-light.webmanifest", "./manifest-mono-dark.webmanifest", "./manifest-mono-light.webmanifest", "./manifest-wheel-dark.webmanifest", "./manifest-wheel-light.webmanifest", "./icons/cell-dark-180.png", "./icons/cell-dark-192.png", "./icons/cell-dark-32.png", "./icons/cell-dark-512.png", "./icons/cell-dark-maskable-512.png", "./icons/cell-light-180.png", "./icons/cell-light-192.png", "./icons/cell-light-32.png", "./icons/cell-light-512.png", "./icons/cell-light-maskable-512.png", "./icons/lymph-dark-180.png", "./icons/lymph-dark-192.png", "./icons/lymph-dark-32.png", "./icons/lymph-dark-512.png", "./icons/lymph-dark-maskable-512.png", "./icons/lymph-light-180.png", "./icons/lymph-light-192.png", "./icons/lymph-light-32.png", "./icons/lymph-light-512.png", "./icons/lymph-light-maskable-512.png", "./icons/mono-dark-180.png", "./icons/mono-dark-192.png", "./icons/mono-dark-32.png", "./icons/mono-dark-512.png", "./icons/mono-dark-maskable-512.png", "./icons/mono-light-180.png", "./icons/mono-light-192.png", "./icons/mono-light-32.png", "./icons/mono-light-512.png", "./icons/mono-light-maskable-512.png", "./icons/wheel-dark-180.png", "./icons/wheel-dark-192.png", "./icons/wheel-dark-32.png", "./icons/wheel-dark-512.png", "./icons/wheel-dark-maskable-512.png", "./icons/wheel-light-180.png", "./icons/wheel-light-192.png", "./icons/wheel-light-32.png", "./icons/wheel-light-512.png", "./icons/wheel-light-maskable-512.png", "./favicon.ico", "./icons/cell-light-16.png", "./icons/cell-light-48.png", "./icons/cell-dark-16.png", "./icons/cell-dark-48.png", "./icons/lymph-light-16.png", "./icons/lymph-light-48.png", "./icons/lymph-dark-16.png", "./icons/lymph-dark-48.png", "./icons/mono-light-16.png", "./icons/mono-light-48.png", "./icons/mono-dark-16.png", "./icons/mono-dark-48.png", "./icons/wheel-light-16.png", "./icons/wheel-light-48.png", "./icons/wheel-dark-16.png", "./icons/wheel-dark-48.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET" || new URL(r.url).origin !== location.origin) return;
  if (r.mode === "navigate") {   // network first, so a re-upload reaches users; cache when offline
    e.respondWith(fetch(r).then(res => { const cp = res.clone(); caches.open(CACHE).then(c => c.put("./index.html", cp)); return res; })
      .catch(() => caches.match("./index.html")));
    return;
  }
  // Stale-while-revalidate for the precached shell. Serving the cached copy and
  // refreshing it in the background means an updated icon or manifest reaches a
  // returning visitor on their next visit WITHOUT anyone having to remember to
  // bump CACHE. Bumping CACHE is still the lever for an immediate purge; this
  // just removes the failure mode where forgetting it strands an old asset for
  // good. Navigation is handled above and is already network-first, so the page
  // itself is never stale while online.
  e.respondWith(caches.match(r).then(hit => {
    const net = fetch(r).then(res => {
      if (res && res.ok && res.type === "basic") {
        const cp = res.clone();
        caches.open(CACHE).then(c => c.put(r, cp)).catch(() => {});
      }
      return res;
    }).catch(() => hit);
    return hit || net;
  }));
});
