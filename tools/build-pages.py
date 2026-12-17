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
data = json.loads(subprocess.check_output(["node", "-e", js], text=True))
EV, GR, VE = data["EVENTS"], data["GROUPS"], data["VENUES"]
vm = re.search(r"const VIDEOS = \[(.*?)\n\];", src, re.S)
VIDEOS = json.loads(subprocess.check_output(["node","-e","const VIDEOS=["+vm.group(1)+"];console.log(JSON.stringify(VIDEOS))"], text=True)) if vm else []
MEMBERS_BY_IG = {}
_gd = os.path.join(ROOT, "assets", "groups-data.js")
if os.path.exists(_gd):
    _js = "var window={};" + open(_gd, encoding="utf-8").read() + "\nconsole.log(JSON.stringify({G:window.CHIKA_GROUPS||[],M:window.CHIKA_MEMBERS||[]}))"
    _d = json.loads(subprocess.check_output(["node", "-e", _js], text=True))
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
.gcard{background:#fff;border:1px solid var(--line);border-top:4px solid var(--gc,#e2edf2);border-radius:18px;padding:20px;display:flex;flex-direction:column;gap:6px}
.gava{width:56px;height:56px;border-radius:50%;background:var(--gc,var(--bg));display:grid;place-items:center;font-weight:900;font-size:20px;position:relative;overflow:hidden;color:#fff}
.gava img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.gcard h3{font-size:17px;line-height:1.4}.g-jp{color:var(--soft);font-size:13px}.g-ig{color:var(--sky);font-size:13.5px;font-weight:700}
.g-tags span{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:2px 10px;margin:2px 4px 2px 0;font-size:12.5px}
.g-next{color:var(--soft);font-size:13.5px;flex:1}
.g-foot{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
.oshibtn{flex:1;white-space:nowrap;padding:9px 6px;border-radius:999px;border:1px solid var(--line);background:#fff;font-weight:900;font-size:13.5px;cursor:pointer;font-family:inherit}
.oshibtn.on{background:linear-gradient(120deg,#d14d82,#ef8fb6);color:#fff;border-color:transparent}
.g-view{white-space:nowrap;padding:9px 11px;border-radius:999px;border:1px solid var(--line);background:#fff;font-weight:800;font-size:13.5px;color:var(--ink);text-decoration:none}
.fchip{padding:8px 16px;border-radius:999px;border:1.5px solid var(--line);background:#fff;font-weight:800;cursor:pointer;font:inherit;margin-right:8px}
.fchip.on{background:var(--ink);color:#fff}
@media(max-width:760px){.ggrid{grid-template-columns:1fr}}
.ig-embed{min-height:120px;display:flex;justify-content:center;margin:14px 0}.ig-embed .instagram-media{max-width:540px!important;width:100%!important;margin:0 auto!important}
"""
def page(path, title, desc, body, og_type="website", extra=""):
    url = f"https://chikascene.com{path}"
    doc = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)} — CHIKA SCENE</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{E(title)} — CHIKA SCENE"><meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="{og_type}"><meta property="og:url" content="{url}">
<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@600;800&family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>{CSS}</style>{extra}</head><body>
<header><div class="nav"><a class="logo" href="/">CHIKA SCENE</a><a href="/events/">演出</a><a href="/groups/">團體</a><a href="/idols/">成員</a><a href="/support/">應援</a><a href="/#oshi">我推</a><a href="/venues/">場地</a><a href="/#help">支援</a></div></header>
<main class="wrap">{body}
<footer>本站只作編輯整理並連結主辦方表單／IG，不經手付款與報名內容。最後核實於 {E(data['DATA_UPDATED'])}，以主辦方最新公布為準。</footer></main>
<nav class="mobilenav"><a href="/events/">演出</a><a href="/groups/">團體</a><a href="/idols/">成員</a><a href="/support/">應援</a><a href="/#oshi">我推</a><a href="/venues/">場地</a></nav>
</body></html>"""
    out = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    return path

urls = ["/", "/events/", "/groups/", "/idols/", "/venues/", "/support/"]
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
{poster}{book}<a class="btn ghost" href="/#events">返回演出列表</a>
<div class="card"><h2>陣容</h2>{lineup}</div>
<div class="card"><h2>票種</h2><table>{tickets}</table></div>
{'<div class="card"><h2>備註</h2><ul>'+notes+'</ul></div>' if notes else ''}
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
        ig_html = f'''<div class="card"><h2>Instagram 最新帖文</h2><p class="meta">@{E(g["ig"])} · 官方 Instagram 嵌入</p><div class="ig-embed" data-ig-embed><blockquote class="instagram-media" data-instgrm-permalink="{ig_url}" data-instgrm-version="14"><a href="{ig_url}" target="_blank" rel="noopener">在 Instagram 查看 @{E(g["ig"])}</a></blockquote></div><a class="btn ghost" href="{ig_url}" target="_blank" rel="noopener">前往 Instagram</a></div>
<script>(function(){{var box=document.querySelector('[data-ig-embed]');if(!box)return;function load(){{if(window.instgrm&&window.instgrm.Embeds){{window.instgrm.Embeds.process();return;}}var s=document.createElement('script');s.async=true;s.src='https://www.instagram.com/embed.js';s.onload=function(){{if(window.instgrm&&window.instgrm.Embeds)window.instgrm.Embeds.process();}};document.body.appendChild(s);}}if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{io.disconnect();load();}}}});}},{{rootMargin:'600px 0px'}});io.observe(box);}}else{{load();}}}})();</script>'''
    _mem = MEMBERS_BY_IG.get(g.get("ig"), [])
    members_html = ""
    if _mem:
        _items = "".join(
            f'<div style="display:flex;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid var(--line)">'
            f'<div style="width:52px;height:52px;border-radius:50%;flex:none;display:grid;place-items:center;font-size:22px;background:{E(m.get("grad","var(--bg)"))}">{E(m.get("emoji",""))}</div>'
            f'<div><b>{E(m.get("name",""))}</b> <span class="meta">{E(m.get("romaji",""))}</span><br>'
            f'<span class="meta">{" · ".join(E(x) for x in [m.get("colorName",""), m.get("grade",""), m.get("club",""), ("生日 "+m["birthday"]) if m.get("birthday") else ""] if x)}</span>'
            + (f'<br><a href="https://www.instagram.com/{E(m["ig"])}/" target="_blank" rel="noopener">@{E(m["ig"])}</a>' if m.get("ig") else "")
            + "</div></div>" for m in _mem)
        members_html = f'<div class="card"><h2>成員名單</h2><p class="meta">已核實 {len(_mem)} 位成員。</p>{_items}</div>'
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
# index pages
import datetime
today = datetime.date.today().isoformat()
ev_sorted = sorted([e for e in EV if e["date"]>=today], key=lambda x:(x["date"],x["start"])) + sorted([e for e in EV if e["date"]<today], key=lambda x:x["date"], reverse=True)
ev_list = "".join(f'<a href="/events/{ev["id"]}/">{E(ev["date"])} · {E(ev["title"])}<br><span class="meta">{E(ev["venue"])} · {E(ev["open"])} 開場</span></a>' for ev in ev_sorted)
page("/events/", "演出列表", "香港地下偶像演出列表：日期、陣容、票價、場地。", f"<h1>演出</h1><div class='list'>{ev_list}</div>")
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
<div><button class="fchip on" data-gfilter="all">全部</button><button class="fchip" data-gfilter="idol">Idols</button><button class="fchip" data-gfilter="dance">翻唱舞團</button><button class="fchip" data-gfilter="oshi">我的推し</button><button class="fchip" data-gfilter="soon">近期有演出</button></div><p class="meta" id="gcount" style="margin-top:10px"></p><div id="gempty" class="card" style="display:none;text-align:center">這個條件下暫時沒有團體，換個篩選或搜尋試試。</div>
<script>
var oshi=new Set(JSON.parse(localStorage.getItem("chika-oshi")||"[]"));
function paintOshi(){document.querySelectorAll("[data-oshi]").forEach(function(b){var on=oshi.has(b.dataset.oshi);b.classList.toggle("on",on);b.textContent=on?"♥ 推し中":"♡ 加入推し";});}
document.querySelectorAll("[data-oshi]").forEach(function(b){b.addEventListener("click",function(){var n=b.dataset.oshi;oshi.has(n)?oshi.delete(n):oshi.add(n);localStorage.setItem("chika-oshi",JSON.stringify([...oshi]));paintOshi();document.addEventListener("DOMContentLoaded",applyFilter);});});
var gf="all";
var shown=30;
function applyFilter(){var q=document.getElementById("gsearch").value.trim().toLowerCase();var n=0,vis=0;document.querySelectorAll(".gcard").forEach(function(c){var ok=(!q||c.dataset.search.includes(q))&&(gf==="all"||(gf==="oshi"&&oshi.has(c.dataset.name))||(gf==="soon"&&c.dataset.soon)||(gf==="dance"&&c.dataset.cat==="dance")||(gf==="idol"&&c.dataset.cat==="idol"));if(ok){n++;if(vis<shown){c.style.display="";vis++;}else c.style.display="none";}else c.style.display="none";});document.getElementById("gcount").textContent="顯示 "+vis+" / "+n+" 團";document.getElementById("gempty").style.display=n?"none":"block";var lm=document.getElementById("gmore");if(lm)lm.style.display=n>vis?"":"none";}
document.getElementById("gsearch").addEventListener("input",function(){shown=30;applyFilter();});
document.querySelectorAll("[data-gfilter]").forEach(function(b){b.addEventListener("click",function(){gf=b.dataset.gfilter;shown=30;document.querySelectorAll("[data-gfilter]").forEach(function(x){x.classList.toggle("on",x===b)});applyFilter();});});
paintOshi();document.addEventListener("DOMContentLoaded",applyFilter);
</script>"""
page("/groups/", "團體檔案", f"香港地下偶像團體檔案，共 {len(GR)} 團：官方 Instagram 與簡介，一頁看清。", f"<h1>團體檔案</h1><p class='meta'>共 {len(GR)} 團 · 按 ♡ 加入「我的推し」，首頁會優先顯示她們出演的場次。</p>{gr_search}<div class='ggrid'>{gr_list}</div><div style=\"text-align:center;margin-top:22px\"><button class=\"fchip\" id=\"gmore\" onclick=\"shown+=30;applyFilter()\">載入更多團體</button></div>")
# sitemap
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    pr = "1.0" if u == "/" else "0.8" if u.count("/") <= 2 else "0.7"
    sm.append(f"  <url><loc>https://chikascene.com{u}</loc><changefreq>daily</changefreq><priority>{pr}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
print(f"generated {len(urls)} urls: {len(EV)} events, {len(GR)} groups, {len(VE)} venues")
