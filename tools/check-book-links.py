#!/usr/bin/env python3
"""預約連結健檢：讀 index.html 的 EVENTS bookUrl，逐條 HEAD（失敗改 GET）驗存活。
失效只列出報告，不自動刪改資料。每日更新排程執行後把失效清單寫入核實報告。
用法：python3 tools/check-book-links.py [index.html 路徑]"""
import re, sys, urllib.request, urllib.error
path = sys.argv[1] if len(sys.argv) > 1 else "index.html"
s = open(path, encoding="utf-8").read()
events = re.findall(r'id:"([^"]+)".*?bookUrl:"([^"]*)"', s, re.S)
bad = []
for eid, url in events:
    if not url:
        continue
    # 不跟隨跳轉：forms.gle 302 到 docs.google.com/forms 即存活；
    # 跟到最後 Google 會對機器請求回 401，那是登入牆不是連結失效。
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None
    opener = urllib.request.build_opener(NoRedirect)
    status = None
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "Mozilla/5.0 CHIKA-SCENE link check"})
            with opener.open(req, timeout=15) as r:
                status = r.status
            break
        except urllib.error.HTTPError as e:
            status = e.code
            if isinstance(status, int) and 300 <= status < 400:
                break
        except Exception as e:
            status = str(e)
    ok = isinstance(status, int) and status < 400
    print(f"{'OK ' if ok else 'BAD'} {eid} {status} {url}")
    if not ok:
        bad.append((eid, status, url))
print(f"\n共 {sum(1 for _,u in events if u)} 條預約連結，失效 {len(bad)} 條")
sys.exit(1 if bad else 0)
