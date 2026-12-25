async function igOgImage(path) {
  const res = await fetch("https://www.instagram.com" + path, {headers:{"user-agent":"facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)","accept":"text/html"},cf:{cacheTtl:86400,cacheEverything:true}});
  if (!res.ok) return null;
  const html = await res.text();
  const m = html.match(/property="og:image"\s+content="([^"]+)"/) || html.match(/content="([^"]+)"\s+property="og:image"/);
  return m ? m[1].replace(/&amp;/g,"&") : null;
}
export default { async fetch(request, env, ctx) {
  const url = new URL(request.url);
  const dbg = url.pathname.match(/^\/ig-debug\/([A-Za-z0-9_.]{1,30})$/);
  if (dbg) {
    const h = dbg[1];
    const tries = [
      ["embed", `https://www.instagram.com/${h}/embed/`, "Mozilla/5.0"],
      ["embed-captioned", `https://www.instagram.com/${h}/embed/captioned/`, "Mozilla/5.0"],
      ["profile-mozilla", `https://www.instagram.com/${h}/`, "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15"],
      ["api-web-profile", `https://www.instagram.com/api/v1/users/web_profile_info/?username=${h}`, "Mozilla/5.0"],
    ];
    const out = [];
    for (const [name,u,ua] of tries) {
      try {
        const r = await fetch(u,{headers:{"user-agent":ua,"accept":"text/html,application/json","x-ig-app-id":"936619743392459"}});
        const t = await r.text();
        const og = t.match(/og:image[^>]*content="([^"]+)"/);
        const pic = t.match(/profile_pic_url[^"]*":"([^"]+)"/);
        const cdns=[...t.matchAll(/https:\\/\\/scontent[^"\\ ]+/g)].slice(0,5).map(m=>m[0].slice(0,160)); const keys=[...t.matchAll(/profile_pic[^,]{0,80}/g)].slice(0,3).map(m=>m[0]); out.push({name,status:r.status,len:t.length,og:og?og[1].slice(0,120):null,pic:pic?pic[1].slice(0,120):null,cdns,keys});
      } catch(e){ out.push({name,error:String(e)}); }
    }
    return new Response(JSON.stringify({v:3,out}),{headers:{"content-type":"application/json"}});
  }
  const av = url.pathname.match(/^\/ig-avatar\/([A-Za-z0-9_.]{1,30})$/);
  const po = url.pathname.match(/^\/ig-poster\/([A-Za-z0-9_-]{5,20})$/);
  if (av || po) {
    const cache = caches.default; const hit = await cache.match(request); if (hit) return hit;
    const img = await igOgImage(av ? `/${av[1]}/` : `/p/${po[1]}/`);
    if (!img) return new Response("not found",{status:404});
    const upstream = await fetch(img,{cf:{cacheTtl:86400,cacheEverything:true}});
    if (!upstream.ok) return new Response("upstream error",{status:502});
    const resp = new Response(upstream.body,{headers:{"content-type":upstream.headers.get("content-type")||"image/jpeg","cache-control":"public, max-age=86400"}});
    ctx.waitUntil(cache.put(request, resp.clone())); return resp;
  }
  return env.ASSETS.fetch(request);
}};
