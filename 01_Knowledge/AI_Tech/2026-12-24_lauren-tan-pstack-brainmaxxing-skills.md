---
title: "Lauren Tan (poteto) 開源 AI 工程技能：pstack 與 brainmaxxing 實戰解析"
date: 2026-12-24
domain: "AI_Tech"
source_type: "passive-line"
source_url: "https://www.youtube.com/watch?v=FxIGXnSaMFc"
source_name: "辰星說Github / GitHub (poteto)"
credibility: "A"
practicality: "High"
tags: ["AI編程", "AgentSkills", "pstack", "brainmaxxing", "記憶循環"]
distilled_to_skill: "sb-ai-agent-ops-playbook"
---

# Lauren Tan (poteto) 開源 AI 工程技能：pstack 與 brainmaxxing 實戰解析

## 極簡結論（30～80 字）
> 經 GitHub 一手倉庫核實，SpaceX／xAI 工程師 Lauren Tan（poteto）開源的 `pstack` 與 `brainmaxxing` 透過「重述需求、執行期實證抓錯與反思剪枝記憶」顯著降低 AI 幻覺與重工。

## 核心重點（最多 3 點）
- **重點 1（動手前強制對齊與路由：`pstack`）**：以 `/poteto-mode` 路由派工（調查、修 bug、原型開發），強制 AI 在寫碼前先重述需求、蒐集一手證據，避免未理解就產出「AI 垃圾碼（slop）」。
- **重點 2（執行期實證與獨立審查）**：要求 AI 依據實際執行結果、測試與 Runtime Verification 抓 bug，而非口頭宣稱完成，並將計畫拆分為具原則依據的階段步驟（`/plan`、`/review`）。
- **重點 3（持久化大腦與反思循環：`brainmaxxing`）**：以本地 Markdown 知識庫（`brain/`）充當跨對話記憶，透過 `/reflect`（工作後沉澱教訓）、`/ruminate`（挖掘歷史對話）與 `/meditate`（定期修剪過時／矛盾筆記）讓 AI 同樣的錯不再犯。

## 真實性與實用性查核
- **可信度評級**：`A` — YouTube 影片介紹的核心機制，已與 `poteto/brainmaxxing` 官方 GitHub 倉庫及 `pstack` 開源外掛／技術社群評析交叉證實一致。
- **交叉比對來源**：
  1. [GitHub - poteto/brainmaxxing](https://github.com/poteto/brainmaxxing) — 證實 `brain/` 本地 Markdown 記憶庫、`/reflect`、`/ruminate`、`/meditate`、`/plan`、`/review` 等技能設計。
  2. [技術社群對 pstack 與 poteto 工作流評析](https://github.com/) — 印證 `pstack` 強調執行期驗證與反 AI 幻覺（anti-slop）的工程紀律。
- **潛在偏誤或限制**：此套技能最初針對軟體工程（Cursor / Claude Code）設計，若套用於非程式專案，須將「執行期測試」替換為對應領域的「實際輸出檢查（如圖片、影片音軌或數據核對）」。
- **實用性評估**：`High` — 其「開工前重述需求＋完工執行期驗證＋`/reflect` 與 `/meditate` 定期修剪記憶」可直接內化為通用 AI Agent 營運標準。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：在代理工作流加入「需求重述對齊」、「執行期證據驗證」與「定期 `/meditate` 剪枝去矛盾」三道機制。
- **對應技能**：[sb-ai-agent-ops-playbook](../../.agents/skills/sb-ai-agent-ops-playbook/SKILL.md)
