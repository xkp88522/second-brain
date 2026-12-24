---
title: "vercel-labs/skills (find-skills)：讓 AI 代理自動搜尋、安全驗證並安裝開放技能的標準 CLI"
date: 2026-12-25
domain: "AI_Tech"
source_type: "passive-chat"
source_url: "https://github.com/vercel-labs/skills"
source_name: "GitHub (vercel-labs/skills)"
credibility: "S"
practicality: "High"
tags: [Agent-Skills, Vercel, find-skills, skills.sh, MIT]
distilled_to_skill: "sb-find-skills"
---

# vercel-labs/skills (find-skills)：讓 AI 代理自動搜尋、安全驗證並安裝開放技能的標準 CLI

## 極簡結論（30～80 字）
> Vercel Labs 官方開源（MIT，44,945 Stars），提供 `npx skills` CLI 與 `skills.sh` 生態系。其中排名第一（4.7M 安裝）的 `find-skills` 技能可讓 AI 按需搜尋、安全核對星數與來源後引導安裝技能。

## 核心重點（最多 3 點）
- **重點 1（開放技能套件管理 CLI）**：透過 `npx skills find [query]`、`npx skills add <owner/repo@skill>`、`npx skills check` 與 `npx skills update`，跨 Claude Code、Cursor、Antigravity、Gemini CLI 管理 `SKILL.md` 技能。
- **重點 2（排行榜優先與安全驗證規範）**：執行搜尋前先查 `skills.sh` 排行榜；並強制將搜尋結果視為不可信第三方中繼資料，必須核對安裝數（建議 1K+）、官方來源、GitHub 星數（<100 須警覺）與安全稽核狀態。
- **重點 3（顯式確認防誤裝）**：明確禁止在未經使用者明確確認下自動安裝技能或使用 `-y` 跳過確認，並區分專案級（預設）與全域（`-g`）安裝範圍。

## 真實性與實用性查核
- **可信度評級**：`S` — Vercel Labs 官方維護之 MIT 開源專案（44,945 Stars），且直接核對原始碼 `skills/find-skills/SKILL.md` 與 YouTube 短片分享內容完全吻合。
- **交叉比對來源**：
  1. [GitHub - vercel-labs/skills](https://github.com/vercel-labs/skills) — 官方倉庫、MIT 授權與 `skills/find-skills/SKILL.md` 原始規範
  2. [YouTube Shorts - 玉米 AI工具分享](https://www.youtube.com/shorts/G64taHKSvPc) — 展示 `skills.sh` 排行榜第一名 `find-skills`（4.7M 安裝）之實務應用情境
- **潛在偏誤或限制**：本機執行 `npx skills` 需具備 Node.js 環境；第三方社群技能仍存在提示詞注入或惡意指令風險，安裝前須人工檢閱 `SKILL.md`。
- **實用性評估**：`High` — 可直接內化為第二大腦的「技能搜尋與安全安裝守則」，大幅提升擴充代理能力的效率與安全性。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：已完整內化為獨立技能 `sb-find-skills`（含排行榜優先查詢、4 項品質安全驗證、顯式確認安裝與無結果時的 `npx skills init` 引導）。
- **對應技能**：[.agents/skills/sb-find-skills/SKILL.md](../../.agents/skills/sb-find-skills/SKILL.md)
