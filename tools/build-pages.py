#!/usr/bin/env python3
"""Generate static pages from data embedded in index.html.
Outputs events/<id>/, groups/<slug>/, venues/<id>/, events/, venues/ index,
and sitemap.xml. Run after daily data update: python3 tools/build-pages.py
Homepage interaction stays in index.html; generated pages are SEO/share pages.
"""
import json, re, subprocess, html, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
m = re.search(r"const DATA_UPDATED.*?const VENUES = \[.*?\n\];", src, re.S)
if not m: sys.exit("data block not found")
js = m.group(0) + "\nconsole.log(JSON.stringify({EVENTS,GROUPS,VENUES,DATA_UPDATED}))"
data = json.loads(subprocess.check_output(["node"], input=js, text=True))
EV, GR, VE = data["EVENTS"], data["GROUPS"], data["VENUES"]
vm = re.search(r"const VIDEOS = \[(.*?)\n\];", src, re.S)
VIDEOS = json.loads(subprocess.check_output(["node"], input="const VIDEOS=["+vm.group(1)+"];console.log(JSON.stringify(VIDEOS))", text=True)) if vm else []
MEMBERS_BY_IG = {}
_gd = os.path.join(ROOT, "assets", "groups-data.js")
if os.path.exists(_gd):
    _js = "var window={};" + open(_gd, encoding="utf-8").read() + "\nconsole.log(JSON.stringify({G:window.CHIKA_GROUPS||[],M:window.CHIKA_MEMBERS||[]}))"
    _d = json.loads(subprocess.check_output(["node"], input=_js, text=True))
    _slug2ig = {g.get("slug"): g.get("ig") for g in _d["G"]}
    for _m in _d["M"]:
        MEMBERS_BY_IG.setdefault(_slug2ig.get(_m.get("group")), []).append(_m)
E = lambda s: html.escape(str(s), quote=True)
def slug(g):
    base = (g.get("ig") or g["name"]).lower()
    return re.sub(r"[^a-z0-9]+", "-", base).strip("-") or "group"
