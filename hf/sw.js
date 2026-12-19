// The HF search app moved to https://hfj-khm.github.io/hf-search/ .
// This worker removes the old offline copy and sends open pages to the new address.
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("hf-")).map(k => caches.delete(k))))
  .then(() => self.registration.unregister()).then(() => self.clients.matchAll({type: "window"}))
  .then(cs => cs.forEach(c => c.navigate("https://hfj-khm.github.io/hf-search/").catch(() => {})))); });
