---
title: "張耐德（Ned）：30 分鐘免費自架開源 LINE AI 客服機器人（line-ai-cs）"
date: 2026-12-19
domain: "AI_Tech"
source_type: "passive-line"
source_url: "https://nedc.tw/notes/line-ai-customer-service/"
source_name: "張耐德 Ned（nedc.tw）"
credibility: "A"
practicality: "High"
tags: [LINE-Bot, AI客服, 開源, Railway, Reply-API, 轉真人機制]
distilled_to_skill: "sb-line-ai-cs-design"
---

# 張耐德（Ned）：30 分鐘免費自架開源 LINE AI 客服機器人（line-ai-cs）

## 極簡結論（30～80 字）
> 開源與技術細節經交叉查核屬實：以單檔 Node.js＋Railway 部署 LINE AI 客服，嚴格限定僅依店家資料作答、走免費 Reply API 控費，並內建轉真人通知與 30 分鐘靜默機制，小店多可落在免費額度內。

## 核心重點（最多 3 點）
- **嚴格防幻覺邊界**：系統提示詞明文限制只根據店家自行撰寫的 `SHOP_INFO` 作答，資料沒寫（如未列菜單或庫存）一律回覆不確定並引導找真人，杜絕 AI 亂報價引發客訴。
- **閉環式轉真人設計**：客人輸入「真人／專人」時，除回覆已通知外，立即透過 Push API 推播客人名稱與最後對話給店家，並對該客人自動靜默 30 分鐘讓真人接手，避免「說已通知卻沒人接」或機器人搶話。
- **極致低成本結構**：日常問答全走完全免費、不計則數的 LINE Reply API，僅轉真人通知才消耗每月 Push 額度；無資料庫設計降低隱私風險，搭配 Railway 閒置休眠與 Gemini 免費額度，小店幾乎零成本。

## 真實性與實用性查核
- **可信度評級**：`A` — 作者公開 MIT 開源碼（`github.com/nedctw/line-ai-cs`）與 2026-12-16 實測紀錄，且 LINE Reply/Push 計費規則與 Railway 計費／休眠機制皆獲官方與獨立資料交叉證實。
- **交叉比對來源**：
  1. [張耐德原文筆記 — 免費自己架 LINE AI 客服機器人](https://nedc.tw/notes/line-ai-customer-service/) — 核實開源專案、防幻覺實測、30 分鐘靜默機制與完整環境變數步驟。
  2. [LINE Messaging API 官方與開發者文件](https://developers.line.biz/) — 證實透過 `replyToken` 回覆訊息完全免費且不計入每月額度，主動 Push Message 才計入官方帳號方案額度。
  3. [Railway 官方定價與休眠機制](https://railway.com/) — 證實按秒計費與免費額度／閒置休眠特性，輕量無狀態 Node.js 服務可維持低用量。
- **潛在偏誤或限制**：
  - **推薦連結揭露**：文中 Railway 連結為作者推薦碼（作者已透明標註）。
  - **免費額度會變動**：Railway 試用／免費方案與 Gemini 免費額度政策可能隨時間調整，高流量商家仍需評估付費成本與 Railway 冷啟動延遲。
  - **無資料庫限制**：不存長期對話記憶，較適合常見問答型小店，不適合需查即時庫存或訂單系統的大型電商。
- **實用性評估**：`High` — 其中的「知識邊界防幻覺、轉真人＋靜默窗口、Reply 優先控費、單用戶限流」是實作商用 LINE AI 客服的黃金設計模式，可直接抽象成通用技能。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：Grounded-Only 嚴格知識邊界、轉真人通知＋靜默接管窗口、Reply-First 零費用架構、單用戶防暴衝限流。
- **對應技能**：[sb-line-ai-cs-design](../../.agents/skills/sb-line-ai-cs-design/SKILL.md)