CSS = """
:root{--bg:#f6fafc;--paper:#fff;--ink:#21303e;--soft:#5a6d7c;--line:#e2edf2;--sky:#2e8aa5;--sakura:#e26d9c}
*{margin:0;padding:0;box-sizing:border-box}body{font-family:"Noto Sans TC",sans-serif;color:var(--ink);background:var(--bg);line-height:1.7}
.wrap{max-width:860px;margin:0 auto;padding:0 20px 110px}header{position:sticky;top:0;background:rgba(246,250,252,.9);backdrop-filter:blur(12px);border-bottom:1px solid var(--line);z-index:9}
.nav{display:flex;gap:22px;align-items:center;height:62px;max-width:860px;margin:0 auto;padding:0 20px;font-weight:700;font-size:14.5px}
.nav a{color:var(--soft);text-decoration:none}.nav .logo{color:var(--ink);letter-spacing:.12em;font-weight:900;margin-right:auto}
h1{font-family:"Shippori Mincho","Noto Serif TC",serif;font-size:clamp(24px,5vw,36px);line-height:1.35;margin:34px 0 10px}
.meta{color:var(--soft);font-size:15px}.card{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:20px 22px;margin:16px 0}
.card ul{padding-left:1.2em}.card li{margin:4px 0}
.totop{position:fixed;right:18px;bottom:24px;width:44px;height:44px;border-radius:50%;border:1px solid var(--line);background:#fff;color:var(--ink);display:grid;place-items:center;cursor:pointer;padding:0;box-shadow:0 10px 28px -10px rgba(46,110,140,.4);z-index:10;opacity:0;pointer-events:none;transition:opacity .25s ease,transform .18s ease}.totop.show{opacity:1;pointer-events:auto}.totop:active{transform:scale(.94)}@media(max-width:760px){.totop{bottom:84px;right:16px}}
.chip{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:3px 12px;margin:3px 4px 3px 0;font-size:13.5px;background:#fff}
.btn{display:inline-block;background:var(--sakura);color:#fff;font-weight:800;border-radius:999px;padding:11px 26px;text-decoration:none;margin:8px 8px 0 0}
.btn.ghost{background:#fff;color:var(--ink);border:1.5px solid var(--line)}table{width:100%;border-collapse:collapse}td{padding:8px 6px;border-bottom:1px solid var(--line);vertical-align:top}
img.poster{width:100%;border-radius:18px;margin:16px 0}.list a{display:block;background:#fff;border:1px solid var(--line);border-radius:16px;padding:16px 20px;margin:10px 0;color:var(--ink);text-decoration:none}
.mobilenav{display:none}@media(max-width:760px){.nav a:not(.logo){display:none}.mobilenav{display:flex;position:fixed;left:0;right:0;bottom:0;background:rgba(255,255,255,.95);border-top:1px solid var(--line);z-index:9}
.mobilenav a{flex:1;text-align:center;padding:12px 0 16px;font-size:13px;font-weight:700;color:var(--soft);text-decoration:none}}
footer{color:var(--soft);font-size:13px;margin-top:36px}
.vid{aspect-ratio:16/9;border-radius:18px;overflow:hidden;background:#000;margin:14px 0}.vid iframe{width:100%;height:100%;border:0;display:block}
.vid-badge{display:inline-block;background:var(--ink);color:#fff;border-radius:999px;padding:2px 12px;font-size:12.5px;font-weight:800;margin-right:8px}

.ggrid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:18px}
/* 團卡方案 C（CEO 2026-12-18）：粉彩漸層底（全卡同一漸層）＋hover 動效，主按鈕粉藍漸層 */
.gcard{border:1px solid rgba(33,48,62,.06);background:linear-gradient(140deg,#fde8f1,#e3f0fb 55%,#e2f5ee);border-radius:22px;padding:22px;display:flex;flex-direction:column;gap:6px;box-shadow:0 2px 10px rgba(46,138,165,.07);transition:transform .28s cubic-bezier(.22,1,.36,1),box-shadow .28s ease,background .28s ease;will-change:transform}
@media(hover:hover) and (pointer:fine){.gcard:hover{transform:translateY(-6px);box-shadow:0 16px 34px rgba(226,109,156,.20),0 6px 16px rgba(46,138,165,.16);background:linear-gradient(140deg,#fbdce9,#d3e7f8 55%,#d2f0e2)}.gcard:hover .gava{transform:scale(1.06) rotate(-3deg)}.oshibtn:hover{filter:brightness(1.06)}.g-view:hover{background:#c9e2f4}}
@media(prefers-reduced-motion:reduce){.gcard,.gava,.oshibtn,.g-view{transition:none}.gcard:hover{transform:none}}
.gava{width:56px;height:56px;border-radius:50%;background:var(--gc,var(--bg));display:grid;place-items:center;font-weight:900;font-size:20px;position:relative;overflow:hidden;color:#fff;transition:transform .28s cubic-bezier(.22,1,.36,1)}
.gava img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.gcard h3{font-size:17px;line-height:1.4}.g-jp{color:var(--soft);font-size:13px}.g-ig{font-size:13.5px;font-weight:700}.g-ig a{color:#b04a7d;text-decoration:underline}
.g-tags span{display:inline-block;border-radius:999px;padding:4px 13px;margin:2px 4px 2px 0;font-size:12.5px;background:rgba(255,255,255,.65)}
.g-next{color:var(--soft);font-size:13.5px;flex:1}
.g-foot{display:flex;gap:7px;margin-top:10px;flex-wrap:nowrap}
.oshibtn{flex:1 1 auto;min-width:0;white-space:nowrap;padding:10px 4px;border-radius:999px;border:1px solid transparent;background:linear-gradient(135deg,#e26d9c,#2e8aa5);color:#fff;font-weight:900;font-size:13px;cursor:pointer;font-family:inherit;transition:filter .2s ease}
.oshibtn.on{background:linear-gradient(120deg,#d14d82,#ef8fb6);color:#fff;border-color:transparent}
.g-view{flex:none;white-space:nowrap;padding:10px 10px;border-radius:999px;border:1px solid transparent;background:#d9eaf6;font-weight:800;font-size:13px;color:#2b5a78;text-decoration:none;transition:background .2s ease}
.fchip{padding:9px 18px;border-radius:999px;border:1.5px solid #f0c9da;background:linear-gradient(140deg,#fde8f1,#e3f0fb 60%,#e2f5ee);color:#7a4460;font-weight:800;cursor:pointer;font-family:inherit;font-size:14.5px;margin:0;transition:filter .2s ease,box-shadow .2s ease}
.fchip:hover{filter:brightness(1.03)}
.fchip.on{background:linear-gradient(135deg,#e26d9c,#2e8aa5);border-color:transparent;color:#fff;box-shadow:0 6px 16px rgba(226,109,156,.28)}
@media(max-width:760px){.ggrid{grid-template-columns:1fr}}
.nav .logo{display:flex;align-items:center;gap:11px}.logo-mark{width:34px;height:34px;border-radius:50%;flex:none;position:relative;background:conic-gradient(from 210deg,#7fc8db,#f2a3c0,#8fd3bd,#7fc8db);box-shadow:0 8px 24px -12px rgba(46,110,140,.25)}.logo-mark::after{content:"✦";position:absolute;inset:0;display:grid;place-items:center;color:#fff;font-size:15px}.logo small{display:block;font-size:9px;letter-spacing:.2em;white-space:nowrap;color:#93a7b5;font-weight:700}
.ig-embed{min-height:120px;display:flex;justify-content:center;margin:14px 0}.ig-embed .instagram-media{max-width:540px!important;width:100%!important;margin:0 auto!important}
/* 成員名單（CEO 2026-12-18）：直接嵌入成員 IG 官方頁面，不自製卡片包裝，只留姓名標示 */
.mem-name{font-weight:900;font-size:17px;margin:22px 0 6px}
.mem-ig{margin:0 0 10px}.mem-ig .instagram-media{max-width:540px!important;width:100%!important;margin:0 auto!important}
"""
def page(path, title, desc, body, og_type="website", extra="", logo=True):
    url = f"https://chikascene.com{path}"
    doc = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)} — CHIKA SCENE</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{E(title)} — CHIKA SCENE"><meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}">
<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra}</head><body>
<header><div class="nav">{'<a class="logo" href="/"><span class="logo-mark"></span><span>CHIKA SCENE<small>HONG KONG CHIKA IDOL</small></span></a>' if logo else '<a class="logo" href="/">CHIKA SCENE</a>'}<a href="/events/">演出</a><a href="/groups/">團體</a><a href="/support/">應援</a><a href="/#oshi">我推</a><a href="/venues/">場地</a><a href="/#help">支援</a></div></header>
<main class="wrap">{body}
<footer>本站只作編輯整理並連結主辦方表單／IG，不經手付款與報名內容。最後核實於 {E(data['DATA_UPDATED'])}，以主辦方最新公布為準。</footer></main>
<nav class="mobilenav"><a href="/">主頁</a><a href="/events/">演出</a><a href="/groups/">團體</a><a href="/support/">應援</a><a href="/#help">支援</a></nav>
<button class="totop" type="button" aria-label="回到頂部" onclick="window.scrollTo({{top:0,behavior:'smooth'}})"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5"/><path d="m5 12 7-7 7 7"/></svg></button><script>(function(){{var b=document.querySelector(".totop");if(!b)return;function f(){{b.classList.toggle("show",window.scrollY>400)}}window.addEventListener("scroll",f,{{passive:true}});f()}})();</script></body></html>"""
    out = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    return path

