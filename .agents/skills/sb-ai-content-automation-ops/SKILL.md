---
name: sb-ai-content-automation-ops
description: >-
  Use this skill when designing, auditing, or executing an AI-driven content generation pipeline (YouTube/Shorts/Social Media) for solo operators, enforcing rule-based iteration, retention-driven optimization, and anti-abuse scheduling.
---

# AI 內容自動化流水線與錯誤規則沉澱營運法

> 來源：由第二大腦雲端查核高可信度（B）且高實用性（High）知識後內化（整合 2 篇實戰經驗筆記）。
> 最後更新：2026-12-25

## 適用情境 (When to Use)
- Designing automated content pipelines for multi-channel publishing with limited human time.
- Troubleshooting low retention rates or high failure rates in AI-generated video workflows.
- Translating operational failures into persistent AI instruction rules.

## 核心原則 / 決策框架
1. **Human-in-the-loop for decision making**：Humans handle ideation, review, and final quality gates; computers handle 24/7 generation and execution.
2. **Rule-Based Iteration**：Every time an error or sub-optimal output occurs, convert it into an explicit rule within the AI system prompt.
3. **Retention-First Structure**：Optimize the first 6-35% of content based on analytics to prevent early drop-off.
4. **個人經驗＋AI 市場與留言痛點研究（Experience-Grounded Ideation）**：先盤點自身踩過的坑、實戰經驗與專業領域作為獨家差異化核心，再利用 AI 搜尋高流量影片與分析留言區未解痛點，取代盲目模仿或購買高價通用課程。

## 操作檢查清單 (Checklist)
- [ ] Verify AI output constraints (e.g., character anatomy, official fact-checking sources).
- [ ] Check thumbnail clarity on mobile view (short text, high contrast, branded elements).
- [ ] Enforce scheduling rate limits to prevent social platform bans or API quota exhaustions.

## 常見陷阱與反模式 (Anti-Patterns)
- Trap: Expecting AI to magically produce perfect results on the first prompt without a cumulative rulebook. Alternative: Build and maintain a strict SOP rules file.
- Trap: Posting YouTube links directly in main text on Facebook/Threads leading to lower reach. Alternative: Place links in the first comment/reply.

### 增量補充（2026-12-25：擺脫 AI 感：5 個有效優化大模型文字語氣與結構的實戰技巧）
- 原則一：禁用條列式與『首先、其次、總結』等八股過渡詞
- 原則二：嚴格控制單句長度（每句不超過 25 字），落實先結論後原因
- 原則三：透過 Few-shot 範例提供個人原創文字作為語氣錨定點
- **補充檢查點**：
  - [ ] 是否移除了條列式與機械化八股詞彙？
  - [ ] 單句長度是否精簡並優先呈現核心結論？
  - [ ] 是否已提供 Style Anchor 供模型模仿語氣？
- **補充避坑提醒**：
  - 陷阱：未對模型進行語氣約束導致產出大量生硬條列，替代做法：於系統提示詞直接內建短句與口語段落規範。

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
