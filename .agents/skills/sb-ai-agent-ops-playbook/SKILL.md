---
name: sb-ai-agent-ops-playbook
description: >-
  Use this skill when designing, auditing, or rolling out practical AI Agent workflows
  for solo operators or small teams: prioritizing which business process to automate first,
  defining an agent's data/blueprint/schedule/reporting spec, implementing Draft-First
  human-in-the-loop learning loops, or designing model-agnostic shared memory architectures.
---

# AI Agent 實戰導入與營運架構 (AI Agent Ops Playbook)

> 來源：由第二大腦綜合 Dan Martell《How to Build a 1-Person Business with AI Agents》實務框架與 Anthropic《Building Effective Agents》工程指南交叉查核後內化。
> 最後更新：2026-12-23

## 適用情境 (When to Use)
- 規劃個人或小型團隊的 AI Agent 自動化藍圖，決定「先做哪一個 Agent」。
- 撰寫單一 AI Agent 的規格書、工作流與安全審核機制。
- 將隱性個人經驗（回信風格、客戶交付流程）萃取為 AI 可執行的 SOP。
- 避免工具鎖定（Vendor Lock-in），建立跨模型通用的記憶與知識底座。

## 核心原則 / 決策框架

### 1. 導入優先順序（Replacement Ladder）
切忌在接單能力未穩前先做行銷自動化，應按瓶頸順序逐步推進：
1. **收件匣與行事曆（Inbox & Admin）**：先自動化郵件分類、草擬與排程，立即釋放決策者的核心專注時間。
2. **客戶交付（Delivery & Onboarding）**：自動化歡迎信、需求收集、專案建檔與 FAQ，確保客戶付款後最短時間取得首個成果。
3. **行銷名單與內容（Marketing）**：每日自動蒐集名單或從實戰問題提煉內容主題，由人工檢核品質。
4. **銷售輔助（Sales）**：協助資格初篩、背景調查與演練，高價值成交保留給真人（**注意**：涉外呼／語音開發須先確認當地電信與個資法規）。

### 2. 單一職責 Agent 四要素規格（4-Pillar Spec）
遵循「一個 Agent 只做好一件事（Narrow Scope）」，上線前必須明確定義四項要件：
1. **資料（Data）**：專屬一手語料（歷史信件、通話紀錄、範本、客戶偏好），而非泛用提示詞。
2. **藍圖（Blueprint / Workflow）**：明確觸發條件、執行步驟與可驗證的完成定義（Definition of Done）。
3. **排程（Schedule）**：固定頻率或事件驅動（例如每日固定時段批次處理），而非全時無約束空轉。
4. **回報（Reporting）**：產出精簡摘要清單（已完成／待人工審核／異常卡點），讓操作者能快速介入修正。

### 3. Draft-First 差異學習循環（Human-in-the-Loop）
對高風險或主觀性強的任務（對外發信、財務、發布內容），必須採用審核閘門（Approval Gate）：
1. **階段一（純草稿）**：Agent 只產出草稿，嚴禁直接送出。
2. **階段二（差異回饋）**：操作者修改並寄出後，定期讓 Agent 比對「Agent 原稿 vs. 人工最終版」的差異。
3. **階段三（規則沉澱）**：將差異歸納為明確規則寫入該 Agent 的設定／規範檔，穩定後再逐步提高自動化權限。

### 4. 訪談式 SOP 萃取法（Interview-to-SOP）
當使用者說不出完整作業流程時，採「一次問一題」反向訪談：
- 依時間軸逐題追問：「從事件觸發到交付第一個成果，中間每個動作是什麼？」
- 將回答整理成步驟清單，並明確標記每個步驟屬於 **「必須真人判斷」** 或 **「可交由自動化執行」**。

### 5. 資料與記憶主權（Model-Agnostic Shared Brain）
- 所有規則、範本、客戶洞察與回饋紀錄必須以純文字／Markdown 結構化存放在自有目錄（如知識庫與技能檔），不可鎖死在單一 AI 平台的私有記憶中。
- 讓不同職能的 Agent 讀寫同一個共享知識底座（例如：銷售／客服紀錄的常見疑慮 → 直接供給行銷／內容 Agent 作為選題輸入）。