urls = ["/", "/events/", "/groups/", "/venues/", "/support/"]
# event pages
for ev in EV:
    past_note = ""
    tickets = "".join(f"<tr><td><b>{E(t['name'])}</b></td><td>${E(t['price'])}</td><td>{E(t.get('desc',''))}</td></tr>" for t in ev.get("tickets", []))
    lineup = "".join(f'<span class="chip">{E(n)}</span>' for n in ev["lineup"])
    notes = "".join(f"<li>{E(n)}</li>" for n in ev.get("notes", []))
    book = f'<a class="btn" href="{E(ev["bookUrl"])}" target="_blank" rel="noopener">{E(ev["bookLabel"] or "預約")}</a>' if ev.get("bookUrl") else ""
    # 海報不存站上：嵌主辦方官方 IG 帖文；無帖文連結用設計佔位加來源標註
    src_url = ev.get("sourceUrl","")
    if re.match(r"^https://www\.instagram\.com/(p|reel)/[A-Za-z0-9_-]+/?$", src_url):
        poster = f'''<div class="ig-embed" data-ig-embed><blockquote class="instagram-media" data-instgrm-permalink="{E(src_url)}" data-instgrm-version="14"><a href="{E(src_url)}" target="_blank" rel="noopener">在 Instagram 查看主辦方官方帖文海報</a></blockquote></div><p class="meta">海報由主辦方官方 Instagram 帖文嵌入即時載入，本站不儲存海報圖檔。</p><script>(function(){{var box=document.querySelector("[data-ig-embed]");if(!box)return;function load(){{if(window.instgrm&&window.instgrm.Embeds){{window.instgrm.Embeds.process();return;}}var s=document.createElement("script");s.async=true;s.src="https://www.instagram.com/embed.js";s.onload=function(){{if(window.instgrm&&window.instgrm.Embeds)window.instgrm.Embeds.process();}};document.body.appendChild(s);}}if("IntersectionObserver" in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{io.disconnect();load();}}}});}},{{rootMargin:"600px 0px"}});io.observe(box);}}else{{load();}}}})();</script>'''
    else:
        poster = f'<div class="card" style="text-align:center;font-weight:900;font-size:24px;line-height:1.5">{E(ev.get("thumbText","")).replace(chr(10),"<br>")}</div><p class="meta">官方帖文連結待核實，海報不作站內儲存；來源：{E(ev.get("sourceName","主辦方公布"))}</p>'
    ld = {"@context":"https://schema.org","@type":"Event","name":ev["title"],
          "startDate":f'{ev["date"]}T{ev["start"]}:00+08:00',
          "location":{"@type":"Place","name":ev["venue"]},
          "organizer":{"@type":"Organization","name":ev["organizer"]},
          "offers":{"@type":"Offer","price":ev["priceFrom"],"priceCurrency":"HKD"}}
    body = f"""<h1>{E(ev['title'])}</h1>
<p class="meta">{E(ev['date'])} · {E(ev['open'])} 開場 · {E(ev['start'])} 開演<br>
📍 {E(ev['venue'])}（{E(ev['venueNote'])}）<br>主辦 {E(ev['organizer'])} · 票價由 ${E(ev['priceFrom'])} 起，另加 1 Drink ${E(ev['drink'])}</p>
{poster}
<div class="card"><h2>陣容</h2>{lineup}</div>
<div class="card"><h2>票種</h2><table>{tickets}</table></div>
{'<div class="card"><h2>備註</h2><ul>'+notes+'</ul></div>' if notes else ''}
{book}<a class="btn ghost" href="/#events">返回演出列表</a>
<p class="meta">來源：<a href="{E(ev.get('sourceUrl',''))}" target="_blank" rel="noopener">{E(ev.get('sourceName','主辦方公布'))}</a> · 核實於 {E(ev.get('verifiedAt', data['DATA_UPDATED']))}</p>"""
    desc = f"{ev['date']} {ev['venue']}，{ev['open']} 開場。陣容：{'、'.join(ev['lineup'][:4])}。票價由 ${ev['priceFrom']} 起。"
    urls.append(page(f"/events/{ev['id']}/", ev["title"], desc, body, "event",
                     f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'))
# group pages (members stay one level under group: listed here, no separate member pages)
for g in GR:
    s = slug(g)
    shows = [ev for ev in EV if any(g["name"].split()[0].lower() in n.lower() or n.lower() in g["name"].lower() for n in ev["lineup"])]
    show_list = "".join(f'<a href="/events/{ev["id"]}/">{E(ev["date"])} · {E(ev["title"])}</a>' for ev in shows)
    ig = f'<a class="btn" href="https://www.instagram.com/{E(g["ig"])}/" target="_blank" rel="noopener">官方 Instagram</a>' if g.get("ig") else ""
    vids = [v for v in VIDEOS if v.get("group")==g["name"] and v.get("type")=="youtube"]
    vid_html = ""
    if vids:
        items = "".join(f'<p><span class="vid-badge">官方影片</span><b>{E(v["title"])}</b> · <a href="{E(v["official"])}" target="_blank" rel="noopener">前往官方頻道 →</a></p><div class="vid"><iframe src="https://www.youtube-nocookie.com/embed/{E(v["id"])}?rel=0" title="{E(g["name"])} {E(v["title"])}" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>' for v in vids)
        vid_html = f'<div class="card"><h2>官方影片</h2>{items}</div>'
    ig_html = ""
    if g.get("ig"):
        ig_url = f'https://www.instagram.com/{E(g["ig"])}/'
        ig_html = f'''<div class="card"><h2>Instagram 最新帖文</h2><p class="meta">@{E(g["ig"])} · 官方 Instagram 嵌入</p><div class="ig-embed" data-ig-embed><blockquote class="instagram-media" data-instgrm-permalink="{ig_url}" data-instgrm-version="14"><a href="{ig_url}" target="_blank" rel="noopener">在 Instagram 查看 @{E(g["ig"])}</a></blockquote></div></div>
<script>(function(){{var box=document.querySelector('[data-ig-embed]');if(!box)return;function load(){{if(window.instgrm&&window.instgrm.Embeds){{window.instgrm.Embeds.process();return;}}var s=document.createElement('script');s.async=true;s.src='https://www.instagram.com/embed.js';s.onload=function(){{if(window.instgrm&&window.instgrm.Embeds)window.instgrm.Embeds.process();}};document.body.appendChild(s);}}if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{io.disconnect();load();}}}});}},{{rootMargin:'600px 0px'}});io.observe(box);}}else{{load();}}}})();</script>'''
    _mem = MEMBERS_BY_IG.get(g.get("ig"), [])
    members_html = ""
    if _mem:
        # CEO 2026-12-18：直接嵌入成員 IG 官方頁面本身，不自製卡片包裝，只留姓名標示；無 IG 只留姓名
        _items = "".join(
            f'<p class="mem-name">{E(m.get("name",""))}</p>'
            + (f'<div class="mem-ig" data-mem-ig><blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/{E(m["ig"])}/" data-instgrm-version="14"><a href="https://www.instagram.com/{E(m["ig"])}/" target="_blank" rel="noopener">@{E(m["ig"])}</a></blockquote></div>' if m.get("ig") else "")
            for m in _mem)
        _script = ""
        if any(m.get("ig") for m in _mem):
            _script = """<script>(function(){var boxes=document.querySelectorAll('[data-mem-ig]');if(!boxes.length)return;function process(){if(window.instgrm&&window.instgrm.Embeds)window.instgrm.Embeds.process();}function ensure(){if(window.instgrm&&window.instgrm.Embeds){process();return;}if(window.__igEmbedLoading)return;window.__igEmbedLoading=true;var s=document.createElement('script');s.async=true;s.src='https://www.instagram.com/embed.js';s.onload=process;document.body.appendChild(s);}if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){io.unobserve(e.target);ensure();}});},{rootMargin:'600px 0px'});boxes.forEach(function(b){io.observe(b);});}else{ensure();}})();</script>"""
        members_html = f'<h2 style="margin-top:28px">成員名單</h2><p class="meta">已核實 {len(_mem)} 位成員，成員 Instagram 官方頁面直接嵌入。</p>' + _items + _script
    _ava = f'<div class="gava" style="--gc:{E(g.get("color","#e2edf2"))};width:72px;height:72px;margin-top:28px">{E(g.get("initial",""))}' + (f'<img src="{E(g["avatar"])}" alt="{E(g["name"])} 頭像" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if g.get("avatar") else "") + '</div>'
    body = f"""{_ava}<h1>{E(g['name'])}</h1><p class="meta">{E(g.get('jp',''))}</p>
<div class="card"><p>{E(g.get('note',''))}</p><p>{''.join(f'<span class="chip">{E(t)}</span>' for t in g.get('tags',[]))}</p>{ig}
<a class="btn ghost" href="/groups/">返回團體檔案</a></div>
{members_html}
{vid_html}
{ig_html}
{'<h2>相關演出</h2><div class="list">'+show_list+'</div>' if shows else ''}"""
    urls.append(page(f"/groups/{s}/", g["name"], g.get("note") or f"{g['name']} 香港地下偶像團體檔案。", body))
# venue pages
for v in VE:
    shows = [ev for ev in EV if v["name"].split()[0].lower() in ev["venue"].lower()]
    show_list = "".join(f'<a href="/events/{ev["id"]}/">{E(ev["date"])} · {E(ev["title"])}</a>' for ev in shows)
    body = f"""<h1>{E(v['name'])}</h1><p class="meta">{E(v['area'])}</p>
<div class="card"><p>{E(v['desc'])}</p><p>{''.join(f'<span class="chip">{E(t)}</span>' for t in v.get('meta',[]))}</p>
<a class="btn ghost" href="/venues/">返回場地列表</a></div>
{'<h2>在此舉行的演出</h2><div class="list">'+show_list+'</div>' if shows else ''}"""
    urls.append(page(f"/venues/{v['id']}/", v["name"], v["desc"], body))

# 演出列表頁與首頁活動卡同格式（CEO 2026-12-18）；只套用 /events/，其他生成頁不變
EVENTS_CSS = """/* 演出列表頁：與首頁活動卡同格式（CSS 取自 index.html 首頁原樣，只套用 /events/） */
:root{--ink-soft:#5a6d7c;--ink-faint:#93a7b5;--sky:#7fc8db;--sky-deep:#2e8aa5;--sakura:#f2a3c0;--sakura-deep:#e26d9c;--mint:#8fd3bd;--cream:#fdf6ec;--shadow:0 18px 45px -18px rgba(46,110,140,.28);--shadow-sm:0 8px 24px -12px rgba(46,110,140,.25);--radius:22px}
.wrap{max-width:1180px}.nav{max-width:1180px;height:66px}
.nav .logo{display:flex;align-items:center;gap:11px;font-weight:900;letter-spacing:.14em;font-size:17px;color:var(--ink)}
.logo-mark{width:34px;height:34px;border-radius:50%;flex:none;position:relative;background:conic-gradient(from 210deg,var(--sky),var(--sakura),var(--mint),var(--sky));box-shadow:var(--shadow-sm)}
.logo-mark::after{content:"✦";position:absolute;inset:0;display:grid;place-items:center;color:#fff;font-size:15px}
.logo small{display:block;font-size:9px;letter-spacing:.2em;white-space:nowrap;color:var(--ink-faint);font-weight:700}
.btn{display:inline-flex;align-items:center;gap:8px;font-weight:900;font-size:14.5px;padding:12px 24px;border-radius:999px;transition:transform .18s,box-shadow .18s,background .18s;white-space:nowrap;margin:0}
.btn:active{transform:scale(.97)}
.btn-sakura{background:linear-gradient(120deg,var(--sakura-deep),#ef8fb6);color:#fff;box-shadow:0 12px 26px -10px rgba(226,109,156,.6)}
.btn-sakura:hover{transform:translateY(-2px)}
.btn-ghost{background:var(--paper);border:1px solid var(--line);color:var(--ink)}
.btn-ghost:hover{border-color:var(--sky);transform:translateY(-1px)}
.btn-closed{background:#e9e4e8;color:var(--ink-faint);cursor:not-allowed;box-shadow:none}
.book-note{font-size:11.5px;color:var(--ink-faint);text-align:center;margin-top:6px}
.event{display:grid;grid-template-columns:96px 150px 1fr auto;gap:24px;align-items:center;background:var(--paper);border:1px solid var(--line);border-radius:var(--radius);padding:22px 26px;margin-bottom:16px;box-shadow:var(--shadow-sm);transition:transform .22s,box-shadow .22s,border-color .22s;position:relative;overflow:hidden}
.event::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:linear-gradient(180deg,var(--sky),var(--sakura));opacity:0;transition:opacity .22s}
.event:hover{transform:translateY(-3px);box-shadow:var(--shadow);border-color:#cfe6ef}
.event:hover::before{opacity:1}
.event.past{opacity:.62;filter:saturate(.55)}
.dateblock{text-align:center;border-right:1px solid var(--line);padding-right:22px}
.dateblock .dow{font-family:"Shippori Mincho",serif;font-size:15px;color:var(--sakura-deep);font-weight:800;letter-spacing:.2em}
.dateblock .day{font-family:"Shippori Mincho",serif;font-size:46px;font-weight:800;line-height:1.05}
.dateblock .ym{font-size:12px;color:var(--ink-faint);font-weight:700;letter-spacing:.12em}
.thumb{height:200px;border-radius:16px;position:relative;overflow:hidden;display:flex;align-items:flex-end;padding:14px}
.thumb img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.thumb span{font-family:"Shippori Mincho",serif;font-weight:800;color:rgba(255,255,255,.96);font-size:19px;line-height:1.3;text-shadow:0 2px 14px rgba(33,48,62,.35);position:relative;z-index:2}
.thumb::after{content:"✦";position:absolute;top:10px;right:13px;color:rgba(255,255,255,.85);font-size:15px}
.t-sky{background:linear-gradient(150deg,#8fd0e4,#4d9dbd 60%,#357d9c)}
.t-sakura{background:linear-gradient(150deg,#f6c3d7,#ec8fb4 60%,#d96b97)}
.t-mint{background:linear-gradient(150deg,#b5e4d2,#6fc3a5 60%,#4a9d80)}
.t-night{background:linear-gradient(150deg,#5d7d99,#33506b 60%,#21384f)}
.t-cream{background:linear-gradient(150deg,#f3dfba,#e0b96e 60%,#c29442)}
.ev-main{min-width:0}
.ev-top{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:7px}
.pill{font-size:11px;font-weight:900;letter-spacing:.08em;padding:5px 11px;border-radius:999px}
.pill-hot{background:#fdeef4;color:var(--sakura-deep)}
.pill-open{background:#e7f6f0;color:#2c8a68}
.pill-mail{background:#eef4fb;color:var(--sky-deep)}
.pill-past{background:#eef1f4;color:var(--ink-faint)}
.pill-deadline{background:var(--cream);color:#a07c2c;box-shadow:inset 0 0 0 1px #f0e2c8}
.pill-deadline.urgent{background:var(--sakura-deep);color:#fff;box-shadow:none}
.ev-main h3{font-size:21px;font-weight:900;line-height:1.4;overflow-wrap:anywhere}
.ev-meta{display:flex;flex-wrap:wrap;gap:6px 20px;margin-top:9px;font-size:13.5px;color:var(--ink-soft);font-weight:500}
.ev-meta b{color:var(--ink)}
.ev-meta .verified{font-size:12px;color:var(--ink-faint);font-weight:700;letter-spacing:.04em}
.ev-meta .verified.stale{color:#a07c2c;background:var(--cream);border-radius:999px;padding:2px 9px;box-shadow:inset 0 0 0 1px #f0e2c8}
.lineup{display:flex;flex-wrap:wrap;gap:7px;margin-top:13px}
.lchip{font-size:12.5px;font-weight:700;background:var(--bg);border:1px solid var(--line);padding:5px 12px;border-radius:999px;color:var(--ink-soft)}
.ev-side{text-align:right;display:flex;flex-direction:column;align-items:flex-end;gap:12px}
.price{font-size:12px;color:var(--ink-faint);font-weight:700;letter-spacing:.06em}
.price b{font-family:"Shippori Mincho",serif;font-size:27px;color:var(--ink);font-weight:800}
.price .drink{display:block;margin-top:2px}
.ev-btns{display:flex;gap:9px}
@media(max-width:1020px){.event{grid-template-columns:82px 96px minmax(0,1fr);grid-template-rows:auto auto}.thumb{height:128px;padding:10px}.thumb span{font-size:15px}.ev-side{grid-column:3;flex-direction:row;align-items:center;justify-content:space-between;text-align:left}.dateblock{grid-row:span 2}}
@media(max-width:640px){.nav{gap:12px}.nav .logo{font-size:15px;letter-spacing:.08em}.logo small{letter-spacing:.12em}.event{grid-template-columns:86px minmax(0,1fr);grid-template-areas:'date thumb' 'main main' 'side side';padding:16px;gap:12px 14px;align-items:start}.dateblock{grid-area:date}.thumb{grid-area:thumb}.ev-main{grid-area:main}.ev-side{grid-area:side}.ev-side{grid-column:1/-1;flex-direction:column;align-items:stretch;gap:10px;width:100%}.price{white-space:nowrap}.price .drink{display:inline;margin-left:6px}.ev-btns{flex-wrap:wrap}.ev-btns .btn{flex:1;text-align:center}.ev-btns .btn{white-space:nowrap;padding:11px 17px}.thumb{height:118px;border-radius:12px;padding:8px}.thumb span{font-size:13px}.dateblock{padding-right:8px;white-space:nowrap}.dateblock .day{font-size:32px}.dateblock .ym{font-size:10.5px;letter-spacing:.04em}.ev-main h3{font-size:18px}}
@media(max-width:640px){.event{grid-template-columns:minmax(0,1fr) 92px;grid-template-areas:'date thumb' 'title thumb' 'top thumb' 'meta meta' 'lineup lineup' 'side side';column-gap:16px;row-gap:0;padding:18px 16px 16px;align-items:start;border-radius:20px}.event .dateblock{grid-area:date;display:flex;align-items:baseline;gap:8px;border-right:0;padding:0;text-align:left;white-space:nowrap}.event .dateblock .dow{font-size:12px;letter-spacing:.1em}.event .dateblock .day{font-size:34px;line-height:1}.event .dateblock .ym{font-size:11px;letter-spacing:0}.thumb{grid-area:thumb;height:auto;min-height:0;padding:0;display:block;justify-self:end;width:92px;border-radius:12px;box-shadow:0 8px 20px -8px rgba(33,48,62,.45)}.thumb img{position:static;width:100%;height:auto;display:block}.thumb span{position:absolute;left:8px;bottom:8px;font-size:12px}.thumb:not(:has(img)){min-height:116px;padding:10px}.event .ev-main{display:contents}.event .ev-main h3{grid-area:title;font-size:17.5px;line-height:1.45;margin-top:4px}.event .ev-top{grid-area:top;gap:6px;margin:8px 0 0;align-self:start}.event .pill{font-size:10.5px;padding:4px 10px}.event .ev-meta{grid-area:meta;font-size:12.5px;gap:4px 14px;line-height:1.6;margin-top:12px;padding-top:12px;border-top:1px dashed var(--line)}.event .lineup{grid-area:lineup;gap:6px;margin-top:10px}.event .lchip{font-size:11.5px;padding:4px 10px}.event .ev-side{grid-area:side;margin-top:14px}.event .price b{font-size:23px}.event .ev-btns{gap:8px}.event .ev-btns .btn{padding:11px 8px;font-size:13.5px;justify-content:center}}
"""
_pm = re.search(r"const POSTERS = new Set\(\[(.*?)\]\)", src)
POSTERS = set(re.findall(r'"([^"]+)"', _pm.group(1))) if _pm else set()
def event_card(ev):
    import datetime as _dt
    d = _dt.date.fromisoformat(ev["date"]); today_d = _dt.date.today()
    past = d < today_d
    dow = ["日","月","火","水","木","金","土"][(d.weekday()+1)%7]
    dow_zh = ["日","一","二","三","四","五","六"][(d.weekday()+1)%7]
    verified = ev.get("verifiedAt") or data["DATA_UPDATED"]
    v_age = (today_d - _dt.date.fromisoformat(verified)).days
    v_stale = (not past) and v_age >= 3
    # status pill（同首頁 statusPill：標籤截止日已過改「預約開放中」）
    st_text, st_cls = ev["status"]["text"], ev["status"]["cls"]
    _m = re.search(r"至\s*(\d+)/(\d+)", st_text)
    if _m and not past:
        _ts = _dt.datetime(d.year, int(_m.group(1)), int(_m.group(2)), 23, 59)
        if _ts > _dt.datetime(d.year, d.month, d.day, 23, 59, 59):
            _ts = _ts.replace(year=d.year-1)
        if _ts <= _dt.datetime.now():
            st_text, st_cls = "預約開放中", "pill-open"
    # deadline pill（同首頁 deadlineInfo：由票種 desc 推算最近未過截止）
    dl_pill = ""
    if not past:
        _now = _dt.datetime.now(); _best = None
        for _t in ev.get("tickets", []):
            _dm = re.search(r"(\d+)\s*月\s*(\d+)\s*日\s*(\d{1,2}):(\d{2})\s*(?:截止|前)", _t.get("desc",""))
            if not _dm: continue
            _ts = _dt.datetime(d.year, int(_dm.group(1)), int(_dm.group(2)), int(_dm.group(3)), int(_dm.group(4)))
            if _ts > _dt.datetime(d.year, d.month, d.day, 23, 59, 59):
                _ts = _ts.replace(year=d.year-1)
            if _ts <= _now: continue
            if _best is None or _ts < _best[0]: _best = (_ts, [_t["name"]])
            elif _ts == _best[0]: _best[1].append(_t["name"])
        if _best:
            _ts, _names = _best
            _label = "早鳥" if any(re.search(r"早鳥|early\s*bird", n, re.I) for n in _names) else "VIP" if any("vip" in n.lower() for n in _names) else "預售"
            _diff = (_ts - _now).total_seconds()
            if _diff >= 48*3600: _remain = f"剩 {int(_diff//86400)} 日 {int(_diff%86400//3600)} 小時"
            elif _diff >= 3600: _remain = f"剩 {int(_diff//3600)} 小時 {int(_diff%3600//60)} 分"
            else: _remain = f"剩 {max(1, -(-int(_diff)//60))} 分鐘"
            dl_pill = f'<span class="pill pill-deadline{" urgent" if _diff <= 24*3600 else ""}">{E(_label)}截止倒數：{_remain}（{_ts.month}/{_ts.day} {_ts:%H:%M}）</span>'
    thumb = (f'<div class="thumb"><img src="/assets/events/{E(ev["id"])}.jpg" alt="{E(ev["title"])} 宣傳海報" loading="lazy"></div>'
             if ev["id"] in POSTERS else
             f'<div class="thumb"><img src="{E(ev["posterImg"])}" alt="{E(ev["title"])} 宣傳海報" loading="lazy" onerror="this.remove()"></div>'
             if ev.get("posterImg") else
             f'<div class="thumb {E(ev.get("thumb",""))}"><span>{E(ev.get("thumbText","")).replace(chr(10),"<br>")}</span></div>')
    lineup = "".join(f'<span class="lchip">{E(n)}</span>' for n in ev["lineup"])
    book = ""
    if ev.get("bookUrl") and not past:
        _dl = ev.get("bookDeadline","")
        if _dl and _dt.datetime.fromisoformat(_dl).replace(tzinfo=None) <= _dt.datetime.now():
            book = '<span class="btn btn-closed" aria-disabled="true">預約已截止</span>'
        else:
            _type = ev.get("bookType") or ("ig" if "instagram.com" in ev["bookUrl"] else "form")
            _cls = "btn-sakura" if _type == "form" else "btn-ghost"
            _note = "" if _type == "form" else '<div class="book-note">將前往主辦方頁面完成報名</div>'
            book = f'<span><a class="btn {_cls}" href="{E(ev["bookUrl"])}" target="_blank" rel="noopener">{E(ev["bookLabel"])}</a>{_note}</span>'
    return f"""<article class="event{' past' if past else ''}">
<div class="dateblock"><div class="dow">{dow}曜日</div><div class="day">{d.day}</div><div class="ym">{d.year}.{d.month:02d}（週{dow_zh}）</div></div>
{thumb}
<div class="ev-main"><div class="ev-top"><span class="pill {E(st_cls)}">{E(st_text)}</span>{dl_pill}<span class="pill {'pill-open' if ev.get('venuePublic') else 'pill-mail'}">{'場地公開' if ev.get('venuePublic') else '地址電郵通知'}</span></div>
<h3>{E(ev['title'])}</h3>
<div class="ev-meta"><span>🕐 <b>{E(ev['open'])}</b> 開場 · <b>{E(ev['start'])}</b> 開演</span><span>📍 <b>{E(ev['venue'])}</b></span><span>主辦 {E(ev['organizer'])}</span><span class="verified{' stale' if v_stale else ''}" title="本場資料最後核實日期 {E(verified)}">核實於 {E(verified[5:])}{' · '+str(v_age)+' 日未更新' if v_stale else ''}</span></div>
<div class="lineup">{lineup}</div></div>
<div class="ev-side"><div class="price">票價由<b> ${E(ev['priceFrom'])}</b> 起<span class="drink">另加 1 Drink ${E(ev['drink'])}</span></div>
<div class="ev-btns"><a class="btn btn-ghost" href="/events/{E(ev['id'])}/">詳情</a><a class="btn btn-ghost" href="/events/{E(ev['id'])}/">獨立頁</a>{book}</div></div>
</article>"""

POSTER_LB = '<style>.thumb:has(img){cursor:zoom-in}.poster-lb{position:fixed;inset:0;z-index:200;background:rgba(10,14,20,.88);display:none;align-items:center;justify-content:center;padding:20px}.poster-lb.open{display:flex}.poster-lb figure{position:relative;margin:0;line-height:0}.poster-lb img{display:block;max-width:calc(100vw - 40px);max-height:calc(100vh - 40px);object-fit:contain;border-radius:12px;box-shadow:0 24px 60px rgba(0,0,0,.5)}.poster-lb-x{position:absolute;top:10px;right:10px;z-index:1;width:44px;height:44px;border:0;border-radius:50%;background:rgba(255,255,255,.92);color:#21303e;font-size:22px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}</style><div class="poster-lb" id="posterLb" role="dialog" aria-label="海報放大"><figure><img alt="宣傳海報放大"><button class="poster-lb-x" type="button" aria-label="關閉">✕</button></figure></div><script>(function(){var lb=document.getElementById("posterLb");if(!lb)return;var img=lb.querySelector("img");function close(){lb.classList.remove("open");document.body.style.overflow=""}document.addEventListener("click",function(e){var t=e.target.closest(".thumb img");if(t){e.preventDefault();e.stopPropagation();img.src=t.currentSrc||t.src;img.alt=t.alt||"";lb.classList.add("open");document.body.style.overflow="hidden"}});lb.addEventListener("click",function(e){if(e.target===lb||e.target.closest(".poster-lb-x"))close()});document.addEventListener("keydown",function(e){if(e.key==="Escape")close()})})();</script>'
# index pages
import datetime
today = datetime.date.today().isoformat()
ev_sorted = sorted([e for e in EV if e["date"]>=today], key=lambda x:(x["date"],x["start"])) + sorted([e for e in EV if e["date"]<today], key=lambda x:x["date"], reverse=True)
ev_list = "".join(event_card(ev) for ev in ev_sorted)
page("/events/", "演出列表", "香港地下偶像演出列表：日期、陣容、票價、場地。", f"<h1>演出</h1>{ev_list}{POSTER_LB}", extra=f"<style>{EVENTS_CSS}</style>", logo=True)
ve_list = "".join(f'<a href="/venues/{v["id"]}/">{E(v["name"])}<br><span class="meta">{E(v["area"])}</span></a>' for v in VE)
page("/venues/", "場地列表", "香港地下偶像演出場地。", f"<h1>場地</h1><div class='list'>{ve_list}</div>")
def next_show(g):
    key = g["name"].split()[0].lower()
    evs = [ev for ev in EV if ev["date"] >= today and any(key in n.lower() or n.lower() in g["name"].lower() for n in ev["lineup"])]
    evs.sort(key=lambda x: (x["date"], x["start"]))
    return evs[0] if evs else None
def group_card(g):
    nx = next_show(g)
    search = E((g["name"]+" "+g.get("jp","")+" "+(g.get("ig") or "")).lower())
    ava = f'<div class="gava">{E(g.get("initial",""))}' + (f'<img src="{E(g["avatar"])}" alt="{E(g["name"])} 頭像" loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">' if g.get("avatar") else "") + '</div>'
    ig = f'<div class="g-ig"><a href="https://www.instagram.com/{E(g["ig"])}/" target="_blank" rel="noopener">@{E(g["ig"])}</a></div>' if g.get("ig") else '<div class="g-ig">IG 待核實</div>'
    tags = "".join(f"<span>{E(t)}</span>" for t in g.get("tags", []))
    nxt = f'下一場 <b>{E(nx["date"][5:].replace("-","/"))} {E(nx["start"])}</b><br>{E(nx["title"])}' if nx else E(g.get("note",""))
    shows_btn = f'<a class="g-view" href="/events/{E(nx["id"])}/">場次</a>' if nx else ""
    return (f'<article class="gcard" style="--gc:{E(g.get("color","#e2edf2"))}" data-search="{search}" data-name="{E(g["name"])}" data-soon="{"1" if nx else ""}" data-cat="{"dance" if "翻唱舞團" in g.get("tags",[]) else "idol"}">'
            f'{ava}<h3>{E(g["name"])}</h3><div class="g-jp">{E(g.get("jp",""))}</div>{ig}'
            f'<div class="g-tags">{tags}</div><p class="g-next">{nxt}</p>'
            f'<div class="g-foot"><button class="oshibtn" data-oshi="{E(g["name"])}">♡ 加入推し</button>{shows_btn}'
            f'<a class="g-view" href="/groups/{slug(g)}/">獨立頁</a></div></article>')
gr_list = "".join(group_card(g) for g in GR)
gr_search = """<input id="gsearch" type="search" placeholder="搜尋團體…" autocomplete="off" style="width:100%;padding:12px 16px;border:1.5px solid var(--line);border-radius:999px;font-size:15px;margin:8px 0 12px;background:#fff;color:var(--ink)">
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:6px"><button class="fchip on" data-gfilter="all">全部</button><button class="fchip" data-gfilter="oshi">我的推し</button><button class="fchip" data-gfilter="idol">Idols</button><button class="fchip" data-gfilter="dance">翻唱舞團</button><button class="fchip" data-gfilter="soon">近期有演出</button></div><p class="meta" id="gcount" style="margin-top:10px"></p><div id="gempty" class="card" style="display:none;text-align:center">這個條件下暫時沒有團體，換個篩選或搜尋試試。</div>"""
# script 必須在團卡 DOM 之後，否則 data-oshi 按鈕綁不到事件（CEO 2026-12-18 回報按鈕沒反應）
gr_script = """<script>
var oshi=new Set(JSON.parse(localStorage.getItem("chika-oshi")||"[]"));
function paintOshi(){document.querySelectorAll("[data-oshi]").forEach(function(b){var on=oshi.has(b.dataset.oshi);b.classList.toggle("on",on);b.textContent=on?"♥ 推し中":"♡ 加入推し";});}
document.querySelectorAll("[data-oshi]").forEach(function(b){b.addEventListener("click",function(){var n=b.dataset.oshi;oshi.has(n)?oshi.delete(n):oshi.add(n);localStorage.setItem("chika-oshi",JSON.stringify([...oshi]));paintOshi();applyFilter();});});
var gf="all";
var shown=30;
function applyFilter(){var q=document.getElementById("gsearch").value.trim().toLowerCase();var n=0,vis=0;document.querySelectorAll(".gcard").forEach(function(c){var ok=(!q||c.dataset.search.includes(q))&&(gf==="all"||(gf==="oshi"&&oshi.has(c.dataset.name))||(gf==="soon"&&c.dataset.soon)||(gf==="dance"&&c.dataset.cat==="dance")||(gf==="idol"&&c.dataset.cat==="idol"));if(ok){n++;if(vis<shown){c.style.display="";vis++;}else c.style.display="none";}else c.style.display="none";});document.getElementById("gcount").textContent="顯示 "+vis+" / "+n+" 團";document.getElementById("gempty").style.display=n?"none":"block";var lm=document.getElementById("gmore");if(lm)lm.style.display=n>vis?"":"none";}
document.getElementById("gsearch").addEventListener("input",function(){shown=30;applyFilter();});
document.querySelectorAll("[data-gfilter]").forEach(function(b){b.addEventListener("click",function(){gf=b.dataset.gfilter;shown=30;document.querySelectorAll("[data-gfilter]").forEach(function(x){x.classList.toggle("on",x===b)});applyFilter();});});
paintOshi();applyFilter();
</script>"""
page("/groups/", "團體檔案", f"香港地下偶像團體檔案，共 {len(GR)} 團：官方 Instagram 與簡介，一頁看清。", f"<h1>團體檔案</h1><p class='meta'>共 {len(GR)} 團 · 按 ♡ 加入「我的推し」，首頁會優先顯示她們出演的場次。</p>{gr_search}<div class='ggrid'>{gr_list}</div><div style=\"text-align:center;margin-top:22px\"><button class=\"fchip\" id=\"gmore\" onclick=\"shown+=30;applyFilter()\">載入更多團體</button></div>{gr_script}", extra="<style>/* 團體頁寬度與首頁一致（CEO 2026-12-18）：1180px */.wrap{max-width:1180px;padding:0 24px 110px}.nav{max-width:1180px}</style>")
# sitemap
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    pr = "1.0" if u == "/" else "0.8" if u.count("/") <= 2 else "0.7"
    sm.append(f"  <url><loc>https://chikascene.com{u}</loc><changefreq>daily</changefreq><priority>{pr}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
print(f"generated {len(urls)} urls: {len(EV)} events, {len(GR)} groups, {len(VE)} venues")
