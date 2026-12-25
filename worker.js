// CHIKA SCENE worker: static assets + official IG image proxy.
// IG CDN signed URLs expire in ~4 days, so avatars/posters are fetched
// server-side from the official IG page og:image and cached at the edge.
async function igOgImage(path) {
  const res = await fetch("https://www.instagram.com" + path, {
    headers: {
      "user-agent": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
      "accept": "text/html",
    },
    cf: { cacheTtl: 86400, cacheEverything: true },
  });
  if (!res.ok) return null;
  const html = await res.text();
  const m = html.match(/property="og:image"\s+content="([^"]+)"/) ||
            html.match(/content="([^"]+)"\s+property="og:image"/);
  return m ? m[1].replace(/&amp;/g, "&") : null;
}
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const av = url.pathname.match(/^\/ig-avatar\/([A-Za-z0-9_.]{1,30})$/);
    const po = url.pathname.match(/^\/ig-poster\/([A-Za-z0-9_-]{5,20})$/);
    const dbg = url.pathname.match(/^\/ig-debug\/([A-Za-z0-9_.]{1,30})$/);
    if (dbg) {
      const r = await fetch("https://www.instagram.com/" + dbg[1] + "/", {headers:{"user-agent":"facebookexternalhit/1.1","accept":"text/html"}});
      const t = await r.text();
      return new Response(JSON.stringify({status:r.status,url:r.url,len:t.length,head:t.slice(0,600)}),{headers:{"content-type":"application/json"}});
    }
    if (av || po) {
      const cache = caches.default;
      const hit = await cache.match(request);
      if (hit) return hit;
      const img = await igOgImage(av ? `/${av[1]}/` : `/p/${po[1]}/`);
      if (!img) return new Response("not found", { status: 404 });
      const upstream = await fetch(img, { cf: { cacheTtl: 86400, cacheEverything: true } });
      if (!upstream.ok) return new Response("upstream error", { status: 502 });
      const resp = new Response(upstream.body, {
        headers: {
          "content-type": upstream.headers.get("content-type") || "image/jpeg",
          "cache-control": "public, max-age=86400",
        },
      });
      ctx.waitUntil(cache.put(request, resp.clone()));
      return resp;
    }
    return env.ASSETS.fetch(request);
  },
};
