# Design System — 品牌書

這是 `hungyi-tw.net` 的設計規範，從 Claude Artifacts 上的 design system 匯出成離線副本，
放在 repo 裡讓任何接手的人（或 AI 代理）不必連線也讀得到。

所有 token 的實際數值在 `public/assets/css/tokens.css`，那份檔案是唯一真實來源；這裡寫的
是**為什麼**與**怎麼用**。

---

這是一個學術門面型個人網站的設計系統：一位認知神經科學／教育科技研究者的線上名片。它的
讀者是教授、審查委員、未來的實驗室與合作者。系統的整體態度是「克制的學術極簡」——資訊
密度低、留白大、只有一個強調色，讓內容本身成為唯一的視覺重點。

## 設計原則

紙與訊號。底色是溫潤的紙（`surface-page`），文字是墨（`ink`），唯一的彩色是靛青
（`accent`），像是稿紙上的藍色筆記。這個對比決定了所有其他決策。

留白是主要的設計語言，不是裝飾。區塊之間用 `space-24` 或 `space-32` 分開，而不是用背景
色塊、卡片或陰影。當你想加一個框來區隔內容時，先試試把間距加大一階。

分界靠線，不靠陰影。`shadow-none` 是預設值；全站只有行動版展開選單允許使用
`shadow-overlay`。需要區隔時用 `line`（純分隔）或 `line-strong`（承載意義的邊界），粗細
一律 `rule-weight`。

一次只強調一件事。一個畫面裡 `accent` 出現的次數控制在三處以內，`highlight` 全站同時
出現不超過兩處。如果每件事都被強調，就等於沒有強調。

## 內容語氣

用第一人稱，不用第三人稱。寫「我研究母語與二語讀者的 N400 差異」，不要寫「余竑毅的研究
聚焦於……」。學術網站用第三人稱會讀起來像別人代寫的。

中英混排時，英文專有名詞（ERP、EEG、N400、EFL）保留原文不翻譯，句子本身用繁體中文。中英
之間不加空格，讓瀏覽器的字體排版自行處理。

標題用名詞而非句子：`Research`、`Publications`、`Teaching`、`Notes`。導覽列與 `label`
樣式的小標一律使用英文單字全大寫；中文不使用全大寫，也不使用 `label` 的字距設定。

日期一律寫 `2026`、`2026.03`，不寫「三月」或「Mar.」。年份使用 `mono-sm`，讓它們在列表中
垂直對齊。

不使用 emoji，不使用驚嘆號，不使用「歡迎來到我的網站」這類問候語。首頁第一行就是姓名，
第二行就是一句話說明自己在做什麼。

## 色彩

整頁鋪 `surface-page`。`surface-raised` 與 `surface-sunken` 和它的差異刻意極小，只在需要
時輕輕分層，絕不當成視覺重點。

文字分三層，不要更多：`ink` 是標題與正文，`ink-muted` 是摘要與作者列，`ink-subtle` 是
日期、期刊名與標籤文字。三層都已在雙主題通過 4.5:1，不要在任何一層再降低不透明度。

`accent` 只給連結、按鈕底色、焦點環與「現職」這類狀態標記。它不是裝飾色，不要拿來上標題、
畫底線或填滿大塊區域。疊在 `accent` 實色上的文字一律用 `on-accent`，不要寫死 `#fff`。

`highlight` 保留給真正稀少的事：獲獎、重要里程碑。它出現得越少，效果越強。

深色主題不是把亮色主題反相，是另一套完整的值。`accent` 在深色主題轉為較亮的靛青
（`#6fbdb4`），它的 `on-accent` 也隨之轉為深色——這是為什麼永遠要用 token 而不是寫死顏色。

## 文字排版

襯線給標題，無襯線給正文。`display-*` 與 `h1`、`h2` 用 `serif`（Newsreader ＋
Noto Serif TC），`body` 系列用 `sans`（IBM Plex Sans ＋ IBM Plex Sans TC）。`h3` 是刻意的
例外：它用 `sans`，好讓論文題目與襯線的區塊標題拉開層級。

三套字體都由 Google Fonts 提供，系統內沒有字型檔。每個頁面在 `<head>` 載入：

