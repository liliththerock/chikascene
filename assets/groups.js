/* CHIKA SCENE 團體／成員唯讀頁（無應援、投票或帳號功能） */
(function () {
  var GROUPS = window.CHIKA_GROUPS || [];
  var MEMBERS = window.CHIKA_MEMBERS || [];
  var page = document.body.getAttribute("data-page");
  var app = document.getElementById("app");
  var query = "";

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }
  function oshiSet() {
    try { return new Set(JSON.parse(localStorage.getItem("chika-oshi") || "[]")); }
    catch (e) { return new Set(); }
  }
  function oshiBtn(g) {
    var on = oshiSet().has(g.name);
    return '<button type="button" class="btn ' + (on ? "btn-primary" : "btn-ghost") +
      '" id="oshiToggle" data-name="' + esc(g.name) + '">' +
      (on ? "♥ 推し中（點按取消）" : "♡ 加入我推") + "</button>";
  }
  function bindOshi(g) {
    var b = document.getElementById("oshiToggle");
    if (!b) return;
    b.addEventListener("click", function () {
      var set = oshiSet();
      if (set.has(g.name)) set.delete(g.name); else set.add(g.name);
      localStorage.setItem("chika-oshi", JSON.stringify(Array.from(set)));
      var on = set.has(g.name);
      b.className = "btn " + (on ? "btn-primary" : "btn-ghost");
      b.textContent = on ? "♥ 推し中（點按取消）" : "♡ 加入我推";
    });
  }
  function groupBySlug(slug) {
    for (var i = 0; i < GROUPS.length; i++) if (GROUPS[i].slug === slug) return GROUPS[i];
    return null;
  }
  function membersOf(slug) {
    return MEMBERS.filter(function (m) { return m.group === slug; });
  }
  function groupAva(g, cls) {
    var img = g.ig ? '<img src="/assets/groups/' + esc(g.ig) + '.jpg" alt="' + esc(g.short) + ' 頭像" loading="lazy" onerror="this.remove()">' : "";
    return '<span class="ava ' + (cls || "") + '" style="--gc:' + esc(g.color) + ';background:' + esc(g.color) + '">' + esc(g.initial) + img + "</span>";
  }
  function memberAva(m, cls) {
    return '<span class="ava ' + (cls || "") + '" style="background:' + esc(m.grad) + ';border:3px solid ' + esc(m.color) + '">' + esc(m.emoji) + "</span>";
  }
  function igLine(ig) {
    return ig ? '<div class="ig">@' + esc(ig) + "</div>" : '<div class="ig muted">Instagram 帳號待核實</div>';
  }
  function tagsHtml(tags) {
    return '<div class="tags">' + (tags || []).map(function (t) { return "<span>" + esc(t) + "</span>"; }).join("") + "</div>";
  }
  function searchBar(placeholder) {
    return '<div class="searchbar"><input id="q" type="search" placeholder="' + esc(placeholder) +
      '" autocomplete="off" aria-label="搜尋" value="' + esc(query) + '"></div>';
  }
  function bindSearch(render) {
    var input = document.getElementById("q");
    if (!input) return;
    input.addEventListener("input", function () {
      query = input.value.trim().toLowerCase();
      render(true);
      var again = document.getElementById("q");
      if (again) { again.focus(); again.setSelectionRange(again.value.length, again.value.length); }
    });
  }


  /* Instagram 官方嵌入（詳情頁）：整張 profile 卡由 IG 即時載入（含真實頭像與最新帖文）。
     官方嵌入無法裁切成小頭像，卡片層級不嵌入（多張嵌入拖垮效能與版面）；
     團體／成員詳情頁懶載入一張，失敗保留前往 IG 的 fallback 連結。 */
  function igEmbedHtml(handle, label) {
    if (!handle) return "";
    return '<section><h2 class="sec">Instagram</h2>' +
      '<p class="sub">由 Instagram 官方嵌入即時載入，顯示 @' + esc(handle) + ' 的真實頭像與最新帖文。</p>' +
      '<div class="ig-embed-wrap" data-ig-embed="' + esc(handle) + '">' +
      '<a class="ig-fallback" href="https://www.instagram.com/' + esc(handle) + '/" target="_blank" rel="noopener">載入 ' + esc(label || handle) + ' 的 Instagram…<br>如未顯示，點此直接前往</a>' +
      "</div></section>";
  }
  function loadIgEmbeds() {
    var boxes = document.querySelectorAll("[data-ig-embed]");
    if (!boxes.length) return;
    var process = function () { if (window.instgrm && window.instgrm.Embeds) window.instgrm.Embeds.process(); };
    var activate = function (box) {
      var handle = box.getAttribute("data-ig-embed");
      box.innerHTML = '<blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/' +
        handle + '/" data-instgrm-version="14"><a class="ig-fallback" href="https://www.instagram.com/' + handle +
        '/" target="_blank" rel="noopener">正在載入 @' + handle + ' 的 Instagram…<br>如未顯示，點此直接前往</a></blockquote>';
      if (window.instgrm && window.instgrm.Embeds) { process(); return; }
      var ex = document.querySelector('script[src*="instagram.com/embed.js"]');
      if (ex) { ex.addEventListener("load", process); return; }
      var sc = document.createElement("script");
      sc.async = true; sc.src = "https://www.instagram.com/embed.js";
      sc.onload = process;
      document.body.appendChild(sc);
    };
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); activate(en.target); } });
      }, { rootMargin: "400px" });
      boxes.forEach(function (b) { io.observe(b); });
    } else { boxes.forEach(activate); }
  }

  function groupCard(g) {
    var n = membersOf(g.slug).length;
    return '<a class="card" style="--gc:' + esc(g.color) + '" href="#/' + esc(g.slug) + '">' +
      groupAva(g) + "<h2>" + esc(g.name) + '</h2><div class="jp2">' + esc(g.jp) + "</div>" +
      igLine(g.ig) + tagsHtml(g.tags) + '<p class="note">' + esc(g.note) + "</p>" +
      '<span class="go">' + (n ? "查看團體與 " + n + " 位成員 →" : "查看團體檔案 →") + "</span></a>";
  }
  function memberCard(m) {
    var g = groupBySlug(m.group);
    return '<a class="card" style="--gc:' + esc(m.grad) + '" href="/idols/#/' + esc(m.slug) + '" data-member="' + esc(m.slug) + '">' +
      memberAva(m) + "<h2>" + esc(m.name) + '</h2><div class="jp2">' + esc(m.romaji) + "</div>" +
      igLine(m.ig) + tagsHtml([g ? g.short : m.group, "應援色 " + m.colorName]) +
      '<p class="note">' + esc(m.grade) + "・" + esc(m.club) + "</p>" +
      '<span class="go">查看成員檔案與 IG →</span></a>';
  }


  /* ============ 成員右側抽屜 + Instagram 官方嵌入 ============ */
  var igState = "none";
  function loadMemberIg(handle) {
    var box = document.getElementById("memberIgEmbed");
    if (!box) return;
    box.innerHTML = '<blockquote class="instagram-media" data-instgrm-permalink="https://www.instagram.com/' + esc(handle) +
      '/" data-instgrm-version="14"><a class="ig-fallback" href="https://www.instagram.com/' + esc(handle) +
      '/" target="_blank" rel="noopener">正在載入 @' + esc(handle) + ' 的 Instagram…<br>如未顯示，點此直接前往</a></blockquote>';
    var process = function () { if (window.instgrm && window.instgrm.Embeds) window.instgrm.Embeds.process(); };
    if (igState === "loaded") { process(); return; }
    if (igState === "loading") {
      var sc0 = document.querySelector('script[src*="instagram.com/embed.js"]');
      if (sc0) sc0.addEventListener("load", process);
      return;
    }
    igState = "loading";
    var sc = document.createElement("script");
    sc.async = true; sc.src = "https://www.instagram.com/embed.js";
    sc.onload = function () { igState = "loaded"; process(); };
    document.body.appendChild(sc);
  }
  function ensureDrawer() {
    var dr = document.getElementById("memberDrawer");
    if (dr) return dr;
    var ov = document.createElement("div");
    ov.className = "md-overlay"; ov.id = "memberOverlay";
    ov.addEventListener("click", closeMemberDrawer);
    document.body.appendChild(ov);
    dr = document.createElement("aside");
    dr.className = "md-drawer"; dr.id = "memberDrawer";
    dr.setAttribute("aria-hidden", "true");
    document.body.appendChild(dr);
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeMemberDrawer(); });
    return dr;
  }
  function closeMemberDrawer() {
    var dr = document.getElementById("memberDrawer");
    var ov = document.getElementById("memberOverlay");
    if (dr) { dr.classList.remove("open"); dr.setAttribute("aria-hidden", "true"); }
    if (ov) ov.classList.remove("open");
    document.body.style.overflow = "";
  }
  function openMemberDrawer(slug) {
    var m = null;
    for (var i = 0; i < MEMBERS.length; i++) if (MEMBERS[i].slug === slug) m = MEMBERS[i];
    if (!m) return false;
    var g = groupBySlug(m.group);
    var dr = ensureDrawer();
    dr.innerHTML =
      '<button type="button" class="md-close" id="memberDrawerClose" aria-label="關閉">✕</button>' +
      '<div class="md-hero" style="background:' + esc(m.grad) + '">' +
      memberAva(m, "ava-lg") +
      '<div class="md-jp">' + esc(g ? g.short : m.group) + "</div>" +
      "<h2>" + esc(m.name) + "</h2>" +
      '<div class="md-romaji">' + esc(m.romaji) + "</div>" +
      (m.ig ? '<div class="md-ig">@' + esc(m.ig) + "</div>" : '<div class="md-ig">Instagram 帳號待核實</div>') +
      "</div>" +
      '<div class="md-body">' +
      (m.quote ? '<p class="quote">' + esc(m.quote) + "</p>" : "") +
      '<div class="meta md-meta">' +
      "<div><span>所屬團體</span><b>" + esc(g ? g.name : m.group) + "</b></div>" +
      '<div><span>應援色</span><b><i class="md-dot" style="background:' + esc(m.color) + '"></i>' + esc(m.colorName) + "</b></div>" +
      (m.birthday ? "<div><span>生日</span><b>" + esc(m.birthday) + "</b></div>" : "") +
      (m.grade ? "<div><span>學年</span><b>" + esc(m.grade) + "</b></div>" : "") +
      (m.club ? "<div><span>部活</span><b>" + esc(m.club) + "</b></div>" : "") +
      (m.note ? "<div><span>備註</span><b>" + esc(m.note) + "</b></div>" : "") +
      "</div>" +
      '<div class="actions">' +
      (m.ig ? '<a class="btn btn-primary" href="https://www.instagram.com/' + esc(m.ig) + '/" target="_blank" rel="noopener">前往 Instagram ↗</a>' : "") +
      (g ? '<a class="btn btn-ghost" href="/groups/#/' + esc(g.slug) + '">' + esc(g.short) + " 團體檔案</a>" : "") +
      "</div>" +
      (m.ig
        ? '<h3 class="md-h">Instagram 最新帖文</h3><div class="md-ig-wrap" id="memberIgEmbed"></div>' +
          '<p class="md-src">由 Instagram 官方嵌入即時載入；如對方關閉嵌入或帳號轉為私人，將無法顯示，可點上方按鈕直接前往。</p>'
        : '<p class="md-src">官方 Instagram 帳號尚待核實，核實後會在這裡嵌入最新帖文。</p>') +
      "</div>";
    document.getElementById("memberOverlay").classList.add("open");
    dr.classList.add("open"); dr.setAttribute("aria-hidden", "false");
    dr.scrollTop = 0;
    document.body.style.overflow = "hidden";
    document.getElementById("memberDrawerClose").addEventListener("click", closeMemberDrawer);
    if (m.ig) loadMemberIg(m.ig);
    return true;
  }
  document.addEventListener("click", function (e) {
    var card = e.target.closest ? e.target.closest("[data-member]") : null;
    if (!card) return;
    if (openMemberDrawer(card.getAttribute("data-member"))) e.preventDefault();
  });

  function renderGroups(keepQuery) {
    if (!keepQuery) query = "";
    var list = GROUPS.filter(function (g) {
      if (!query) return true;
      return (g.name + " " + g.short + " " + g.jp + " " + (g.ig || "") + " " + (g.tags || []).join(" ")).toLowerCase().indexOf(query) !== -1;
    });
    document.title = "團體檔案 — CHIKA SCENE 香港地下偶像演出資訊";
    app.innerHTML =
      '<div class="jp">グループ</div><h1>團體檔案</h1>' +
      '<p class="sub">香港地下偶像團體檔案，點入查看簡介與成員。成員檔案逐團向官方帳號核實後上架，未核實的團體會標示「核實中」。</p>' +
      searchBar("搜尋團體名字或 IG…") +
      '<p class="count">收錄 ' + list.length + " 團・資料核實日期 2026-12-15</p>" +
      (list.length ? '<div class="grid">' + list.map(groupCard).join("") + "</div>"
                   : '<div class="empty">找不到符合的團體，換個關鍵字試試。</div>');
    bindSearch(renderGroups);
  }

  function renderGroupDetail(slug) {
    var g = groupBySlug(slug);
    if (!g) { renderGroups(); return; }
    var members = membersOf(slug);
    document.title = g.name + " — CHIKA SCENE 團體檔案";
    app.innerHTML =
      '<a class="back" href="/groups/">← 全部團體</a>' +
      '<div class="hero-card" style="--gc:' + esc(g.color) + '"><div class="hero-flex">' +
      groupAva(g, "ava-lg") +
      '<div><div class="jp">' + esc(g.jp) + "</div><h1>" + esc(g.name) + "</h1>" +
      igLine(g.ig) + tagsHtml(g.tags) + '<p class="sub">' + esc(g.note) + "</p>" +
      '<div class="actions">' + oshiBtn(g) +
      (g.ig ? '<a class="btn btn-primary" href="https://www.instagram.com/' + esc(g.ig) + '/" target="_blank" rel="noopener">官方 Instagram ↗</a>' : "") +
      '<a class="btn btn-ghost" href="/#events">查看近期演出</a></div>' +
      "</div></div></div>" +
      "<section><h2 class=\"sec\">成員</h2>" +
      (members.length
        ? '<p class="sub">已核實 ' + members.length + ' 位成員，點卡片查看人物檔案。</p><div class="grid" style="margin-top:22px">' +
          members.map(memberCard).join("") + "</div>"
        : '<p class="sub">成員檔案核實中——逐團向官方帳號確認後上架，不會先放未核實名單。</p>') +
      "</section>" + igEmbedHtml(g.ig, g.short);
    bindOshi(g);
    loadIgEmbeds();
    window.scrollTo(0, 0);
  }

  function renderIdols(keepQuery) {
    if (!keepQuery) query = "";
    var list = MEMBERS.filter(function (m) {
      if (!query) return true;
      var g = groupBySlug(m.group);
      return (m.name + " " + m.romaji + " " + m.ig + " " + (g ? g.short : "")).toLowerCase().indexOf(query) !== -1;
    });
    document.title = "成員檔案 — CHIKA SCENE 香港地下偶像演出資訊";
    app.innerHTML =
      '<div class="jp">メンバー</div><h1>成員檔案</h1>' +
      '<p class="sub">已核實的成員檔案。目前完成 YAKOBOKU 六位成員，其餘團體逐團核實中，確認後陸續上架。</p>' +
      searchBar("搜尋成員名字、羅馬字或 IG…") +
      '<p class="count">已核實 ' + list.length + " 位成員・資料核實日期 2026-12-15</p>" +
      (list.length ? '<div class="grid">' + list.map(memberCard).join("") + "</div>"
                   : '<div class="empty">找不到符合的成員，換個關鍵字試試。</div>');
    bindSearch(renderIdols);
  }

  function renderIdolDetail(slug) {
    var m = null;
    for (var i = 0; i < MEMBERS.length; i++) if (MEMBERS[i].slug === slug) m = MEMBERS[i];
    if (!m) { renderIdols(); return; }
    var g = groupBySlug(m.group);
    document.title = m.name + " — CHIKA SCENE 成員檔案";
    app.innerHTML =
      (g ? '<a class="back" href="/groups/#/' + esc(g.slug) + '">← ' + esc(g.short) + '</a>'
         : '<a class="back" href="/groups/">← 全部團體</a>') +
      '<div class="hero-card" style="--gc:' + esc(m.grad) + '"><div class="hero-flex">' +
      memberAva(m, "ava-lg") +
      '<div><div class="jp">' + esc(g ? g.short : m.group) + "</div><h1>" + esc(m.name) + "</h1>" +
      '<div class="jp2" style="font-family:\'Shippori Mincho\',serif;color:var(--ink-faint);letter-spacing:.14em">' + esc(m.romaji) + "</div>" +
      igLine(m.ig) +
      (m.quote ? '<p class="quote">' + esc(m.quote) + "</p>" : "") +
      '<div class="actions">' +
      (m.ig ? '<a class="btn btn-primary" href="https://www.instagram.com/' + esc(m.ig) + '/" target="_blank" rel="noopener">Instagram ↗</a>' : "") +
      (g ? '<a class="btn btn-ghost" href="/groups/#/' + esc(g.slug) + '">' + esc(g.short) + " 團體檔案</a>" : "") +
      "</div></div></div>" +
      '<div class="meta">' +
      "<div><span>所屬團體</span><b>" + esc(g ? g.name : m.group) + "</b></div>" +
      "<div><span>應援色</span><b>" + esc(m.colorName) + "</b></div>" +
      "<div><span>生日</span><b>" + esc(m.birthday) + "</b></div>" +
      "<div><span>學年</span><b>" + esc(m.grade) + "</b></div>" +
      "<div><span>部活</span><b>" + esc(m.club) + "</b></div>" +
      (m.note ? "<div><span>備註</span><b>" + esc(m.note) + "</b></div>" : "") +
      "</div></div>" + igEmbedHtml(m.ig, m.name);
    loadIgEmbeds();
    window.scrollTo(0, 0);
  }

  function route() {
    var hash = location.hash.replace(/^#\/?/, "");
    if (page === "groups") {
      if (hash) renderGroupDetail(hash); else renderGroups();
    } else {
      if (hash) renderIdolDetail(hash); else renderIdols();
    }
  }
  window.addEventListener("hashchange", route);
  route();
})();
