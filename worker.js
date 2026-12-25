// CHIKA SCENE worker: static assets + official IG image proxy.
// IG CDN signed URLs expire in ~4 days, so avatars/posters are fetched
// server-side from official IG embed pages and cached at the edge.
async function igEmbedImage(path, kind) {
  const res = await fetch("https://www.instagram.com" + path, {
    headers: { "user-agent": "Mozilla/5.0", "accept": "text/html" },
    cf: { cacheTtl: 86400, cacheEverything: true },
  });
  if (!res.ok) return null;
  const html = await res.text();
  if (kind === "avatar") {
    const m = html.match(/profile_pic_url\\?":\\?"(https:[^"]+?)\\?"/);
    if (m) return m[1].replace(/\\\//g, "/").replace(/\\u0026/g, "&");
  }
  const og = html.match(/property="og:image"\s+content="([^"]+)"/) ||
             html.match(/content="([^"]+)"\s+property="og:image"/);
  return og ? og[1].replace(/&amp;/g, "&") : null;
}
export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const av = url.pathname.match(/^\/ig-avatar\/([A-Za-z0-9_.]{1,30})$/);
    const po = url.pathname.match(/^\/ig-poster\/([A-Za-z0-9_-]{5,20})$/);
    if (av || po) {
      const cache = caches.default;
      const hit = await cache.match(request);
      if (hit) return hit;
      const img = av ? await igEmbedImage(`/${av[1]}/embed/`, "avatar")
                     : await igEmbedImage(`/p/${po[1]}/embed/`, "poster");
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
