---
title: "兩台電腦的 Claude 分工接力：隨身筆電派工 × 24 小時工廠機執行"
date: 2026-12-19
domain: "Productivity"
source_type: "passive-line"
source_url: "https://www.youtube.com/watch?v=VSWF5vDsk40"
source_name: "YouTube 實戰分享（VSWF5vDsk40）"
credibility: "B"
practicality: "High"
tags: [Claude-Code, 多機協作, 自動化工作流, 非同步派工, 生產力]
distilled_to_skill: "sb-ai-agent-ops-playbook"
---

# 兩台電腦的 Claude 分工接力：隨身筆電派工 × 24 小時工廠機執行

## 極簡結論（30～80 字）
> 實戰模式具高度參考價值：將 AI 工作流拆成「隨身筆電負責思考與開派工單」及「24 小時常駐主機負責背景執行」，可大幅釋放個人等待時間；惟實作須嚴格控管同步衝突、執行權限與遠端安全。

## 核心重點（最多 3 點）
- **硬體角色解耦（想 vs. 做）**：隨身筆電輕便但效能與續航有限，只負責發想、討論、決策與撰寫派工單；家中／辦公室 24 小時不休眠的主機（如 Mac mini 或桌機）當作「工廠機」，專職跑耗時研究、程式建置與自動化任務。
- **以標準化派工單與共享倉庫接力**：兩台機器透過 Git、檔案同步（如 Syncthing）或通訊頻道傳遞結構化派工單，由工廠機上的代理讀取共用的 Skills 與規則檔完成背景作業並回傳成果。
- **與雲端無伺服器派工同構**：若不想維護 24 小時實體主機，也能用「手機 LINE 派工 → GitHub Issues 派工單 → GitHub Actions 雲端執行 → 本機 Git 同步」達成同等非同步接力效果。

## 真實性與實用性查核
- **可信度評級**：`B` — 核實原片內容及開發者社群近期廣泛採用的「本地常駐執行機（Always-on Runner）＋ 遠端派工」實務經驗，邏輯合理且可重現；屬創作者經驗分享，實際效益取決於任務可非同步化程度。
- **交叉比對來源**：
  1. [YouTube 原片 — 一台 24 小時開著｜兩台電腦的 Claude 怎麼分工接力](https://www.youtube.com/watch?v=VSWF5vDsk40) — 核實「筆電負責想與派工、24H 工廠機負責做」以及派工單與實戰踩坑分享。
  2. [開發者社群 Claude Code 遠端／多機自動化案例](https://www.anthropic.com/) — 獨立佐證利用 Git、背景排程與遠端通訊觸發本地或雲端代理執行長任務已成為主流個人自動化模式。
- **潛在偏誤或限制**：
  - **維運與安全風險**：24 小時開機存在 Git 同步衝突、代理無人看守下誤刪檔案或無限重試燒額度風險，必須搭配最小權限白名單與 Draft-First／分支隔離機制。
  - **硬體門檻非必須**：若任務偏輕量（如知識查核、摘要、靜態網頁發布），使用雲端免費額度（如 GitHub Actions）比養一台 24 小時電腦更省電且免維護。
- **實用性評估**：`High` — 「思考／決策端」與「非同步執行端」解耦是個人 AI 系統擴張的核心原則，已增量內化至 `sb-ai-agent-ops-playbook`。

## 技能內化筆記（若具備高度複用價值）
- **可抽象化的方法論 / 規則 / 檢查清單**：思考端（前端派工）與執行端（24H 常駐機或雲端 Actions）解耦架構，搭配結構化派工單、Git 同步與無人值守安全護欄。
- **對應技能**：[sb-ai-agent-ops-playbook](../../.agents/skills/sb-ai-agent-ops-playbook/SKILL.md)（已增量更新）
