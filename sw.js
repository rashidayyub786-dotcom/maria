const C="maria-cloud-v2";self.addEventListener("install",e=>{self.skipWaiting()});
self.addEventListener("activate",e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener("fetch",e=>{const q=e.request;if(q.method!=="GET")return;const u=new URL(q.url),same=u.origin===location.origin;
 const fresh=same&&(q.mode==="navigate"||/\.(html|json|js)$/.test(u.pathname)||u.pathname.endsWith("/"));
 const req=fresh?new Request(q.url,{cache:"no-store",credentials:"same-origin"}):q;
 e.respondWith(fetch(req).then(r=>{if(r.ok&&same){const c=r.clone();caches.open(C).then(x=>x.put(q,c))}return r}).catch(()=>caches.match(q)))});
