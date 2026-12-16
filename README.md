# CHIKA SCENE — 香港地下偶像演出資訊站

- 主域名：chikascene.com（2026-12-14 已部署上線，www 同步綁定）
- Repo：github.com/liliththerock/chikascene（公開，main）；Cloudflare Worker `chikascene` 連接 repo 自動部署，push 到 main 即上線
- 本地源碼：~/workspace/chikascene-site/，推送用 github push-files，sync record 在 ~/workspace/chikascene-site.muse-github-snapshot-sync.json
- 站名：CHIKA SCENE，副標題「香港地下偶像演出資訊」
- hongkongidols：範圍太寬，排除主域名，可作跳轉
- idolslive.com：未註冊（約 $11.17/年），用戶考慮中，註冊由用戶自行處理

## 設計方向（用戶 2026-12-14 定）

日系、清新、高大上，甩其他地區 chika idol 資訊站一條街；交互體驗好、資訊清晰；
主頁只放用戶最關心的資訊：哪天有演出、誰出演、幾點開場、票價、場地、還能不能預約。
反表格、反列表式資料庫感。

## 原型 v1（2026-12-14）

單檔 `index.html`，無框架，可直接部署到 Cloudflare Pages / Workers。

- 首頁：搜尋 + 快捷篩選 + 跨年焦點海報卡（倒數計時）
- 近期演出：日期塊 + 海報縮圖 + 陣容 chips + 票價/1 Drink + 場地公開狀態
- 篩選：即將舉行 / 全部 / 跨年 / 場地公開 / 我的推し出演 / 近期回顧；搜尋團體、演出、場地
- 團體檔案：12 團卡片，♡ 加入推し（localStorage 保存），下一場自動計算
- 場地：示意地圖 + 場地卡，會員制場地明確標示「地址電郵通知」
- 詳情抽屜：時間表、陣容、票種、場地、注意事項、預約連結、加入日曆（.ics）、複製分享文
- 手機版：底部導航

## 資料原則

- 只用主辦方/團體公開帖文核實過的場次，不編造團體、成員、演出
- 查不到的標「待核實」；會員制場地不公開地址，明確標示
- 每場保留來源連結與核實日期
- 成員變動頻繁，成員檔案逐團向官方帳號核實後才上架

## 原型數據（核實於 2026-12-14）

- 2026-12-31 FRONTiER FiESTA（Frontier Production，會員制場地）
- 2026-12-31 PoP Star New Year Countdown Party 2027（CHAMAME）
- 2027-01-01 PoP Star mini live vol.20（CHAMAME）
- 回顧：2026-12-13 Girls in The Frontier、2026-12-06 CELESTIA 新體制披露

## 每日自動更新（2026-12-14 設定）

- Cron `chikascene-daily-events`：每天香港時間 00:05（與其他每日排程一致），owner goal chika-scene，結果回報到 chikascene 側邊對話
- 流程：查主辦方 IG（girls_in__the_frontier、popstarproductionhk、celestia_info、fullpower.production）最近 7 天帖文 + 網頁搜尋補漏 → 核實後更新 EVENTS 與 DATA_UPDATED → push main → Cloudflare 自動部署 → 驗證 live 站
- 無新場次/變更時不推送、不打擾；失敗或卡批准卡必回報
- 監測帳號清單如有新增，補在這一行：girls_in__the_frontier / popstarproductionhk / fullpower.production / initial.ks / nonstophongkong / mono_info / kaleidoscope.info / celestia_info / hanamaru_info / hakuchuumu.official / ace_mode_official / hakumei_info / kyousousrn_official / synchro_soul.info / fbi_idolinfo_ / rekiss__official / yakoboku_info / karnival.info / kekojiko_info / mizore_owo_staff / frontier__production

## 下一步

1. 用戶看原型，定設計方向（配色/字體/版式）
2. 擴充數據：逐團核實官方帳號、成員、風格；建立主辦方監測清單
3. 數據層抽離為 JSON，方便每日更新
4. 用戶確認後部署 chikascene.com（Cloudflare），hongkongidols 做跳轉

## 更新流程（用戶 2026-12-14 定）

- 手動改版/加功能：先更新到 Muse 空間（CHIKA SCENE 預覽）給用戶確認，確認後才推送 GitHub 部署到 chikascene.com。不要先部署再報告。
- IG 嵌入（2026-12-14 已部署，commit 6fd57f4）：團體卡顯示已核實 IG 帳號（12 團中 11 團，Nova 待核實），點卡片開檔案抽屜，內嵌 Instagram 官方 profile embed（blockquote.instagram-media + embed.js，點擊時才載入）。成員 IG 多數寫在團體 bio 裡，人物卡片可循此核實。
- 每日場次自動更新（cron chikascene-daily-events）：用戶 2026-12-14 確認照舊直接上線，不需先經空間確認；空間先行只適用於手動改版/加功能。

## 交接備註（2026-12-15，流螢 → 青衣）

- 活動卡海報：index.html 有 POSTERS Set，列出已有海報的 event id；海報檔放 assets/events/<event-id>.jpg（寬 800px）。卡片縮圖 object-fit:cover，詳情抽屜頂部完整海報；沒有海報的場次自動漸層兜底。
- 已有海報 6 場：karnival-debut-1221、kyousou-2nd-1222、frontier-1227、momose-mizu-birthday-1230、kosaka-mirai-2nd-0107、momoi-pui-birthday-0108。
- 待補海報 7 場（IG 429 未下載）：mizore-birthday-0114、yakoboku-christmas-1224、arisukiri-birthday-0116、frontier-fiesta、popstar-countdown、popstar-mini20、celestia-1206。取圖方法：hatch-zeitgeist --raw 取帖文 thumbnail_url 下載，縮寬 800px。
- 注意：github push-files 只支援 UTF-8 文字檔，二進位圖片要用 GitHub 網頁上傳或另找方法；推送 index.html 後記得更新 sync record。
- 團體收集：groups-candidates.md 有 46 團候選，每日 cron 分批核實 10 團自動加入 GROUPS。
- 空間預覽（chika-scene-tuan-ti-ye-yu-lan）已有多頁架構：首頁/團體/成員/應援中心/場地，團頁 /groups/<slug>/、應援徽章與每日應援棒原型、官方 IG 頭像。正式站尚未部署這套多頁與應援系統，等用戶確認後再做；應援排行目前是示範數字，上線需後端（Worker + 資料庫、匿名裝置 ID 綁定，收費前加帳號）。
- 報名表格：Google Forms iframe 在 iPhone 被 Cookie 封鎖，不要嵌入，用新分頁按鈕；後期可做本機預填連結。

## 應援中心無帳號測試版（建議 #21，2026-12-16）

- `/support/` 獨立頁：每日免費 2 支（團棒 1 + idol 棒 1），香港時間午夜重置；狀態只存瀏覽器 localStorage（key `chika-support-v1`），無帳號、無後端、換裝置不同步。
- 團體／成員名單即時讀 `/assets/groups-data.js`（已核實資料）；成員目前僅已核實者可投。
- 排行是示範（DEMO）順序與數字，頁面已明確標示非真實票數；本機投票不改變公開數字。
- 點擊量測：匿名路徑 beacon `/__support/view`、 `/__support/vote-group/<slug>`、 `/__support/vote-idol/<slug>`，以 Cloudflare 路徑計數讀取，不收集姓名／電郵等個人資料。觀察約 14 天的瀏覽→投棒轉化後，再決定是否建帳號系統與真實排行後端。
- 首頁導覽（桌面／頁尾／手機）已加「應援」入口，sitemap 已加 `/support/`。
