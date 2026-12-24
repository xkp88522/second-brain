# 🧠 第二大腦 (Second Brain) 系統手冊

本工作區（`P:\03_內容創作與第二大腦\第二大腦`）是一個結合 **主動收集、被動收件、網路事實查核、手機／電腦響應式網頁（GitHub Pages）、跨代理技能內化** 的個人知識作業系統。

---

## 系統架構總覽

```text
P:\03_內容創作與第二大腦\第二大腦\
├── AGENTS.md                  # 第二大腦核心身分與規範（所有代理自動讀取）
├── SKILLS_REGISTRY.md         # 跨代理已學習技能總表（自動維護）
├── config\
│   ├── domains.json           # 5 大領域、關鍵字、RSS 來源與每日收錄額度
│   └── site.json              # 網站標題、GitHub Repo 與收件匣標籤設定
├── 00_Inbox\                  # 被動收集收件匣（GitHub Issues 投遞佇列）
├── 01_Knowledge\              # 依屬性分類之知識庫（AI_Tech / Finance / Psychology / Business / Productivity）
│   └── INDEX.md               # 知識庫總索引（自動維護）
├── 02_Digests\                # 每日 21:00 簡報存檔
├── 03_Templates\              # 知識卡片、每日簡報、靈感與技能範本
├── 04_Ideas\                  # 個人靈感庫（自動顯示在網頁「靈感庫」分頁）
├── 05_External_Designs\       # 外部工具與設計整理（自動顯示在網頁「外部工具」分頁）
├── docs\                      # GitHub Pages 靜態網頁（支援手機與電腦瀏覽，本機也可直接雙擊 index.html 開啟）
├── scripts\                   # 零外部依賴 Python 工具腳本
└── .agents\skills\            # 標準 Agent Skills（同步至 ~/.gemini/config/skills/）
```

---

## 步驟一：將第二大腦網頁上架到 GitHub Pages（約 2 分鐘）

> **貼心提醒**：GitHub 免費方案的 GitHub Pages 需要將 Repository 設為 **Public**（Private Pages 需 GitHub Pro/Team）。如果你只想在本地先預覽，直接雙擊 `P:\03_內容創作與第二大腦\第二大腦\docs\index.html` 就能用瀏覽器開啟！

### 部署步驟
1. 在 GitHub 建立一個新的 Repository（例如命名為 `second-brain`，建議先不要勾選自動建立 README）。
2. 在本機終端機執行（或直接把你的 Repo 網址貼給我，我幫你執行）：
   ```powershell
   cd P:\03_內容創作與第二大腦\第二大腦
   git remote add origin https://github.com/<你的帳號>/<你的Repo名稱>.git
   python scripts/publish_site.py
   ```
3. 打開 GitHub Repository → **Settings** → 左側 **Pages**：
   - **Source**：選擇 `Deploy from a branch`
   - **Branch**：選擇 `main`，資料夾選擇 **`/docs`**，按 **Save**。
4. 等待約 30～60 秒，GitHub 會產生你的專屬網址：
   `https://<你的帳號>.github.io/<你的Repo名稱>/`
   將此網址加入手機主畫面（iOS「加入主畫面」／Android「安裝應用程式／加到主畫面」），就能像 App 一樣在手機與電腦隨時閱讀！

---

## 步驟二：手機／電腦隨時丟連結給我（LINE 官方帳號全自動 ＋ 網頁投遞）

支援兩種零伺服器投遞方式，通通會寫入 GitHub Issues 並由 GitHub Actions 雲端呼叫 Gemini 聯網查核、約 1 分鐘內自動上線網頁：
1. **官方 LINE 傳訊息（最推薦）**：透過 Cloudflare Worker 串接你的官方 LINE，傳網址或文字即可秒回確認，分析完成後再自動 LINE 回報極簡結論與卡片連結！詳細 4 步驟設定請見 [`integrations/line-worker/README.md`](./integrations/line-worker/README.md)。
2. **網頁按鈕投遞**：點擊網頁右上角 **「＋ 投遞連結」** 開啟預填 `inbox` 的 GitHub Issue，送出後同樣會自動觸發雲端查核。
3. **本機同步**：電腦端執行 `python scripts/publish_site.py` 時，會先自動 `git pull --rebase` 拉回雲端自動產出的筆記與技能，並同步到本地全域技能目錄。

---

## 步驟三：啟用每日 21:00 自動排程

我們已更新 **`Second Brain Daily Digest`** 每日排程（台北時間每天 21:00 自動執行）：
1. 拉取 GitHub Issues 收件匣（若有設定）
2. 主動蒐集 5 大領域 RSS 與最新網路新聞，精選 3～5 則
3. 上網交叉比對查核真實性與實用性
4. 分類歸檔至 `01_Knowledge/` 並產生今日簡報至 `02_Digests/`
5. 將高可信度、高實用性精華內化為 `sb-*` 跨代理技能並同步至全域
6. 自動執行 `publish_site.py` 重建網頁並推送到 GitHub Pages

---

## 常用指令

```powershell
# 僅在本機重建網頁（不推送到 GitHub）
python P:\03_內容創作與第二大腦\第二大腦\scripts\publish_site.py --no-push

# 重建索引、同步跨代理技能、重建網頁並自動 commit + push 到 GitHub
python P:\03_內容創作與第二大腦\第二大腦\scripts\publish_site.py
```