### 6. 思考端與執行端解耦（Async Relay Architecture）
- 將個人工作流拆成 **前端派工機（手機／隨身筆電：負責思考、決策、開派工單）** 與 **後端執行機（24 小時常駐主機或雲端 GitHub Actions：負責背景跑耗時分析、建置與發布）**。
- 兩端透過結構化派工單（如 GitHub Issues）與 Git 同步接力，並在執行端強制套用 `git pull --rebase`、最小權限白名單與防重複封存機制，避免無人值守時的同步衝突或誤操作。

## 操作檢查清單 (Checklist)
- [ ] 已先確認要解決的具體高痛點，而非為了用 AI 而找題目。
- [ ] 新 Agent 範圍限縮在單一職能，且已明列 Data / Blueprint / Schedule / Reporting 四要素。
- [ ] 涉及對外溝通、金流或不可逆操作時，已預設 Draft-First 人工審核閘門。
- [ ] 記憶、範本與規則存放於模型無關的自有檔案，未來更換模型無須重訓。
- [ ] 若涉及冷開發或語音外呼，已確認符合當地《個資法》與電信合規規範。

## 常見陷阱與反模式 (Anti-Patterns)
- **先做行銷再補交付**：流量進來卻缺乏交付 SOP，反而放大客訴與退款。
- **盲信「99% 全自動」口述案例**：忽略人工審核、例外處理與既有人脈／品牌紅利，過度自動化容易導致災難性錯誤。
- **一個萬能 Agent 包山包海**：脈絡過長且指令衝突，穩定度遠低於多個單一職責的工作流協作。

### 增量補充（2026-12-23：2026年十大必學AI技能與工具排行評析）
- 原則一：優先掌握具備高槓桿的自動化與代理工作流技能
- 原則二：避免盲目追逐一次性雜訊工具，以實際生產力驗證為依歸
- **補充檢查點**：
  - [ ] 確認該技能是否可直接轉化為決策原則或工作流
  - [ ] 評估導入成本與模型相容性（BYOK 支援）
- **補充避坑提醒**：
  - 陷阱：將單純的介面操作工具誤認為核心生產力技能，導致頻繁更換工具而缺乏深度累積。

### 增量補充（2026-12-23：Anthropic 最新 AI 互動範式：從細節糾結轉向目標驅動與防禦鎖定）
- 原則一：以目標與背景原因取代過度限制的負面提示詞（減少不必要的規則堆疊以降低成本）。
- 原則二：實施防禦鎖定（Defense-in-Depth），不可逆操作（刪檔、發信、過帳）直接從架構鎖死，不依賴人工逐步點擊 Approve。
- 原則三：先定義目標與 Output 格式讓 AI 試做，再從修正中提煉成可重複使用的 Skill。
- **補充檢查點**：
  - [ ] 檢查提示詞是否包含過多過時的「絕對不要」限制
  - [ ] 定期審查並精簡 Markdown 規則檔（MD files）
  - [ ] 確認高風險不可逆操作（如刪除、付款、發信）已在系統層級鎖死或交由 AI 自動化檢查而非人工盲目點擊
- **補充避坑提醒**：
  - 陷阱：在提示詞中寫入大量冗長且互相衝突的強制規則，導致 AI 認知負荷過高或成本增加。
  - 陷阱：依賴人工手動點擊每一步 Approve 來攔截風險，忽略人為疲勞盲點（實測僅攔下 14%）。

### 增量補充（2026-12-24：Lauren Tan (poteto) `pstack` 與 `brainmaxxing` 工程工作流）
- **動手前需求重述對齊**：寫碼或執行複雜任務前，先讓 AI 重述需求與邊界條件並蒐集一手證據（`pstack` 反垃圾碼原則），避免方向錯誤造成重工。
- **執行期實證抓錯**：不採信 AI 口頭回報「已完成」，強制以實際執行結果、測試輸出或 Runtime Verification 作為驗收依據。
- **三階段記憶反思循環（`brainmaxxing`）**：任務收尾跑 `/reflect` 沉澱教訓、定期跑 `/ruminate` 挖掘歷史脈絡、並用 `/meditate` 主動修剪過時或互相矛盾的規則筆記，確保同類錯誤不重複發生。

## 證據來源 (References)
- 詳見 [references/sources.md](./references/sources.md)