```html
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Noto+Serif+TC:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+TC:wght@400;500;600&family=IBM+Plex+Mono:wght@400&display=swap">
```

正文寬度受 `measure-prose` 限制，主內容欄寬 `width-content`，頁首頁尾與專案網格用
`width-wide`。所有頁面的外層容器都是 `wrap wrap--wide`，內層文字再自己收束，這樣切換頁面
時左側基準線不會跳動。

數字用 `mono-sm`：年份、EEG 參數、樣本數。這讓資料在列表中對齊，也暗示這是一個處理訊號的
人的網站。

## 動態與過場

動效的角色是讓切換不刺眼，不是製造效果。只有三種動作：

進場——區塊捲入視窗時，`opacity` 從 `opacity-enter` 到 1，同時 `translateY(8px)` 到 0，
時長 320ms，`cubic-bezier(0.2, 0, 0, 1)`。同一個畫面裡最多錯開三個元素，每個間隔 60ms。

hover——連結與按鈕的顏色在 120ms 內從 `accent` 轉到 `accent-hover`，`ease-out`。不要位移、
不要放大、不要加陰影。

頁面切換——舊頁面淡出 160ms，新頁面淡入 240ms，不做位移。

全站遵守 `prefers-reduced-motion: reduce`：關閉位移與進場，只保留顏色轉換。

不使用視差捲動、不使用逐字浮現、不使用捲動綁定的動畫。

> 實作注意：進場用 `.reveal` class，初始 `opacity: 0`。`site.js` 若載入失敗，內容會永遠
> 隱形，所以 HTML 的 `<head>` 裡有一段兩秒後強制顯示的保險（`reveal-fallback`）。改動這
> 部分時不要把保險拿掉。

## 互動狀態

連結在正文中用 `accent` 並加 1px 底線（`text-underline-offset: 3px`），hover 時底線變為
`accent-hover` 並加粗。導覽列與卡片標題的連結不帶底線，靠顏色與 hover 區分。

焦點狀態永遠可見：`outline: 2px solid var(--focus-ring)`、`outline-offset: 2px`。不要用
`outline: none` 換成陰影，也不要只在滑鼠使用者身上隱藏。

停用狀態用 `opacity-disabled`，並同時設定 `cursor: not-allowed` 與 `aria-disabled`。

## 圖像與圖示

沒有 logo，也不要生成一個。站名就是姓名本身，用 `display-xl` 排出來即可；瀏覽器分頁圖示
用單一字母 `I` 配 `accent` 底色（`public/favicon.svg`）。

圖示使用 Lucide，線寬 1.5，尺寸 16px 或 20px，顏色繼承 `currentColor`。不要混用兩套圖示，
不要使用填滿式圖示。圖示只出現在導覽列的外部連結與少數狀態標記，正文中不出現。

照片只用一張：首頁的個人照，`radius-md`，寬度不超過 240px，不加邊框、不加陰影。研究圖表
（腦波波形、地形圖）維持原本的黑白或灰階，不要重新上色成 `accent`——資料的顏色屬於資料
本身。

## 元件

本系統以 token ＋ HTML/CSS 樣式規範的形式提供，沒有 JavaScript bundle。元件就是
`site.css` 裡的一組 class，直接看現有頁面怎麼用最快：

| 元件 | class | 用在哪 |
| --- | --- | --- |
| SiteHeader | `.site-header` | 每頁頁首 |
| Hero | `.hero` | 只在首頁，一個站一次 |
| SectionHeading | `.section` | 區塊標題，英文小標＋襯線主標＋分隔線 |
| Button | `.btn--primary` / `--secondary` / `--quiet` | 一個畫面 primary 只出現一次 |
| Tag | `.tag` / `.tag--accent` / `.tag--highlight` | 全站唯一使用 `radius-pill` 的元件 |
| PublicationItem | `.pub-list` | 論文列表，左欄年份用等寬字對齊 |
| ProjectCard | `.card` / `.card-grid` | 全站唯一的卡片，靠線分界不靠陰影 |
| NoteItem | `.note-list` | 筆記列表 |
| SiteFooter | `.site-footer` | 每頁頁尾，`surface-sunken` 底 |
| 定義式清單 | `.entry-list` | 經歷、課程、見習這類「時間＋標題＋說明」 |
