# Dashboard — 現況與接後端的方式

`/dashboard` 是給使用者自己用的入口頁。目前是**純靜態**的連結啟動器，沒有任何
JavaScript 也完整可用。

這一頁**刻意與個人網站脫鉤**：不用 `tokens.css`、`site.css`、`site.js`，也不用
`build_pages.py` 的 `head()`／`header()`／`FOOTER`，而是自帶
`assets/css/dashboard.css`（自己的 `--d-*` 色彩與尺寸變數、全黑體）和
`assets/js/dashboard.js`（語言／主題切換、時鐘、後端資料）。
個人網站改版不會動到這一頁，反之亦然。語言與主題偏好兩邊共用同一組 localStorage 鍵。這份文件說明它現在長怎樣，以及之後要把後端架在實驗室電腦時
該怎麼接。

## 現況

| 項目 | 狀態 |
| --- | --- |
| 網址 | <https://hungyi-tw.net/dashboard> （`/dash` 會轉過去） |
| 導覽列 | 不放。這是私人頁面，不該出現在學術門面的導覽裡 |
| 搜尋引擎 | `noindex, nofollow` ＋ `robots.txt` 的 `Disallow: /dashboard/` |
| 內容 | 連結磚寫在 `tools/build_pages.py` 的 `DASH_LINKS`（每筆開頭是 icon 名稱與色調，圖在 `DASH_ICONS`，顏色在 `dashboard.css` 的 `--d-i-*`）；三個資料面板寫在 `DASH_PANELS` |
| 資料層 | `public/assets/js/dashboard.js`，`API_BASE = null` 代表靜態模式 |

頂列有一個狀態膠囊：灰點是靜態模式、綠點是已連上後端、橘點是後端沒回應。
資料面板在靜態模式下顯示「接上後端後顯示」的空狀態；某個鍵後端沒給或是空陣列時，
該面板也維持空狀態。

## ⚠️ 先講安全性

`noindex` 只是請搜尋引擎不要收錄，**不等於需要登入**。任何知道網址的人都打得開
`/dashboard`，之後的 `api.hungyi-tw.net` 預設也是公開的。

所以：**不要把不能見光的東西放上去**——受試者資料、未發表的數據、密碼、私人行程細節
都不行。放專案名稱、進度狀態、服務是否在線這種層級的資訊才合適。

如果之後真的需要放敏感內容，正確做法是用 **Cloudflare Access**（Zero Trust → Access →
Applications）把 `/dashboard` 和 API 都圈起來，設成只有你的 Google 帳號能進。那是幾分鐘
的設定，而且不用改任何程式碼。在那之前，請假設這一頁是公開的。

## 接後端的三個步驟

### 1. 實驗室電腦跑一個回傳 JSON 的服務

端點：`GET /dashboard`，回傳下面這個格式。四個鍵都是選用的——沒有的就不要放，
對應的面板會維持空狀態。

```json
{
  "updated": "2026-11-30 21:40",
  "projects": [
    {
      "title": "腦波雜訊特徵萃取",
      "status": "進行中",
      "owner": "神經工程實驗室",
      "due": "2026-12-15",
      "note": "第二批雜訊資料收集中"
    }
  ],
  "deadlines": [
    { "date": "2026-12-01", "title": "研討會摘要投稿", "kind": "投稿", "note": "" }
  ],
  "services": [
    { "name": "實驗室主機", "up": true, "checked": "21:40", "detail": "負載 0.4" }
  ]
}
```

欄位說明：

| 鍵 | 型別 | 說明 |
| --- | --- | --- |
| `updated` | 字串 | 顯示在狀態列。格式不拘，前端原樣顯示 |
| `projects[].title` | 字串 | 專案名稱。缺少時顯示「(未命名)」 |
| `projects[].status` | 字串 | 進行中／卡關／完成，自由字串 |
| `projects[].owner` | 字串 | 單位或負責人，與 status 以 `·` 併排 |
| `projects[].due` | 字串 | 顯示在左欄。沒有的話會退回用 `updated` |
| `projects[].note` | 字串 | 一行補充，可省略 |
| `deadlines[].date` | 字串 | 左欄日期 |
| `deadlines[].kind` | 字串 | 類型標籤，例如「投稿」「報告」 |
| `services[].name` | 字串 | 服務名稱 |
| `services[].up` | 布林 | `false` 顯示「離線」，其餘顯示「正常」 |
| `services[].checked` | 字串 | 最後檢查時間，顯示在左欄 |

每個陣列前端最多只顯示 20 筆，多的會被忽略。前端把所有值當**純文字**插入
（`textContent`），所以後端傳 HTML 進來不會被執行——這是刻意的，不要改成 `innerHTML`。

### 2. 用 Cloudflare Tunnel 把它暴露出來

實驗室電腦不需要公開 IP，也不用動防火牆。在那台電腦上：

```bash
# 安裝（macOS）
brew install cloudflared
# 登入，瀏覽器會開起來選 hungyi-tw.net
cloudflared tunnel login

# 建一條具名隧道
cloudflared tunnel create lab-api
# 把 api.hungyi-tw.net 指到這條隧道（會自動在 Cloudflare 建 DNS 紀錄）
cloudflared tunnel route dns lab-api api.hungyi-tw.net
```

設定檔 `~/.cloudflared/config.yml`：

```yaml
tunnel: lab-api
credentials-file: /Users/<你>/.cloudflared/<tunnel-id>.json

ingress:
  - hostname: api.hungyi-tw.net
    service: http://localhost:8787      # 改成你服務實際的連接埠
  - service: http_status:404
```

```bash
cloudflared tunnel run lab-api
# 確認要讓它開機自動跑：
sudo cloudflared service install
```

後端要允許跨來源讀取，回應加上：

```
Access-Control-Allow-Origin: https://hungyi-tw.net
```

### 3. 前端打開開關

`public/assets/js/dashboard.js` 最上面：

```js
var API_BASE = 'https://api.hungyi-tw.net';
```

然後**一定要重跑產生器**，否則 HTML 引用的還是舊雜湊版本號，瀏覽器會繼續用快取裡的
舊 JS：

```bash
python3 tools/build_pages.py
git add -A && git commit -m "dashboard 接上實驗室後端" && git push
```

CSP 已經在 `public/_headers` 預先放行 `https://api.hungyi-tw.net`，不用再改。

## 失效時會怎樣

後端沒回應、逾時（4 秒）、回傳非 2xx 或不是合法 JSON，都會被接住：狀態點轉成橘色、
顯示「後端無回應」，連結磚照常可用。實驗室電腦關機不會讓這一頁壞掉。

## 要加新連結

改 `tools/build_pages.py` 裡的 `DASH_LINKS`，每筆的欄位順序是：

```python
("中文名稱", "English name", "https://網址", "顯示的網域",
 "中文說明", "English description", "標籤中文", "標籤英文")
```

標籤留空字串就不顯示。網址開頭不是 `https://hungyi-tw.net` 的會自動加
`target="_blank" rel="noopener"`。改完重跑產生器。

## 本機測試

```bash
python3 -m http.server 8000 --directory public
# 開 http://localhost:8000/dashboard/
```

要測動態模式，在實驗室電腦以外的地方可以先用假後端：

```bash
# 另開一個終端機
python3 -m http.server 8787 --directory /tmp/fake-api   # 裡面放一個 dashboard 檔案
```

然後把 `API_BASE` 暫時指到 `http://localhost:8787`（本機測試時 CSP 不適用，因為
`_headers` 只在 Cloudflare 上生效）。
