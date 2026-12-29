# CLAUDE.md — 給 Claude Code 的專案說明

這份檔案是你接手這個專案時要先讀的東西。網站已經上線在 <https://hungyi-tw.net>，
所以這裡的規則不是建議，是會直接影響線上站的約束。

## 這是什麼

余竑毅（Hung-Yi Yu）的個人學術網站。讀者是教授、審查委員、未來的實驗室與合作者。
中英雙語，純靜態，部署在 Cloudflare Pages，`main` 分支 push 後自動建置上線。

- 線上網址：<https://hungyi-tw.net>
- 備用網址：<https://hungyi-tw.pages.dev>
- GitHub：<https://github.com/ian933024/hungyi-tw>（公開）
- Cloudflare Pages 專案名稱：`hungyi-tw`

## 絕對不要做的事

**不要引入框架、打包工具或 npm 相依。** 這個站刻意是純 HTML/CSS，沒有 `package.json`、
沒有建置步驟。`tools/build_pages.py` 只是產生 HTML 的輔助腳本，不是建置流程——產出的
HTML 已經在 repo 裡，沒有 Python 也能部署。要加 React、Tailwind、Vite 之類的東西之前，
先問使用者。

**不要在 Cloudflare 後台直接上傳檔案。** 部署來源是 GitHub，手動上傳會讓兩邊不同步。

**`/dashboard` 不等於有密碼保護。** 它只是 `noindex`，任何知道網址的人都打得開。
不要在上面放受試者資料、未發表數據或任何不能見光的東西。真的需要的話用
Cloudflare Access 保護，不要靠「沒人知道網址」。

**不要在網站上放電話號碼。** 使用者的履歷資料裡有，但刻意不公開。

**不要寫出第三人的醫療或障礙資訊。** 教學頁提到一位「有特殊學習需求」的學生，這是刻意
模糊化的寫法，不要改回具體的障礙類別。研究受試者的疾病（阿茲海默症、帕金森氏症）屬於
研究描述，可以寫。

**不要在 CSS 裡寫死顏色或尺寸。** 一律用 `assets/css/tokens.css` 定義的變數，否則深色
主題會壞掉。

## 三條容易踩的規則

### 1. 改了 `assets/` 底下的 CSS 或 JS，一定要重跑產生器

`public/_headers` 給 `/assets/*` 設了五分鐘快取，到期要重新確認。HTML 引用這些檔案時會帶
內容雜湊當版本號（`site.css?v=b0ab0391`），由 `tools/build_pages.py` 的 `asset()` 自動
計算。**如果改了 CSS/JS 卻沒重跑產生器，網址不變，回訪者會有幾分鐘是新 HTML 配舊樣式。**
這個坑已經踩過一次（雙語樣式沒套用）。

不要改回一年期 `immutable`：部署切換的瞬間，Cloudflare 節點可能把舊檔存到新版本號底下，
長快取會讓它一直留著（2026-12-29 發生過）。

```bash
python3 tools/build_pages.py
```

### 2. 雙語內容必須成對

中英文都寫在同一份 HTML 裡，靠 CSS 的 `:root[data-lang]` 決定顯示哪一種：

```html
<span class="i18n-zh">中文</span><span class="i18n-en">English</span>
```

`build_pages.py` 裡的 `t(zh, en)`、`tb(tag, cls, zh, en)`、`prose([(zh, en), ...])`
都是成對參數。漏掉一邊，那段內容在某個語言下就會消失。檢查方式：

```bash
for f in public/**/*.html public/*.html; do
  echo "$f $(grep -o i18n-zh "$f" | wc -l) $(grep -o i18n-en "$f" | wc -l)
done
```

兩個數字必須相同。

### 3. 共用區塊改 `tools/build_pages.py`，不要手改六個 HTML

導覽列、頁尾、信箱、GitHub 連結這些東西重複出現在六個頁面。改產生器再重跑，不要逐檔編輯。

## 檔案地圖

