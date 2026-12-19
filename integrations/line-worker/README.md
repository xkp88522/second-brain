# 📱 官方 LINE 串接「第二大腦雲端全自動查核」設定手冊

完成本設定後，只要你在手機 LINE 傳一段連結、文章摘要或靈感給你的官方帳號：
1. **1 秒內**：Cloudflare Worker 驗證簽章後建立 GitHub Issue，並用免費 Reply API 秒回你「🧠 已收到！」。
2. **約 1 分鐘內**：GitHub Actions 自動呼叫 Gemini API（含 Google Search 聯網查核），完成事實查核、分類歸檔、評估內化新技能、重建網頁並上線至 **https://xkp88522.github.io/second-brain/**，最後透過 LINE 推送極簡結論與卡片直達連結給你！

---

## 步驟 1：取得 LINE Messaging API 金鑰（約 2 分鐘）
1. 打開 [LINE Official Account Manager](https://manager.line.biz/)，點選你新建的官方帳號。
2. 右上角 **設定（Settings）→ Messaging API → 啟用 Messaging API**（建立或選擇 Provider）。
3. 接著前往 [LINE Developers Console](https://developers.line.biz/console/)，點進剛剛對應的 **Messaging API Channel**：
   - 在 **Basic settings** 頁籤複製 **`Channel secret`**。
   - 在 **Messaging API** 頁籤最下方點 **Issue** 產生並複製 **`Channel access token (long-lived)`**。
   - 在 **LINE Official Account features** 建議關閉「自動回應訊息（Auto-reply messages）」，避免每次傳訊息都多跳官方罐頭回覆。

---

## 步驟 2：建立 GitHub Fine-Grained Token 並設定倉庫 Secrets（約 2 分鐘）

### 2-1. 建立給 Cloudflare Worker 用的最小權限 Token
1. 前往 https://github.com/settings/personal-access-tokens/new
2. 設定如下：
   - **Token name**：`second-brain-line-worker`
   - **Repository access**：選擇 **Only select repositories** → 只勾選 `xkp88522/second-brain`
   - **Permissions → Repository permissions → Issues**：選擇 **`Read and write`**（其他權限皆不用開！）
3. 點 **Generate token** 並複製起來（`github_pat_...`）。

### 2-2. 在 GitHub 倉庫填入雲端分析用 Secrets
前往 https://github.com/xkp88522/second-brain/settings/secrets/actions → 點 **New repository secret**，新增以下項目：

| Secret 名稱 | 必填？ | 填入內容 |
| :--- | :---: | :--- |
| `GEMINI_API_KEY` | **必填** | 你的 Google AI Studio API Key（可於 https://aistudio.google.com/apikey 免費申請） |
| `LINE_CHANNEL_ACCESS_TOKEN` | 建議填 | 步驟 1 複製的 LINE Channel access token（用於分析完成後推播結果回 LINE） |
| `LINE_USER_ID` | 建議填 | 你的 LINE User ID（在步驟 4 傳 `/id` 給官方帳號即可一秒取得，再回來補填） |

> 若想更換 Gemini 模型（預設 `gemini-3.5-flash-lite`），可在同一頁的 **Variables** 分頁新增 `GEMINI_MODEL`。

---

## 步驟 3：部署 Cloudflare Worker（免 CLI、網頁貼上 2 分鐘完成）
1. 登入 https://dash.cloudflare.com/ → 左側選單 **Workers & Pages** → **Create** → **Create Worker**。
2. 命名為 `second-brain-line-webhook` → 點 **Deploy**。
3. 點 **Edit code**，將本資料夾中 `worker.js` 的全部內容複製貼上覆蓋，按右上角 **Deploy**。
4. 回到該 Worker 的 **Settings → Variables and Secrets**，逐一新增：

| 變數名稱 | 類型 | 填入內容 |
| :--- | :---: | :--- |
| `GITHUB_REPO` | Text | `xkp88522/second-brain` |
| `SITE_URL` | Text | `https://xkp88522.github.io/second-brain/` |
| `INBOX_LABEL` | Text | `inbox` |
| `LINE_CHANNEL_SECRET` | **Secret** | 步驟 1 的 LINE Channel secret |
| `LINE_CHANNEL_ACCESS_TOKEN` | **Secret** | 步驟 1 的 LINE Channel access token |
| `GITHUB_TOKEN` | **Secret** | 步驟 2-1 產生的 `github_pat_...` |
| `ALLOWED_LINE_USER_IDS` | **Secret** | 先略過，步驟 4 取得自己的 User ID 後再補填！ |

5. 複製該 Worker 的網址（格式如 `https://second-brain-line-webhook.<你的子網域>.workers.dev`）。

---

## 步驟 4：綁定 Webhook 並鎖定你的個人白名單（1 分鐘）
1. 回到 [LINE Developers Console](https://developers.line.biz/console/) → **Messaging API** 頁籤：
   - **Webhook URL**：填入 `https://<你的Worker網址>/webhook` → 點 **Update** → 點 **Verify**（應顯示 `Success`）。
   - 開啟 **Use webhook** 開關。
2. 在手機加你的官方帳號好友，傳送文字：`/id`
3. 官方帳號會立刻回覆你一串 `Uxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`。
4. 把這串 User ID 同時填入：
   - Cloudflare Worker Secret：**`ALLOWED_LINE_USER_IDS`**
   - GitHub Repo Secret：**`LINE_USER_ID`**
5. 完成！現在直接傳一篇新聞連結或想法給你的官方帳號，約 1 分鐘後就會收到查核結果與網頁連結！

---

## 內建 LINE 小指令
- 傳任何連結、文章或靈感 → 自動建立 GitHub Issue 並啟動雲端查核＋更新網頁
- 傳 `/site` 或 `網頁` → 立刻回傳第二大腦網頁連結
- 傳 `/id` → 查詢自己的 LINE User ID
