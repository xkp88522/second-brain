---
title: "google/skills：Google 官方開源 Agent Skills 標準技能庫"
date: 2026-12-23
domain: "AI_Tech"
source_type: "active-daily"
source_url: "https://github.com/google/skills"
source_name: "GitHub (google/skills)"
credibility: "S"
practicality: "High"
tags: [Google, Agent-Skills, Antigravity, Gemini-CLI, 開發工具]
distilled_to_skill: "none"
---

# google/skills：Google 官方開源 Agent Skills 標準技能庫

## 極簡結論（30～80 字）
> Google 官方開源（26,837 Stars），提供數百個涵蓋 Cloud、Firebase、Gemini API 與 Android 的精簡 `SKILL.md` 技能包，支援 `npx skills add google/skills` 按需載入以節省 Context。

## 核心重點（最多 3 點）
- **重點 1（按需載入取代長篇 Prompt）**：將繁雜文件濃縮為代理優先的指令、參考檔與程式碼片段，僅在任務觸發時載入，大幅減少 Context 膨脹與 Token 浪費。
- **重點 2（產品級品管與自動化驗證）**：採用嚴格語意化版本控制、自動化 Linter 與驗證檢查，防止語法錯誤、失效 CLI 參數或推理迴圈。
- **重點 3（跨主流代理通用）**：相容於 Antigravity、Gemini CLI、Claude Code 等支援開放 Agent Skills 標準的開發工具。

## 真實性與實用性查核
- **可信度評級**：`S` — Google 官方 GitHub 組織維護，累積 26,837 Stars 並獲官方文件與開發者社群驗證。
- **交叉比對來源**：
  1. [GitHub - google/skills](https://github.com/google/skills) — 官方技能倉庫與安裝指令
  2. [Google Developer Blog / 社群實測](https://github.com/google/skills) — 確認跨 Gemini CLI 與 Claude Code 的按需載入機制
- **潛在偏誤或限制**：技能內容以 Google Cloud、Firebase、Gemini 與 Android 生態為主。
- **實用性評估**：`High` — 可直接安裝使用，其「Linter + 版本控管」亦是維護第二大腦技能庫的極佳標竿。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：將技能庫視為軟體專案管理（語意化版本＋自動化檢查），後續可評估併入 `second-brain-workflow` 或 `sb-opensource-ai-tool-eval`。
- **對應技能**：`無`