```
public/                    ← Cloudflare Pages 的輸出目錄，整個網站
  index.html               首頁
  research/ publications/ teaching/ dev/    內頁
  notes/                   部落格，結構已備好但尚未開放（noindex）
  dashboard/               私人儀表板，不在導覽列、noindex；樣式與網站脫鉤（見 docs/DASHBOARD.md）
  assets/css/tokens.css    design system 的 token：顏色、字級、間距、圓角
  assets/css/site.css      版面與元件
  assets/js/site.js        語言切換、主題切換、進場過場（非必要，關掉仍完整可讀）
  assets/css/dashboard.css 儀表板專用樣式（自己的 --d-* 變數、全黑體，不吃 tokens.css）
  assets/js/dashboard.js   儀表板的切換、時鐘與資料層，API_BASE = null 代表靜態模式
  _headers                 安全標頭與快取規則
  _redirects               轉址規則
functions/                 Cloudflare Pages Functions（動態層）
  api/ping.js              健康檢查端點，驗證動態層是否正常
tools/build_pages.py       頁面產生器
docs/design-system.md      design system 的品牌書：語氣、色彩、排版、動效規範
docs/TRANSFER.md           換電腦與 GitHub 設定
docs/DASHBOARD.md          儀表板的 API 合約與接後端的步驟
wrangler.toml              Cloudflare 設定
```

## 開發流程

```bash
# 純靜態預覽
python3 -m http.server 8000 --directory public

# 要同時測 functions/ 的動態端點
npx wrangler pages dev public

# 改完
python3 tools/build_pages.py      # 若動過 build_pages.py 或 assets/
git add -A && git commit -m "..." && git push
```

push 之後 Cloudflare 自動建置，約一分鐘上線。驗證：

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://hungyi-tw.net/
curl -s https://hungyi-tw.net/api/ping        # 應回 {"ok":true,...}
```

## 設計規範

完整的品牌書在 `docs/design-system.md`，寫之前先讀。重點：

克制的學術極簡。留白是主要的設計語言，不是裝飾。分界靠線不靠陰影。一個畫面裡強調色
（`accent`，靛青）出現不超過三處，`highlight`（赭紅）全站不超過兩處。文字分三層
（`ink` / `ink-muted` / `ink-subtle`），不要更多。襯線給標題、無襯線給正文，`h3` 是
刻意的例外。動效只有三種：進場淡入 320ms、hover 變色 120ms、換頁淡入淡出，全部遵守
`prefers-reduced-motion`。

以上規範只管公開的學術頁面。`/dashboard` 是刻意脫鉤的工具頁，全黑體、講資訊密度，
規範寫在 `docs/DASHBOARD.md` 與 `assets/css/dashboard.css` 開頭。

## 待確認 / 待辦

- 兩位指導教授的英文拼法是用通行拼法填的，尚未經使用者確認：
  `tools/build_pages.py` 最上方的 `ADVISOR_KO_EN`（柯立偉）與 `ADVISOR_CHUANG_EN`（莊鈞翔）
- `public/cv.pdf` 還沒放，放上去之後首頁 Hero 可以加回下載按鈕
- `www.hungyi-tw.net` 沒有設定，直接打會連不上；要的話在 Cloudflare 加一個自訂網域轉址
- Notes 尚未開放，開啟步驟寫在 `public/notes/index.html` 的註解裡
- 開發頁目前只有兩張卡片，使用者還有 `function_insight`、`school-sign-up`、
  `teacher_exam_memo` 等 repo 可以加進去
- 儀表板的動態區塊（專案追蹤、近期截止、系統狀態）結構已備好但 hidden，
  等實驗室電腦的後端接上才會顯示；步驟見 `docs/DASHBOARD.md`
- repo 裡的 `public/favicon.svg` 曾被加上約 7.8 KB 的 C2PA 來源標記中繼資料，
  本地這份是清乾淨的 217 bytes 版本，push 之後線上也會跟著變乾淨

## 語言

使用者偏好繁體中文（台灣用語）回覆，條列不要過度破碎，相關內容整合成完整段落。
