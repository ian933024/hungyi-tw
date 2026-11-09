# 換到另一台電腦

這份文件說明怎麼把這個專案搬到新電腦，並在上面設定好 GitHub，讓 Claude Code 可以
直接接手開發與部署。

整個專案就是一個資料夾，沒有資料庫、沒有 `node_modules`、沒有本機設定檔，所以搬移
本身很單純。真正需要做的只有 GitHub 的身分認證。

---

## 一、把檔案搬過去

### 方式 A：從 GitHub clone（推薦）

repo 就是這個專案的唯一真實來源，所以在新電腦上一行就夠：

```bash
git clone https://github.com/ian933024/hungyi-tw.git
cd hungyi-tw
```

**前提是這份 `CLAUDE.md` 與 `docs/` 已經推上去了。**如果你是先拿到 zip 才看到這段，
表示還沒推，請先用方式 B，之後在新電腦上 commit 並 push，以後就能一行 clone。

### 方式 B：用 zip 搬

解壓縮之後資料夾裡**沒有 `.git/`**（zip 不含版本紀錄），所以要重新接上遠端：

```bash
cd hungyi-tw.net
git init -b main
git remote add origin https://github.com/ian933024/hungyi-tw.git
git fetch origin main
git reset --mixed FETCH_HEAD        # 讓本地檔案對上遠端的版本紀錄
git branch -u origin/main main
git status                          # 這裡會列出與遠端不同的檔案，就是新增的那些
```

`git status` 應該會顯示 `CLAUDE.md`、`docs/` 和 `public/favicon.svg` 有變動——這些
正是還沒推上去的東西。確認無誤後：

```bash
git add -A
git commit -m "加入 CLAUDE.md 與換機文件，清掉 favicon 的中繼資料"
git push
```

---

## 二、設定 GitHub 認證

新電腦第一次 `git push` 一定會卡在認證。GitHub 從 2021 年起不接受帳號密碼，必須用
下面三種之一。**選一種就好**，由簡到繁排列。

### 方法 1：GitHub CLI（最簡單，推薦）

```bash
# macOS
brew install gh
# Windows
winget install GitHub.cli
# Ubuntu/Debian
sudo apt install gh

gh auth login
```

依序選 `GitHub.com` → `HTTPS` → `Yes`（用 gh 當 git 的認證工具）→
`Login with a web browser`，瀏覽器會開起來要你貼一組代碼，貼完就好。

之後 `git push` 就不會再問你任何事。

### 方法 2：SSH 金鑰（一次設定，長期最省事）

```bash
ssh-keygen -t ed25519 -C "ian933024@gmail.com"
# 一路按 Enter 用預設路徑；passphrase 可留空
cat ~/.ssh/id_ed25519.pub
```

把印出來的那一整行複製，到 GitHub 的
**Settings → SSH and GPG keys → New SSH key** 貼上、存檔。

然後把這個 repo 的遠端改成 SSH：

```bash
git remote set-url origin git@github.com:ian933024/hungyi-tw.git
ssh -T git@github.com     # 出現 "Hi ian933024!" 就成功了
```

### 方法 3：Personal Access Token（臨時用）

GitHub → **Settings → Developer settings → Personal access tokens →
Fine-grained tokens → Generate new token**，設定：

| 欄位 | 值 |
| --- | --- |
| Token name | 隨意，例如 `macbook-hungyi-tw` |
| Expiration | 建議 90 天以內 |
| Repository access | **Only select repositories** → `ian933024/hungyi-tw` |
| Permissions → Repository → **Contents** | **Read and write** |

其他權限都不要給。Metadata 會自動附帶唯讀，那是 GitHub 強制的。

產生後把 `github_pat_...` 存起來（只會顯示一次）。push 時帳號填 GitHub 使用者名稱、
密碼欄貼 token。要讓系統記住：

```bash
git config --global credential.helper osxkeychain   # macOS
git config --global credential.helper manager       # Windows
git config --global credential.helper store         # Linux（明文存檔，自行斟酌）
```

> Token 會過期。如果某天 push 突然失敗說認證錯誤，多半就是過期了，重新產一個即可。

### 設定提交身分

不管用哪種方法，第一次在新電腦 commit 前要設好身分，否則 commit 作者會是亂的：

```bash
git config --global user.name "余竑毅"
git config --global user.email "ian933024@gmail.com"
```

---

## 三、Cloudflare 不需要在新電腦做任何事

這點常被誤會，所以特別寫清楚：**部署是由 GitHub 觸發的，不是從你的電腦推上去的。**

Cloudflare Pages 專案 `hungyi-tw` 已經連上 `ian933024/hungyi-tw` 的 `main` 分支。
你在任何一台電腦 push 之後，Cloudflare 收到 webhook 就會自己建置、自己上線。新電腦
不用登入 Cloudflare、不用裝 wrangler、不用任何金鑰。

唯一需要 wrangler 的情況，是你想在本機測試 `functions/` 底下的動態端點：

```bash
npx wrangler pages dev public      # 不需要登入，純本機模擬
```

真的要從指令列手動部署（正常情況不需要）才要 `npx wrangler login`。

---

## 四、搬完之後的驗證清單

在新電腦上依序跑一遍：

```bash
# 1. 版本紀錄接上了
git log --oneline -3
git status                        # 應該是乾淨的，或只有你預期的變動

# 2. 遠端設定正確
git remote -v                     # 應指向 ian933024/hungyi-tw

# 3. 產生器跑得動（需要 Python 3，macOS 內建）
python3 tools/build_pages.py
git status                        # 重跑後應該沒有任何變動，有變動表示版本不同步

# 4. 本機能預覽
python3 -m http.server 8000 --directory public
# 瀏覽器開 http://localhost:8000 ，檢查：
#   - 右上角 EN / 中文 切換正常，不會兩種語言同時出現
#   - 右上角 DARK / LIGHT 切換正常
#   - 五個頁面都連得到

# 5. push 通得過（做一個無害的改動測試）
git commit --allow-empty -m "測試新電腦的推送權限"
git push

# 6. 一分鐘後確認線上站還活著
curl -s -o /dev/null -w "%{http_code}\n" https://hungyi-tw.net/
curl -s https://hungyi-tw.net/api/ping
```

第 3 步特別重要：**重跑產生器後如果有檔案變動，表示 repo 裡的 HTML 跟產生器的輸出
對不上**，多半是誰手動改過 HTML 沒同步回 `build_pages.py`。先弄清楚原因再 push。

---

## 五、舊電腦的收尾

搬完之後，舊電腦上的這些東西可以處理掉：

- `~/Documents/hungyi-tw.net/` 可以刪掉或留著當備份，不影響線上站
- 如果當初為了讓 AI 代理 push 而產生過 fine-grained token，記得到
  **Settings → Developer settings → Personal access tokens** 撤銷（過期的也可以順手刪）
- Cloudflare 與 GitHub 的授權都綁在帳號上，不綁電腦，不需要動

---

## 六、需要 Claude Code 知道的事

專案根目錄的 `CLAUDE.md` 已經寫好了接手須知：架構、三條容易踩的規則（資源快取版本號、
雙語成對、共用區塊改產生器）、不要做的事、待辦清單。在新電腦第一次叫 Claude Code 之前，
確認那個檔案在。

設計規範在 `docs/design-system.md`，是這個網站的品牌書——語氣、色彩、排版、動效的完整
約束。改任何視覺的東西之前應該先讀它。
