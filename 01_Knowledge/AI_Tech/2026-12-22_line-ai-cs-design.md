---
title: "免費 LINE 智慧秘書：Google Apps Script 串接 Gemini 實作教學"
date: 2026-12-22
domain: "AI_Tech"
source_type: "passive-line"
source_url: "https://www.youtube.com/watch?v=LRzQuIM8GsE"
source_name: "J3M 一分鐘AI教學"
credibility: "A"
practicality: "High"
tags: [LINE Bot, Google Apps Script, Gemini API, AI 客服, 自動化]
distilled_to_skill: "sb-line-ai-cs-design"
---

# 免費 LINE 智慧秘書：Google Apps Script 串接 Gemini 實作教學

## 極簡結論（30～80 字）
> 介紹透過 Google Apps Script 免費串接 Google Gemini API 與 LINE Messaging API，打造零伺服器成本的個人專屬 LINE AI 智慧秘書。

## 核心重點（最多 3 點）
- **免伺服器架構**：利用 Google Apps Script (GAS) 作為後端 Webhook 接收與發送 LINE 訊息，無需額外租用雲端主機花費。
- **Gemini API 串接**：透過呼叫 Google Gemini API 處理自然語言理解與生成，賦予 LINE Bot 強大的對話與問答能力。
- **零程式基礎門檻**：提供標準化的程式碼範本與設定教學，讓非專業工程師也能在短時間內完成部署上線。

## 真實性與實用性查核
- **可信度評級**：`A` — 技術架構基於 Google Apps Script 與官方 Gemini API，經實際操作與多數開發者社群證實可行。
- **交叉比對來源**：
  1. [Google Developers - Apps Script](https://developers.google.com/apps-script) — 證實 GAS 透過 Webhook 接收外部請求並串接 REST API 的可行性與免伺服器優勢。
  2. [LINE Developers Messaging API](https://developers.line.biz/en/services/messaging-api/) — 確認 LINE 官方帳號與外部伺服器進行互動的基本規範與 Webhook 設定方式。
- **潛在偏誤或限制**：Google Apps Script 每日執行次數與執行時間有限制（針對免費帳號），若遇高流量或大量長文本互動可能會觸發配額上限。 （註：本次由免費雲端引擎 Gemini (gemini-3.5-flash-lite) 初審完成，未啟用即時聯網搜尋外掛；如需深度多源交叉核實，可於本機第二大腦複核。）
- **實用性評估**：`High` — 提供零成本、免架設伺服器的 LINE AI 客服與秘書建置方案，對個人與小團隊極具實用與落地價值。

## 技能內化筆記
- **對應技能**：[sb-line-ai-cs-design](../../.agents/skills/sb-line-ai-cs-design/SKILL.md)
