---
name: sb-line-ai-cs-design
description: >-
  Use this skill when designing, reviewing, or deploying a low-cost LINE Official Account
  AI customer service bot or Messaging API automation: enforcing strict knowledge-base
  grounding to prevent hallucinations, implementing human handoff with cooldown windows,
  minimizing LINE message fees via Reply-First architecture, and adding anti-abuse rate limits.
---

# LINE AI 客服與低成本機器人設計原則 (LINE AI Customer Service Design)

> 來源：由第二大腦交叉查核開源實作 `nedctw/line-ai-cs`、LINE Messaging API 計費規範與輕量雲端託管實務後內化（可信度 `A`｜實用度 `High`）。
> 最後更新：2026-12-22

## 適用情境 (When to Use)
- 為小店、工作室、診所或個人品牌設計 LINE 官方帳號 AI 自動回覆客服。
- 審查 LINE Messaging API 機器人架構，降低月費成本與 AI 幻覺客訴風險。
- 設計「AI 自動回覆」與「真人客服接手」之間的交接流程。

## 核心原則 / 決策框架

### 1. 嚴格知識邊界（Grounded-Only 防幻覺）
- 在 System Prompt 中寫死「**僅能根據提供的店家資料（`SHOP_INFO`）作答**」。
- 凡資料未明確記載的價格、庫存、預約名額、客製規則，**禁止臆測回答「有」或「沒有」**，必須統一回覆不確定並引導轉接真人。

### 2. 閉環式轉真人與靜默接管窗口（Human Handoff + Cooldown）
- 觸發條件：客人輸入關鍵字（如「真人」「專人」「客服」）或 AI 判斷超出知識邊界。
- 必須同時執行三個動作，缺一不可：
  1. 用免費 Reply API 回覆客人「已通知專人協助」。
  2. 用 Push API 主動推播一則通知給店家本人（附**客人顯示名稱＋最後幾句對話**）。
  3. 啟動**靜默窗口（建議 30 分鐘）**：期間機器人不再回覆該客人，讓真人於 LINE 後台順暢接手不搶話。

### 3. Reply-First 零費用控費架構
- **Reply Message（使用 `replyToken`）完全免費且不計入每月額度**：所有常規一問一答、指令回覆皆應走 Reply API。
- **Push Message 計入每月免費／付費額度**：僅保留給真正需要主動觸發的通知（例如轉真人告警、非同步長任務完成回報）。
- 關閉 LINE 官方帳號內建的「自動回應訊息」，開啟「聊天」模式以利真人隨時介入。

### 4. 輕量無狀態與防暴衝護欄
- 單純 FAQ 客服可採無資料庫架構（不保存客人歷史對話），大幅降低個資風險與託管費用。
- 必備安全機制：驗證 `X-Line-Signature`（HMAC-SHA256）、加上單用戶頻率限制（例如每 10 分鐘上限 20 則），防止惡意洗訊息燒爆 AI API 額度。

## 操作檢查清單 (Checklist)
- [ ] System Prompt 已明文禁止臆測資料外的價格、庫存與承諾。
- [ ] 轉真人流程包含「回覆客人 ＋ 推播通知店家 ＋ 靜默 30 分鐘」完整閉環。
- [ ] 常規回覆全部使用 `replyToken`（Reply API），不浪費 Push 額度。
- [ ] 已驗證 `X-Line-Signature` 簽章，並設定單用戶請求頻率上限。
- [ ] LINE Official Account Manager 已關閉內建「自動回應訊息」並開啟「聊天」。

## 常見陷阱與反模式 (Anti-Patterns)
- **假轉真人**：只回客人「已幫您轉接專人」卻沒有推播通知店家，造成客人乾等，體驗比沒有 AI 更糟。
- **機器人搶話**：真人已接手對話，機器人仍持續插嘴回覆，必須靠靜默窗口隔離。
- **把常規回覆寫成 Push API**：很快耗盡每月免費 200 則額度，平白產生訊息帳單。

### 增量補充（2026-12-22：免費 LINE 智慧秘書：Google Apps Script 串接 Gemini 實作教學）
- 原則一：利用 Google Apps Script 建立免伺服器的 Webhook 後端
- 原則二：妥善控管免費 API 呼叫額度與執行逾時限制
- **補充檢查點**：
  - [ ] 確認 LINE Messaging API 的 Channel Access Token 與 Secret 設定正確
  - [ ] 檢查 Google Apps Script 部署權限是否設為「任何人皆可存取」
- **補充避坑提醒**：
  - 陷阱：忽略 GAS 執行時間限制導致大量併發時請求逾時，應適當簡化對話上下文

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
