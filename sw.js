/* Garde une copie de l'appli pour l'ouvrir sans réseau (adresse https seulement).
   Avec du réseau : toujours la dernière version en ligne. Sans réseau, ou s'il met plus de 3 s : la copie. */
const CACHE = 'noel2026-v1';
const FICHIERS = ['./', 'manifest.webmanifest', 'icones/icone-192.png', 'icones/icone-512.png', 'icones/icone-masque-512.png'];
self.addEventListener('install', ev => {
  ev.waitUntil(caches.open(CACHE).then(c => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', ev => {
  ev.waitUntil(caches.keys().then(l => Promise.all(l.filter(k => k.startsWith('noel2026-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', ev => {
  const url = new URL(ev.request.url);
  if (ev.request.method !== 'GET' || url.origin !== location.origin || url.pathname.includes('/api/')) return;
  const cle = ev.request.mode === 'navigate' ? './' : ev.request;
  // no-cache : demander à GitHub si la page a changé, sans attendre la mémoire du navigateur
  const reseau = (ev.request.mode === 'navigate' ? fetch('./', { cache: 'no-cache' }) : fetch(ev.request)).then(async r => {
    if (r.ok) await (await caches.open(CACHE)).put(cle, r.clone());
    return r;
  });
  ev.waitUntil(reseau.catch(() => {}));
  ev.respondWith((async () => {
    const attente = new Promise(ok => setTimeout(ok, 3000));
    const r = await Promise.race([reseau.catch(() => null), attente]);
    if (r && r.ok) return r;
    return (await caches.match(cle)) || reseau;
  })());
});
