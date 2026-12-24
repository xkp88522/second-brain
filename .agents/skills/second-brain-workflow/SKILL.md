---
name: second-brain-workflow
description: >-
  Use this skill to operate the user's Second Brain (第二大腦) workflow in P:\03_內容創作與第二大腦\第二大腦:
  daily active news collection across 5 domains, processing user-submitted links from
  GitHub Issues inbox or chat, web fact-checking & practicality analysis, ultra-concise
  summarization, building & publishing the responsive GitHub Pages website (mobile/desktop),
  and distilling high-value insights into reusable cross-agent skills.
---

# Second Brain Workflow (第二大腦標準作業技能)

本技能定義「第二大腦」的完整端對端執行流程。所有路徑皆以工作區根目錄 `P:\03_內容創作與第二大腦\第二大腦` 為基準。

---

## 工作流 A：每日例行作業（主動收集 ＋ 被動收件匣 ＋ 查核建站 ＋ GitHub 發布 ＋ 內化）

適用情境：每日 21:00 排程自動觸發，或使用者說「執行今日第二大腦」、「跑每日收集」、「整理今天的新知並更新網頁」。

### Step 1：收集（主動 ＋ 被動）
1. **拉取 GitHub Issues 被動投遞的連結與筆記**（若已綁定 GitHub Repo）：
   ```powershell
   python P:\03_內容創作與第二大腦\第二大腦\scripts\github_inbox.py pull
   ```
   檢查 `00_Inbox/queue.json` 內所有 `status == "pending"` 的項目（使用者主動投遞的連結皆優先納入本日處理）。
2. **主動抓取各領域候選新聞**：
   ```powershell
   python P:\03_內容創作與第二大腦\第二大腦\scripts\rss_collector.py --hours 36 --limit 4
   ```
   若 RSS 結果不足或需補充最新繁中／即時重大新聞，搭配 `search_web` 依 `config/domains.json` 的 `search_queries` 進行補充搜尋。
3. **篩選與去重**：
   - 讀取 `01_Knowledge/INDEX.md`，排除已收錄過的相同主題或網址。
   - 從主動候選中精選出 **3～5 則** 最具資訊密度、原創性與影響力的新知（優先兼顧不同領域，避免全部集中在單一領域）。
   - 被動收件匣的待處理項目不佔主動額度，一併納入處理。

### Step 2 & 3：網路交叉查核與分類整理
針對每一則入選內容，執行嚴格查核（標準詳見 [fact-check-rubric.md](./references/fact-check-rubric.md)）：
1. **上網交叉比對**：使用 `search_web` 查證核心主張、數據、時間點，搜尋是否有：
   - 原始一手來源（官方公告、論文、財報、研究報告）。
   - 至少 1～2 個獨立第三方媒體或專家的佐證、引用或反駁。
2. **評定分數**：
   - **可信度（Credibility）**：`S` / `A` / `B` / `C` / `D`
   - **實用度（Practicality）**：`High` / `Medium` / `Low`
3. **分類歸檔**：
   - 依內容主屬性決定資料夾：`AI_Tech`、`Finance`、`Psychology`、`Business`、`Productivity` 或 `Uncategorized`。
   - 參照 `03_Templates/knowledge-note.md`，將筆記寫入：
     `01_Knowledge/<Domain>/YYYY-MM-DD_<short-english-slug>.md`
   - **極簡結論**必須控制在 **30～80 字** 以內，直指核心事實、查核結果與行動意義。
4. **清佇列**：
   - 若該條目來自 `00_Inbox/queue.json`，執行標記完成：
     `python P:\03_內容創作與第二大腦\第二大腦\scripts\github_inbox.py mark-done --ids <id1,id2>`

### Step 4：總結與每日簡報
1. 參照 `03_Templates/daily-digest.md`，撰寫今日簡報至 `02_Digests/YYYY-MM-DD.md`。

### Step 5：主動整理並內化為跨代理技能（Proactive Merge-First）
1. **巡檢全部未內化的合格知識卡片**（包含本日新增與先前由雲端／手動歸檔者）：
   ```powershell
   python P:\03_內容創作與第二大腦\第二大腦\scripts\audit_undistilled.py
   ```
2. **主動內化門檻**：
   - 凡滿足 **`credibility` ∈ {S, A, B}** 且 **`practicality` ∈ {High, Medium}** 的知識卡片，皆**主動整理並內化**為可複用的操作原則、檢查清單或選型準則。
   - **安全護欄**：`credibility` 為 `C` / `D` 或 `practicality == Low`（如無法解析連結、純八卦雜訊）嚴禁內化為技能。
3. **內化步驟（優先增量整併，避免技能碎片化）**：
   1. 讀取 `SKILLS_REGISTRY.md` 與 `.agents/skills/sb-*`：若已有相近主題技能，直接增量更新其 `SKILL.md`（補充新原則／檢查點／反模式）與 `references/sources.md`。
   2. 若為全新主題，參照 `03_Templates/distilled-skill.md` 建立：
      - `.agents/skills/sb-<topic-slug>/SKILL.md`
      - `.agents/skills/sb-<topic-slug>/references/sources.md`
   3. 回填對應知識卡片 frontmatter 的 `distilled_to_skill: "sb-<topic-slug>"` 並更新文末「技能內化筆記」連結。

### Step 6：一鍵更新索引、同步跨代理技能、重建網頁並發布至 GitHub Pages
執行發布管線腳本：
```powershell
python P:\03_內容創作與第二大腦\第二大腦\scripts\publish_site.py
```
此腳本會依序自動完成：
1. `update_index.py` → 更新 `01_Knowledge/INDEX.md`
2. `sync_skills.py` → 同步所有技能至 `~/.gemini/config/skills/` 並更新 `SKILLS_REGISTRY.md`
3. `build_site.py` → 將知識庫、每日簡報、靈感庫（`04_Ideas`）、外部工具（`05_External_Designs`）與技能庫編譯成 `docs/data.js` 與 `docs/data.json`
4. `git add / commit / push` → 若已綁定 GitHub remote `origin`，自動推送更新 GitHub Pages（未綁定時僅完成本機建置並安全回報）。

---

## 工作流 B：即時處理單筆連結、靈感或外部工具整理

適用情境：使用者在對話中直接貼一個連結／文章／靈感，或說「幫我收錄剛剛在 GitHub 投遞的連結」。

1. 若使用者提及 GitHub 收件匣，先執行 `python P:\03_內容創作與第二大腦\第二大腦\scripts\github_inbox.py pull` 讀取 `00_Inbox/queue.json`。
2. 閱讀該連結內容（或以 `search_web` 查詢其內容與背景）。
3. 依工作流 A 的 **Step 2 & 3** 完成網路查核、評級、分類歸檔（若屬靈感歸至 `04_Ideas/`，屬工具清單歸至 `05_External_Designs/`）。
4. 判斷是否達標需執行 **Step 5**（內化技能）。
5. 執行 `python P:\03_內容創作與第二大腦\第二大腦\scripts\publish_site.py` 更新網頁並同步至 GitHub Pages。
6. 回覆使用者 **極簡結論＋可信度評級＋存檔路徑＋網頁更新狀態**。

---

## 驗證檢查清單（每次執行結束前確認）
- [ ] 每則歸檔的新知卡片皆有外部交叉比對來源與 `S/A/B/C/D` 評級。
- [ ] 已執行 `publish_site.py`（確認 `INDEX.md`、`SKILLS_REGISTRY.md`、`~/.gemini/config/skills/`、`docs/data.js` 皆已同步更新，並視設定推送至 GitHub）。
