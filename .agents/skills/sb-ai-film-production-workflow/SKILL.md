---
name: sb-ai-film-production-workflow
description: >-
  Use this skill when designing, structuring, or debugging multi-step AI video,
  short-drama, or visual storytelling pipelines: splitting AI into isolated
  departments (script, art, storyboard, post, QA) to prevent context rot,
  locking character turnarounds and scene assets before video generation, and
  enforcing strict draft-vs-canon version control.
---

# AI 短劇與多部門影視製作工作流 (AI Film Production Workflow)

> 來源：由第二大腦綜合 2 篇高價值 AI 影視與短劇製作實戰筆記（ChatGPT 多部門劇組管理 ＋ Antigravity/Google Flow/Muse 無限畫布工作流）歸納內化。
> 最後更新：2026-12-22

## 適用情境 (When to Use)
- 製作多集數 AI 短劇、長篇視覺故事或跨工具影音專案，需要避免 AI「失憶」與「換鏡變臉」。
- 在 ChatGPT 專案（Projects）、無限畫布（如 Muse）或自動化節點中，規劃編劇／美術／分鏡／後製／品管的多代理協作架構。
- 評估 AI 生片專案的真實算力配額與重抽（抽卡）成本，避免被「零成本」口號誤導。

## 核心原則 / 決策框架

### 1. 多部門隔離視窗分工（Department Isolation）
- 切忌在單一對話視窗從頭做到尾，避免上下文過載導致角色設定遺忘或劇情矛盾。
- 拆分為獨立職責部門並給予模組化初始化指令：**編劇部**、**美術設定部**、**分鏡部**、**後製部**、**品管定稿部（QA/Canon）**。

### 2. 資產先行鎖定一致性（Asset-First Consistency）
- **先鎖資產、再批分鏡、最後生片**：開拍前先產出主角**三視圖（Turnaround）**與固定場景設定（如冷暖雙場景），鎖定為標準參考資產。
- 生成動態影片前，先批量產出各鏡頭**首幀（First Frame）**並人工確認構圖與人物一致性，再呼叫影片引擎（如 Google Flow / Muse）生片。

### 3. 嚴格版本與定稿控管（Draft vs. Canon Gate）
- 明確區分「討論中草稿」與「正式定稿（Canon）」：未經品管部或人工確認定稿的劇本、台詞與數值設定，不得覆蓋核心設定檔。

### 4. 務實算力與配額預算（Realistic Reroll Budgeting）
- 對「零成本全自動」保持警覺：多引擎生片必然存在抽卡重算（reroll）、高解析算力配額與人工微調成本，規劃時須預留配額緩衝與備援引擎。

## 操作檢查清單 (Checklist)
- [ ] 已為編劇、美術、分鏡、後製、品管建立獨立對話／工作區與專屬系統指令。
- [ ] 主角三視圖與關鍵場景已鎖定並作為所有分鏡首幀的統一參考。
- [ ] 已建立正式定稿（Canon）文件，防止討論草稿污染主線設定。
- [ ] 已評估生片重抽率與免費／付費配額上限，並保留人工最終剪輯審核。

## 常見陷阱與反模式 (Anti-Patterns)
- **單一對話包辦全劇**：上下文越長越容易發生角色服裝錯亂、人名遺忘與劇情前後矛盾。
- **跳過三視圖與首幀直接生片**：導致「每切一個鏡頭就換一張臉」，大幅拉高重抽成本與廢片率。
- **高耦合自動化盲信**：多平台介面改版可能導致瀏覽器自動化腳本失效，關鍵定稿環節應保留手動回退路徑。

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
